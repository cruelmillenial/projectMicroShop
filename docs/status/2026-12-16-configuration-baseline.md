# MicroShop — Configuration Baseline

**As of:** 2026-12-16  
**Type:** PM reconciliation snapshot  
**Evidence:** User-reported physical progress and existing public repository records; no independent inspection.  
**Status convention:** 'DoD accepted' refers to the currently scoped build, not a declaration that future modifications are prohibited.

## Fleet and physical work

| Element | Current reported state | Remaining scope / notes |
| --- | --- | --- |
| Cutter / Cutting Altar | **DoD accepted (current build)** | Optional kick plates and reconfigurable pegboard contents/layout are enhancements; not blockers to closure. Formal drawings, images and detailed as-built history remain to be consolidated. |
| Engineer cart | **Operational WIP** | Useful now; interface-block counterbores completed. Further organization, mounting and integration remain. Not at DoD. |
| Constructor cart | Functional WIP | Outriggers and fleet integration remain planned. |
| Quiet S'more column/deck | Mechanically assembled; test/integration pending | Protruding bolt clearance and underside counterbores addressed. Loaded stability, ballast and vibration performance not signed off. |
| Yost vise mount | WIP | Hardwood mounting board drilled; polyurethane finishing and mounting remain to be confirmed. |
| 3D printer workstand | WIP | Ballast, vibration isolation, final assembly and ultrasonic-vat interface. |
| SAE wrench board | WIP | Complete coverage and retention layout. |
| South Bend 9x36 | Not yet operational | Machine furniture/motor arrangement and commissioning remain. Measurement register exists. |
| HF shop crane | Operational; further upgrades contemplated | Mechanical upgrade and measurement-CAD work not complete. |
| Rhodes 19 trailer | Restoration WIP | Replacement axle and running gear need independent completion verification. |

## Recently completed discrete tasks

- Trailer cribbing cut.
- Engineer cart interface-block counterbores completed.
- Needle scaler commissioned/evaluated.
- Quiet S'more protruding bolt clearance and underside counterbores completed.

Completion of these tasks does not automatically close their parent work packages.

## Engineering, software and facility dependencies

| Workstream | Reported status / dependency |
| --- | --- |
| CAD toolchain | FreeCAD / MCP / Codex working baseline established; full standards, templates and cross-build validation outstanding. |
| Unistrut catalog ETL | Backlog; intended for data-driven CAD reuse. |
| Electronics workstation | Operational milestone outstanding. |
| iGaging SPC interface | Paused behind verified electronics instrumentation chain. |
| Inspection-station optics | Component characterization in scope; 3D-printed mount work depends on repeatable printing. |
| Metrology workstation | Shared clean-ish controlled station is architectural WIP. |
| Overhead metrology | Concept stage. |
| Crane/cart fleet module | Deferred concept; do not conflate with currently usable crane. |

## Not active

- Metabo chop saw work package.
- Standalone pneumatic system work package.

Historical details are retained, but these are not current obligations.

## Related GitHub work orders

- Cutter current-build closure: [#15](https://github.com/cruelmillenial/projectMicroShop/issues/15) (completed; future enhancements optional).
- Engineer cart integration: [#16](https://github.com/cruelmillenial/projectMicroShop/issues/16) (open).
- Current PM queue: [#17](https://github.com/cruelmillenial/projectMicroShop/issues/17) (open).
- FreeCAD MCP initial setup: [#6](https://github.com/cruelmillenial/projectMicroShop/issues/6) (completed); ongoing CAD toolchain work: [#9](https://github.com/cruelmillenial/projectMicroShop/issues/9) (open).

## Documentation and review debt

1. Cutter: reconstruct as-built record, photos and original design/DoD evidence when source threads are available; no need to reopen the current build for optional kick plates or pegboard arrangement.
2. Engineer cart: reconstruct present configuration and remaining DoD items from the earlier build threads.
3. Quiet S'more: incorporate mechanical drawings/photos and loaded verification data.
4. August journal: held draft requires reconciliation of Cutter and Engineer progress.
5. September–November journal: reconstruct from source records; distinguish observed work from undated retrospective accounts.
6. December journal: continue current narrative.
7. Reconcile open GitHub engineering issues to current capability; issue text may lag observed progress.
8. Expand crane measurement-register references and CAD standards when their source material is in hand.

## Review discipline

- A work package may be useful well before DoD.
- Optional enhancements do not retrospectively invalidate an accepted DoD.
- Use the process-code schema separately from DoD; do not assign ζ or η without evidence of repeatability or maintenance/audit.
- Reconcile documents against actual build evidence before declaring fabrication-specific details authoritative.
