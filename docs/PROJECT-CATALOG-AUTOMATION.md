# Project Catalog Automation (Phase 5)

Stand: 2026-11-28 · Tooling: [`../tools/readme_audit/`](../tools/readme_audit/) · System map: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md)

---

## 1. Ausgangslage

Nach Phase 4 ist das Dokumentationssystem (DESIGN → Audit → Screenshots) wartbar. Das verbleibende Kernproblem war **Version Drift**:

- Hub-Familien-Tabelle (manuell)
- README Badge / „Current version“
- Firmware / `package.json` / `VERSION`
- Git tags / Releases (oft veraltet oder fehlend)

konnten auseinanderlaufen, ohne dass das Audit das systematisch gegen einen Catalog-SoT-Wert prüfte.

---

## 2. Version Sources (17 Repositories)

| Repository | Code SoT (FACT) | Badge | Current | Git tag | Eignung |
|------------|-----------------|-------|---------|---------|---------|
| ESP32.esp-hub | `ProjectConfig.h` **1.12.0** | 1.12.0 | 1.12.0 | — | firmware |
| iobroker.esp-hub | `package.json` **0.5.15** | 0.5.15 | 0.5.15 | v0.5.10 (stale) | **package** |
| esp32.wireguard | `ProjectConfig.h` **0.4.9** | 0.4.9 | 0.4.9 | v0.4.9 | firmware |
| esp32.network | `.ino` FW_VERSION **1.7.0** | 1.7.0 | 1.7.0 | — | firmware |
| esp32.io-control | `.ino` **1.7.0** | 1.7.0 | 1.7.0 | v1.3.3 (stale) | firmware |
| esp32.communicator | `.ino` **1.9.0** | 1.9.0 | 1.9.0 | v1.5.0 (stale) | firmware |
| esp32.webradio | `.ino` **2.5.0** | 2.5.0 | 2.5.0 | — | firmware |
| esp32.rfmonitor | PIO / BuildFlags **1.10.5** | 1.10.5 | 1.10.5 | — | firmware |
| esp32.heartrate | PIO / BuildFlags **0.3.3** | 0.3.3 | 0.3.3 | v0.3.1 (stale) | firmware |
| esp32.ftmsprobe | PIO / BuildFlags **0.1.5** | 0.1.5 | 0.1.5 | — | firmware |
| esp32.MeterMaster | `.ino` **0.5.0** | 0.5.0 | 0.5.0 | — | firmware |
| hu-probe | PIO `default_envs=huprobe-s3` → primary **0.3.41** (WG-Env 0.3.46 = candidate) | 0.3.41 | 0.3.41 | — | firmware (multi-env) |
| esp32.bt-analyzer | **VERSION 0.3.20** (+ PIO 0.3.21 env) | 0.3.20 | 0.3.20 | — | **version_file** |
| esp32.usb-analyzer | **VERSION 0.0.52** | 0.0.52 | 0.0.52 | v0.0.1 (stale) | **version_file** |
| esp32.bt-gateway | none (planning) | — | — | — | **none** |
| esp32.pidrive | BuildFlags **0.4.61-dev** | — (kein shields) | 0.4.61-dev | — | firmware; badge optional |
| esp32.ergo | BuildFlags **0.3.26-dev** | 0.3.26-dev | 0.3.26-dev | v0.1.1 (stale) | firmware |

---

## 3. SoT Decision

### FACT
- Jedes Firmware-Repo hat eine lokale Versionsdefinition (`FW_VERSION` / PIO / `.ino` / `ProjectConfig.h`).
- ioBroker nutzt `package.json` (+ `io-package.json`).
- Analyzer führen zusätzlich eine Root-`VERSION`-Datei.
- Git tags existieren nur bei einem Teil der Repos und **laggen** oft hinter Badge/Code.

### INFERENCE (belastbare SoT-Kette)
```text
Repo code SoT (policy-dependent)
        ↓
catalog_sync.py  →  catalog.json version* fields
        ↓
family README table (markers) + README audit drift checks
```

Policies (`version_policy` in catalog):

| Policy | Wann | Primary |
|--------|------|---------|
| `firmware` (default) | ESP-FW | PlatformIO `default_envs` effective `FW_VERSION` when present; else highest found `FW_VERSION` |
| `package` | iobroker | `package.json` |
| `version_file` | bt-/usb-analyzer | Root-`VERSION` (Produktstand; PIO-Env-Varianten separat) |
| `none` | bt-gateway | kein Versionsfeld |

### REJECTED as SoT
| Quelle | Warum |
|--------|-------|
| Git tags / GitHub Releases | Unvollständig; oft historische Zwischenstände; nicht semantisch = FW |
| Hub family table (manuell) | War dritte Kopie → jetzt generiert |
| README badge allein | Dokumentationsspiegel, nicht Build-Wahrheit |
| `tools/screenshots/package.json` | Tooling-Paket, irrelevant für Hub-FW |

### UNKNOWN / bewusst getrennt
- Firmware-Version vs. „Marketing-/Release-Tag“ kann absichtlich differieren → dann `EXPECTED_DIFFERENCE` (z. B. stale git tag).
- hu-probe: Phase-5-Catalog wählte fälschlich max(semver)=**0.3.46** (WG-Env). Öffentliche Default-Version ist **0.3.41** (`default_envs`) — korrigiert in Phase 6; Badge/Current waren bereits richtig.

---

## 4. Catalog Model (Hybrid = Variante C)

