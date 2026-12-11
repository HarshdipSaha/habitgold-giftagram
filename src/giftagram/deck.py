"""Render the 3-slide hiring-challenge deck (PDF) from outputs/*.json and outputs/figures. Run: python -m giftagram.deck"""
from __future__ import annotations

import base64
import json
from pathlib import Path

from .config import DEFAULT
from .prices import inr_to_mg, load_prices

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
REPO = "github.com/HarshdipSaha/habitgold-giftagram"


def img(name: str) -> str:
    b = (OUT / "figures" / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(b).decode()


CSS = """
@page { size: 1280px 720px; margin: 0 }
* { box-sizing: border-box } body { margin:0; font-family: 'Segoe UI', Arial, sans-serif; color:#1f2933 }
.slide { width:1280px; height:720px; padding:34px 46px; page-break-after:always; position:relative; overflow:hidden; background:#fff }
.slide:last-child { page-break-after:auto }
.tag { font-size:12px; letter-spacing:.12em; text-transform:uppercase; color:#B8860B; font-weight:700 }
h1 { font-size:29px; line-height:1.18; margin:4px 0 14px } h2 { font-size:15px; margin:0 0 6px; color:#8a6508 }
.grid { display:grid; gap:20px } .c2 { grid-template-columns: 1fr 1fr } .c3 { grid-template-columns: 1fr 1fr 1fr }
.box { border:1px solid #e4dcc8; border-radius:8px; padding:12px 14px; background:#fffdf7 }
p, li, td, th { font-size:14px; line-height:1.38 } .step { font-size:13.5px; line-height:1.38 } ul { margin:4px 0 0; padding-left:17px } li { margin-bottom:3px }
small, .src { font-size:10.5px; color:#667 } table { border-collapse:collapse; width:100% } td, th { padding:3px 6px; border-bottom:1px solid #eee; text-align:left }
th { background:#faf4e2 } .num { text-align:right; font-variant-numeric: tabular-nums } img { width:100%; display:block }
.hook { font-size:20px; font-weight:700; background:#1f2933; color:#fff; padding:10px 16px; border-radius:8px; margin-bottom:12px }
.hook b { color:#f3c54a }
.flow { display:grid; grid-template-columns: repeat(4,1fr); gap:10px; margin-bottom:12px }
.step { background:#fffdf7; border:1px solid #e4dcc8; border-top:4px solid #B8860B; border-radius:6px; padding:8px 10px }
.step b { display:block; font-size:13px; margin-bottom:2px } .warn { background:#fdf0ee; border-color:#e8b4ac }
.foot { position:absolute; left:46px; right:46px; bottom:12px; font-size:10px; color:#778; display:flex; justify-content:space-between }
.k { font-weight:700; color:#8a6508 }
"""


def build() -> str:
    ex = json.loads((OUT / "experiments.json").read_text(encoding="utf-8"))
    pa = json.loads((OUT / "price_analysis.json").read_text(encoding="utf-8"))
    rv = json.loads((OUT / "review_themes.json").read_text(encoding="utf-8"))
    px = float(load_prices().iloc[-1])
    r = DEFAULT.rewards
    mg = lambda inr: f"{inr_to_mg(inr, px):.1f}"        # noqa: E731
    b, lo, hi = (ex["e1_funnel"][k] for k in ("base", "low", "high"))
    ps, sip = pa["price_stats"], pa["sip_underwater"]["base"]["by_horizon_days"]
    e2, be = ex["e2_attacks"], ex["e4_breakeven"]["grid"]
    base_be = be["take=0.020,monthly_churn=0.10"]
    pan = e2["honest_cost_of_pan_all_rewards"]
    fi = e2["full_identity"]
    f = lambda d, k: d[k]                                 # noqa: E731

    s1 = f"""
<section class="slide"><div class="tag">1 / 3 · Problem and key insights</div>
<h1>Today's referral asks a friend to vouch for a gold app. The data says we should hand them gold first.</h1>
<div class="grid c2">
 <div>
  <div class="box"><h2>What the real data shows</h2><ul>
   <li><span class="k">First month is in the red.</span> On HabitGold's own 365-day price series, a daily-SIP saver is below the amount paid on <b>{sip['30']['share_in_loss']*100:.0f}%</b> of start dates after 30 days (3% GST + 4% spread). The year peaked at Rs {ps['max']:,.0f}/g and fell {abs(ps['max_drawdown_pct']):.0f}%. A new friend's first impression is a loss.</li>
   <li><span class="k">Reviewers love simplicity, not referrals.</span> Of {rv['data_quality']['n_reviews']} public Play reviews, {rv['themes']['ease_of_use']['share']*100:.0f}% praise ease of use; {rv['themes']['referral']['count']} mentions referral ("very low"); {rv['themes']['trust_fear']['count']} mention fraud. Caveat: reviewers are existing users, so non-adopters' doubts are invisible.</li>
   <li><span class="k">Small team, small base.</span> 10K+ installs, so anything needing a large network (groups, circles) cannot start.</li></ul></div>
  <div class="box warn" style="margin-top:12px"><h2>Constraints that rule ideas out</h2><ul>
   <li>Digital gold is outside SEBI's remit; a Karnataka HC order let a BUDS Act case against Jar proceed, and the reported regulator concern included <b>30-40% referral bonuses</b>. So: fixed, small, company-funded rewards, never a % of deposits, no draws, no multi-level.</li>
   <li>T&amp;C: gold cannot be transferred between users, so rewards are credited per account, not "sent".</li>
   <li>KYC is optional and the 48-hour sale lock is the only built-in friction, so fake accounts are cheap.</li></ul></div>
  <div class="box" style="margin-top:12px"><b>Data honesty:</b> no HabitGold internal data was available to an applicant. Prices and reviews above are real and public; every funnel rate later in this deck is an assumption, swept low / base / high.</div>
 </div>
 <div><img style="width:92%;margin-left:auto" src="{img('price_series.png')}"><div style="height:4px"></div><img style="width:92%;margin-left:auto" src="{img('sip_underwater.png')}">
  <p class="src" style="margin-top:6px">Sources: HabitGold public price history (fetched 11 Dec 2026); Play Store reviews, names dropped; SEBI Nov 2025; LiveLaw Mar 2026. SIP result assumes the displayed price excludes GST.</p></div>
</div>
<div class="foot"><span>HabitGold Growth Hiring Challenge · Problem 2</span><span>1 / 3</span></div></section>"""

    s2 = f"""
<section class="slide"><div class="tag">2 / 3 · Proposed solution</div>
<div class="hook">Don't ask a friend to join an app. <b>Gift them ₹100 of gold with your name on it.</b> <span style="font-weight:400;font-size:15px">Gift-a-Gram · Sone ka Shagun</span></div>
<div class="flow">
 <div class="step"><b>1 Occasion</b>App prompts a saver (≥₹{r.sender_min_lifetime_buy_inr} lifetime buys) before Rakhi, a wedding, a birthday, Dhanteras, or after a coin delivery.</div>
 <div class="step"><b>2 Gift card</b>One tap, from the sender's own WhatsApp. Hinglish card with their name. No contact upload.</div>
 <div class="step"><b>3 Claim</b>Friend taps, OTP, finds ₹100 waiting. Valid {r.gift_expiry_days} days. Nothing to pay to claim.</div>
 <div class="step"><b>4 Habit</b>Gold unlocks as they actually save: first buy, then autosave days. They become a sender next occasion.</div>
</div>
<div class="grid c2">
 <div class="box"><h2>Rewards: fixed, rupee-denominated, behaviour-gated (assumptions)</h2>
  <table><tr><th>Event</th><th class="num">₹</th><th class="num">mg at ₹{px:,.0f}/g</th></tr>
  <tr><td>Friend's first self-funded buy (≥₹{r.min_first_buy_inr})</td><td class="num">{r.recipient_first_buy_inr}</td><td class="num">{mg(r.recipient_first_buy_inr)}</td></tr>
  <tr><td>Friend's autosave debits #3, #6, #9 (≥₹{r.min_autosave_inr} each)</td><td class="num">3 × {r.recipient_tranche_inr}</td><td class="num">{mg(r.recipient_tranche_inr)} each</td></tr>
  <tr><td>Sender, at friend's 7th successful debit</td><td class="num">{r.sender_inr}</td><td class="num">{mg(r.sender_inr)}</td></tr>
  <tr><td><b>Maximum per converted gift</b></td><td class="num"><b>{r.max_cost_per_gift_inr}</b></td><td class="num"><b>{mg(r.max_cost_per_gift_inr)}</b></td></tr></table>
  <ul><li>Cap {r.sender_monthly_cap} gifts/sender/month. Reward gold locked {r.reward_lock_days} days. Only successful debits count.</li>
  <li><b>Rupees, not milligrams:</b> across 12 start months of the real price series the same campaign disburses up to {ex['e3_price_paths']['_spread']['mg_max_over_min']}x more mg while rupee spend stays flat.</li></ul></div>
 <div class="box"><h2>Why this design</h2><ul>
  <li><b>Gift before ask.</b> Recipient-benefiting rewards convert better and avoid the social cost of "earning off a friend" (Gershon, Cryder &amp; John 2020; Jin &amp; Huang 2014: in-kind beats small cash for unknown brands).</li>
  <li><b>Certain for the friend.</b> Uncertain recipient rewards cut referrals 12% (Li, Belo &amp; Li, Mgmt Sci).</li>
  <li><b>Occasion triggers</b> are already how users buy: "Last minute Dhanteras gold to make my parents happy" (Play review).</li>
  <li><b>Pays for habit, not sign-ups,</b> and the gift offsets the ~7% GST+spread a new saver otherwise feels.</li></ul>
 <h2 style="margin-top:8px">Fraud: make farming cost more than ₹{r.max_cost_per_gift_inr}</h2><ul>
  <li>Self-gift (phone/device/bank) and one reward per phone, device, bank. A fraud-pattern claim suspends the sender.</li>
  <li>Rules alone do not stop farmers who bring a distinct phone, device and bank per fake account (simulated: all ₹{fi['design_rules_only']['fraud_reward_paid_inr']:,.0f} paid out). <b>Step-up:</b> a high flag rate holds new gifts' rewards until PAN, cutting that to ₹{fi['design_plus_pan_all_rewards']['fraud_reward_paid_inr']:,.0f}, at a cost of {(1-pan['day7_savers_with_gate']/pan['day7_savers_no_gate'])*100:.0f}% of honest day-7 savers, so it is not the default.</li></ul></div>
</div>
<div class="foot"><span>Working engine: ledger, state machine, simulator, tests · {REPO}</span><span>Rewards credited to the recipient's own account: no user-to-user transfer needed.</span></div></section>"""

    s3 = f"""
<section class="slide"><div class="tag">3 / 3 · Execution, impact and success metrics</div>
<h1 style="font-size:25px">One number decides it: cost per friend still autosaving on day 7. Target ≤ ₹150; break-even needs day-30 retention near {base_be['breakeven_day30_retention']*100:.0f}%.</h1>
<div class="grid c3">
 <div class="box"><h2>Launch in phases, with kill criteria</h2>
  <table><tr><th>Phase</th><th>Scope</th><th>Stop if</th></tr>
  <tr><td>0 · week 1</td><td>Written asks to SafeGold + counsel; claim-credit fallback (~2 wks)</td><td>no workable mechanic</td></tr>
  <tr><td>1 · concierge</td><td>20-50 gifts via founders' networks, ₹5k wallet</td><td>claims &lt;15%</td></tr>
  <tr><td>2 · seasonal</td><td>Wedding season / Akshaya Tritiya, ₹25k wallet</td><td>cost/saver &gt;₹250 or d30 retention &lt;25%</td></tr>
  <tr><td>3 · scale</td><td>Festival by festival; Hindi-first, then regional</td><td>any guardrail</td></tr></table>
  <ul><li>Auto-pause at 80% of wallet spent; cost/saver judged on gifts matured 14+ days.</li>
  <li><b>Day-1 questions:</b> can SafeGold credit an unregistered number? lock promo gold 30 days? GST on gifted gold? Counsel: BUDS, ASCI wording ("koi paisa nahi dena").</li></ul></div>
 <div class="box"><h2>Simulated through the engine (50 seeds)</h2>
  <table><tr><th></th><th class="num">low</th><th class="num">base</th><th class="num">high</th></tr>
  <tr><td>Claimed / 100 gifts</td><td class="num">{lo['per_100_gifts_sent']['claimed']:.0f}</td><td class="num">{b['per_100_gifts_sent']['claimed']:.0f}</td><td class="num">{hi['per_100_gifts_sent']['claimed']:.0f}</td></tr>
  <tr><td>First buy / 100</td><td class="num">{lo['per_100_gifts_sent']['first_buy']:.0f}</td><td class="num">{b['per_100_gifts_sent']['first_buy']:.0f}</td><td class="num">{hi['per_100_gifts_sent']['first_buy']:.0f}</td></tr>
  <tr><td>Day-7 savers / 100</td><td class="num">{lo['per_100_gifts_sent']['day7_savers']:.0f}</td><td class="num">{b['per_100_gifts_sent']['day7_savers']:.0f}</td><td class="num">{hi['per_100_gifts_sent']['day7_savers']:.0f}</td></tr>
  <tr><td><b>₹ / day-7 saver</b></td><td class="num"><b>{lo['cost_per_day7_saver_median']:.0f}</b></td><td class="num"><b>{b['cost_per_day7_saver_median']:.0f}</b></td><td class="num"><b>{hi['cost_per_day7_saver_median']:.0f}</b></td></tr></table>
  <p><b>Honest read:</b> year-one margin per day-7 saver ≈ ₹{base_be['margin_at_p30_0.35_inr']:.0f} (assuming 2% net take, 35% day-30 retention, 10% monthly churn) vs cost ₹{ex['e4_breakeven']['cost_per_saver_used']:.0f}. Payback is thin: at a 1.5% take it needs {be['take=0.015,monthly_churn=0.10']['breakeven_day30_retention']*100:.0f}% retention, at 3% only {be['take=0.030,monthly_churn=0.10']['breakeven_day30_retention']*100:.0f}%. The 120-day net is negative in all three cases. A ₹25k wallet is exhausted in {hi['share_runs_budget_paused']*100:.0f}% of high runs, which is the cap working.</p></div>
 <div class="box"><h2>Cost vs margin</h2><img src="{img('cost_per_saver.png')}">
  <h2 style="margin-top:8px">Metrics</h2><ul>
  <li><b>North star:</b> ₹ per referred user autosaving on day 7.</li>
  <li><b>Guardrails:</b> day-30 retention vs paid-acquired users; flagged-claim rate &lt;10%; repeat-gift rate.</li>
  <li>Not a metric: sign-ups.</li></ul></div>
</div>
<div class="box warn" style="margin-top:12px"><b>What this deck does not claim:</b> any real CAC, viral coefficient or ROI (no internal data); that SafeGold can already gift to an unregistered number; "safe", "regulated" or "risk-free"; that rewards stay profitable if day-30 retention falls under about {base_be['breakeven_day30_retention']*100:.0f}%. Sensitivity and every assumption are in <code>config.py</code>; results regenerate with one command.</div>
<div class="foot"><span>Data: HabitGold public price history (365 days), 57 public Play reviews, T&amp;C. Simulation: {REPO}</span><span>3 / 3</span></div></section>"""
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Gift-a-Gram</title><style>{CSS}</style></head><body>{s1}{s2}{s3}</body></html>"


def main() -> Path:
    from playwright.sync_api import sync_playwright

    html = build()
    (OUT / "deck.html").write_text(html, encoding="utf-8")
    pdf = OUT / "HabitGold-GiftAGram-3slides.pdf"
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.set_content(html, wait_until="load")
        pg.pdf(path=str(pdf), width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
        for i in range(3):
            pg.screenshot(path=str(OUT / "figures" / f"_slide{i+1}.png"), clip={"x": 0, "y": 720 * i, "width": 1280, "height": 720}, full_page=True)
        b.close()
    return pdf


if __name__ == "__main__":
    print(main())
