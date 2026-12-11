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
    assert m["ward_assignments"] == 10 and m["publication_assignments"] == 7 and m["pilot_gates"] == 12
    assert m["pilot_approved"] is False
    with (path / "ward-review.csv").open(encoding="utf-8-sig", newline="") as f:
        wards=list(csv.DictReader(f))
    assert {int(r["ward"]) for r in wards} == set(range(1,11))
    assert all(r["current_verified"]=="false" and r["review_status"]=="unreviewed" and not r["latitude"] and not r["boundary_source"] for r in wards)
    with (path / "publication-review.csv").open(encoding="utf-8-sig", newline="") as f:
        pubs=list(csv.DictReader(f))
    assert len(pubs)==7 and all(r["current_verified"]=="false" and not r["deadline"] for r in pubs)
    with (path / "pilot-gates.csv").open(encoding="utf-8-sig", newline="") as f:
        gates=list(csv.DictReader(f))
    assert len(gates)==12 and all(r["status"]=="pending" and not r["evidence_reference"] for r in gates)
print("PASS: Municipal review packet: 104 page, 44 service, 10 ward, 7 publication assignments; 12 pending pilot gates")
