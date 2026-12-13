# Scripts

This directory stores utility scripts for Project MicroShop.

Examples may include BOM generation, CAD export helpers, document linting, measurement conversion helpers, or repo maintenance tools.

## O_o · Observatory of Unknown Unknowns

Run the [shop review](../docs/observatory/README.md) from the repository root.
The exporter reads the case file and South Bend register. The [auditor](../observatory/README.md) accepts the resulting JSON on standard input.

```sh
python3 scripts/observe_microshop.py | python3 observatory/audit.py
```
