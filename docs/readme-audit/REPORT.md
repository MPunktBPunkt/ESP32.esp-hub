# ESP32 README Quality Audit

Generated: `2026-11-28T11:57:10Z`

Repositories: **17**

Normative design: `README-DESIGN.md` · Catalog: `tools/readme_audit/catalog.json`

## Summary

```
ESP32 README Quality Audit
==========================

Repositories: 17

README structure (finding counts)
    PASS     125
    WARN     11

Links / assets
    PASS     17

License
    PASS     47
    REVIEW   2

Donate
    PASS     17

Technology Audit
    PASS     17

Version
    PASS     30
    WARN     1
    REVIEW   1
    N/A      1

Potential secrets
    PASS     17

Overall (per repository)
    PASS               6
    PASS WITH REVIEW   11
    FAIL               0

Overall family: PASS WITH REVIEW
```

## Per repository

| Repository | Class | Overall | WARN/REVIEW | FAIL |
|------------|-------|---------|-------------|------|
| ESP32.esp-hub | PLATFORM | PASS | 0 | 0 |
| iobroker.esp-hub | PLATFORM | PASS WITH REVIEW | 2 | 0 |
| esp32.wireguard | PLATFORM | PASS WITH REVIEW | 1 | 0 |
| esp32.network | HUB-NODE | PASS | 0 | 0 |
| esp32.io-control | HUB-NODE | PASS WITH REVIEW | 1 | 0 |
| esp32.communicator | HUB-NODE | PASS | 0 | 0 |
| esp32.webradio | HUB-NODE | PASS | 0 | 0 |
| esp32.rfmonitor | HUB-NODE | PASS WITH REVIEW | 1 | 0 |
| esp32.heartrate | HUB-NODE | PASS | 0 | 0 |
| esp32.ftmsprobe | HUB-NODE | PASS WITH REVIEW | 2 | 0 |
| esp32.MeterMaster | HUB-NODE | PASS WITH REVIEW | 1 | 0 |
| hu-probe | LAB | PASS WITH REVIEW | 4 | 0 |
| esp32.bt-analyzer | ANALYZER | PASS WITH REVIEW | 1 | 0 |
| esp32.usb-analyzer | ANALYZER | PASS WITH REVIEW | 2 | 0 |
| esp32.bt-gateway | TRANSPORT | PASS WITH REVIEW | 2 | 0 |
| esp32.pidrive | TRANSPORT | PASS WITH REVIEW | 4 | 0 |
| esp32.ergo | SPECIALIZED | PASS | 0 | 0 |

## Findings requiring attention

### iobroker.esp-hub

- **WARN** `overview` — Overview/Überblick heading not found (recommended)
- **WARN** `build_badge` — Workflows exist but no Build badge (optional)

### esp32.wireguard

- **WARN** `overview` — Overview/Überblick heading not found (recommended)

### esp32.io-control

- **WARN** `screenshots` — WebUI project: screenshot recommended (DESIGN) but README embeds none yet

### esp32.rfmonitor

Special cases: `hard_boundaries`

- **WARN** `screenshots` — WebUI project: screenshot recommended (DESIGN) but README embeds none yet

### esp32.ftmsprobe

Special cases: `missing_license_file`

- **WARN** `overview` — Overview/Überblick heading not found (recommended)
- **REVIEW** `license_file` — MISSING LICENSE — known special case; do not invent GPL/MIT

### esp32.MeterMaster

Special cases: `mit_license`

- **WARN** `screenshots` — WebUI project: screenshot recommended (DESIGN) but README embeds none yet

### hu-probe

Special cases: `missing_license_file, hard_boundaries, lab_validation`

- **WARN** `description` — No bold one-liner or blockquote near header
- **WARN** `overview` — Overview/Überblick heading not found (recommended)
- **REVIEW** `license_file` — MISSING LICENSE — known special case; do not invent GPL/MIT
- **WARN** `build_badge` — Workflows exist but no Build badge (optional)

### esp32.bt-analyzer

Special cases: `mit_license, hard_boundaries, lab_validation`

- **WARN** `overview` — Overview/Überblick heading not found (recommended)

### esp32.usb-analyzer

Special cases: `mit_license, hard_boundaries, lab_validation`

- **WARN** `overview` — Overview/Überblick heading not found (recommended)
- **WARN** `screenshots` — WebUI project: screenshot recommended (DESIGN) but README embeds none yet

### esp32.bt-gateway

Special cases: `planning_no_firmware`

- **WARN** `description` — No bold one-liner or blockquote near header
- **WARN** `overview` — Overview/Überblick heading not found (recommended)

### esp32.pidrive

- **WARN** `description` — No bold one-liner or blockquote near header
- **WARN** `overview` — Overview/Überblick heading not found (recommended)
- **WARN** `version_badge` — Version badge missing
- **REVIEW** `version_consistency` — Code version 0.4.61-dev but no badge

## How to regenerate

```bash
python3 tools/readme_audit/audit.py
# optional remote checks:
python3 tools/readme_audit/audit.py --check-remote
```
