"""Deterministic evidence for the review screen. Never execute submitted code."""
import ast
import csv
import io
import math
import re
from collections import Counter
from decimal import Decimal
from functools import lru_cache
from .similarity import TOKEN

POLICIES = {"proofreading":"Disclosed proofreading only", "none":"No generative assistance",
            "disclosed":"Declared assistance permitted"}
CLAIM = re.compile(r"\b(accuracy|precision|recall|f1)\s*(?:is|was|=|:|of)?\s*(\d{1,3}(?:\.\d+)?)\s*%",re.I)


def compare(text, log):
    if not log:
        return []
    reader = csv.DictReader(io.StringIO(log.lstrip("\ufeff")))
    keys = ["run","split","metric","percent"]
    if reader.fieldnames != keys:
        raise ValueError("Expected CSV header run,split,metric,percent")
    index = {}
    for n, r in enumerate(reader,2):
        if n>201 or None in r or not all(v and v.strip() for v in r.values()):
            raise ValueError("Provide up to 200 complete log rows.")
        key = tuple(r[k].strip().lower() for k in keys[:3])
        value = r["percent"].strip().rstrip("%")
        if not re.fullmatch(r"\d{1,3}(?:\.\d{1,6})?",value) or Decimal(value)>100 or key in index:
            raise ValueError(f"Check duplicate keys or invalid percentage on row {n}.")
        index[key] = (n,Decimal(value))
    out=[]
    for line,content in enumerate(text.splitlines(),1):
        runs=re.findall(r"\brun\s*[:=]?\s+([\w-]+)",content.lower())
        splits=re.findall(r"\b(train|test|validation|dev)\b",content.lower())
        for match in CLAIM.finditer(content):
            metric,value=match.groups()
            key=(runs[0] if len(runs)==1 else "",splits[0] if len(splits)==1 else "",metric.lower())
            pair=index.get(key)
            result=dict(line=line,metric=metric,reported=value,run=key[0],split=key[1],state="Unverified")
            if pair and Decimal(value)<=100:
                n,actual=pair
                gap=abs(Decimal(value)-actual)
                result.update(recorded=str(actual),gap=str(gap),row=n,state="Mismatch" if gap else "Agrees")
                if gap:
                    result["alternatives"] = [
                        {"row": other_row, "split": split}
                        for (run, split, name), (other_row, score) in index.items()
                        if run == key[0] and name == key[2] and split != key[1] and score == Decimal(value)
                    ][:5]
            out.append(result)
            if len(out)>=50:
                return out
    return out


@lru_cache(maxsize=64)
def structure(text):
    if len(text)>30000:
        return None
    try:
        tree=ast.parse(text)
        nodes=list(ast.walk(tree))
    except (SyntaxError,ValueError,RecursionError,MemoryError,OverflowError):
        return None
    if len(nodes)<15:
        return None
    kinds=[type(n).__name__ for n in nodes]
    return set(zip(kinds,kinds[1:],kinds[2:],kinds[3:])),[n.name for n in nodes if isinstance(n,ast.FunctionDef)][:5]


def nearest_code(row,db):
    if not row["code"]:
        return None
    parsed=structure(row["text"])
    if not parsed:
        return {"note":"Python structure unavailable for short, invalid or non-Python input."}
    grams,names=parsed
    best=dict(score=-1,functions=names)
    for other in db["rows"]:
        if other["id"]==row["id"] or not other["code"]:
            continue
        candidate=structure(other["text"])
        if candidate:
            common=len(grams & candidate[0])
            union=len(grams | candidate[0])
            if common/union>best["score"]:
                best.update(score=common/union,common=common,union=union,peer=other["id"])
    return best


def related(text,sources):
    # Require nontrivial vocabulary. Lexical retrieval is not semantic proof.
    docs=[Counter(w for w in TOKEN.findall(t.lower()) if len(w)>3) for t in [text,*sources.values()]]
    if len(docs[0])<6:
        return None
    df=Counter(k for d in docs for k in d)
    def vector(d):
        a={k:(1+math.log(n))*(1+math.log((1+len(docs))/(1+df[k]))) for k,n in d.items()}
        norm=math.sqrt(sum(x*x for x in a.values())) or 1
        return {k:v/norm for k,v in a.items()}
    query=vector(docs[0])
    best=None
    for name,d in zip(sources,docs[1:]):
        v=vector(d)
        common={k:q*v[k] for k,q in query.items() if k in v}
        score=sum(common.values())
        if len(common)>=3 and score>(best or {}).get("score",0):
            best=dict(name=name,score=score,terms=sorted(common,key=common.get,reverse=True)[:5])
    return best


def investigate(row,db,result,sources):
    log=row.get("log","")
    checks=compare(row["text"],log)
    conflict=next((c for c in checks if c["state"]=="Mismatch"),None)
    structure_match=nearest_code(row,db)
    allowed=set()
    peer=set()
    for h in result["hits"]:
        (peer if h["name"].startswith("Submission #") else allowed).update(h["indices"])
    mode=row.get("policy","proofreading")
    declared=row.get("assistance","unspecified")
    if declared=="unspecified":
        verdict="Review the free-text declaration." if row.get("disclosure") else "Disclosure missing. Ask for a declaration."
    elif declared=="none":
        verdict="Student reports no AI use."
    elif mode=="none" or (mode=="proofreading" and declared!="proofreading"):
        verdict="Declared assistance falls outside the selected rule. Clarify scope before deciding."
    elif not row.get("disclosure"):
        verdict="Tool use selected. Request details of the assistance."
    else:
        verdict="Declared category fits the rule. Verify the description."
    q=result["question"]
    if conflict:
        q=f"Run {conflict['run']} shows {conflict['recorded']}% on {conflict['split']}. How did you obtain {conflict['reported']}%? Identify the split and reproduce the calculation."
    elif structure_match and structure_match.get("functions"):
        q=f"Trace {structure_match['functions'][0]} with an empty input. Which condition would you change to handle a boundary case?"
    elif "breadth first" in row["text"].lower():
        q="If one route takes two legs of 12 and 13 minutes and another takes three legs of 5, 6 and 7, which does BFS choose? How would you minimise time?"
    elif checks:
        q="How did you separate training and test data? Give the numerator and denominator behind your reported metric."
    elif "primary key" in row["text"].lower():
        q="What duplicate records would the key prevent? Give a counterexample if one column is removed."
    answers=[e[2] for e in row["events"] if e[0]=="Response"]
    if answers:
        excerpt=" ".join(answers[-1].split())[:115]
        q=f'You wrote “{excerpt}”. '+("Which log entry would confirm that? Explain how you would reproduce the result." if conflict else "Give a counterexample and explain which assumption fails.")
    result.update(question=q,checks=checks,structure=structure_match,permitted=len(allowed),peerOnly=len(peer-allowed),
                  related=None if row["code"] else related(row["text"],sources),rule=POLICIES[mode],check=verdict,
                  reasons=[label for flag,label in [(conflict,"Result mismatch"),(peer-allowed,"Peer overlap"),
                  (structure_match and structure_match.get("score",0)>=.75,"Similar structure"),
                  ("outside" in verdict,"Policy review"),("missing" in verdict,"Missing disclosure")] if flag])
    return result

