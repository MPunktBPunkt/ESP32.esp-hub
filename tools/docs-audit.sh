#!/usr/bin/env bash
# Thin entry: catalog version sync check + README quality audit.
# Screenshot capture is intentionally NOT run here (explicit, lab-dependent).
#
# Shared flags (forwarded to both tools): --workspace PATH
# Audit-only flags (e.g. --check-remote) go to audit.py only.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

SYNC_ARGS=()
AUDIT_ARGS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspace)
      SYNC_ARGS+=(--workspace "$2")
      AUDIT_ARGS+=(--workspace "$2")
      shift 2
      ;;
    --workspace=*)
      SYNC_ARGS+=("$1")
      AUDIT_ARGS+=("$1")
      shift
      ;;
    *)
      AUDIT_ARGS+=("$1")
      shift
      ;;
  esac
done

python3 tools/readme_audit/catalog_sync.py --check "${SYNC_ARGS[@]}"
exec python3 tools/readme_audit/audit.py "${AUDIT_ARGS[@]}"
