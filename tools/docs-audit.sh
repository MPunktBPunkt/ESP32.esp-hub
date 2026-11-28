#!/usr/bin/env bash
# Thin entry: catalog version sync check + README quality audit.
# Screenshot capture is intentionally NOT run here (explicit, lab-dependent).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python3 tools/readme_audit/catalog_sync.py --check
exec python3 tools/readme_audit/audit.py "$@"
