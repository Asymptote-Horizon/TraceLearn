import os
for key in ("TRACELEARN_HOSTED","TRACELEARN_STATIC","TRACELEARN_STUDENT_PASSWORD","TRACELEARN_FACULTY_PASSWORD","DATABASE_URL"):
    os.environ.pop(key,None)
import base64,io,os,tempfile,unittest
from unittest.mock import patch,Mock
from docx import Document
from backend import main as m, guidance, validation
from backend.investigation import compare

class Review(unittest.TestCase):
 def setUp(self):
    tmp=tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    env=patch.dict(os.environ,{"FOLIO_DB":tmp.name+"/test.db","OPENROUTER_API_KEY":""})
    env.start()
    self.addCleanup(env.stop)
    self.f="Bearer "+m.login(m.Profile(role="faculty"))["token"]
    self.s="Bearer "+m.login(m.Profile(role="student"))["token"]

 def test_benchmark(self):
    rows=validation.run()
    self.assertEqual(20,len(rows))
    self.assertTrue(all(r["passed"] for r in rows))

 def test_policy(self):
    body=m.Rule(version=0,policy="none")
    with self.assertRaises(m.HTTPException):m.policy(body,self.s)
    m.policy(body,self.f)
    data=m.submissions(m.Batch(version=1,items=[m.Submission(title="New",text="My work",assistance="generation")]),self.s)
    self.assertIn("Policy review",data["rows"][0]["analysis"]["reasons"])
    self.assertEqual("Disclosed proofreading only",data["rows"][1]["analysis"]["rule"])

 def test_followup(self):
    m.event(7,m.Event(version=0,action="Question",note="Why?"),self.f)
    result=m.event(7,m.Event(version=1,action="Response",note="I confused the splits"),self.s)
    self.assertIn("confused",result["rows"][2]["analysis"]["question"])
    rated=m.event(7,m.Event(version=2,action="Accepted",note="Explained",rubric=["Partial"]*3),self.f)
    self.assertEqual("Viva rubric",rated["rows"][6]["events"][-2][0])

 def test_duplicate(self):
    with self.assertRaises(ValueError):
        compare("Run R test accuracy: 80%","run,split,metric,percent\nR,test,accuracy,80\nR,test,accuracy,81")

 def test_openrouter(self):
    prompt=m.Prompt(version=0,context="approved")
    with self.assertRaises(m.HTTPException):m.suggest(7,prompt,self.s)
    with patch.object(guidance.httpx,"post") as post:
        self.assertIn("Local",m.suggest(7,prompt,self.f)["source"])
        post.assert_not_called()
        os.environ["OPENROUTER_API_KEY"]="mock"
        post.return_value.json.return_value={"choices":[{"message":{"content":"Explain this metric?"}}]}
        self.assertEqual("Explain this metric?",m.suggest(7,prompt,self.f)["question"])
        self.assertEqual("approved",post.call_args.kwargs["json"]["messages"][1]["content"])
        post.side_effect=guidance.httpx.TimeoutException("timeout")
        self.assertIn("Local",m.suggest(7,prompt,self.f)["source"])

 def test_docx(self):
    d=Document()
    d.add_paragraph("Test report")
    buf=io.BytesIO()
    d.save(buf)
    self.assertEqual("Test report",m.extract(m.Upload(kind="docx",content=base64.b64encode(buf.getvalue()).decode()),self.s)["text"])

