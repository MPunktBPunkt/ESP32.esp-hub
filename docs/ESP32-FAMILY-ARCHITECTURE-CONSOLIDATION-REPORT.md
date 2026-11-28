# ESP32 Family Architecture Consolidation Report

**Phase 7 → Phase 8 · Gesamtbericht**

Stand: 2026-11-28  
Quellen: Repository-Artefakte und Git-Historie (keine externen Schätzungen als Fakt)

| Artefakt | Pfad / Commit |
|----------|----------------|
| Phase-7-Audit | [`ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md`](ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md) |
| Phase-7-Inventory | [`esp32-family-architecture-inventory.json`](esp32-family-architecture-inventory.json) |
| Phase-7-Commit | `0c3d691416ced3f88b6ce193ac8dbc94ec872ee7` |
| Phase-8-Arbeitsschritte | [`ESP32-FAMILY-TARGETED-CONSOLIDATION.md`](ESP32-FAMILY-TARGETED-CONSOLIDATION.md) |
| Evidence-Modell (extern) | `technology-audit` (`docs/DOCUMENT-STANDARD.md`, `docs/EVIDENCE-CLAIM-MODEL.md`) |

Epistemik in diesem Bericht: **FACT** = aus Repo/Git belegbar · **INFERENCE** = daraus abgeleitet · **UNKNOWN** = nicht belegt · **REJECTED** = bewusst verworfene Option.

---

## 1. Ausgangslage vor Phase 7

**FACT:** Der Catalog umfasst **17** ESP32-/Lab-/Vehicle-Repositories (Phase-7-Audit §1). Wiederkehrende Core-Dateinamen, vendorte `esp-hub-base`-Bestände, manuelle Sync-Politik (Stufe A–D / `rsync`), unterschiedliche historische Pins (Analyzer-Docs bei **v1.10.5**, Hub **1.12.0**), ähnliche `HubClient`-Implementierungen und mehrfach kopierte `pack_ui.py`-Skripte waren im Code nachweisbar (Audit §5–§6, Inventory-JSON).

**FACT:** Vor Phase 7 fehlte eine maschinenprüfbare Drift Detection und eine formale Grenze zwischen gemeinsamer Basis, bewusster Projektvariante, historischer Kopie und generiertem Artefakt (Audit §6 „Impliziter Common Layer“; Analyzer `SYNC.md` vor Schritt 2: manueller Pin ohne Check/Sync-Tool).

**Nicht behauptet:** dass die damalige Organisation „falsch“ war.

**Problemformulierung (INFERENCE, aus Audit-Verdict):**

> Es fehlte eine belastbare technische Entscheidungsgrundlage dafür, welche Duplikate konsolidiert werden sollten und welche Unterschiede bewusst erhalten bleiben mussten.

---

## 2. Phase 7 – Methodik

**FACT (Audit §2):** Phase 7 war reine Inventur/Analyse — **keine** Refactorings, **keine** Firmware-/API-Änderungen, **keine** neuen Dependencies.

Methodik:

| Schritt | Beleg |
|---------|--------|
| Code-Inventur | `src/` / `include/` / `tools/` / `platformio.ini` / `.ino` — nicht README-only |
| Repository-Familien | Gruppen G1–G7 |
| Shared Infrastructure | Base, Vendoring, ioBroker, Docs-Toolchain, technology-audit |
| Duplikation | SHA256 + Token-Jaccard; Typen A–D |
| Versions-/Vendor-Stände | Base 1.12.0 vs Analyzer 1.10.5 Pin-Story |
| Library-Kandidaten | C1–C4 + explizit abgelehnte Universal-Libs |
| Gegenargumente | Audit §8 |
| Priorisierung | P0 / P1 / P2 / P3 |

**FACT:** Auswertung gegen Checkouts; reproduzierbarer Dump in `esp32-family-architecture-inventory.json` (`phase: 7`, `repositories` length 17, `generated_at: 2026-11-28T13:50:38Z`). Hub-Baseline-Notiz im JSON: `7b5f196 at audit start`; Audit-Commit selbst: `0c3d691`.

