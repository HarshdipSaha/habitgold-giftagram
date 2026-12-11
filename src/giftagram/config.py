"""All tunable numbers in one place.

Each field says where it comes from. 'ASSUMPTION' means it is a design choice or an estimate made without
HabitGold's internal data; the simulation sweeps those instead of treating them as measured.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RewardPolicy:
    # --- design choices (council verdict, docs/05-council-verdict.md) ---
    recipient_first_buy_inr: int = 40          # ASSUMPTION: released on first self-funded buy
    recipient_tranche_inr: int = 20            # ASSUMPTION: released at each debit count in tranche_debits
    recipient_tranche_debits: tuple[int, ...] = (3, 6, 9)   # 3 x 20 = 60 over autosave days
    sender_inr: int = 30                       # ASSUMPTION: fixed, never a % of any deposit
    sender_debit_milestone: int = 7            # sender paid at recipient's 7th successful autosave debit
    gift_expiry_days: int = 7                  # ASSUMPTION
    sender_min_lifetime_buy_inr: int = 500     # ASSUMPTION: anti-faucet
    sender_monthly_cap: int = 3                # ASSUMPTION
    reward_lock_days: int = 30                 # ASSUMPTION: reward gold unsellable for 30 days
    # --- facts from HabitGold ---
    min_first_buy_inr: int = 10                # habitgold.com FAQ: one-time purchase from Rs 10
    min_autosave_inr: int = 50                 # habitgold.com FAQ: Rs 50/day (Play listing says Rs 100)

    @property
    def recipient_total_inr(self) -> int:
        return self.recipient_first_buy_inr + self.recipient_tranche_inr * len(self.recipient_tranche_debits)

    @property
    def max_cost_per_gift_inr(self) -> int:
        return self.recipient_total_inr + self.sender_inr


@dataclass(frozen=True)
class RiskPolicy:
    one_reward_per_phone: bool = True
    one_reward_per_device: bool = True
    one_reward_per_bank_account: bool = True   # UPI VPAs are grouped by the bank account behind them
    pan_gate: str = "none"                     # 'none' | 'final_tranche' | 'all_rewards': hold rewards until the recipient
                                               # verifies PAN (adds honest-user friction; measured in simulation)
    max_gifts_per_device_per_day: int = 5


@dataclass(frozen=True)
class BudgetPolicy:
    wallet_inr: int = 25_000                   # ASSUMPTION: phase-2 pilot wallet
    pause_at_spend_fraction: float = 0.80
    max_cost_per_day7_saver_inr: int = 250
    min_savers_for_cpa_check: int = 20
    max_flag_rate: float = 0.10
    min_claims_for_flag_check: int = 30


@dataclass(frozen=True)
class Economics:
    gst: float = 0.03                          # HabitGold T&C: 3% GST on purchases
    spread_low: float = 0.025                  # industry range 2.5-6% (third-party blogs, see docs/02)
    spread_base: float = 0.04
    spread_high: float = 0.06
    net_take_rate: float = 0.02                # ASSUMPTION: HabitGold's net share of purchase value
    autosave_inr_per_day: int = 100            # ASSUMPTION: typical daily saver (Play listing example)
    sell_lock_hours: int = 48                  # HabitGold T&C


@dataclass(frozen=True)
class FunnelScenario:
    """Conditional conversion rates. ALL ASSUMPTIONS, swept low/base/high."""
    name: str
    participation: float            # share of eligible senders who send at least one gift in the campaign
    mean_gifts_per_sender: float
    p_claim: float                  # claimed within expiry
    p_first_buy_given_claim: float
    p_day7_given_first_buy: float   # reaches 7 successful autosave debits
    p_day30_given_day7: float       # still autosaving at day 30 (retention guardrail)


SCENARIOS = {
    "low": FunnelScenario("low", 0.05, 1.3, 0.25, 0.48, 0.67, 0.25),
    "base": FunnelScenario("base", 0.09, 1.5, 0.40, 0.60, 0.71, 0.35),
    "high": FunnelScenario("high", 0.15, 1.8, 0.55, 0.69, 0.76, 0.45),
}


@dataclass(frozen=True)
class Population:
    installs: int = 10_000                     # Play listing: 10K+ downloads
    saver_share: float = 0.40                  # ASSUMPTION: share of installs that have bought gold
    eligible_share: float = 0.50               # ASSUMPTION: savers with >= Rs 500 lifetime buys


@dataclass(frozen=True)
class Config:
    rewards: RewardPolicy = field(default_factory=RewardPolicy)
    risk: RiskPolicy = field(default_factory=RiskPolicy)
    budget: BudgetPolicy = field(default_factory=BudgetPolicy)
    economics: Economics = field(default_factory=Economics)
    population: Population = field(default_factory=Population)


DEFAULT = Config()
