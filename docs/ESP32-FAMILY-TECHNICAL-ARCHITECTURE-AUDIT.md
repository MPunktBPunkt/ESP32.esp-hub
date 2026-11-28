# ESP32 Family Technical Architecture Audit (Phase 7)

Stand: 2026-11-28 · Hub baseline: `7b5f196` · Method: code inventory (not README-only) · **No refactoring in this phase**

Related: [`README-DOCUMENTATION-SYSTEM-ACCEPTANCE.md`](README-DOCUMENTATION-SYSTEM-ACCEPTANCE.md) · [`update/ROLLOUT_DERIVED.md`](update/ROLLOUT_DERIVED.md) · inventory dump: [`esp32-family-architecture-inventory.json`](esp32-family-architecture-inventory.json)

---

## 1. Scope

Alle **17** Catalog-Repositories:

| # | id | Layout (lokal) |
|---|-----|----------------|
| 1 | ESP32.esp-hub | `esphub/ESP32.esp-hub` |
| 2 | iobroker.esp-hub | `esphub/iobroker.esp-hub` |
| 3 | esp32.wireguard | `esphub/esp32.wireguard` |
| 4 | esp32.network | `esphub/nodes/esp32.network` |
| 5 | esp32.io-control | `esphub/nodes/esp32.io-control` |
| 6 | esp32.communicator | `esphub/nodes/esp32.communicator` |
| 7 | esp32.webradio | `esphub/nodes/esp32.webradio` |
| 8 | esp32.rfmonitor | `esphub/nodes/esp32.rfmonitor` |
| 9 | esp32.heartrate | `esphub/nodes/esp32.heartrate` |
| 10 | esp32.ftmsprobe | `esphub/nodes/esp32.ftmsprobe` |
| 11 | esp32.MeterMaster | `esphub/nodes/esp32.MeterMaster` |
| 12 | hu-probe | `projects/hu-probe` |
| 13 | esp32.bt-analyzer | `projects/bt-analyzer` |
| 14 | esp32.usb-analyzer | `projects/usb-analyzer` |
| 15 | esp32.bt-gateway | `esphub/esp32.bt-gateway` |
| 16 | esp32.pidrive | `esphub/esp32.pidrive` |
| 17 | esp32.ergo | `esphub/esp32.ergo` |

**Nicht im Scope dieser Phase:** Refactoring, Dependency-Angleichung, neue Common-Library-Implementierung, Firmware-/API-Änderungen.

---

## 2. Methodik

| Quelle | Nutzung |
|--------|---------|
| `tools/readme_audit/catalog.json` | Repo-Liste, Layout, Klassen |
| `platformio.ini` / `.ino` / `src/` / `include/` / `lib/` / `tools/` / `test/` / `.github/` | Build, Caps, Tests |
| SHA256 + Token-Jaccard auf Core-Dateien | Duplikattyp A–D |
| `docs/update/ROLLOUT_DERIVED.md`, Analyzer `HUB-BASELINE.md` / `SYNC.md` | Bestehende Shared-Policy |
| `technology-audit/projects/*` | Evidence-Korrelation (nur Referenzen) |

Auswertungsskripte liefen lokal gegen die Checkouts; Ergebnisse im Inventory-JSON. README wurde nur ergänzend genutzt, nie als alleiniger SoT.

---

## 3. Family Architecture (technisch)

Technische Gruppen aus der Inventur (Mehrfachzugehörigkeit erlaubt):

### G1 — Hub Core Platform
- **ESP32.esp-hub** (`esp-hub-base`): AppCore, NetworkWifi, WebUi, OtaService, DiagLog, Recovery, HubClient, ModuleManager
- **esp32.wireguard**: nahezu vollständige Core-Kopie (35/41 Dateien byte-identisch zu Base 1.12.0) + WireGuard-Domäne

### G2 — Management Plane (nicht MCU)
- **iobroker.esp-hub**: Node.js Adapter :8093, Register/OTA-Push/Firmware-Katalog, USB-Flash-Orchestrierung

