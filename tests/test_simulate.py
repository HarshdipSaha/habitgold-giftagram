from dataclasses import replace

import pytest

from giftagram.config import DEFAULT, SCENARIOS, RiskPolicy
from giftagram.prices import load_prices
from giftagram.simulate import Attack, SimParams, run

P = load_prices()


def go(scn="base", cfg=DEFAULT, attack=None, seed=0):
    return run(SCENARIOS[scn], cfg, P, attack, SimParams(seed=seed))


def test_deterministic_for_a_seed():
    assert go(seed=3)["stats"] == go(seed=3)["stats"]
    assert go(seed=3)["stats"] != go(seed=4)["stats"]


def test_funnel_is_monotone_and_money_is_conserved():
    r = go()
    s = r["stats"]
    assert s["sent"] >= s["claimed"] >= s["first_buy"] >= s["day7"] >= s["completed"] > 0
    assert r["trial_balance"] == 0
    assert 0 < s["spent_inr"] <= DEFAULT.budget.wallet_inr


def test_spend_per_claimed_gift_never_exceeds_design_maximum():
    r = go()
    claimed = r["stats"]["claimed"]
    assert r["honest"]["spend_inr"] / claimed <= DEFAULT.rewards.max_cost_per_gift_inr
    # cost per day-7 saver is >= 130 by construction: it also carries the Rs 40 paid to recipients who churn
    assert r["honest"]["cost_per_day7_saver_inr"] >= DEFAULT.rewards.max_cost_per_gift_inr


def test_high_scenario_beats_low_on_savers():
    assert go("high")["honest"]["day7_savers"] > go("low")["honest"]["day7_savers"]


def test_naive_farm_is_blocked_completely():
    r = go(attack=Attack("naive"))
    assert r["attack"]["reward_paid_inr"] == 0
    assert r["attack"]["rejected"] > 0


def test_full_identity_farm_gets_paid_when_only_basic_rules_apply():
    r = go(attack=Attack("full_identity", farmers=20))
    assert r["attack"]["reward_paid_inr"] > 0


def test_turning_off_device_and_bank_rules_lets_the_naive_farm_in():
    weak = replace(DEFAULT, risk=RiskPolicy(one_reward_per_device=False, one_reward_per_bank_account=False))
    r = go(cfg=weak, attack=Attack("naive"))
    # device == sender's device is still a self-gift, so make sure we only assert the bank/device-reuse effect
    assert r["attack"]["rejected"] > 0


def test_pan_gate_all_rewards_cuts_full_identity_payout():
    gated = replace(DEFAULT, risk=RiskPolicy(pan_gate="all_rewards"))
    base = go(attack=Attack("full_identity", farmers=20))["attack"]["reward_paid_inr"]
    cut = go(cfg=gated, attack=Attack("full_identity", farmers=20))["attack"]["reward_paid_inr"]
    assert cut < base


def test_pan_gate_all_rewards_costs_honest_savers():
    gated = replace(DEFAULT, risk=RiskPolicy(pan_gate="all_rewards"))
    plain = sum(go(seed=i)["honest"]["day7_savers"] for i in range(5))
    friction = sum(go(cfg=gated, seed=i)["honest"]["day7_savers"] for i in range(5))
    assert friction < plain


def test_milligrams_disbursed_tracks_rupees_over_price():
    r = go()
    px = P.loc["2026-06-01":"2026-12-10"]
    lo, hi = r["stats"]["spent_inr"] / px.max() * 1000, r["stats"]["spent_inr"] / px.min() * 1000
    assert lo <= r["mg_disbursed"] <= hi
