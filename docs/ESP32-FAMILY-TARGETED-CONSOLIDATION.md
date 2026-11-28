# ESP32 Family Targeted Consolidation (Phase 8)

Phase-7 baseline: `0c3d691` · Audit: [`ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md`](ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md) · Gesamtbericht: [`ESP32-FAMILY-ARCHITECTURE-CONSOLIDATION-REPORT.md`](ESP32-FAMILY-ARCHITECTURE-CONSOLIDATION-REPORT.md)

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

---

## HubClient + pack_ui (Schritt 4) — DONE

### HubClient — Entscheidung: **Option A** (keine API-Konsolidierung)

Gemeinsame Struktur, bewusst getrennte Familien:

```
HubClient
├── H1 IDENTICAL (base API)     esp-hub-base ≡ wireguard ≡ bt-analyzer ≡ usb-analyzer
│                               sha cpp 01910b9e… / h 0f39e108…
├── H2 FAMILY_VARIANT (PIO)     rfmonitor | heartrate↔ftmsprobe | ergo | pidrive
└── H3 INTENTIONAL_FORK         hu-probe (domain-specific; not migrated)
```

| Consumer | API family | relation | classification |
|----------|------------|----------|----------------|
| esp-hub-base | base `configure`/`sendHeartbeat`/`buildHeartbeatJson` | SoT H1 | IDENTICAL |
| wireguard / bt / usb | same as base | = H1 | IDENTICAL |
| rfmonitor | PIO `begin`/`loop`/`setPayloadBuilder`/`performOta` | own | FAMILY_VARIANT |
| heartrate | PIO + `postJson` | own | FAMILY_VARIANT |
| ftmsprobe | PIO + `postJson` + public `otaPending()` | cpp≡heartrate (LF); header ≠ | FAMILY_VARIANT |
| ergo | PIO + `postJson` + `setOtaAllowed` | own | FAMILY_VARIANT |
| pidrive | PIO (no `postJson`) | own | FAMILY_VARIANT |
| hu-probe | larger domain API | out-of-tree | INTENTIONAL_FORK |

**heartrate ↔ ftmsprobe:** `.cpp` identical after CRLF→LF on ftmsprobe (ACCIDENTAL_DRIFT, fixed). Header differs: comment text (`session-export` vs `scan-report`) + ftmsprobe exposes `otaPending()`; getter unused outside HubClient → not proven accidental → left as FAMILY_VARIANT (no merge).

**SoT:** no shared HubClient mega-library. H1 remains `esp-hub-base`. H2 stays documented family variants. H3 untouched.

**Code geändert:** nur `nodes/esp32.ftmsprobe/src/core/HubClient.cpp` (CRLF→LF).

### pack_ui — Canonical core + thin wrappers

```
ESP32.esp-hub/tools/pack_ui_core.py     ← algorithm SoT (gzip mtime=0, PROGMEM emit)
ESP32.esp-hub/tools/pack_ui_check.py    ← CORE_MATCH / CORE_DRIFT / PROJECT_CONFIG
project/tools/pack_ui.py                ← ROOT / OUT / PAGES only
project/tools/pio_pack_ui.py            ← unchanged; still calls local pack_ui.py
UiPagesGz*.h                            ← GENERATED artefact (not SoT; not synced)
```

Wrappers migrated (13): esp-hub-base, wireguard, ergo, rfmonitor, heartrate, ftmsprobe, MeterMaster, network, io-control, webradio, communicator, bt-analyzer, usb-analyzer.

`ESPHUB_HUB_ROOT` optional; sibling `…/ESP32.esp-hub` or `…/esphub/ESP32.esp-hub` resolved automatically.

**Nicht** committed: regenerated `UiPagesGz*.h` from smoke/build runs (would only flip gzip mtime; intentional full regen is a separate step).

### Validierung

| Check | Result |
|-------|--------|
| `pack_ui_check.py --strict` | CORE_MATCH=13 |
| Generator smoke (all wrappers) | rc=0; headers restored afterward |
| `bt-analyzer` / `usb-analyzer` hub_base check | CLEAN |
| `pio run -e probe` (ftmsprobe) | SUCCESS |
| `pio run` (heartrate, ergo) | SUCCESS (headers restored after) |

### Bewusst offen

- HubClient H2: no canonical PIO core (variants differ in OTA/postJson/setOtaAllowed)
- hu-probe HubClient: INTENTIONAL_FORK
- UiPagesGz* still wall-clock-mtime blobs in git until one intentional regen with mtime=0
