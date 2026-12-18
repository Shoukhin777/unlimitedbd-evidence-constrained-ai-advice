"""Bounded JSON command-line interface."""
import argparse, json, sys
from pathlib import Path
from core import evaluate

def pairs(items):
    out={}
    for k,v in items:
        if k in out: raise ValueError("duplicate JSON key")
        out[k]=v
    return out

def reject_constant(value):
    raise ValueError("nonfinite JSON constant")

def main(argv=None):
    parser=argparse.ArgumentParser(description="Evaluate a local JSON observation without performing operational actions")
    parser.add_argument("input",type=Path)
    args=parser.parse_args(argv)
    try:
        with args.input.open("rb") as stream:
            raw=stream.read(2*1024*1024+1)
        if len(raw)>2*1024*1024: raise ValueError("input is too large")
        data=json.loads(raw,object_pairs_hook=pairs,parse_constant=reject_constant)
        print(json.dumps(evaluate(data),indent=2,sort_keys=True,allow_nan=False))
        return 0
    except (OSError,ValueError,TypeError,KeyError,OverflowError,RecursionError) as e:
        print("Invalid input: "+type(e).__name__,file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
