# D-022 — Optional Module UI Tabs (1.12.0)

**Status:** accepted (lab-measured)  
**Repos:** `ESP32.esp-hub` (infra) · first consumer `esp32.wireguard`

## Entscheidung

`BaseModule` bleibt der Application-Contract (D-016). Erweiterung **minimal**:

| Stück | Rolle |
|-------|--------|
| `UiTab` | statischer Tab-Descriptor (`id`, `title`, `order`, optionale Pfade) |
| `BaseModule::uiTab()` | opt-in, default `false` |
| `GET /api/ui/tabs` | JSON-Liste aus `ModuleManager::buildUiTabsJson()` |
| Shell SPA | lädt Panel HTML + JS von Modul-Routen (`/ui/tab/<id>`, `/ui/tab/<id>.js`) |
| `WebSend` | PROGMEM HTML/JS(/gzip) Helper |

Kein separates Plugin-Framework, keine Reflection, keine Bundle-Registry in Flash außer den registrierten Modul-Pointern (bereits M10).

## Define-Semantik

- Modul-Code nur linken, wenn das Sketch ihn referenziert (`#if ESPHUB_ENABLE_…` + `modules().add`).
- Arduino kompiliert alle `src/**/*.cpp`; deaktivierte Module halten die TU leer (`#if` um Bodies) → Linker-GC entfernt ungenutzte Symbols sofern nicht referenziert.
- UI-Assets des Moduls liegen **nicht** in `web/index.html` der Base.

## Sicherheit

`appendStatusJson` bleibt explizit modulverantwortlich — kein generisches Config-Dump. WireGuard-Keys nie über Status.

## Messung (Arduino-cli, min_spiffs, 2026-11-27)

Siehe `docs/update/MODULE_UI_FLASH_BUDGET.md`.
