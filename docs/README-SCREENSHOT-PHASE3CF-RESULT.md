# PHASE 3C–F RESULT

Stand: 2026-11-28 · Analyse: [`README-SCREENSHOT-PHASE3-ANALYSIS.md`](README-SCREENSHOT-PHASE3-ANALYSIS.md) · Runner: [`../tools/screenshots/`](../tools/screenshots/)

> **HISTORICAL** Phase-3C–F capture pilot record. Do not re-run as a checklist; use `tools/screenshots/` for new work.  
> System map: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md).

> Scope: realer Playwright-Capture gegen **bereits laufende** WebUIs.  
> **Kein** Flash/OTA/Firmware-/Config-Change. **Keine** README-Einbindung (Phase 3I).

---

## Querschnitt

| Check | Result |
|-------|--------|
| Playwright (`npx` / local `1.65.1`) | **PASS** |
| Capture runner `tools/screenshots/capture.mjs` | **READY** |
| README integration | **NOT YET** |
| Flash/OTA in this phase | **none** |

Hinweis: `waitUntil: networkidle` scheitert an SSE-UIs → Runner nutzt `load` + `--wait-selector`.

---

## Pilot: iobroker.esp-hub

| Field | Value |
|-------|-------|
| Endpoint | `http://192.168.178.113:8093/` |
| Reachable | **YES** (HTTP 200, title ESP-Hub) |
| Playwright | **PASS** |
| Screenshot | **PASS** → `iobroker.esp-hub/docs/screenshots/dashboard.png` (~117 KB, 1440×900) |
| UI state | Tab **Geräte**, `#device-grid` sichtbar, adapter **v0.5.15** |
| Auth | none |
| Security review | **PASS** (REVIEW: Lab-IPs/MACs sichtbar — kein Passwort/Token/Key; für Family-Lab-Docs akzeptabel) |
| Reproducibility | **PASS** (Run1 ~116.8 KB / Run2 ~117.2 KB, gleicher Viewport/Tab) |
| README integration | **NOT YET** |
| Automation | **READY** |

---

## Pilot: esp32.bt-analyzer — Lab WebUI

| Field | Value |
|-------|-------|
| Endpoint | `http://192.168.178.187:8081/` |
| Reachable | **YES** |
| Playwright | **PASS** (nach Fix `load` statt `networkidle`) |
| Screenshot | **PASS** → `bt-analyzer/docs/screenshots/lab-dashboard.png` (~104 KB) |
| UI state | Tab **Übersicht**, `#panel-overview`, ctrl **0.3.16**, Health ok |
| Auth | none |
| Security review | **PASS** (Lab-Ports/Topologie; kein Pairing-Passkey, kein WG-Key) |
| Reproducibility | **PASS** (Run1/Run2 ~104 KB) |
| README integration | **NOT YET** |
| Automation | **READY** |

---

## Pilot: esp32.bt-analyzer — Device WebUI

| Field | Value |
|-------|-------|
| Endpoint | `http://192.168.178.88/` |
| Reachable | **YES** |
| Device | ESP32-S3, fw **0.3.21**, hub-name bt-analyzer, MAC `68B6B329339C` |
| Playwright | **PASS** |
| Screenshot | **PASS** → `bt-analyzer/docs/screenshots/device-dashboard.png` (~61 KB) |
| UI state | Tab **Analyzer**, Live, BLE idle, no peer |
| Auth | none |
| Security review | **PASS** (BD_ADDR sichtbar — erwartbar für Analyzer; kein WG-Config-Formular) |
| Reproducibility | **PASS** (Run1/Run2 gleiche Größe) |
| README integration | **NOT YET** |
| Automation | **READY** |

Lab UI ≠ Device UI — getrennt dokumentiert (`lab-dashboard.png` / `device-dashboard.png`).

---

## Pilot: esp32.webradio

| Field | Value |
|-------|-------|
| Endpoint (device) | **nicht online** |
| Hub inventory | keine webradio-Node unter den 4 online Devices |
| Build | Arduino sketch + Hub-OTA-Pfad vorhanden |
| OTA target | **nicht deterministisch** (kein bekanntes Live-Gerät / keine eindeutige MAC in Hub) |
| Screenshot | **BLOCKED** |
| Verdict | **BLOCKED – deployment target not sufficiently deterministic** |

Kein Flash/OTA ohne Freigabe eines konkreten Testziels.

---

## Entscheidung

| Overall | **SUCCESS** (für Host/Live-Piloten) |
|---------|-------------------------------------|
| Pipeline | Kleine Playwright-CLI ist **sinnvoll und zuverlässig** für bereits laufende WebUIs |
| Next | Phase 3G–M: siehe [`README-SCREENSHOT-PHASE3GM-RESULT.md`](README-SCREENSHOT-PHASE3GM-RESULT.md) |

### Capture-Manifest (ohne Secrets)

| project | screenshot | URL | viewport | browser | date (UTC) | source |
|---------|------------|-----|----------|---------|------------|--------|
| iobroker.esp-hub | dashboard.png | `http://192.168.178.113:8093/` | 1440×900 | Chromium/Playwright 1.65.1 | 2026-11-28 | host adapter |
| esp32.bt-analyzer | lab-dashboard.png | `http://192.168.178.187:8081/` | 1440×900 | Chromium/Playwright 1.65.1 | 2026-11-28 | Debian lab UI |
| esp32.bt-analyzer | device-dashboard.png | `http://192.168.178.88/` | 1440×900 | Chromium/Playwright 1.65.1 | 2026-11-28 | ESP fw 0.3.21 |
