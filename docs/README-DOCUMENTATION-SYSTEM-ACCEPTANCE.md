# Documentation System Acceptance (Phase 6)

Stand: 2026-11-28 · Baseline commit before fix: `819f788` · System map: [`README-DOCUMENTATION-SYSTEM-AUDIT.md`](README-DOCUMENTATION-SYSTEM-AUDIT.md) · Catalog automation: [`PROJECT-CATALOG-AUTOMATION.md`](PROJECT-CATALOG-AUTOMATION.md)

---

## 1. Acceptance Scope

Prüfumfang: ob das ESP32-Dokumentationssystem (DESIGN → Projekt-README → Audit/Catalog/Drift → Screenshots; getrennt: technology-audit) **reproduzierbar**, **wartbar** und **drift-erkennend** ist — ohne neue Architektur, sofern kein Mangel nachgewiesen wird.

Geprüft: Clean-Checkout-Repro, Catalog-Sync, Full README-Audit, kontrollierter Version-Drift, hu-probe Real Case, Screenshot-Rolle, Documentation Boundaries, Generated vs Handwritten, Change Propagation, False Positive/Negative Review.

---

## 2. Baseline

| Item | Wert |
|------|------|
| Commit (Phase 5) | `819f788` — docs: automate catalog versions from repo SoT |
| Overall (vor Fix) | PASS WITH REVIEW · FAIL = 0 · Version REVIEW = 1 (hu-probe) |
| Catalog hu-probe (vor Fix) | **0.3.46** (max semver über Multi-Env) |
| Badge / Current hu-probe | **0.3.41** |
| Tools | `tools/readme_audit/{versions,catalog_sync,audit}.py`, `tools/docs-audit.sh`, `tools/screenshots/` |

Komponenten: README-DESIGN (Norm), hybride `catalog.json`, generierte Family-Tabelle, Drift-Checks im Audit, Playwright-Capture (lab-abhängig), technology-audit nur als Link/Boundary-Check.

---

## 3. Reproducibility

Clean Git-Worktree (`/tmp/esphub-docs-accept-wt` @ `819f788`) mit Sibling-Layout via `--workspace /home/martin/projects/esphub`:

| Check | Result |
|-------|--------|
| `catalog_sync.py --check` | OK |
| Zweiter Sync → identisches `catalog.json` | PASS (deterministisch) |
| `audit.py` | PASS WITH REVIEW · FAIL = 0 |
| Out-of-tree ohne `--workspace` | Sibling-Repos UNKNOWN → FAIL (erwartbar; Layout-Voraussetzung) |

`docs-audit.sh` leitet `--workspace` an Sync und Audit weiter (Phase-6-Minimalfix für denselben Clean-Checkout-Pfad).

Voraussetzungen: Python 3 stdlib, lokale Checkouts laut `layout`, keine Caches/manuellen Prep-Dateien.

---

## 4. Version Drift Test

Kontrolliert an **esp32.ergo** (temporär, vollständig zurückgesetzt):

1. SoT `platformio.ini` `-DFW_VERSION` → `0.3.26-accept-test`
2. `catalog_sync.py` → `catalog.json` version = `0.3.26-accept-test`
3. Badge/Current blieben `0.3.26-dev`
4. Audit: `version_drift:badge_vs_catalog_or_code` **DRIFT/REVIEW**, `readme_current_vs_ref` **DRIFT/REVIEW**, `catalog_vs_code` **CONFIRMED_MATCH**
5. Restore + Re-Sync → Catalog wieder `0.3.26-dev`

Kette nachgewiesen:

```text
Code SoT geändert
      ↓
catalog_sync.py
      ↓
catalog.json (+ Family table)
      ↓
audit.py erkennt README/Badge-Drift
```

---

## 5. hu-probe Case

| Frage | Entscheidung |
|-------|----------------|
| Ist 0.3.46 die Default-/Projektversion? | **Nein.** Nur Env `huprobe-s3-wg` (u. a.). |
| Ist 0.3.41 veralteter README-Wert? | **Nein.** = `default_envs=huprobe-s3`. |
| Multi-Env Grund für Differenz? | Ja — aber Catalog-Primary darf nicht `max(semver)` sein. |
| Öffentliche README-Version? | **0.3.41** |
| README jetzt korrigieren? | **Nein** — Badge/Current waren richtig. |
| Multi-Env-Logik verletzt? | Nein — Candidates/Annotation behalten alle Envs. |

**Mangel:** Phase-5-Primary über höchste Semver → False Positive Drift.

**Korrektur (kleinste notwendige Änderung):** `versions.py` bevorzugt PlatformIO `default_envs` effective `FW_VERSION` (extends/`build_flags`/`build_unflags`). Danach Catalog **0.3.41**, Version REVIEW = 0 für hu-probe.

---

## 6. Change Propagation

Zukünftiger Firmware-Versionswechsel in einem Family-Repo:

| Schritt | Was |
|---------|-----|
| 1. Ändern | Code-SoT (`FW_VERSION` / `package.json` / `VERSION` laut Policy) |
| 2. Generator | `python3 tools/readme_audit/catalog_sync.py` |
| 3. Catalog | `version`, `version_source`, `version_candidates` |
| 4. Hub README | Family-Tabelle zwischen `FAMILY-CATALOG` Markern |
| 5. Audit | Drift Badge/Current vs Catalog/Code → REVIEW bis manuell angeglichen |
| 6. Screenshots | Nur wenn UI/Version sichtbar und Capture explizit läuft |
| 7. **Nicht** anfassen | technology-audit Claims/Evidence; README-DESIGN; historische Phase-Reports |

