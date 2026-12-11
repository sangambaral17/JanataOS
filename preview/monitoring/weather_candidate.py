#!/usr/bin/env python3
"""Private, manual Kirtipur weather-model qualification; never publishes data."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import Request, build_opener
from usgs_candidate import NoRedirect, atomic_write, number, unique_object, invalid_constant

# Fixed municipal reference point, not a citizen's location.
LAT,LON=27.6779,85.2804
URL=("https://api.open-meteo.com/v1/forecast?latitude=27.6779&longitude=85.2804"
     "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
     "&temperature_unit=celsius&wind_speed_unit=kmh&timezone=GMT&timeformat=unixtime")
MAX_BYTES=64*1024
MAX_AGE=3600
UNITS={"time":"unixtime","interval":"seconds","temperature_2m":"°C",
       "relative_humidity_2m":"%","wind_speed_10m":"km/h"}

def now_seconds():
    return int(datetime.now(timezone.utc).timestamp())

def normalize(raw, now):
    if len(raw)>MAX_BYTES: raise ValueError("response_size")
    data=json.loads(raw.decode("utf-8"),object_pairs_hook=unique_object,parse_constant=invalid_constant)
    if not isinstance(data,dict) or data.get("error") or data.get("utc_offset_seconds")!=0:
        raise ValueError("unexpected_response")
    lat=number(data["latitude"],-90,90)
    lon=number(data["longitude"],-180,180)
    if abs(lat-LAT)>0.3 or abs(lon-LON)>0.3:
        raise ValueError("unexpected_model_grid")
    units=data["current_units"]
    if any(units.get(k)!=v for k,v in UNITS.items()): raise ValueError("unexpected_units")
    cur=data["current"]
    valid=cur["time"];interval=cur["interval"]
    if type(valid) is not int or not now-MAX_AGE<valid<=now+900:
        raise ValueError("invalid_or_stale_valid_time")
    if type(interval) is not int or not 60<=interval<=3600:
        raise ValueError("invalid_interval")
    values={k:number(cur[k],lo,hi) for k,lo,hi in [
        ("temperature_2m",-90,65),("relative_humidity_2m",0,100),("wind_speed_10m",0,500)]}
    return {"schema":"janataos.weather_candidate.v1","publication_allowed":False,
            "provider":"Open-Meteo","source_url":URL,"attribution":"Weather data by Open-Meteo.com",
            "license":"CC BY 4.0; free endpoint for non-commercial use only",
            "kind":"model_estimate_not_station_observation","retrieved_s":now,
            "valid_s":valid,"interval_s":interval,"expires_s":min(valid+MAX_AGE,now+MAX_AGE),
            "requested":{"latitude":LAT,"longitude":LON},"grid":{"latitude":lat,"longitude":lon},
            "units":UNITS,"values":values,"raw_sha256":hashlib.sha256(raw).hexdigest(),
            "limitations":"Private technical candidate only. Model valid time is not model-run time. Not a station measurement, warning, or safety determination."}

def fetch():
    req=Request(URL,headers={"Accept":"application/json","User-Agent":"JanataOS-private-qualification/1.0"})
    with build_opener(NoRedirect()).open(req,timeout=15) as res:
        if res.status!=200 or res.geturl()!=URL or res.headers.get_content_type()!="application/json":
            raise ValueError("unexpected_response")
        raw=res.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError("response_size")
    return raw

def retain(directory,raw,now):
    candidate=normalize(raw,now)
    directory.mkdir(mode=0o700,parents=True,exist_ok=True)
    atomic_write(directory/(candidate["raw_sha256"]+".json"),raw)
    atomic_write(directory/"last_valid.json",(json.dumps(candidate,ensure_ascii=False,indent=2)+"\n").encode())
    return candidate

def status(directory,now):
    try:
        with (directory/"last_valid.json").open("rb") as f: raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise ValueError("size")
        s=json.loads(raw)
        if s["schema"]!="janataos.weather_candidate.v1" or s["publication_allowed"] is not False:
            raise ValueError("schema")
        valid,retrieved,expires=(s[k] for k in ("valid_s","retrieved_s","expires_s"))
        if any(type(v) is not int for v in (valid,retrieved,expires)) or retrieved>now+60 or not retrieved-MAX_AGE<valid<=retrieved+900 or expires!=min(valid+MAX_AGE,retrieved+MAX_AGE):
            raise ValueError("time")
        return "expired" if now>=expires else "private_candidate"
    except (OSError,ValueError,KeyError,TypeError,RecursionError):
        return "unavailable"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-dir",type=Path,required=True)
    p.add_argument("--fetch",action="store_true",help="One explicit non-commercial qualification request")
    args=p.parse_args()
    repo=Path(__file__).resolve().parents[2];directory=args.private_dir.resolve()
    if directory==repo or repo in directory.parents: p.error("private directory must be outside repository")
    if not args.fetch:
        print(json.dumps({"status":status(directory,now_seconds()),"publication_allowed":False}))
        return 0
    try:
        candidate=retain(directory,fetch(),now_seconds())
        print(json.dumps({"status":"private_candidate","publication_allowed":False,"raw_sha256":candidate["raw_sha256"]}))
        return 0
    except (OSError,ValueError,KeyError,TypeError,RecursionError,OverflowError):
        print(json.dumps({"status":"refresh_failed","retained_status":status(directory,now_seconds()),"publication_allowed":False}))
        return 1

if __name__=="__main__":
    sys.exit(main())
