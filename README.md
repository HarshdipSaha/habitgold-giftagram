# Gift-a-Gram (Sone ka Shagun)

A referral program for [HabitGold](https://habitgold.com) (24K digital gold savings, India), built for the
HabitGold Growth Hiring Challenge, Problem Statement 2.

> Don't ask a friend to join an app. Gift them ₹100 of gold with your name on it.

This repository holds the research, the council decision, and (added commit by commit) a working
implementation: price/review data pipeline, a double-entry reward ledger, a gift state machine with
fraud rules and a budget kill-switch, a Monte Carlo simulation that drives that engine, and the
3-slide deck generated from the results.

**Data honesty:** HabitGold's internal data is not available to an applicant. "Real data" here means public
data actually collected (HabitGold's own public price-history endpoint, public Play Store reviews). Funnel
rates are labelled assumptions and are swept low/base/high, never presented as measured.

See `docs/` for the research and `docs/06-final-approach-and-slide-plan.md` for the plan.
