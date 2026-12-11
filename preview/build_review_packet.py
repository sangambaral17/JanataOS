#!/usr/bin/env python3
"""Create a blank human-review packet; never marks evidence as verified."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from locality_pack import load_pack

ROOT = Path(__file__).resolve().parent
DOCUMENTS = (
    ("municipal-charter-2076", 43, "https://kirtipurmun.gov.np/storage/01K56BJHJPQ3MJ0N896PS7WZKV.pdf?lang=en", "historical"),
    ("ward-charter-2076", 23, "https://kirtipurmun.gov.np/storage/01K56BJS3419K92GDGB7J5G23G.pdf?lang=en", "historical"),
    ("economic-act-2083", 38, "https://kirtipurmun.gov.np/storage/01M0RZM43TFRHE0WMHW138SF0N.pdf?lang=en", "published"),
)

def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def build(dest):
    pack = load_pack(ROOT / "localities" / "np-kirtipur.json")
    dest.mkdir(parents=True, exist_ok=True)
    pages = [{"document_id": doc, "page": page, "source_url": url.split("?")[0] + "#page=" + str(page),
              "source_class": cls, "review_status": "unreviewed", "service_ids": "", "fee_rows": "", "review_notes": ""}
             for doc, count, url, cls in DOCUMENTS for page in range(1, count + 1)]
    services = [{"service_id": g["id"], "title_ne": g["ne"], "title_en": g["en"], "source_url": g["url"],
                 "source_class": g["evidence"], "current_verified": "false", "review_status": "unreviewed",
                 "current_authority_url": "", "effective_date": "", "document_requirements": "", "fee_and_unit": "",
                 "processing_time": "", "office": "", "exceptions": "", "translation_review": "", "review_notes": ""}
                for g in pack["guides"] + pack["pending"]]
    write_csv(dest / "page-review.csv", list(pages[0]), pages)
    write_csv(dest / "service-review.csv", list(services[0]), services)
    (dest / "README.txt").write_text(
        "JanataOS — municipal review packet\n"
        "Blank review assignment, NOT a record of completed review.\n"
        "Reconcile each page and service title. Do not infer current rules from 2076 historical charters. "
        "Record conflicts, amendments and unknowns; confirm current authoritative source, effective date, "
        "requirements, fees and units, timing, office, exceptions and translation. "
        "No citizen identifiers or private cases. Do not upload reviewer notes to the public app. "
        "Completed review is not automatically imported; independent signoff and versioned content changes are required.\n",
        encoding="utf-8")
    files = ["page-review.csv", "service-review.csv", "README.txt"]
    manifest = {"schema": "janataos.review_packet.v1", "locality": pack["locality_id"],
                "pack_revision": pack["revision"], "page_assignments": len(pages), "service_assignments": len(services),
                "review_completed": False, "inventory_complete": False,
                "files": {name: hashlib.sha256((dest / name).read_bytes()).hexdigest() for name in files}}
    (dest / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "review")
    args = parser.parse_args()
    print(json.dumps(build(args.output), indent=2))
