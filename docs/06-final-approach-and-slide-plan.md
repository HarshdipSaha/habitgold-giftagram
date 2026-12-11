# Final approach: Gift-a-Gram (Sone ka Shagun)

Output of research (`01`–`04`) and the LLM council (`05`). This is what goes into the 3-slide PDF. **Every number below is an assumption** unless a source is named; the deck should say so.

## What to do by hand before submitting (I could not do these)

1. **Open the HabitGold app and screenshot the existing Refer & Earn screen.** Note the reward, trigger, cap, share options. The brief tells applicants to explore the app. I could only read the web listings. Update slide 1 with what you see.
2. **Check the welcome offer in-app.** The Play listing says ₹10/day cashback for 10 days (₹100). Confirm whether it is cash or gold and whether it stacks with referral. The reward design below assumes the gift *replaces* it.
3. Check the Jar case status after March 2026 if you want to cite it. Only the March articles were read.
4. Post on LinkedIn, tag **HABITGOLD** and **Dushyant Mainwal**, add `#HabitGoldGrowthHiringChallenge`, submit PDF and post URL through the Google Form before **13 Dec 23:59 IST**.
5. Optional, strong signal: send the SafeGold question yourself to `support@habitgold.com` and mention you asked. Do not claim an answer you did not get.

## One-line hook

> Don't ask a friend to join an app. Gift them ₹100 of gold with your name on it.

## Why this idea (the insight chain)

| Finding | Source |
|---|---|
| Trust is the category's risk: SEBI says digital gold is unregulated. In the 57 public reviews only 2 mention fraud (4 got an apology), but reviewers are existing users, so non-adopters' doubts are invisible. Treat trust as a hypothesis to test, not a measured bottleneck | SEBI Nov 2025; `outputs/review_themes.json` |
| A friend's vouch plus gold already in the account answers the doubt before any ask | First-principles reframing: referral is trust transfer |
| Recipient-benefiting rewards convert better and avoid social cost; in-kind beats small cash for unknown brands | Gershon et al. 2020; Jin & Huang 2014 |
| Occasion buying is real: "Last minute Dhanteras gold to make my parents happy" | Play review, Nov 2026 |
| Standard refer-and-earn is flat cash per invite and its reward is called "very low" | Play review, Sep 2026 |
| Percentage-of-deposit referral rewards drew regulator attention at Jar | LiveLaw (RBI mail cited 30-40% bonuses) |
| Gold cannot move between users on the platform today | HabitGold T&C |

## User journey

**Sender (existing saver)**
1. Trigger: in-app prompt before Rakhi / birthday / wedding / festival, or after coin delivery. Eligible after ≥₹500 lifetime buys.
2. Pick a person, pick an occasion, pick amount (₹100 fixed in the pilot).
3. Share card from own WhatsApp. Card text (Hinglish): *"Ravi ne aapko ₹100 ka sona bheja hai. Gold SafeGold ke paas surakshit hai. Koi paisa nahi dena."* Counsel must approve the wording.
4. Later: "Riya ne aapka gift claim kiya" push; sender gets ₹30 after the friend's day-7 autosave.

**Recipient**
1. Taps link, installs, OTP.
2. Home screen shows a named gift, waiting. Nothing to pay to claim.
3. ₹40 unlocks on first self-funded buy (minimum ₹10).
4. Day-1 / day-2 nudges, then autosave days 2-10 release the remaining ₹60.
5. Becomes a sender at their own next occasion.

## Customer psychology used

| Mechanism | Where it shows up |
|---|---|
| Reciprocity (Cialdini) | Gift arrives before any ask |
| Social proof / vouching | Sender's name on the card |
| Social currency (Berger) | Sender is "the person who gave gold", not "the person pushing an app" |
| Triggers (Berger) | Festival and wedding calendar |
| Commitment / habit (Atomic Habits, Hooked) | Gift released through autosave days, not all at once |
| Endowed progress | Recipient starts with gold already in the account |
| Certain reward for recipient (Li et al.) | Recipient's gift is guaranteed |

## Economics (assumptions)

Reward amounts at ₹13,228/g (HabitGold rates page, 11 Dec 2026).

| Item | ₹ | mg |
|---|---|---|
| Recipient on first buy | 40 | ≈3.0 |
| Recipient over autosave days 2-10 | 60 | ≈4.5 |
| Sender after friend's day-7 autosave | 30 | ≈2.3 |
| **Max cost per converted gift** | **130** | **≈9.8** |

Per 100 gifts sent: low / base / high = 8 / 17 / 29 day-7 savers; spend ₹1,200 / ₹2,490 / ₹4,130; cost per day-7 saver ≈₹150 / ₹146 / ₹142.

