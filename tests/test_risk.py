from giftagram.config import RiskPolicy
from giftagram.risk import Identity, RiskBook

S = Identity("p-sender", "d-sender", "b-sender")


def ident(n):
    return Identity(f"p{n}", f"d{n}", f"b{n}")


def test_clean_claim_passes():
    rb = RiskBook()
    assert rb.check_claim(S, ident(1), "p1", "2026-12-01") is None


def test_each_self_gift_signal_is_caught():
    rb = RiskBook()
    assert rb.check_claim(S, Identity("p-sender", "d1", "b1"), "p-sender", "d") == "self_gift_phone"
    assert rb.check_claim(S, Identity("p1", "d-sender", "b1"), "p1", "d") == "self_gift_device"
    assert rb.check_claim(S, Identity("p1", "d1", "b-sender"), "p1", "d") == "self_gift_bank"


def test_claim_must_come_from_the_gifted_phone():
    assert RiskBook().check_claim(S, ident(1), "p999", "d") == "phone_mismatch"


def test_one_reward_per_device_and_bank():
    rb = RiskBook()
    rb.commit_claim(ident(1), "d")
    assert rb.check_claim(S, Identity("p2", "d1", "b2"), "p2", "d") == "device_reused"
    assert rb.check_claim(S, Identity("p2", "d2", "b1"), "p2", "d") == "bank_reused"
    assert rb.check_claim(S, Identity("p1", "d2", "b2"), "p1", "d") == "phone_reused"


def test_policy_can_disable_a_rule():
    rb = RiskBook(RiskPolicy(one_reward_per_bank_account=False))
    rb.commit_claim(ident(1), "d")
    assert rb.check_claim(S, Identity("p2", "d2", "b1"), "p2", "d") is None


def test_device_velocity_cap():
    rb = RiskBook(RiskPolicy(one_reward_per_device=False, max_gifts_per_device_per_day=2))
    for i in range(2):
        rb.commit_claim(Identity(f"p{i}", "dX", f"b{i}"), "d")
    assert rb.check_claim(S, Identity("p9", "dX", "b9"), "p9", "d") == "device_velocity"
