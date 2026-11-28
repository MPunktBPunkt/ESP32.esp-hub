# WebUI screenshot capture (Phase 3)

Minimal [Playwright](https://playwright.dev/) helper to capture **real, running** ESP-Hub family WebUIs.

## Setup (local, not committed)

```bash
cd tools/screenshots
npm install
npx playwright install chromium
```

`node_modules/` and browser binaries are gitignored.

## Capture

```bash
node capture.mjs \
  --url http://192.168.178.113:8093/ \
  --output ../../iobroker.esp-hub/docs/screenshots/dashboard.png \
  --wait-selector '#device-grid' \
  --viewport 1440x900
```

## Rules

- No firmware flash / OTA / config changes from this tool.
- Do not commit secrets, cookies, traces, or browser caches.
- Visual security review before committing PNGs (keys, passwords, tokens).
- README embedding is a separate step (Phase 3I).
