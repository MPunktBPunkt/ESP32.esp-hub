# Phase 2 — README Quality Audit: Analysebericht

Stand: 2026-11-28 · Normative Quelle: [`../README-DESIGN.md`](../README-DESIGN.md) · Phase-1-Matrix: [`README-MIGRATION-PLAN.md`](README-MIGRATION-PLAN.md)

> **HISTORICAL.** Design notes from before the audit generator matured.  
> Live reports: `docs/readme-audit/` (generated). System map: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md).  
> Do not dual-maintain findings here.

> Dieser Bericht beschreibt die Bestandsaufnahme **vor** dem Audit-Tool.
> Laufende Ergebnisse kommen aus dem Generator unter `docs/readme-audit/` (nicht manuell pflegen).

---

## 1. Scope (17 Repositories)

| # | Repository | Class (DESIGN) | Local path |
|---|------------|----------------|------------|
| 1 | ESP32.esp-hub | PLATFORM | `esphub/ESP32.esp-hub` |
| 2 | iobroker.esp-hub | PLATFORM | `esphub/iobroker.esp-hub` |
| 3 | esp32.wireguard | PLATFORM | `esphub/esp32.wireguard` |
| 4 | esp32.network | HUB-NODE | `esphub/nodes/esp32.network` |
| 5 | esp32.io-control | HUB-NODE | `esphub/nodes/esp32.io-control` |
| 6 | esp32.communicator | HUB-NODE | `esphub/nodes/esp32.communicator` |
| 7 | esp32.webradio | HUB-NODE | `esphub/nodes/esp32.webradio` |
| 8 | esp32.rfmonitor | HUB-NODE | `esphub/nodes/esp32.rfmonitor` |
| 9 | esp32.heartrate | HUB-NODE | `esphub/nodes/esp32.heartrate` |
| 10 | esp32.ftmsprobe | HUB-NODE | `esphub/nodes/esp32.ftmsprobe` |
| 11 | esp32.MeterMaster | HUB-NODE | `esphub/nodes/esp32.MeterMaster` |
| 12 | hu-probe | LAB | `projects/hu-probe` |
| 13 | esp32.bt-analyzer | ANALYZER | `projects/bt-analyzer` |
| 14 | esp32.usb-analyzer | ANALYZER | `projects/usb-analyzer` |
| 15 | esp32.bt-gateway | TRANSPORT | `esphub/esp32.bt-gateway` |
| 16 | esp32.pidrive | TRANSPORT | `esphub/esp32.pidrive` |
| 17 | esp32.ergo | SPECIALIZED | `esphub/esp32.ergo` |

Partner `pidrive` ist bewusst **außerhalb** des Audits (kein ESP-Firmware-Repo).

---

## 2. Vorhandenes Tooling (keine neue Stack-Einführung)

| Beobachtung | Konsequenz |
|-------------|------------|
| Kein bestehendes README-/Link-Audit-Skript in der Familie | Neues **isoliertes** Tool nötig |
| Python 3 ist überall verfügbar (`pack_ui.py`, Lab-Tools, Collectors) | **Python 3 + stdlib only** |
| Hub hat **keine** GitHub Actions | Audit zuerst lokal / optional später eine Action nur im Hub |
| Nodes/Lab haben vereinzelt `build.yml` / Firmware-CI | **Nicht** in 17 Repos kopieren |
| Kein PowerShell-zentriertes Doc-Tooling | Bash/Python reicht |
| `technology-audit` lokal unter `projects/technology-audit` | Offline-Slug-Check möglich |

---

## 3. Phase-2A Snapshot (manuell, vor Generator)

Gemeinsam nach Phase 1:

- README.md vorhanden (17/17)
- H1 + Klassenzeile `MPunktBPunkt ESP32 · …` (17/17)
- `## Releases` (17/17)
- Family-Donate-URL einheitlich (wo Donate vorhanden)
- Keine toten lokalen Bildpfade in den Stichproben
- Technical-Evidence / technology-audit-Verweis vorhanden; Audit-Slugs existieren lokal

Bekannte **Special Cases / REVIEW** (keine Auto-Fixes):

