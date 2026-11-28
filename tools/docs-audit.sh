#!/usr/bin/env bash
# Thin entry: README quality audit for the ESP32 project family.
# Screenshot capture is intentionally NOT run here (explicit, lab-dependent).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
exec python3 tools/readme_audit/audit.py "$@"
