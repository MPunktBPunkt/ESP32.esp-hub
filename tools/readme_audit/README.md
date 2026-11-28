# README Quality Audit + Catalog Version Sync

Reproducible conformance check against [`README-DESIGN.md`](../../README-DESIGN.md) for the 17 MPunktBPunkt ESP32 family repositories.

Catalog version automation: [`docs/PROJECT-CATALOG-AUTOMATION.md`](../../docs/PROJECT-CATALOG-AUTOMATION.md).

## Run

```bash
cd ESP32.esp-hub
# Refresh generated version fields + family table, then audit:
python3 tools/readme_audit/catalog_sync.py
./tools/docs-audit.sh
# docs-audit.sh = catalog_sync --check && audit.py
```

Screenshot capture is **not** part of this command (lab-dependent; see `tools/screenshots/`).

Outputs (generated, overwrite on each run):

- `docs/readme-audit/REPORT.md`
- `docs/readme-audit/readme-audit.json`
- `docs/readme-audit/versions.json` (from `catalog_sync.py`)

Optional remote link checks (GitHub + PayPal only; no shields.io hammer):

```bash
python3 tools/readme_audit/audit.py --check-remote
```

Custom workspace root (directory that contains `ESP32.esp-hub`, `nodes/`, …):

```bash
python3 tools/readme_audit/audit.py --workspace /path/to/esphub
```

## Catalog hybrid model

| Layer | File / fields |
|-------|----------------|
| Static metadata | `catalog.json` class, layout, flags, `version_policy`, … |
| Generated versions | `catalog.json` → `version`, `version_source`, `version_candidates` |
| Family table | Hub `README.md` between `<!-- FAMILY-CATALOG:* -->` markers |

```bash
python3 tools/readme_audit/catalog_sync.py          # write
python3 tools/readme_audit/catalog_sync.py --check  # fail if stale
```

## Dependencies

- Python 3.10+ standard library only
- Local checkouts of the 17 repos (see `catalog.json` layouts)
- Optional: local `technology-audit/projects/<slug>` for slug existence checks
- Git optional (tag annotation only; not version SoT)

## What it checks

| Area | Offline | Notes |
|------|---------|-------|
| README structure | yes | H1, class line, Releases, License & Support / Lizenz & Support |
| Donate | yes | Exact family PayPal URL; no header Donate |
| License | yes | File presence + consistency; known missing → REVIEW |
| Technology-Audit | yes | Link/slug vs local audit tree |
| Version | yes | Catalog↔code↔badge↔Current; git tags = EXPECTED_DIFFERENCE if stale |
| Local links/assets | yes | Relative paths must exist |
| Secrets | yes | High-confidence patterns only → REVIEW |
| Remote links | `--check-remote` | Cautious HEAD/GET |

Does **not** flash firmware, open browsers, or rewrite project READMEs (only hub family table markers).

## CI recommendation

| Option | Verdict |
|--------|---------|
| Mandatory Action in all 17 repos | **Not yet justified** — paths differ; audit is family-level |
| Optional workflow in ESP32.esp-hub only | **Possible** — needs sibling checkouts or a matrix of clones |
| Local / scheduled run by maintainer | **Recommended** for now |

Gate on `FAIL` only; keep `REVIEW` as non-blocking (LICENSE specials, documented version drift such as hu-probe badge lag).
