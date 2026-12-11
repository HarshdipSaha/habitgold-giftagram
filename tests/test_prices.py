import json

import pandas as pd
import pytest

from giftagram.prices import inr_to_mg, load_prices, mg_to_inr, price_on


def test_real_series_loads_and_is_sane():
    s = load_prices()
    assert len(s) >= 360
    assert s.index.is_monotonic_increasing
    assert (s > 5_000).all() and (s < 30_000).all()   # Rs/g plausibility
    assert s.index.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all()


def test_roundtrip_conversion():
    assert mg_to_inr(inr_to_mg(130, 13228.08), 13228.08) == pytest.approx(130)


def test_130_rupees_is_about_ten_mg_at_current_price():
    assert inr_to_mg(130, 13228.08) == pytest.approx(9.83, abs=0.02)


def test_price_on_clamps_outside_range():
    s = load_prices()
    assert price_on(s, "2100-01-01") == float(s.iloc[-1])
    assert price_on(s, "1999-01-01") == float(s.iloc[0])


def test_gaps_are_forward_filled(tmp_path):
    p = tmp_path / "p.json"
    p.write_text(json.dumps({"data": [{"date": "2026-01-01", "price": "100"}, {"date": "2026-01-03", "price": "110"}]}))
    s = load_prices(p)
    assert len(s) == 3 and s.iloc[1] == 100.0


def test_non_positive_price_rejected(tmp_path):
    p = tmp_path / "p.json"
    p.write_text(json.dumps({"data": [{"date": "2026-01-01", "price": "0"}]}))
    with pytest.raises(ValueError):
        load_prices(p)
