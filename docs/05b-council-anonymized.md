# Anonymized advisor responses (reviewers see only this)

**Response A:**
Monday morning test: what can 1-2 engineers ship, with SafeGold as a dependency, in weeks? Pick E-plus (a better standard double-sided referral) with A as the one differentiator. Cut B, C, D, F and G.
- A needs SafeGold to support gifting by mobile number. Tanishq has this, but nobody has confirmed HabitGold does. If gifting isn't live, A can't launch. Slide 3 should say "Day 1 question to SafeGold: can we credit gold to an unregistered mobile number?" and give a fallback.
- The fallback is a claim link. The recipient signs up through the link, and HabitGold credits the gift to their account after OTP and first ₹10 buy. No gold transfer between users. It's a referral code with a gift-card skin, and one engineer can build it in about 2 weeks.
- B and D need streak tracking, pairing logic and a progress board: a month or more of engineering. D also drifts toward pooled money, the legal red flag.
- C only triggers after the 5 g coin delivery. At about 10K installs almost nobody has reached it.
- F is a lucky draw, legally dangerous. G needs field ops this team lacks.
Reward structure (assumptions, labelled): Sender gets 50 mg of gold after the recipient makes their first ₹100 buy and completes a 7-day autosave. Recipient gets the gift gold on claim. Cap each sender at 5 gifts a month. Hold rewards 48 hours to match the sale lock. Cost per acquisition about ₹100-120, inside the ₹100-150 ceiling.
Fraud controls needing no new build: one reward per device and per mobile number, OTP, rewards credited only after the recipient has done a real autosave day, monthly cap.
Single metric: referred users still autosaving at day 30 per ₹100 of referral spend.
Biggest blind spot: every number is an assumption. Label each one and show the break-even math so the judges can swap in their own inputs.

**Response B:**
As a stranger reading this, here is what jumps out. Pick A (Gift-a-Gram) as the whole proposal. Cut B, D, F and G, and treat C as a trigger inside A.
I understood A in one sentence: I send my cousin a little gold on her birthday, and she gets an account with gold already in it. I'd forward that to a friend. Nobody I know would say "I'm doing a 21-day streak with a Jodi" or "join my Gold Circle". Those need a long explanation, and a judge skimming thousands of decks gives you about ten seconds. If the idea can't be said in one line, it loses.
Blind spots: (1) Most people never think of a friend's birthday as a reason to open a gold app. Tie it to moments people already spend money on: Dhanteras, weddings, Rakhi, a child's birthday. (2) The first question will be "is this a scam, and who gave me this gold?" The card must say, in plain Hinglish, "Ravi ne aapko 100 mg sona bheja hai. Gold SafeGold ke paas surakshit hai. Koi paisa nahi dena." Don't use "mg" or "unregulated" without explaining. 100 mg means nothing to most people, so show it in rupees too. (3) Label every number as an assumption; judges trust "I couldn't see your data" more than fake precision. (4) One metric only: gifts claimed within 7 days, and what share of claimers save again within 30 days. (5) Fraud: the sender must have bought gold first, a few gifts per month cap, one claim per phone number. Don't use jargon like CAC, streak or habit loop without a one-line plain meaning.

**Response C:**
The fatal flaw is that Gift-a-Gram (A) and Coin shagun (C) are the most original ideas, and also the most likely to fail in practice.
1. Gift-a-Gram has a gifting-rail problem. T&C say gold cannot be transferred between users unless SafeGold allows it. Pitch a mechanism you cannot confirm and a reviewer who knows the stack will mark practicality down. Say plainly that you are assuming gift-to-mobile-number support, and give a fallback in which a "gift" is just a reward credit the recipient claims on signup.
2. A claim-by-link gift is a free-money faucet. KYC is optional, so fraud is cheap. One person with 20 SIMs can send gifts to themselves. The 50-100 mg gift is HabitGold's own money. Cap gifts per sender, require the sender to have made a real purchase (the 48-hour lock helps), and release the recipient's gold only after the recipient's first self-funded buy. Fraud prevention is a scored criterion and cannot be a footnote.
3. Coin delivery needs more than 5 g, about ₹70k of gold, from a tiny user base. C will fire for very few people. Cut it or keep as a footnote.
4. Gold Circle (D) is a cold-start failure. Cut it.
5. F, G and E are weak. Lucky draws are legally dangerous, ambassadors come close to multi-level payouts, E is the standard program you were told to go beyond.
6. B (Jodi) is the safest base because it ties the reward to a habit milestone, not deposit amount. But a 21-day streak is too long to wait for the reward. Referral loops die when the payoff is slow.
7. Your largest blind spot: every number is an assumption. Reviewers will look for sensitivity analysis. Show CAC at 5% and at 15% participation, and what breaks the model.
Recommendation: propose B as the core, with a small A as the invite mechanic. One metric, e.g. "referred users who complete 7 autosaves", not signups.

