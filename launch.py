"""Windows demo launcher. Secrets are scoped to the backend child only."""
import os,sys,subprocess,shutil,time,webbrowser,getpass,urllib.request
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
npm=shutil.which("npm.cmd") or shutil.which("npm")
if not npm:
    sys.exit("Install Node.js 22 or newer with npm.")
venv=Path(".venv/Scripts/python.exe" if os.name=="nt" else ".venv/bin/python")
if not venv.exists():
    subprocess.run([sys.executable,"-m","venv",".venv"],check=True)
stamp=Path(".venv/installed.txt")
req=Path("requirements.txt").read_text()
if not stamp.exists() or stamp.read_text()!=req:
    subprocess.run([str(venv),"-m","pip","install","-r","requirements.txt"],check=True)
    stamp.write_text(req)
if not Path("node_modules/next").exists() or subprocess.call(["node","verify-next.cjs"]):
    subprocess.run([npm,"ci"],check=True)
subprocess.run(["node","verify-next.cjs"],check=True)
env=os.environ.copy()
if not Path(".env").exists() and not env.get("OPENROUTER_API_KEY"):
    key=getpass.getpass("Optional OpenRouter key (press Enter for local viva): ").strip()
    if key:
        env["OPENROUTER_API_KEY"]=key
front={k:v for k,v in os.environ.items() if k not in {"OPENROUTER_API_KEY","MOODLE_TOKEN","DATABASE_URL","TRACELEARN_STUDENT_PASSWORD","TRACELEARN_FACULTY_PASSWORD"}}
children=[]
try:
    children.append(subprocess.Popen([str(venv),"-m","uvicorn","backend.main:app","--host","127.0.0.1","--port","8000"]+(["--env-file",".env"] if Path(".env").exists() else []),env=env))
    children.append(subprocess.Popen(["node","node_modules/next/dist/bin/next","dev","--hostname","127.0.0.1","--port","3000"],env=front))
    opened=False
    while all(c.poll() is None for c in children):
        if not opened:
            try:
                with urllib.request.urlopen("http://127.0.0.1:3000/api/health",timeout=2) as r:
                    if r.status==200:
                        webbrowser.open("http://127.0.0.1:3000")
                        opened=True
                        print("TraceLearn running. Press Ctrl+C here to stop.")
            except OSError:
                pass
        time.sleep(1)
    sys.exit("A server stopped. Check ports 3000 and 8000.")
except KeyboardInterrupt:
    pass
finally:
    for child in children:
        if child.poll() is None:
            child.terminate()

