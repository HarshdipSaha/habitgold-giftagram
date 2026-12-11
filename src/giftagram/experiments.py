"""Experiments that produce the numbers in the deck. Run: python -m giftagram.experiments  (writes outputs/experiments.json)

E1  funnel and unit economics, low/base/high, 50 seeds
E2  attack matrix: attacker sophistication x PAN-gate mode (+ a 'standard referral' baseline with weak rules)
E3  price-path sweep: same campaign started in 12 different months of the real price series
E4  break-even: day-30 retention x monthly churn x take rate (analytic, uses E1 cost per saver)
E5  farming economics: attacker profit vs cost of a fake identity
"""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from .config import DEFAULT, RiskPolicy
from .prices import load_prices
from .simulate import Attack, run_many

OUT = Path(__file__).resolve().parents[2] / "outputs" / "experiments.json"


def q(xs, p):
    xs = [x for x in xs if x is not None]
    return round(float(np.percentile(xs, p)), 2) if xs else None


def summarise(rs: list[dict]) -> dict:
    st = [r["stats"] for r in rs]
    cps = [r["honest"]["cost_per_day7_saver_inr"] for r in rs]
    return {
        "runs": len(rs),
        "sent": q([s["sent"] for s in st], 50), "claimed": q([s["claimed"] for s in st], 50),
        "first_buy": q([s["first_buy"] for s in st], 50), "day7": q([s["day7"] for s in st], 50),
        "spend_inr_median": q([r["honest"]["spend_inr"] for r in rs], 50),
        "cost_per_day7_saver_p5": q(cps, 5), "cost_per_day7_saver_median": q(cps, 50), "cost_per_day7_saver_p95": q(cps, 95),
        "retained_day30_median": q([r["honest"]["retained_day30"] for r in rs], 50),
        "margin_120d_inr_median": q([r["honest"]["margin_inr"] for r in rs], 50),
        "net_120d_inr_median": q([r["honest"]["margin_inr"] - r["honest"]["spend_inr"] for r in rs], 50),
        "share_runs_budget_paused": round(float(np.mean([r["paused_day"] is not None for r in rs])), 2),
    }


def per_100_gifts(rs: list[dict]) -> dict:
    sent = np.median([r["stats"]["sent"] for r in rs])
    f = lambda k: round(float(np.median([r["stats"][k] for r in rs])) / sent * 100, 1)  # noqa: E731
    return {"claimed": f("claimed"), "first_buy": f("first_buy"), "day7_savers": f("day7")}


def e1(prices) -> dict:
    out = {}
    for n in ("low", "base", "high"):
        rs = run_many(n, DEFAULT, 50, prices=prices)
        out[n] = {**summarise(rs), "per_100_gifts_sent": per_100_gifts(rs)}
    return out


def attack_rows(cfg, kind, seeds, prices, **kw) -> dict:
    rs = run_many("base", cfg, seeds, attack=Attack(kind, **kw), prices=prices)
    a = [r["attack"] for r in rs]
    return {
        "fake_accounts_attempted": q([x["fake_accounts_attempted"] for x in a], 50),
        "fraud_reward_paid_inr": q([x["reward_paid_inr"] for x in a], 50),
        "attacker_net_inr": q([x["attacker_net_inr"] for x in a], 50),
        "claims_rejected": q([x["rejected"] for x in a], 50),
        "honest_day7_savers": q([r["honest"]["day7_savers"] for r in rs], 50),
        "honest_cost_per_day7_saver": q([r["honest"]["cost_per_day7_saver_inr"] for r in rs], 50),
        "share_runs_paused": round(float(np.mean([r["paused_day"] is not None for r in rs])), 2),
        "median_paused_day": q([r["paused_day"] for r in rs if r["paused_day"] is not None], 50),
    }