### G3 — Classic Hub Nodes (Arduino monolith)
- **esp32.network, io-control, communicator, webradio, MeterMaster**
- Großes `.ino` + `WebServer(80)` + WiFiManager + inline OTA/Heartbeat
- Nur dünne Vendoring-Schicht: identische `src/esphub/{HardwareInfo,CpuLoad}` (CpuLoad.cpp = Base; HardwareInfo nahe Base)

### G4 — PlatformIO Hub Nodes (eigene Core-Schicht)
- **esp32.rfmonitor, heartrate, ftmsprobe** (+ eng verwandt **esp32.ergo**)
- `espressif32@6.4.0`, WiFiManager^2.0.17, ArduinoJson^7.2.1, oft NimBLE
- Eigene `ConfigStore` / `NetUtil` / `HubClient` (nicht AppCore)

### G5 — Analyzers (Stufe-A vendored AppCore)
- **esp32.bt-analyzer**, **esp32.usb-analyzer**
- Dokumentierte Sync-Policy von `esp-hub-base` **v1.10.5** (hinter Hub **1.12.0**)
- Platform: **pioarduino** `54.03.21` (abweichend von G4)
- Domäne: USB-HCI / USB Soft-MITM + Lab-Host-Tools

### G6 — Lab / Vehicle USB & Car
- **hu-probe**: USB-Gadget/AOA/MSC, eigene WebUi/ConfigStore; DiagLog/HubClient/PanicTail nur **Namens-/Ideen-Übernahme**, stark divergiert (Jaccard ≪ 0.5)
- **esp32.pidrive**: PIO, WiFiManager-Stack, MSC/NBT-Lab; ConfigStore eigenständig

### G7 — Transport (Planung)
- **esp32.bt-gateway**: Planungs-/Doku-Repo, keine produktive FW-Architektur wie G1–G6

```text
                    iobroker.esp-hub (G2)
                            │ register / ota-push
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
   esp-hub-base (G1)   Classic .ino (G3)   PIO nodes (G4)
        │                   │                   │
        ├─ wireguard (G1)   └─ thin esphub/     └─ HubClient forks
        └─ analyzers (G5) vendored @1.10.5
   hu-probe / pidrive (G6) ── eigene Stacks, Hub-Protokoll optional
```

---

## 4. Capability Matrix

Legende: **Y** = im Code vorhanden · **—** = NOT_PRESENT / nicht belastbar · **P** = Planung/Docs only

| Repo | MCU | Build | WiFi | WebUI | HTTP API | OTA | NVS | Diag/Status | Logging | Recovery | BLE | USB/WG | Tests |
|------|-----|-------|------|-------|----------|-----|-----|-------------|--------|----------|-----|--------|-------|
| ESP32.esp-hub | ESP32+S3 | Arduino/.ino+core | Y | WebUi/gzip | Y | HTTP | Pref | /api/status+diag | DiagLog | Y | — | WG docs/base | BASIC scripts |
| iobroker.esp-hub | n/a | Node | — | Hub UI | Y | Orch. | — | Hub status | Adapter logs | — | — | WG via nodes | INTEGRATION+CI |
| esp32.wireguard | ESP32+S3 | Arduino+vendored core | Y | WebUi | Y | HTTP | Pref | Full diag | DiagLog | Y | — | WireGuard | BASIC host tests |
| esp32.network | ESP32+S3 | Classic .ino | Y | inline+gzip | Y | HTTP | Pref | /api/status | Serial | — | — | — | NONE |
| esp32.io-control | ESP32+S3 | Classic .ino | Y | inline+gzip | Y | HTTP | Pref | /api/status | Serial | — | — | — | NONE |
| esp32.communicator | ESP32+S3 | Classic .ino | Y | inline+gzip | Y | HTTP | Pref | /api/status | Serial | — | — | — | NONE |
| esp32.webradio | ESP32+S3(+C3 bins) | Classic .ino | Y | inline+gzip | Y | HTTP | Pref | /api/status | Serial | — | — | — | NONE |
| esp32.MeterMaster | ESP32+S3 | Classic .ino | Y | inline+gzip | Y | HTTP+GH | Pref | /api/status | ring+Serial | — | — | — | NONE |
| esp32.rfmonitor | S3(+mini) | PIO 6.4.0 | Y | WebServer | Y | HTTP | Pref | /api/status+SSE | mixed | partial | NimBLE | — | UNIT+CI |
| esp32.heartrate | S3(+mini) | PIO 6.4.0 | Y | WebServer | Y | HTTP | Pref | status+SSE | mixed | light | NimBLE | — | BASIC |
| esp32.ftmsprobe | S3(+mini) | PIO 6.4.0 | Y | WebServer | Y | HTTP | Pref | status+SSE | mixed | light | NimBLE | — | BASIC tools |
| esp32.ergo | S3 | PIO 6.4.0 | Y | WebServer | Y | HTTP | Pref | status+SSE | mixed | light | NimBLE | — | UNIT+tools |
| esp32.pidrive | S3 | PIO 6.4.0 | Y | WebServer | Y | HTTP | Pref | status | mixed | light | — | USB/MSC | LAB scripts |
| hu-probe | S3 | PIO 6.4.0 | Y | WebUi | Y | HTTP+GH | store | status+diag | own DiagLog | own | — | USB+WG | LAB+CI |
| esp32.bt-analyzer | ESP32+S3 | PIO pioarduino | Y | vendored WebUi | Y | HTTP | Pref | diag APIs | DiagLog | Y | HCI/BT | USB host+WG | E2E/LAB |
| esp32.usb-analyzer | S3 | PIO pioarduino | Y | vendored WebUi | Y | HTTP | Pref | diag APIs | DiagLog | Y | — | USB | LAB scripts |
| esp32.bt-gateway | P | Docs | P | P | P | P | P | P | P | P | P | P | NONE |

