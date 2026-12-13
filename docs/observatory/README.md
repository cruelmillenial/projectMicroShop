<img align="right" width="112" src="../../observatory/turtle.svg" alt="O_o, a turtle peering through a jeweler’s loupe">

# O_o · Observatory of Unknown Unknowns

*One eye on the world. One eye on how we're looking at it.*

> All monitoring systems make assumptions about the nature of failure. This project monitors those assumptions.

**If the thing we care about happened, how would we know?**

Use this review before accepting a quiet trace, relying on a measurement register or
promoting a prototype to routine use. Run from the MicroShop root with Python 3.9 or later.

```sh
python3 scripts/observe_microshop.py | python3 observatory/audit.py
```

The report gives each question, the gaps in its evidence, a next check and a source.
It runs offline and leaves the engineering records alone. Add `--json` to the auditor
for a machine-readable report or `--check` to exit 1 when findings remain.
By default findings are advisory. Invalid input stops the review.

## First reviews

| Question | What the Observatory checks | How to follow up |
| --- | --- | --- |
| Did M9 go quiet? | The [July 10 checkpoint](../electronics/igaging-spc/checkpoints/checkpoint-2026-07-10-reverse-engineering.md) reports earlier activity and a later flat D0. The scope observation was earlier. Both methods depend on identifying M9 correctly. | Restore the bench, check the analyzer on a known signal, verify the mapping and repeat under comparable conditions. The flat trace alone cannot settle the protocol. |
| Would we notice a burr? | The [inspection optics plan](../thread-inits/MS-MET-001-inspection-station-optics.md) names the task. A reference-edge test at a specified working distance is still open. | Try a known defect and a clean edge in blind order. Vary one condition such as illumination and record misses as well as hits. |
| Could a drive dimension silently drop off the list? | The [exporter](../../scripts/observe_microshop.py) checks five expected [cabinet](../../cad/lathe_cabinet/STATUS.md) inputs against the [South Bend register](../../cad/measurements/raw/south_bend_9x36_measurement_register.csv) on every run. | Reconcile missing IDs before filling blank cells. Verify the actual measurement, units, method and datum separately before changing CAD. |

The first two reviews are hand-curated in [cases.json](cases.json). A new checkpoint
requires a human update. The exporter checks that cited files exist. It does not
interpret changes in prose.

The register review covers `SB9-DR-001` through `005`. A deleted row loses its
observation path. A blank cell lacks a record. Any nonblank value, including
`0` or a placeholder, satisfies only the presence check. Reading the known model
name in `SB9-ID-001` checks the reader against the same column. It says nothing
about calibration. The exporter omits cell values and notes.

## Use a surprise to improve the next review

1. Start with a real decision. Ask what could go wrong while the existing checks
   still look normal. Add that question to `cases.json` under a stable ID.
   Use `"paths": []` if nobody knows how to observe it yet.
2. For each observation path, name the things it relies on. Give a shared
   fixture, datum, pin map or software decoder the same spelling across paths.
   Consider what would disappear if you removed one of them.
3. Record the result and a positive control under comparable conditions.
   Reserve `not_seen` for an actual observation. Use `missing` for a lost or
   absent record. Cite the checkpoint and preserve the previous baseline
   until someone can explain a change.
4. Run the review, perform the next check and record the outcome in the owning
   subsystem. Update the case and rerun. Keep the evidence public-safe using
   engineering aliases. Leave serial numbers, order details and private logs out.

The Observatory can only challenge assumptions represented in its inputs.
A clean report cannot certify safety, prove independence or advance a
[process code](../standards/process-code-schema-v0.1.md). Use the findings as
evidence for [internal control](../architecture/internal-control-meta-v0.1.md)
and [metrology](../metrology/index.md) reviews.

## Keep it in MicroShop

MicroShop owns the cases, source records and exporter. The [portable auditor,
contract and tests](../../observatory/README.md) live together in `observatory/`.
Their only interface to the shop is a versioned JSON document on standard input.
A different producer can use the same auditor here. Keep one implementation
until another project actually needs an independent release.

To replay a review elsewhere, save the output of `python3 scripts/observe_microshop.py`
and pass that file to `python3 observatory/audit.py`. Record the source Git revision
alongside a saved snapshot. To take a standalone copy of the committed auditor,
use `git archive -o observatory.tar HEAD:observatory`. If a split eventually
needs history, Git installations with the subtree extension support
`git subtree split --prefix=observatory`. Keep the shop records here and compare
v1 reports from both copies before switching.

Run both test suites from the repository root.

```sh
python3 -B -m unittest observatory.test_audit scripts.test_observe_microshop
```
