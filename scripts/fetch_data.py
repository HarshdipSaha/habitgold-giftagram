"""Fetch the public data this project uses. Run: python scripts/fetch_data.py

Sources (all public, no login):
  1. HabitGold's gold price history, as loaded by its own public /gold-rates page.
  2. HabitGold's public Google Play reviews (reviewer names are dropped, only text/date/helpful kept).

Writes data/raw/*.json and data/raw/MANIFEST.json (sha256 + fetch time).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
PRICE_URL = "https://api.habitgold.com/v1/public/gold/price/history?days=365"
PLAY_URL = "https://play.google.com/store/apps/details?id=com.habit.gold&hl=en_IN&gl=IN"
DEV_NAME = "HabitGold App - Savings & Online Digital Gold SIP"


def fetch_prices() -> dict:
    """Load the public /gold-rates page in a browser and capture the price-history response the page
    itself requests. (A bare HTTP call to the endpoint is rejected with 401, so we do not call it directly.)"""
    from playwright.sync_api import sync_playwright

    captured: dict = {}
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            b = p.chromium.launch(headless=True)
        pg = b.new_page()

        def on_response(r):
            if "/gold/price/history?days=365" in r.url and r.status == 200:
                captured.update(r.json())

        pg.on("response", on_response)
        pg.goto("https://habitgold.com/gold-rates", wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(1500)
        b.close()
    if not captured.get("data"):
        raise RuntimeError("price history was not captured; the page may have changed")
    return captured


def parse_review_dialog(text: str) -> list[dict]:
    """Parse the text of the Play 'Ratings and reviews' dialog. Names are discarded."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    out: list[dict] = []
    i = 0
    while i < len(lines):
        if i + 2 < len(lines) and lines[i + 1] == "more_vert" and lines[i] != DEV_NAME:
            date = lines[i + 2]
            j, body, helpful = i + 3, [], 0
            while j < len(lines) and lines[j] != "Did you find this helpful?":
                m = re.match(r"(\d+) (?:people|person) found this review helpful", lines[j])
                if m:
                    helpful = int(m.group(1))
                else:
                    body.append(lines[j])
                j += 1
            rec = {"date": date, "text": " ".join(body), "helpful": helpful, "dev_reply": None}
            j += 3  # skip 'Did you find this helpful?', 'Yes', 'No'
            if j + 2 < len(lines) and lines[j] == DEV_NAME:
                k, reply = j + 2, []
                while k < len(lines) and not (k + 1 < len(lines) and lines[k + 1] == "more_vert"):
                    reply.append(lines[k])
                    k += 1
                rec["dev_reply"] = " ".join(reply)
                j = k
            out.append(rec)
            i = j
        else:
            i += 1
    return out


def fetch_reviews(max_rounds: int = 60) -> tuple[list[dict], dict]:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1366, "height": 900}, locale="en-IN")
        pg.goto(PLAY_URL, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(3000)
        header = pg.inner_text("body")
        meta = {}
        m = re.search(r"\n(\d\.\d)\nstar\n(\d+) reviews\n([\d,.]+[KM]?\+?)\nDownloads", header)
        if m:
            meta = {"rating": float(m.group(1)), "n_reviews": int(m.group(2)), "downloads": m.group(3)}
        pg.get_by_text("See all reviews").first.click()
        pg.wait_for_timeout(2500)
        dlg = pg.locator('[role="dialog"]').last
        last_len, stable = -1, 0
        for _ in range(max_rounds):
            dlg.evaluate(
                """el => { for (const n of el.querySelectorAll('*')) {
                    if (n.scrollHeight > n.clientHeight + 50) n.scrollTop = n.scrollHeight; } }"""
            )
            pg.wait_for_timeout(900)
            cur = len(dlg.inner_text())
            stable = stable + 1 if cur == last_len else 0
            last_len = cur
            if stable >= 3:
                break
        text = dlg.inner_text()
        b.close()
    return parse_review_dialog(text), meta


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = {"fetched_at_utc": now, "files": {}}

    prices = fetch_prices()
    pp = RAW / "gold_price_history_365d.json"
    pp.write_text(json.dumps(prices, indent=1), encoding="utf-8")
    manifest["files"][pp.name] = {"source": PRICE_URL, "rows": len(prices.get("data", [])), "sha256": sha256(pp)}

    reviews, meta = fetch_reviews()
    rp = RAW / "play_reviews.json"
    rp.write_text(json.dumps({"listing": meta, "reviews": reviews}, indent=1, ensure_ascii=False), encoding="utf-8")
    manifest["files"][rp.name] = {"source": PLAY_URL, "rows": len(reviews), "listing": meta, "sha256": sha256(rp)}

    (RAW / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps(manifest, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
