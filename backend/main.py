"""Local, single-institute demo API. Demo profile selection is not authentication."""
import json
import csv
import os
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from . import access, dashboard, batch, references, review, appeal, ingestion
from .pipeline import analyze
from .investigation import compare
from .guidance import propose

app = FastAPI(title="TraceLearn", version="2.0")
HERE = Path(__file__).resolve().parent
STUDENT, TEACHER = "Aarav Patil", "Dr. Neha Rao"


from .storage import transaction, database


def authorize(conn, auth):
    token = auth.removeprefix("Bearer ")
    row = conn.execute("SELECT role FROM sessions WHERE token=? AND expires>?", (token,time.time())).fetchone()
    if not row or not auth.startswith("Bearer "):
        raise HTTPException(401, "Session expired. Switch profile and sign in again.")
    return row[0]


def snapshot(db, version, role):
    result = dashboard.run(dashboard.Input("MITAOE", role, STUDENT), db["rows"])
    rows = [dict(r, analysis=analyze(r, db)) for r in result.rows]
    return dict(policy=db.get("policy","proofreading"), cloud=bool(os.getenv("OPENROUTER_API_KEY")), version=version, rows=rows, counts=result.counts,
                refs=db["refs"] if role=="faculty" else [])


def commit(conn, version, db, role):
    data = json.dumps(db, ensure_ascii=False)
    conn.execute("UPDATE workspace SET version=?,data=? WHERE id=1", (version+1,data))
    return snapshot(db, version+1, role)


def check_version(current, expected):
    if current != expected:
        raise HTTPException(409, "Workspace changed. Refresh the queue and try again.")