Phase 7 bewertete nicht nur Dateinamen-Ähnlichkeit, sondern Build-/Platform-Unterschiede, Domänengrenzen und Gegenargumente gegen Zwangsvereinheitlichung.

---

## 3. Phase-7-Ergebnis

### 3.1 Technische Gruppen

| Gruppe | Inhalt |
|--------|--------|
| **G1 Hub Core** | `esp-hub-base`, `esp32.wireguard` (nahezu vollständige Core-Kopie) |
| **G2 Management Plane** | `iobroker.esp-hub` (nicht MCU) |
| **G3 Classic Nodes** | network, io-control, communicator, webradio, MeterMaster |
| **G4 PIO Hub Nodes** | rfmonitor, heartrate, ftmsprobe, ergo (+ verwandt) |
| **G5 Analyzer** | bt-analyzer, usb-analyzer (vendored AppCore, Pin-Story 1.10.5) |
| **G6 Lab / Vehicle USB** | hu-probe, pidrive |
| **G7 Transport Planning** | bt-gateway (Docs/Planung) |

### 3.2 Empfohlene P1-Konsolidierungen (Audit §12)

1. Analyzer Base — Sync-Disziplin / Drift-Report vs dokumentierte Base-Version  
2. `esp-hub-base` Sync/Versionierung (C1: consumable/sync, nicht neue Parallel-Lib)  
3. `HubClient`-Abgleich (heartrate/ftmsprobe/rfmonitor als „faktisch Zwillinge“ im Audit)  
4. `pack_ui` Tooling-Pfad (C3)

**Verdict:** **TARGETED CONSOLIDATION RECOMMENDED** — nicht Mega-Library, nicht „NO CONSOLIDATION“.

### 3.3 Explizit abgelehnte Großmaßnahmen (Audit §8 / P0)

| Maßnahme | Begründung (Audit) |
|----------|-------------------|
| Universal WiFi/Common Library | unterschiedliche Fail/Portal/Coex-Anforderungen |
| Universal Config Library | niedrige Schema-Jaccard; domänenspezifische Keys |
| Universal BLE Library | unterschiedliche Rollen/Timing |
| Universal USB Library | Device-Gadget vs Host/MITM |
| Classic → AppCore Big-Bang | Regressionsrisiko; ROLLOUT inkrementell |
| Platform-Alignment als Selbstzweck | Analyzer brauchen pioarduino; Nodes auf 6.4.0 |
| Neue Mega-Library parallel zu Base | zweite SoT schädlich |
| technology-audit als Code-Lib | Evidence ≠ Runtime |

---

## 4. Rolle von technology-audit

**FACT:** Phase-7-Audit listet `technology-audit/projects/*` als Evidence-Korrelation und grenzt ab: „Evidence-Repo, **kein** Shared-Code-Repo“ (§6, §8, §11).

**FACT:** `technology-audit` definiert Schichten der Gewissheit (`DOCUMENT-STANDARD.md` / `EVIDENCE-CLAIM-MODEL.md`): u. a. `FACT`, `INFERENCE`/`INFERRED`, `HYPOTHESIS`, `UNKNOWN`, `REJECTED`. `UNKNOWN` ist dort bewusst kein automatisches STOP.

### Evidence Layer

Das Audit übernimmt die Trennung: Ähnlichkeit allein wird keine Architekturentscheidung. Korrelationstabelle (§11) verknüpft Hub/WG/Analyzer/HU-Themen mit Audit-Slugs, **ohne** Evidence in den Firmware-Repos zu spiegeln.

### Entscheidungsgrundlage

**INFERENCE:** Die P1-Liste (Base-Sync, pack_ui, HubClient-Abgleich) und die P0-Ablehnungen folgen aus belegter Copy-Drift vs. belegter Domänendivergenz — nicht aus „ähnliche Dateinamen ⇒ mergen“.

