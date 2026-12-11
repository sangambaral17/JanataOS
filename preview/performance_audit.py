#!/usr/bin/env python3
"""Measure deterministic build payloads, not actual CDN or field Core Web Vitals."""
import gzip
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def measure(path):
    raw=path.read_bytes()
    return {"raw_bytes":len(raw),"gzip_9_bytes":len(gzip.compress(raw,compresslevel=9,mtime=0)),
            "sha256":hashlib.sha256(raw).hexdigest()}
def main():
    standalone=measure(ROOT/"dist/index.html")
    names=("index.html","inter.woff2","noto-devanagari.woff2","manifest.webmanifest","icon.svg","sw.js","pdf-engine.js")
    assets={name:measure(ROOT/"dist/pwa"/name) for name in names}
    hosted=assets["index.html"]
    budget=500*1024
    initial=sum(a["gzip_9_bytes"] for n,a in assets.items() if n!="pdf-engine.js")
    offline=sum(a["gzip_9_bytes"] for a in assets.values())
    report={"schema":"janataos.performance_audit.v2","standalone":standalone,"hosted_html":hosted,
            "hosted_assets":assets,
            "proposed_initial_shell_budget_bytes":budget,
            "hosted_html_gzip_budget_met":hosted["gzip_9_bytes"]<=budget,
            "hosted_initial_shell_gzip_bytes":initial,
            "hosted_initial_shell_gzip_budget_met":initial<=budget,
            "hosted_offline_install_unique_asset_gzip_bytes":offline,
            "hosted_offline_install_unique_asset_gzip_budget_met":offline<=budget,
            "qualification":"Build-size diagnostic. Initial shell includes fonts, manifest, icon and service-worker script. Optional PDF engine is not automatically downloaded; the full offline-install sum includes it. Core precache may transfer resources again; neither sum measures actual CDN transfer, latency, LCP, INP or CLS.",
            "field_performance_verified":False}
    out=ROOT/"dist/performance-audit.json"
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    if not report['hosted_initial_shell_gzip_budget_met']:
        raise SystemExit(f'FAIL: initial shell {initial} exceeds {budget} compressed bytes; hosted release blocked')
    print(f'PASS: initial shell {initial}/{budget} compressed bytes')
if __name__=="__main__":main()
