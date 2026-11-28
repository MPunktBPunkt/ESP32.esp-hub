# README Migration Plan (Phase 1 Audit → Phase 2)

Stand: 2026-11-28 · Design: [`../README-DESIGN.md`](../README-DESIGN.md)

> **HISTORICAL / migration record.** Do not treat this matrix as the live family catalog.  
> Live SoT: [`../README-DESIGN.md`](../README-DESIGN.md) · [`../tools/readme_audit/catalog.json`](../tools/readme_audit/catalog.json) · System audit: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md).

## Matrix

| Project | Class | Version | Web-UI | OTA/Hub | CI | LICENSE | Donate (pre) | Screenshots / HW | Audit slug |
|---------|-------|---------|--------|---------|-----|---------|--------------|------------------|------------|
| ESP32.esp-hub | PLATFORM | 1.12.0 | yes | yes | — | GPL-3 | yes (header) | docs/hardware/* | esp32-esp-hub |
| iobroker.esp-hub | PLATFORM | 0.5.15 | yes :8093 | yes | yes | GPL-3 | yes | docs/hardware/* | iobroker-esp-hub |
| esp32.wireguard | PLATFORM | 0.4.9 | yes | yes | — | GPL-3 | no | — | esp32-wireguard |
| esp32.network | HUB-NODE | 1.7.0 | yes | yes | — | GPL-3 | yes | — | esp32-network |
| esp32.io-control | HUB-NODE | 1.7.0 | yes | yes | — | GPL-3 | yes | — | esp32-io-control |
| esp32.communicator | HUB-NODE | 1.9.0 | yes | yes | — | GPL-3 | yes | — | esp32-communicator |
| esp32.webradio | HUB-NODE | 2.5.0 | yes | yes | — | GPL-3 | yes | — | esp32-webradio |
| esp32.rfmonitor | HUB-NODE | 1.10.5 | yes | yes | yes | GPL-3 | yes | evidence docs | esp32-rfmonitor |
| esp32.heartrate | HUB-NODE | 0.3.3 | yes | yes | yes | GPL-3 | yes | — | esp32-heartrate |
| esp32.ftmsprobe | HUB-NODE | 0.1.5 | yes | yes | — | **missing file** | no | lab reports | esp32-ftmsprobe |
| esp32.MeterMaster | HUB-NODE | 0.5.0 | yes | yes | — | MIT | yes | docs/screenshots + OLED HW | esp32-metermaster |
| hu-probe | LAB | 0.3.41 (wg 0.3.42) | on-device + collector | hub OTA | yes | **missing file** | no | — | hu-probe |
| esp32.bt-analyzer | ANALYZER | 0.3.20 | lab :8081 | yes | — | MIT | no | — | esp32-bt-analyzer |
| esp32.usb-analyzer | ANALYZER | 0.0.52 | lab :8080 | yes | — | MIT | no | — | esp32-usb-analyzer |
| esp32.bt-gateway | TRANSPORT | planning | — | planned | — | present | no | — | esp32-bt-gateway |
| esp32.pidrive | TRANSPORT | 0.4.61-dev | — | yes | — | present | no | — | esp32-pidrive |
| esp32.ergo | SPECIALIZED | 0.3.26-dev | yes | yes | yes | GPL-3 | yes | docs/ergometer/screenshots | esp32-ergo |

Partner: `pidrive` — referenced only, not migrated as ESP firmware.

## Findings

1. No prior shared `README-DESIGN.md` — created in this pass.
2. Hub family table versions were stale (e.g. iobroker 0.5.8, network 1.6.6, missing lab/specialized rows).
3. Donate URL in use: `https://www.paypal.com/donate/?business=martin%40bchmnn.de&currency_code=EUR` — keep exact.
4. Screenshot automation: MeterMaster + ergo already have real screenshots. Others: defer — reuse hub OTA later; do not invent images. Phase 3A/3B inventory + pilots: [`README-SCREENSHOT-PHASE3-ANALYSIS.md`](README-SCREENSHOT-PHASE3-ANALYSIS.md).
5. `ftmsprobe` / `hu-probe`: no LICENSE file — do not invent; note only. License badges omitted or left unset until a file exists.
6. Hard boundaries (rfmonitor, analyzers, hu-probe, heartrate) must be preserved.

## Migration actions (Phase 2)

- Add class line; move Donate to License & Support; add Releases pointer.
- Refresh ESP32.esp-hub family overview.
- Normalize headers/badges; update stale version badges (iobroker 0.5.15, ergo 0.3.26-dev).
- Add Technical Evidence links where audit slugs exist (without inventing claims).
- No firmware changes; no fake screenshots.
