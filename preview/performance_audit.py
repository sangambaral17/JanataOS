#!/usr/bin/env python3
"""Measure build payloads, not field Core Web Vitals or actual CDN compression."""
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
    hosted=measure(ROOT/"dist/pwa/index.html")
    budget=500*1024
    report={"schema":"janataos.performance_audit.v1","standalone":standalone,"hosted_html":hosted,
            "proposed_initial_shell_budget_bytes":budget,
            "hosted_html_gzip_budget_met":hosted["gzip_9_bytes"]<=budget,
            "qualification":"Build-size diagnostic only. Does not measure actual transfer, PWA precache, latency, LCP, INP or CLS.",
            "field_performance_verified":False}
    out=ROOT/"dist/performance-audit.json"
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
