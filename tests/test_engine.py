from dataclasses import replace
from datetime import datetime, timedelta

import pytest

from giftagram.config import DEFAULT, BudgetPolicy, RiskPolicy
from giftagram.engine import Engine, GiftState, User
from giftagram.ledger import WALLET
from giftagram.risk import Identity

T0 = datetime(2026, 12, 1, 9, 0)
PX = 13_000.0


def mk(cfg=DEFAULT, price=lambda ts: PX):
    e = Engine(price, T0, cfg)
    e.register_user(User("s1", Identity("ps", "ds", "bs"), T0, lifetime_buy_inr=1000))
    return e


def new_user(n=1, uid=None):
    return User(uid or f"r{n}", Identity(f"p{n}", f"d{n}", f"b{n}"), T0)


def run_to_completion(e, gid, uid, start=T0):
    n = int("".join(ch for ch in uid if ch.isdigit()))
    ok, _ = e.claim(gid, new_user(n, uid), start + timedelta(days=1))
    assert ok
    e.record_buy(uid, 10, start + timedelta(days=1))
    for d in range(1, 10):
        e.record_autosave_debit(uid, 50, start + timedelta(days=1 + d))


def test_happy_path_pays_exactly_the_design_amounts():
    e = mk()
    ok, gid = e.send_gift("s1", "p1", T0)
    assert ok
    run_to_completion(e, gid, "r1")
    g = e.gifts[gid]
    assert g.state == GiftState.COMPLETED
    assert e.spent_inr() == DEFAULT.rewards.max_cost_per_gift_inr == 130
    assert e.ledger.balance("user:r1:locked").inr == 100
    assert e.ledger.balance("user:s1:locked").inr == 30
    assert e.ledger.trial_balance() == 0
    assert e.stats()["cost_per_day7_saver_inr"] == 130


def test_sender_paid_only_at_seventh_debit():
    e = mk()
    _, gid = e.send_gift("s1", "p1", T0)
    e.claim(gid, new_user(1), T0 + timedelta(days=1))
    e.record_buy("r1", 10, T0 + timedelta(days=1))
    for d in range(6):
        e.record_autosave_debit("r1", 50, T0 + timedelta(days=2 + d))
    assert e.ledger.balance("user:s1:locked").inr == 0
    e.record_autosave_debit("r1", 50, T0 + timedelta(days=9))
    assert e.ledger.balance("user:s1:locked").inr == 30


def test_debits_before_first_buy_or_below_minimum_do_not_count():
    e = mk()
    _, gid = e.send_gift("s1", "p1", T0)
    e.claim(gid, new_user(1), T0 + timedelta(days=1))
    e.record_autosave_debit("r1", 50, T0 + timedelta(days=1))
    assert e.gifts[gid].debits == 0
    e.record_buy("r1", 10, T0 + timedelta(days=1))
    e.record_autosave_debit("r1", 20, T0 + timedelta(days=2))     # below Rs 50 minimum
    assert e.gifts[gid].debits == 0
    e.record_autosave_debit("r1", 50, T0 + timedelta(days=3))
    assert e.gifts[gid].debits == 1


def test_first_buy_reward_is_not_paid_twice():
    e = mk()
    _, gid = e.send_gift("s1", "p1", T0)
    e.claim(gid, new_user(1), T0 + timedelta(days=1))
    e.record_buy("r1", 10, T0 + timedelta(days=1))
    e.record_buy("r1", 100, T0 + timedelta(days=2))
    assert e.ledger.balance("user:r1:locked").inr == 40


def test_sender_eligibility_and_monthly_cap():
    e = mk()
    e.register_user(User("poor", Identity("pp", "dp", "bp"), T0, lifetime_buy_inr=100))
    assert e.send_gift("poor", "p9", T0) == (False, "sender_ineligible")
    for i in range(3):
        assert e.send_gift("s1", f"p{i}", T0 + timedelta(days=i))[0]
    assert e.send_gift("s1", "p77", T0 + timedelta(days=5)) == (False, "monthly_cap")
    assert e.send_gift("s1", "p78", T0 + timedelta(days=31))[0]          # window rolled


def test_cannot_gift_existing_user_self_or_same_phone_twice():
    e = mk()
    assert e.send_gift("s1", "ps", T0) == (False, "self_gift_phone")
    e.register_user(User("x", Identity("px", "dx", "bx"), T0))
    assert e.send_gift("s1", "px", T0) == (False, "already_user")
    assert e.send_gift("s1", "p1", T0)[0]
    assert e.send_gift("s1", "p1", T0) == (False, "phone_already_gifted")


def test_self_gift_with_own_device_is_rejected_and_pays_nothing():
    e = mk()
    _, gid = e.send_gift("s1", "p1", T0)
    cheat = User("r1", Identity("p1", "ds", "b1"), T0)                  # same device as sender
    assert e.claim(gid, cheat, T0 + timedelta(days=1)) == (False, "self_gift_device")
    assert e.gifts[gid].state == GiftState.REJECTED
    assert e.spent_inr() == 0


def test_expired_gift_cannot_be_claimed():
    e = mk()
    _, gid = e.send_gift("s1", "p1", T0)
    assert e.claim(gid, new_user(1), T0 + timedelta(days=8)) == (False, "expired")
    assert e.gifts[gid].state == GiftState.EXPIRED


