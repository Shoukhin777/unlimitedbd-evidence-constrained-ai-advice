from __future__ import annotations
import json, hashlib, re

def obj(value, required, optional=()):
    if not isinstance(value,dict) or not required.issubset(value) or set(value)-set(required)-set(optional):
        raise ValueError("invalid object fields")

def label(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}",value):
        raise ValueError("invalid identifier")
    return value

def labels(value):
    if not isinstance(value,list) or len(value)>10000: raise ValueError("invalid identifiers")
    result=[label(x) for x in value]
    if len(set(result))!=len(result): raise ValueError("duplicate identifier")
    return sorted(result)

def integer(value, lo, hi):
    if type(value) is not int or not lo<=value<=hi: raise ValueError("integer out of range")
    return value

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def evaluate(d):
    obj(d,{'evidence','rules','fallback','proposal'})
    e=d['evidence']; rules=d['rules']; fallback=d['fallback']; label(fallback)
    if not isinstance(e,dict) or not isinstance(rules,list) or not rules: raise ValueError("invalid evidence/rules")
    allowed=set()
    for r in rules:
        obj(r,{'metric','minimum','advice'}); metric=label(r['metric']); advice=label(r['advice'])
        threshold=integer(r['minimum'],0,10**9)
        if metric not in e: raise ValueError("missing metric")
        if integer(e[metric],0,10**9)>=threshold: allowed.add(advice)
    if not allowed: allowed.add(fallback)
    key=digest({'evidence':e,'rules':rules,'fallback':fallback})
    p=d['proposal']
    if p is not None: obj(p,{'digest','advice'})
    valid=p is not None and p['digest']==key and p['advice'] in allowed if p is None or isinstance(p.get('advice'),str) else False
    return {'allowed':sorted(allowed),'digest':key,'accepted':valid,'advice':p['advice'] if valid else None,'execution_authorized':False}
