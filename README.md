# ESP32.esp-hub — Basis-Firmware & Projektübersicht

![Version](https://img.shields.io/badge/version-1.12.0-blue)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

> **Standard-Firmware für ESP32** und Einstieg in die MPunktBPunkt-ESP-Familie: WiFi, Heartbeat, OTA und Web-UI als gemeinsame Basis. Zentrale Verwaltung über [iobroker.esp-hub](https://github.com/MPunktBPunkt/iobroker.esp-hub).


`MPunktBPunkt ESP32 · PLATFORM`

README layout for the family: [`README-DESIGN.md`](README-DESIGN.md) · Documentation system: [`docs/README-DOCUMENTATION-SYSTEM-AUDIT.md`](docs/README-DOCUMENTATION-SYSTEM-AUDIT.md) · Catalog versions: [`docs/PROJECT-CATALOG-AUTOMATION.md`](docs/PROJECT-CATALOG-AUTOMATION.md) · Historical migration record: [`docs/README-MIGRATION-PLAN.md`](docs/README-MIGRATION-PLAN.md).

---

## Überblick

`esp-hub-base` **v1.12.0** ist die gemeinsame Grundlage aller Firmwares in dieser Familie. Sie übernimmt:

- WLAN über **WiFiManager** (Captive Portal, keine Zugangsdaten im Quellcode)
- periodischen **Heartbeat** an den ioBroker-ESP-Hub
- **OTA** (Hub-Push oder Upload in der ESP-Web-UI)
- eine **Status-Webseite** mit Live-Updates (SSE)

Eigene Sensoren und Logik gehören in klar markierte Abschnitte — der Rest bleibt unverändert. Daraus entstehen die abgeleiteten Projekte unten.

```text
  [ ESP32 / ESP32-S3 Nodes ]
           │ Heartbeat / OTA
           ▼
  [ iobroker.esp-hub :8093 ]  ← Geräte, Firmware, Compile, USB-Flash
           │
           ▼
  [ ioBroker States / Dashboard ]
```

---

## Sicherheit: WLAN & Geheimnisse

**In den `.ino`-Dateien stehen keine WLAN-SSIDs und keine Passwörter.**

| Was | Wie |
|-----|-----|
| WLAN | Nur über WiFiManager-Portal beim ersten Start (oder nach Reset) |
| Speicherung | Zugangsdaten liegen im ESP-NVS (Flash), nicht im Git |
| Hub-Adresse | Optionaler Default `HUB_HOST` / `HUB_PORT` — kann im Portal überschrieben werden |
| Reset | BOOT-Taste ca. **3 s** beim Einschalten → Portal erneut, gespeichertes WLAN weg |

Portal-Namen der Familie (Beispiele):

| Firmware | Captive-Portal-SSID |
|----------|---------------------|
| esp-hub-base | `ESP-Hub-Setup` |
| esp32.network | `ESP-Net-Setup` |
| esp32.webradio | `ESP-WebRadio` |
| esp32.io-control | `ESP-IO-Setup` |
| esp32.communicator | `ESP-Comm-Setup` |
| esp32.MeterMaster | `MeterMaster-Setup` |
| esp32.rfmonitor | `ESP-RFMonitor-Setup` |
| esp32.heartrate | `ESP-HR-Setup` |

> **Hinweis:** `WiFi.begin(ssid, psk, …)` im Communicator nutzt nur die **bereits gespeicherten** NVS-Daten (`WiFi.SSID()` / `WiFi.psk()`), z. B. für BSSID-/Kanalwechsel — keine Klartext-Secrets im Sketch.

---

## Projektfamilie (Stand)

```text
Platform
├── ESP32.esp-hub          (diese Basis)
├── iobroker.esp-hub
└── esp32.wireguard

Nodes
├── esp32.network
├── esp32.io-control
├── esp32.communicator
├── esp32.webradio
├── esp32.rfmonitor
├── esp32.heartrate
├── esp32.ftmsprobe
└── esp32.MeterMaster

Specialized / Lab / Transport
├── hu-probe
├── esp32.bt-analyzer
├── esp32.usb-analyzer
├── esp32.bt-gateway
├── esp32.pidrive
└── esp32.ergo
```

Partner (kein ESP-Firmware-Repo): [pidrive](https://github.com/MPunktBPunkt/pidrive).

<!-- FAMILY-CATALOG:BEGIN -->
| Projekt | Klasse | Version | Kurzbeschreibung | Repo |
|---------|--------|---------|------------------|------|
| **ESP32.esp-hub** | PLATFORM | 1.12.0 | Heartbeat, Lifecycle, BaseModule+UiTabs, gzip Web-UI, DiagLog, Recovery | [ESP32.esp-hub](https://github.com/MPunktBPunkt/ESP32.esp-hub) |
| **iobroker.esp-hub** | PLATFORM | 0.5.15 | ioBroker-Adapter: Geräte, OTA, USB-Flash, Compiler, Monitor | [iobroker.esp-hub](https://github.com/MPunktBPunkt/iobroker.esp-hub) |
| **esp32.wireguard** | PLATFORM | 0.4.9 | Modularer WireGuard-Client auf esp-hub-base; optional, nie blockierend | [esp32.wireguard](https://github.com/MPunktBPunkt/esp32.wireguard) |
| **esp32.network** | HUB NODE | 1.7.0 | LAN-Scanner, Inventar, optional FritzBox TR-064 | [esp32.network](https://github.com/MPunktBPunkt/esp32.network) |
| **esp32.io-control** | HUB NODE | 1.7.0 | GPIO/ADC/DAC/PWM, I2C/SPI, Takt, DMM, Mini-Oszi | [esp32.io-control](https://github.com/MPunktBPunkt/esp32.io-control) |
| **esp32.communicator** | HUB NODE | 1.9.0 | ESP-NOW Messenger, Anrufe, WebRTC-Signaling über Hub | [esp32.communicator](https://github.com/MPunktBPunkt/esp32.communicator) |
| **esp32.webradio** | HUB NODE | 2.5.0 | Internet-Radio/Podcasts im Browser, radio-browser, Favoriten | [esp32.webradio](https://github.com/MPunktBPunkt/esp32.webradio) |
| **esp32.rfmonitor** | HUB NODE | 1.10.5 | WLAN-/BLE-Beobachter, RF-Score, History, Hub-Telemetrie | [esp32.rfmonitor](https://github.com/MPunktBPunkt/esp32.rfmonitor) |
| **esp32.heartrate** | HUB NODE | 0.3.3 | BLE-HF-Gateway (Polar H9), Sessions, Export, Hub | [esp32.heartrate](https://github.com/MPunktBPunkt/esp32.heartrate) |
| **esp32.ftmsprobe** | HUB NODE | 0.1.5 | Fernsteuerbarer GATT/FTMS-Explorer (Ergo-Labor) | [esp32.ftmsprobe](https://github.com/MPunktBPunkt/esp32.ftmsprobe) |
| **esp32.MeterMaster** | HUB NODE | 0.5.0 | OLED-Zähleranzeige für MeterMaster + optional Hub-Heartbeat | [esp32.MeterMaster](https://github.com/MPunktBPunkt/esp32.MeterMaster) |
| **hu-probe** | LAB / VEHICLE | 0.3.41 | HU USB-Gadget-Messplattform (MSC/AOA) + Collector + WG | [hu-probe](https://github.com/MPunktBPunkt/hu-probe) |
| **esp32.bt-analyzer** | ANALYZER | 0.3.20 | On-chip Bluetooth HCI analyzer (VHCI) + Lab-UI | [esp32.bt-analyzer](https://github.com/MPunktBPunkt/esp32.bt-analyzer) |
| **esp32.usb-analyzer** | ANALYZER | 0.0.52 | USB Protocol Analyzer / Soft-MITM Lab (S3×2) | [esp32.usb-analyzer](https://github.com/MPunktBPunkt/esp32.usb-analyzer) |
| **esp32.bt-gateway** | TRANSPORT | Planung | WiFi→BT Classic A2DP/AVRCP Gateway (PDAP) | [esp32.bt-gateway](https://github.com/MPunktBPunkt/esp32.bt-gateway) |
| **esp32.pidrive** | TRANSPORT | 0.4.61-dev | USB-Medien-Gadget für PiDrive / Werksradio | [esp32.pidrive](https://github.com/MPunktBPunkt/esp32.pidrive) |
| **esp32.ergo** | SPECIALIZED | 0.3.26-dev | Trainingsrechner / BLE-ERG für Hammer Varon XTR II | [esp32.ergo](https://github.com/MPunktBPunkt/esp32.ergo) |
<!-- FAMILY-CATALOG:END -->

### Was welches Projekt macht

- **esp-hub-base** — Minimaler Node: online im Hub, OTA-fähig, Web-Status. Ideal als Vorlage.
- **iobroker.esp-hub** — Zentrale im Browser (`http://<ioBroker-IP>:8093`): Geräteübersicht, Firmware-Ablage, Sketch kompilieren, USB flashen, Seriell-Monitor, OTA anstoßen.
- **esp32.wireguard** — Optionaler WireGuard-Client; Secrets nur zur Laufzeit; App darf ohne VPN weiterlaufen.
- **esp32.network** — Subnetz scannen, Geräte benennen/überwachen; optionale Anreicherung über FritzBox.
- **esp32.webradio** — ESP hostet die UI; Streams spielen im Browser (HTML5). Lokal/Genre/Quellen über radio-browser.info; Podcasts per ESP-RSS-Proxy. Audio-Ausgabe = Browser (auch BT-Lautsprecher am Handy/PC); kein A2DP vom Chip.
- **esp32.io-control** — Labor-/Werkstatt-IO: Pinout, Modi, Bus-Tools, PWM/CLOCK, Zähler, DMM, ADC-Scope.
- **esp32.communicator** — Direktfunk per ESP-NOW parallel zu WiFi; Chat-UI; Anruf/WebRTC-Signaling über den Hub.
- **esp32.MeterMaster** — Kleines OLED für Zählerstände (MeterMaster-Adapter); kann zusätzlich im ESP-Hub erscheinen.
- **esp32.rfmonitor** — Fester Standort-Monitor: WLAN-/BLE-Scans, RF-Score mit Breakdown, Charts, Events, Hub-Heartbeat.
- **esp32.heartrate** — Brustgurt/BLE-HR: Live-Charts, Session-Archiv, Continuity, JSON/CSV-Export inkl. Hub-Ablage.
- **esp32.ftmsprobe** — BLE/FTMS-Laborsonde für Ergometer-Gatt; Vorläufer der Ergo-BLE-Schicht.
- **hu-probe** — Fahrzeug-HU USB-Host-Verhalten messen (Golden BMW NBT Evo); Collector + Evidence.
- **esp32.bt-analyzer** — HCI on-chip Capture/Lab (kein Dongel); Gates und Boundaries im README.
- **esp32.usb-analyzer** — Soft-Lab USB Host/Device; transparentes MITM nicht claimed.
- **esp32.bt-gateway** — Geplantes WiFi→A2DP/AVRCP-Gateway für PiDrive.
- **esp32.pidrive** — ESP32-S3 MSC-Gadget mit PUMP zur PiDrive-Seite.
- **esp32.ergo** — Eigenständiger Trainings-Node am Hammer-Ergometer.

---

## Features der Basis (`esp-hub-base`)

- **WiFiManager** — Captive Portal `ESP-Hub-Setup`
- **ESP-Hub Heartbeat** — Registrierung inkl. `chipModel`, `freeSketch`, optional `freePsram`/`psramSize`, `ios`
- **IO-Werte** — eigene Messwerte im Hub-Dashboard
- **OTA** — Hub-Push oder Drag & Drop in der ESP-Web-UI
- **Web-UI** — Status + OTA unter `http://<ESP-IP>/` (SSE, gzip aus `web/index.html`); PSRAM wenn aktiv
- **mDNS** — typisch `http://esphub-<mac6>.local/`
- **WLAN-Reset** — BOOT 3 s beim Einschalten
- **PSRAM** — Boot-Log + Telemetrie; Aktivierung nur über Board/FQBN (N8R2: QSPI)

---

## Voraussetzungen

| Typ | Details |
|-----|---------|
| **Board** | ESP32 / ESP32-S3 (ESP8266 nur mit Anpassungen) |
| **Partition** | Empfehlung: **Minimal SPIFFS** (~1,9 MB App) für OTA-Kopffreiheit |
| **WiFiManager** | tablatronix / tzapu |
| **ArduinoJson** | bblanchon v6 oder v7 |
| **ioBroker** | [iobroker.esp-hub](https://github.com/MPunktBPunkt/iobroker.esp-hub) |

### YD-ESP32-S3 N8R2 (2022-V1.4, Dual-USB-C)

Labor-Referenz (technology-audit / hu-probe): **8 MiB Quad-Flash + 2 MiB Quad-PSRAM**. PSRAM ist **nicht** automatisch aktiv — Build muss `BOARD_HAS_PSRAM` + **QSPI** setzen. **OPI/Octal** nur für R8-Module, nicht für N8R2.

| Einstellung | Wert |
|-------------|------|
| Board (Arduino) | ESP32S3 Dev Module |
| PSRAM | **QSPI PSRAM** (`PSRAM=enabled`) — nicht OPI |
| Flash Size | **8MB** |
| Partition | **Minimal SPIFFS** |
| Upload/Monitor | USB-Port **COM** (CH343); Port **USB** = OTG — bei Netzteil am COM den OTG-Port offen lassen |
| Hub-FQBN | `esp32:esp32:esp32s3:PSRAM=enabled,FlashSize=8M,PartitionScheme=min_spiffs` |

Nach dem Flash: Seriell `[HW] PSRAM=2048 KB …` bzw. Web-UI „PSRAM frei“. `PSRAM=0` → Build ohne QSPI oder falsches Modul.

Abgeleitete Nodes: große Puffer (`ps_malloc` / `heap_caps_malloc(…, MALLOC_CAP_SPIRAM)`) in PSRAM; JSON/Strings und DMA weiter im internen RAM.

---

## Referenz-Hardware

| ESP32 D1 Mini | | ESP32-S3 | | NodeMCU (ESP8266) | |
|:---:|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/hardware/esp32-d1-mini-top.jpg" width="220" alt="D1 Mini oben"> | <img src="docs/hardware/esp32-d1-mini-bottom.jpg" width="220" alt="D1 Mini unten"> | <img src="docs/hardware/esp32-s3-top.jpg" width="220" alt="S3 oben"> | <img src="docs/hardware/esp32-s3-bottom.jpg" width="220" alt="S3 unten"> | <img src="docs/hardware/nodemcu-top.jpg" width="220" alt="NodeMCU oben"> | <img src="docs/hardware/nodemcu-bottom.jpg" width="220" alt="NodeMCU unten"> |

*Oben / unten je Board — Referenzfotos aus dem MPunktBPunkt-Labor.*

---

## Quickstart (Basis)

1. Ordner `esp-hub-base/` öffnen (Sketch inkl. `src/core/`)  
2. **`ProjectConfig.h`** anpassen — **nur Name/Hub, keine WLAN-Secrets:**

```cpp
#define DEVICE_NAME  "Mein ESP32"
#define HUB_HOST     "192.168.178.113"   // deine ioBroker-/Hub-IP
#define HUB_PORT     8093
```

3. Flashen (USB oder später OTA)  
4. Hotspot **`ESP-Hub-Setup`** verbinden → **WLAN + Hub-IP** im Portal eingeben  
5. Dashboard: `http://<ioBroker-IP>:8093`  
6. ESP-Web-UI: `http://<ESP-IP>/`

> **ESP32-S3:** USB-Port mit **COM**-Beschriftung; vor dem Flashen kurz **RST** tippen.

---

## Vorkompilierte Firmware

Schema: `{name}.{version}.{family}.bin`

| Datei | Board |
|-------|-------|
| `esp-hub-base.1.12.0.esp32.bin` | ESP32 / D1 Mini (aktuell) |
| `esp-hub-base.1.12.0.esp32s3.bin` | ESP32-S3 N8R2 (aktuell) |
| `esp-hub-base.1.11.1.*.bin` | vorherige Minor |
| `esp-hub-base.1.11.0.*.bin` / `1.10.5.*.bin` | ältere Stände |
| `esp-hub-base.1.8.0.*.bin` | Baseline-Freeze |

Gleiche Namenskonvention gilt für die abgeleiteten Repos und die Ablage unter `iobroker.esp-hub/firmware/`.

---

## Sketch-Struktur (Vorlage)

Ab v1.9.0 liegt die Firmware unter `esp-hub-base/` mit Core in `src/core/` (`AppCore`, Network, Hub, Web, OTA).

| Abschnitt / Pfad | Beschreibung | Anpassen? |
|------------------|--------------|-----------|
| **`ProjectConfig.h`** | Name, Hub-IP/Port, Intervalle, Reset-Pin | ✅ |
| **EIGENE HARDWARE** (`.ino`) | Pin-Definitionen | ✅ |
| **IO-TABELLE** (`.ino`) | Messwerte fürs Dashboard | ✅ |
| **MESSWERTE EINLESEN** | `updateIoValues()` | ✅ |
| **`src/core/`** | WiFi, Web-UI, Heartbeat, OTA, `Lifecycle`/`Fsm<>`, Diag | ❌ (Plattform) |

Build: gesamten Ordner `esp-hub-base/` mit Arduino IDE / `arduino-cli compile … esp-hub-base` (nicht nur die `.ino` allein). Web-UI: `web/index.html` → `python3 tools/pack_ui.py` → `UiPagesGz.h` committen ([WEBUI_GZ.md](docs/update/WEBUI_GZ.md)).

---

## Heartbeat (`POST /api/register`)

| Feld | Beschreibung |
|------|--------------|
| `mac`, `name`, `hwType`, `version`, `ip` | Identität |
| `rssi`, `uptime`, `freeHeap` | Laufzeit (`freeHeap` = interner DRAM) |
| `chipModel` | z. B. `ESP32-S3`, `ESP32-D0WDQ6` |
| `freeSketch` | freier OTA-Flash (Bytes) |
| `freePsram`, `psramSize` | optional (ab 1.8.0); `0` ohne PSRAM-Build |
| `ios` | Sensor-/Aktorwerte als Objekt |

Antwort u. a.: gewünschtes Heartbeat-Intervall, optionale `otaUrl` für Push-Updates.

---

## Typischer Ablauf mit dem Hub

1. Adapter [iobroker.esp-hub](https://github.com/MPunktBPunkt/iobroker.esp-hub) installieren und starten (Port **8093**)  
2. Firmware flashen (USB im Hub-UI oder vorkompilierte `.bin`)  
3. Portal: WLAN + Hub-IP setzen  
4. Gerät erscheint unter **Geräte**  
5. Updates später per **OTA** aus dem Hub oder per Web-Upload am ESP  

USB-Hinweise (LXC/Proxmox): siehe README von `iobroker.esp-hub` — Geräte-Major `c 188:*` und Mounts für `ttyUSB0`/`ttyUSB1` bzw. `by-id`, falls mehrere Adapter.

---

## Neue Firmware aus der Basis ableiten

1. Ordner `esp-hub-base/` kopieren / Fork dieses Repos  
2. In `ProjectConfig.h`: `DEVICE_NAME`, `FW_VERSION`, Portal-SSID anpassen  
3. In der `.ino`: Hardware + `ios` + `updateIoValues()` ergänzen  
4. `src/core/` möglichst belassen; ab M10 über BaseModule erweitern  
5. Bins als `{projekt}.{version}.esp32.bin` / `.esp32s3.bin` ablegen und optional im Hub bündeln  

---

## Plattform-Umbau (M0–M11)

`esp-hub-base` **v1.10.5** schließt M0–M11 ab und liefert die Web-UI als gzip-PROGMEM aus `web/index.html` (Ergo-Weg). Verträge, ADRs und Roadmap: **[docs/update/](docs/update/README.md)**. Hub-/OTA-/Status-Verträge von v1.8.0 bleiben kompatibel.

Doxygen: `cd esp-hub-base && doxygen Doxyfile` → `build/docs/html/`. Kommentarstandard: [docs/KOMMENTARSTANDARD.md](docs/KOMMENTARSTANDARD.md). Jeder Source-Header verweist auf dieses Basis-Repo.

---


## Technical Evidence

Investigation, validation and evidence:
[MPunktBPunkt/technology-audit — esp32-esp-hub](https://github.com/MPunktBPunkt/technology-audit/tree/main/projects/esp32-esp-hub).

The audit holds facts, lab evidence, limits, procedures and open questions.

## Releases

Version history: [GitHub Releases](https://github.com/MPunktBPunkt/ESP32.esp-hub/releases).

Current version: **1.12.0**

## License & Support

GNU General Public License v3.0 © MPunktBPunkt — siehe [LICENSE](LICENSE)

If this project is useful, you can support development:

[![Donate](https://img.shields.io/badge/Donate-PayPal-00457C.svg?logo=paypal)](https://www.paypal.com/donate/?business=martin%40bchmnn.de&currency_code=EUR)