def test_budget_kill_switch_at_80_percent():
    cfg = replace(DEFAULT, budget=BudgetPolicy(wallet_inr=250))        # 80% = 200 -> pauses after 2 full gifts
    e = mk(cfg)
    for i in (1, 2):
        _, gid = e.send_gift("s1", f"p{i}", T0 + timedelta(days=i * 31))
        run_to_completion(e, gid, f"r{i}", T0 + timedelta(days=i * 31))
    assert e.paused == "budget_80pct"
    assert e.send_gift("s1", "p99", T0 + timedelta(days=100)) == (False, "paused:budget_80pct")


def test_flag_rate_steps_up_instead_of_pausing_and_suspends_the_senders():
    cfg = replace(DEFAULT, budget=BudgetPolicy(min_claims_for_flag_check=4, max_flag_rate=0.10))
    e = Engine(lambda ts: PX, T0, cfg)
    for i in range(6):
        e.register_user(User(f"s{i}", Identity(f"ps{i}", f"ds{i}", f"bs{i}"), T0, lifetime_buy_inr=1000))
    for i in range(4):
        _, gid = e.send_gift(f"s{i}", f"p{i}", T0)
        e.claim(gid, User(f"r{i}", Identity(f"p{i}", f"ds{i}", f"b{i}"), T0), T0 + timedelta(days=1))   # self-gifts
    assert e.step_up and e.paused is None                       # program keeps running for honest users
    assert e.stats()["suspended_senders"] == 4
    assert e.send_gift("s0", "p50", T0 + timedelta(days=2)) == (False, "sender_suspended")
    ok, gid = e.send_gift("s5", "p60", T0 + timedelta(days=2))
    assert ok and e.gifts[gid].step_up                          # new gifts hold rewards for PAN


def test_cost_per_saver_trigger_waits_for_a_matured_cohort():
    cfg = replace(DEFAULT, budget=BudgetPolicy(min_savers_for_cpa_check=1, max_cost_per_day7_saver_inr=100, wallet_inr=10_000))
    e = mk(cfg)
    _, gid = e.send_gift("s1", "p1", T0)
    run_to_completion(e, gid, "r1")                              # claimed day 1, completed by day 11
    e.tick(T0 + timedelta(days=11))
    assert e.paused is None                                      # claimed only 10 days ago: cohort not mature yet
    e.tick(T0 + timedelta(days=16))                              # claimed 15 days ago: Rs 130 per saver > Rs 100
    assert e.paused == "cost_per_saver"


def test_pan_gate_final_tranche_holds_only_the_last_20_rupees():
    cfg = replace(DEFAULT, risk=RiskPolicy(pan_gate="final_tranche"))
    e = mk(cfg)
    _, gid = e.send_gift("s1", "p1", T0)
    run_to_completion(e, gid, "r1")
    assert e.gifts[gid].held and e.gifts[gid].state == GiftState.DAY7_SAVER
    assert e.spent_inr() == 110                                       # 130 - 20 held
    e.verify_pan("r1", T0 + timedelta(days=12))
    assert e.spent_inr() == 130 and e.gifts[gid].state == GiftState.COMPLETED


def test_pan_gate_all_rewards_pays_nothing_until_verified():
    cfg = replace(DEFAULT, risk=RiskPolicy(pan_gate="all_rewards"))
    e = mk(cfg)
    _, gid = e.send_gift("s1", "p1", T0)
    run_to_completion(e, gid, "r1")
    assert e.spent_inr() == 0 and len(e.gifts[gid].held) == 5       # first buy, 3 tranches, sender
    e.verify_pan("r1", T0 + timedelta(days=12))
    assert e.spent_inr() == 130 and e.gifts[gid].state == GiftState.COMPLETED
    assert e.ledger.balance("user:s1:locked").inr == 30


def test_rewards_unlock_after_lock_period_and_clawback_only_works_while_locked():
    e = mk()
    _, g1 = e.send_gift("s1", "p1", T0)
    run_to_completion(e, g1, "r1")
    out = e.clawback(g1, T0 + timedelta(days=15))                      # inside the 30-day lock
    assert out["recovered_inr"] == 130 and out["unrecoverable_inr"] == 0
    assert e.spent_inr() == 0

    _, g2 = e.send_gift("s1", "p2", T0 + timedelta(days=40))
    run_to_completion(e, g2, "r2", T0 + timedelta(days=40))
    e.tick(T0 + timedelta(days=100))                                   # locks expire
    assert e.ledger.balance("user:r2:available").inr == 100
    out2 = e.clawback(g2, T0 + timedelta(days=101))
    assert out2["recovered_inr"] == 0 and out2["unrecoverable_inr"] == 130


def test_reward_is_rupee_denominated_milligrams_float_with_price():
    prices = {"lo": 10_000.0, "hi": 20_000.0}
    e = mk(price=lambda ts: prices["lo"] if ts.day < 5 else prices["hi"])
    _, gid = e.send_gift("s1", "p1", T0)
    e.claim(gid, new_user(1), T0 + timedelta(days=1))
    e.record_buy("r1", 10, T0 + timedelta(days=1))                     # Dec 2, low price
    mg_lo = e.ledger.balance("user:r1:locked").mg
    _, g2 = e.send_gift("s1", "p2", T0 + timedelta(days=1))
    e.claim(g2, new_user(2), T0 + timedelta(days=6))
    e.record_buy("r2", 10, T0 + timedelta(days=6))                     # Dec 7, high price
    mg_hi = e.ledger.balance("user:r2:locked").mg
    assert e.ledger.balance("user:r1:locked").inr == e.ledger.balance("user:r2:locked").inr == 40
    assert mg_lo == pytest.approx(2 * mg_hi)
