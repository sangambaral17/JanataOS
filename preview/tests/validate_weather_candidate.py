"""Synthetic weather qualification: never fetch actual readings."""
import copy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"monitoring"))
import weather_candidate as w

NOW=1796893200
base={"latitude":27.68,"longitude":85.28,"utc_offset_seconds":0,
      "current_units":dict(w.UNITS),
      "current":{"time":NOW-60,"interval":900,"temperature_2m":14.2,
                 "relative_humidity_2m":66,"wind_speed_10m":5.4}}
encode=lambda d:json.dumps(d).encode()
s=w.normalize(encode(base),NOW)
assert s["kind"]=="model_estimate_not_station_observation" and s["publication_allowed"] is False
assert s["valid_s"]==NOW-60 and s["expires_s"]==NOW-60+w.MAX_AGE
assert s["values"]["temperature_2m"]==14.2
bad=[]
for mutate in [
    lambda d:d.update(latitude=40),
    lambda d:d.update(utc_offset_seconds=20700),
    lambda d:d.update(error=True),
    lambda d:d["current_units"].update(temperature_2m="°F"),
    lambda d:d["current"].update(time=NOW-w.MAX_AGE),
    lambda d:d["current"].update(time=NOW+901),
    lambda d:d["current"].update(interval=0),
    lambda d:d["current"].update(temperature_2m=None),
    lambda d:d["current"].update(relative_humidity_2m=101),
    lambda d:d["current"].update(wind_speed_10m=-1),
    lambda d:d["current"].update(temperature_2m=float("nan")),
    lambda d:d["current"].update(relative_humidity_2m=True),
]:
    d=copy.deepcopy(base);mutate(d);bad.append(encode(d))
bad.extend([b'not json',b'{"latitude":1,"latitude":2}',b'x'*(w.MAX_BYTES+1)])
for raw in bad:
    try:w.normalize(raw,NOW)
    except (ValueError,KeyError,TypeError):pass
    else:raise AssertionError("invalid weather fixture accepted")
with TemporaryDirectory() as t:
    p=Path(t)/"private"
    assert w.status(p,NOW)=="unavailable"
    result=w.retain(p,encode(base),NOW)
    old=(p/"last_valid.json").read_bytes()
    assert (p/(result["raw_sha256"]+".json")).exists()
    assert w.status(p,NOW)=="private_candidate"
    try:w.retain(p,bad[0],NOW)
    except ValueError:pass
    else:raise AssertionError("invalid replacement")
    assert old==(p/"last_valid.json").read_bytes()
    assert w.status(p,result["expires_s"])=="expired"
    with patch.object(w,"fetch",side_effect=AssertionError("network forbidden")),patch.object(sys,"argv",["test","--private-dir",str(p)]):
        assert w.main()==0
print("PASS: Private weather-model adapter, 15 invalid fixtures, retention, expiry and network-free status")