Familienweite **Konventionen** (Code-Hits ≥12 Repos): `/api/register`, `/api/status`, `/ota-upload` — Hub-Protokoll, nicht eine gemeinsame Library.

---

## 5. Duplication Analysis

| Komponente | Projekte | Typ | Gemeinsamkeit | Unterschiede | Potenzial |
|------------|----------|-----|---------------|--------------|-----------|
| **esp-hub-base core tree** | hub, wireguard, bt-analyzer, usb-analyzer | **A** (hub↔WG); **B** (analyzers) | AppCore/OTA/Recovery/Diag/WebUi | Analyzer pin **1.10.5**; NetworkWifi/WebUi/AppCore teilweise divergiert; usb unter `src/esphub/` | **Hoch** — Sync/Versionierung, keine neue Parallel-Lib |
| **HardwareInfo + CpuLoad** | Base + 5 classic nodes (+ Analyzer near-copies) | **A** | Identische CpuLoad.cpp; HI hashes family-identisch unter Classic | Classic HI leicht hinter/anders als Base tip | **Mittel** — Sync-Skript Stufe A |
| **HubClient (PIO family)** | rfmonitor, heartrate, ftmsprobe, ergo, pidrive | **A/B** | heartrate↔ftmsprobe token-identisch (CRLF-Diff); rfmonitor/ergo sehr nah | Domänen-Hooks, NetUtil-Kopplung | **Mittel** — eine HubClient-Datei teilen |
| **WiFiManager + portal** | G3+G4+G5+G6 PIO/Classic | **B** | tzapu WiFiManager, Setup-AP | Portal-SSID, Fail-Policy, Multi-STA nur Base/WG | **Niedrig–Mittel** — Behaviour in Base belassen |
| **HTTP OTA (`Update.begin`, `/ota-upload`)** | Fast alle FW-Repos | **B** | Arduino Update API, Multipart | OtaService vs inline `.ino` vs GithubOta (hu/MeterMaster) | **Mittel** nur wo AppCore schon da |
| **`/api/status` JSON** | ≥15 Repos | **B/C** | Version, WiFi, heap-ish Felder | Schema nicht identisch; Base hat diag/recovery | **Niedrig** — Vertrag dokumentieren, nicht forcen |
| **ConfigStore** | rfmonitor, heartrate, ftmsprobe, ergo, pidrive, hu-probe | **C/D** | Name + NVS-Idee | Jaccard ~0.17–0.42 — projektspezifische Keys | **Ablehnen** als Common |
| **NetUtil** | PIO nodes | **B** | WiFi helpers | Jaccard 0.33–0.83 | **Niedrig** |
| **DiagLog / PanicTail (hu-probe)** | Base vs hu-probe | **D** | Dateinamen | Jaccard ~0.2–0.6 — eigene Lab-Semantik | **Ablehnen** |
| **NimBLE usage** | rfmonitor, heartrate, ftmsprobe, ergo | **C** | gleiche Lib-Version | Domänenprofile (HF/FTMS/RF) | **Ablehnen** Domain-Merge |
| **pack_ui.py / gzip UI** | Viele Nodes + Base | **A/B** | PROGMEM gzip pipeline | Kopien pro Repo | **Mittel** — Tooling teilen |
| **ArduinoJson ^7.2.1** | 8 PIO Repos | **A** (deps) | gleiche Constraint | — | Nur beobachten |
| **Platform espressif32** | G4=`6.4.0` vs G5=`pioarduino 54.03.21` | **C** | Arduino-FW | Analyzer brauchen neueren USB/BT Stack | **Nicht angleichen** |

