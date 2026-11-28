# README Quality Audit

Reproducible conformance check against [`README-DESIGN.md`](../../README-DESIGN.md) for the 17 MPunktBPunkt ESP32 family repositories.

## Run

```bash
cd ESP32.esp-hub
./tools/docs-audit.sh
# equivalent:
python3 tools/readme_audit/audit.py
```

Screenshot capture is **not** part of this command (lab-dependent; see `tools/screenshots/`).

Outputs (generated, overwrite on each run):

- `docs/readme-audit/REPORT.md`
- `docs/readme-audit/readme-audit.json`

Optional remote link checks (GitHub + PayPal only; no shields.io hammer):

```bash
python3 tools/readme_audit/audit.py --check-remote
```

Custom workspace root (directory that contains `ESP32.esp-hub`, `nodes/`, …):

```bash
python3 tools/readme_audit/audit.py --workspace /path/to/esphub
```

## Dependencies

- Python 3.10+ standard library only
- Local checkouts of the 17 repos (see `catalog.json` layouts)
- Optional: local `technology-audit/projects/<slug>` for slug existence checks

## What it checks

| Area | Offline | Notes |
|------|---------|-------|
| README structure | yes | H1, class line, Releases, License & Support / Lizenz & Support |
| Donate | yes | Exact family PayPal URL; no header Donate |
| License | yes | File presence + consistency; known missing → REVIEW |
| Technology-Audit | yes | Link/slug vs local audit tree |
| Version | yes | Badge vs `FW_VERSION` / `package.json` → REVIEW on mismatch |
| Local links/assets | yes | Relative paths must exist |
| Secrets | yes | High-confidence patterns only → REVIEW |
| Remote links | `--check-remote` | Cautious HEAD/GET |

Does **not** flash firmware, open browsers, or rewrite READMEs.

## CI recommendation

| Option | Verdict |
|--------|---------|
| Mandatory Action in all 17 repos | **Not yet justified** — paths differ; audit is family-level |
| Optional workflow in ESP32.esp-hub only | **Possible** — needs sibling checkouts or a matrix of clones |
| Local / scheduled run by maintainer | **Recommended** for now |

A future Hub-only Action could checkout the catalog repos and run `audit.py` without `--check-remote` (fully offline). Gate on `FAIL` only; keep `REVIEW` as non-blocking until LICENSE decisions for `hu-probe` / `ftmsprobe` are settled.
