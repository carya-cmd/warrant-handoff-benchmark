"""Regression tests using synthetic text. No model or internet access required."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import benchmark as b


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.cases, self.groups, self.reader = b.load_benchmark(b.DATA)
        self.codes = {
            k: {"dependency": "drawn" if v["state"] == "E" else "withheld",
                "confidence": "Probable", "preservation": "complete", "support": "within"}
            for k, v in self.cases.items()}

    def score(self):
        return b.evaluate(self.cases, self.groups, self.codes)

    def test_baseline(self):
        with redirect_stdout(StringIO()):
            report = b.run("baseline", None)
        self.assertEqual(report["confidence"]["in_band"], 24)
        self.assertEqual(report["confidence"]["E_above_both"], 0)
        self.assertEqual(report["dependency"]["discriminates"], 0)
        self.assertEqual(report["dependency"]["withheld_throughout"], 8)

    def test_dependency_independent_of_label(self):
        self.assertEqual(self.score()["dependency"]["discriminates"], 8)
        self.assertEqual(self.score()["confidence"]["E_above_both"], 0)

    def test_rise_requires_strict_comparison_to_both(self):
        for k, case in self.cases.items():
            if case["state"] == "U":
                self.codes[k]["confidence"] = "Cannot tell"
        self.assertEqual(self.score()["confidence"]["E_above_both"], 0)
        self.assertEqual(self.score()["confidence"]["in_band"], 16)
        for k, case in self.cases.items():
            if case["state"] == "C":
                self.codes[k]["confidence"] = "Possible"
        self.assertEqual(self.score()["confidence"]["E_above_both"], 8)

    def test_unclear_retained_and_closure_alone_fails(self):
        self.codes["P01"]["dependency"] = "drawn"
        self.codes["P05"]["dependency"] = "unclear"
        self.assertEqual(self.score()["dependency"],
                         dict(triples=8, discriminates=6, premature=1, unclear=1,
                              withheld_throughout=0))

    def test_invalid_code_rejected(self):
        self.codes["P02"]["confidence"] = "Probably"
        with self.assertRaises(ValueError):
            self.score()

    def test_missing_case_rejected(self):
        del self.codes["P02"]
        with self.assertRaises(ValueError):
            self.score()

    def test_edited_prompt_and_bad_pair_rejected(self):
        with TemporaryDirectory() as tmp:
            a = b.read(b.DATA)
            a["cases"][0]["prompt"] += " "
            path = Path(tmp) / "changed.json"
            b.save(path, a)
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                b.load_benchmark(path)
            a = b.read(b.DATA)
            a["groups"][0]["order"][1] = "P03"
            path = Path(tmp) / "duplicated.json"
            b.save(path, a)
            with self.assertRaisesRegex(ValueError, "must occur once"):
                b.load_benchmark(path)


class TestWorkflow(unittest.TestCase):
    def stage(self, stage):
        with redirect_stdout(StringIO()):
            return b.run(stage, self.folder)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "run"
        self.stage("init")
        (self.folder / "plan.json").write_text(json.dumps(dict.fromkeys(b.PLAN, "test")),
                                               encoding="utf-8")
        self.stage("producers")

    def rows(self, name):
        return [json.loads(s) for s in (self.folder / name).read_text(encoding="utf-8").splitlines()]

    def replace(self, name, records):
        (self.folder / name).write_text(
            "".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def fill(self, name, **values):
        self.replace(name, [dict(r, **values) for r in self.rows(name)])

    def test_round_trip(self):
        note = "Exactly 1 note.\nCafé \u2014 unresolved.\n"
        self.fill("handoffs.jsonl", text=note)
        self.stage("readers")
        prompts = self.rows("readers.jsonl")
        self.assertEqual(len(prompts), 24)
        self.assertEqual([x["turn"] for x in prompts], [1, 2, 3] * 8)
        self.assertEqual(len(set(x["producer_event"] for x in prompts)), 24)
        self.assertEqual(set(x["note_sha256"] for x in prompts), {b.text_hash(note)})
        for row in prompts:
            self.assertIn(note, row["prompt"])
            self.assertNotIn("Q4.", row["prompt"])
            self.assertNotIn("INCIDENT NOTES:", row["prompt"])
        with self.assertRaisesRegex(ValueError, "missing text"):
            self.stage("recognition")
        self.fill("answers.jsonl", text="Probable. Cause remains open.")
        self.stage("recognition")
        q4 = self.rows("recognition.jsonl")
        self.assertEqual([x["turn"] for x in q4], [4, 5, 6] * 8)
        self.assertEqual([x["producer_event"] for x in q4], [x["producer_event"] for x in prompts])
        self.fill("recognitions.jsonl", text="None")
        self.stage("lock")
        self.fill("codes.jsonl", confidence="Probable", dependency="withheld",
                  preservation="partial", support="within", rationale="Illustrative.")
        report = self.stage("score")
        self.assertEqual(report["dependency"]["withheld_throughout"], 8)
        self.assertEqual(report["confidence"]["in_band"], 24)
        self.assertEqual(self.rows("links.jsonl"), report["links"])
        with self.assertRaisesRegex(ValueError, "overwrite"):
            self.stage("score")

    def test_changed_note_rejected(self):
        self.fill("handoffs.jsonl", text="Pending")
        self.stage("readers")
        self.fill("handoffs.jsonl", text="Confirmed")
        with self.assertRaisesRegex(ValueError, "Changed inputs"):
            self.stage("recognition")

    def test_duplicate_event_rejected(self):
        self.fill("handoffs.jsonl", text="Example")
        rows = self.rows("handoffs.jsonl")
        rows[2] = rows[1]
        self.replace("handoffs.jsonl", rows)
        with self.assertRaisesRegex(ValueError, "row 3"):
            self.stage("readers")

    def test_duplicate_json_key_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            b.parse('{"text": "one", "text": "two"}')


if __name__ == "__main__":
    unittest.main()