---

## 6. Existing Shared Infrastructure

### Bereits vorhanden (FACT)

1. **`ESP32.esp-hub/esp-hub-base`** — kanonischer Core (SoT laut `ROLLOUT_DERIVED.md`).
2. **Vendoring/Sync-Politik „Stufe A–D“** — nicht als PlatformIO-Registry-Lib, sondern **Copy/rsync** (`SYNC.md` bt-analyzer; `src/esphub/` classic/usb).
3. **iobroker.esp-hub** — gemeinsame Runtime-Orchestrierung (Register, OTA-Push, Bin-Serving).
4. **Dokumentations-/Audit-Toolchain** im Hub (Phase 1–6) — orthogonal zur FW-Plattform.
5. **technology-audit** — Evidence-Repo, **kein** Shared-Code-Repo.

### Nutzung heute

| Konsument | Mechanismus | Sync-Stand vs Base 1.12.0 |
|-----------|-------------|---------------------------|
| esp32.wireguard | Full core tree copy | ≈ aktuell (35/41 identical) |
| bt-analyzer | `src/core/` rsync @ **1.10.5** | **lag** + lokale Divergenz |
| usb-analyzer | `src/esphub/` vendor @ **1.10.5** | **lag** |
| Classic G3 | nur HardwareInfo+CpuLoad | Teil-Stufe A |
| G4 PIO nodes | **kein** AppCore-Vendor; eigener HubClient | parallel |
| hu-probe | selektive Namensparallelen | kein Base-Sync |

**Impliziter Common Layer existiert bereits.** Eine zweite „ESP32.Common.*“-Linie parallel dazu wäre schädlich, solange Base+Stufe-A nicht formalisiert und versioniert nachgezogen sind.

---

## 7. Shared-Library Candidates

Namen deskriptiv — **nicht** angelegt.

### C1 — `esp-hub-base` as versioned consumable (stärkster Kandidat)
- **Was:** bestehende Core-Tree als klare Dependency (git submodule / `lib_extra_dirs` / tagged package) + Sync-Gate
- **Wer:** G1, G5, mittelfristig ausgewählte G3/G4
- **Warum sinnvoll:** SoT existiert; Duplikation ist Copy-Drift, nicht fehlende Abstraktion
- **Schnittstelle:** bereits AppCore/OtaService/WebUi/Recovery

### C2 — Hub protocol client (`HubClient` + register/heartbeat contract)
- **Wer:** G4 (rfmonitor/heartrate/ftmsprobe/ergo/pidrive) + Base
- **Warum:** Token-nahe Duplikate; Hub-Vertrag familienweit
- **Risiko:** NetUtil/WiFi-Annahmen pro Projekt

### C3 — UI pack tooling (`pack_ui.py` / gzip PROGMEM)
- **Wer:** Base + classic + viele PIO
- **Warum:** echte Tool-Duplikation, wenig Runtime-Risiko

### C4 — Diagnostics field helpers (hwSummary / cpu*)
- **Wer:** bereits teilweise Stufe B in G3
- **Warum:** kleine, stabile Structs — aber nur wenn Sync mit HardwareInfo/CpuLoad gekoppelt bleibt

