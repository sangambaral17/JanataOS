"""Crawlability and no-JavaScript directory acceptance against packaged assets."""
from pathlib import Path
import json
import hashlib
from xml.etree import ElementTree
from playwright.sync_api import sync_playwright

root=Path("preview/dist/cloudflare-pages")
manifest=json.loads(Path("preview/dist/cloudflare-upload-manifest.json").read_text())
assert all(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest for name,digest in manifest["assets_sha256"].items())
urls=ElementTree.parse(root/"sitemap.xml").findall("{*}url/{*}loc")
assert len(urls)==56 and len({u.text for u in urls})==56
assert "Sitemap: https://janata.urjaos.com/sitemap.xml" in (root/"robots.txt").read_text()
base="http://127.0.0.1:8765/preview/dist/pwa/"
with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(java_script_enabled=False,viewport={"width":320,"height":720})
    page=context.new_page()
    seen=set(); details=set()
    for u in urls:
        canonical=u.text
        if canonical=="https://janata.urjaos.com/":continue
        path=canonical.split("janata.urjaos.com/",1)[1]
        response=page.goto(base+path)
        assert response.status==200 and "noindex" not in response.headers.get("x-robots-tag","")
        assert page.locator('link[rel="canonical"]').get_attribute("href")==canonical
        assert page.locator("h1").count()==1 and page.locator("aside.notice").count()==1
        assert page.evaluate("getComputedStyle(document.body).backgroundColor")== "rgb(250, 248, 243)", "Directory stylesheet did not load"
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), path
        assert page.locator("script").count()==0 and page.locator('meta[name="description"]').get_attribute("content")
        if path.startswith("kirtipur/service/"):
            ident="kt-"+path.rstrip("/").split("/")[-1]
            assert ident not in details
            details.add(ident)
            assert page.locator('a[href="/#kirtipur:'+ident+'"]').count()==2
            assert page.locator("main ul li").count()>=2
            assert page.locator("main a[href^=https]").count()==1
        elif path in ("kirtipur/schools/","kirtipur/health-directory/","kirtipur/heritage/"):
            assert page.locator("article.card").count()==(6 if path.endswith("heritage/") else 12)
            assert page.locator('a[href="/#kirtipur:map"]').count()==1
        elif path=="kirtipur/map/":
            assert page.locator('a[href="/#kirtipur:map"]').count()==1
            assert page.locator("section.card").count()==4
        elif path not in ("kirtipur/","kirtipur/wards/"):
            for card in page.locator("article.card").all():
                ident=card.get_attribute("id")
                assert ident not in seen and card.locator('a[href="/#kirtipur:'+ident+'"]').count()==1
                assert card.locator('a[href^="https://"]').count()==1
                seen.add(ident)
        if path=="kirtipur/wards/":assert page.locator('article a[href^="mailto:"]').count()==10
    assert len(seen)==44 and len(details)==41 and details<=seen
    assert not {"kt-property-transfer","kt-tenancy-termination","kt-disability-recommendation"} & details
    context.close();browser.close()
print("PASS: Static directory 55 crawlable bilingual pages, 41 full guides, 44 distinct service references and 10 ward contacts")
