import unittest
from backend import humanizer as h
from backend.pipeline import analyze

FILLER = " We ran the experiment on a small set of examples during the lab session last week and wrote down what happened."


def run(text, **kw):
    return h.run(h.Input(text, None, **kw))


class Humanizer(unittest.TestCase):
    def test_hidden_characters(self):
        r = run("Gradient desc\u200bent updates weights." + FILLER)
        self.assertEqual(r.level, "low")
        self.assertEqual(r.findings[0]["kind"], "hidden-character")
        self.assertEqual(run("Pa\u0443load " + FILLER).findings[0]["kind"], "lookalike-letters")

    def test_hidden_innocent_controls(self):
        self.assertEqual(run("\ufeffPlain text with a leading byte order mark." + FILLER).level, "none")
        self.assertEqual(run("Family emoji \U0001F468\u200d\U0001F469 are fine." + FILLER).level, "none")
        self.assertEqual(run("Привет мир, это обычный русский текст без латиницы. " * 3).level, "none")

    def test_tortured_phrase(self):
        r = run("Counterfeit consciousness is a broad field." + FILLER)
        self.assertEqual(r.level, "low")
        self.assertEqual(r.findings[0]["kind"], "tortured-phrase")
        self.assertIsNone(r.confidence)

    def test_glossary_drift_uses_synonyms(self):
        r = run("The method follows the incline decline of the loss surface." + FILLER)
        self.assertEqual([f["kind"] for f in r.findings], ["glossary-drift"])
        self.assertEqual(run("The method follows gradient descent on the loss surface." + FILLER).level, "none")

    def test_two_kinds_give_medium_and_one_phrase_counts_once(self):
        both = run("Counterfeit consciousness and desc\u200bent." + FILLER)
        self.assertEqual(both.level, "medium")
        self.assertEqual(run("We apply slope plunge here." + FILLER).level, "low")

    def test_custom_glossary(self):
        r = run("The heap sort routine is shown here." + FILLER, glossary=("heap sort",))
        self.assertEqual(r.level, "none")
        r = run("The incline descent routine is shown here." + FILLER, glossary=("gradient descent",))
        self.assertEqual(r.level, "low")

    def test_insufficient_input(self):
        r = run("Too short")
        self.assertEqual(r.level, "insufficient")
        self.assertTrue(any("skipped" in x for x in r.limitations))
        self.assertEqual(run("").level, "insufficient")

    def test_never_reports_authorship(self):
        for text in ("Counterfeit consciousness." + FILLER, "plain." + FILLER):
            r = run(text)
            self.assertIsNone(r.confidence)
            self.assertTrue(any("not proof" in x for x in r.limitations))

    def test_code_hidden_and_lookalike_trigger(self):
        code = "def com\u200bpute(v\u0430lue):\n    return v\u0430lue + 1\n"
        r = run(code, code=True)
        self.assertEqual(r.level, "low")
        self.assertEqual({f["kind"] for f in r.findings}, {"hidden-character", "lookalike-letters"})
        self.assertIsNone(r.confidence)

    def test_code_skips_word_level_checks(self):
        code = "# Counterfeit consciousness and incline decline\ndef run_step(items):\n    total = 0\n    for x in items:\n        total += x\n    return total\n"
        r = run(code, code=True)
        self.assertEqual(r.level, "none")
        self.assertEqual(r.findings, [])
        self.assertTrue(any("code" in x for x in r.limitations))

    def test_code_innocent_and_empty_controls(self):
        self.assertEqual(run("def add(a, b):\n    return a + b\n", code=True).level, "none")
        self.assertEqual(run("   ", code=True).level, "insufficient")

    def test_pipeline_exposes_result(self):
        db = {"refs": [], "rows": []}
        row = dict(id=1, title="t", text="Counterfeit consciousness is studied." + FILLER, code=False, events=[])
        code_row = dict(id=2, title="c.py", text="# Counterfeit consciousness\ndef f(x):\n    return x\n", code=True, events=[])
        self.assertEqual(analyze(row, db)["rewrite"]["level"], "low")
        self.assertEqual(analyze(code_row, db)["rewrite"]["level"], "none")


if __name__ == "__main__":
    unittest.main()
