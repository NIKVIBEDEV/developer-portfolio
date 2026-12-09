"""Browser smoke tests and actual demo screenshots, no live user data."""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "previews"
OUT.mkdir(exist_ok=True)
def ready(url):
    for _ in range(30):
        try:
            with urllib.request.urlopen(url,timeout=1): return
        except OSError: time.sleep(.3)
    raise RuntimeError("Local service did not start")
servers = []
try:
    servers.append(subprocess.Popen([sys.executable,"server.py"],cwd=ROOT/"labs/commerce"))
    servers.append(subprocess.Popen([sys.executable,"-m","http.server","8000","--bind","127.0.0.1"],cwd=ROOT))
    ready("http://127.0.0.1:8082/api/catalog")
    ready("http://127.0.0.1:8000/")
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1280,"height":900})
        page.goto("http://127.0.0.1:8082/")
        page.get_by_role("button",name="Add to cart").first.click()
        page.get_by_role("button",name="Place demo order").click()
        page.get_by_role("status").get_by_text("Demo order placed",exact=False).wait_for()
        page.screenshot(path=str(OUT/"commerce-desktop.png"),full_page=True)
        page.goto("http://127.0.0.1:8000/labs/crm/")
        page.get_by_label("Contact name").fill("Synthetic contact")
        page.get_by_label("Company",exact=True).fill("Demo company")
        page.get_by_label("Estimated value (INR)").fill("1000")
        page.get_by_role("button",name="Add lead").click()
        page.get_by_label("Stage for Synthetic contact").select_option("Won")
        assert page.get_by_text("Synthetic contact",exact=True).count()==1
        page.screenshot(path=str(OUT/"crm-desktop.png"),full_page=True)
        page.set_viewport_size({"width":390,"height":844})
        for url,name in [("http://127.0.0.1:8082/","commerce"),("http://127.0.0.1:8000/labs/crm/","crm"),("http://127.0.0.1:8000/","portfolio")]:
            page.goto(url)
            if name=="commerce": page.get_by_role("button",name="Add to cart").first.wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name+" horizontal overflow"
            assert page.locator("h1").count()==1
            page.screenshot(path=str(OUT/(name+"-mobile.png")),full_page=True)
        browser.close()
finally:
    for proc in servers:
        proc.terminate()
        proc.wait(timeout=10)
