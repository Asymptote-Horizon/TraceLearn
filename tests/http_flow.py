import os
for key in ("TRACELEARN_HOSTED","TRACELEARN_STATIC","TRACELEARN_STUDENT_PASSWORD","TRACELEARN_FACULTY_PASSWORD","DATABASE_URL"):
    os.environ.pop(key,None)
"""Exercise the compiled frontend proxy, FastAPI and disposable SQLite over HTTP."""
import httpx,os,tempfile,subprocess,sys,time
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    env=dict(os.environ,FOLIO_DB=d+"/test.sqlite3",TRACELEARN_FACULTY_PASSWORD="test-pass",OPENROUTER_API_KEY="")
    ps=[]
    try:
        for cmd in [[sys.executable,"-m","uvicorn","backend.main:app","--port",os.getenv("TEST_API_PORT","8000")],["node","node_modules/next/dist/bin/next","start","-H","127.0.0.1","-p","3067"]]:
            ps.append(subprocess.Popen(cmd,env=env))
        c=httpx.Client(base_url="http://127.0.0.1:3067/api/",trust_env=False,timeout=20)
        for _ in range(45):
            assert all(p.poll() is None for p in ps)
            try:
                if c.get("health").is_success:break
            except httpx.HTTPError:pass
            time.sleep(1)
        assert Path(env["FOLIO_DB"]).exists()
        def post(route,body,auth=None):
            r=c.post(route,json=body,headers=auth)
            r.raise_for_status()
            return r.json()
        assert c.post("session",json={"role":"faculty"}).status_code==401
        def login(role):
            data=post("session",{"role":role,"passphrase":"test-pass"})
            return {"Authorization":"Bearer "+data["token"]}
        faculty,student=login("faculty"),login("student")
        assert c.get("validation",headers=student).status_code==403
        assert len(c.get("validation",headers=faculty).json())==20
        data=post("submissions",{"version":0,"items":[dict(title="Live",text=Path("examples/report.txt").read_text(),log=Path("examples/results.csv").read_text())]},student)
        assert data["rows"][0]["analysis"]["checks"][0]["gap"]=="11.5"
        for auth,action in [(faculty,"Question"),(student,"Response"),(faculty,"Revision requested"),(student,"Appealed"),(faculty,"Accepted")]:
            data=post("submissions/10/events",dict(version=data["version"],action=action,note="Test message"),auth)
        assert c.get("workspace",headers=student).json()["rows"][0]["status"]=="Accepted"
        print("PASS: proxy, faculty guard, validation, upload, metric trace, question, reply, revision, appeal, acceptance")
    finally:
        for p in ps:
            p.terminate()
            p.wait(timeout=10)

