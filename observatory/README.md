<img align="right" width="112" src="turtle.svg" alt="O_o, a turtle peering through a jeweler’s loupe">

# O_o · Observatory of Unknown Unknowns

*One eye on the world. One eye on how we're looking at it.*

## Portable auditor

Given a question and the ways someone tried to answer it, flag gaps in
observation, shared dependencies and changes worth investigating. The auditor
uses the Python 3.9+ standard library. It reads one UTF-8 JSON document from a
file or stdin. It never opens the evidence references.

## Try it in this directory

```sh
python3 audit.py <<'JSON'
{
  "schema": "observatory/v1",
  "cases": [{
    "id": "light-1",
    "question": "Did the indicator light up during the test?",
    "source": "bench log 7",
    "next_check": "Check the camera with a known light at the same exposure.",
    "paths": [{
      "id": "camera",
      "result": "not_seen",
      "baseline": "seen",
      "control": "unknown",
      "depends_on": ["exposure setting"]
    }]
  }]
}
JSON
```

Expect `unsupported_negative` and `baseline_change`. A camera that missed
a light may have been unable to detect it. A passing control would address
sensitivity under the tested conditions. The change would still merit review.

## Input contract · observatory/v1

Use a nonempty `cases` array. Each case groups observations of the same event or
question under comparable conditions. All example fields are required except
`baseline`. Unknown fields and versions are rejected. Text must be nonblank
without surrounding whitespace. Case IDs are unique within a snapshot and path
IDs within a case.

| Field | Meaning |
| --- | --- |
| `id`, `question`, `source`, `next_check` | Stable case ID, question, evidence reference and a concrete check to perform if flagged |
| `paths` | Array of observation paths. An empty array explicitly declares a gap |
| Path `id` | Instrument, channel, procedure or other way of observing the event |
| `result` | `seen`, `not_seen` or `missing` (no usable record) |
| `control` | `passed`, `failed` or `unknown` for a known-positive challenge of this path. Cite the test in the source |
| `depends_on` | Array of unique names, matched exactly within the case. An empty list makes no claim of independence |
| `baseline` | Optional previous or expected result, `seen` or `not_seen`. The caller supplies it explicitly |

## Output contract · observatory-report/v1

`python3 audit.py --json snapshot.json` emits an object with `schema` set to
`observatory-report/v1` and an ordered `cases` array. Each input case is
preserved with an added `findings` array. Each finding includes a `code` and the
affected path IDs in `paths`. Shared dependencies also include `dependency`.

| Code | Trigger |
| --- | --- |
| `no_path` | No declared path |
| `missing_record` | Path has no recorded result |
| `failed_control` | The positive control failed |
| `unsupported_negative` | A negative observation lacks a passing control |
| `unchecked_path` | A detection has unknown control status |
| `baseline_change` | A recorded result differs from its baseline |
| `shared_dependency` | Two or more paths name the same dependency, even if one lacks a record |
| `disagreement` | Both positive and negative observations occur in this case |

Findings can coexist. No rule decides which instrument is right. For a valid
input the default exit status is 0. With `--check`, findings return 1.
Invalid input returns 2 and diagnostics go to stderr. Run the standalone tests
with `python3 -B -m unittest` in this directory.