### Schutz vor Overengineering

| Entscheidung Phase 8 | Audit-Vorbereitung |
|----------------------|---------------------|
| Keine Universal-Library | §8 / P0 / C-Tabelle „Negativ (zweite SoT)“ |
| hu-probe behält eigenen HubClient | G6 + §8 „hu-probe in Base zwingen“ |
| PIO-HubClient nicht zwanghaft vereinheitlicht | Risiko NetUtil/Domänen-Hooks (§7 C2); Phase 8 Option A |
| UNKNOWN nicht auto-upgraden | Epistemik: UNKNOWN bleibt prüfbar offen |

### Wiederverwendbare Evidenz

**FACT:** Inventory-JSON und Audit-Gruppen/SHA-Befunde waren in Phase 8 die Startlage (Schritt 1 Inventur → Schritte 2–4). Dieselben 17 Repos und Duplikatklassen mussten nicht erneut „von Null“ erfunden werden.

**UNKNOWN:** keine gemessene Stundenersparnis in den Repositories dokumentiert.

---

## 5. Phase 8 – methodischer Ablauf

**FACT (TARGETED-CONSOLIDATION + Git):** Implementierung folgte der Kette:

```text
Phase-7-Audit (0c3d691)
    ↓
Ist-Zustand / Diff (Schritt 1)
    ↓
Klassifikation BASE_SYNC | INTENTIONAL_FORK | GENERATED | UNKNOWN
    ↓
Manifeste
    ↓
hub_base_vendor_sync.py (check | sync | --dry-run)
    ↓
Tests (CLEAN / Drift / Fork-/UNKNOWN-Schutz)
    ↓
Builds (betroffene Projekte)
    ↓
Commits (getrennte Schritte 2 → 3 → 4)
```

**Nicht** ausgeführt: Audit → großflächiges Refactoring.

**INFERENCE:** Die Reihenfolge war notwendig, weil Vendor-Trees Mischungen aus identischen, forked, generated und ungeklärten Dateien enthielten; ohne Klassifikation wäre Sync destruktiv gewesen.

Phase-8-Hub-Commits (nach `0c3d691`):

| Commit | Kurz |
|--------|------|
| `8201975` | Analyzer Base: pinned sync + drift detection |
| `cfedc2d` | esp-hub-base: controlled consumer sync |
| `fc3d451` | HubClient + pack_ui: consolidate shared tooling |

---

## 6. Analyzer Base – Ergebnis

| Feld | Wert (FACT) |
|------|-------------|
| SoT | `esp-hub-base/src/core` |
| Version | **1.12.0** |
| Pin-Revision (Analyzer-Manifeste) | `0c3d691416ced3f88b6ce193ac8dbc94ec872ee7` |
| Tool | `ESP32.esp-hub/tools/hub_base_vendor_sync.py` |
| Manifeste | `bt-analyzer/.../hub-base.manifest.json`, `usb-analyzer/.../hub-base.manifest.json` |
| Wrapper | `*/tools/hub_base_sync.py` |
| Docs | Analyzer `SYNC.md` |

Klassifikation (Manifest-Counts):

| Consumer | BASE_SYNC | INTENTIONAL_FORK | GENERATED | UNKNOWN |
|----------|-----------|------------------|-----------|---------|
| bt-analyzer | 19 | 9 | 2 | 7 |
| usb-analyzer | 20 | 4 | 1 | 9 |

UNKNOWN-Beispiele (Consolidation-Doc): bt u. a. BaseModule.h, ModuleManager.*, HardwareInfo.*, OtaService.cpp, Recovery.cpp; usb dieselben plus WebUi.cpp/h.

**Validierung (FACT laut Consolidation-Doc):** initial CLEAN; BASE_SYNC drift → sync → CLEAN; Fork/UNKNOWN/GENERATED nicht überschrieben; Builds in Commit-Notes.

