"""Exercise the real documentation renderer and request tester in Edge."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

url = os.environ.get("SELFCORE_URL", "http://127.0.0.1:8827")
Path("artifacts").mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url + "/docs")
    page.locator(".redoc-wrap").wait_for()
    page.locator(".try-request").first.wait_for()
    page.screenshot(path="artifacts/docs-desktop.png", full_page=True)
    page.locator(".try-request").first.click()
    page.get_by_role("button", name="Send request", exact=True).click()
    page.get_by_text("HTTP 200", exact=True).wait_for()
    assert '"nome_valido": true' in page.locator("#response").inner_text()
    page.locator("#token").fill("wrong")
    page.get_by_role("button", name="Send request", exact=True).click()
    page.get_by_text("HTTP 401", exact=True).wait_for()
    page.locator("#payload").fill("{")
    page.get_by_role("button", name="Send request", exact=True).click()
    page.get_by_text("Enter valid JSON before sending.", exact=True).wait_for()
    page.get_by_role("button", name="Close tester").click()
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(url + "/docs#operation/validarNome")
    page.locator(".try-request").first.wait_for()
    page.locator(".try-request").first.click()
    assert page.locator("#tester").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.screenshot(path="artifacts/docs-mobile.png")
    assert not errors, errors
    browser.close()
print("Desktop/mobile documentation and request tester passed.")
