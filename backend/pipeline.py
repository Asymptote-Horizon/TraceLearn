"""Build a local evidence report without exposing other students' text."""
from dataclasses import asdict
from .investigation import investigate
import re
from . import (code_analysis, consistency, disclosure, evidence, humanizer,
               provenance, report_analysis, similarity, text_analysis, understanding)


def analyze(row, db):
    text = row["text"]
    draft = row.get("draft", "")
    sources = {r["name"]:r["text"] for r in db["refs"]}
    sources.update({f"Submission #{r['id']}":r["text"] for r in db["rows"] if r["id"]!=row["id"]})
    sim = similarity.run(similarity.Input(text,sources))
    style = text_analysis.run(text_analysis.Input(text))
    policy = disclosure.run(disclosure.Input("Disclose proofreading",row.get("disclosure")))
    doc = report_analysis.run(report_analysis.Input(text,[0]))
    comparison = consistency.run(consistency.Input(doc.claims,draft))
    question = understanding.run(understanding.Input(str(row["id"]),re.split(r"[.!?]",text)[0],None)).question
    notes = []
    if row["code"]:
        code = code_analysis.run(code_analysis.Input(text,row["title"]))
        notes.append("Declaration candidates: "+(", ".join(code.symbols) or "none recognised")+". "+code.limitations[0])
        question = "Walk through an edge case in this implementation. Which line handles it?"
    draft_note = None
    if draft:
        score = provenance.run(provenance.Input(text,[draft])).draft_overlap
        draft_note = (str(score)+"% overlap with supplied draft." if score is not None else "Insufficient tokens.")+" Draft ownership and dates are unverified."
        notes.append("Figures absent from draft: "+", ".join(comparison.unchecked) if comparison.unchecked else "No new figures found for the supported units.")
    else:
        notes.append("Attach a draft at submission to compare numeric claims.")
    hits = [dict(name=k,count=len(v),indices=v) for k,v in sim.matches.items()]
    result = dict(score=sim.overlap_percent,covered=sim.covered_positions,total=sim.total_tokens,
                  hits=sorted(hits,key=lambda x:-x["count"]),checked=list(sources),
                  style=None if row["code"] else style.variation,lengths=style.sentence_lengths,
                  observations=" ".join(notes),draftNote=draft_note,question=question,
                  check=policy.rationale,authorship="Unassessed",citations=doc.citations,
                  rewrite=asdict(humanizer.run(humanizer.Input(text,draft,code=bool(row["code"])))))
    report = evidence.run(evidence.Input(str(row["id"]),result))
    final = investigate(row, db, dict(report.findings[0],methods=report.methods,limitations=report.limitations),sources)
    if final.get("rewrite", {}).get("level") in ("low", "medium"):
        reasons = final.setdefault("reasons", [])
        if "Text manipulation cues" not in reasons:
            reasons.append("Text manipulation cues")
    return final

