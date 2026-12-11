# System design for a referral program

References: Kleppmann, *Designing Data-Intensive Applications* (idempotency, exactly-once processing, event logs); Alex Xu, *System Design Interview Vol. 2* (digital wallet, payment system). Book concepts are from general knowledge. Patterns were cross-checked against engineering write-ups ([referral LLD](https://www.techinterview.org/post/3233471608/lld-referral-service/), [ledger design](https://dev.to/gabrielanhaia/design-a-payment-ledger-idempotent-audit-compliant-reconciles-to-the-cent-59p7)).

## Core concepts

| Concept | Application |
|---|---|
| State machine | `INVITED → CLICKED → INSTALLED → SIGNED_UP → FIRST_BUY → HELD_48H → HABIT_MET → REWARDED`, with `REJECTED` / `EXPIRED` |
| Eligibility separate from issuance | Rules engine decides; a separate worker credits gold |
| Idempotency | Unique key `(campaign, referrer, referee, milestone)` so retries never pay twice |
| Transactional outbox | Write purchase event and outbox row in one DB transaction; relay to queue |
| Double-entry ledger | Reward gold moves from a marketing account to user accounts; reversals are new entries; reconcile daily against SafeGold |
| Attribution | Android App Links + Play Install Referrer, iOS Universal Links, short code and QR as fallback. Firebase Dynamic Links shut down in Aug 2025 |
| Config-driven campaigns | Reward size, trigger, cap, expiry in config for A/B tests, no app release |
| Kill switch and budget cap | Stop issuance automatically if daily spend or fraud rate crosses a threshold |

## Architecture

```
App (share sheet / QR) ──► Link service ──► Attribution (install referrer)
                                                   │
Purchases / autopay events ──► Outbox ──► Queue ──► Referral engine (state machine)
                                                   │
                                          Risk service (rules + device graph)
                                                   │  pass
                                          Reward ledger ──► SafeGold credit
                                                   │
                                          Notifications + analytics
```

## Minimal data model

- `invite(id, referrer_id, code, channel, created_at, expires_at)`
- `referral(id, invite_id, referee_id UNIQUE, state, state_changed_at)`
- `reward(id, referral_id, beneficiary_id, milestone, mg_gold, status, idempotency_key UNIQUE)`
- `pair_streak(referral_id, days_both_saved, last_day)`
- `risk_signal(user_id, device_hash, vpa_hash, bank_hash, ip_prefix, ts)`

## Fraud prevention

| Attack | Control |
|---|---|
| Self-referral with second SIM | One reward per device, UPI VPA and bank account; Play Integrity / App Attest |
| Buy, collect, sell | 48h lock already exists; reward only after N saving days; reward gold sale-locked 30 days |
| Farms and rings | Graph check on shared device/VPA/bank/IP; velocity cap per referrer |
| Emulators, OTP bots | Integrity attestation, OTP rate limits (fix the retry-counter complaint) |
| Autopay set then cancelled | Count **successful debits**, not mandate creation |
| Reward abuse by super-referrers | Monthly cap; manual review above 5 |
| Money laundering | Existing KYC thresholds; no peer-to-peer transfer of gold |

Principle: make fraud unprofitable. If a reward requires several real debits, GST and spread already cost the attacker more than a small gold reward.

## Build order for a small team

1. **Week 0, no code:** manual concierge test with 100 power users over WhatsApp, rewards credited by ops.
2. **MVP:** link + code, state machine in the existing database, a cron job, rules-only fraud checks.
3. **Scale:** queue + outbox, graph-based risk, experiment config.

Kafka and a graph database are unnecessary at 10K installs.