| Feld | Art |
|------|-----|
| `id`, `class`, `layout`, `audit_slug`, flags, `special_cases`, `screenshot_expectation`, `version_policy` | **HANDWRITTEN / static** |
| `version`, `version_source`, `version_candidates`, `version_status` | **GENERATED** by `catalog_sync.py` |
| `version_sync` note block | **GENERATED** (stable, no timestamp) |
| Family table in hub `README.md` | **GENERATED** between `FAMILY-CATALOG` markers; blurbs handwritten in sync tool |
| `docs/readme-audit/versions.json` | **GENERATED** snapshot dump |

`catalog.json` ist damit **kein reines manuelles Dokument** mehr: Metadaten manuell, Versionsfelder reproduzierbar aus Repo-SoT.

---

## 5. Automation

Implementiert in bestehender Schicht (kein zweites Tooling-Tree):

| File | Role |
|------|------|
| `tools/readme_audit/versions.py` | Discovery + drift classification |
| `tools/readme_audit/catalog_sync.py` | Write/check catalog versions + family table |
| `tools/readme_audit/audit.py` | Drift findings vs catalog/code/badge |
| `tools/docs-audit.sh` | `catalog_sync --check` then `audit.py` |

Commands:

```bash
cd ESP32.esp-hub
python3 tools/readme_audit/catalog_sync.py          # refresh
python3 tools/readme_audit/catalog_sync.py --check  # reproducible gate
./tools/docs-audit.sh                               # check + audit
```

---

## 6. Drift Detection

Statuses (nur wo Quellen existieren und vergleichbar sind):

| Status | Bedeutung |
|--------|-----------|
| `CONFIRMED_MATCH` | Catalog/Code/Badge/Current stimmen überein |
| `DRIFT` | Abweichung → Audit **REVIEW** (kein Auto-Edit) |
| `EXPECTED_DIFFERENCE` | z. B. stale git tag, multi-env FW-Listen → **PASS** annotiert |
| `UNKNOWN` | keine Code-Quelle |
| `NOT_APPLICABLE` | planning / kein Badge erwartet |

Erkennbar:

- catalog.version ↔ code SoT
- badge ↔ catalog/code
- README „Current version“ ↔ catalog/code
- git tag vs ref (nur Annotation, nie FAIL)

---

## 7. Exceptions

| Project | Exception |
|---------|-----------|
| esp32.bt-gateway | `version_policy` via `planning_no_firmware` → N/A |
| esp32.bt-analyzer / usb-analyzer | `version_policy: version_file` (PIO-Env ≠ Produkt-VERSION) |
| iobroker.esp-hub | `version_policy: package` |
| esp32.pidrive | `expects_version_badge: false` + `dev_stream_no_shields_badge` — Version steht in „Current version“ / FW, kein shields-Badge (bewusst, kein Drift erzwingen) |
| hu-probe | multi-env; primary = PIO `default_envs` (**0.3.41**); WG **0.3.46** bleibt in `version_candidates` / multi-env Annotation |
| esp32.webradio | Screenshot weiterhin **BLOCKED**; Version normal |

---

## 8. Reproducibility

Clean checkout (sibling repos vorhanden):

1. `python3 tools/readme_audit/catalog_sync.py`
2. `python3 tools/readme_audit/catalog_sync.py --check` → OK
3. erneut sync → **identisches** `catalog.json`
4. `python3 tools/readme_audit/audit.py` → **FAIL = 0**

Voraussetzungen: Python 3, lokale Checkouts laut `layout`, Git (optional für Tag-Annotation).

---

## 9. Audit Result (Vorher / Nachher)

| Metric | Phase 4 (vorher) | Phase 5 (nachher) |
|--------|------------------|-------------------|
| FAIL | 0 | **0** |
| Overall | PASS WITH REVIEW | PASS WITH REVIEW |
| Version handling | Badge↔code only | + catalog SoT + structured drift |
| Family table | manual | generated from catalog |
| Notable REVIEW | pidrive missing badge | License special cases (ftmsprobe, hu-probe); Version REVIEW = 0 after default_envs SoT |
| pidrive badge | WARN/REVIEW noise | N/A (policy) |

---

## 10. Remaining Work

1. Optional: Analyzer `VERSION` vs neuer PIO-Env (0.3.21) bewusst releasen oder als EXPECTED dokumentieren — aktuell version_file SoT vermeidet False Positive.
2. Git tags/Releases weiterhin **nicht** als SoT; bei Bedarf später separates Release-Hygiene-Thema.
3. Keine 17-Repo-CI; Hub-local `./tools/docs-audit.sh` reicht.
4. Acceptance: [`README-DOCUMENTATION-SYSTEM-ACCEPTANCE.md`](README-DOCUMENTATION-SYSTEM-ACCEPTANCE.md).

---

## Antworten (Phase-5-Abschluss)

**Ist `catalog.json` danach noch eine manuelle Datenquelle?**  
Teilweise: **Klassen/Layout/Flags bleiben manuell**; **`version*` Felder sind aus belastbaren Projektquellen generiert** und mit `--check` validierbar.

**Welche Form von Version Drift können wir automatisch erkennen?**  
Catalog↔Code, Badge↔Catalog/Code, README-Current↔Catalog/Code; Git-Tag-Abweichungen als erwartete Differenz; Multi-Env als Annotation — ohne False FAIL bei bewusst getrennten Tag-/FW-Welten.
