"""Check the shop adapter and the portable auditor together from the repo root."""

import io
import json
import subprocess
import sys
import unittest

from scripts.observe_microshop import ROOT, drive_cases

HEADER = "ID,Measured Value\n"
IDENTITY = "SB9-ID-001,South Bend 9x36\n"


class MicroShopTests(unittest.TestCase):
    def test_deleted_blank_and_populated_rows_are_distinct(self):
        stream = io.StringIO(HEADER + IDENTITY + "SB9-DR-001,  \nSB9-DR-002,0\nSB9-DR-004,private\n")
        cases = {case["id"]: case for case in drive_cases(stream)}
        self.assertEqual(cases["SB9-DR-001"]["paths"][0]["result"], "missing")
        self.assertEqual(cases["SB9-DR-002"]["paths"][0]["result"], "seen")
        self.assertEqual(cases["SB9-DR-003"]["paths"], [])
        self.assertNotIn("private", json.dumps(cases))

    def test_wrong_identity_fails_the_reader_control(self):
        stream = io.StringIO(HEADER + "SB9-ID-001,other\nSB9-DR-001,123\n")
        first = next(drive_cases(stream))
        self.assertEqual(first["paths"][0]["control"], "failed")

    def test_invalid_register_is_an_error(self):
        for bad in ("ID,Value\n", HEADER + IDENTITY * 2, HEADER + "SB9-DR-001\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                list(drive_cases(io.StringIO(bad)))

    def test_repo_exports_a_replayable_snapshot(self):
        raw = subprocess.check_output([sys.executable, ROOT / "scripts/observe_microshop.py"])
        report = subprocess.check_output(
            [sys.executable, ROOT / "observatory/audit.py", "--json"], input=raw,
        )
        cases = {case["id"]: case for case in json.loads(report)["cases"]}
        self.assertIn("MS-ELC-001/M9", cases)
        self.assertIn("MS-MET-001/edge", cases)
        self.assertIn("SB9-DR-005", cases)
