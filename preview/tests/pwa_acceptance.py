"""Hosted app-shell acceptance, using actual Chromium offline reload."""
from pathlib import Path
import hashlib
import json
from playwright.sync_api import sync_playwright, expect
from time import monotonic, sleep

BASE = "http://127.0.0.1:8765/preview/dist/pwa/"
root = Path("preview/dist/pwa")
def wait_for(page, expression, timeout=30):
    # Direct DevTools evaluation, not an in-page eval()-based predicate.
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        if page.evaluate(expression):
            return
        sleep(0.1)
    raise AssertionError("Timed out waiting for: " + expression)
for line in (root / "SHA256SUMS.txt").read_text().splitlines():
    expected, name = line.split("  ", 1)
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected
manifest = json.loads((root / "manifest.webmanifest").read_text())
assert manifest["scope"] == "./" and manifest["display"] == "standalone"
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(service_workers="allow")
    page = context.new_page()
    requests = []
    context.on("request", lambda request: requests.append((request.method, request.url)))
    response=page.goto(BASE, wait_until="load")
    assert response.headers.get("x-frame-options")=="DENY"
    assert response.headers.get("content-security-policy")=="frame-ancestors 'none'"
    assert response.headers.get("cache-control")=="no-cache"
    assert response.headers.get("x-content-type-options")=="nosniff"
    assert response.headers.get("referrer-policy")=="no-referrer"
    assert "noindex" not in response.headers.get("x-robots-tag","").lower()
    assert page.locator('link[rel="canonical"]').get_attribute("href")=="https://janata.urjaos.com/"
    assert context.request.get(BASE+"index.html",max_redirects=0).status==308
    wait_for(page, "() => Boolean(navigator.serviceWorker.controller)")
    expect(page.locator("#pwaStatus")).to_contain_text("Offline app shell ready", timeout=10000)
    assert page.evaluate("document.documentElement.lang") == "ne"
    entries = page.evaluate("""async () => {
      const names = await caches.keys();
      return await Promise.all(names.map(async n => (await (await caches.open(n)).keys()).map(r=>r.url)));
    }""")
    expected_assets=("index.html", "manifest.webmanifest", "icon.svg", "inter.woff2", "noto-devanagari.woff2")
    assert len(entries) == 1 and set(entries[0]) == {BASE + n for n in expected_assets}, entries
    assert not any(url.endswith("pdf-engine.js") for method,url in requests), requests
    page.locator("#pwaPdfOffline").click()
    expect(page.locator("#pwaPdfStatus")).to_contain_text("Offline PDF ready",timeout=20000)
    expected_assets+=("pdf-engine.js",)
    assert page.evaluate("async () => Boolean(await caches.match(new URL('pdf-engine.js',location.href).href))")
    assert page.evaluate("""async () => {
        await document.fonts.ready;
        return (await document.fonts.load('400 16px Inter','JanataOS')).length>0 &&
            (await document.fonts.load('400 16px "Noto Sans Devanagari"','जनता')).length>0;
    }""")
    assert page.evaluate("document.querySelector('#pdfWorkerPayload').textContent.startsWith('HOSTED_PDF_WORKER:sha256-')")
    assert "data:font/" not in (root/"index.html").read_text(encoding="utf-8")
    context.set_offline(True)
    page.reload(wait_until="load")
    page.locator("#language").click()
    page.locator('#nav [data-go="tools"]').click()
    page.locator('#view [data-go="tool:percent"]').click()
    page.locator("#amount").fill("१०००")
    page.locator("#rate").fill("१२.५")
    assert "125.00" in page.locator("#result").inner_text()
    page.locator('#nav [data-go="home"]').click()
    page.locator("#q").fill("janma darta")
    page.locator("#searchForm button").click()
    assert page.locator('#view [data-go="kirtipur:kt-birth"]').count()
    assert page.evaluate("localStorage.length===0 && sessionStorage.length===0 && !location.href.includes('janma')")
    # The separate, integrity-bound PDF asset must also work after actual offline reload.
    page.evaluate("""async () => {
      go('tools');go('tool:pdf');
      const c=document.createElement('canvas');c.width=32;c.height=16;
      c.getContext('2d').fillRect(0,0,32,16);
      const jpeg=await new Promise(r=>c.toBlob(r,'image/jpeg'));
      const pdf=await jpegToPdf(jpeg,32,16);
      const dt=new DataTransfer();
      dt.items.add(new File([pdf],'sample1.pdf',{type:'application/pdf'}));
      dt.items.add(new File([pdf],'sample2.pdf',{type:'application/pdf'}));
      document.getElementById('pdfFiles').files=dt.files;
      document.getElementById('pdfFiles').dispatchEvent(new Event('change'));
      await runPdfEditor();
    }""")
    assert page.locator("#pdfDownload").is_visible()
    assert "Output pages: 2" in page.locator("#result").inner_text()
    assert page.evaluate("async () => (await Promise.all((await caches.keys()).map(async n => (await (await caches.open(n)).keys()).length))).reduce((a,b)=>a+b,0)") == len(expected_assets)
    assert all(method == "GET" and url.startswith((BASE, "blob:", "data:")) for method, url in requests), requests
    context.close()
    # Separate online-only context: request interception must not affect the offline service-worker test.
    context=browser.new_context(service_workers="block")
    page=context.new_page()
    page.goto(BASE, wait_until="load")
    # Hosted-only opt-in: intercept raster requests with a synthetic transparent PNG.
    import base64
    pixel=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jH2sAAAAASUVORK5CYII=")
    tile_requests=[]
    def tile(route):
        tile_requests.append(route.request.url)
        route.fulfill(status=200,content_type="image/png",body=pixel)
    context.route("https://tile.openstreetmap.org/**",tile)
    page.evaluate("go('kirtipur:map')")
    assert page.locator("#ktMapTiles img").count()==0
    assert not tile_requests
    # Hosted default is hybrid, but no external requests until explicit opt-in.
    assert page.locator("#ktMapMode").input_value()=="hybrid"
    imagery_requests=[]
    def imagery(route):
        imagery_requests.append(route.request.url)
        route.fulfill(status=200,content_type="image/png",body=pixel)
    context.route("https://tiles.maps.eox.at/**",imagery)
    page.locator("#ktMapOnline").click()
    page.locator("#ktMapTiles img").first.wait_for(state="attached")
    wait_for(page, "() => Array.from(document.querySelectorAll('#ktMapTiles img')).every(i=>i.complete)")
    assert not tile_requests and 2<=len(imagery_requests)<=24
    assert page.locator('#ktMapTiles [data-layer="imagery"]').count()>0
    assert page.locator('#ktMapTiles [data-layer="labels"]').count()>0
    assert page.locator("#ktMapImageryCredit").is_visible()
    assert any("s2cloudless-2025_3857" in u for u in imagery_requests)
    assert any("overlay_bright_3857" in u for u in imagery_requests)
    page.locator("#ktMapMode").select_option("satellite")
    assert page.locator('#ktMapTiles [data-layer="labels"]').count()==0
    page.locator("#ktMapPlus").click()
    assert "native zoom 14" in page.locator("#ktMapStatus").inner_text() or "१४" in page.locator("#ktMapStatus").inner_text()
    assert all("/default/g/14/" in u or "/default/g/13/" in u for u in imagery_requests)
    page.locator("#ktMapOnline").click()
    assert page.locator("#ktMapTiles img").count()==0
    # Fail the transparent layer in a fresh viewport, preserving usable location pins.
    context.unroute("https://tiles.maps.eox.at/**",imagery)
    def broken_overlay(route):
        if "overlay_bright_3857" in route.request.url:
            route.abort("failed")
        else:
            route.fulfill(status=200,content_type="image/png",body=pixel)
    context.route("https://tiles.maps.eox.at/**",broken_overlay)
    page.locator("#language").click()
    page.locator("#ktMapMode").select_option("hybrid")
    page.locator("#ktMapOnline").click()
    wait_for(page, "() => document.querySelector('#ktMapStatus').textContent.includes('Some layers unavailable')")
    assert page.locator("#ktMapRows [data-map-place]").count()==41
    assert page.locator("#ktMapImageryCredit").is_visible()
    page.locator("#ktMapOnline").click()
    assert not page.locator("#ktMapTiles img").count()
    page.locator("#ktMapMode").select_option("street")
    page.locator("#ktMapReset").click()
    assert not tile_requests
    page.locator("#ktMapOnline").click()
    page.locator("#ktMapTiles img").first.wait_for(state="attached")
    wait_for(page, "() => Array.from(document.querySelectorAll('#ktMapTiles img')).every(i=>i.complete)")
    assert 1<=len(tile_requests)<=12
    assert page.locator("#ktMapTiles img").first.get_attribute("referrerpolicy")=="origin"
    assert all(u.startswith("https://tile.openstreetmap.org/14/") and u.endswith(".png") for u in tile_requests)
    page.locator("#ktMapOnline").click()
    assert page.locator("#ktMapTiles img").count()==0
    page.evaluate("go('home')")
    # Real browser geolocation API, synthetic coordinates only. No tile load or location request until explicit action.
    context.grant_permissions(["geolocation"])
    context.set_geolocation({"latitude":27.6705,"longitude":85.280,"accuracy":18})
    before=(len(tile_requests),len(imagery_requests))
    page.locator('[data-location-start="1"]').click()
    expect(page.locator("#ktGpsStatus")).to_contain_text("Location received",timeout=20000)
    assert page.locator("#ktManualMarker").get_attribute("aria-label")=="Current device location"
    assert page.locator("#ktGpsAccuracyRing").count()==1
    assert not page.locator("#ktGpsFollow").is_disabled()
    page.locator("#ktGpsFollow").check()
    assert page.evaluate("ktGpsFollow")
    page.locator("#ktGpsFollow").uncheck()
    assert page.locator("#ktNearestRows [data-nearest-id]").count()==5
    assert page.locator("#ktMapTiles img").count()==0 and before==(len(tile_requests),len(imagery_requests))
    page.locator("#ktManualDestination").select_option("municipality")
    assert "origin=27.6705,85.28" in page.locator('#ktManualRoute a[href*="origin="]').get_attribute("href")
    context.set_geolocation({"latitude":27.671,"longitude":85.281,"accuracy":12})
    try:
        expect(page.locator("#ktManualStatus")).to_contain_text("27.671000, 85.281000",timeout=35000)
    except AssertionError as exc:
        raise AssertionError("GPS movement: "+page.locator("#ktGpsStatus").inner_text()+"; "+page.evaluate("JSON.stringify({watch:ktGpsWatch,accuracy:ktGpsAccuracy,hidden:document.hidden})")) from exc
    page.locator("#ktGpsStop").click()
    assert page.locator("#ktManualMarker").count()==0
    assert page.locator("#ktGpsStop").is_disabled()
    assert page.evaluate("ktGpsWatch===null && ktGpsAccuracy===null && ktManualPin===null && !ktGpsFollow")
    assert page.locator("#ktGpsAccuracyRing").count()==0
    assert page.locator("#ktGpsFollow").is_disabled()
    context.set_geolocation({"latitude":0,"longitude":0,"accuracy":10})
    page.locator("#ktGpsStart").click()
    expect(page.locator("#ktGpsStatus")).to_contain_text("outside the supported Kirtipur map extent",timeout=20000)
    assert page.locator("#ktManualMarker").count()==0
    assert page.locator("#ktMeasureLayer line").count()==0
    assert page.locator("#ktManualRoute a[href*='origin=']").count()==0
    assert page.locator("#ktManualDestination").input_value()==""
    page.evaluate("go('home')")
    assert page.evaluate("localStorage.length===0 && sessionStorage.length===0")
    # Synthetic permission denial: exercise the actual browser permission policy.
    context.close()
    context=browser.new_context(service_workers="block")
    page=context.new_page()
    page.goto(BASE,wait_until="load")
    page.locator("#language").click()
    session=context.new_cdp_session(page)
    session.send("Browser.setPermission",{"permission":{"name":"geolocation"},"setting":"denied","origin":BASE.split("/preview/")[0]})
    page.locator('[data-location-start="1"]').click()
    expect(page.locator("#ktGpsStatus")).to_contain_text("Location permission denied",timeout=15000)
    assert page.locator("#ktManualMarker").count()==0
    assert page.locator("#ktGpsStop").is_disabled()
    page.locator("#ktManualPanel summary").click()
    page.locator("#ktManualCentre").click()
    assert page.locator("#ktManualMarker").count()==1
    assert page.evaluate("ktGpsWatch===null && localStorage.length===0 && sessionStorage.length===0")
    context.close()
    browser.close()
print("PASS: Hosted PWA manifest, integrity-bound shell, offline reload, calculator, search and storage scope (Chromium)")
