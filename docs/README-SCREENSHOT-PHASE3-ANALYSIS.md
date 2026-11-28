# Phase 3A/3B — WebUI-Screenshot-Automatisierung: Analyse

Stand: 2026-11-28 · Normative Quelle: [`../README-DESIGN.md`](../README-DESIGN.md) · Katalog: [`../tools/readme_audit/catalog.json`](../tools/readme_audit/catalog.json)

> **HISTORICAL** Phase-3 pilot inventory. Operative capture docs: [`../tools/screenshots/README.md`](../tools/screenshots/README.md). System map: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md).

> **Scope dieser Datei:** nur Bestandsaufnahme und Klassifikation.  
> **Nicht** in diesem Schritt: Flash/OTA, Browser-Capture, README-Massenänderungen, Firmware-Änderungen.

---

## 1. Methodik (Phase 3A)

Untersucht wurden alle **17** Katalog-Repositories plus Family-Tools unter `ESP32.esp-hub/tools/`.

Quellen:

- Repo-Layout aus `catalog.json` / `README-MIGRATION-PLAN.md`
- Suche nach PlatformIO, OTA, WebUI, mDNS, Playwright/Puppeteer/Selenium, Screenshot-Assets, Deploy-Skripten, CI
- Read-only Lab-Checks (Hub `:8093`, HTTP `/` und `/api/status`) — **kein Flash**

### Querschnitt — vorhandene Infrastruktur

| Thema | Befund |
|-------|--------|
| Browser-Automation in Repos | **Keine** Playwright/Puppeteer/Selenium-Pipelines |
| Playwright lokal | CLI nicht installiert; `npx playwright` → **1.65.1** verfügbar |
| Family `tools/` | nur `readme_audit/` — **kein** Screenshot-/OTA-Helper |
| Gemeinsames WebUI-Muster (Nodes + Base) | `web/*.html` → `pack_ui.py` → gzip PROGMEM (`UiPagesGz.h`) |
| Hub-OTA | Standard bei Hub-Nodes + Base (`otaUrl` / Hub-Push); MeterMaster abweichend (Browser + GitHub OTA) |
| PlatformIO | rfmonitor, heartrate, ftmsprobe, hu-probe, bt-/usb-analyzer, pidrive, ergo |
| Arduino-cli / IDE | network, io-control, communicator, webradio, MeterMaster, ESP32.esp-hub, wireguard |
| Deploy-Skripte | `ftmsprobe/tools/deploy.sh`, `ergo/tools/deploy.sh`, `bt-/usb-analyzer/tools/flash_lab_ota.sh` |
| Bestehende UI-Screenshots | **MeterMaster** (`docs/screenshots/`), **ergo** (`docs/ergometer/screenshots/`, bereits im README) |
| Hardware-Fotos | ESP32.esp-hub + iobroker.esp-hub (`docs/hardware/`); MeterMaster OLED |

### Lab-Erreichbarkeit (2026-11-28, read-only)

| Ziel | HTTP | Hinweis |
|------|------|---------|
| Hub Admin `192.168.178.113:8093` | 200 | Host-UI, immer Lab-tauglich |
| usb-analyzer Lab `:8080` | 200 | Host-UI (Debian) |
| bt-analyzer Lab `:8081` | 200 | Host-UI (Debian) |
| hu-probe Collector `:8088` | 200 | Host-UI; Gerät `.89` offline |
| ESP `.88` | 200, fw **0.3.21**, BT-Status | klar als **bt-analyzer** identifiziert |
| ESP `.87` / `.131` | 200, fw **0.4.8** / **0.4.9** | Hub-Name „bt-analyzer“, Status eher Base-Shell — **Flash: STOP/REVIEW** |
| ESP `.89` (hu-probe) | offline | unterwegs; FW-Bug autoCapture/WiFiMulti separat |

**Sicherheitsregel bestätigt:** Kein Flash auf Geräte mit unklarer Projektzuordnung (`.87`/`.131`).

---

## 2. Klassifikationstabelle (Phase 3B)

Legende: **Y** = ja · **N** = nein · **P** = teilweise · **?** = unklar / Lab-abhängig

