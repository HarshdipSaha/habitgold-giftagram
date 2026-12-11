"""Real HabitGold gold price series (Rs per gram) and rupee <-> milligram conversion."""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

import pandas as pd

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "gold_price_history_365d.json"


def load_prices(path: Path | str = DEFAULT_PATH) -> pd.Series:
    """Daily price in Rs/g indexed by date. Raises if the file has gaps or non-positive prices."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    df = pd.DataFrame(raw["data"])
    s = pd.Series(df["price"].astype(float).values, index=pd.to_datetime(df["date"]), name="inr_per_gram")
    s = s.sort_index()
    if (s <= 0).any():
        raise ValueError("non-positive price in series")
    full = pd.date_range(s.index.min(), s.index.max(), freq="D")
    if len(full) != len(s):
        s = s.reindex(full).ffill()
    return s


def price_on(prices: pd.Series, d: date | datetime | str) -> float:
    """Price on a date; dates after the end use the last price, before the start use the first."""
    ts = pd.Timestamp(d).normalize()
    if ts <= prices.index[0]:
        return float(prices.iloc[0])
    if ts >= prices.index[-1]:
        return float(prices.iloc[-1])
    return float(prices.loc[ts])


def inr_to_mg(inr: float, price_per_gram: float) -> float:
    return inr / price_per_gram * 1000.0


def mg_to_inr(mg: float, price_per_gram: float) -> float:
    return mg / 1000.0 * price_per_gram
