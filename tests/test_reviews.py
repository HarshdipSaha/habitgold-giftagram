import pandas as pd

from giftagram.reviews import data_quality, load_reviews, parse_date, summarize, tag


def mk(rows):
    df = pd.DataFrame(rows)
    df["date"] = df["date"].map(parse_date)
    df["words"] = df["text"].str.split().str.len()
    return df


def test_real_reviews_load():
    df = load_reviews()
    assert len(df) >= 40
    assert df["date"].notna().all()
    assert not df["text"].str.contains("found this review helpful").any()


def test_theme_tagging():
    df = mk([
        {"date": "8 December 2026", "text": "Ordered a gold coin, free delivery and 24x7 support", "helpful": 0, "dev_reply": None},
        {"date": "9 December 2026", "text": "fraud aap, no option to cancel", "helpful": 0, "dev_reply": "We're sorry about your experience"},
        {"date": "9 December 2026", "text": "refer and earn very low", "helpful": 2, "dev_reply": None},
    ])
    t = tag(df)
    assert t.loc[0, "coin_delivery"] and t.loc[0, "support"]
    assert t.loc[1, "trust_fear"] and t.loc[1, "complaint"]
    assert t.loc[2, "referral"] and not t.loc[2, "complaint"]


def test_data_quality_flags_bursts():
    df = mk([{"date": "27 June 2026", "text": "good", "helpful": 0, "dev_reply": None}] * 3
            + [{"date": "1 July 2026", "text": "a longer genuine review about the app", "helpful": 0, "dev_reply": None}])
    q = data_quality(df)
    assert q["top_day_count"] == 3 and q["share_short"] == 0.75


def test_summary_shares_are_fractions():
    s = summarize(load_reviews())
    assert all(0 <= v["share"] <= 1 for v in s["themes"].values())
    assert s["data_quality"]["n_reviews"] == len(load_reviews())