| Repository | WebUI | Erreichbar (Lab) | OTA | USB/Serial | Build | Testgerät | Screenshot sinnvoll? | Automatisierbar? | Risiko | Empfehlung |
|------------|-------|------------------|-----|------------|-------|-----------|----------------------|------------------|--------|------------|
| ESP32.esp-hub | Y on-device | P (Gerät zuweisen) | Hub + `/ota-upload` | P arduino-cli | P | P | Y (Status/OTA-Template) | P | med (Gerät nicht überschreiben) | **B** |
| iobroker.esp-hub | Y **Host** `:8093` | **Y** | Host flash/OTA-API | Host USB | Y (Node) | Y (Adapter-Host) | Y (Fleet/OTA) | **Y** (kein ESP-Flash) | med (IPs/MACs) | **A** |
| esp32.wireguard | Y on-device + WG-Tab | P | Hub + build.sh | P | P | P | Y | P | **high** (Keys) | **B** |
| esp32.network | Y on-device | N (nicht online) | Hub | P arduino | P | ? | Y | P | **high** (Fritz-Creds-UI) | **B** |
| esp32.io-control | Y on-device | N | Hub | P | P | ? | Y | P | med (GPIO live) | **A** (wenn Gerät) |
| esp32.communicator | Y + Login | N | Hub | P | P | ? | Y | P | **high** (PIN/Session) | **B** |
| esp32.webradio | Y on-device | N | Hub | P | P | ? | **Y** | P | low–med | **A** |
| esp32.rfmonitor | Y SPA | N | Hub | Y PIO | Y + CI | lab IPs dok. | **Y** | P | med (SSID/MAC) | **A** |
| esp32.heartrate | Y SPA | N | Hub | Y PIO | Y + CI | ? | P | P | **high** (Health) | **B** |
| esp32.ftmsprobe | Y SPA | N | Hub + deploy.sh | Y PIO | Y | lab dok. | P | P | **high** (Bike-Control) | **B** |
| esp32.MeterMaster | Y SPA | N | Browser + GitHub | P | P | ? | Y (Shots exist.) | P | med (Settings) | **A** |
| hu-probe | Y device + collector | Collector Y / ESP N | PIO + Hub + GH | Y | Y + CI | ja, offline | Y | P | **high** (wifi2/WG) | **B** |
| esp32.bt-analyzer | Y device + Lab `:8081` | **Y** beide | flash_lab_ota.sh | Y PIO | Y | **Y** `.88` + Lab | **Y** | **Y**/P | high (WG/Pairing) | **A** |
| esp32.usb-analyzer | Y device + Lab `:8080` | Lab Y / Device ? | flash_lab_ota.sh | Y PIO | Y | Lab Y | **Y** | **Y**/P | low–med | **A** |
| esp32.bt-gateway | N (Planung) | N | geplant | N | N | N | **N** | N | n/a | **C** |
| esp32.pidrive | Y on-device (Katalog: false*) | N | PIO + curl OTA | Y | Y | lab | P | P | med (SoftAP/Config) | **B** |
| esp32.ergo | Y SPA | N | deploy.sh | Y PIO | Y + CI | lab | **Y** (12 Shots) | **Y**/P | low–med | **A** |

\* Katalog `has_web_ui: false` für pidrive ist veraltet — Firmware hat WebUI; Klassifikation hier nach Ist-Zustand.

---

## 3. Gruppen

### GROUP A — Screenshot sofort sinnvoll

Voraussetzungen: stabile WebUI, klarer Nutzen, Deployment oder Live-Erreichbarkeit vorhanden bzw. erreichbar ohne neue Infra.

| Repo | Warum A |
|------|---------|
| **iobroker.esp-hub** | Host-UI live; beweist Capture-Pipeline ohne ESP-Flash |
| **esp32.webradio** | Typisches Node-WebUI; niedriger Secret-Druck; Hub-OTA |
| **esp32.io-control** | Klare Tabs/APIs; DESIGN-Priorität |
| **esp32.rfmonitor** | Komplexe SPA; PIO+CI; lab IPs dokumentiert |
| **esp32.MeterMaster** | Echte Shots schon vorhanden; README-Einbindung unvollständig |
| **esp32.ergo** | Goldstandard: Shots + README + `deploy.sh` |
| **esp32.bt-analyzer** | Device `.88` + Lab `:8081` live identifiziert |
| **esp32.usb-analyzer** | Lab `:8080` live; Inventory dokumentiert |

### GROUP B — sinnvoll, Voraussetzungen fehlen / Risiko

| Repo | Blocker |
|------|---------|
| ESP32.esp-hub | Dediziertes Base-Gerät nötig; Flash-Risiko auf Spezial-Firmware |
| esp32.wireguard | Key-Formulare — nur leere/redacted Zustände |
| esp32.network | Fritz-Credentials in Settings-UI |
| esp32.communicator | PIN-Login / Session |
| esp32.heartrate | Gesundheitsdaten |
| esp32.ftmsprobe | Unauthenticated Bike-Control |
| hu-probe | Gerät offline; Config-Secrets; Dual-UI |
| esp32.pidrive | Lab/SoftAP-Kontext; Katalog/Doku nachziehen |

### GROUP C — kein Screenshot sinnvoll (jetzt)

| Repo | Grund |
|------|-------|
| **esp32.bt-gateway** | Keine Firmware / keine WebUI (nur Planung) |

---

## 4. Pilot-Empfehlung (max. 3)

