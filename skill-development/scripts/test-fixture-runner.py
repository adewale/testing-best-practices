#!/usr/bin/env python3
"""A missing oracle runtime must not become a successful negative control."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("run-fixture-oracles.py")
spec = importlib.util.spec_from_file_location("fixture_runner", SCRIPT)
assert spec and spec.loader
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class FixtureRunnerTests(unittest.TestCase):
    def run_case(self, bad_code: int, *, unavailable: bool, groups: dict | None = None) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for language in sorted(runner.CORE_LANGS):
                fixture = base / language
                fixture.mkdir()
                (fixture / "good").mkdir()
                (fixture / "bad").mkdir()
                bad_exit = f"sys.exit({bad_code})" if bad_code >= 0 else f"os.kill(os.getpid(), {-bad_code})"
                (fixture / "oracle.py").write_text(
                    "import os, pathlib, sys\n"
                    "if pathlib.Path(sys.argv[1]).name == 'bad':\n"
                    f"    {bad_exit}\n"
                )
                manifest = {
                    "language": language, "oracle": "oracle.py",
                    "good_sample": "good", "bad_sample": "bad",
                }
                if groups is not None and language == "python":
                    del manifest["good_sample"], manifest["bad_sample"]
                    manifest.update(groups)
                if unavailable:
                    manifest["unavailable_exit_codes"] = [2]
                (fixture / "manifest.json").write_text(json.dumps(manifest))
            original = runner.FIXTURES
            runner.FIXTURES = base
            output = io.StringIO()
            try:
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    status = runner.main()
            finally:
                runner.FIXTURES = original
            return status, output.getvalue()

    def test_actual_bad_rejection_still_passes(self) -> None:
        status, output = self.run_case(1, unavailable=True)
        self.assertEqual(status, 0, output)

    def test_accepted_bad_sample_fails(self) -> None:
        status, output = self.run_case(0, unavailable=True)
        self.assertNotEqual(status, 0, output)

    def test_unavailable_is_not_a_bad_rejection(self) -> None:
        status, output = self.run_case(2, unavailable=True)
        self.assertNotEqual(status, 0, output)
        self.assertIn("runtime unavailable", output)

    def test_legacy_exit_codes_keep_their_declared_meaning(self) -> None:
        status, output = self.run_case(2, unavailable=False)
        self.assertEqual(status, 0, output)

    def test_terminated_oracle_cannot_verify_a_bad_sample(self) -> None:
        status, output = self.run_case(-15, unavailable=False)
        self.assertEqual(status, 1, output)
        self.assertIn("runtime unavailable (rc=-15)", output)

    def test_both_control_groups_must_enroll_distinct_runnable_samples(self) -> None:
        for groups, diagnostic in [
            ({"good_samples": ["good"], "bad_samples": []}, "bad controls require a nonempty sample list"),
            ({"good_samples": [], "bad_samples": []}, "good controls require a nonempty sample list"),
            ({"good_sample": "good"}, "declare exactly one of bad_sample and bad_samples"),
            ({"good_sample": "good", "bad_samples": "bad"}, "bad controls require a nonempty sample list"),
            ({"good_sample": "good", "bad_sample": "./good"}, "duplicate sample directory"),
        ]:
            with self.subTest(groups=groups):
                status, output = self.run_case(1, unavailable=False, groups=groups)
                self.assertEqual(status, 1, output)
                self.assertIn(diagnostic, output)


if __name__ == "__main__":
    unittest.main()
