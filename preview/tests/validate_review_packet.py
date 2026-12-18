"""Offline review-packet integrity and scope checks."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_review_packet import build, DOCUMENTS

with TemporaryDirectory() as directory:
    path = Path(directory)
    m = build(path)
    assert m["page_assignments"] == 104 and m["service_assignments"] == 44
    assert m["review_completed"] is False and m["inventory_complete"] is False
    assert json.loads((path / "manifest.json").read_text()) == m
    for name, digest in m["files"].items():
        assert hashlib.sha256((path / name).read_bytes()).hexdigest() == digest
    with (path / "page-review.csv").open(encoding="utf-8-sig", newline="") as f:
        pages = list(csv.DictReader(f))
    assert {(r["document_id"], int(r["page"])) for r in pages} == {(doc, p) for doc, count, _, _ in DOCUMENTS for p in range(1, count+1)}
    assert all(r["review_status"] == "unreviewed" and not r["review_notes"] for r in pages)
    with (path / "service-review.csv").open(encoding="utf-8-sig", newline="") as f:
        services = list(csv.DictReader(f))
    assert len(services) == 44 and len({r["service_id"] for r in services}) == 44
    assert all(r["current_verified"] == "false" and r["review_status"] == "unreviewed" and not r["current_authority_url"] for r in services)
print("PASS: Human review packet: all 104 page assignments and 44 service assignments remain unreviewed")