**Gewinn:**

> Vendor-Copies sind nicht mehr nur Kopien, sondern kontrollierte, maschinenprüfbare Ableitungen.

---

## 7. esp-hub-base Sync – Ergebnis

**FACT:** Ein gemeinsames Tool für Analyzer, wireguard und Classic Stage-A; kein Blind-Upgrade auf 1.12.0 für FORK/UNKNOWN.

| Consumer | Manifest | BASE_SYNC | INTENTIONAL_FORK | GENERATED | UNKNOWN |
|----------|----------|-----------|------------------|-----------|---------|
| wireguard | `esp32.wireguard/.../hub-base.manifest.json` | 35 | 5 (AppCore.h, NetworkWifi.*, WebUi.*) | UiPagesGz.h | 0 |
| Classic ×5 | `esp-hub-base/consumers/*.manifest.json` | CpuLoad.* | — | — | HardwareInfo.* |
| Analyzers | unverändert Schritt 2 | wie oben | | | |

Wireguard-Pin im Manifest: Revision `8201975…`, Version 1.12.0 (FACT).

**Bewusst nicht synchronisiert:** wireguard WiFi/WebUi/AppCore.h-Forks; Classic HardwareInfo (historisch 1.10.5-Inhalt); Analyzer UNKNOWNs.

**Punkt:**

> Phase 8 hat historische Inkonsistenz nicht durch einen pauschalen Versionssprung „gelöst“, sondern durch explizite Klassifikation und kontrollierte Synchronisation.

---

## 8. HubClient – warum keine API-Konsolidierung

Entscheidung: **Option A** (FACT: Consolidation Schritt 4).

| Familie | Mitglieder | Klassifikation |
|---------|------------|----------------|
| **H1** | esp-hub-base ≡ wireguard ≡ bt-analyzer ≡ usb-analyzer | IDENTICAL (SHA cpp `01910b9e…` / h `0f39e108…`) |
| **H2** | rfmonitor, heartrate, ftmsprobe, ergo, pidrive | FAMILY_VARIANT |
| **H3** | hu-probe | INTENTIONAL_FORK |

H2-Unterschiede (FACT aus Inventur): OTA-Pfade, `postJson`, `setOtaAllowed` (ergo), Payload-Hooks; pidrive ohne `postJson`.

**heartrate ↔ ftmsprobe:** `.cpp` nach CRLF→LF auf ftmsprobe byte-identisch (ACCIDENTAL_DRIFT, behoben). Header-Differenz (`session-export` vs `scan-report`, öffentliches `otaPending()`) → FAMILY_VARIANT, **kein** Merge.

> Die Untersuchung hat gezeigt, dass eine gemeinsame PIO-HubClient-API keinen ausreichend hohen Nutzen gegenüber der zusätzlichen Abstraktions- und Migrationskomplexität bietet.

Das ist ein Beispiel dafür, dass Differenz nicht automatisch Fehler bedeutet.

---

## 9. pack_ui – tatsächliche Konsolidierung

Hier war die gemeinsame Substanz (HTML → gzip → PROGMEM-Header) stark genug für Tooling-Konsolidierung ohne Firmware-API-Änderung.

| Komponente | Rolle |
|------------|--------|
| `tools/pack_ui_core.py` | Algorithmus-SoT (`gzip` **mtime=0**) |
| `tools/pack_ui_check.py` | CORE_MATCH / CORE_DRIFT / PROJECT_CONFIG |
| 13× `tools/pack_ui.py` | ROOT / OUT / PAGES (dünne Wrapper) |
| `pio_pack_ui.py` / `pack_ui_pre.py` | unverändert Aufruf der lokalen Wrapper |
| `UiPagesGz*` | GENERATED — kein SoT, nicht manuell sync’en |

**FACT:** `pack_ui_check.py --strict` → **CORE_MATCH=13**; Generator-Smoke aller Wrapper rc=0; generierte Header nach Testläufen restored (nicht als unnötige FW-Diffs committed).

