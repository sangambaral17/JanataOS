"""Validate actual downloaded reports plus malformed/extra-field rejection."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from review_reports import summarize, RECORD_IDS

root=Path(sys.argv[1])
outcome=root/"janataos-outcome.json"
correction=root/"janataos-correction.json"
catalogue=root/"janataos-sources.json"
summary=summarize([outcome,correction])
assert summary["accepted_outcome_files"]==1 and summary["accepted_correction_files"]==1 and summary["rejected_files"]==0
assert summary["verified_citizen_impact"] is False and summary["task_outcomes"]=={"completed":1}
assert summary["self_reported_savings_bands"]=={"unknown":1}
assert summary["correction_queue"]==[{"record":"health:facility","issue":"broken_link","file_count":1,"status":"unreviewed"}]
records=json.loads(catalogue.read_text(encoding="utf-8"))
assert records["schema"]=="janataos.catalogue.v1"
assert len(records["records"])==len(RECORD_IDS)==33
assert {r["id"] for r in records["records"]}==RECORD_IDS
assert all(r["current_verified"] is False and r["url"].startswith("https://") and r["evidence"] in ("historical_access","search_located") for r in records["records"])
assert sum(len(r["links"]) for r in records["records"])==46
for r in records["records"]:
    assert r["url"]==r["links"][0]["url"] and r["evidence"]==r["links"][0]["evidence"]
    assert all(set(link)=={"url","evidence","identified","current_verified"} and link["url"].startswith("https://") and link["identified"]=="2026-12-10" and link["current_verified"] is False for link in r["links"])
with TemporaryDirectory() as temp:
    valid=json.loads(outcome.read_text())
    cases=[dict(valid,synthetic=False),dict(valid,consent=False),dict(valid,ease=True),dict(valid,ease=6),dict(valid,extra="synthetic-extra"),dict(valid,savings_band=[]),{"schema":"janataos.correction.v1","consent":True,"record":"unknown:record","issue":"broken_link"}]
    paths=[]
    for i,case in enumerate(cases):
        p=Path(temp)/f"case{i}.json";p.write_text(json.dumps(case));paths.append(p)
    for i,raw in enumerate(['{"schema":"a","schema":"b"}','not json','x'*4097]):
        p=Path(temp)/f"bad{i}.json";p.write_text(raw);paths.append(p)
    result=summarize(paths+[outcome,outcome])
    assert result["rejected_files"]==10 and result["accepted_outcome_files"]==2
    assert result["verified_citizen_impact"] is False
print("PASS: Actual outcome, correction, 33-record catalogue downloads and 10 malformed/nonconsenting report rejection cases")

checklist=(root/"janataos-kirtipur-birth.txt").read_text(encoding="utf-8")
assert "JanataOS — Kirtipur — Birth registration" in checklist
assert "Selected ward: 4" in checklist and "[x] Parent and informant ID copies" in checklist
assert "current applicability unconfirmed" in checklist and "donidcr.gov.np" in checklist
print("PASS: Actual Kirtipur birth registration checklist contains ward, document marks and source caution")
