# Market, competitors, existing systems and regulation

## Market

- UPI digital gold: record 254.44M transactions, ₹3,172 crore in March 2026 (NPCI via [newsbytes](https://www.newsbytesapp.com/news/business/upi-based-digital-gold-buys-surge-to-record-high-in-march/story)).
- After SEBI's 8 Nov 2025 warning, monthly value fell 47% while transaction count rose 6% ([Business Standard](https://www.business-standard.com/markets/news/purchase-of-digital-gold-contracts-via-upi-contracts-47-in-november-125120800898_1.html)). Small-ticket behaviour held; large buyers pulled back.
- WGC Q3 2026: India demand 162 t, up 25% QoQ, down 29% YoY, high prices hurting affordability; Q4 wedding and festive season expected stronger ([WGC](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-india-focus-q3-2026)).
- Women influence ~70% of physical gold purchases (WGC 2020, via [Outlook Money](https://www.outlookmoney.com/magazine/gold-streedhan-20-from-consumption-to-investment)). 44% of surveyed women open to small-ticket gold SIPs, especially via trusted local facilitators (PayNearby, via [BusinessToday](https://www.businesstoday.in/personal-finance/investment/story/gold-sips-gain-traction-among-rural-women-44-open-to-investing-report-finds-519276-2026-03-05)).

## Competitor referral programs

Current official terms were not found for any competitor. Everything below is third-party and **unverified**; do not quote numbers in the deck.

| App | Reported mechanic | Note |
|---|---|---|
| Jar (35M+ registered, [TechCrunch](https://techcrunch.com/2025/09/18/indian-fintech-jar-turns-profitable-by-helping-millions-save-in-gold/)) | Cash/gold per referral; aggregators cite ₹50 to ₹500/week caps; an older Jar blog cited 1% of referee transactions for a year | Under legal scrutiny, see below |
| Gullak | Aggregators cite ₹1,000–2,000 per invite | Likely conditional on large products |
| Google Pay (not gold) | Diwali stamps 2019: collect a set, request/gift stamps from friends | Shows that *asking friends for help to complete a set* spreads better than "use my code" ([writeup](https://kirithigasundaramoorthy.medium.com/6-marketing-lessons-from-google-pay-holiday-campaign-a13c127123e6)) |
| Dropbox / PayPal | Double-sided, reward in product currency / cash | Classic, vendor-blog numbers |
| Tanishq DigiGold (on SafeGold) | **Gift gold to a mobile number**, claim link, 7-day expiry ([claim page](https://www.tanishq.co.in/digigold/claim-gift?lang=en)) | Proves SafeGold rails can support gifting for a partner |

**Common pattern:** flat cash per invite, paid at first transaction. That attracts reward hunters, creates fraud, and does nothing for the habit.

## Regulation (this changes the design)

| Rule | What it means for referrals |
|---|---|
| SEBI, 8 Nov 2025: digital gold is outside its regulation ([Medianama](https://www.medianama.com/2025/11/223-sebis-warning-digital-gold/)) | Friends will have trust objections. No "safe like mutual funds" claims |
| **Jar, Karnataka HC, Mar 2026**: refused to quash an FIR under the Banning of Unregulated Deposit Schemes (BUDS) Act; digital gold is not outside the Act just because SEBI/RBI don't regulate it. LiveLaw's background says an RBI mail pointed to **30–40% customer referral bonuses** as indicating an unregulated deposit scheme. Searches and frozen accounts followed. Allegations also included undeliverable gold ([LiveLawBiz](https://www.livelawbiz.com/high-court/karnataka-high-court/karnataka-high-court-refuses-to-quash-fir-against-jar-gold-under-buds-act-says-digital-gold-not-beyond-statute-525433), [LiveLaw](https://www.livelaw.in/high-court/karnataka-high-court/karnataka-high-court-digital-gold-platform-jar-gold-retail-private-limited-526393)) | **Never pay referrers a percentage of friends' deposits. Keep rewards small, fixed, capped.** Status after March 2026 not checked |
| Prize Chits & Money Circulation Schemes (Banning) Act 1978 ([text](https://indiankanoon.org/doc/1365087/)) | No multi-level rewards, no pooled money, no paid-entry draws |
| Online Gaming Act 2025 ([Trilegal](https://trilegal.com/knowledge_repository/trilegal-update-the-promotion-and-regulation-of-online-gaming-act-2025-redrawing-indias-online-gaming-landscape/)) | Targets money games; commentators warn about draws and scratch cards. Chance rewards need legal review |
| DPDP Rules 2025 | Don't bulk-upload contacts. Use the OS share sheet; the user picks recipients |
| WhatsApp policy | Brand may message only opted-in users; the *customer* sends the invite from their own chat |
| Tax | 194R TDS likely not applicable to end-customer rewards (secondary sources). Confirm with a CA |

## Cost benchmarks (agency blogs, low confidence)

| Metric | Range |
|---|---|
| Fintech cost per install, India | ₹30–200 ([distk](https://distk.in/blog/fintech-marketing-agency-2026.html)) |
| Cost per activated fintech user | ₹150–600 ([codingclave](https://codingclave.com/guides/digital-marketing-for-fintech-india-2026)) |
| Paid acquisition per customer | ₹800–3,500 ([maliktimes](https://maliktimes.in/cac-rising-indian-fintech-apps-2026-2/)) |
| Jar, 2022 | under $1.5 per user ([TechCrunch](https://techcrunch.com/2022/02/03/jar-india-fintech-tiger-global/)) |
| Fintech referral participation / referred conversion | 5–9% / 9–13% ([GrowSurf and others](https://growsurf.com/statistics/fintech-referral-statistics/)) |
| Digital gold buy/sell spread | roughly 2.5–6% ([Upstox](https://upstox.com/learning-center/commodity/best-way-to-invest-in-gold-in-india-in-2026-digital-gold-vs-gold-etf-vs-physical-gold-explained/article-1524) and others) |

## Unit economics (my estimate, assumptions stated)

- Saver at ₹100/day, active 22 days a month: about ₹2,200/month, about ₹26,000/year.
- **Assumed** HabitGold net take of 2% of purchase value (the spread is shared with SafeGold; real figure unknown): about ₹530/year for a fully retained saver.
- With realistic churn, first-year margin per referred saver is perhaps ₹200–350.
- So a referral CAC much above **₹100–150** does not pay back within a year. The welcome offer already spends about ₹100.
