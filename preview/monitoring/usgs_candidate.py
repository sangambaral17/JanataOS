#!/usr/bin/env python3
"""Private, manual Nepal-region earthquake feed qualification; never publishes data."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import Request, build_opener, HTTPRedirectHandler

URL="https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"
MAX_BYTES=4*1024*1024
MAX_FEATURES=10000
MAX_AGE_MS=15*60*1000
WEEK_MS=7*24*60*60*1000
BOX={"min_lat":26,"max_lat":31,"min_lon":80,"max_lon":89}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("redirect_denied")

def utc_ms():
    return int(datetime.now(timezone.utc).timestamp()*1000)

def number(v, low, high):
    if type(v) not in (float,int) or not low<=v<=high or not math.isfinite(v):
        raise ValueError("invalid_numeric")
    return v

def timestamp(v):
    if type(v) is not int or not 0<v<4_102_444_800_000:
        raise ValueError("invalid_timestamp")
    return v

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError("duplicate_key")
        result[key]=value
    return result

def invalid_constant(value):
    raise ValueError("invalid_json_constant")

def normalize(raw, now):
    if len(raw)>MAX_BYTES: raise ValueError("response_size")
    value=json.loads(raw.decode("utf-8"),object_pairs_hook=unique_object,parse_constant=invalid_constant)
    if not isinstance(value,dict) or value.get("type")!="FeatureCollection": raise ValueError("invalid_collection")
    meta=value["metadata"]
    if meta["url"]!=URL or meta["status"]!=200: raise ValueError("unexpected_feed")
    generated=timestamp(meta["generated"])
    if generated>now+60_000: raise ValueError("future_feed")
    if now-generated>MAX_AGE_MS: raise ValueError("stale_feed")
    features=value["features"]
    if not isinstance(features,list) or len(features)>MAX_FEATURES or type(meta["count"]) is not int or meta["count"]!=len(features):
        raise ValueError("count_mismatch")
    events=[];seen=set()
    for f in features:
        if f["type"]!="Feature" or f["geometry"]["type"]!="Point": raise ValueError("invalid_feature")
        event_id=f["id"]
        if not isinstance(event_id,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",event_id) or event_id in seen:
            raise ValueError("invalid_or_duplicate_id")
        seen.add(event_id)
        coords=f["geometry"]["coordinates"]
        if not isinstance(coords,list) or len(coords)!=3: raise ValueError("invalid_coordinates")
        lon=number(coords[0],-180,180);lat=number(coords[1],-90,90);depth=number(coords[2],-100,1000)
        p=f["properties"]
        if p["type"]!="earthquake": continue
        mag=number(p["mag"],4.5,10)
        origin=timestamp(p["time"]);updated=timestamp(p["updated"])
        if not generated-WEEK_MS-60_000<=origin<=generated+60_000 or not origin<=updated<=now+60_000:
            raise ValueError("invalid_event_time")
        if not BOX["min_lat"]<=lat<=BOX["max_lat"] or not BOX["min_lon"]<=lon<=BOX["max_lon"]: continue
        status=p.get("status")
        if status not in ("automatic","reviewed"): raise ValueError("unknown_event_status")
        place=p.get("place")
        if place is not None and (not isinstance(place,str) or len(place)>240 or any(ord(c)<32 for c in place)):
            raise ValueError("invalid_place")
        events.append({"id":event_id,"origin_ms":origin,"updated_ms":updated,"latitude":lat,"longitude":lon,
                       "depth_km":depth,"magnitude":mag,"review_status":status,"place":place,
                       "source_url":"https://earthquake.usgs.gov/earthquakes/eventpage/"+event_id})
    events.sort(key=lambda e:(-e["origin_ms"],e["id"]))
    return {"schema":"janataos.usgs_candidate.v1","publication_allowed":False,
            "source_url":URL,"attribution":"U.S. Geological Survey","retrieved_ms":now,"generated_ms":generated,
            "expires_ms":generated+MAX_AGE_MS,"raw_sha256":hashlib.sha256(raw).hexdigest(),
            "scope":{"bounds":BOX,"min_magnitude":4.5,"window_days":7,"not_national_boundary":True},
            "state":"events_reported" if events else "no_matching_reports",
            "limitations":"Private qualification only. Regional rectangle includes neighboring countries. Not complete detection, prediction, warning, or evidence of safety. Events may be revised.",
            "events":events}

def fetch():
    req=Request(URL,headers={"Accept":"application/json","User-Agent":"JanataOS-private-qualification/1.0"})
    with build_opener(NoRedirect()).open(req,timeout=15) as response:
        if response.status!=200 or response.geturl()!=URL or response.headers.get_content_type() not in ("application/json","application/geo+json"):
            raise ValueError("unexpected_response")
        raw=response.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError("response_size")
    return raw

def atomic_write(path,raw):
    fd,tmp=tempfile.mkstemp(prefix=".janataos-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def retain(directory,raw,now):
    snapshot=normalize(raw,now)
    directory.mkdir(mode=0o700,parents=True,exist_ok=True)
    # Raw checksum-addressed evidence is private; never commit or package it.
    atomic_write(directory/(snapshot["raw_sha256"]+".geojson"),raw)
    atomic_write(directory/"last_valid.json",(json.dumps(snapshot,ensure_ascii=False,indent=2)+"\n").encode())
    return snapshot

def current_status(directory,now):
    try:
        p=directory/"last_valid.json"
        with p.open("rb") as f: raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise ValueError("size")
        s=json.loads(raw)
        if s["schema"]!="janataos.usgs_candidate.v1" or s["publication_allowed"] is not False: raise ValueError("schema")
        generated=timestamp(s["generated_ms"])
        expiry=timestamp(s["expires_ms"])
        if expiry!=generated+MAX_AGE_MS or generated>now+60_000: raise ValueError("time")
        return "expired" if now>=expiry else "private_candidate"
    except (OSError,ValueError,KeyError,TypeError,RecursionError):
        return "unavailable"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-dir",required=True,type=Path,help="Directory outside this Git repository")
    parser.add_argument("--fetch",action="store_true",help="Make one explicit request; default is status only")
    args=parser.parse_args()
    repo=Path(__file__).resolve().parents[2]
    directory=args.private_dir.resolve()
    if directory==repo or repo in directory.parents: parser.error("private directory must be outside the repository")
    if not args.fetch:
        print(json.dumps({"status":current_status(directory,utc_ms()),"publication_allowed":False}))
        return 0
    try:
        raw=fetch()
        s=retain(directory,raw,utc_ms())
        print(json.dumps({"status":"private_candidate","publication_allowed":False,"matching_reports":len(s["events"]),"raw_sha256":s["raw_sha256"]}))
        return 0
    except (OSError,ValueError,KeyError,TypeError,RecursionError,OverflowError):
        print(json.dumps({"status":"refresh_failed","retained_status":current_status(directory,utc_ms()),"publication_allowed":False}))
        return 1

if __name__=="__main__":
    sys.exit(main())
