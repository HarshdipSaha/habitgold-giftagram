# HabitGold: company and product research

Collected 11 Dec 2026 with Playwright (habitgold.com, Play Store, App Store) and web search.

## Company

| Item | Finding | Source |
|---|---|---|
| Legal entity | Auricol Technologies Pvt Ltd, CIN U62011UP2026PTC242250 (registered 2026, UP) | site footer |
| Base | Jhansi, Uttar Pradesh (search summary, not verified on registry) | web search |
| Co-founder & CEO | Shivam Gahoi, 7+ yrs data/AI platforms | /about |
| Co-founder & CPO | **Dushyant Mainwal** (the person to tag), 7+ yrs mobile products | /about |
| Co-founder & CTO | Abrar Ahmad Raza | /about |
| Growth team | Manoj Thotappanavar (Product & Growth), Aditya Singh (Marketing), Sonakshi Sharma (Content) | /about |
| Gold partner | SafeGold (Digital Gold India Pvt Ltd). Play listing says Brink's vaults | /terms, Play |
| Traction | **10K+ Android downloads, 4.4★ from 89 reviews**; iOS 5.0★ from 5 ratings | stores |
| Latest releases | 30 Nov 2026: coin catalogue, direct coin delivery, jewellery coupons, **referral QR codes** | stores |

So this is an early-stage startup: tens of thousands of installs at most. Anything that needs a large network to work, or a large budget, does not fit.

## Product facts that constrain a referral design

| Fact | Why it matters |
|---|---|
| One-time buy from ₹10; daily autosave from ₹50 on the site, ₹100 on Play; monthly from ₹1,500 | Listings disagree. Worth pointing out politely, it hurts trust |
| 3% GST on buy, plus a buy/sell spread | A user who buys and sells immediately loses money |
| **Gold cannot be sold within 48 hours** of purchase (T&C, iOS FAQ) | Natural anti-fraud hold on rewards |
| KYC not needed to start; PAN/Aadhaar above 30 g; PAN for sale/delivery above 50 g (Play) | Cheap accounts are easy to create, so fraud controls cannot rely on KYC |
| **Customer gold "cannot be pledged or transferred ... to any other user"** unless platform/SafeGold allow (T&C) | A "send gold to a friend" feature needs SafeGold approval. Company-funded rewards credited to each account do not |
| Free vault storage 5 years | |
| Coin delivery, free above 5 g (Play) | A physical moment that can carry a referral |
| T&C already ban duplicate accounts and self-referral, and allow delaying or clawing back rewards | Legal basis for a vesting/verification window exists |
| Regulatory change clause: services may be suspended if law changes | |
| Welcome offer: ₹10/day cashback for 10 days when saving ₹100/day (₹100 total, i.e. 10% back), plus ₹300 off per gram | Current acquisition incentive is already about ₹100 per activated saver |

## Existing referral program

- Exists: Play listing says "Refer & Earn: invite friends and earn gold rewards". iOS release notes mention referral QR codes.
- **Reward amount is not published anywhere I could reach.** A Play review (7 Sep 2026, 2 found helpful): *"refer and earn very low increase it 50-100"*. That suggests the reward is under ₹50.
- **To do by hand before submitting:** open the app, screenshot the referral screen, note the reward, trigger and cap. The brief explicitly asks applicants to explore the app, and I could not run the Android app.

## Voice of customer (Play reviews)

> **Measured later in `src/giftagram/reviews.py` on 57 reviews:** ease of use 46%, support 9%, coin delivery 5%, fraud 4% (2 reviews), referral 2% (1 review). 26% of reviews were posted on one day (27 June 2026) and 42% are 5 words or fewer, so the star rating is weak evidence. The table below was written before that measurement; weights in it are not frequencies.

| Theme | Evidence | Design implication |
|---|---|---|
| Ease of use is the most repeated praise | "even a kid could buy gold" | Referral flow must be as simple |
| **Physical coin delivery delights** | several Nov–Dec reviews: ordered a coin from daily savings, free delivery | The coin is the shareable proof |
| Human support delights | "their team personally reached out" | Trust asset |
| Occasion-driven buying | "Last minute Dhanteras gold to make my parents happy" | Gifting and festivals are real triggers |
| **Fraud fear** | "fraud aap ... no option to cancel" (autopay); "sell karne ke baad v paisa nahi aya" (sold, money not received) | Referred friends will ask "is this a scam?" Trust is the conversion bottleneck |
| Security complaint | logged in without OTP prompt, retry counter broken (14 Aug; company says it is Android auto-OTP) | Check before scaling any cash-like reward |
| Language | some reviews in Hinglish | Hindi-first share assets |

Note: several reviews are one-liners posted on the same days, and one iOS review is from an account with the CEO's name. Treat the star rating as weak evidence. **Do not mention this in the deck.**

## Other observations

- Home page ticker showed ₹14,954.78/g while /gold-rates showed ₹13,228.08/g, down 5.92% over one month. A program promising "your reward grows" would have backfired this month.
- Savings calculator uses 12% p.a. expected return. Referral copy must not repeat return claims.
- Goal presets on the site: Home, Wedding, Education, Travel, Gift.
- Site disclaimer: digital gold is not regulated by SEBI.
- Hiring context: 4,000+ applications for this role, so a generic "give ₹50, get ₹50 + leaderboard" deck will not stand out.

## Sources

- https://habitgold.com/ , /about , /terms , /careers , /savings , /gold-rates , /blog
- https://play.google.com/store/apps/details?id=com.habit.gold&hl=en_IN
- https://apps.apple.com/in/app/habitgold/id6773604597
