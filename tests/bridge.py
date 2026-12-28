import os
for key in ("TRACELEARN_HOSTED","TRACELEARN_STATIC","TRACELEARN_STUDENT_PASSWORD","TRACELEARN_FACULTY_PASSWORD","DATABASE_URL"):
    os.environ.pop(key,None)
"""Run real endpoint functions over stdin in socket-restricted test environments."""
import tempfile
import os
import json
import sys
import re
from backend import main as api


def dispatch(req):
    path = req["path"]
    method = req["method"]
    data = req.get("data")
    auth = req.get("auth","")
    assert method.lower() in api.app.openapi()["paths"][re.sub(r"/\d+/", "/{submission_id}/",path)]
    if path=="/api/session":
        if method=="DELETE":
            api.logout(auth)
            return None
        return api.login(api.Profile(**data))
    if path=="/api/validation":
        return api.validation(auth)
    if path=="/api/workspace":
        return api.workspace(auth)
    if path=="/api/submissions":
        return api.submissions(api.Batch(**data),auth)
    if path=="/api/references":
        return api.add_references(api.Batch(**data),auth)
    if path.endswith("/events"):
        return api.event(int(path.split("/")[3]),api.Event(**data),auth)
    raise ValueError(path)


with tempfile.TemporaryDirectory() as tmp:
    os.environ["FOLIO_DB"]=os.path.join(tmp,"test.sqlite3")
    for line in sys.stdin:
        try:
            data=dispatch(json.loads(line))
            print(json.dumps({"data":data,"status":204 if data is None else 200}),flush=True)
        except api.HTTPException as exc:
            print(json.dumps({"data":{"detail":exc.detail},"status":exc.status_code}),flush=True)

