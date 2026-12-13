"""Run with paths to a default build and a synthetic Google-enabled build."""
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
import sys
import os

def check(browser, path, configured):
    page = browser.new_page(viewport={"width": 390, "height": 844}, service_workers="block")
    requests = []
    def intercept(route):
        if route.request.url.startswith("https://www.google.com/"):
            requests.append(route.request.url)
        if route.request.url == "https://janata.test/":
            return route.fulfill(body=Path(path).read_bytes(), content_type="text/html")
        route.abort()
    page.route("**/*", intercept)
    page.set_default_timeout(4000)
    page.goto("https://janata.test/#kirtipur:map")
    page.click("#ktDistancePanel summary")
    a, b = page.locator("#ktDistanceFrom"), page.locator("#ktDistanceTo")
    a.select_option(index=1)
    b.select_option(index=1)
    actions = page.locator("#ktRouteActions")
    assert not actions.locator("a").count()
    b.select_option(index=2)
    def params():
        return parse_qs(urlparse(actions.locator("a").get_attribute("href")).query)
    before = params()
    page.click("#ktSwap")
    assert params()["origin"] == before["destination"]
    assert params()["destination"] == before["origin"]
    assert not requests
    button = actions.locator("button[aria-expanded]")
    assert button.count() == int(configured)
    if configured:
        button.click()
        frame = actions.locator("iframe")
        src = urlparse(frame.get_attribute("src"))
        assert src.path == "/maps/embed/v1/directions"
        query = parse_qs(src.query)
        assert query["mode"] == ["walking"]
        assert all(query[k] == params()[k] for k in ("origin", "destination"))
        page.select_option("#ktMapTravel", "driving")
        assert not frame.count() and params()["travelmode"] == ["driving"]
        button.click()
        page.click("#ktDistancePanel summary")
        frame.wait_for(state="detached")
    page.click("#language")
    page.click("#ktDistancePanel summary")
    assert params()["origin"] == before["destination"]
    assert not actions.locator("iframe").count()
    page.click("#ktMapReset")
    assert not actions.locator("a").count()
    page.close()
    print("PASS", path)

if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        check(browser, sys.argv[1], False)
        check(browser, sys.argv[2], True)
        browser.close()
