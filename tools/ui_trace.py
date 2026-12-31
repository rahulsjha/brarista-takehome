"""Type messages into the real chat page and save one screenshot per case.

    python tools/ui_trace.py URL OUTDIR LABEL CASES.json [CHROME_PATH]

CASES.json is [[name, message, follow-up, ...], ...]. Needs `pip install playwright`.
"""
import json
import sys
import time

from playwright.sync_api import sync_playwright

url, outdir, label, cases = sys.argv[1:5]
chrome = sys.argv[5] if len(sys.argv) > 5 else None
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=chrome)
    for name, *messages in json.load(open(cases)):
        page = browser.new_page(viewport={"width": 720, "height": 560})
        page.goto(url)
        times = []
        for message in messages:
            page.fill("#input", message)
            started = time.monotonic()
            page.click("#send")
            page.wait_for_selector("#send:not([disabled])", timeout=120000)
            times.append(f"{time.monotonic() - started:.1f}s")
        card = page.locator("[data-testid=size-card]")
        size = card.last.inner_text() if card.count() else "(no size card)"
        page.screenshot(path=f"{outdir}/{label}-{name}.png")
        print(f"{name}: {' '.join(times)} | {size}")
        page.close()
    browser.close()