```text
Firmware-Version geändert
        ↓
catalog_sync.py
        ↓
catalog.json + Family Table
        ↓
README Audit (Drift)
technology-audit = nicht automatisch betroffen
```

---

## 7. Generated vs. Handwritten

| Artefakt | Generated | Handwritten | SoT |
|----------|-----------|-------------|-----|
| README-DESIGN.md | | ✓ | Norm |
| Projekt-README | | ✓ | Projekt |
| catalog.json Metadaten | | ✓ | Hub-Pflege |
| catalog.json `version*` | ✓ | | Repo Code-SoT |
| Family-Versionstabelle | ✓ | blurbs in sync | catalog |
| Audit Report / JSON | ✓ | | Lauf |
| versions.json | ✓ | | Discovery dump |
| Screenshot Manifest / PNGs | Capture | Config JSON | Live Target + Config |
| technology-audit Claims | | ✓ | Audit-Repo |
| historische Phase-Reports | | ✓ | Archiv (nicht SoT) |

Regel: Generiertes darf nicht parallel als manuelle SoT gepflegt werden (Family-Tabelle und `version*` erfüllen das).

---

## 8. Boundary Validation

| Ebene | Inhalt | Kopplung |
|-------|--------|----------|
| README | Nutzerdoku, Architektur, Quick Start, Links | — |
| Tooling | Sync, Audit, Screenshots | liest Repos; schreibt nur Hub-generierte Artefakte |
| technology-audit | Evidence/Claims | Audit prüft nur Link/Slug-Präsenz; Sync/Versions **ohne** tech-audit-Coupling |

Keine neue manuelle Status-/Summary-Datei erzeugt. Historische `docs/README-*-RESULT.md` / Phase-Reports bleiben Archiv.

Verbleibende Doppelpflege (bewusst, nicht problematisch): Projekt-README Badge/Current vs Code-SoT — vom Audit als Drift gemeldet, nicht auto-editiert.

---

## 9. Remaining Warnings / Reviews

| Finding | Klasse |
|---------|--------|
| ftmsprobe / hu-probe `MISSING LICENSE` | **EXPECTED EXCEPTION** (`special_cases`) |
| Overview/description/build_badge WARNs | **REAL ISSUE** (kosmetisch/optional; kein FAIL) |
| WebUI ohne README-Screenshot (io-control, rfmonitor, MeterMaster, usb-analyzer) | **REAL ISSUE** / backlog; kein FAIL |
| esp32.webradio screenshots | **EXPECTED EXCEPTION** — `screenshot_expectation: blocked` → N/A („blocked … not required“), kein FAIL |
| Git-Tag ≠ FW | **EXPECTED EXCEPTION** / `EXPECTED_DIFFERENCE` |
| Multi-Env Candidate-Listen | **EXPECTED EXCEPTION** Annotation PASS |

FAIL = 0. Keine Warnung entfernt, um den Report „sauber“ zu machen.

---

## 10. Acceptance Criteria Checklist

| Kriterium | Status |
|-----------|--------|
| Clean Checkout reproduzierbar | PASS (mit Sibling-Layout / `--workspace`) |
| Catalog synchronisierbar | PASS |
| Catalog deterministisch | PASS |
| README Audit reproduzierbar | PASS |
| Version Drift nachweisbar | PASS (ergo Temp-Test) |
| hu-probe realer Fall bewertet | PASS (False Positive behoben) |
| temporärer Version-Change erkannt | PASS |
| bewusste Ausnahmen ≠ FAIL | PASS |
| Screenshot-System Rolle korrekt | PASS |
| webradio bleibt blocked/N/A | PASS |
| technology-audit Boundary intakt | PASS |
| Generated/Handwritten eindeutig | PASS |
| SoT eindeutig | PASS (nach default_envs-Fix) |
| Change Propagation nachvollziehbar | PASS |
| verbleibende WARN/REVIEW erklärt | PASS |
| FAIL = 0 | PASS |

---

## 11. Final Verdict

**ACCEPTED WITH MINOR FOLLOW-UP**

Begründung: Das System ist als Ganzes reproduzierbar, wartbar und drift-erkennend. Der einzige strukturelle Mangel der Acceptance (Multi-Env-Primary = max semver) wurde minimal in `versions.py` korrigiert; hu-probe ist danach konsistent. Verbleibende Punkte sind erklärte Exceptions und optionale README-Kosmetik — keine Blocker.

Minor follow-up (nicht migrationswürdig): optionale Overview/Screenshot-WARNs in Einzelrepos bei Gelegenheit; Analyzer VERSION vs PIO-Env weiterhin bewusst getrennt.

---

## 12. Keine künstliche Folgemigration

Das Dokumentationssystem ist als wartbares System etabliert. Weitere Verbesserungen sollen aus konkreten Wartungsproblemen entstehen und nicht aus einem künstlich fortgesetzten Migrationsprozess.

---

## Abschlussfrage

> Könnte ich in sechs Monaten ein beliebiges ESP32-Projekt aktualisieren, ohne erst die gesamte Dokumentationsarchitektur verstehen zu müssen – und würde das System mir zuverlässig zeigen, was dadurch angepasst werden muss?

**Ja.** FW/`package.json`/`VERSION` ändern → `catalog_sync.py` → Audit zeigt Badge/Current-Drift → technology-audit bleibt unberührt, solange keine Evidence geändert wurde.
