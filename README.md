# Gift-a-Gram (Sone ka Shagun)

A referral program for [HabitGold](https://habitgold.com) (24K digital gold savings, India), built for the
HabitGold Growth Hiring Challenge, Problem Statement 2, and implemented end to end:
**real public data → analysis → engine → simulation → 3-slide deck**.

> Don't ask a friend to join an app. Gift them ₹100 of gold with your name on it.

## What is real and what is assumed

| Real, collected from public sources | Assumed (no HabitGold internal data exists for an applicant) |
|---|---|
| 365-day gold price series that habitgold.com/gold-rates loads (`data/raw/`) | Funnel rates (claim, first buy, day-7, day-30), swept low/base/high |
| 57 public Play Store reviews, reviewer names dropped | Participation, net take rate, spread, attacker costs |
| HabitGold's T&C, store listings, SEBI and court coverage (`docs/`) | Whether SafeGold can credit gold to an unregistered number |

Every assumption lives in `src/giftagram/config.py` with its source or an `ASSUMPTION` tag. Nothing here is a measured
HabitGold CAC, viral coefficient or ROI.

## How it works

1. A saver with ≥₹500 lifetime buys gifts a friend (≤3 per month) on an occasion, from their own WhatsApp.
2. The friend claims within 7 days and sees ₹100 waiting. Rewards unlock with behaviour: ₹40 on the first self-funded
   buy, ₹20 at autosave debits 3/6/9; the sender gets ₹30 at the friend's 7th debit. Maximum ₹130 per converted gift.
3. Rewards are rupee-denominated, locked 30 days, and paid from a capped wallet with a budget kill-switch.

## Code map

| Module | Purpose |
|---|---|
| `scripts/fetch_data.py` | Fetch the public price history and Play reviews, write a sha256 manifest |
| `prices.py`, `reviews.py`, `analysis.py` | Real-data analysis (price risk, review themes) |
| `ledger.py` | Append-only double-entry SQLite ledger, idempotency keys, reversals |
| `risk.py`, `engine.py` | Eligibility/fraud rules; gift state machine, payouts, kill-switch, clawback |
| `simulate.py`, `experiments.py` | Monte Carlo that drives the real engine; five experiments |
| `report.py`, `mockups.py` | Figures, concept mockups, `outputs/RESULTS.md` |
| `deck/build.js` | Builds the editable 3-slide PPTX (pptxgenjs) from the JSON outputs; PDF exported from it |

Reproduce: `pip install -e ".[dev]"`, `pytest`, then `python scripts/fetch_data.py` (needs Playwright + Chromium),
`python -m giftagram.reviews`, `python -m giftagram.analysis`, `python -m giftagram.experiments`,
`python -m giftagram.report`, `python -m giftagram.mockups`, then `cd deck && npm install && NODE_PATH=$PWD/node_modules node build.js` (needs the pptx skill's `apply_theme.js`; export the PDF from PowerPoint).

## Design defects the simulation found (and the fixes)

- A cost-per-saver trigger measured on cumulative spend tripped falsely early in healthy campaigns (rewards are
  front-loaded). It now uses a cohort matured 14+ days.
- A cheap naive farm pushed the global flag rate over 10% and paused the program for honest users. A high flag rate now
  triggers a PAN step-up on new gifts, and a sender whose claim hits a fraud rule is suspended.
- A PAN check on only the last ₹20 tranche barely deters farming; on all rewards it does, but costs honest users about
  29% of day-7 savers, so it is a step-up, not the default.
- An earlier reading that "is this a scam?" dominates reviews was not supported: 2 of 57 reviews mention fraud.

## Limits

- Funnel rates are assumptions, and the 120-day net is negative in every scenario; year-one payback is thin and needs
  day-30 retention of roughly a third (see below).
- Price-loss analysis assumes the displayed price excludes GST. Reviews are from existing users, 26% on one day.
- The simulator models three farmer types, not an adaptive adversary. The ledger's trial balance is a structural check, not tamper detection.
- Legal points (BUDS Act exposure, ASCI wording, GST on gifted gold) need counsel; none is settled here.


## Real data
- Price series 2025-12-11 to 2026-12-10: Rs 13,370 to Rs 13,228/g, peak Rs 18,437, max drawdown -31.59%, worst 30-day change -14.97%.
- Daily-SIP saver in loss on 94% of start dates after 30 days (base 4% spread + 3% GST; assumes displayed price excludes GST).
- 57 public Play reviews: ease of use 46%, fraud 2 reviews, referral 1 review; 26% posted on one day, 42% are 5 words or fewer.

## Funnel and cost (50 seeds, engine-driven)
| | low | base | high |
|---|---|---|---|
| gifts sent (median) | 131 | 270 | 523 |
| claimed per 100 sent | 26.0 | 41.4 | 54.0 |
| first buy per 100 sent | 12.2 | 24.1 | 37.4 |
| day-7 savers per 100 sent | 8.4 | 17.1 | 28.2 |
| cost per day-7 saver, Rs (p5 / median / p95) | 136 / 150 / 178 | 142 / 152 / 165 | 141 / 145 / 150 |
| runs hitting the 80% budget cap | 0% | 0% | 84% |
| realised margin in 120 days, Rs (median) | 677 | 4365 | 16405 |
| net after reward spend in 120 days, Rs | -870 | -2421 | -4985 |

**Payback is thin.** The 120-day net is negative in every scenario. Year-one margin per day-7 saver is about Rs 162 (2% take, 35% day-30 retention, 10% monthly churn) against a cost of Rs 152; break-even day-30 retention is 32% (45% at a 1.5% take rate, 20% at 3%).

## Fraud (20 farmers x 3 fake gifts, Rs paid out)
| attacker | no reuse checks | design rules | + PAN last tranche | + PAN all rewards |
|---|---|---|---|---|
| naive | 0 | 0 | 0 | 0 |
| device_farm | 7800 | 2210 | 1950 | 520 |
| full_identity | 7800 | 7800 | 6820 | 1560 |

- Rules alone do not stop farmers who bring a distinct phone, device and bank per fake account. A farm is profitable only if a fake identity costs less than about Rs 86 (assumption-driven).
- PAN on all rewards cuts that payout but also cuts honest day-7 savers from 48 to 34. Use it as a step-up when the flag rate trips, not as the default.

## Rewards in rupees, not milligrams
- Over 12 start months of the real series the same campaign disburses 1.22x more milligrams in its highest month than its lowest, while rupee spend is constant (1.0x).
