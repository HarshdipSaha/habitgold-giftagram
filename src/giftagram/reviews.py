"""Theme analysis of HabitGold's public Play Store reviews (data/raw/play_reviews.json).

Keyword-rule tagging, deliberately simple and auditable. Star ratings are not in the scraped text, so
'complaint' is inferred from the developer replying with an apology. n is small (tens of reviews): treat the
output as directional evidence for design decisions, not as a survey.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PATH = ROOT / "data" / "raw" / "play_reviews.json"
OUT_PATH = ROOT / "outputs" / "review_themes.json"

THEMES: dict[str, str] = {
    "ease_of_use": r"\b(easy|simple|smooth|intuitive|user[- ]?friendly|interface|navigate|clean|seamless|\bui\b)",
    "support": r"(support|customer care|reached out|24\s*[x×]\s*7)",
    "coin_delivery": r"(\bcoin|deliver)",
    "price": r"\b(price|prices|rate|rates|competitive|lower than)\b",
    "occasion_gifting": r"(dhanteras|parents|wedding|festiv|gift|diwali|rakhi)",
    "referral": r"\brefer",
    "trust_fear": r"(fraud|fruad|scam|cheat|loot|paisa nahi|99999%)",
    "tech_security": r"(\botp\b|login|bug|dev team|architect|backend|retries)",
    "missing_payment_method": r"(wallet|amazon pay)",
}
HINGLISH = r"\b(aap|hai|nahi|nahin|paisa|bhut|aachi|karne|ke liye|bachane|sell karne|aya)\b"


def parse_date(s: str) -> pd.Timestamp:
    return pd.to_datetime(s.strip(), format="%d %B %Y", errors="coerce")


def load_reviews(path: Path | str = DEFAULT_PATH) -> pd.DataFrame:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    df = pd.DataFrame(raw["reviews"])
    df["date"] = df["date"].map(parse_date)
    df["text"] = df["text"].fillna("").str.strip()
    df["words"] = df["text"].str.split().str.len()
    return df


def tag(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    low = df["text"].str.lower()
    for name, pat in THEMES.items():
        df[name] = low.str.contains(pat, regex=True)
    df["hinglish"] = low.str.contains(HINGLISH, regex=True)
    df["complaint"] = df["dev_reply"].fillna("").str.lower().str.contains("sorry") | df["trust_fear"]
    return df


def data_quality(df: pd.DataFrame) -> dict:
    by_day = df["date"].value_counts()
    return {
        "n_reviews": int(len(df)),
        "short_reviews_le_5_words": int((df["words"] <= 5).sum()),
        "share_short": round(float((df["words"] <= 5).mean()), 3),
        "top_day": str(by_day.index[0].date()),
        "top_day_count": int(by_day.iloc[0]),
        "share_on_top_day": round(float(by_day.iloc[0] / len(df)), 3),
        "date_min": str(df["date"].min().date()),
        "date_max": str(df["date"].max().date()),
    }


def summarize(df: pd.DataFrame, quote_words: int = 22) -> dict:
    t = tag(df)
    out = {"data_quality": data_quality(t), "themes": {}}
    for name in THEMES:
        sub = t[t[name]]
        ex = sub.sort_values("helpful", ascending=False)["text"].head(2).tolist()
        out["themes"][name] = {
            "count": int(len(sub)),
            "share": round(float(len(sub) / len(t)), 3),
            "examples": [" ".join(e.split()[:quote_words]) for e in ex],
        }
    out["hinglish_count"] = int(t["hinglish"].sum())
    out["complaints"] = {
        "count": int(t["complaint"].sum()),
        "with_developer_apology": int(t["dev_reply"].fillna("").str.lower().str.contains("sorry").sum()),
    }
    return out


def main() -> dict:
    res = summarize(load_reviews())
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: v for k, v in r.items() if k != "themes"}, indent=1))
    for k, v in r["themes"].items():
        print(f"{k:24s} {v['count']:3d}  {v['share']:.0%}")
