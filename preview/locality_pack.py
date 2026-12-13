"""Validate versioned municipal content before embedding; not a factual/legal review."""
import json
import re
from pathlib import Path
from datetime import date
from dataclasses import dataclass
from urllib.parse import urlparse

def require(condition, message):
    if not condition:
        raise ValueError(message)

def pair(v):
    return isinstance(v,list) and len(v)==2 and all(isinstance(x,str) and 0<len(x)<=500 and "<" not in x and ">" not in x for x in v)

@dataclass(frozen=True)
class LocalityPolicy:
    """Repository-controlled publication policy, never inferred from a pack."""
    locality_id: str
    service_prefix: str
    route_prefix: str
    municipal_scope: str
    allowed_hosts: frozenset[str]
    ward_emails: tuple[str | None, ...]

    def __post_init__(self):
        for value in (self.locality_id, self.route_prefix, self.municipal_scope):
            require(isinstance(value,str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",value),"policy identifier")
        require(self.municipal_scope not in {"national","district"},"policy scope")
        require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*-",self.service_prefix) is not None,"policy service prefix")
        require(isinstance(self.allowed_hosts,frozenset) and bool(self.allowed_hosts) and all(re.fullmatch(r"[a-z0-9.-]+\.gov\.np",host) for host in self.allowed_hosts),"policy source hosts")
        require(isinstance(self.ward_emails,tuple) and 1<=len(self.ward_emails)<=100,"policy ward coverage")
        require(all(email is None or (isinstance(email,str) and re.fullmatch(r"[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",email)) for email in self.ward_emails),"policy ward contacts")

KIRTIPUR_POLICY=LocalityPolicy(
    locality_id="np-kirtipur",
    service_prefix="kt-",
    route_prefix="kirtipur",
    municipal_scope="kirtipur",
    allowed_hosts=frozenset({"kirtipurmun.gov.np","www.kirtipurmun.gov.np","donidcr.gov.np","ebps.kirtipurmun.gov.np","daokathmandu.moha.gov.np"}),
    ward_emails=tuple(f"ward{n}.kirtipur@gmail.com" for n in range(1,11)),
)

def official(url, policy=KIRTIPUR_POLICY):
    if not isinstance(url,str) or any(ord(c)<=32 or ord(c)==127 for c in url): return False
    p=urlparse(url)
    return p.scheme=="https" and p.netloc in policy.allowed_hosts and not p.fragment and not any(c in url for c in '<>"\\')

def unique_object(pairs):
    obj={}
    for key,value in pairs:
        require(key not in obj,"duplicate JSON key")
        obj[key]=value
    return obj

def reject_constant(value):
    raise ValueError("invalid JSON constant")

def load_pack(path, policy=KIRTIPUR_POLICY):
    require(isinstance(policy,LocalityPolicy),"explicit locality policy required")
    raw=Path(path).read_bytes()
    require(len(raw)<=200000,"locality payload too large")
    p=json.loads(raw,object_pairs_hook=unique_object,parse_constant=reject_constant)
    require(set(p)=={"schema","locality_id","revision","identified","current_verified","guides","pending","groups","wards","resources","journeys"},"pack fields")
    require(p["schema"]=="janataos.locality.v1" and p["locality_id"]==policy.locality_id and p["current_verified"] is False,"invalid locality metadata")
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}\.\d+",p["revision"]) is not None,"revision")
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}",p["identified"]) is not None,"identified")
    date.fromisoformat(p["revision"].split(".")[0]); date.fromisoformat(p["identified"])
    groups=p["groups"]; require(len(groups)==len({g[0] for g in groups}) and all(len(g)==3 and pair(g[1:]) for g in groups),"groups")
    cats={g[0] for g in groups}; seen=set()
    base={"id","ne","en","keywords","category","url","evidence","scope","dest","icon","descNe","descEn"}
    for g in p["guides"]+p["pending"]:
        require(re.fullmatch(re.escape(policy.service_prefix)+r"[a-z0-9]+(?:-[a-z0-9]+)*",g["id"]) and g["id"] not in seen,"invalid or duplicate service id")
        seen.add(g["id"]);require(g["dest"]==policy.route_prefix+":"+g["id"] and g["category"] in cats and official(g["url"],policy),"route/category/source")
        require(all(isinstance(g[k],str) and 0<len(g[k])<=500 and "<" not in g[k] and ">" not in g[k] for k in ("ne","en","keywords","icon","descNe","descEn")),"text")
        if g in p["pending"]:
            require(set(g)==base and g["evidence"] in {"department_listing","historical_listing"} and g["scope"]==policy.municipal_scope,"pending records must not contain unqualified claims")
        else:
            require(set(g)==base|{"docs","who","office","fee","time","note"} and g["evidence"] in {"national_faq","municipal_page","municipal_ebps","district_guidance","historical_municipal"} and g["scope"] in {"national",policy.municipal_scope,"district"},"guide shape")
            require((g["evidence"],g["scope"]) in {("national_faq","national"),("municipal_page",policy.municipal_scope),("municipal_ebps",policy.municipal_scope),("district_guidance","district"),("historical_municipal",policy.municipal_scope)},"evidence scope mismatch")
            require(len(g["docs"])>=2 and all(pair(d) for d in g["docs"]) and all(pair(g[k]) for k in ("who","office","fee","time","note")),"bilingual content")
    require([w[0] for w in p["wards"]]==list(range(1,len(policy.ward_emails)+1)),"ward coverage")
    for w,expected_email in zip(p["wards"],policy.ward_emails):
        require(len(w)==5 and w[1]==expected_email and official(w[2],policy) and (w[3:]==[None,None] or pair(w[3:])),"ward record")
    require(isinstance(p["resources"],list) and len(p["resources"])<=100,"resource count")
    resource_ids=set()
    for r in p["resources"]:
        require(set(r)=={"id","kind","ne","en","posted","url","evidence","current_verified"},"resource shape")
        require(re.fullmatch(r"[a-z0-9-]+",r["id"]) and r["id"] not in resource_ids,"resource id")
        resource_ids.add(r["id"])
        require(r["kind"] in {"law","notice"} and r["evidence"] in {"search_listing","cached_listing"} and r["current_verified"] is False,"resource qualification")
        require(pair([r["ne"],r["en"]]) and official(r["url"],policy),"resource title or URL")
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
