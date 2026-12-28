"""Twenty deterministic smoke cases. Timings cover local analysis only."""
import json
from pathlib import Path
from time import perf_counter
from .pipeline import analyze

def run():
    db=json.loads(Path(__file__).with_name('seed.json').read_text(encoding='utf8'))
    base=db['rows'][6]
    log=base["log"]
    records=[]
    def case(group,label,expected,field,**kwargs):
        row=dict(id=-1,title=label,text="",code=False,events=[])
        row.update(kwargs)
        start=perf_counter()
        result=analyze(row,db)
        elapsed=(perf_counter()-start)*1000
        actual=field(result)
        records.append(dict(group=group,label=label,expected=expected,actual=actual,
                            passed=actual==expected,ms=round(elapsed,2)))

    for text,expected in [("a b c d",None),("a brand new unseen vocabulary",0),
                          ("breadth FIRST search explores A",100),("breadth first search explores a comet",83)]:
        case("Text",text,expected,lambda a:a["score"],text=text)
    for name,text,expected in [
        ("Renamed variables",db["rows"][7]["text"].replace("valid","out"),"same structure"),
        ("Invalid syntax","def foo(:","unavailable"),("Tiny code","x=3","unavailable"),
        ("Different control flow","def cube(x):\n    if x == 1: return 1\n    return x*x*x","different")]:
        case("Python",name,expected,lambda a:"unavailable" if "note" in a["structure"] else
             "same structure" if a["structure"]["score"]==1 else "different",code=True,text=text)
    for name,claim,expected in [("Same split","Run A17 test accuracy: 82.7%","Agrees"),
        ("Wrong split value","Run A17 test accuracy: 94.2%","Mismatch"),
        ("Unknown run","Run A18 test accuracy: 94.2%","Unverified"),
        ("Ambiguous split","Run A17 test and validation accuracy: 82.7%","Unverified")]:
        case("Results",name,expected,lambda a:a["checks"][0]["state"],text=claim,log=log)
    for name,policy,usage,expected in [("Banned use","none","generation",True),
        ("Declared use","disclosed","generation",False),("Proofreading","proofreading","proofreading",False),
        ("Generation","proofreading","generation",True)]:
        case("Declarations",name,expected,lambda a:"Policy review" in a["reasons"],
             policy=policy,assistance=usage,disclosure="Synthetic example",text="Test")
    for name,text,draft,expected in [("New percent","Accuracy 86%","Accuracy 85%",True),
        ("Stable value","Accuracy 86%","Accuracy 86%",False),("Changed timing","Runtime 32 ms","Runtime 45 ms",True),
        ("Untracked unit","Mass 45 kg","Mass 32 kg",False)]:
        case("Drafts",name,expected,lambda a:"absent from draft" in a["observations"],text=text,draft=draft)
    return records

if __name__=="__main__":
    rows=run()
    print(json.dumps(rows,indent=2))
    assert all(r["passed"] for r in rows)

