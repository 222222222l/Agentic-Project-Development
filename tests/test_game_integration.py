"""Repository-level checks for the selector and the optional standalone companion."""
import argparse
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SELECTOR = ROOT / "agentic-project-development/scripts/select_workflow.py"
CHECKER = ROOT / "game-playtest-loop/scripts/check_trace.py"


class IntegrationTests(unittest.TestCase):
    def test_pre_game_namespace_keeps_cli_defaults(self):
        args = ["--work-type", "review", "--delegation-policy", "forbidden"]
        expected = subprocess.check_output([sys.executable, str(SELECTOR), *args])
        parse = argparse.ArgumentParser.parse_args

        def legacy(parser):
            namespace = parse(parser, args)
            del namespace.domain, namespace.feedback_iteration
            return namespace

        output = StringIO()
        with patch.object(argparse.ArgumentParser, "parse_args", legacy), redirect_stdout(output):
            runpy.run_path(str(SELECTOR), run_name="__main__")
        self.assertEqual(json.loads(output.getvalue()), json.loads(expected))

    def test_replay_binds_frozen_plan_build_and_exact_observations(self):
        with TemporaryDirectory() as tmp:
            plan, trace, build = [Path(tmp) / name for name in ("plan", "trace", "build")]
            build.write_bytes(b"build-v1")
            plan.write_bytes(b'{"route":"demo","inputs":["1:go"],"checks":[{"tick":2,"state":{"x":1}}]}')
            report = {"route": "demo", "checks": [{"tick": 2, "state": {"x": 1}}],
                      "plan_sha256": hashlib.sha256(plan.read_bytes()).hexdigest(),
                      "build_sha256": hashlib.sha256(build.read_bytes()).hexdigest()}

            def check(data, error=None):
                trace.write_text(data, encoding="utf-8")
                result = subprocess.run([sys.executable, CHECKER, plan, trace, build],
                                        capture_output=True, text=True)
                if error:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout)["checks"], 1)

            good = json.dumps(report)
            check(good)
            check(good.replace('"x": 1', '"x": true'), "mismatch at check 1")
            check(good.replace('"x": 1', '"x": 0, "x": 1'), "duplicate key")
            check(json.dumps({**report, "checks": []}), "mismatch at check 1")
            build.write_bytes(b"build-v2")
            check(good, "wrong or empty build")
            plan.write_bytes(plan.read_bytes() + b" ")
            check(good, "wrong route or plan")


if __name__ == "__main__":
    unittest.main()
