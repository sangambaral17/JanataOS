"""Targeted automated mobile acceptance, not a physical-device or WCAG certification."""
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/preview/dist/index.html"
ROUTES = ("home","tools","tool:percent","tool:pdf","tool:image","tool:tax","tool:split","tool:cleanup","pay","sewa","benefits","kirtipur","kirtipur:kt-birth","kirtipur:fee-help","kirtipur:visit","kirtipur:evidence","kirtipur:wards","kirtipur:schools","kirtipur:health-directory","kirtipur:heritage","kirtipur:form-prep","kirtipur:local","kirtipur:map","kirtipur:finder","kirtipur:trip-cost","kirtipur:notices","kirtipur:review","kirtipur:issue","ask","opportunities","live","live:quake","governance","offline","feedback")
CHECK = """() => {
 const visible = el => {
   for(let node=el;node;node=node.parentElement){
     if(node.hidden||getComputedStyle(node).display==='none'||getComputedStyle(node).visibility==='hidden')return false;
     if(node.matches('details:not([open])')){
       const summary=node.querySelector(':scope > summary');
       if(!summary||!summary.contains(el))return false;
     }
   }
   return el.getClientRects().length>0;
 };
 const bad = [];
 if (document.querySelectorAll('main').length !== 1) bad.push('main landmark');
 if (document.querySelectorAll('h1').length !== 1) bad.push('h1');
 if (document.documentElement.scrollWidth > innerWidth + 1) bad.push('horizontal overflow '+document.documentElement.scrollWidth+'/'+innerWidth);
 for(const el of document.querySelectorAll('#view input:not([type=hidden]),#view select,#view textarea')){
   if(visible(el) && !el.labels?.length && !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby')) bad.push('unlabelled '+el.id);
 }
 for(const el of document.querySelectorAll('button,a[href],summary')){
   if(visible(el) && !el.textContent.trim() && !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby')) bad.push('empty control '+el.outerHTML.slice(0,100));
 }
 for(const el of document.querySelectorAll('a[target="_blank"]')){
   if(!el.relList.contains('noopener') || !el.relList.contains('noreferrer')) bad.push('external link isolation');
 }
 if(localStorage.length || sessionStorage.length) bad.push('unexpected input storage');
 return bad;
}"""
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for device in ("Pixel 7", "iPhone 13"):
        context = browser.new_context(**p.devices[device])
        page = context.new_page()
        requests = []
        context.on("request", lambda request: requests.append((request.method, request.url)))
        page.goto(BASE, wait_until="load")
        page.evaluate("document.fonts.ready")
        for language in ("ne","en"):
            if page.locator("html").get_attribute("lang") != language:
                page.locator("#language").click()
            assert page.locator("html").get_attribute("lang") == language
            for zoom in ("100%","200%"):
                page.evaluate("(zoom) => document.documentElement.style.fontSize=zoom", zoom)
                for route in ROUTES:
                    # Public route dispatch, no synthetic rapid history mutation.
                    page.evaluate("(route) => go(route, true)", route)
                    assert page.evaluate("(route) => publicRoutes().has(route) && activeRoute===route", route), route
                    findings = page.evaluate(CHECK)
                    assert not findings, (device,language,zoom,route,findings)
        assert all(method in ("GET","HEAD") and url.startswith(("http://127.0.0.1:8765/preview/dist/", "blob:", "data:")) for method,url in requests), requests
        context.close()
        print("PASS: "+device+" emulation; 140 route/language/zoom combinations, labels, landmarks, overflow, links and storage")
    browser.close()
