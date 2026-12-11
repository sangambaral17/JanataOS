"""Validate versioned municipal content before embedding; not a factual/legal review."""
import json
import re
from pathlib import Path
from datetime import date
from urllib.parse import urlparse

def require(condition, message):
    if not condition:
        raise ValueError(message)

def pair(v):
    return isinstance(v,list) and len(v)==2 and all(isinstance(x,str) and 0<len(x)<=500 and "<" not in x and ">" not in x for x in v)

def official(url):
    if not isinstance(url,str) or any(ord(c)<=32 or ord(c)==127 for c in url): return False
    p=urlparse(url)
    return p.scheme=="https" and p.netloc in {"kirtipurmun.gov.np","www.kirtipurmun.gov.np","donidcr.gov.np","ebps.kirtipurmun.gov.np","daokathmandu.moha.gov.np"} and not p.fragment and not any(c in url for c in '<>"\\')

def unique_object(pairs):
    obj={}
    for key,value in pairs:
        require(key not in obj,"duplicate JSON key")
        obj[key]=value
    return obj

def reject_constant(value):
    raise ValueError("invalid JSON constant")

def load_pack(path):
    raw=Path(path).read_bytes()
    require(len(raw)<=200000,"locality payload too large")
    p=json.loads(raw,object_pairs_hook=unique_object,parse_constant=reject_constant)
    require(set(p)=={"schema","locality_id","revision","identified","current_verified","guides","pending","groups","wards","resources","journeys"},"pack fields")
    require(p["schema"]=="janataos.locality.v1" and p["locality_id"]=="np-kirtipur" and p["current_verified"] is False,"invalid locality metadata")
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}\.\d+",p["revision"]) is not None,"revision")
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}",p["identified"]) is not None,"identified")
    groups=p["groups"]; require(len(groups)==len({g[0] for g in groups}) and all(len(g)==3 and pair(g[1:]) for g in groups),"groups")
    cats={g[0] for g in groups}; seen=set()
    base={"id","ne","en","keywords","category","url","evidence","scope","dest","icon","descNe","descEn"}
    for g in p["guides"]+p["pending"]:
        require(re.fullmatch(r"kt-[a-z0-9-]+",g["id"]) and g["id"] not in seen,"invalid or duplicate service id")
        seen.add(g["id"]);require(g["dest"]=="kirtipur:"+g["id"] and g["category"] in cats and official(g["url"]),"route/category/source")
        require(all(isinstance(g[k],str) and 0<len(g[k])<=500 and "<" not in g[k] and ">" not in g[k] for k in ("ne","en","keywords","icon","descNe","descEn")),"text")
        if g in p["pending"]:
            require(set(g)==base and g["evidence"] in {"department_listing","historical_listing"} and g["scope"]=="kirtipur","pending records must not contain unqualified claims")
        else:
            require(set(g)==base|{"docs","who","office","fee","time","note"} and g["evidence"] in {"national_faq","municipal_page","municipal_ebps","district_guidance","historical_municipal"} and g["scope"] in {"national","kirtipur","district"},"guide shape")
            require((g["evidence"],g["scope"]) in {("national_faq","national"),("municipal_page","kirtipur"),("municipal_ebps","kirtipur"),("district_guidance","district"),("historical_municipal","kirtipur")},"evidence scope mismatch")
            require(len(g["docs"])>=2 and all(pair(d) for d in g["docs"]) and all(pair(g[k]) for k in ("who","office","fee","time","note")),"bilingual content")
    require([w[0] for w in p["wards"]]==list(range(1,11)),"ward coverage")
    for w in p["wards"]:
        require(len(w)==5 and w[1]==f"ward{w[0]}.kirtipur@gmail.com" and official(w[2]) and (w[3:]==[None,None] or pair(w[3:])),"ward record")
    require(isinstance(p["resources"],list) and len(p["resources"])<=100,"resource count")
    resource_ids=set()
    for r in p["resources"]:
        require(set(r)=={"id","kind","ne","en","posted","url","evidence","current_verified"},"resource shape")
        require(re.fullmatch(r"[a-z0-9-]+",r["id"]) and r["id"] not in resource_ids,"resource id")
        resource_ids.add(r["id"])
        require(r["kind"] in {"law","notice"} and r["evidence"] in {"search_listing","cached_listing"} and r["current_verified"] is False,"resource qualification")
        require(pair([r["ne"],r["en"]]) and official(r["url"]),"resource title or URL")
        require(re.fullmatch(r"\d{4}-\d{2}-\d{2}",r["posted"]) and date.fromisoformat(r["posted"])<=date.fromisoformat(p["identified"]),"resource posted date")
    require(isinstance(p["journeys"],list) and 1<=len(p["journeys"])<=20,"journey count")
    journey_ids=set()
    guide_ids={g["id"] for g in p["guides"]}
    for j in p["journeys"]:
        require(set(j)=={"id","ne","en","services"},"journey shape")
        require(re.fullmatch(r"[a-z0-9-]+",j["id"]) and j["id"] not in journey_ids,"journey id")
        journey_ids.add(j["id"])
        require(pair([j["ne"],j["en"]]),"journey title")
        ids=j["services"]
        require(isinstance(ids,list) and 2<=len(ids)<=12 and len(set(ids))==len(ids) and set(ids)<=guide_ids,"journey guide references")
    return p