**Response D:**
Propose A+C as one system: "Gift-a-Gram", with the gift tied to occasions and the coin-delivery moment. Cut B, D, E, F and G, or reduce them to a single slide line.
The upside others are missing: this is not really a referral program. It is a new acquisition channel built on India's gifting culture: shagun, birthdays, Dhanteras, weddings. Every referral program asks people to recommend an app, which is a social cost. Gift-a-Gram asks them to give something, a social gain. That fixes the biggest objection in the reviews, "is it a scam?". A gift from someone you know, with their name on a Hinglish card and gold already in your account, removes doubt more than any trust badge. Research backs this: recipient-benefiting rewards convert better, in-kind beats small cash for unknown brands.
It scales beyond 10K installs: (1) Calendar flywheel: every festival and wedding season becomes a campaign with no extra spend; Dhanteras alone is a launch event. (2) Sender notification loop: "Riya claimed your gift" pulls the sender back and lets them gift again. (3) Sellable to partners: gift cards are a B2B product (employers gifting staff, wedding planners, SafeGold's rails), a possible revenue line. (4) The reward is the product: 50-100 mg is gold at cost, far below cash CAC.
Reward structure: sender's gift funded at launch only, a fixed 50 mg (about ₹300-400), no percentage of deposit, no multi-level. Recipient claims within 7 days. Sender gets a fixed 20 mg bonus only after the recipient completes a 21-day autosave, a habit milestone, not a deposit amount. Cap gifts per sender per month; phone and device checks before a claim.
North-star: gifted-recipient accounts that reach a 21-day autosave streak, per ₹ of gold spent. Target CAC under ₹150, all numbers labelled assumptions.

**Response E:**
You're asking "which referral mechanic?" The real question is: what makes a stranger trust an unregulated, scam-adjacent product enough to put money in? Every number you have is an assumption, and the dominant objection in the reviews is "is this a scam?". So referral here is a trust-transfer problem, not an incentive problem.
What has to happen: a known person vouches, and the recipient gets proof of safety before committing anything. Cash per invite (E) fails because it's the standard answer and it prices the vouch. Lucky draws (F) and ambassadors (G) sit near the legal tripwire. Cut E, F, G.
Concept A, Gift-a-Gram, is the only candidate where the proof arrives before the ask. The recipient opens the app and the gold is already there. That removes the recipient's risk and the social cost of an ask; the sender gives a gift instead of pitching. Occasion triggers (Dhanteras, weddings, birthdays) match the buying behaviour users already describe.
Fold in C as a trigger, not a separate concept: the coin-delivery moment is when a sender is most willing to gift. Cut B and D: they need two committed savers each and have a cold-start problem at 10K installs.
Reward: a fixed 50 to 100 mg gift for the recipient, and a small fixed top-up for the sender only after the recipient's first ₹50-plus autosave. Never a percentage of a deposit. Make the sender's bonus uncertain (Li et al.) and the recipient's certain.
Biggest blind spot: fake accounts farming the free gift, since KYC isn't needed. Gate the claim on a verified phone number plus one device per claim, and release the gift only after the first real deposit.
Single metric: cost per referred user who is still saving on day 30. Not sign-ups or participation. Label every input as an assumption.
