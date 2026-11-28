# README Design System — MPunktBPunkt ESP32 Family

Binding template for GitHub READMEs across the MPunktBPunkt ESP32 project family.
Repos share a recognizable look without becoming identical.

Canonical home: [ESP32.esp-hub](https://github.com/MPunktBPunkt/ESP32.esp-hub) (`README-DESIGN.md`).
Family entry README: [ESP32.esp-hub/README.md](README.md).

---

## 1. Project classes

| Class | Label (README) | Typical projects |
|-------|----------------|------------------|
| **PLATFORM** | `MPunktBPunkt ESP32 · PLATFORM` | `ESP32.esp-hub`, `iobroker.esp-hub`, `esp32.wireguard` |
| **HUB-NODE** | `MPunktBPunkt ESP32 · HUB NODE` | `esp32.network`, `io-control`, `communicator`, `webradio`, `rfmonitor`, `heartrate`, `ftmsprobe`, `MeterMaster` |
| **LAB** | `MPunktBPunkt ESP32 · LAB / VEHICLE` | `hu-probe` |
| **ANALYZER** | `MPunktBPunkt ESP32 · ANALYZER` | `esp32.bt-analyzer`, `esp32.usb-analyzer` |
| **TRANSPORT** | `MPunktBPunkt ESP32 · TRANSPORT` | `esp32.bt-gateway`, `esp32.pidrive` |
| **SPECIALIZED** | `MPunktBPunkt ESP32 · SPECIALIZED` | `esp32.ergo` |

Partner (not ESP firmware): `pidrive` — reference only, do not apply this template as if it were an ESP repo.

Foreign / audit-only entries in `technology-audit` are **not** family projects.

---

## 2. Header

```markdown
# project-name

**One-line technical description.**

![Version](https://img.shields.io/badge/version-X.Y.Z-blue)
[![Build](https://github.com/MPunktBPunkt/…/actions/workflows/….yml/badge.svg)](…)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

> Short blockquote: what it is, hub/base link if applicable.

`MPunktBPunkt ESP32 · HUB NODE`
```

Rules:

- Title = repository / firmware name.
- Bold one-liner immediately under the title (optional if the blockquote already carries it).
- Badges only for facts that exist (version, real CI workflow, real license).
- **No invented Build badges.**
- Donate badge does **not** belong in the header (see License & Support).
- Class line is plain text / code span — technical, not marketing.

Language: keep the repo’s existing language (DE or EN). Section titles may follow the structure below in either language.

---

## 3. Badge rules

| Badge | When |
|-------|------|
| Version | Always, matching `FW_VERSION` / `package.json` / stated release |
| License | Always when `LICENSE` exists; match file (GPL-3 / MIT / …) |
| Build | Only if `.github/workflows/` has a real workflow |
| Gate / status | Analyzer/lab only, when gates are documented |
| Donate | Only under **License & Support**, never as a required header badge |

---

## 4. Standard section order

Use only relevant sections. Do not invent empty ones.

1. Header (title, description, badges, class)
2. **Overview** / Überblick
3. **Highlights** / Features
4. **Architecture** / Architektur — early; ASCII or Mermaid from known facts only
5. **Hardware** — only when board/wiring matters for *this* project
6. **Quick Start** / Quickstart
7. **Web Interface** / Web-UI
8. **Configuration** / Konfiguration
9. **API / Protocol** — only if the project exposes one
10. **Integration** — hub, OTA, partner systems
11. **Validation / Status** — lab/analyzer/forensics; validated / observed / experimental / not supported / unknown
12. **Technical Evidence** — link to `technology-audit` when a project folder exists
13. **Documentation** — links into `docs/`
14. **Releases**
15. **License & Support**

Hard-boundary tables (“what it is / is not”) stay near Overview or Validation. Never delete them.

---

## 5. Architecture

Show how the project sits in the system. Examples:

Hub node:

```text
ESP32 Node
    │ WiFi · Heartbeat / OTA
    ▼
iobroker.esp-hub :8093
    │
    ▼
ioBroker states
```

Lab / analyzer:

```text
ESP32
   ├── USB / BLE / Classic BT
   └── WiFi
          │
          ▼
      Collector / Lab UI
          │
          ▼
   Evidence / Analysis
```

Do not draw links that are not real.

---

## 6. Hardware & images

- Reference board photos live primarily in **ESP32.esp-hub** and **iobroker.esp-hub**.
- Do **not** copy the same D1/S3/NodeMCU gallery into every node README.
- Project-specific hardware (OLED MeterMaster, USB OTG lab, HU probe) stays in that repo.
- Prefer Web-UI screenshots for UI-centric nodes (network, webradio, rfmonitor, io-control).

Screenshots:

```text
docs/screenshots/
  overview.png
  status.png
  …
```

Semantic names only. No secrets (WiFi PSK, WG keys, tokens, unintended personal IPs). Mask if needed.

Screenshot automation: reuse existing OTA/hub/flash tooling. If not automatable, document a manual step — do not force new infrastructure in this doc-only pass.

---

## 7. Web-UI & OTA

If the firmware hosts a UI: mention URL pattern (`http://<ESP-IP>/`, mDNS if any) and SSE/tabs briefly.

OTA: point to [iobroker.esp-hub](https://github.com/MPunktBPunkt/iobroker.esp-hub) when the node uses hub OTA. Lab projects may additionally document local flash scripts.

---

## 8. Integration

Typical HUB-NODE block:

- Base: `esp-hub-base` version (from this platform repo)
- Hub: `iobroker.esp-hub`
- Heartbeat / `ios` / OTA as applicable

TRANSPORT / LAB: name partner systems (`pidrive`, collectors) without claiming ESP status for them.

---

## 9. Technical Evidence

Only when `technology-audit/projects/<slug>` (or an equivalent documented path) exists:

```markdown
## Technical Evidence

Investigation, validation and evidence:
[MPunktBPunkt/technology-audit — &lt;slug&gt;](https://github.com/MPunktBPunkt/technology-audit/tree/main/projects/<slug>).

The audit holds facts, lab evidence, limits, procedures and open questions.
FACT / INFERENCE / HYPOTHESIS stay in the audit — not copied wholesale into the README.
```

---

## 10. Validation / Status

For ANALYZER / LAB / forensic nodes: short status with clear labels.

| Label | Meaning |
|-------|---------|
| validated | Reproduced, evidence on record |
| observed | Seen in lab, not fully gated |
| experimental | Work in progress |
| not supported / not claimed | Explicit non-goal |
| unknown | Not yet investigated |

Preserve existing “Nicht claimed” / boundary text.

---

## 11. Releases

Prefer GitHub Releases over long README changelogs:

```markdown
## Releases

Version history: [GitHub Releases](https://github.com/MPunktBPunkt/&lt;repo&gt;/releases).

Current version: **X.Y.Z**
```

At most a few bullet highlights for the current line — full history stays in git / Releases / optional `CHANGELOG.md`.

---

## 12. License & Support

```markdown
## License & Support

GNU General Public License v3.0 © MPunktBPunkt — see [LICENSE](LICENSE)

If this project is useful, you can support development:

[![Donate](https://img.shields.io/badge/Donate-PayPal-00457C.svg?logo=paypal)](https://www.paypal.com/donate/?business=martin%40bchmnn.de&currency_code=EUR)
```

Rules:

- Prefer GPL-3.0 for own ESP applications; **never** convert an existing MIT (or other) `LICENSE` without an explicit license change.
- Do not invent a LICENSE file content that contradicts the repo.
- **Never change a working PayPal URL.** Reuse the family URL above when adding Donate where missing and the same link is already used elsewhere.
- Third-party library licenses stay with those components.

---

## 13. Family overview (platform README)

`ESP32.esp-hub` maintains the living family table with versions taken from each repo (not stale copies).

```text
Platform
├── ESP32.esp-hub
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

---

## 14. Quality bar

- Technically precise, compact, scannable
- No marketing fluff, no emoji spam, no invented architecture
- Preserve all technical facts when migrating
- Documentation-only changes: no firmware / API / security behavior changes

---

## 15. New project checklist

1. Pick a class and class line  
2. Header + badges (real only)  
3. Overview + architecture  
4. Relevant body sections  
5. Releases + License & Support (+ Donate if using family PayPal)  
6. Link audit slug if applicable  
7. Add row to `ESP32.esp-hub` family table  
8. Screenshots only if real and secret-free  
