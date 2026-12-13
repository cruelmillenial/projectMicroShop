"""Audit declared observation paths. Read a JSON snapshot, never the sources it cites."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_fields(record, fields, where, optional=()):
    require(isinstance(record, dict), f"{where}: expected an object")
    missing = set(fields) - record.keys()
    extra = record.keys() - set(fields) - set(optional)
    require(not missing, f"{where}: missing fields {sorted(missing)}")
    require(not extra, f"{where}: unexpected fields {sorted(extra)}")


def check_text(value, where):
    require(isinstance(value, str) and value.strip() and value == value.strip(),
            f"{where}: expected nonblank text without surrounding whitespace")


def unique_records(records, where):
    require(isinstance(records, list), f"{where}: expected a list")
    ids = set()
    for index, record in enumerate(records):
        require(isinstance(record, dict), f"{where}[{index}]: expected an object")
        key = record.get("id")
        check_text(key, f"{where}[{index}].id")
        require(key not in ids, f"{where}: duplicate id {key}")
        ids.add(key)
        yield record


def validate(snapshot):
    check_fields(snapshot, ("schema", "cases"), "snapshot")
    require(snapshot["schema"] == "observatory/v1", "expected schema observatory/v1")
    require(snapshot["cases"], "at least one case is required")
    for case in unique_records(snapshot["cases"], "cases"):
        key = case["id"]
        check_fields(case, ("id", "question", "source", "next_check", "paths"), key)
        for field in ("question", "source", "next_check"):
            check_text(case[field], f"{key}.{field}")
        for path in unique_records(case["paths"], f"{key}.paths"):
            ref = f"{key}/{path['id']}"
            check_fields(path, ("id", "result", "control", "depends_on"), ref, ("baseline",))
            require(path["result"] in ("seen", "not_seen", "missing"), f"{ref}: invalid result")
            require(path["control"] in ("passed", "failed", "unknown"), f"{ref}: invalid control")
            if "baseline" in path:
                require(path["baseline"] in ("seen", "not_seen"), f"{ref}: invalid baseline")
            deps = path["depends_on"]
            require(isinstance(deps, list), f"{ref}.depends_on: expected a list")
            for dep in deps:
                check_text(dep, f"{ref}.depends_on")
            require(len(set(deps)) == len(deps), f"{ref}: duplicate dependency")


def findings(paths):
    if not paths:
        yield {"code": "no_path", "paths": []}
        return

    dependencies = defaultdict(list)
    results = defaultdict(list)
    for path in paths:
        name, result, control = path["id"], path["result"], path["control"]
        for dep in path["depends_on"]:
            dependencies[dep].append(name)
        if control == "failed":
            yield {"code": "failed_control", "paths": [name]}
        if result == "missing":
            yield {"code": "missing_record", "paths": [name]}
            continue

        results[result].append(name)
        if result == "not_seen" and control != "passed":
            yield {"code": "unsupported_negative", "paths": [name]}
        elif result == "seen" and control == "unknown":
            yield {"code": "unchecked_path", "paths": [name]}
        if "baseline" in path and result != path["baseline"]:
            yield {"code": "baseline_change", "paths": [name]}

    for dep, names in dependencies.items():
        if len(names) > 1:
            yield {"code": "shared_dependency", "paths": names, "dependency": dep}
    if len(results) > 1:
        yield {"code": "disagreement", "paths": results["seen"] + results["not_seen"]}


def audit(snapshot):
    validate(snapshot)
    return {
        "schema": "observatory-report/v1",
        "cases": [
            {**case, "findings": list(findings(case["paths"]))}
            for case in snapshot["cases"]
        ],
    }


MESSAGES = {
    "no_path": "No observation path is defined.",
    "failed_control": "The positive control failed.",
    "missing_record": "No result on file for this observation.",
    "unsupported_negative": "No detection. Sensitivity remains unconfirmed.",
    "unchecked_path": "Detection recorded without a documented control check.",
    "baseline_change": "The result differs from the baseline.",
    "shared_dependency": "These paths rely on {dependency}.",
    "disagreement": "The recorded results disagree.",
}


def display(report):
    for case in report["cases"]:
        print(f"\n{case['id']}  {case['question']}")
        for item in case["findings"]:
            names = ", ".join(item["paths"])
            message = MESSAGES[item["code"]].format(**item)
            print("  - " + (f"{names} — " if names else "") + message)
        if case["findings"]:
            print(f"  {case['next_check']}")
        else:
            print("  No gaps flagged by these rules.")
        print(f"  See {case['source']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path, help="JSON file (default: stdin)")
    parser.add_argument("--json", action="store_true", help="emit a versioned JSON report")
    parser.add_argument("--check", action="store_true", help="exit 1 on any finding")
    args = parser.parse_args()
    try:
        raw = args.snapshot.read_text(encoding="utf-8") if args.snapshot else sys.stdin.read()
        report = audit(json.loads(raw))
    except (OSError, ValueError) as error:
        parser.error(str(error))

    flagged = sum(bool(case["findings"]) for case in report["cases"])
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        display(report)
        print(f"\n{flagged} of {len(report['cases'])} cases need review.")
    return 1 if args.check and flagged else 0


if __name__ == "__main__":
    sys.exit(main())
