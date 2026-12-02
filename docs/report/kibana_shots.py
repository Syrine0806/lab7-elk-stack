"""Capture Kibana / Apache screenshots for the lab report (logs in as the analyst user).

usage: python kibana_shots.py [name ...]   (no args = all)
"""
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "screenshots"
env = dict(l.strip().split("=", 1) for l in (ROOT / ".env").read_text().splitlines()
           if "=" in l and not l.startswith("#"))
USER, PWD = env["LAB_USER"], env["LAB_USER_PASSWORD"]
K = "http://localhost:5601"
G = "_g=(refreshInterval:(pause:!t,value:0),time:(from:now-15m,to:now))"


def discover(dv, query="", cols=""):
    q = f",query:(language:kuery,query:'{query}')" if query else ""
    c = f",columns:!({cols})" if cols else ""
    return f"{K}/app/discover#/?{G}&_a=(dataSource:(dataViewId:'{dv}',type:dataView){c}{q})"


COLS = "source.address,source.geo.country_name,http.request.method,url.original,http.response.status_code,http.response.body.bytes,user_agent.name"


SHOTS = [
    # name, url, wait selector, extra seconds, full_page
    ("07-apache-site", "http://localhost:8081/", "h1", 0.5, False),
    ("08-kibana-home", f"{K}/app/home#/", "[data-test-subj='homeApp'], .homWelcome, main", 4, False),
    ("09-data-view-apache", f"{K}/app/management/kibana/dataViews/dataView/lab7-apache",
     "[data-test-subj='indexPatternTitle'], table", 4, False),
    ("10-index-management", f"{K}/app/management/data/index_management/indices?includeHiddenIndices=true",
     "table", 4, False),
    ("11-ilm-policy", f"{K}/app/management/data/index_lifecycle_management/policies/edit/apache-logs-retention",
     "main", 5, True),
    ("12-discover-apache", discover("lab7-apache", cols=COLS), "[data-test-subj='discoverDocTable'], [data-test-subj='docTable']", 6, False),
    ("13-discover-apache-404", discover("lab7-apache", "http.response.status_code : 404", COLS),
     "[data-test-subj='discoverDocTable'], [data-test-subj='docTable']", 6, False),
    ("14-dashboard-lab7", f"{K}/app/dashboards#/view/lab7-apache-dashboard?{G}",
     "[data-test-subj='dashboardPanel']", 10, False),
    ("15-lens-uris-erreur", f"{K}/app/lens#/edit/lab7-lens-error-urls?{G}", "[data-test-subj='lnsApp'], main", 9, False),
    ("16-discover-filebeat", discover("filebeat-*", cols="source.address,source.geo.country_name,url.original,http.response.status_code,user_agent.name,event.dataset"),
     "[data-test-subj='discoverDocTable'], [data-test-subj='docTable']", 6, False),
    ("17-dashboard-filebeat-apache", f"{K}/app/dashboards#/view/Filebeat-Apache-Dashboard-ecs?{G}",
     "[data-test-subj='dashboardPanel']", 14, True),
]

wanted = set(sys.argv[1:])
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1600, "height": 1000}, device_scale_factor=1.5,
                        locale="fr-FR")
    pg = ctx.new_page()
    pg.goto(f"{K}/login")
    pg.fill("[data-test-subj='loginUsername']", USER)
    pg.fill("[data-test-subj='loginPassword']", PWD)
    pg.click("[data-test-subj='loginSubmit']")
    pg.wait_for_url("**/app/**", timeout=60000)
    time.sleep(3)
    for btn in ("skipWelcomeScreen",):
        loc = pg.locator(f"[data-test-subj='{btn}']")
        if loc.count():
            loc.first.click()
    for name, url, sel, extra, full in SHOTS:
        if wanted and name not in wanted:
            continue
        pg.goto(url)
        try:
            pg.wait_for_selector(sel, timeout=60000)
        except Exception as e:  # still take the shot, but report it
            print(f"[warn] {name}: selector not found ({e.__class__.__name__})")
        time.sleep(extra)
        # close toasts / tours that would hide content
        for t in pg.locator("[data-test-subj='toastCloseButton']").all():
            try:
                t.click(timeout=1000)
            except Exception:
                pass
        if "dashboard" in name:
            try:
                pg.wait_for_function(
                    "() => [...document.querySelectorAll('[data-render-complete]')]"
                    ".every(e => e.getAttribute('data-render-complete') === 'true')",
                    timeout=60000)
            except Exception:
                print(f"[warn] {name}: render not complete")
            time.sleep(2)
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
        print("saved", name)
    b.close()
