"""Offline schema mutation checks; this is not a factual review."""
import copy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from locality_pack import load_pack, LocalityPolicy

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

# Synthetic policy validates that a different ward count, namespace and host list
# can be supported without changing the validator or publishing a real locality.
policy=LocalityPolicy("np-fixture","fx-","fixture","fixture",
                      frozenset({"fixture.gov.np"}),(None,None,None))
synthetic=copy.deepcopy(p)
synthetic["locality_id"]="np-fixture"
for guide in synthetic["guides"]+synthetic["pending"]:
    guide["id"]="fx-"+guide["id"][3:]
    guide["dest"]="fixture:"+guide["id"]
    if guide["scope"]=="kirtipur": guide["scope"]="fixture"
    guide["url"]="https://fixture.gov.np/source"
for journey in synthetic["journeys"]:
    journey["services"]=["fx-"+ident[3:] for ident in journey["services"]]
for resource in synthetic["resources"]:
    resource["url"]="https://fixture.gov.np/source"
synthetic["wards"]=[[n,None,"https://fixture.gov.np/ward",None,None] for n in range(1,4)]
with TemporaryDirectory() as tmp:
    file=Path(tmp)/"fixture.json"
    def write(value):
        file.write_text(json.dumps(value,ensure_ascii=False),encoding="utf-8")
    write(synthetic)
    assert load_pack(file,policy)==synthetic
    try:load_pack(file)
    except ValueError:pass
    else:raise AssertionError("Unregistered locality accepted by default")
    for mutate in [
        lambda d:d["guides"][0].update(url="https://kirtipurmun.gov.np/source"),
        lambda d:d["guides"][0].update(dest="kirtipur:"+d["guides"][0]["id"]),
        lambda d:d["wards"].pop(),
        lambda d:d["wards"][0].__setitem__(1,"fake@fixture.gov.np"),
        lambda d:d.update(current_verified=True),
    ]:
        value=copy.deepcopy(synthetic);mutate(value);write(value)
        try:load_pack(file,policy)
        except ValueError:pass
        else:raise AssertionError("Cross-locality or unqualified record accepted")
print("PASS: Synthetic locality policy supports a different ward count and isolates namespaces and sources")
