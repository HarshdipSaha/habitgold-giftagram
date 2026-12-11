import pytest

from giftagram.ledger import FUNDING, WALLET, InsufficientFunds, Ledger

PX = 13_000.0


def funded(amount=1000):
    lg = Ledger()
    lg.fund_wallet(amount, "2026-12-01", PX)
    return lg


def test_post_moves_value_and_is_idempotent():
    lg = funded()
    assert lg.post("r1", "2026-12-02", WALLET, "user:a:locked", 40, PX)
    assert not lg.post("r1", "2026-12-02", WALLET, "user:a:locked", 40, PX)   # replay is a no-op
    assert lg.balance(WALLET).inr == 960
    assert lg.balance("user:a:locked").inr == 40
    assert lg.balance("user:a:locked").mg == pytest.approx(40 / PX * 1000)


def test_trial_balance_zero_and_all_balances_net_to_zero():
    lg = funded()
    lg.post("r1", "t", WALLET, "user:a:locked", 40, PX)
    lg.post("r2", "t", "user:a:locked", "user:a:available", 40, PX)
    assert lg.trial_balance() == 0
    total = sum(lg.balance(a).inr for a in [FUNDING, WALLET, "user:a:locked", "user:a:available"])
    assert total == pytest.approx(0)


def test_wallet_cannot_go_negative():
    lg = funded(50)
    with pytest.raises(InsufficientFunds):
        lg.post("r1", "t", WALLET, "user:a:locked", 60, PX)
    assert lg.balance(WALLET).inr == 50


def test_reversal_restores_balances_and_is_idempotent():
    lg = funded()
    lg.post("r1", "t", WALLET, "user:a:locked", 40, PX)
    assert lg.reverse("r1", "r1:rev", "t2")
    assert not lg.reverse("r1", "r1:rev", "t2")
    assert lg.balance(WALLET).inr == 1000
    assert lg.balance("user:a:locked").inr == 0
    with pytest.raises(KeyError):
        lg.reverse("nope", "x", "t")


def test_invalid_postings_rejected():
    lg = funded()
    with pytest.raises(ValueError):
        lg.post("x", "t", WALLET, WALLET, 10, PX)
    with pytest.raises(ValueError):
        lg.post("y", "t", WALLET, "user:a:locked", 0, PX)

