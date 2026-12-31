"""Put the before and after screenshots of one job side by side in a single image.

    python tools/compare.py TRACES_DIR OUT.png "TITLE" NAME=RESULT_BEFORE=RESULT_AFTER ... [--chrome PATH]
"""
import base64
import html
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

args = sys.argv[1:]
chrome = None
if "--chrome" in args:
    at = args.index("--chrome")
    chrome = args[at + 1]
    del args[at : at + 2]
traces, out, title, *cases = args


def shot(label, name):
    path = Path(traces) / f"{label}-{name}.png"
    if not path.exists():
        return ""
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<img src="data:image/png;base64,{data}">'


rows = ""
for case in cases:
    name, before, after = case.split("=")
    rows += f"""<section><div class="b"><p><b>Before</b>{html.escape(before)}</p>{shot('before', name)}</div>
    <div class="a"><p><b>After</b>{html.escape(after)}</p>{shot('after', name)}</div></section>"""
page_html = f"""<style>
body{{margin:0;padding:36px;width:1328px;background:#fff;font-family:system-ui,sans-serif;color:#2b2523}}
h1{{font-size:30px;margin:0 0 24px}} section{{display:flex;gap:28px;margin-bottom:28px}}
section>div{{flex:1;border:1px solid #ddd3cd;border-radius:12px;overflow:hidden}}
p{{margin:0;padding:14px 18px;font-size:21px}} p b{{display:inline-block;margin-right:12px;padding:3px 11px;border-radius:7px;color:#fff;font-size:17px}}
.b p{{background:#fdeeee}} .b b{{background:#a32626}} .a p{{background:#ecf6ee}} .a b{{background:#1f6b35}} img{{width:100%;display:block}}
</style><h1>{html.escape(title)}</h1>{rows}"""
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=chrome)
    page = browser.new_page(viewport={"width": 1400, "height": 800})
    page.set_content(page_html)
    page.screenshot(path=out, full_page=True)
    browser.close()
