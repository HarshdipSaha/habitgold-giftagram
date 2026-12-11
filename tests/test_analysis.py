import numpy as np
import pandas as pd
import pytest

from giftagram.analysis import reward_cost_swing, sip_underwater, price_stats
from giftagram.config import Economics


def flat(n=300, px=10_000.0):
    return pd.Series(px, index=pd.date_range("2026-01-01", periods=n))


def test_flat_prices_loss_equals_gst_plus_spread():
    e = Economics(spread_low=0.04, spread_base=0.04, spread_high=0.04)
    r = sip_underwater(flat(), e, horizons=(30,))
    assert r["base"]["by_horizon_days"]["30"]["share_in_loss"] == 1.0
    expected = (1 / 1.03) * (1 - 0.04) - 1
    assert r["base"]["by_horizon_days"]["30"]["median_pnl_pct"] == pytest.approx(expected * 100, abs=0.02)


def test_strong_uptrend_is_profitable():
    p = pd.Series(10_000 * 1.01 ** np.arange(300), index=pd.date_range("2026-01-01", periods=300))
    r = sip_underwater(p, horizons=(90,))
    assert r["base"]["by_horizon_days"]["90"]["share_in_loss"] < 0.2


def test_mg_denominated_reward_drifts_but_rupee_does_not():
    p = pd.Series(np.linspace(10_000, 13_000, 100), index=pd.date_range("2026-01-01", periods=100))
    r = reward_cost_swing(p, 130, 30)
    assert r["mg_denominated_cost_change_pct"]["median"] > 0
    assert r["rupee_denominated_cost_change_pct"] == 0.0


def test_price_stats_keys():
    s = price_stats(flat())
    assert s["max_drawdown_pct"] == 0 and s["return_365d_pct"] == 0
