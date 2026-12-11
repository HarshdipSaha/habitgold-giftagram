"""Concept mockups for the deck (a WhatsApp gift card and the claim screen), rendered from HTML with Playwright.
These are illustrations of the proposal, not screenshots of the real HabitGold app. Run: python -m giftagram.mockups"""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "outputs" / "figures"

HTML = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}
body{margin:0;width:1000px;height:650px;background:#EEF2F7;display:flex;align-items:center;justify-content:center;gap:48px}
.phone{width:440px;height:610px;background:#fff;border-radius:44px;border:10px solid #1F3A5F;overflow:hidden;position:relative;box-shadow:0 18px 40px rgba(31,58,95,.25)}
.bar{height:78px;display:flex;align-items:center;padding:0 24px;color:#fff;font-weight:700;font-size:32px}
.wa .bar{background:#1F3A5F}.app .bar{background:#1F3A5F}
.chat{background:#E8E1D5;height:100%;padding:26px 20px}
.bubble{background:#fff;border-radius:6px 22px 22px 22px;padding:14px;width:380px;box-shadow:0 2px 4px rgba(0,0,0,.12)}
.card{background:#1F3A5F;border-radius:16px;padding:22px 18px;color:#fff;text-align:center}
.coin{width:112px;height:112px;border-radius:50%;margin:0 auto 12px;background:radial-gradient(circle at 35% 30%,#FFE9A3,#E0A21F 60%,#B8780D);display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:800;color:#5a3a00;border:4px solid #F3C54A}
.card h3{margin:6px 0 4px;font-size:30px}.card p{margin:0;font-size:22px;color:#cfd8e6}
.msg{font-size:26px;color:#222;margin:12px 4px 6px;line-height:1.3}.link{color:#2A9D8F;font-weight:700;font-size:26px;margin:0 4px 6px}
.time{font-size:16px;color:#888;text-align:right}
.tag{position:absolute;bottom:12px;left:0;right:0;text-align:center;font-size:17px;color:#6B7785}
.body{padding:24px 26px}.hello{font-size:24px;color:#6B7785}.big{font-size:36px;font-weight:800;color:#1F3A5F;margin:4px 0 16px}
.row{display:flex;align-items:center;gap:14px;background:#EEF2F7;border-radius:14px;padding:12px 14px;margin-bottom:12px;font-size:26px;color:#1F3A5F}
.dot{width:30px;height:30px;border-radius:50%;border:3px solid #E07A1F;flex:none}.amt{margin-left:auto;font-weight:800;color:#E07A1F}
.btn{margin-top:14px;background:#E07A1F;color:#fff;text-align:center;border-radius:16px;padding:16px;font-size:30px;font-weight:800}
.small{font-size:21px;color:#6B7785;text-align:center;margin-top:10px}
.cap{position:absolute;top:34px;font-size:20px;font-weight:700;color:#1F3A5F}
</style>
<div class="phone wa" style="margin-top:0"><div class="bar">Ravi 🟢</div><div class="chat">
 <div class="bubble"><div class="card"><div class="coin">₹100</div><h3>A gift of gold 🎁</h3><p>from Ravi, for you</p></div>
 <div class="msg">Ravi ne aapko ₹100 ka sona gift kiya hai.</div><div class="link">Gift claim karein →</div><div class="time">9:41 am ✓✓</div></div></div></div>
<div class="phone app" style="margin-top:0"><div class="bar">Aapka gift</div><div class="body">
 <div class="hello">From Ravi</div><div class="big">₹100 of gold is waiting</div>
 <div class="row"><div class="dot"></div>Pehli khareed par<span class="amt">₹40</span></div>
 <div class="row"><div class="dot"></div>Autosave ke dinon<span class="amt">3×₹20</span></div>
 <div class="btn">Claim gift</div><div class="small">Claim karne ke liye koi payment nahi.<br>7 din mein claim karein.</div></div></div>"""


def main() -> Path:
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "mockup_gift.png"
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1000, "height": 650}, device_scale_factor=2)
        pg.set_content(HTML, wait_until="load")
        pg.screenshot(path=str(path))
        b.close()
    return path


if __name__ == "__main__":
    print(main())
