#!/usr/bin/env python3
"""Bind the release package to the exact bytes accepted by all browser jobs."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys

def verify_digests(raw, expected):
    digest=hashlib.sha256(raw).hexdigest()
    if len(expected)!=3 or any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in expected) or any(value!=digest for value in expected):
        raise ValueError("Tested HTML digests missing or different from package")
    return digest

def main():
    root=Path(__file__).resolve().parent
    artifact=root/"dist"/"index.html"
    raw=artifact.read_bytes()
    digest=verify_digests(raw,sys.argv[1:])
    sha=os.environ["GITHUB_SHA"]
    run=os.environ["GITHUB_RUN_ID"]
    repository=os.environ["GITHUB_REPOSITORY"]
    if not re.fullmatch(r"[0-9a-f]{40}",sha) or not run.isdigit() or repository!="sangambaral17/JanataOS":
        raise ValueError("Unexpected release provenance")
    manifest={"schema":"janataos.release.v1","repository":repository,"commit":sha,"run_id":run,
              "workflow_url":f"https://github.com/{repository}/actions/runs/{run}",
              "html":{"path":"index.html","bytes":len(raw),"sha256":digest},
              "tested_engines":["chromium","firefox","webkit-linux"],
              "release_scope":"synthetic citizen-testing preview; not production or deployed",
              "citizen_access_npr":0}
    (artifact.parent/"release.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print("PASS: Packaged HTML SHA256 matches all three tested browser artifacts: "+digest)

if __name__=="__main__":
    main()
