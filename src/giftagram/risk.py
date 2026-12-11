"""Eligibility and fraud rules for gift claims. Pure rules over identity signals, no money handling.

Signals (hashed upstream): phone, device id, and the bank account behind the UPI VPA (several VPAs can map
to one account). Rule of thumb from the design: make a fake account cost more than the reward.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .config import RiskPolicy


@dataclass(frozen=True)
class Identity:
    phone: str
    device: str
    bank: str


class RiskBook:
    """Remembers who has already received a reward and returns a rejection reason for a new claim, or None."""

    def __init__(self, policy: RiskPolicy | None = None) -> None:
        self.policy = policy or RiskPolicy()
        self.rewarded_phones: set[str] = set()
        self.rewarded_devices: set[str] = set()
        self.rewarded_banks: set[str] = set()
        self.device_claims_by_day: Counter[tuple[str, str]] = Counter()

    def check_claim(self, sender: Identity, claimant: Identity, gift_phone: str, day: str) -> str | None:
        p = self.policy
        if claimant.phone != gift_phone:
            return "phone_mismatch"
        if claimant.phone == sender.phone:
            return "self_gift_phone"
        if claimant.device == sender.device:
            return "self_gift_device"
        if claimant.bank == sender.bank:
            return "self_gift_bank"
        if p.one_reward_per_phone and claimant.phone in self.rewarded_phones:
            return "phone_reused"
        if p.one_reward_per_device and claimant.device in self.rewarded_devices:
            return "device_reused"
        if p.one_reward_per_bank_account and claimant.bank in self.rewarded_banks:
            return "bank_reused"
        if self.device_claims_by_day[(claimant.device, day)] >= p.max_gifts_per_device_per_day:
            return "device_velocity"
        return None

    def commit_claim(self, claimant: Identity, day: str) -> None:
        self.rewarded_phones.add(claimant.phone)
        self.rewarded_devices.add(claimant.device)
        self.rewarded_banks.add(claimant.bank)
        self.device_claims_by_day[(claimant.device, day)] += 1