class Model(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class Profile(Model):
    passphrase:str=Field(default="",max_length=256)
    role: Literal["student","faculty"]


class Submission(Model):
    title: str = Field(min_length=1,max_length=300)
    text: str = Field(min_length=1,max_length=80000,pattern=r"^[^\x00]+$")
    owner: str = Field(default="",max_length=300)
    code: bool = False
    source: str = Field(default="Pasted text",max_length=320)
    draft: str = Field(default="",max_length=80000)
    log: str = Field(default="",max_length=40000)
    assistance: Literal["none","unspecified","proofreading","generation"] = "unspecified"
    disclosure: str = Field(default="",max_length=5000)


class Batch(Model):
    version: int
    items: list[Submission] = Field(min_length=1,max_length=20)


class Event(Model):
    version: int
    action: Literal["Question","Response","Accepted","Revision requested","Appealed"]
    rubric: list[Literal["Demonstrated","Partial","Unclear"]] = Field(default_factory=list,max_length=3)
    note: str = Field(min_length=1,max_length=5000)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@app.middleware("http")
async def no_cache(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/health")
def health():
    with transaction():
        return {"status":"ok","database":database()}


@app.post("/api/session")
def login(profile: Profile):
    role = access.run(access.Input("MITAOE",profile.role)).role
    required=os.getenv(f"TRACELEARN_{role.upper()}_PASSWORD")
    if required and not secrets.compare_digest(profile.passphrase.encode(),required.encode()):
        raise HTTPException(401,"Profile passphrase required or incorrect.")
    token = secrets.token_urlsafe(32)
    with transaction() as (conn,v,db):
        conn.execute("DELETE FROM sessions WHERE expires<=?", (time.time(),))
        conn.execute("INSERT INTO sessions VALUES (?,?,?)",(token,role,time.time()+28800))
        return dict(snapshot(db,v,role), token=token)


@app.delete("/api/session",status_code=204)
def logout(authorization: str = Header("")):
    with transaction() as (conn,_,__):
        conn.execute("DELETE FROM sessions WHERE token=?", (authorization.removeprefix("Bearer "),))
    return Response(status_code=204)


@app.get("/api/workspace")
def workspace(authorization: str = Header("")):
    with transaction() as (conn,v,db):
        return snapshot(db,v,authorize(conn,authorization))


@app.post("/api/submissions")
def submissions(body: Batch, authorization: str = Header("")):
    return upload("submissions",body,authorization)


@app.post("/api/references")
def add_references(body: Batch, authorization: str = Header("")):
    return upload("references",body,authorization)


def upload(kind, body, authorization):
    with transaction() as (conn,v,db):
        role = authorize(conn,authorization)
        check_version(v,body.version)
        faculty = role=="faculty"
        if not faculty and (kind=="references" or len(body.items)>1):
            raise HTTPException(403, "Only faculty can import batches or references.")
        ids = []
        start = max((r["id"] for r in db["rows"]),default=0)+1
        validated = batch.run(batch.Input([i.text.encode() for i in body.items],
                                          [i.title for i in body.items]),start)
        if validated.failures:
            raise HTTPException(422,"Check the uploaded text.")
        entries = []
        for raw, identifier in zip(body.items,validated.submission_ids):
            text = ingestion.run(ingestion.Input(raw.title,raw.text.encode())).text
            if kind=="references":
                ref = references.run(references.Input(raw.title,text,True))
                if any(x["name"]==raw.title for x in db["refs"]) or raw.title.startswith("Submission #"):
                    raise HTTPException(409,"Choose a unique reference name.")
                db["refs"].append(dict(name=raw.title,text=text,id=ref.reference_id))
            else:
                row = raw.model_dump()
                row["policy"]=db.get("policy","proofreading")
                try:
                    compare(text,raw.log)
                except (ValueError, csv.Error) as exc:
                    raise HTTPException(422,str(exc)) from exc
                owner = (raw.owner or raw.title) if faculty else STUDENT
                row.update(id=int(identifier),owner=owner,status="Pending",text=text,
                           events=[["Submitted",TEACHER if faculty else STUDENT,"",now()]])
                entries.append(row)
                ids.append(row["id"])
        db["rows"] = entries+db["rows"]
        return dict(commit(conn,v,db,role),created=ids)


@app.post("/api/submissions/{submission_id}/events")
def event(submission_id: int, body: Event, authorization: str = Header("")):
    with transaction() as (conn,v,db):
        role = authorize(conn,authorization)
        check_version(v,body.version)
        row = next((r for r in db["rows"] if r["id"]==submission_id),None)
        faculty = role=="faculty"
        if not row or (not faculty and row["owner"]!=STUDENT):
            raise HTTPException(404,"Submission unavailable.")
        action = body.action
        if faculty != (action in {"Question","Accepted","Revision requested"}):
            raise HTTPException(403,"This action is unavailable for your role.")
        if row["status"] not in ALLOWED[action]:
            raise HTTPException(409,"This action is unavailable at the current review stage.")
        if action=="Appealed":
            status = appeal.run(appeal.Input(str(submission_id),STUDENT,body.note)).status
        elif action=="Response":
            status = "Pending"
        else:
            status = review.run(review.Input(str(submission_id),TEACHER,action,body.note)).status
        if body.rubric:
            if len(body.rubric)!=3 or action not in {"Accepted","Revision requested"}:
                raise HTTPException(422,"Only faculty decisions can include a complete rubric.")
            row["events"].append(["Viva rubric",TEACHER," · ".join(f"{k}: {v}" for k,v in zip(("Reasoning","Implementation","Transfer"),body.rubric)),now()])
        row["status"] = status
        row["events"].append([action,TEACHER if faculty else STUDENT,body.note,now()])
        return commit(conn,v,db,role)


ALLOWED = {"Question":{"Pending","Revision requested"}, "Response":{"Awaiting response"},
           "Appealed":{"Revision requested"}, "Accepted":{"Pending","Revision requested","Appealed"},
           "Revision requested":{"Pending","Revision requested","Appealed"}}

class Rule(Model):
    version:int
    policy:Literal["proofreading","none","disclosed"]


def faculty_only(conn, auth):
    if authorize(conn,auth)!="faculty":
        raise HTTPException(403,"Faculty access required.")


@app.post("/api/policy")
def policy(body:Rule,authorization:str=Header("")):
    with transaction() as (conn,v,db):
        faculty_only(conn,authorization)
        check_version(v,body.version)
        db["policy"]=body.policy
        return commit(conn,v,db,"faculty")


class Prompt(Model):
    context:str=Field(min_length=1,max_length=1500)
    version:int


@app.post("/api/submissions/{submission_id}/suggest")
def suggest(submission_id:int,body:Prompt,authorization:str=Header("")):
    with transaction() as (conn,v,db):
        faculty_only(conn,authorization)
        check_version(v,body.version)
        row=next((r for r in db["rows"] if r["id"]==submission_id),None)
        if not row:
            raise HTTPException(404,"Unknown case.")
        fallback=analyze(row,db)["question"]
    return propose(body.context,fallback)


@app.get("/api/moodle")
def moodle_list(authorization:str=Header("")):
    from .moodle import assignments
    with transaction() as (conn,_,__):
        faculty_only(conn,authorization)
    try:
        return {"assignments":assignments()}
    except Exception:
        raise HTTPException(422,"Check MOODLE_URL, MOODLE_COURSE_ID, MOODLE_TOKEN and assignment permissions.")


class Upload(Model):
    content:str=Field(max_length=5600000)
    kind:Literal["docx","image"]


@app.post("/api/extract")
def extract(body:Upload,authorization:str=Header("")):
    from .ocr import read_image
    import io,base64,zipfile
    with transaction() as (conn,_,__):
        authorize(conn,authorization)
    try:
        data=base64.b64decode(body.content,validate=True)
        if body.kind=="docx":
            from docx import Document
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(f.file_size for f in z.infolist())>16000000 or len(z.infolist())>500:
                    raise HTTPException(422,"Word document too large.")
            doc=Document(io.BytesIO(data))
            parts=[p.text for p in doc.paragraphs]+[" ".join(c.text for c in r.cells) for t in doc.tables for r in t.rows]
            text="\n".join(parts)
        else:
            text=read_image(data)
        if not text.strip() or len(text)>80000:
            raise HTTPException(422,"Use 1 to 80,000 readable characters.")
        return {"text":text}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422,"Extraction failed. Check the document or install Tesseract for scans. You can paste text instead.")



@app.get("/api/validation")
def validation(authorization:str=Header("")):
    from .validation import run
    with transaction() as (conn,_,__):
        faculty_only(conn,authorization)
    return run()

# Next static export is served only when explicitly enabled.
if os.getenv("TRACELEARN_HOSTED") == "1" or os.getenv("TRACELEARN_STATIC") == "1":
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=HERE.parent / "out", html=True), name="frontend")