Auswahl nach Auftrag: (1) typisch · (2) komplex · (3) bereits automatisierbare Infra — **ohne** Flash in Phase 3A/B.

| # | Pilot | Rolle | Deployment (Priorität) | Browser | Screenshot-Ziele (Vorschlag) | Capture jetzt? |
|---|-------|-------|------------------------|---------|------------------------------|----------------|
| 1 | **esp32.webradio** | typisches on-device WebUI | bestehendes Hub-OTA → sonst arduino-cli USB | Playwright neu | `docs/screenshots/now-playing.png`, ggf. `stations.png` | **NO** bis Gerät eindeutig online/OTA |
| 2 | **esp32.bt-analyzer** | komplex (Device + Lab-Host) | Lab-Host ohne Flash; Device `.88` ohne Flash; OTA nur bei Bedarf `flash_lab_ota.sh` | Playwright | Lab: `overview.png`; Device: `status.png` / Analyzer-Tab — **ohne** WG-Key-Form, ohne Pairing-Secrets | **PARTIAL YES** (Host+`.88` live) |
| 3 | **iobroker.esp-hub** | vorhandene Infra / Capture-Toolchain | keiner (Host schon up) | Playwright | `docs/screenshots/devices.png`, `ota-flash.png` (ohne Secrets) | **YES** (Host live) |

### Bewusst nicht als Pilot #1–3

| Kandidat | Grund der Zurückstellung |
|----------|--------------------------|
| esp32.ergo | Bereits starke manuelle Shot-Doku; besser **Phase 3 Erweiterung** (Repro der bestehenden Shots) als erster Toolchain-Pilot |
| esp32.rfmonitor | Stark, aber Gerät derzeit nicht live; nach webradio/bt-analyzer |
| esp32.network | DESIGN-Favorit, aber Creds-UI → erst Secret-Policy + sicherer Tab |
| MeterMaster | Asset-Refresh/README-Link eher Folgeauftrag |
| usb-analyzer | Parallel zu bt-analyzer; nach erfolgreichem Analyzer-Pilot |

### Screenshot automation possible (Pilot-Vorschau)

| Pilot | Verdict |
|-------|---------|
| iobroker.esp-hub | **YES** |
| esp32.bt-analyzer | **PARTIAL** (Host+Device live; kein Flash nötig für erste Shots) |
| esp32.webradio | **PARTIAL** (Pipeline ja; Gerät/OTA noch nicht) |

---

## 5. Empfohlene Tool-Richtung (noch nicht implementiert)

Keine parallele Deploy-Infrastruktur. Vorgeschlagen für Phase 3C+:

```text
ESP32.esp-hub/tools/screenshots/     # gemeinsame Capture-Logik (Playwright via npx/Python)
  README.md
  capture.py                         # discover → wait HTTP → navigate → shot → validate
  projects/
    iobroker-esp-hub.yaml            # URL, waits, selectors, asset paths, redact rules
    esp32-bt-analyzer.yaml
    esp32-webradio.yaml
```

Projektspezifische Deploy-Skripte (`deploy.sh`, `flash_lab_ota.sh`, Hub-OTA) **wiederverwenden**, nicht ersetzen.

Manifest (ohne Secrets): project, fw version, capture date, URL, asset name, purpose, source device id (MAC/mDNS), method.

---

## 6. Gate vor Phase 3C

Erst nach Freigabe dieser Analyse:

1. Playwright-Capture-Minimalpfad an **iobroker.esp-hub** (kein Firmware-Touch)
2. Danach **bt-analyzer** Host + optional Device `.88` (Identity verifiziert; kein Flash)
3. **webradio** erst wenn Hub-Device eindeutig (Name/fw/mDNS) und OTA-Ziel bestätigt

Bei unklarer Geräte-ID weiterhin: **STOP und REVIEW**.

---

## 7. Kurzfazit

| Metrik | Wert |
|--------|------|
| Repositories analysed | 17 |
| GROUP A | 8 |
| GROUP B | 8 |
| GROUP C | 1 |
| Pilot projects | 3 (webradio, bt-analyzer, iobroker.esp-hub) |
| Existing UI screenshot sets | 2 (MeterMaster, ergo) |
| Browser automation today | none in-repo; Playwright via npx usable |
| Flash in this phase | **none** |

**Entscheidung für Fortsetzung:** Analyse **SUCCESS** → Pilot-Capture darf starten; Familien-Rollout erst nach stabilem Pilot (SUCCESS/PARTIAL/BLOCKED laut Auftrag).

**Phase 3C–F:** Ergebnis in [`README-SCREENSHOT-PHASE3CF-RESULT.md`](README-SCREENSHOT-PHASE3CF-RESULT.md) — Playwright-Capture gegen Hub `:8093`, bt-analyzer Lab `:8081` und Device `.88` erfolgreich; webradio **BLOCKED** (kein Live-Gerät).
