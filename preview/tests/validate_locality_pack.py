"""Offline schema mutation checks; this is not a factual review."""
import copy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from locality_pack import load_pack

p=load_pack(Path(__file__).resolve().parents[1]/"localities"/"np-kirtipur.json")
assert len(p["guides"])==41 and len(p["pending"])==3 and len(p["journeys"])==6
cases=[
lambda d:d.update(current_verified=True),
lambda d:d["pending"][0].update(fee=["अनिश्चित","Unverified"]),
lambda d:d["pending"][0].update(evidence="historical_municipal"),
lambda d:d.update(unexpected="extra"),
lambda d:d["guides"].append(copy.deepcopy(d["guides"][0])),
lambda d:d["guides"][0].update(url="https://example.invalid/"),
lambda d:d["guides"][0].update(url="https://kirtipurmun.gov.np/\n"),
lambda d:d["guides"][0].update(scope="district"),
lambda d:d["resources"][0].update(posted="2099-01-01"),
lambda d:d["resources"][0].update(current_verified=True),
lambda d:d["journeys"][0]["services"].append("kt-unknown"),
lambda d:d["journeys"][0]["services"].append(d["journeys"][0]["services"][0]),
lambda d:d["journeys"].append(copy.deepcopy(d["journeys"][0])),
lambda d:d["wards"][0].__setitem__(1,"unknown@example.invalid"),
]
with TemporaryDirectory() as tmp:
    file=Path(tmp)/"pack.json"
    for mutate in cases:
        d=copy.deepcopy(p);mutate(d);file.write_text(json.dumps(d,ensure_ascii=False),encoding="utf-8")
        try:load_pack(file)
        except (ValueError,KeyError,TypeError):pass
        else:raise AssertionError("invalid locality accepted")
    for raw in ['{"schema":"a","schema":"b"}','{"schema":NaN}']:
        file.write_text(raw)
        try:load_pack(file)
        except ValueError:pass
        else:raise AssertionError("invalid JSON accepted")
print("PASS: Locality schema rejects 16 malformed or unqualified fixtures")
