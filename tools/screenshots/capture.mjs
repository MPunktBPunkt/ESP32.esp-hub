#!/usr/bin/env node
/**
 * Minimal WebUI screenshot capture for the ESP32 family.
 *
 * Usage:
 *   node capture.mjs --url http://host:port/ --output /path/to/out.png
 *   node capture.mjs --url ... --output ... --wait-selector '#device-grid' --viewport 1440x900
 *
 * Does not flash firmware, change config, or store credentials.
 */
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

function usage(code = 1) {
  console.error(`Usage: node capture.mjs --url <URL> --output <PNG>
Options:
  --viewport WxH     default 1440x900
  --timeout MS       navigation/selector timeout (default 20000)
  --wait-selector S  CSS selector that must be visible before shot
  --wait-ms N        extra settle delay after load (default 800)
  --full-page        capture full scrollable page (default: viewport)`);
  process.exit(code);
}

function parseArgs(argv) {
  const out = {
    url: null,
    output: null,
    viewport: { width: 1440, height: 900 },
    timeout: 20000,
    waitSelector: null,
    waitMs: 800,
    fullPage: false,
  };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    const next = () => {
      const v = argv[++i];
      if (v == null) usage();
      return v;
    };
    if (a === '--url') out.url = next();
    else if (a === '--output') out.output = next();
    else if (a === '--viewport') {
      const m = String(next()).match(/^(\d+)x(\d+)$/i);
      if (!m) usage();
      out.viewport = { width: +m[1], height: +m[2] };
    } else if (a === '--timeout') out.timeout = +next();
    else if (a === '--wait-selector') out.waitSelector = next();
    else if (a === '--wait-ms') out.waitMs = +next();
    else if (a === '--full-page') out.fullPage = true;
    else if (a === '-h' || a === '--help') usage(0);
    else usage();
  }
  if (!out.url || !out.output) usage();
  return out;
}

async function main() {
  const opts = parseArgs(process.argv);
  const absOut = path.resolve(opts.output);
  fs.mkdirSync(path.dirname(absOut), { recursive: true });

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: opts.viewport,
    deviceScaleFactor: 1,
  });
  const page = await context.newPage();
  page.setDefaultTimeout(opts.timeout);

  // Prefer 'load' over 'networkidle' — SSE/EventSource UIs never go idle.
  const resp = await page.goto(opts.url, { waitUntil: 'load' });
  if (!resp || !resp.ok()) {
    throw new Error(`HTTP ${resp ? resp.status() : 'none'} for ${opts.url}`);
  }
  if (opts.waitSelector) {
    await page.waitForSelector(opts.waitSelector, { state: 'visible' });
  }
  if (opts.waitMs > 0) {
    await new Promise((r) => setTimeout(r, opts.waitMs));
  }

  await page.screenshot({
    path: absOut,
    fullPage: opts.fullPage,
    type: 'png',
  });

  const title = await page.title();
  const st = fs.statSync(absOut);
  console.log(
    JSON.stringify(
      {
        ok: true,
        url: opts.url,
        output: absOut,
        bytes: st.size,
        title,
        viewport: opts.viewport,
        httpStatus: resp.status(),
      },
      null,
      2,
    ),
  );

  await browser.close();
}

main().catch((err) => {
  console.error(String(err && err.stack ? err.stack : err));
  process.exit(1);
});