Unterschied zu HubClient: gemeinsame Pipeline, projektspezifische Konfiguration — keine Domain-API.

---

## 10. Was wurde NICHT gemacht?

| Bereich | Entscheidung | Begründung (belegt) |
|---------|--------------|---------------------|
| Universal WiFi | nicht konsolidiert | Audit §8; unterschiedliche Anforderungen |
| Universal BLE | nicht konsolidiert | Audit §8; kein gemeinsamer Kern |
| Universal USB | nicht konsolidiert | Host vs Gadget / Domänen |
| Classic → AppCore | nicht migriert | P0 / Regressionsrisiko |
| HubClient PIO | nicht vereinheitlicht | Option A / FAMILY_VARIANT |
| hu-probe HubClient | nicht migriert | INTENTIONAL_FORK / G6 |
| Analyzer UNKNOWN | nicht aktualisiert | Evidenz fehlt (D-022 u. a.) |
| HardwareInfo Classic | nicht aktualisiert | UNKNOWN @ historischem Stand |
| wireguard Forks | nicht überschrieben | INTENTIONAL_FORK + fork_notes |
| Generated UI | nicht manuell synchronisiert | Generator ist SoT |

---

## 11. Was wurde tatsächlich geändert?

| Bereich | Repos | Artefakte | Art | FW-Verhalten geändert? | Tests |
|---------|-------|-----------|-----|------------------------|-------|
| Infrastruktur Sync | hub, bt, usb, wireguard, classic manifests | `hub_base_vendor_sync.py`, Manifeste, SYNC.md | Tooling + Klassifikation | Nein (kein Blind-Upgrade) | check/sync-Schutz |
| pack_ui | 13 Repos | `pack_ui_core.py`, `pack_ui_check.py`, Wrapper | Tooling | Nein (Header nicht unnötig regeneriert committed) | check + smoke + PIO builds |
| HubClient | ftmsprobe | `HubClient.cpp` | CRLF→LF | Nein (Inhalt norm-identisch) | pio probe SUCCESS |
| Dokumentation | hub | Audit, Consolidation, dieser Report | Docs | n/a | — |

**FACT / INFERENCE:** Keine unerwarteten Core-/Domain-API-Umschreibungen in Phase 8; Analyzer- und Classic-UNKNOWNs unverändert.

---

## 12. Validierung (nur dokumentierte Läufe)

| Bereich | Nachweis |
|---------|----------|
| Analyzer | bt-/usb-analyzer `hub_base_sync.py check` → CLEAN (auch nach Schritt 4) |
| esp-hub-base / wireguard | check, Drift→sync, Fork-/UNKNOWN-/Missing-Schutz (Consolidation Schritt 2–3) |
| HubClient / PIO | `pio run -e probe` ftmsprobe SUCCESS; `pio run` heartrate SUCCESS; `pio run` ergo SUCCESS |
| pack_ui | `--strict` CORE_MATCH=13; Smoke 13 Wrapper; Header restore |

Keine weiteren Testläufe hier als durchgeführt behauptet.

---

## 13. Git / Reproduzierbarkeit

### Phase 7

- `0c3d691` — `docs: Phase 7 ESP32 family technical architecture audit`

### Phase 8 (Hub)

- `8201975` — Analyzer Base formalize  
- `cfedc2d` — esp-hub-base consumer sync  
- `fc3d451` — HubClient + pack_ui tooling  

### Consumer-Commits Schritt 4 (auf `origin/main` gepusht, 2026-11-28)

