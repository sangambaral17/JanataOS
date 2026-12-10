#!/usr/bin/env python3
"""Local, synthetic-only pilot report validation; no network or persistent records."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

MODULES={"tools","pay","sewa","benefits","health","employment","education","agriculture","live","ask"}
OUTCOMES={"completed","partial","not_completed"}
BANDS={"unknown","none","under100","100to499","500plus"}
ISSUES={"broken_link","outdated","translation","scope","accessibility"}
KEYS={"schema","synthetic","consent","module","outcome","ease","savings_band"}
CORRECTION_KEYS={"schema","consent","record","issue"}
RECORDS={
"sewa": "birth marriage migration death divorce local",
"benefits": "senior disability children single widow indigenous social",
"health": "facility insurance provider",
"employment": "localwork foreignwork labourapproval publicjobs",
"education": "scholarship vocational ctevtgrant exam",
"agriculture": "market farmtraining farmtech farmservice",
"live": "weather river disaster air quake",
}
RECORD_IDS={f"{sector}:{record}" for sector, records in RECORDS.items() for record in records.split()}

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError("duplicate_key")
        result[key]=value
    return result

def read_report(path):
    if not path.is_file() or path.is_symlink(): raise ValueError("not_regular_file")
    with path.open("rb") as f: raw=f.read(4097)
    if len(raw)>4096: raise ValueError("size")
    value=json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    if not isinstance(value,dict): raise ValueError("schema")
    return value

def is_member(v,allowed):
    return isinstance(v,str) and v in allowed

def classify(value):
    schema=value.get("schema")
    if schema=="janataos.outcome.v1":
        if (set(value)!=KEYS or value["synthetic"] is not True or value["consent"] is not True
            or not is_member(value["module"],MODULES) or not is_member(value["outcome"],OUTCOMES)
            or type(value["ease"]) is not int or not 1<=value["ease"]<=5
            or not is_member(value["savings_band"],BANDS)):
            raise ValueError("invalid_outcome")
        return "outcome"
    if schema=="janataos.correction.v1":
        if (set(value)!=CORRECTION_KEYS or value["consent"] is not True
            or not is_member(value["record"],RECORD_IDS) or not is_member(value["issue"],ISSUES)):
            raise ValueError("invalid_correction")
        return "correction"
    raise ValueError("unsupported_schema")

def summarize(paths):
    outcomes=Counter(); modules=Counter(); bands=Counter(); ease=Counter(); corrections=Counter(); rejected=0
    for path in paths:
        try:
            v=read_report(path);kind=classify(v)
        except (OSError,ValueError,UnicodeError,RecursionError,TypeError):
            rejected+=1;continue
        if kind=="outcome":
            outcomes[v["outcome"]]+=1;modules[v["module"]]+=1;bands[v["savings_band"]]+=1;ease[str(v["ease"])]+=1
        else:
            corrections[(v["record"],v["issue"])]+=1
    return {"schema":"janataos.review.v1","synthetic_only":True,"verified_citizen_impact":False,
            "method":"Counts of accepted report files, not unique people. No deduplication or verified savings. Do not publish as public impact.",
            "accepted_outcome_files":sum(outcomes.values()),"accepted_correction_files":sum(corrections.values()),"rejected_files":rejected,
            "task_outcomes":dict(outcomes),"modules":dict(modules),"ease_counts":dict(ease),"self_reported_savings_bands":dict(bands),
            "correction_queue":[{"record":r,"issue":i,"file_count":n,"status":"unreviewed"} for (r,i),n in sorted(corrections.items())]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports",nargs="+",type=Path)
    args=parser.parse_args()
    if len(args.reports)>1000: parser.error("maximum 1000 report files")
    report=summarize(args.reports)
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 1 if report["rejected_files"] else 0

if __name__=="__main__":
    sys.exit(main())
