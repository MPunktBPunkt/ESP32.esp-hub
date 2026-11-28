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

---

## esp-hub-base Sync / Versioning (Schritt 3) — DONE

### Vorher

- Base SoT **1.12.0**, but ROLLOUT text still said **1.10.5**
- wireguard: ~35 identical + intentional WiFi/WebUi forks, no machine check
- Classic Stage-A: CpuLoad @ HEAD, HardwareInfo @ 1.10.5, undocumented
- Analyzer sync already formalized (Schritt 2); no second system

### Entscheidung

Extend **existing** `hub_base_vendor_sync.py` for all controlled consumers. No blind 1.12.0 upgrade of UNKNOWN/FORK.

### Nachher

| Consumer | Manifest | BASE_SYNC | INTENTIONAL_FORK | GENERATED | UNKNOWN |
|----------|----------|-----------|------------------|-----------|---------|
| wireguard | `esp32.wireguard/.../hub-base.manifest.json` | 35 | 5 (AppCore.h, NetworkWifi.*, WebUi.*) | UiPagesGz.h | 0 |
| Classic ×5 | `esp-hub-base/consumers/*.manifest.json` | CpuLoad.* | — | — | HardwareInfo.* |
| Analyzers | unchanged (Schritt 2) | as before | as before | as before | as before |

Docs: `esp-hub-base/SYNC.md`, ROLLOUT_DERIVED header/sync-regel updated.

### Bewusst nicht synchronisiert

- wireguard WiFi/WebUi/AppCore.h forks (lab join-extra / hotspot)
- Classic HardwareInfo (still 1.10.5; needs review before minFreeHeap)
- Analyzer UNKNOWNs (Schritt 2)