| Repo | Commit |
|------|--------|
| ESP32.esp-hub | `fc3d451` |
| esp32.wireguard | `0aebee6` |
| esp32.ergo | `7e7a32c` |
| esp32.rfmonitor | `bfa84b7` |
| esp32.heartrate | `b25dc9d` |
| esp32.ftmsprobe | `6896bcd` |
| esp32.MeterMaster | `cfa89f8` |
| esp32.network | `12f5397` |
| esp32.io-control | `4e9aadb` |
| esp32.webradio | `957a964` |
| esp32.communicator | `eb13982` |
| bt-analyzer | `21a5da4` (Schritt-2 zuvor `7ae6531`) |
| usb-analyzer | `774266b` (Schritt-2 zuvor `0265989`) |

**Warum die Struktur zählt:** getrennte Schritte (2/3/4), nachvollziehbare Diffs, keine versteckte Mega-PR, betroffene Repos auf `origin/main`.

---

## 14. Zeitersparnis / Aufwandseffekt

**Keine gemessene Stundenanzahl in den Repositories → keine Fakt-Zahl.**

### Direkt messbar (Wiederverwendung)

- Phase-7-Inventory und Gruppen G1–G7  
- SHA-/Duplikatanalyse und P1/P0-Listen  
- technology-audit-Korrelation und Gegenargumente  
- SoT-Pin-Story und bestehende SYNC-Politik als Ausgangspunkt  

### Qualitativ vermeidbarer Aufwand (INFERENCE)

Ohne Audit wahrscheinlich nötig gewesen: erneute manuelle Durchsicht aller 17 Repos; Blind-Vergleich vieler Core-Dateien; Migration von Forks; Fehlersuche nach überschriebenen Projektdeltas; Bau einer Universal-Library; späte Entdeckung von UNKNOWN-/Fork-Problemen; manuelle Driftkontrolle ohne Tool.

**Belastbare Kernaussage:**

> Der größte Zeitgewinn entstand nicht durch eingesparte Schreibarbeit, sondern durch die Reduktion des Entscheidungsraums und die Vermeidung unnötiger Refactorings.

**ESTIMATE:** UNKNOWN (keine Arbeitszeitprotokolle im Repo).

---

## 15. Vorher / Nachher

| Vor Phase 7 | Nach Phase 8 |
|-------------|--------------|
| Kopien teilweise ohne formalen Pin | kontrollierte Consumer + Manifest-Pin |
| manuelle Sync-Prozesse | `check` / `sync` |
| historische Stände schwer unterscheidbar | Klassifikation BASE_SYNC / FORK / GENERATED / UNKNOWN |
| Drift teilweise implizit | maschinenprüfbar |
| Forks nur durch Wissen geschützt | explizit + Sync-Schutz |
| Generated Files teils wie Source | Generator als SoT |
| HubClient-Duplikation undifferenziert | Familienmodell H1/H2/H3 |
| pack_ui mehrfach kopiert | zentraler Core + 13 Wrapper |
| Architekturentscheidungen verteilt | auditierbare Entscheidungsbasis (Phase 7+8 Docs) |

---

## 16. Dauerhafte Fähigkeiten

1. **Drift Detection** — `hub_base_vendor_sync.py check`, `pack_ui_check.py`  
2. **Reproduzierbare Vendor-Synchronisation** — pin + BASE_SYNC only  
3. **Explizite Fork-Semantik** — INTENTIONAL_FORK nie überschrieben  
4. **Reproduzierbares UI-Packing** — `mtime=0` im Core (bestehende Header: bewusste spätere Regen)  
5. **Klare SoT-Grenzen** — Base / Wrapper-Config / Generated  
6. **Weniger manuelle Pflege** — ein Algorithmus statt N Kopien  
7. **Sicherere zukünftige Änderungen** — UNKNOWN ist sichtbar  
8. **Grundlage für neue ESP32-Projekte** — Muster Manifest + check, nicht Trial-and-Error  

> Neue Projekte müssen nicht mehr dieselben Architekturentscheidungen erneut durch Trial-and-Error treffen.

---

## 17. technology-audit als Multiplikator

