# Module UI Flash/RAM Budget (lab build)

**Datum:** 2026-11-27  
**Toolchain:** arduino-cli · esp32 core 3.3.x · `PartitionScheme=min_spiffs`  
**Klassifikation:** gemessene Build-Zahlen = `FACT` (dieser Host); Heap/`minHeap` runtime separat.

OTA-App-Slot ≈ **1966080 B** (1920 KiB).

## Builds

| ID | Beschreibung | Target | Sketch (B) | Globals (B) | App `.bin` (B) |
|----|--------------|--------|------------|-------------|----------------|
| A₀ | esp-hub-base **1.11.1** (vor D-022) | esp32 | 1224660 | 54248 | 1224816 |
| A | base **1.12.0** Shell+UiTab infra, **keine** Module | esp32 | 1226724 | 54248 | 1226880 |
| A | base **1.12.0** Shell+UiTab infra, **keine** Module | esp32s3 | 1209247 | 52132 | (build out) |
| C | A + `ESPHUB_ENABLE_TEST_MODULE=1` | esp32 | 1230064 | 54248 | 1230208 |
| D | esp32.wireguard **0.2.0** (WG-Modul + Tab assets) | esp32 | 1245008 | 54560 | ~1245168 |
| D | esp32.wireguard **0.2.0** | esp32s3 | 1227319 | 52444 | *(out)* |
| E | esp32.wireguard **0.3.0** (blob NVS + obfuscation) | esp32 | 1248024 | 54560 | 1248176 |
| E | esp32.wireguard **0.3.0** | esp32s3 | 1230259 | 52444 | 1230400 |
| F | esp32.wireguard **0.4.0** (+ trombik/esp_wireguard v0.9.0) | esp32 | 1270552 | 56136 | 1270704 |
| F | esp32.wireguard **0.4.0** | esp32s3 | 1251891 | 54020 | 1252032 |

## Deltas (esp32)

| Δ | Bedeutung | Flash Sketch | RAM Globals |
|---|-----------|--------------|-------------|
| **ΔB** = A − A₀ | Infrastruktur (Shell-Loader, `/api/ui/tabs`, UiTab) | **+2064 B (~2.0 KiB)** | **0** |
| **ΔC** = C − A | Testmodul | **+3340 B (~3.3 KiB)** | **0** |
| **ΔD** = D − A | WireGuard-Modul (vs Base ohne Module) | **+18284 B (~17.9 KiB)** | **+312 B** |
| **ΔE** = E − D | Storage-Blob + Obfuscation | **+3016 B (~2.9 KiB)** | **0** |
| **ΔF** = F − E | Δ real WireGuard stack (trombik v0.9.0) | **+22528 B (~22.0 KiB)** | **+1576 B** |
| **ΔF_total** = F − A | Modul+Storage+Stack vs Base 1.12 | **+43828 B (~42.8 KiB)** | **+1888 B** |

## Bewertung

- Infrastrukturkosten **ΔB ≈ 2 KiB** sind für den OTA-Slot unkritisch.
- Deaktiviertes Testmodul: Sketch referenziert die Klasse nicht → kein ΔC.
- Derived A/B-Nodes ohne AppCore/ModuleManager: unverändert (kein Zwang zum Sync).
