import tempfile
import unittest
from pathlib import Path
from backend import humanizer as h
from backend.pipeline import analyze
from tests import run_humanizer_holdout as holdout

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

    def test_types_found_and_checked(self):
        clean_prose = run("We ran the experiment during the lab session." + FILLER)
        self.assertEqual((clean_prose.types_found, clean_prose.types_checked), (0, 3))
        one_cue = run("Counterfeit consciousness is studied." + FILLER)
        self.assertEqual((one_cue.types_found, one_cue.types_checked), (1, 3))
        two_cues = run("Counterfeit consciousness and desc\u200bent." + FILLER)
        self.assertEqual((two_cues.types_found, two_cues.types_checked), (2, 3))
        clean_code = run("def add(a, b):\n    return a + b\n", code=True)
        self.assertEqual((clean_code.types_found, clean_code.types_checked), (0, 1))
        flagged_code = run("def com\u200bpute(v\u0430lue):\n    return v\u0430lue + 1\n", code=True)
        self.assertEqual((flagged_code.types_found, flagged_code.types_checked), (1, 1))
        short_clean = run("Too short")
        self.assertEqual((short_clean.types_found, short_clean.types_checked), (0, 1))
        short_hidden = run("hi\u200b")
        self.assertEqual((short_hidden.types_found, short_hidden.types_checked), (1, 1))

    def test_pipeline_exposes_result(self):
        db = {"refs": [], "rows": []}
        row = dict(id=1, title="t", text="Counterfeit consciousness is studied." + FILLER, code=False, events=[])
        clean_row = dict(id=3, title="clean", text="We checked simple sorting steps." + FILLER, code=False, events=[])
        code_row = dict(id=2, title="c.py", text="# Counterfeit consciousness\ndef f(x):\n    return x\n", code=True, events=[])
        flagged_res = analyze(row, db)
        clean_res = analyze(clean_row, db)
        code_res = analyze(code_row, db)
        self.assertEqual(flagged_res["rewrite"]["level"], "low")
        self.assertEqual(flagged_res["reasons"].count("Text manipulation cues"), 1)
        self.assertNotIn("Text manipulation cues", clean_res["reasons"])
        self.assertEqual(code_res["rewrite"]["level"], "none")
        self.assertNotIn("Text manipulation cues", code_res["reasons"])

    def test_holdout_runner_counts_without_percentages(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "human").mkdir()
            (base / "tool").mkdir()
            (base / "human" / "a.txt").write_text("Plain synthetic notes." + FILLER, encoding="utf-8")
            (base / "tool" / "b.txt").write_text("Counterfeit consciousness notes." + FILLER, encoding="utf-8")
            summary = holdout.evaluate(base)
            self.assertEqual(summary["texts_tested"], 2)
            self.assertEqual(summary["human"]["flagged"], 0)
            self.assertEqual(summary["tool"]["flagged"], 1)
            self.assertEqual(summary["tool"]["missed"], 0)
            report = holdout.format_report(summary)
            self.assertNotIn("%", report)
            empty_report = holdout.format_report(holdout.evaluate(base / "missing"))
            self.assertIn("unavailable", empty_report)


if __name__ == "__main__":
    unittest.main()