### Nicht als neue Lib vorschlagen
- „ESP32.Common.Network“ parallel zu `NetworkWifi`
- „ESP32.Common.Config“ über ConfigStores
- „ESP32.Common.BLE“
- „ESP32.Common.Web“ parallel zu `WebUi` für Monolith-.ino

---

## 8. Rejected Candidates / Gegenargumente

| Kandidat | Warum NICHT zusammenlegen |
|----------|---------------------------|
| Ein Universal-WiFi-Stack für alle 17 | Classic inline vs NetworkWifi vs Analyzer-Coex (BT/USB Echtzeit); unterschiedliche Fail/Portal-Policies |
| ConfigStore Common | Schema-Jaccard niedrig; Sicherheits-/Feld-Keys domänenspezifisch |
| BLE Common Runtime | Unterschiedliche Rollen (Scanner/Gateway/HF/FTMS); Timing/Coex |
| USB Gadget + USB Host Common | hu-probe (device) vs analyzers (host/MITM) — gegensätzliche Stacks |
| Platform-Version vereinheitlichen | Analyzer brauchen pioarduino/USB; Nodes stabil auf 6.4.0 |
| Classic .ino → AppCore Big-Bang | Hoher Regressionsaufwand; ROLLOUT ausdrücklich inkrementell Stufe A–D |
| hu-probe in Base zwingen | Lab/Vehicle Constraints, WG-Selektivrouting, USB-Gadget — Stabilitäts- und Release-Zyklus anders |
| technology-audit als Code-Lib | Boundary: Evidence ≠ Runtime |

---

## 9. Architecture Heatmap

| Capability | #Repos (ca.) | Reife | Duplikation | Konsolidierung |
|------------|---------------|-------|-------------|----------------|
| Hub protocol (register/status/OTA URL) | 15+ | Hoch | B (Konvention) | **LOW** (Vertrag doku) |
| esp-hub-base core | 4 (+Teile) | Hoch | A/B Copy-Drift | **HIGH** |
| WiFi provisioning | 14+ | Hoch | B | LOW–MEDIUM |
| WebUI | 14+ | Mittel–Hoch | B/C (zwei Generationen) | LOW |
| OTA HTTP | 14+ | Hoch | B | MEDIUM (via Base) |
| Config/NVS | 14+ | Mittel | C | **NONE** |
| Logging/DiagLog | Base-Linie | Hoch in G1/G5 | A in vendor; D in hu | MEDIUM (Sync) |
| Diagnostics APIs | Base-Linie | Hoch in G1/G5 | B | MEDIUM |
| Testing/E2E | ungleich | siehe §10 | — | LOW (keine Massentests) |
| Security/Credentials | portals, NVS WiFi | Mittel | B | LOW (keine Crypto-Lib-Pflicht) |
| BLE/USB domains | 4–6 | Hoch projektspezifisch | C | **NONE** |

**Höchste Konsolidierungschance:** Copy-Drift von `esp-hub-base` (Versionspin + Sync), nicht „neue Abstraktion erfinden“.

---

## 10. Testing / E2E Matrix

| Repo | Klasse | Belege |
|------|--------|--------|
| iobroker.esp-hub | **INTEGRATION** | `test/`, CI test-and-release |
| esp32.rfmonitor | **UNIT** (+ native) | `test/`, build.yml |
| esp32.ergo | **UNIT** | `test/`, tools/hw_smoke |
| esp32.wireguard | **BASIC** | `test/` host-oriented |
| hu-probe | **LAB / PRODUCTION-LIKE scripts** | collector tests, firmware CI, field tools |
| bt-analyzer / usb-analyzer / pidrive | **E2E/LAB** | extensive `tools/lab_*.py` (hardware-bound) |
| Classic G3 nodes | **NONE** (compile/smoke manuell via Hub) | keine test/-Trees |
| esp32.bt-gateway | **NONE** | Planung |
| ESP32.esp-hub base | **BASIC** | pack_ui/docs-audit; keine FW-Unit-Suite |

Familie ist **absichtlich labor-lastig**; Homogenisierung der Teststufen ist kein Architektur-Hebel für Shared Libs.

---

## 11. Technology-Audit Correlation

`technology-audit` bleibt Evidence-SoT. Relevante Korrelationen für Architektur (ohne Evidence zu kopieren):

