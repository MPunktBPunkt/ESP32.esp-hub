# PHASE 3G–M RESULT

Stand: 2026-11-28 · Prior: [`README-SCREENSHOT-PHASE3CF-RESULT.md`](README-SCREENSHOT-PHASE3CF-RESULT.md) · Runner: [`../tools/screenshots/`](../tools/screenshots/)

> **HISTORICAL** Phase-3G–M stabilize/README/audit record. Operative tooling: `tools/screenshots/` + `tools/readme_audit/`.  
> System map: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md).

---

## Runner

| Item | Value |
|------|-------|
| Path | `ESP32.esp-hub/tools/screenshots/capture.mjs` |
| Browser | Chromium via Playwright **1.65.1** (local `npm install`, not committed) |
| CLI | `--url` `--output` `--ready-selector` / `--wait-selector` `--timeout` `--viewport` / `--width` `--height` `--wait-ms` `--project` `--shot` |
| Project configs | `tools/screenshots/projects/*.json` (no secrets) |

## Ready strategy

```text
navigate (waitUntil: load)     ← page loaded
        ↓
wait for ready-selector        ← application ready
        ↓
optional settle (--wait-ms)
        ↓
screenshot
```

**Never `networkidle`** — SSE/WS/polling UIs (e.g. bt-analyzer `:8081`) never idle.

## Successful captures

| Project | Asset | Endpoint | Ready |
|---------|-------|----------|-------|
| iobroker.esp-hub | `docs/screenshots/dashboard.png` | `http://192.168.178.113:8093/` | `#device-grid` |
| esp32.bt-analyzer | `docs/screenshots/lab-dashboard.png` | `http://192.168.178.187:8081/` | `#panel-overview` |
| esp32.bt-analyzer | `docs/screenshots/device-dashboard.png` | `http://192.168.178.88/` | `body` |

Manifests: `docs/screenshots/manifest.json` in each project repo.

## README integrations

| Project | Section | Status |
|---------|---------|--------|
| iobroker.esp-hub | `## Web Interface` + dashboard image | **done** |
| esp32.bt-analyzer | `## Web Interface` with Lab + Device subsections | **done** |
| esp32.webradio | — | **BLOCKED** (no live target) |

## Reproducibility

| Check | Result |
|-------|--------|
| Re-run via `--project` configs (2026-11-28) | **PASS** |
| Same UI region / intended state | **PASS** (dynamic counters/uptime differ — expected) |
| Pixel-identical SHA | **not required** |

Reproduction:

```bash
cd ESP32.esp-hub/tools/screenshots
npm install && npx playwright install chromium
node capture.mjs --project iobroker-esp-hub
node capture.mjs --project bt-analyzer --shot lab-dashboard
node capture.mjs --project bt-analyzer --shot device-dashboard
```

## Security review

**PASS** — rechecked after README embed; no passwords, tokens, WG private keys, or cookies in assets.

## README audit integration

| Item | Result |
|------|--------|
| New check `screenshots` | **PASS** (catalog `screenshot_expectation`) |
| Missing referenced asset | **FAIL** |
| Recommended WebUI without embed | **WARN** (not FAIL) |
| Blocked / not useful / optional without embed | **N/A** |
| Audit re-run (17 repos) | **PASS WITH REVIEW** (no new FAIL from screenshots) |

## Additional Group-A candidates (no capture this phase)

| Project | Screenshot class |
|---------|------------------|
| esp32.io-control | RECOMMENDED |
| esp32.rfmonitor | RECOMMENDED |
| esp32.MeterMaster | RECOMMENDED (assets exist; README embed optional follow-up) |
| esp32.ergo | RECOMMENDED (already embedded ergometer shots) |
| esp32.usb-analyzer | RECOMMENDED |
| esp32.webradio | **BLOCKED** until deterministic device |
| esp32.network | OPTIONAL (high secret risk in settings UI) |
| ESP32.esp-hub | OPTIONAL (device must be dedicated) |

## Success criterion

Real WebUIs can be captured reproducibly, stored as repo assets, embedded where useful, and checked by the README quality audit — **without** requiring screenshots for all 17 repositories.
