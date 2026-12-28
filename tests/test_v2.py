import os, unittest, tempfile
from unittest.mock import patch
from backend.investigation import compare
from backend import main, storage

class Handoff(unittest.TestCase):
    def test_split(self):
        log = "run,split,metric,percent\nA17,validation,accuracy,94.2\nA17,test,accuracy,82.7\nB17,dev,accuracy,94.2\nA17,dev,precision,94.2"
        result = compare("Run A17 test accuracy: 94.2%",log)[0]
        self.assertEqual(result["alternatives"],[{"row":2,"split":"validation"}])
        self.assertEqual(result["gap"],"11.5")
        self.assertEqual(compare("Run A17 test accuracy: 82.7%",log)[0]["state"],"Agrees")
        self.assertEqual(compare("Run A17 dev accuracy: 94.2%",log)[0]["state"],"Unverified")

    def test_hosted_guard(self):
        with patch.dict(os.environ,{"TRACELEARN_HOSTED":"1","DATABASE_URL":""},clear=True):
            with self.assertRaises(RuntimeError):
                main.health()

    def test_student(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{"FOLIO_DB":d+"/test.db","TRACELEARN_STUDENT_PASSWORD":"sample","TRACELEARN_HOSTED":""}):
            with self.assertRaises(main.HTTPException):
                main.login(main.Profile(role="student"))
            self.assertTrue(main.login(main.Profile(role="student",passphrase="sample"))["token"])

