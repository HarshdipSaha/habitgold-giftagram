"""Questions answered from the real 365-day price series.

1. Reward denomination: how much does the rupee cost of a fixed-milligram reward swing over a campaign window?
2. New-saver experience: for a daily-SIP saver, how often is the portfolio below the amount invested after
   GST and the buy/sell spread? (drives whether the app should show grams or rupee P&L in month one.)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DEFAULT, Economics
from .prices import load_prices

OUT = Path(__file__).resolve().parents[2] / "outputs" / "price_analysis.json"


def price_stats(p: pd.Series) -> dict:
    ret = p.pct_change().dropna()
    dd = (p / p.cummax() - 1).min()
    ch30 = p.pct_change(30).dropna()
    return {
        "start": str(p.index[0].date()), "end": str(p.index[-1].date()), "days": int(len(p)),
        "first": round(float(p.iloc[0]), 2), "last": round(float(p.iloc[-1]), 2),
        "min": round(float(p.min()), 2), "max": round(float(p.max()), 2),
        "return_365d_pct": round(float(p.iloc[-1] / p.iloc[0] - 1) * 100, 2),
        "last_30d_change_pct": round(float(p.iloc[-1] / p.iloc[-31] - 1) * 100, 2),
        "daily_vol_pct": round(float(ret.std()) * 100, 3),
        "max_drawdown_pct": round(float(dd) * 100, 2),
        "worst_30d_change_pct": round(float(ch30.min()) * 100, 2),
        "best_30d_change_pct": round(float(ch30.max()) * 100, 2),
    }


def reward_cost_swing(p: pd.Series, reward_inr: float = 130.0, window: int = 30) -> dict:
    """If the reward is promised as a fixed milligram amount (priced at the window start), how far can the
    rupee cost move by the time it is paid `window` days later? Compare with a rupee-denominated reward (0%)."""
    start = p.iloc[:-window].values
    end = p.iloc[window:].values
    mg = reward_inr / start * 1000.0
    cost_end = mg * end / 1000.0
    delta = cost_end / reward_inr - 1
    return {
        "reward_inr": reward_inr, "window_days": window,
        "mg_denominated_cost_change_pct": {
            "p5": round(float(np.percentile(delta, 5)) * 100, 2),
            "median": round(float(np.median(delta)) * 100, 2),
            "p95": round(float(np.percentile(delta, 95)) * 100, 2),
            "worst": round(float(delta.max()) * 100, 2),
        },
        "rupee_denominated_cost_change_pct": 0.0,
    }


def sip_underwater(p: pd.Series, econ: Economics = DEFAULT.economics, inr_per_day: float = 100.0,
                   horizons=(7, 30, 90, 180)) -> dict:
    """Share of possible start dates where a daily-SIP saver would get back < what they paid if they sold at the
    horizon. Assumes the price series is the displayed price; GST is added on the purchase; the spread is taken
    on sale. Reported for low/base/high spread."""
    prices = p.values
    res: dict = {}
    for label, spread in (("low", econ.spread_low), ("base", econ.spread_base), ("high", econ.spread_high)):
        row = {}
        for h in horizons:
            losses, pnl = [], []
            for s in range(0, len(prices) - h):
                buy_px = prices[s : s + h]
                grams = (inr_per_day / (1 + econ.gst)) / buy_px
                invested = inr_per_day * h
                value = grams.sum() * prices[s + h] * (1 - spread)
                pnl.append(value / invested - 1)
                losses.append(value < invested)
            row[str(h)] = {
                "share_in_loss": round(float(np.mean(losses)), 3),
                "median_pnl_pct": round(float(np.median(pnl)) * 100, 2),
                "n_start_dates": len(losses),
            }
        res[label] = {"spread": spread, "by_horizon_days": row}
    return res


def run() -> dict:
    p = load_prices()
    out = {"price_stats": price_stats(p), "reward_cost_swing": reward_cost_swing(p), "sip_underwater": sip_underwater(p)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