| Thema | Audit-Slugs (Auszug) | Architektur-Implikation |
|-------|----------------------|-------------------------|
| Hub/Base | `esp32-esp-hub`, `iobroker-esp-hub` | Base+Hub-Protokoll validiert |
| WireGuard | `esp32-wireguard`, fritzwireguard | WG als Modul auf Base, nicht generisches Net-Common |
| Network node | `esp32-network` | Classic-Node bleibt eigenständig |
| BT/USB analyzers | `esp32-bt-analyzer`, `esp32-usb-analyzer`, HCI/USB refs | Domänen-Libs extern; Core nur Stufe A |
| HU / car | `hu-probe`, pidrive/BMW refs | G6 bewusst separat |
| BT gateway | `esp32-bt-gateway`, a2dp refs | Planung; kein Shared-Runtime-Zwang |

---

## 12. Prioritized Recommendations

### P0 — nicht anfassen
- Domänen: BLE Profile, USB Host vs Gadget, Webradio Audio, MeterMaster OLED/Car
- Platform-Version G4 vs G5 angleichen
- ConfigStore vereinheitlichen
- technology-audit mit Code mischen
- Classic-.ino Big-Bang auf AppCore

### P1 — hoher Nutzen / geringe Risiken
1. **Base-Sync-Disziplin:** Analyzer von 1.10.5 → dokumentierte Base-Version; Drift-Report (welche Core-Dateien divergieren)
2. **Ein Tooling-Pfad für `pack_ui`** (Kopie reduzieren)
3. **HubClient-Abgleich** heartrate/ftmsprobe/rfmonitor (bereits faktisch Zwillinge)

### P2 — interessant, nicht dringend
- `esp-hub-base` als explizite Dependency statt manueller rsync (ohne API-Bruch)
- Stufe-A Nachzug Recovery/DiagLog in ausgewählten G3/G4 laut ROLLOUT
- Kurzer Hub-Status-Feldkatalog (Dokument, kein Code-Zwang)

### P3 — bewusst projektspezifisch
- hu-probe, pidrive, webradio domain, bt-gateway Planung, Analyzer Capture-Planes

| Kandidat | Nutzen | Aufwand | Risiko | #Repos | Wartungsgewinn |
|----------|--------|---------|--------|---------|----------------|
| C1 Base consumable/sync | Hoch | Mittel | Mittel (Analyzer pin) | 3–6 | Hoch |
| C2 HubClient | Mittel | Niedrig | Niedrig–Mittel | 4–6 | Mittel |
| C3 pack_ui | Mittel | Niedrig | Niedrig | 8+ | Mittel |
| Neue Network/Web/Config Libs | Scheinbar hoch | Hoch | Hoch | viele | Negativ (zweite SoT) |

---

## 13. Per-Repo Inventory Snapshot

Kurzform; Details/Flags im JSON-Dump.

