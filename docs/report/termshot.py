"""Render captured terminal output as a terminal-window PNG.

usage: python termshot.py OUT.png "TITLE" "command shown" < output.txt
"""
import html
import sys

from playwright.sync_api import sync_playwright

out, title, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
body = sys.stdin.read().rstrip("\n")

page_html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin:0; padding:18px; background:#e9ecef; font-family: Menlo, 'SF Mono', Consolas, monospace; }}
.win {{ display:inline-block; width:1100px; background:#1e1e1e; border-radius:10px;
        box-shadow:0 6px 24px rgba(0,0,0,.25); overflow:hidden; }}
.bar {{ background:#323233; padding:9px 12px; display:flex; align-items:center; gap:8px; }}
.dot {{ width:12px; height:12px; border-radius:50%; display:inline-block; }}
.t {{ color:#c8c8c8; font: 12px -apple-system, system-ui, sans-serif; margin-left:10px; }}
pre {{ margin:0; padding:14px 16px 16px; color:#d4d4d4; font-size:12.5px; line-height:1.45; white-space:pre-wrap; word-break:break-all; }}
.p {{ color:#4ec9b0; }} .c {{ color:#dcdcaa; }}
</style></head><body><div class="win" id="w">
<div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span>
<span class="dot" style="background:#28c840"></span><span class="t">{html.escape(title)}</span></div>
<pre><span class="p">syrine@lab7</span>:<span class="c">~/Lab7</span>$ {html.escape(cmd)}
{html.escape(body)}</pre></div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=2)
    pg.set_content(page_html)
    pg.locator("#w").screenshot(path=out)
    b.close()
print("saved", out)
