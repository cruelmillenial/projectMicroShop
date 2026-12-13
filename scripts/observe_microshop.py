"""Export a read-only Observatory snapshot from Project MicroShop."""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = "docs/observatory/cases.json"
REGISTER = "cad/measurements/raw/south_bend_9x36_measurement_register.csv"

# An independent list from the cabinet review keeps a deleted row visible.
# See cad/lathe_cabinet/STATUS.md. These are only the five drive inputs.
DRIVE_INPUTS = {
    "SB9-DR-001": "motor envelope",
    "SB9-DR-002": "motor shaft diameter",
    "SB9-DR-003": "motor mounting foot pattern",
    "SB9-DR-004": "countershaft / pulley envelope",
    "SB9-DR-005": "belt center distance / adjustment range",
}


def drive_cases(stream):
    reader = csv.DictReader(stream, strict=True)
    columns = reader.fieldnames or []
    if len(columns) != len(set(columns)) or not {"ID", "Measured Value"} <= set(columns):
        raise ValueError(f"{REGISTER}: expected unique columns including ID and Measured Value")
    values = {}
    for row in reader:
        key = (row["ID"] or "").strip()
        if not key or key in values or None in row or None in row.values():
            raise ValueError(f"{REGISTER}:{reader.line_num}: malformed row or duplicate ID")
        values[key] = row["Measured Value"].strip()

    # Positive control for reading this column in this file, never for the instrument.
    identity_ok = values.get("SB9-ID-001") == "South Bend 9x36"
    for key, dimension in DRIVE_INPUTS.items():
        paths = []
        if key not in values:
            action = f"Reconcile {key} with the register before relying on this dimension."
        else:
            paths.append({
                "id": "Measured Value",
                "result": "seen" if values[key] else "missing",
                "control": "passed" if identity_ok else "failed",
                "depends_on": [REGISTER],
            })
            if not identity_ok:
                action = "Check the register identity and the Measured Value column against SB9-ID-001."
            elif values[key]:
                action = "Check the entry against its datum, method and reference before using it in CAD."
            else:
                action = f"Record the actual {dimension}, units and method in {key}."
        yield {
            "id": key,
            "question": f"Is the register value filled in for the {dimension}?",
            "source": REGISTER,
            "next_check": action,
            "paths": paths,
        }


def snapshot(root):
    data = json.loads((root / CASES).read_text(encoding="utf-8"))
    if not isinstance(data["cases"], list):
        raise ValueError(f"{CASES}: expected a list of cases")
    for case in data["cases"]:
        if not (root / case["source"]).is_file():
            raise ValueError(f"{case['id']}: missing case source {case['source']}")
    with (root / REGISTER).open(encoding="utf-8-sig", newline="") as stream:
        data["cases"].extend(drive_cases(stream))
    return data


if __name__ == "__main__":
    try:
        print(json.dumps(snapshot(ROOT), indent=2))
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        sys.exit(f"Cannot export MicroShop observations: {error}")
