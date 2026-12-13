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
    wards = [{"ward": n, "published_email": email, "source_url": url,
              "current_verified": "false", "review_status": "unreviewed",
              "confirmed_contact": "", "office_address": "", "latitude": "", "longitude": "",
              "coordinate_source": "", "boundary_source": "", "accessibility": "", "review_notes": ""}
             for n,email,url,_,_ in pack["wards"]]
    publications = [{"publication_id": e["id"], "title_ne": e["ne"], "title_en": e["en"],
                     "posted": e["posted"], "source_url": e["url"], "current_verified": "false",
                     "review_status": "unreviewed", "current_authority_url": "", "deadline": "",
                     "applicability": "", "review_notes": ""} for e in pack["resources"]]
    gates = [
        ("P01","Founder","Confirm release scope and explicit production authorization"),
        ("P02","Municipal focal point","Confirm current citizen charter, service inventory and official links"),
        ("P03","Municipal revenue office","Confirm applicable fee schedules, amendments, exceptions and units"),
        ("P04","Ward representatives","Confirm all ten ward contacts, entrances and accessibility"),
        ("P05","GIS reviewer","Verify coordinate provenance, missing points and official ward boundaries"),
        ("P06","Language reviewer","Review Nepali terminology, English and optional Nepal Bhasa"),
        ("P07","Accessibility reviewer","Manual keyboard, screen reader, contrast and physical-device tests"),
        ("P08","Citizen pilot coordinator","Consent-based usability sessions; no private case collection"),
        ("P09","Monitoring reviewer","Provider rights, model/observation distinction, freshness and failure states"),
        ("P10","Release operator","Verify exact candidate manifest, rollback package and hosting configuration"),
        ("P11","Release operator","After authorized upload verify live hashes, headers, routes and sitemap"),
        ("P12","Municipal focal point","Agree on correction channel, response responsibilities and review cadence"),
    ]
    write_csv(dest / "ward-review.csv", list(wards[0]), wards)
    write_csv(dest / "publication-review.csv", list(publications[0]), publications)
    write_csv(dest / "pilot-gates.csv", ["gate_id","proposed_role","requirement","status","evidence_reference","review_date","review_notes"],
              [{"gate_id": id, "proposed_role": role, "requirement": task, "status": "pending",
                "evidence_reference": "", "review_date": "", "review_notes": ""} for id,role,task in gates])
    (dest / "PILOT-HANDBOOK.txt").write_text(
        "JanataOS — जनताको डिजिटल साथी | Kirtipur independent public-interest pilot\n"
        "Founder: Sangam Baral. Proposed for municipal review; no endorsement or partnership is implied.\n"
        "Citizens pay NPR 0 to JanataOS. No mandatory accounts, ads or paid APIs. Official fees are separate.\n\n"
        "Pilot workflow: (1) review source and ward sheets, (2) reconcile corrections against original sources, "
        "(3) test with consenting citizens on actual phones, (4) approve a specific release manifest, "
        "(5) publish only after explicit founder authorization, (6) verify live site and retain rollback.\n"
        "Test birth registration, citizenship search, ward map, fee comparison, image target-size output, PDF editing, "
        "benefits, opportunity referrals, local issue draft, offline reload and bilingual keyboard navigation.\n"
        "Record only aggregate outcomes or synthetic examples. Do not collect personal documents, phone numbers, "
        "private GPS or identifiable complaints. JanataOS does not submit reports or provide emergency alerts.\n"
        "If information is disputed, keep current_verified=false until reviewed. Never overwrite a source with an "
        "unverified citizen report. Keep this packet separate from the public deployment ZIP.\n",
        encoding="utf-8")
    files = ["page-review.csv", "service-review.csv", "ward-review.csv", "publication-review.csv",
             "pilot-gates.csv", "PILOT-HANDBOOK.txt", "README.txt"]
    manifest = {"schema": "janataos.review_packet.v1", "locality": pack["locality_id"],
                "pack_revision": pack["revision"], "page_assignments": len(pages), "service_assignments": len(services),
                "review_completed": False, "inventory_complete": False, "ward_assignments": len(wards),
                "publication_assignments": len(publications), "pilot_gates": len(gates), "pilot_approved": False,
                "files": {name: hashlib.sha256((dest / name).read_bytes()).hexdigest() for name in files}}
    (dest / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "review")
    args = parser.parse_args()
    print(json.dumps(build(args.output), indent=2))
