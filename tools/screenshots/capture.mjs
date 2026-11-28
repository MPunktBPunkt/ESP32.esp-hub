#!/usr/bin/env node
/**
 * Minimal WebUI screenshot capture for the ESP32 family.
 *
 * Ready-state model:
 *   navigate (page load)  ≠  application ready
 *   → waitUntil: 'load' (never networkidle — SSE/WS UIs never idle)
 *   → optional --ready-selector (real UI element must be visible)
 *   → optional short settle delay
 *   → screenshot
 *
 * Usage:
 *   node capture.mjs --url http://host:port/ --output out.png --ready-selector '#device-grid'
 *   node capture.mjs --project iobroker-esp-hub
 *   node capture.mjs --project bt-analyzer --shot lab-dashboard
 *
 * Does not flash firmware, change config, or store credentials.
 */
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PROJECTS_DIR = path.join(__dirname, 'projects');
/** esphub/ (sibling of ESP32.esp-hub) */
const FAMILY_ROOT = path.resolve(__dirname, '../../..');
/** projects/ (hu-probe, bt-analyzer, …) */
const PROJECTS_ROOT = path.resolve(__dirname, '../../../../');

function resolveRepoRoot(spec) {
  if (!spec) return FAMILY_ROOT;
  if (spec.startsWith('projects:')) return path.join(PROJECTS_ROOT, spec.slice('projects:'.length));
  if (spec.startsWith('family:')) return path.join(FAMILY_ROOT, spec.slice('family:'.length));
  return path.resolve(FAMILY_ROOT, spec);
}

function usage(code = 1) {
  console.error(`Usage:
  node capture.mjs --url <URL> --output <PNG> [options]
  node capture.mjs --project <id> [--shot <name>] [options]

Options:
  --ready-selector S   CSS selector that must be visible (application ready)
  --wait-selector S    alias for --ready-selector
  --timeout MS         navigation/selector timeout (default 20000)
  --wait-ms N          settle delay after ready (default 800)
  --viewport WxH       default 1440x900
  --width N --height N alternative to --viewport
  --full-page          capture full scrollable page
  --project ID         load tools/screenshots/projects/<id>.json
  --shot NAME          shot id within project config (default: first / "default")`);
  process.exit(code);
}

function parseArgs(argv) {
  const out = {
    url: null,
    output: null,
    viewport: { width: 1440, height: 900 },
    timeout: 20000,
    readySelector: null,
    waitMs: 800,
    fullPage: false,
    project: null,
    shot: null,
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
    else if (a === '--ready-selector' || a === '--wait-selector') out.readySelector = next();
    else if (a === '--timeout') out.timeout = +next();
    else if (a === '--wait-ms') out.waitMs = +next();
    else if (a === '--width') out.viewport.width = +next();
    else if (a === '--height') out.viewport.height = +next();
    else if (a === '--viewport') {
      const m = String(next()).match(/^(\d+)x(\d+)$/i);
      if (!m) usage();
      out.viewport = { width: +m[1], height: +m[2] };
    } else if (a === '--full-page') out.fullPage = true;
    else if (a === '--project') out.project = next();
    else if (a === '--shot') out.shot = next();
    else if (a === '-h' || a === '--help') usage(0);
    else usage();
  }
  return out;
}

function loadProject(projectId, shotName) {
  const cfgPath = path.join(PROJECTS_DIR, `${projectId}.json`);
  if (!fs.existsSync(cfgPath)) {
    throw new Error(`Project config not found: ${cfgPath}`);
  }
  const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  const shots = cfg.shots || [];
  if (!shots.length) throw new Error(`No shots in ${cfgPath}`);
  let shot = shots[0];
  if (shotName) {
    shot = shots.find((s) => s.name === shotName || s.id === shotName);
    if (!shot) throw new Error(`Shot '${shotName}' not in ${cfgPath}`);
  } else if (shots.length > 1) {
    const def = shots.find((s) => s.default) || shots[0];
    shot = def;
  }
  const repoRoot = resolveRepoRoot(cfg.repoRoot || cfg.repoRelative || 'family:.');
  return {
    project: cfg.project || projectId,
    url: shot.url,
    output: path.resolve(repoRoot, shot.output),
    readySelector: shot.readySelector || null,
    readyStrategy: shot.readyStrategy || (shot.readySelector ? 'load+selector' : 'load'),
    waitMs: shot.waitMs != null ? shot.waitMs : 800,
    viewport: shot.viewport || cfg.viewport || { width: 1440, height: 900 },
    purpose: shot.purpose || '',
    source: shot.source || cfg.source || '',
  };
}

async function capture(opts) {
  const absOut = path.resolve(opts.output);
  fs.mkdirSync(path.dirname(absOut), { recursive: true });

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: opts.viewport,
    deviceScaleFactor: 1,
  });
  const page = await context.newPage();
  page.setDefaultTimeout(opts.timeout);

  // Page loaded — never networkidle (SSE/WS/polling never goes idle).
  const resp = await page.goto(opts.url, { waitUntil: 'load' });
  if (!resp || !resp.ok()) {
    await browser.close();
    throw new Error(`HTTP ${resp ? resp.status() : 'none'} for ${opts.url}`);
  }

  // Application ready
  if (opts.readySelector) {
    await page.waitForSelector(opts.readySelector, { state: 'visible' });
  }
  if (opts.waitMs > 0) {
    await new Promise((r) => setTimeout(r, opts.waitMs));
  }

  await page.screenshot({
    path: absOut,
    fullPage: !!opts.fullPage,
    type: 'png',
  });

  const title = await page.title();
  const st = fs.statSync(absOut);
  const result = {
    ok: true,
    project: opts.project || null,
    url: opts.url,
    output: absOut,
    bytes: st.size,
    title,
    viewport: opts.viewport,
    httpStatus: resp.status(),
    readyStrategy: opts.readyStrategy || (opts.readySelector ? 'load+selector' : 'load'),
    readySelector: opts.readySelector || null,
  };
  console.log(JSON.stringify(result, null, 2));
  await browser.close();
  return result;
}

async function main() {
  const args = parseArgs(process.argv);
  let opts = { ...args };

  if (args.project) {
    const loaded = loadProject(args.project, args.shot);
    opts = {
      ...opts,
      url: args.url || loaded.url,
      output: args.output || loaded.output,
      readySelector: args.readySelector || loaded.readySelector,
      waitMs: args.waitMs !== 800 ? args.waitMs : loaded.waitMs,
      viewport: args.viewport,
      project: loaded.project,
      readyStrategy: loaded.readyStrategy,
      purpose: loaded.purpose,
      source: loaded.source,
    };
    if (loaded.viewport && args.viewport.width === 1440 && args.viewport.height === 900) {
      opts.viewport = loaded.viewport;
    }
  }

  if (!opts.url || !opts.output) usage();
  await capture(opts);
}

main().catch((err) => {
  console.error(String(err && err.stack ? err.stack : err));
  process.exit(1);
});
