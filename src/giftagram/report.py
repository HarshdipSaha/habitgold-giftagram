"""Build figures and outputs/RESULTS.md from the JSON outputs. Run: python -m giftagram.report"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .prices import load_prices  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
FIG = OUT / "figures"
GOLD, INK, GREY, RED, GREEN = "#B8860B", "#1f2933", "#9aa5b1", "#c0392b", "#2e7d32"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 11,
                     "axes.titleweight": "bold", "figure.dpi": 140})


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / name)
    plt.close(fig)


def fig_price(prices, pa):
    fig, ax = plt.subplots(figsize=(6.4, 3))
    ax.plot(prices.index, prices.values, color=GOLD, lw=1.8)
    ax.axhline(prices.iloc[-1], color=GREY, ls=":", lw=1)
    s = pa["price_stats"]
    ax.set_title(f"HabitGold gold price, Rs/g: peak {s['max']:,.0f}, max drawdown {s['max_drawdown_pct']:.0f}%")
    ax.set_ylabel("Rs per gram")
    _save(fig, "price_series.png")


def fig_underwater(pa):
    h = ["7", "30", "90", "180"]
    fig, ax = plt.subplots(figsize=(6.4, 3))
    w = 0.26
    for i, (k, c) in enumerate((("low", GREY), ("base", GOLD), ("high", RED))):
        v = [pa["sip_underwater"][k]["by_horizon_days"][x]["share_in_loss"] * 100 for x in h]
        ax.bar(np.arange(4) + (i - 1) * w, v, w, color=c, label=f"spread {pa['sip_underwater'][k]['spread']*100:.1f}%")
    ax.set_xticks(range(4), [f"{x} days" for x in h])
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("% of start dates in loss")
    ax.set_title("Daily-SIP saver below amount paid, after 3% GST + spread")
    ax.legend(frameon=False, ncol=3, loc="upper center", fontsize=8)
    _save(fig, "sip_underwater.png")


def fig_funnel(ex):
    st = ["claimed", "first_buy", "day7_savers"]
    lab = ["claimed", "first buy", "day-7 saver"]
    fig, ax = plt.subplots(figsize=(6.4, 3))
    w = 0.26
    for i, (k, c) in enumerate((("low", GREY), ("base", GOLD), ("high", GREEN))):
        v = [ex["e1_funnel"][k]["per_100_gifts_sent"][s] for s in st]
        b = ax.bar(np.arange(3) + (i - 1) * w, v, w, color=c, label=k)
        ax.bar_label(b, fmt="%.0f", fontsize=8)
    ax.set_xticks(range(3), lab)
    ax.set_ylabel("per 100 gifts sent")
    ax.set_title("Funnel per 100 gifts (assumed rates, simulated through the engine)")
    ax.legend(frameon=False)
    _save(fig, "funnel.png")


def fig_cost(ex):
    fig, ax = plt.subplots(figsize=(6.4, 3))
    for i, k in enumerate(("low", "base", "high")):
        e = ex["e1_funnel"][k]
        ax.errorbar(i, e["cost_per_day7_saver_median"],
                    yerr=[[e["cost_per_day7_saver_median"] - e["cost_per_day7_saver_p5"]], [e["cost_per_day7_saver_p95"] - e["cost_per_day7_saver_median"]]],
                    fmt="o", color=INK, capsize=5)
    ax.axhspan(100, 150, color=GOLD, alpha=0.15)
    ax.text(2.45, 125, "target Rs 100-150", ha="right", color=GOLD, fontsize=8)
    ax.axhline(ex["e4_breakeven"]["grid"]["take=0.020,monthly_churn=0.10"]["margin_at_p30_0.35_inr"], color=GREEN, ls="--", lw=1,
               label="year-1 margin per day-7 saver (2% take, 35% day-30 retention)")
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    ax.set_xticks(range(3), ["low", "base", "high"])
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(100, 190)
    ax.set_ylabel("Rs per day-7 saver (median, p5-p95)")
    ax.set_title("Cost per day-7 saver vs margin: payback is thin")
    _save(fig, "cost_per_saver.png")


def fig_attacks(ex):
    kinds = ["naive", "device_farm", "full_identity"]
    defs = [("standard_referral_no_identity_checks", GREY, "no reuse checks (self-gift check only)"),
            ("design_rules_only", GOLD, "design rules"),
            ("design_plus_pan_final_tranche", "#6b7b8c", "+ PAN on last Rs 20"),
            ("design_plus_pan_all_rewards", GREEN, "+ PAN on all rewards")]
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    w = 0.2
    for i, (key, c, lab) in enumerate(defs):
        v = [ex["e2_attacks"][k][key]["fraud_reward_paid_inr"] for k in kinds]
        ax.bar(np.arange(3) + (i - 1.5) * w, v, w, color=c, label=lab)
    ax.set_xticks(range(3), ["naive farm", "device farm", "full-identity farm"])
    ax.set_ylabel("Rs of rewards paid to 60 fake gifts")
    ax.set_title("What farmers extract under each defence (20 farmers x 3 gifts)")
    ax.set_ylim(0, 9000)
    ax.text(0, 250, "0 (blocked by\nself-gift rules)", ha="center", fontsize=8, color=INK)
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    _save(fig, "attacks.png")


def fig_breakeven(ex):
    fig, ax = plt.subplots(figsize=(6.4, 3))
    ch = [0.05, 0.10, 0.15]
    for take, c in ((0.015, RED), (0.02, GOLD), (0.03, GREEN)):
        v = [ex["e4_breakeven"]["grid"][f"take={take:.3f},monthly_churn={x:.2f}"]["breakeven_day30_retention"] * 100 for x in ch]
        ax.plot([x * 100 for x in ch], v, "o-", color=c, label=f"net take {take*100:.1f}%")
    ax.axhspan(25, 45, color=GREY, alpha=0.2)
    ax.text(5.1, 46, "assumed day-30 retention 25-45%", fontsize=8, color=INK)
    ax.set_xlabel("monthly churn after day 30 (%)")
    ax.set_ylabel("break-even day-30 retention (%)")
    ax.set_title("Year-one break-even retention at Rs 152 cost per saver")
    ax.legend(frameon=False, fontsize=8)
    _save(fig, "breakeven.png")


def fig_mg(ex):
    d = {k: v for k, v in ex["e3_price_paths"].items() if not k.startswith("_")}
    xs = list(d)
    fig, ax = plt.subplots(figsize=(6.4, 3))
    ax.bar(range(len(xs)), [v["mg_disbursed_median"] for v in d.values()], color=GOLD)
    ax.set_xticks(range(len(xs)), [x[2:7] for x in xs], rotation=45, fontsize=7)
    ax.set_ylabel("mg of gold disbursed")
    ax2 = ax.twinx()
    ax2.plot(range(len(xs)), [v["spend_inr_median"] for v in d.values()], color=INK, marker="o", ms=3)
    ax2.set_ylim(0, max(v["spend_inr_median"] for v in d.values()) * 1.3)
    ax2.set_ylabel("Rs spent (line)")
    ax.set_title("Same campaign, 12 start months: Rs flat, milligrams float")
    _save(fig, "mg_vs_inr.png")


def fig_reviews():
    rv = json.loads((OUT / "review_themes.json").read_text(encoding="utf-8"))
    items = sorted(rv["themes"].items(), key=lambda kv: kv[1]["share"])
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.barh([k.replace("_", " ") for k, _ in items], [v["share"] * 100 for _, v in items], color=GOLD)
    ax.set_xlabel(f"% of {rv['data_quality']['n_reviews']} public Play reviews")
    ax.set_title("What reviewers talk about (keyword tagging)")
    _save(fig, "review_themes.png")


def results_md(ex, pa, rv) -> str:
    b, lo, hi = ex["e1_funnel"]["base"], ex["e1_funnel"]["low"], ex["e1_funnel"]["high"]
    ps = pa["price_stats"]
    e2 = ex["e2_attacks"]
    g = ex["e4_breakeven"]["grid"]
    be = g["take=0.020,monthly_churn=0.10"]
    lines = [
        "# Results (auto-generated by `python -m giftagram.report`)",
        "",
        "All funnel rates are **assumptions** (see `config.py`); prices and reviews are **real public data**.",
        "",
        "## Real data",
        f"- Price series {ps['start']} to {ps['end']}: Rs {ps['first']:,.0f} to Rs {ps['last']:,.0f}/g, peak Rs {ps['max']:,.0f}, "
        f"max drawdown {ps['max_drawdown_pct']}%, worst 30-day change {ps['worst_30d_change_pct']}%.",
        f"- Daily-SIP saver in loss on {pa['sip_underwater']['base']['by_horizon_days']['30']['share_in_loss']*100:.0f}% of start dates after 30 days "
        f"(base 4% spread + 3% GST; assumes displayed price excludes GST).",
        f"- {rv['data_quality']['n_reviews']} public Play reviews: ease of use {rv['themes']['ease_of_use']['share']*100:.0f}%, "
        f"fraud {rv['themes']['trust_fear']['count']} reviews, referral {rv['themes']['referral']['count']} review; "
        f"{rv['data_quality']['share_on_top_day']*100:.0f}% posted on one day, {rv['data_quality']['share_short']*100:.0f}% are 5 words or fewer.",
        "",
        "## Funnel and cost (50 seeds, engine-driven)",
        "| | low | base | high |", "|---|---|---|---|",
        f"| gifts sent (median) | {lo['sent']:.0f} | {b['sent']:.0f} | {hi['sent']:.0f} |",
        f"| claimed per 100 sent | {lo['per_100_gifts_sent']['claimed']} | {b['per_100_gifts_sent']['claimed']} | {hi['per_100_gifts_sent']['claimed']} |",
        f"| first buy per 100 sent | {lo['per_100_gifts_sent']['first_buy']} | {b['per_100_gifts_sent']['first_buy']} | {hi['per_100_gifts_sent']['first_buy']} |",
        f"| day-7 savers per 100 sent | {lo['per_100_gifts_sent']['day7_savers']} | {b['per_100_gifts_sent']['day7_savers']} | {hi['per_100_gifts_sent']['day7_savers']} |",
        f"| cost per day-7 saver, Rs (p5 / median / p95) | {lo['cost_per_day7_saver_p5']:.0f} / {lo['cost_per_day7_saver_median']:.0f} / {lo['cost_per_day7_saver_p95']:.0f} | "
        f"{b['cost_per_day7_saver_p5']:.0f} / {b['cost_per_day7_saver_median']:.0f} / {b['cost_per_day7_saver_p95']:.0f} | "
        f"{hi['cost_per_day7_saver_p5']:.0f} / {hi['cost_per_day7_saver_median']:.0f} / {hi['cost_per_day7_saver_p95']:.0f} |",
        f"| runs hitting the 80% budget cap | {lo['share_runs_budget_paused']:.0%} | {b['share_runs_budget_paused']:.0%} | {hi['share_runs_budget_paused']:.0%} |",
        f"| realised margin in 120 days, Rs (median) | {lo['margin_120d_inr_median']:.0f} | {b['margin_120d_inr_median']:.0f} | {hi['margin_120d_inr_median']:.0f} |",
        f"| net after reward spend in 120 days, Rs | {lo['net_120d_inr_median']:.0f} | {b['net_120d_inr_median']:.0f} | {hi['net_120d_inr_median']:.0f} |",
        "",
        f"**Payback is thin.** The 120-day net is negative in every scenario. Year-one margin per day-7 saver is about Rs {be['margin_at_p30_0.35_inr']:.0f} "
        f"(2% take, 35% day-30 retention, 10% monthly churn) against a cost of Rs {ex['e4_breakeven']['cost_per_saver_used']:.0f}; "
        f"break-even day-30 retention is {be['breakeven_day30_retention']*100:.0f}% (45% at a 1.5% take rate, 20% at 3%).",
        "",
        "## Fraud (20 farmers x 3 fake gifts, Rs paid out)",
        "| attacker | no reuse checks | design rules | + PAN last tranche | + PAN all rewards |", "|---|---|---|---|---|",
    ]
    for k in ("naive", "device_farm", "full_identity"):
        r = e2[k]
        lines.append(f"| {k} | {r['standard_referral_no_identity_checks']['fraud_reward_paid_inr']:.0f} | {r['design_rules_only']['fraud_reward_paid_inr']:.0f} | "
                     f"{r['design_plus_pan_final_tranche']['fraud_reward_paid_inr']:.0f} | {r['design_plus_pan_all_rewards']['fraud_reward_paid_inr']:.0f} |")
    h = e2["honest_cost_of_pan_all_rewards"]
    lines += ["",
              f"- Rules alone do not stop farmers who bring a distinct phone, device and bank per fake account. A farm is profitable only if a fake identity costs less than about "
              f"Rs {ex['e5_farming_economics']['_breakeven_identity_cost_inr']:.0f} (assumption-driven).",
              f"- PAN on all rewards cuts that payout but also cuts honest day-7 savers from {h['day7_savers_no_gate']:.0f} to {h['day7_savers_with_gate']:.0f}. "
              "Use it as a step-up when the flag rate trips, not as the default.",
              "",
              "## Rewards in rupees, not milligrams",
              f"- Over 12 start months of the real series the same campaign disburses {ex['e3_price_paths']['_spread']['mg_max_over_min']}x more milligrams in its "
              f"highest month than its lowest, while rupee spend is constant ({ex['e3_price_paths']['_spread']['inr_max_over_min']}x).",
              ""]
    return "\n".join(lines)


def main() -> None:
    prices = load_prices()
    ex = json.loads((OUT / "experiments.json").read_text(encoding="utf-8"))
    pa = json.loads((OUT / "price_analysis.json").read_text(encoding="utf-8"))
    rv = json.loads((OUT / "review_themes.json").read_text(encoding="utf-8"))
    fig_price(prices, pa); fig_underwater(pa); fig_funnel(ex); fig_cost(ex); fig_attacks(ex)
    fig_breakeven(ex); fig_mg(ex); fig_reviews()
    (OUT / "RESULTS.md").write_text(results_md(ex, pa, rv), encoding="utf-8")
    print("wrote", sorted(p.name for p in FIG.glob("*.png")), "and RESULTS.md")


if __name__ == "__main__":
    main()
