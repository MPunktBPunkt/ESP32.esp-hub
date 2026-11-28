# WebUI screenshot capture (Phase 3)

Minimal [Playwright](https://playwright.dev/) helper for **real, running** ESP-Hub family WebUIs.

## Ready-state model

```text
navigate (waitUntil: load)     ← page loaded
        ↓
wait for --ready-selector      ← application ready (real UI element)
        ↓
optional --wait-ms settle
        ↓
screenshot
```

**Do not use `networkidle`.** Lab UIs with SSE / WebSockets / polling never go idle (seen on bt-analyzer `:8081`).

If a project has no stable selector: use load-only (`readyStrategy: load`) — do **not** change firmware to add screenshot hooks.

## Setup (local, not committed)

```bash
cd tools/screenshots
npm install
npx playwright install chromium
```

`node_modules/` and browser binaries are gitignored.

## Capture

```bash
# via project config
node capture.mjs --project iobroker-esp-hub
node capture.mjs --project bt-analyzer --shot lab-dashboard
node capture.mjs --project bt-analyzer --shot device-dashboard

# ad-hoc
node capture.mjs \
  --url http://192.168.178.113:8093/ \
  --output ../../../iobroker.esp-hub/docs/screenshots/dashboard.png \
  --ready-selector '#device-grid' \
  --viewport 1440x900
```

Project configs: [`projects/`](projects/) — no secrets.

## Rules

- No firmware flash / OTA / config changes from this tool.
- Visual security review before committing PNGs.
- README embedding is separate (Phase 3I).
- Screenshots are documentation, not mandatory for every repo.
