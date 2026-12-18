"""Synthetic offline qualification fixtures; never request real data."""
import copy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"monitoring"))
import usgs_candidate as u

NOW=1796893200000
def feature(id="synthetic-1",lon=85,lat=28,mag=4.8):
    return {"type":"Feature","id":id,"geometry":{"type":"Point","coordinates":[lon,lat,12.3]},
            "properties":{"type":"earthquake","mag":mag,"time":NOW-60000,"updated":NOW-30000,"status":"reviewed","place":"Synthetic regional fixture"}}
def feed(features):
    return {"type":"FeatureCollection","metadata":{"url":u.URL,"status":200,"generated":NOW-1000,"count":len(features)},"features":features}
def encode(value):
    return json.dumps(value).encode()
base=feed([feature(),feature("outside",lon=120),feature("neighbor",lat=30)])
s=u.normalize(encode(base),NOW)
assert [e["id"] for e in s["events"]]==["neighbor","synthetic-1"]
assert s["publication_allowed"] is False and s["scope"]["not_national_boundary"] and s["state"]=="events_reported"
assert s["events"][0]["depth_km"]==12.3
assert u.normalize(encode(feed([])),NOW)["state"]=="no_matching_reports"
invalid=[]
for mutate in [
    lambda d:d["metadata"].update(generated=NOW-u.MAX_AGE_MS-1),
    lambda d:d["metadata"].update(generated=NOW+60001),
    lambda d:d["metadata"].update(count=9),
    lambda d:d["metadata"].update(url="https://example.invalid/"),
    lambda d:d["metadata"].update(status=500),
    lambda d:d["features"][0]["geometry"].update(coordinates=[85,91,12]),
    lambda d:d["features"][0]["properties"].update(mag=None),
    lambda d:d["features"][0]["properties"].update(time=NOW+1000000),
    lambda d:d["features"][0]["properties"].update(status="unrecognized"),
    lambda d:d["features"][0].update(id="../bad"),
    lambda d:d["features"][1].update(id=d["features"][0]["id"]),
    lambda d:d["features"][0]["properties"].update(place="\ninvalid"),
    lambda d:d["features"][0]["properties"].update(mag=float("nan")),
]:
    d=copy.deepcopy(base);mutate(d);invalid.append(encode(d))
invalid.extend([b'{"type":"FeatureCollection","type":"FeatureCollection"}',b'not json',b'x'*(u.MAX_BYTES+1)])
for raw in invalid:
    try:u.normalize(raw,NOW)
    except (ValueError,KeyError,TypeError):pass
    else:raise AssertionError("invalid fixture accepted")
with TemporaryDirectory() as t:
    p=Path(t)/"private"
    assert u.current_status(p,NOW)=="unavailable"
    good=u.retain(p,encode(base),NOW)
    before=(p/"last_valid.json").read_bytes()
    assert (p/(good["raw_sha256"]+".geojson")).exists()
    assert u.current_status(p,NOW)=="private_candidate"
    try:u.retain(p,invalid[0],NOW)
    except ValueError:pass
    else:raise AssertionError("stale update accepted")
    assert (p/"last_valid.json").read_bytes()==before
    assert u.current_status(p,good["expires_ms"])=="expired"
    # Status-only CLI does not touch the network.
    with patch.object(u,"fetch",side_effect=AssertionError("network forbidden")),patch.object(sys,"argv",["test","--private-dir",str(p)]):
        assert u.main()==0
print("PASS: USGS private adapter: regional bounds, empty semantics, 16 invalid fixtures, retained snapshot, expiry and network-free status")