```text
technology-audit
        ↓
Evidenz (FACT / INFERENCE / UNKNOWN / REJECTED)
        ↓
Architektur-Audit (Phase 7)
        ↓
Priorisierung (P0/P1)
        ↓
gezielte Implementierung (Phase 8)
        ↓
automatisierte Validierung (check/sync/builds)
        ↓
weniger unnötige Änderungen
```

| Ohne Audit | Mit Audit |
|------------|-----------|
| Ähnlichkeit erkannt → zusammenführen → testen → Probleme → zurückbauen | Ähnlichkeit erkannt → Evidenz prüfen → klassifizieren → Gegenargumente → nur geeignete Konsolidierung |

Das ist der methodische Gewinn.

---

## 18. Abschlussbewertung

| Dimension | Bewertung |
|-----------|-----------|
| Architekturqualität | klar geschichtet (SoT / Fork / Generated / UNKNOWN) |
| Wartbarkeit | Sync/Check statt manueller rsync-Disziplin allein |
| Reproduzierbarkeit | Pins + Manifeste + pack_ui mtime=0 |
| Drift-Sicherheit | maschinenprüfbar für kontrollierte Consumer |
| Risiko der Konsolidierung | bewusst niedrig gehalten (Option A HubClient; keine Mega-Lib) |
| verbleibende Schulden | Analyzer UNKNOWN, Classic HardwareInfo, H2-Varianten, UiPagesGz Regen |
| Nutzen des Audit-Ansatzes | Entscheidungsraum reduziert; Overengineering vermieden |

Phase 8 ist **abgeschlossen**, obwohl UNKNOWNs bestehen:

> UNKNOWN ist jetzt ein kontrollierter Zustand und kein verstecktes Problem.

---

## 19. Empfehlungen nach Phase 8

Keine neue künstliche Phase. Maximal langfristig:

1. **Einmalige** Regenerierung der `UiPagesGz*` mit dem reproduzierbaren Core (`mtime=0`), als eigener bewusster Commit.  
2. Gezielter Review der Analyzer-UNKNOWN-Dateien (D-022 / Lifecycle), nicht Blind-Sync.  
3. Neue Consumer nur über Manifest + `check`/`sync` anbinden.  
4. Weitere Konsolidierung nur bei realem Wartungsdruck — nicht prophylaktisch.  
5. Kein Ausbau zu einer Universal-ESP32-Library ohne neue Evidenz.

> Phase 8 ist kein Startsignal für eine neue große Refactoring-Runde.

---

## 20. Kernaussage

> Phase 7 hat den technischen Entscheidungsraum bestimmt; Phase 8 hat nur die belegbar sinnvollen Teile konsolidiert. Das Ergebnis ist nicht eine maximal vereinheitlichte ESP32-Codebasis, sondern eine kontrollierte Architektur mit klaren SoT-Grenzen, expliziten Forks, maschinenprüfbarer Drift-Erkennung und deutlich geringerem Risiko für zukünftige Änderungen.

---

## 21. Abschluss-Check

- [x] Phase-7-Befunde aus Audit/Inventory wiedergegeben  
- [x] Phase-8-Schritte 2–4 nachvollziehbar  
- [x] technology-audit-Rolle konkret (Evidence ≠ Runtime; Epistemik; Korrelation)  
- [x] keine unbelegten Zeitersparniszahlen  
- [x] Änderungen vs. Nicht-Änderungen getrennt  
- [x] HubClient Option A korrekt  
- [x] pack_ui-Konsolidierung korrekt  
- [x] UNKNOWNs explizit erhalten  
- [x] keine neue Architekturphase erfunden  
- [x] Commit-IDs aus Git geprüft  
- [x] Aussagen an Repo-Evidenz gebunden  

Verwandt: [`ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md`](ESP32-FAMILY-TECHNICAL-ARCHITECTURE-AUDIT.md) · [`ESP32-FAMILY-TARGETED-CONSOLIDATION.md`](ESP32-FAMILY-TARGETED-CONSOLIDATION.md)
