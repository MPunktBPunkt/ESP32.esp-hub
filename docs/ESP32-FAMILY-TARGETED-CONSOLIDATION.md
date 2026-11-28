# ESP32 Family Targeted Consolidation (Phase 8)

Phase-7 baseline: `0c3d691` · Audit: [`ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md`](ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md)

---

## Analyzer Base (Schritt 2) — DONE

### Vorher

- Docs pinned analyzers to **v1.10.5** with manual `rsync`
- Trees were a **mix** of HEAD 1.12.0, 1.10.5, and intentional forks
- No machine-readable classification, no `check` / safe `sync`

### Problem

Copy-drift and an outdated pin story without enforceable sync boundaries.

### Entscheidung

**Pinning + transparency + drift detection** — **not** a blind upgrade of UNKNOWN/FORK files to 1.12.0.

- SoT: `esp-hub-base` **1.12.0** @ `0c3d691416ced3f88b6ce193ac8dbc94ec872ee7`
- `BASE_SYNC` = files already byte-identical to that revision
- `INTENTIONAL_FORK` / `GENERATED` / `UNKNOWN` never overwritten

### Nachher

| Artefakt | Ort |
|----------|-----|
| Tool | `ESP32.esp-hub/tools/hub_base_vendor_sync.py` (`check` / `sync` / `--dry-run`) |
| Manifest | `bt-analyzer/.../hub-base.manifest.json`, `usb-analyzer/.../hub-base.manifest.json` |
| Wrapper | `*/tools/hub_base_sync.py` |
| Docs | updated `SYNC.md` in both analyzers |

### Nicht aufgelöst (UNKNOWN)

**bt:** BaseModule.h, ModuleManager.*, HardwareInfo.*, OtaService.cpp, Recovery.cpp  
**usb:** same + WebUi.cpp/h  

Reason: incomplete sync / D-022 UiTab & Lifecycle coupling — separate review required.

### Validierung

| Test | Result |
|------|--------|
| initial `check` | CLEAN (both) |
| BASE_SYNC drift → sync | DRIFT then CLEAN |
| INTENTIONAL_FORK protection | not overwritten |
| UNKNOWN protection | not overwritten |
| GENERATED protection | not overwritten |
| Builds | see commit notes |

### Rollback

Independent: remove manifests/tool/SYNC changes; no FW blob churn from this step.