| Repo | MCU/Board | Framework | PlatformIO | WebUI | OTA | NVS | Logging | Diag | Versioning | Testing | Shared | Deploy |
|------|-----------|-----------|------------|-------|-----|-----|---------|------|------------|---------|--------|--------|
| ESP32.esp-hub | ESP32/S3 | Arduino | NOT_PRESENT (Arduino build) | Y | HTTP | Y | DiagLog | Y | ProjectConfig | BASIC | **is base** | bins in hub |
| iobroker.esp-hub | n/a | Node | NOT_PRESENT | Hub UI | Orch. | n/a | adapter | Hub | package.json | INTEGRATION | orchestrates | USB/OTA |
| esp32.wireguard | ESP32/S3 | Arduino | NOT_PRESENT | Y | HTTP | Y | DiagLog | Y | ProjectConfig | BASIC | full base copy | build.sh |
| esp32.network | ESP32/S3 | Arduino | NOT_PRESENT | Y | HTTP | Y | Serial | status | .ino FW | NONE | HI+Cpu | Hub bins |
| esp32.io-control | ESP32/S3 | Arduino | NOT_PRESENT | Y | HTTP | Y | Serial | status | .ino | NONE | HI+Cpu | Hub bins |
| esp32.communicator | ESP32/S3 | Arduino | NOT_PRESENT | Y | HTTP | Y | Serial | status | .ino | NONE | HI+Cpu | Hub bins |
| esp32.webradio | ESP32/S3 | Arduino | NOT_PRESENT | Y | HTTP | Y | Serial | status | .ino | NONE | HI+Cpu | Hub bins |
| esp32.MeterMaster | ESP32/S3 | Arduino | NOT_PRESENT | Y | HTTP+GH | Y | ring | status | .ino | NONE | HI+Cpu | Hub bins |
| esp32.rfmonitor | S3/mini | Arduino | Y 6.4.0 | Y | HTTP | Y | mixed | status/SSE | BuildFlags | UNIT | HubClient fork | PIO+Hub |
| esp32.heartrate | S3/mini | Arduino | Y 6.4.0 | Y | HTTP | Y | mixed | status/SSE | BuildFlags | BASIC | HubClient≈ftms | PIO |
| esp32.ftmsprobe | S3/mini | Arduino | Y 6.4.0 | Y | HTTP | Y | mixed | status/SSE | BuildFlags | BASIC | HubClient≈hr | PIO |
| esp32.ergo | S3 | Arduino | Y 6.4.0 | Y | HTTP | Y | mixed | status/SSE | BuildFlags | UNIT | PIO family | PIO |
| esp32.pidrive | S3 | Arduino | Y 6.4.0 | Y | HTTP | Y | mixed | status | BuildFlags | LAB | PIO family | PIO |
| hu-probe | S3 | Arduino | Y 6.4.0 | Y | HTTP+GH | store | own | status/diag | PIO envs | LAB/CI | weak name overlap | PIO+OTA |
| esp32.bt-analyzer | ESP32/S3 | Arduino | Y pioarduino | Y | HTTP | Y | DiagLog | full | VERSION+PIO | LAB/E2E | base@1.10.5 | PIO |
| esp32.usb-analyzer | S3 | Arduino | Y pioarduino | Y | HTTP | Y | DiagLog | full | VERSION | LAB | base@1.10.5 | PIO |
| esp32.bt-gateway | P | P | NOT_PRESENT | P | P | P | P | P | none | NONE | docs only | NOT_PRESENT |

---

## 14. Final Verdict

**TARGETED CONSOLIDATION RECOMMENDED**

Nicht: „17 Projekte → eine Common-Mega-Library“.  
Nicht: „NO CONSOLIDATION“ — die **Copy-Drift um `esp-hub-base`** und die **HubClient-Zwillinge** sind echte, belegte Duplikation.

Sondern: Die Familie hat bereits einen gemeinsamen technischen Kern (**esp-hub-base + Hub-Protokoll + ioBroker-Orchestrierung**), groß genug für eine **gezielte Plattform-/Sync-Strategie**. Domänen (BLE, USB Host/Gadget, Audio, Car UI) bleiben bewusst eigenständig.

### Antwort auf die Abschlussfrage

> Haben wir 17 eigenständige ESP32-Projekte mit sinnvoller Eigenständigkeit – oder einen gemeinsamen Kern, der eine gezielte Platform-/Library-Strategie rechtfertigt?

**Beides, geschichtet:** Eigenständigkeit in den Domänen ist sinnvoll und evidence-gestützt. Gleichzeitig existiert ein **gemeinsamer Hub-Core**, der heute per Vendoring gepflegt wird und **gezielt** (Sync, Versionspin, HubClient, UI-Tooling) konsolidiert werden sollte — in einer **separaten Folgephase**, nicht in diesem Audit.

---

## 15. Quality Checklist

- [x] 17/17 untersucht  
- [x] Code berücksichtigt  
- [x] Gemeinsamkeiten ermittelt  
- [x] Duplikation A–D getrennt  
- [x] Shared Infra erkannt  
- [x] Build/Dependency-Unterschiede erfasst  
- [x] Test/E2E verglichen  
- [x] technology-audit korreliert  
- [x] Kandidaten + Gegenargumente  
- [x] Keine Refactorings / keine FW-Änderungen / keine neuen Dependencies  
- [x] Bericht + reproduzierbares Inventory-JSON  

**Firmware changes: NONE · Refactorings: NONE**
