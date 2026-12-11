"""Monte Carlo campaign that drives the real Engine and Ledger day by day.

Honest behaviour follows a FunnelScenario (assumptions, swept low/base/high). Attackers are modelled as farmers who
own one eligible sender account and gift to fake accounts at three levels of sophistication:
  naive          one device + one bank behind every fake account
  device_farm    unique phones/devices, but one shared bank account (many UPI VPAs)
  full_identity  unique phone, device and bank for every fake account (rented identities)
Prices come from the real HabitGold 365-day series; rewards are rupee-denominated so milligrams float with it.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from .config import DEFAULT, SCENARIOS, Config, FunnelScenario
from .engine import Engine, User
from .prices import load_prices, price_on
from .risk import Identity


@dataclass(frozen=True)
class Attack:
    kind: str                       # naive | device_farm | full_identity
    farmers: int = 20
    identity_cost_inr: float = 150.0   # ASSUMPTION: SIM + device + bank/VPA per fake account
    pan_cost_inr: float = 300.0        # ASSUMPTION: rented PAN/KYC per fake account when a PAN gate is on
    fake_pan_rate: float = 0.2         # ASSUMPTION: share of fake accounts the farmer can back with a real PAN
    fake_autosave_inr: float = 50.0    # the minimum that counts as an autosave debit


@dataclass(frozen=True)
class SimParams:
    seed: int = 0
    start: str = "2026-06-01"
    horizon_days: int = 120
    campaign_days: int = 14
    honest_pan_rate: float = 0.5       # ASSUMPTION: honest recipients who verify PAN within 5 days when the gate asks
    pan_abandon: float = 0.5           # ASSUMPTION: with pan_gate='all_rewards', share of non-verifiers who abandon before buying
    continue_to_9_given_7: float = 0.85


def _price_fn(prices: pd.Series):
    return lambda ts: price_on(prices, ts)


def run(scn: FunnelScenario, cfg: Config = DEFAULT, prices: pd.Series | None = None, attack: Attack | None = None,
        sp: SimParams = SimParams()) -> dict:
    prices = load_prices() if prices is None else prices
    rng = np.random.default_rng(sp.seed)
    t0 = datetime.fromisoformat(sp.start)
    e = Engine(_price_fn(prices), t0, cfg)
    r = cfg.rewards
    at = lambda d, h=12: t0 + timedelta(days=d, hours=h)          # noqa: E731
    events: dict[int, list] = defaultdict(list)
    fraud_gifts: set[str] = set()
    honest = dict(gross=0.0, retained30=0, recipients=0)
    fake = dict(accounts=0, with_pan=0, gross=0.0)
    paused_day = None
    step_up_day = None
    counter = {"phone": 0}

    def new_phone(prefix):
        counter["phone"] += 1
        return f"{prefix}{counter['phone']}"

    # ---- honest senders
    n_eligible = int(cfg.population.installs * cfg.population.saver_share * cfg.population.eligible_share)
    n_senders = int(rng.binomial(n_eligible, scn.participation))
    for i in range(n_senders):
        uid = f"S{i}"
        e.register_user(User(uid, Identity(f"sp{i}", f"sd{i}", f"sb{i}"), t0, lifetime_buy_inr=float(rng.integers(500, 5000))))
        k = min(r.sender_monthly_cap, 1 + int(rng.poisson(max(scn.mean_gifts_per_sender - 1, 0))))
        for _ in range(k):
            events[int(rng.integers(0, sp.campaign_days))].append(("send", uid, new_phone("hp")))

    # ---- attackers
    if attack:
        for f in range(attack.farmers):
            uid = f"F{f}"
            e.register_user(User(uid, Identity(f"fp{f}", f"fd{f}", f"fb{f}"), t0, lifetime_buy_inr=500.0))
            for j in range(r.sender_monthly_cap):
                events[int(rng.integers(0, sp.campaign_days))].append(("fsend", uid, f, j))

    def handle(day: int, ev: tuple) -> None:
        kind = ev[0]
        ts = at(day)
        if kind == "send":
            ok, gid = e.send_gift(ev[1], ev[2], ts)
            if ok and rng.random() < scn.p_claim:
                events[day + int(rng.integers(0, r.gift_expiry_days))].append(("claim", gid, ev[2], False))
        elif kind == "fsend":
            _, uid, f, j = ev
            phone = new_phone("xp")
            ok, gid = e.send_gift(uid, phone, ts)
            fake["accounts"] += 1
            if ok:
                fraud_gifts.add(gid)
                events[day + 1].append(("claim", gid, (phone, f, j), True))
        elif kind == "claim":
            _, gid, who, is_fraud = ev
            if is_fraud:
                phone, f, j = who
                k = attack.kind
                if k == "naive":
                    ident = Identity(phone, f"fd{f}", f"fb{f}")
                elif k == "device_farm":
                    ident = Identity(phone, f"xd{phone}", f"xb{f}")
                else:
                    ident = Identity(phone, f"xd{phone}", f"xb{phone}")
                uid = f"X{phone}"
            else:
                phone = who
                ident, uid = Identity(phone, f"hd{phone}", f"hb{phone}"), f"H{phone}"
            ok, _ = e.claim(gid, User(uid, ident, ts, existing=False), ts)
            if not ok:
                return
            if is_fraud:
                events[day].append(("fbuy", uid))
                if rng.random() < attack.fake_pan_rate:
                    fake["with_pan"] += 1
                    events[day + 2].append(("pan", uid))
            else:
                honest["recipients"] += 1
                gate = "all_rewards" if e.gifts[gid].step_up else cfg.risk.pan_gate
                will_pan = gate != "none" and rng.random() < sp.honest_pan_rate
                abandons = gate == "all_rewards" and not will_pan and rng.random() < sp.pan_abandon
                if not abandons and rng.random() < scn.p_first_buy_given_claim:
                    events[day].append(("hbuy", uid, day))
                if will_pan:
                    events[day + int(rng.integers(1, 6))].append(("pan", uid))
        elif kind == "fbuy":
            e.record_buy(ev[1], r.min_first_buy_inr, ts)
            fake["gross"] += r.min_first_buy_inr
            for k in range(1, 10):
                events[day + k].append(("fdebit", ev[1]))
        elif kind == "fdebit":
            e.record_autosave_debit(ev[1], attack.fake_autosave_inr, ts)
            fake["gross"] += attack.fake_autosave_inr
        elif kind == "hbuy":
            _, uid, cday = ev
            amt = cfg.economics.autosave_inr_per_day
            e.record_buy(uid, amt, ts)
            honest["gross"] += amt
            if rng.random() < scn.p_day7_given_first_buy:
                retained = rng.random() < scn.p_day30_given_day7
                n = sp.horizon_days if retained else (9 if rng.random() < sp.continue_to_9_given_7 else int(rng.integers(7, 9)))
                if retained and cday + 30 <= sp.horizon_days:
                    honest["retained30"] += 1
            else:
                n = int(rng.integers(0, 7))
            for k in range(1, n + 1):
                if cday + k <= sp.horizon_days:
                    events[cday + k].append(("hdebit", uid))
        elif kind == "hdebit":
            amt = cfg.economics.autosave_inr_per_day
            e.record_autosave_debit(ev[1], amt, ts)
            honest["gross"] += amt
        elif kind == "pan":
            e.verify_pan(ev[1], ts)

    for day in range(sp.horizon_days + 1):
        e.tick(at(day, 0))
        i = 0
        while i < len(events[day]):                       # same-day events appended during the loop are processed too
            handle(day, events[day][i])
            i += 1
        if paused_day is None and e.paused:
            paused_day = day
        if step_up_day is None and e.step_up:
            step_up_day = day

    s = e.stats()
    fraud_paid = sum(
        row[0] for g in fraud_gifts for k in e.gifts[g].paid_keys
        for row in [e.ledger.db.execute("SELECT inr FROM entries WHERE idem_key=?", (k,)).fetchone()]
    )
    honest_spend = s["spent_inr"] - fraud_paid
    honest_day7 = max(s["day7"] - sum(1 for g in fraud_gifts if e.gifts[g].debits >= r.sender_debit_milestone), 0)
    ec = cfg.economics
    out = {
        "scenario": scn.name, "seed": sp.seed, "stats": s, "paused_day": paused_day, "step_up_day": step_up_day,
        "honest": {"spend_inr": round(honest_spend, 2), "day7_savers": honest_day7, "retained_day30": honest["retained30"],
                   "gross_purchases_inr": round(honest["gross"], 2),
                   "margin_inr": round(ec.net_take_rate * honest["gross"], 2),
                   "cost_per_day7_saver_inr": round(honest_spend / honest_day7, 2) if honest_day7 else None},
        "trial_balance": e.ledger.trial_balance(),
        "mg_disbursed": round(e.ledger.total_mg(), 3),
    }
    if attack:
        loss = fake["gross"] * (ec.gst + ec.spread_base)
        pan_cost = attack.pan_cost_inr * fake["with_pan"] if cfg.risk.pan_gate != "none" else 0.0
        costs = attack.identity_cost_inr * fake["accounts"] + pan_cost + loss + 500 * (ec.gst + ec.spread_base) * attack.farmers
        out["attack"] = {"kind": attack.kind, "fake_accounts_attempted": fake["accounts"], "reward_paid_inr": round(fraud_paid, 2),
                         "attacker_costs_inr": round(costs, 2), "attacker_net_inr": round(fraud_paid - costs, 2),
                         "rejected": s["rejected"], "reject_reasons": s["reject_reasons"]}
    return out


def run_many(scn_name: str, cfg: Config = DEFAULT, seeds: int = 30, attack: Attack | None = None,
             start: str = "2026-06-01", prices: pd.Series | None = None) -> list[dict]:
    prices = load_prices() if prices is None else prices
    return [run(SCENARIOS[scn_name], cfg, prices, attack, SimParams(seed=i, start=start)) for i in range(seeds)]