| Check | Number |
|---|---|
| CAC ceiling used | ₹100-150 (assumes ~2% net take on ₹100/day saving; real take rate unknown) |
| Year-one margin per saver | ≈₹150-250 (30-40% day-30 retention) |
| Payback | thin, roughly 7-12 months in the base case |
| Incremental cost if the gift simply replaces the ₹100 welcome cashback | recipient side ₹0 extra, sender ₹30. This is the strongest argument for the design, but verify in the app |

Sensitivity to show: participation 5% / 9% / 15% of savers; claim rate 25 / 40 / 55%; day-30 retention 25 / 35 / 45%. Break-even fails if day-30 retention is under about 25%. Say so.

## Fraud and legal guardrails

| Risk | Control |
|---|---|
| Self-gifting with many SIMs | One reward per phone, device and UPI/bank account; sender needs ≥₹500 lifetime buys; cap 3 gifts per sender per month |
| Gift-and-sell farming | Reward gold unsellable for 30 days; reward released over 7-10 real autosave days; successful debits only, not mandate creation |
| Budget blow-up | Fixed reward wallet per phase; auto-pause at 80% spent, cost per day-7 saver >₹250, or >10% of claims flagged |
| Deposit-scheme optics (BUDS/RBI) | Fixed small gift, company-funded, not tied to deposit size; no multi-level; no returns language |
| Misleading claims | No "safe/regulated/guaranteed"; counsel to review card text |
| Privacy | No contact upload; sender's own WhatsApp; DPDP notice at claim |
| Tax | Confirm GST and any reporting on gifted gold with SafeGold/CA |

System sketch is in `04-system-design.md` (state machine, idempotent reward ledger, outbox, install-referrer attribution, device graph).

## Phases

| Phase | Scope | Wallet | Kill if |
|---|---|---|---|
| 0, week 1 | Written questions to SafeGold and counsel; claim-link fallback build (~2 weeks) | none | SafeGold refuses both mechanics |
| 1, concierge | 20-50 gifts via founders' and employees' networks, manual credits | ₹5,000 | claims <15% |
| 2, seasonal pilot | Wedding season / Akshaya Tritiya, in-app prompt, 3-gift cap | ₹25,000 | cost per day-7 saver >₹250 or day-30 retention <25% |
| 3, scale | Self-serve gifting, festival by festival, coin moment, Hindi-first then regional languages | funded from payback | any guardrail breach |

Dhanteras 2026 has passed; plan Dhanteras 2027 as the flagship.

## Success metrics

- **North star:** cost per referred user still autosaving at day 7 (target ≤₹150).
- Guardrails: day-30 retention of gifted users vs paid-acquired users (target ≥ parity); flagged-claim rate <10%; gifts per sender per month; sender repeat-gift rate.
- Funnel: gifts sent → claimed within 7 days → first buy → day-7 saver → day-30 saver.
- Do not report sign-ups as success.

## What the deck must NOT claim

"Regulated", "safe", "guaranteed", "risk-free"; "free gold" without conditions; any real CAC, viral coefficient or ROI; that SafeGold can already gift to an unregistered number; anything about reviews being weak or one-line (it is not the deck's business).

## Three-slide plan (max 3 slides, no design points, so keep it plain and readable)

### Slide 1: Problem and key insights
- Title: "People trust a friend, not an unregulated app"
- Three insights, each with its source in small text:
  1. Trust is the category's risk (SEBI: unregulated). Honest caveat: only 2 of 57 reviews mention fraud, and reviewers are existing users. The most-praised thing is ease of use (46%), so the referral flow must stay as simple.
  2. Today's referral is the standard flat reward. Reviewer: "refer and earn very low, increase it 50-100." (Replace with what you see in the app.)
  3. Occasions already drive gold buying: "Last minute Dhanteras gold to make my parents happy."
- One line on what you did: explored the app (add your observations), read T&Cs, 55 reviews, 5 studies.
- Constraint box: gold can't move between users today; percentage-of-deposit rewards are legally risky.

### Slide 2: Proposed solution
- Hook line big.
- Flow diagram: Occasion prompt → Hinglish gift card on WhatsApp → friend claims, ₹100 waiting → first buy → autosave days → friend becomes a sender.
- Reward table (₹ and mg) from above.
- Why it works: reciprocity, vouch, recipient-benefit evidence, endowed progress.
- Fraud controls in one line each.

### Slide 3: Execution, impact, metrics
- Phase table with wallets and kill criteria.
- Funnel low / base / high with cost per day-7 saver, labelled "assumptions, no internal data".
- North-star metric and guardrails.
- "Day 1 questions": SafeGold (can gold be credited to an unregistered number? 30-day lock? GST?) and counsel (BUDS, ASCI). Fallback: claim credit.
- A closing "what I would not claim" line. Judges are scoring analytical thinking.
