"""Black-box contract tests. This directory can run on its own."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

CLI = Path(__file__).with_name("audit.py")


def path(name, result, control="passed", **extra):
    return {"id": name, "result": result, "control": control, "depends_on": [], **extra}


def snapshot(*paths):
    return {
        "schema": "observatory/v1",
        "cases": [{
            "id": "lamp",
            "question": "Did the indicator light up?",
            "source": "bench record 7",
            "next_check": "Use a known light source.",
            "paths": list(paths),
        }],
    }


def run_cli(data, *args):
    return subprocess.run(
        [sys.executable, str(CLI), "--json", *args],
        input=json.dumps(data), capture_output=True, text=True,
    )


class AuditTests(unittest.TestCase):
    def check_codes(self, data, *codes):
        proc = run_cli(data, "--check")
        self.assertEqual(proc.returncode, int(bool(codes)), proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["schema"], "observatory-report/v1")
        case, = report["cases"]
        findings = case.pop("findings")
        self.assertEqual(case, data["cases"][0])
        self.assertCountEqual([item["code"] for item in findings], codes)
        return findings

    def test_no_path_and_no_record_differ_from_a_negative(self):
        self.check_codes(snapshot(), "no_path")
        self.check_codes(snapshot(path("eye", "missing", baseline="seen")), "missing_record")
        self.check_codes(snapshot(path("eye", "not_seen")))
        self.check_codes(snapshot(path("eye", "not_seen", "unknown")), "unsupported_negative")

    def test_control_failure_does_not_erase_a_changed_result(self):
        self.check_codes(
            snapshot(path("eye", "not_seen", "failed", baseline="seen")),
            "unsupported_negative", "failed_control", "baseline_change",
        )
        self.check_codes(snapshot(path("eye", "seen", "unknown")), "unchecked_path")

    def test_shared_assumption_is_local_to_the_affected_paths(self):
        data = snapshot(
            path("sensor", "seen", depends_on=["supply", "clock"]),
            path("camera", "seen", depends_on=["clock"]),
            path("eye", "not_seen"),
        )
        items = self.check_codes(data, "shared_dependency", "disagreement")
        self.assertIn({"code": "shared_dependency", "paths": ["sensor", "camera"],
                       "dependency": "clock"}, items)

    def test_advisory_by_default(self):
        proc = run_cli(snapshot())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("no_path", proc.stdout)

    def test_text_report_includes_the_next_check_and_source(self):
        proc = subprocess.run(
            [sys.executable, str(CLI)], input=json.dumps(snapshot()),
            capture_output=True, text=True, check=True,
        )
        self.assertIn("Use a known light source.", proc.stdout)
        self.assertIn("bench record 7", proc.stdout)

    def test_reject_ambiguous_or_malformed_snapshots_without_partial_report(self):
        good = snapshot(path("camera", "seen"))
        for data in (
            {**good, "schema": "observatory/v2"},
            {**good, "cases": []},
            {**good, "cases": good["cases"] * 2},
            snapshot(path("eye", "seen"), path("eye", "not_seen")),
            snapshot(path("eye", "absent")),
            snapshot(path("eye", "seen", "probably")),
            snapshot(path("eye", "seen", depends_on=["lamp", "lamp"])),
            snapshot(path("eye", "seen", basline="seen")),
        ):
            with self.subTest(data=data):
                proc = run_cli(data)
                self.assertEqual(proc.returncode, 2)
                self.assertEqual(proc.stdout, "")
                self.assertNotIn("Traceback", proc.stderr)
