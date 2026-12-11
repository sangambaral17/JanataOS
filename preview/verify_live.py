#!/usr/bin/env python3
"""Read-only post-upload integrity check. Requires actual CI upload manifest."""
import argparse, hashlib, json
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen
from xml.etree import ElementTree
ORIGIN="https://janata.urjaos.com/"
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    args=parser.parse_args()
    verify(json.loads(args.manifest.read_text(encoding="utf-8")))

def verify(p,base=ORIGIN):
    assert p["schema"]=="janataos.cloudflare-upload.v1" and p["target"]=="janata.urjaos.com"
    files=p["assets_sha256"]
    assert {"index.html","manifest.webmanifest","sw.js","icon.svg","robots.txt","sitemap.xml","404.html","directory.css","_headers"}<=set(files)
    for name in files:
        assert not name.startswith("/") and ".." not in PurePosixPath(name).parts and all(c.isalnum() or c in "/._-" for c in name)
    sitemap=None
    for name,expected in sorted(files.items()):
        # _headers is Cloudflare configuration rather than a public asset.
        if name in ("_headers","404.html"):continue
        path=name[:-len("index.html")] if name.endswith("index.html") else name
        url=base+path
        with urlopen(Request(url,headers={"User-Agent":"JanataOS-release-verifier/1.0","Accept-Encoding":"identity"}),timeout=20) as r:
            assert r.status==200 and r.geturl()==url,(name,r.status,r.geturl())
            assert r.headers.get("X-Content-Type-Options","").lower()=="nosniff",name
            assert r.headers.get("X-Frame-Options","").upper()=="DENY",name
            if name.endswith("index.html"):
                assert "noindex" not in r.headers.get("X-Robots-Tag","").lower(),name
            data=r.read(3_000_001)
            assert len(data)<=3_000_000 and hashlib.sha256(data).hexdigest()==expected,("hash mismatch",name)
            if name=="sitemap.xml":sitemap=ElementTree.fromstring(data)
        print("PASS",path or "/")
    assert sitemap is not None
    links=[r.text for r in sitemap.findall("{*}url/{*}loc")]
    expected_urls={ORIGIN+n[:-len("index.html")] for n in files if n.endswith("index.html")}
    assert len(links)==len(set(links)) and set(links)==expected_urls
    print("PASS: Live public asset integrity and sitemap. Browser, physical-device and municipal review are separate gates.")
if __name__=="__main__":main()