| Repo | Thema | Klassifikation |
|------|-------|----------------|
| hu-probe | keine `LICENSE`-Datei | REVIEW / MISSING LICENSE |
| esp32.ftmsprobe | keine `LICENSE`-Datei | REVIEW / MISSING LICENSE |
| esp32.heartrate, esp32.ergo | Abschnitt `## Lizenz & Support` (DE) statt EN | OK (DESIGN: Sprache DE/EN) |
| esp32.bt-gateway | noch keine FW-Version / kein Version-Badge | N/A / planning |
| esp32.pidrive | Version in Releases, Badge optional | WARN wenn Badge fehlt |
| MeterMaster, bt/usb-analyzer | MIT LICENSE | OK (nicht auf GPL umbiegen) |

---

## 4. Regeln aus README-DESIGN (Phase 2B)

### REQUIRED (jedes Family-Repo)

| ID | Regel |
|----|-------|
| R-README | `README.md` existiert |
| R-H1 | Genau eine führende H1 |
| R-CLASS | Klassenzeile `MPunktBPunkt ESP32 · <LABEL>` |
| R-DESC | Kurzbeschreibung (Bold und/oder Blockquote nahe Header) |
| R-RELEASES | Abschnitt Releases (EN) |
| R-LICENSE-SEC | Abschnitt License & Support **oder** Lizenz & Support |
| R-NO-HEADER-DONATE | Donate-Badge nicht im Header (erste ~12 Zeilen) |

### RECOMMENDED

| ID | Regel |
|----|-------|
| C-VERSION-BADGE | Version-Badge, wenn eine kanonische Version existiert |
| C-OVERVIEW | Overview / Überblick |
| C-ARCHITECTURE | Architecture early (ASCII/Mermaid), wenn sinnvoll |
| C-DONATE | Family-Donate-URL unter License & Support, wenn Projekt Donate nutzt |

### CONDITIONAL

| ID | Wann |
|----|------|
| C-LICENSE-FILE | LICENSE vorhanden → Badge/Text müssen konsistent sein; fehlt Datei → REVIEW, nicht erfinden |
| C-TECH-EVIDENCE | Wenn `technology-audit/projects/<slug>` existiert → Link/Abschnitt erwartet |
| C-BUILD-BADGE | Nur wenn `.github/workflows/` existiert |
| C-HARDWARE | Wenn README Bilder/Hardware-Abschnitte referenziert → Pfade müssen existieren |
| C-WEB-UI | Wenn Projekt Web-UI hat (Katalog) → Erwähnung empfohlen, kein FAIL |
| C-VALIDATION | ANALYZER / LAB → Status/Boundaries empfohlen |
| C-ASSETS | Alle lokalen Bildpfade in README müssen existieren |

### Explizit Nicht-Ziele des Audits

- Keine FACT/INFERENCE-Replikation in READMEs
- Keine Netzwerk-Hammer gegen GitHub (Rate Limits)
- Keine Screenshot-/OTA-Automation (Phase 3)
- Keine Firmware-/API-Änderungen

---

## 5. Empfohlene Tool-Lage

```text
ESP32.esp-hub/
├── README-DESIGN.md                 # normativ
├── tools/readme_audit/
│   ├── README.md                    # Ausführung
│   ├── audit.py                     # Generator (stdlib)
│   └── catalog.json                 # 17 Repos + Special Cases
└── docs/
    ├── README-MIGRATION-PLAN.md     # Phase 1
    ├── README-QUALITY-AUDIT-ANALYSIS.md  # dieser Bericht
    └── readme-audit/                # generiert
        ├── REPORT.md
        └── readme-audit.json
```

CI: zunächst **Possible** — eine optionale Workflow-Skizze nur im Hub; keine Pflicht in 17 Repos.

---

## 6. Nächster Schritt

Implementierung des Generators gemäß diesem Bericht, einmaliger Lauf, Report committen, Push nur von ESP32.esp-hub (Tooling + Reports). README-Fixes nur bei eindeutigen DESIGN-Verstößen — erwartbar: keine kosmetische Remigration.

**Phase 3A/3B (Screenshots):** Analyse und Pilot-Empfehlung in [`README-SCREENSHOT-PHASE3-ANALYSIS.md`](README-SCREENSHOT-PHASE3-ANALYSIS.md). Noch kein Capture/Flash in diesem Schritt.
