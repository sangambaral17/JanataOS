#!/usr/bin/env python3
"""Create a public-testing Cloudflare Pages upload directory from tested PWA bytes."""
import hashlib
import json
import shutil
from build_directory import build_directory
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SRC=ROOT/"dist"/"pwa"
DEST=ROOT/"dist"/"cloudflare-pages"
ASSETS={"index.html","manifest.webmanifest","icon.svg","sw.js","inter.woff2","noto-devanagari.woff2","pdf-engine.js"}
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def build():
    checks={}
    for line in (SRC/"SHA256SUMS.txt").read_text().splitlines():
        value,name=line.split("  ",1)
        if name in checks or name not in ASSETS:raise ValueError("Unexpected asset")
        checks[name]=value
    if set(checks)!=ASSETS or any(digest(SRC/name)!=value for name,value in checks.items()):
        raise ValueError("PWA asset integrity mismatch")
    if DEST.exists():shutil.rmtree(DEST)
    DEST.mkdir(parents=True)
    for name in sorted(ASSETS):shutil.copyfile(SRC/name,DEST/name)
    shutil.copyfile(ROOT/"cloudflare"/"_headers",DEST/"_headers")
    page=(DEST/'index.html').read_text(encoding='utf-8')
    if 'const ktMapImageryAvailable=false;' not in page or 'const ktMapImageryAvailable=true;' in page:
        raise ValueError('Public pilot imagery gate failed')
    extra=build_directory(DEST)
    # No source, review notes, private snapshots, dependencies or repository metadata.
    expected=ASSETS|{"_headers"}|extra
    assert {p.relative_to(DEST).as_posix() for p in DEST.rglob("*") if p.is_file()}==expected
    assert all(digest(DEST/name)==checks[name] for name in ASSETS)
    manifest=json.loads((ROOT/"dist"/"release.json").read_text())
    (ROOT/"dist"/"cloudflare-upload-manifest.json").write_text(json.dumps({
        "schema":"janataos.cloudflare-upload.v1","target":"janata.urjaos.com",
        "scope":"public-testing-preview","commit":manifest.get("commit"),
        "assets_sha256":{name:digest(DEST/name) for name in sorted(expected)},
        "deployment_verified":False
    },indent=2)+"\n")
    print("PASS: Cloudflare upload contains only allowlisted app and directory assets; tested PWA asset bytes unchanged")
if __name__=="__main__":build()
