import importlib.util
import json
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "agentic-project-development/scripts/screen_hypotheses.py"
spec = importlib.util.spec_from_file_location("screen_hypotheses", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
screen = module.screen

base = dict(scope="lab", target="preview", baseline="v1", workload="interactive",
            oracle="full-output-v1", mechanism="truncate", condition="obs1")
candidate = dict(base, id="renamed", probe="compare the worst sample", ceiling=90, cost=1)
note = dict(base, receipt="run-1", title="stop early")
proof = {"run-1": dict(base, verdict="refuted")}


class Screening(unittest.TestCase):
    def test_new_session_preserves_evidence_not_wording(self):
        prior = json.loads(json.dumps([note]))
        resume = dict(candidate, id="resume", mechanism="checkpoint", ceiling=60, cost=2)
        tied = dict(resume, id="other", mechanism="batch", ceiling=30, cost=1)
        result = screen([candidate, resume, dict(resume, id="repeat"), tied],
                        prior, verified=proof, available=2)
        self.assertEqual(result, {"pick": "resume", "reasons": {
            "renamed": "refuted", "resume": "probe", "repeat": "duplicate", "other": "deferred"}})
        self.assertEqual(prior, [note])

    def test_only_current_matching_receipts_exclude(self):
        for field in base:
            self.assertEqual(screen([{**candidate, field: "changed"}], [note],
                                    verified=proof, available=1)["pick"], "renamed")
        for receipts in ({}, {"run-1": dict(base, verdict="unknown")},
                         {"run-1": dict(base, verdict="refuted", scope="other")}):
            self.assertEqual(screen([candidate], [note], verified=receipts, available=1)["pick"], "renamed")

    def test_abstain_on_missing_evidence_or_insufficient_residual(self):
        rows = [dict(candidate, cost=257), dict(candidate, id="missing", probe="")]
        self.assertEqual(screen(rows, [], verified={}, available=255),
                         {"pick": None, "reasons": {"renamed": "over_budget", "missing": "missing"}})
        self.assertIsNone(screen([candidate], [note], verified=proof, available=100)["pick"])
        for extra in (candidate, dict(candidate, id="x", workload="bulk")):
            with self.assertRaises(ValueError):
                screen([candidate, extra], [], verified={}, available=3)
