"""Gift-a-Gram engine: gift state machine + behaviour-gated rewards + budget kill-switch.

Flow:  SENT -> CLAIMED -> FIRST_BUY -> DAY7_SAVER -> COMPLETED   (or EXPIRED / claim REJECTED)
Money: every reward is a ledger posting from the marketing wallet into the user's *locked* account, unlocked after
`reward_lock_days`. Rewards are denominated in rupees and converted to milligrams at the price of the day.
Only successful autosave debits count (not mandate creation). Every posting is idempotent on a derived key.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable

from .config import DEFAULT, Config
from .ledger import FUNDING, WALLET, InsufficientFunds, Ledger
from .risk import Identity, RiskBook


class GiftState(str, Enum):
    SENT = "SENT"
    CLAIMED = "CLAIMED"
    FIRST_BUY = "FIRST_BUY"
    DAY7_SAVER = "DAY7_SAVER"
    COMPLETED = "COMPLETED"
    EXPIRED = "EXPIRED"
    REJECTED = "REJECTED"


@dataclass
class User:
    user_id: str
    ident: Identity
    created: datetime
    lifetime_buy_inr: float = 0.0
    pan_verified: bool = False
    existing: bool = True      # False for users created by claiming a gift


@dataclass
class Gift:
    gift_id: str
    sender_id: str
    phone: str
    created: datetime
    expires: datetime
    state: GiftState = GiftState.SENT
    recipient_id: str | None = None
    debits: int = 0
    reject_reason: str | None = None
    held: list[tuple[str, str, float]] = field(default_factory=list)   # (user_id, milestone, inr) awaiting PAN
    paid_keys: list[str] = field(default_factory=list)
    paid_inr: float = 0.0
    claimed_at: datetime | None = None
    step_up: bool = False       # created while the flag-rate step-up was active: all rewards held for PAN


def _iso(ts: datetime) -> str:
    return ts.isoformat(timespec="seconds")


class Engine:
    def __init__(self, price_fn: Callable[[datetime], float], start: datetime, cfg: Config = DEFAULT,
                 ledger: Ledger | None = None) -> None:
        self.cfg, self.price_fn = cfg, price_fn
        self.ledger = ledger or Ledger()
        self.ledger.fund_wallet(cfg.budget.wallet_inr, _iso(start), price_fn(start))
        self.risk = RiskBook(cfg.risk)
        self.users: dict[str, User] = {}
        self.gifts: dict[str, Gift] = {}
        self.phone_to_user: dict[str, str] = {}
        self.phone_to_gift: dict[str, str] = {}
        self.sent_log: dict[str, list[datetime]] = {}
        self.recipient_gift: dict[str, str] = {}
        self.lots: list[tuple[datetime, str, str]] = []      # (unlock_at, ledger key, user_id)
        self.unlocked: set[str] = set()
        self.reversed: set[str] = set()
        self.paused: str | None = None
        self.step_up = False
        self.suspended: set[str] = set()
        self.c = dict(sent=0, claim_attempts=0, claimed=0, rejected=0, first_buy=0, day7=0, completed=0,
                      expired=0, unpaid_inr=0.0)
        self.reject_reasons: dict[str, int] = {}

    # ------------------------------------------------------------------ users
    def register_user(self, user: User) -> None:
        self.users[user.user_id] = user
        self.phone_to_user[user.ident.phone] = user.user_id

    # ------------------------------------------------------------------ send
    def send_gift(self, sender_id: str, recipient_phone: str, ts: datetime) -> tuple[bool, str]:
        if self.paused:
            return False, f"paused:{self.paused}"
        s = self.users.get(sender_id)
        r = self.cfg.rewards
        if sender_id in self.suspended:
            return False, "sender_suspended"
        if s is None or not s.existing or s.lifetime_buy_inr < r.sender_min_lifetime_buy_inr:
            return False, "sender_ineligible"
        recent = [t for t in self.sent_log.get(sender_id, []) if ts - t < timedelta(days=30)]
        if len(recent) >= r.sender_monthly_cap:
            return False, "monthly_cap"
        if recipient_phone == s.ident.phone:
            return False, "self_gift_phone"
        if recipient_phone in self.phone_to_user:
            return False, "already_user"
        if recipient_phone in self.phone_to_gift:
            return False, "phone_already_gifted"
        gid = f"g{len(self.gifts) + 1}"
        self.gifts[gid] = Gift(gid, sender_id, recipient_phone, ts, ts + timedelta(days=r.gift_expiry_days), step_up=self.step_up)
        self.phone_to_gift[recipient_phone] = gid
        self.sent_log.setdefault(sender_id, []).append(ts)
        self.c["sent"] += 1
        return True, gid

    # ------------------------------------------------------------------ claim
    def claim(self, gift_id: str, new_user: User, ts: datetime) -> tuple[bool, str]:
        g = self.gifts[gift_id]
        if g.state != GiftState.SENT:
            return False, f"not_claimable:{g.state.value}"
        if ts > g.expires:
            g.state = GiftState.EXPIRED
            self.c["expired"] += 1
            return False, "expired"
        self.c["claim_attempts"] += 1
        sender = self.users[g.sender_id]
        reason = self.risk.check_claim(sender.ident, new_user.ident, g.phone, ts.date().isoformat())
        if reason:
            g.state, g.reject_reason = GiftState.REJECTED, reason
            self.c["rejected"] += 1
            self.reject_reasons[reason] = self.reject_reasons.get(reason, 0) + 1
            if reason.startswith("self_gift") or reason.endswith("_reused") or reason == "device_velocity":
                self.suspended.add(g.sender_id)          # one fraud-pattern rejection suspends the sender
            self._check_kill_switch()
            return False, reason
        new_user.existing = False
        self.register_user(new_user)
        self.risk.commit_claim(new_user.ident, ts.date().isoformat())
        g.state, g.recipient_id, g.claimed_at = GiftState.CLAIMED, new_user.user_id, ts
        self.recipient_gift[new_user.user_id] = gid = g.gift_id
        self.c["claimed"] += 1
        return True, gid

    # ------------------------------------------------------------------ behaviour events
    def record_buy(self, user_id: str, inr: float, ts: datetime) -> None:
        u = self.users[user_id]
        u.lifetime_buy_inr += inr
        g = self._gift_of(user_id)
        if g and g.state == GiftState.CLAIMED and inr >= self.cfg.rewards.min_first_buy_inr:
            g.state = GiftState.FIRST_BUY
            self.c["first_buy"] += 1
            self._pay_or_hold(g, user_id, "first_buy", self.cfg.rewards.recipient_first_buy_inr, ts)

    def record_autosave_debit(self, user_id: str, inr: float, ts: datetime) -> None:
        """A successful daily autosave debit. Debits before the first buy, or below the minimum, do not count."""
        r = self.cfg.rewards
        u = self.users[user_id]
        u.lifetime_buy_inr += inr
        g = self._gift_of(user_id)
        if not g or g.state not in (GiftState.FIRST_BUY, GiftState.DAY7_SAVER) or inr < r.min_autosave_inr:
            return
        g.debits += 1
        last = max(r.recipient_tranche_debits)
        if g.debits in r.recipient_tranche_debits:
            self._pay_or_hold(g, user_id, f"tranche{g.debits}", r.recipient_tranche_inr, ts)
        if g.debits == r.sender_debit_milestone and g.state == GiftState.FIRST_BUY:
            g.state = GiftState.DAY7_SAVER
            self.c["day7"] += 1
            self._pay_or_hold(g, g.sender_id, "sender", r.sender_inr, ts)
        self._maybe_complete(g)

    def verify_pan(self, user_id: str, ts: datetime) -> None:
        self.users[user_id].pan_verified = True
        g = self._gift_of(user_id)
        if g and g.held:
            held, g.held = g.held, []
            for uid, milestone, inr in held:
                self._pay(g, uid, milestone, inr, ts)
            self._maybe_complete(g)

    def _maybe_complete(self, g: Gift) -> None:
        if g.state == GiftState.DAY7_SAVER and g.debits >= max(self.cfg.rewards.recipient_tranche_debits) and not g.held:
            g.state = GiftState.COMPLETED
            self.c["completed"] += 1

    # ------------------------------------------------------------------ housekeeping
    def tick(self, ts: datetime) -> None:
        for g in self.gifts.values():
            if g.state == GiftState.SENT and ts > g.expires:
                g.state = GiftState.EXPIRED
                self.c["expired"] += 1
        still = []
        for unlock_at, key, uid in self.lots:
            if unlock_at <= ts and key not in self.reversed:
                row = self.ledger.db.execute("SELECT inr FROM entries WHERE idem_key=?", (key,)).fetchone()
                self.ledger.post(f"unlock:{key}", _iso(ts), f"user:{uid}:locked", f"user:{uid}:available",
                                 row[0], self.price_fn(ts), "lock expired")
                self.unlocked.add(key)
            elif key not in self.reversed:
                still.append((unlock_at, key, uid))
        self.lots = still
        self._check_cost_per_saver(ts)

    def clawback(self, gift_id: str, ts: datetime) -> dict:
        """Reverse every still-locked reward of a gift (e.g. fraud found after payout)."""
        recovered = lost = 0.0
        for key in self.gifts[gift_id].paid_keys:
            row = self.ledger.db.execute("SELECT inr FROM entries WHERE idem_key=?", (key,)).fetchone()
            if key in self.unlocked:
                lost += row[0]
            elif key not in self.reversed:
                self.ledger.reverse(key, f"{key}:rev", _iso(ts), "clawback")
                self.reversed.add(key)
                recovered += row[0]
        return {"recovered_inr": recovered, "unrecoverable_inr": lost}

    # ------------------------------------------------------------------ reporting
    def spent_inr(self) -> float:
        return self.cfg.budget.wallet_inr - self.ledger.balance(WALLET).inr

    def stats(self) -> dict:
        spent = self.spent_inr()
        d7 = self.c["day7"]
        return {**self.c, "spent_inr": round(spent, 2), "wallet_left_inr": round(self.ledger.balance(WALLET).inr, 2),
                "cost_per_day7_saver_inr": round(spent / d7, 2) if d7 else None,
                "paused": self.paused, "step_up": self.step_up, "suspended_senders": len(self.suspended), "reject_reasons": dict(self.reject_reasons)}

    # ------------------------------------------------------------------ internals
    def _gift_of(self, user_id: str) -> Gift | None:
        gid = self.recipient_gift.get(user_id)
        return self.gifts[gid] if gid else None

    def _pay_or_hold(self, g: Gift, uid: str, milestone: str, inr: float, ts: datetime) -> None:
        gate = "all_rewards" if g.step_up else self.cfg.risk.pan_gate
        is_last = milestone == f"tranche{max(self.cfg.rewards.recipient_tranche_debits)}"
        needs_pan = gate == "all_rewards" or (gate == "final_tranche" and is_last)
        if needs_pan and not self.users[g.recipient_id].pan_verified:
            g.held.append((uid, milestone, inr))
            return
        self._pay(g, uid, milestone, inr, ts)

    def _pay(self, g: Gift, uid: str, milestone: str, inr: float, ts: datetime) -> None:
        role = "s" if uid == g.sender_id else "r"
        key = f"gift:{g.gift_id}:{milestone}:{role}"
        try:
            posted = self.ledger.post(key, _iso(ts), WALLET, f"user:{uid}:locked", inr, self.price_fn(ts), milestone)
        except InsufficientFunds:
            self.c["unpaid_inr"] += inr
            return
        if posted:
            g.paid_keys.append(key)
            g.paid_inr += inr
            self.lots.append((ts + timedelta(days=self.cfg.rewards.reward_lock_days), key, uid))
        self._check_kill_switch()

    def _check_kill_switch(self) -> None:
        """Budget cap pauses sends. A high flag rate does NOT pause (that would let a cheap attack freeze the program
        for everyone); it steps up: new gifts hold every reward until the recipient verifies PAN."""
        b = self.cfg.budget
        if not self.paused and self.spent_inr() >= b.pause_at_spend_fraction * b.wallet_inr:
            self.paused = "budget_80pct"
        if not self.step_up and self.c["claim_attempts"] >= b.min_claims_for_flag_check and \
                self.c["rejected"] / self.c["claim_attempts"] > b.max_flag_rate:
            self.step_up = True

    def _check_cost_per_saver(self, ts: datetime) -> None:
        """Cost per day-7 saver on a MATURED cohort (claimed >= 14 days ago). Early in a campaign rewards are
        front-loaded and day-7 savers have not arrived yet, so a cumulative ratio would trip falsely."""
        if self.paused:
            return
        b, r = self.cfg.budget, self.cfg.rewards
        cutoff = ts - timedelta(days=14)
        matured = [g for g in self.gifts.values() if g.claimed_at is not None and g.claimed_at <= cutoff]
        savers = sum(1 for g in matured if g.debits >= r.sender_debit_milestone)
        if savers >= b.min_savers_for_cpa_check and sum(g.paid_inr for g in matured) / savers > b.max_cost_per_day7_saver_inr:
            self.paused = "cost_per_saver"