def e2(prices, seeds=20) -> dict:
    out = {}
    weak = replace(DEFAULT, risk=RiskPolicy(one_reward_per_phone=False, one_reward_per_device=False,
                                            one_reward_per_bank_account=False, max_gifts_per_device_per_day=10**6))
    for kind in ("naive", "device_farm", "full_identity"):
        out[kind] = {
            "standard_referral_no_identity_checks": attack_rows(weak, kind, seeds, prices),
            "design_rules_only": attack_rows(DEFAULT, kind, seeds, prices),
            "design_plus_pan_final_tranche": attack_rows(replace(DEFAULT, risk=RiskPolicy(pan_gate="final_tranche")), kind, seeds, prices),
            "design_plus_pan_all_rewards": attack_rows(replace(DEFAULT, risk=RiskPolicy(pan_gate="all_rewards")), kind, seeds, prices),
        }
    clean = run_many("base", DEFAULT, seeds, prices=prices)
    gated = run_many("base", replace(DEFAULT, risk=RiskPolicy(pan_gate="all_rewards")), seeds, prices=prices)
    out["honest_cost_of_pan_all_rewards"] = {
        "day7_savers_no_gate": q([r["honest"]["day7_savers"] for r in clean], 50),
        "day7_savers_with_gate": q([r["honest"]["day7_savers"] for r in gated], 50),
    }
    return out


def e3(prices, seeds=15) -> dict:
    out = {}
    for start in ("2025-12-20", "2026-01-20", "2026-02-20", "2026-03-20", "2026-04-20", "2026-05-20",
                  "2026-06-20", "2026-07-20", "2026-08-20", "2026-09-20", "2026-10-20", "2026-11-05"):
        rs = run_many("base", DEFAULT, seeds, start=start, prices=prices)
        out[start] = {
            "price_at_start": round(float(prices.loc[start]), 0),
            "spend_inr_median": q([r["stats"]["spent_inr"] for r in rs], 50),
            "mg_disbursed_median": q([r["mg_disbursed"] for r in rs], 50),
            "cost_per_day7_saver_median": q([r["honest"]["cost_per_day7_saver_inr"] for r in rs], 50),
        }
    mg = [v["mg_disbursed_median"] for v in out.values()]
    sp = [v["spend_inr_median"] for v in out.values()]
    out["_spread"] = {"mg_max_over_min": round(max(mg) / min(mg), 2), "inr_max_over_min": round(max(sp) / min(sp), 2)}
    return out


def e4(cost_per_saver: float) -> dict:
    """Year-one margin per day-7 saver = take * daily * (9 + p30 * active_days_after_30), where active days after day 30
    follow monthly churn c among retained: 30 * sum_{m=0..10} (1-c)^m. Break-even p30 solves margin = cost."""
    daily = DEFAULT.economics.autosave_inr_per_day
    grid = {}
    for take in (0.015, 0.02, 0.03):
        for c in (0.05, 0.10, 0.15):
            active = 30 * sum((1 - c) ** m for m in range(11))
            per_retained = take * daily * active
            base = take * daily * 9
            be = (cost_per_saver - base) / per_retained
            grid[f"take={take:.3f},monthly_churn={c:.2f}"] = {
                "year1_margin_per_retained_saver_inr": round(per_retained, 1),
                "breakeven_day30_retention": round(be, 3) if be <= 1 else None,
                "margin_at_p30_0.35_inr": round(base + 0.35 * per_retained, 1),
            }
    return {"cost_per_saver_used": cost_per_saver, "grid": grid}


def e5(prices, seeds=10) -> dict:
    out = {}
    for cost in (50, 100, 150, 200, 300):
        rs = run_many("base", DEFAULT, seeds, attack=Attack("full_identity", identity_cost_inr=cost), prices=prices)
        out[str(cost)] = {"attacker_net_inr_median": q([r["attack"]["attacker_net_inr"] for r in rs], 50),
                          "reward_paid_inr_median": q([r["attack"]["reward_paid_inr"] for r in rs], 50)}
    xs = [(int(k), v["attacker_net_inr_median"]) for k, v in out.items()]
    (x0, y0), (x1, y1) = xs[0], xs[-1]
    out["_breakeven_identity_cost_inr"] = round(x0 + (0 - y0) * (x1 - x0) / (y1 - y0), 0)
    return out


def main() -> dict:
    prices = load_prices()
    res = {"e1_funnel": e1(prices)}
    res["e2_attacks"] = e2(prices)
    res["e3_price_paths"] = e3(prices)
    res["e4_breakeven"] = e4(res["e1_funnel"]["base"]["cost_per_day7_saver_median"])
    res["e5_farming_economics"] = e5(prices)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    print(json.dumps({"e1": r["e1_funnel"], "e3_spread": r["e3_price_paths"]["_spread"], "e5_be": r["e5_farming_economics"]["_breakeven_identity_cost_inr"]}, indent=1))
