# ESP32 Documentation System Audit (Phase 4)

Stand: 2026-11-28 · Normative Design: [`../README-DESIGN.md`](../README-DESIGN.md) · Catalog: [`../tools/readme_audit/catalog.json`](../tools/readme_audit/catalog.json)

> **Question answered:** Do we have a **maintainable documentation system**, or only three successful pilot projects?  
> **Verdict:** We have a **coherent three-layer system** (DESIGN → Audit → Screenshots) that works as family tooling. Remaining pain is **manual version catalog drift** and **Group-A screenshot expansion still gated by live targets** — not architectural failure.

---

## 1. Current Architecture

```text
README-DESIGN.md                 (normative)
        │
        ▼
tools/readme_audit/              (quality gate, offline)
  catalog.json ──► audit.py ──► docs/readme-audit/*
        │
        ▼
tools/screenshots/               (explicit capture, never auto-on-audit)
  capture.mjs + projects/*.json
        │
        ▼
per-repo docs/screenshots/*.png + manifest.json
        │
        ▼
project README embeds (where useful)
```

Parallel evidence plane (unchanged): **technology-audit** for claims/evidence — not UI cosmetics.

---

## 2. Sources of Truth

| Information | Primary SoT | Also appears in | Duplication? |
|-------------|-------------|-----------------|--------------|
| Project class | `catalog.json` + DESIGN | Hub README table, each README class line | **DUPLICATION** (3 places) — catalog should win for tooling; README class line for humans |
| Version | Firmware / `package.json` / Releases | README badge, Hub family table | **DUPLICATION** — **RECOMMEND AUTOMATION** from GitHub Releases / repo scan |
| License | `LICENSE` file | README License section / badge | Acceptable dual (file + human text); audit already checks |
| Donate URL | DESIGN + `catalog.family_donate_url` | Each README | Catalog enforces exact URL — OK |
| Technology-Audit slug | `catalog.audit_slug` | README links | OK if catalog drives audit |
| Screenshot state | Per-repo assets + README embeds | `screenshot_expectation` in catalog | Declarative expectation vs reality — OK |
| WebUI presence | Reality (firmware/host) | `catalog.has_web_ui` | **FINDING:** `esp32.pidrive` catalog `false` but device WebUI exists |
| Hardware | Per-repo docs / hub hardware gallery | — | OK (DESIGN: don't copy gallery everywhere) |
| Status / boundaries | Project README + technology-audit | — | Boundary OK |

**Hub family version table** (`ESP32.esp-hub/README.md`): useful as human catalog, but versions go stale (e.g. hu-probe listed **0.3.41** while shipped WG build is **0.3.46**). Automation from Releases is preferable to manual edits.

---

## 3. Generated Artifacts

| Artifact | Kind |
|----------|------|
| `docs/readme-audit/REPORT.md` | **GENERATED** |
| `docs/readme-audit/readme-audit.json` | **GENERATED** |
| PNG screenshots | **GENERATED** (from live UI) then curated |
| `docs/screenshots/manifest.json` | **DECLARATIVE / handwritten** (reproduction metadata, no secrets) |

---

## 4. Manual Artifacts

| Artifact | Kind |
|----------|------|
| `README-DESIGN.md` | **HANDWRITTEN / normative** |
| Per-repo `README.md` | **HANDWRITTEN** |
| `tools/readme_audit/catalog.json` | **HANDWRITTEN** (family registry) |
| `tools/screenshots/projects/*.json` | **HANDWRITTEN** (lab URLs + selectors) |
| `tools/screenshots/capture.mjs` | **HANDWRITTEN** |

---

## 5. Historical Artifacts

| Artifact | Classification |
|----------|----------------|
| `docs/README-MIGRATION-PLAN.md` | **HISTORICAL** migration record (Phase 1) |
| `docs/README-QUALITY-AUDIT-ANALYSIS.md` | **HISTORICAL** Phase-2 design notes (pre-generator) |
| `docs/README-SCREENSHOT-PHASE3*.md` | **HISTORICAL** Phase-3 pilot reports |
| This file | **OPERATIVE** system audit (Phase 4) |

Do **not** delete historical docs; stop treating them as day-to-day SoT. Prefer linking: DESIGN → catalog → generated audit → this system audit.

---

## 6. Repository Classes

| Repository | Catalog class | Correct? | Notes |
|------------|---------------|----------|-------|
| ESP32.esp-hub | PLATFORM | **yes** | Family entry + base FW |
| iobroker.esp-hub | PLATFORM | **yes** | Host adapter |
| esp32.wireguard | PLATFORM | **yes** | Base + WG module |
| esp32.network | HUB-NODE | **yes** | |
| esp32.io-control | HUB-NODE | **yes** | |
| esp32.communicator | HUB-NODE | **yes** | |
| esp32.webradio | HUB-NODE | **yes** | Screenshot **BLOCKED** (no live target) |
| esp32.rfmonitor | HUB-NODE | **yes** | hard_boundaries |
| esp32.heartrate | HUB-NODE | **yes** | |
| esp32.ftmsprobe | HUB-NODE | **yes** | missing LICENSE → REVIEW |
| esp32.MeterMaster | HUB-NODE | **yes** | MIT exception |
| hu-probe | LAB | **yes** | |
| esp32.bt-analyzer | ANALYZER | **yes** | Lab + device UI |
| esp32.usb-analyzer | ANALYZER | **yes** | |
| esp32.bt-gateway | TRANSPORT | **yes** | planning / no FW |
| esp32.pidrive | TRANSPORT | **yes** (class) | WebUI exists — catalog `has_web_ui` was wrong |
| esp32.ergo | SPECIALIZED | **yes** | |

---

## 7. README Quality System

| Aspect | Assessment |
|--------|------------|
| Normative input | DESIGN — clear |
| Machine registry | `catalog.json` — clear |
| Severity model | FAIL only for broken required structure/assets; REVIEW for license/version; WARN for recommended screenshots — **sound** |
| False positives | Low; screenshot WARN for MeterMaster/ergo if embeds use non-`screenshots/` paths needs care (ergo uses `docs/ergometer/screenshots/` — audit already matches `screenshots?/`) |
| CI in 17 repos | **Still not justified** — keep local/hub tooling |
| One command | `python3 tools/readme_audit/audit.py` (+ optional `tools/docs-audit.sh`) |

---

## 8. Screenshot System

| Question | Answer |
|----------|--------|
| Understandable? | **Yes** — ready-state model documented |
| Add new project? | Copy `projects/*.json`, capture, embed, set catalog expectation |
| Isolation? | Per-project JSON + per-repo assets — good |
| Secrets excluded? | Configs have lab URLs only; capture does not store cookies |
| `ready-selector` enough? | **Yes** for current pilots; load-only fallback for manual-ready |
| Extra modes needed? | Not yet (auth/login projects later) |
| Unnecessary complexity? | Low — keep it minimal |

---

## 9. Technology-Audit Boundary

| Plane | Content |
|-------|---------|
| Project README | Purpose, setup, API, hardware, screenshots |
| technology-audit | Evidence, claims, limitations, experiments |
| Hub tooling | Audit + screenshot capture + generated reports |

No merge recommended. READMEs already link audit slugs; audit verifies presence.

---

## 10. Duplication Findings

| ID | Finding | Severity | Recommendation |
|----|---------|----------|----------------|
| D1 | Family version table vs firmware/badges drift | **WARN** | Automate from Releases later; refresh obvious staleness now |
| D2 | Class in DESIGN + catalog + README | INFO | Keep; catalog is tooling SoT |
| D3 | Phase 1–3 reports vs live tooling | INFO | Mark historical; don't dual-maintain |
| D4 | `esp32.pidrive` `has_web_ui: false` | **WARN** | Align catalog with reality |
| D5 | Donate URL in many READMEs | INFO | Keep; catalog exact-match check works |

---

## 11. Automation Opportunities

| Area | Status |
|------|--------|
| README Audit | **Already automated** |
| Links / assets | **Already automated** |
| License / Donate | **Already automated** |
| Screenshot **validation** (referenced files) | **Already automated** |
| Screenshot **capture** | **Worth automating** per project when live target known — **explicit**, not on every audit |
| Project catalog versions | **Worth automating** (Releases / badge scrape) — not yet |
| Technology-Audit integration | **Already automated** (slug presence) |
| 17-repo CI | **Possible but unnecessary** now |
| OTA for docs | **Blocked / keep manual** without deterministic targets |

---

## 12. Recommended Workflow

```text
Developer changes project
        │
        ▼
Update README only if user-facing docs change
        │
        ▼
python3 tools/readme_audit/audit.py   # from ESP32.esp-hub
        │
        ▼
If WebUI visuals changed AND lab target known:
  node tools/screenshots/capture.mjs --project …
        │
        ▼
If claims/evidence changed:
  update technology-audit (separate)
        │
        ▼
commit / PR
```

**Triggers for screenshot refresh:** WebUI layout/tabs change, or intentional docs refresh — not every firmware bump.  
**Triggers for technology-audit:** new MEASURED claims, boundary changes — not README wording alone.

---

## 13. Open Issues

1. Manual hub version table drift (hu-probe etc.).
2. Group-A screenshot WARNs (io-control, rfmonitor, usb-analyzer, MeterMaster embed path).
3. webradio capture **BLOCKED** until deterministic device.
4. No shared “family catalog generator” yet.
5. Playwright requires Node + Chromium install (documented; not in CI).

---

## 14. Recommended Next Phase (decision input)

| Option | When |
|--------|------|
| **A. Project Catalog Automation** | Best next SoT fix — generate hub table versions from Releases/badges |
| **B. Group-A Screenshot Expansion** | After live targets exist (rfmonitor/io-control/usb-analyzer lab) |
| **C. Technology-Audit ↔ README deeper sync** | When claim coverage gaps matter more than catalog drift |

**Recommendation (Phase 4):** **Phase 5 = A (Catalog Automation)** — done; see [`PROJECT-CATALOG-AUTOMATION.md`](PROJECT-CATALOG-AUTOMATION.md). Screenshot expansion remains demand-driven.

---

## Artifact Inventory (4A)

| Artifact | Purpose | SoT? | Generated? | Manual? | Consumed by | Duplication | Recommendation |
|----------|---------|------|------------|---------|-------------|-------------|----------------|
| README-DESIGN.md | Normative layout | **Yes** | No | Yes | Humans, audit rules | — | Keep |
| catalog.json | Machine family registry | **Yes** (tooling) | No | Yes | audit, screenshot policy | vs hub table | Keep; expand carefully |
| audit.py | Quality gate | — | Tool | Yes | CI-local / humans | — | Keep |
| readme-audit/* | Reports | — | **Yes** | No | Humans | — | Regenerate only |
| capture.mjs + projects/ | Live UI capture | — | Tool | Yes | Docs assets | — | Keep minimal |
| docs/screenshots/* | Visual docs | — | Capture | Curate | README | — | Keep |
| README-MIGRATION-PLAN.md | Phase 1 record | No | No | Historical | Archaeology | vs live catalog | Historical banner |
| README-QUALITY-AUDIT-ANALYSIS.md | Phase 2 design notes | No | No | Historical | Archaeology | vs audit.py | Historical banner |
| README-SCREENSHOT-PHASE3*.md | Phase 3 pilots | No | No | Historical | Archaeology | vs capture README | Historical |
| This system audit | Phase 4 operative map | Partial | No | Yes | Humans | — | Keep as entry |

---

## Group-A Reassessment (4L) — no new captures

| Repository | Value | Live target | Automation | Risk | Effort | Recommendation |
|------------|-------|-------------|------------|------|--------|----------------|
| iobroker.esp-hub | High | `:8093` | Ready | Low | Done | **READY** (done) |
| esp32.bt-analyzer | High | `:8081` + `.88` | Ready | Med (pairing tab) | Done | **READY** (done) |
| esp32.ergo | High | needs device | Ready w/ deploy.sh | Low | Med | **READY WITH PREREQUISITE** |
| esp32.MeterMaster | High | needs device | Partial (Arduino) | Med | Med | **READY WITH PREREQUISITE** |
| esp32.rfmonitor | High | lab IPs dok. | PIO+OTA | Med SSID | Med | **READY WITH PREREQUISITE** |
| esp32.io-control | High | unknown online | Hub OTA | Med GPIO | Med | **READY WITH PREREQUISITE** |
| esp32.usb-analyzer | High | Lab `:8080` often up | Lab host first | Low | Low–Med | **READY WITH PREREQUISITE** (host UI) |
| esp32.webradio | High | none | Hub OTA | Low | — | **BLOCKED** |

---

## Reproducibility prerequisites (4H)

| Need | For |
|------|-----|
| Python 3 | README audit |
| Node.js + npm | Screenshot capture |
| Playwright Chromium (`npx playwright install chromium`) | Capture |
| Git / GitHub | Repos |
| Lab network (`.113`, `.187`, device IPs) | Live capture only |
| ESP32 hardware | Device UI / OTA projects |

Audit alone needs **no** Node/lab.

---

## CI decision (4O)

Phase 3 did **not** change the Phase-2 conclusion: **no mandatory GitHub Action in all 17 repos**. Optional later: one workflow **only** in `ESP32.esp-hub` running `audit.py` on catalog layouts if/when CI runners can see sibling checkouts.

---

## Concrete Findings (4Q)

| Repo / File | Finding | Severity | Evidence | Recommendation | Auto-fix? |
|-------------|---------|----------|----------|----------------|-----------|
| `ESP32.esp-hub/README.md` family table | hu-probe version stale (was 0.3.41) | WARN | Shipped WG FW 0.3.46; badge/README still mention 0.3.41 in hu-probe | Hub table refreshed to 0.3.46; automate catalog later; hu-probe README badge is separate project debt | Partial (hub done) |
| `catalog.json` esp32.pidrive | `has_web_ui: false` / `screenshot_expectation: not_useful` | WARN | pidrive README documents SoftAP WebUI | Set `has_web_ui: true`, expectation `optional` | Yes (done) |
| Phase 1–3 docs | Read as live SoT | INFO | Migration/pilot narratives | Historical banners + link to system audit | Yes (done) |
| Family versions (all) | Manual multi-place versions | WARN | Hub table ≠ badges ≠ FW drift over time | Phase 5: catalog automation from Releases | No (recommend) |
| Group-A screenshots | Several recommended missing | WARN | Audit WARN/N/A | Expand only with live targets | No |
| esp32.webradio | Capture blocked | INFO | No deterministic live/OTA target | Keep BLOCKED | No |
| 17-repo CI | Tempting but unjustified | INFO | Offline audit works locally | KEEP LOCAL | No |

## Concrete fixes applied in this Phase 4 pass

- `docs/README-DOCUMENTATION-SYSTEM-AUDIT.md` (this report)
- Historical banners on Phase 1–3 docs
- Catalog: `esp32.pidrive` WebUI + optional screenshots
- Hub family table: hu-probe **0.3.46**
- `tools/docs-audit.sh` + family README link to system audit
