# esp-hub-base — SoT and controlled consumers

## SoT

- Path: `esp-hub-base/` (this tree)
- FW version: **1.12.0** (`ProjectConfig.h`)
- Git tip used for consumer pins: see each consumer manifest `source.revision`
- Core: `src/core/`

**Consumer product versions are independent** of this base version. A consumer may pin base 1.12.0 while shipping FW 0.4.9 / 0.3.x / etc.

## Tool

```bash
# From ESP32.esp-hub:
python3 tools/hub_base_vendor_sync.py check --manifest <path/to/hub-base.manifest.json>
python3 tools/hub_base_vendor_sync.py sync --manifest <path> [--dry-run]
```

Classes: **BASE_SYNC** (may sync) · **INTENTIONAL_FORK** · **GENERATED** · **UNKNOWN** (never sync) · **MISSING** (reported for absent BASE_SYNC).

## Controlled consumers

| Consumer | Manifest | Notes |
|----------|----------|-------|
| bt-analyzer | `bt-analyzer/.../hub-base.manifest.json` | Vendor `src/core/`; WG forks; UNKNOWNs protected |
| usb-analyzer | `usb-analyzer/.../hub-base.manifest.json` | Vendor `src/esphub/`; no AppCore/NetworkWifi |
| esp32.wireguard | `esp32.wireguard/.../hub-base.manifest.json` | Full core + intentional WiFi/WebUi forks |
| Classic Stage-A (5 nodes) | `esp-hub-base/consumers/*.manifest.json` | Only `CpuLoad` BASE_SYNC; `HardwareInfo` UNKNOWN @1.10.5 |

Rollout policy: [`docs/update/ROLLOUT_DERIVED.md`](../docs/update/ROLLOUT_DERIVED.md).

## Rules

1. This tree is the **only** SoT for shared core.
2. Never whole-tree `rsync` onto consumers.
3. Do not auto-promote UNKNOWN → BASE_SYNC.
4. Do not overwrite INTENTIONAL_FORK / GENERATED.
