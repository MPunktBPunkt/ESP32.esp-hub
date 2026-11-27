# M12 — System Lifecycle + Fsm<>

**FW:** 1.11.0  
**ADRs:** D-004, D-005, D-015, **D-021**

## Ziel

Den in D-004 benannten **Application Lifecycle State** als typisierte, beobachtbare Schicht einführen und das wiederkehrende `setState`/`stateName`/`age`-Idiom für Projekt-FSMs standardisieren — ohne Domain-Graphen (BLE, MSC, …) in den Core zu ziehen.

## Deliverables

| Pfad | Rolle |
|------|--------|
| `src/core/Lifecycle.h/.cpp` | `SystemState` + `allowOta()` + Statusfelder |
| `src/core/Fsm.h` | Header-only Helper für Modul-/Domain-FSMs |
| `AppCore` / `NetworkWifi` / `OtaService` / `Recovery` / `WebUi` | Verdrahtung |
| `ExampleUptimeModule` | Mini-Demo `Fsm<Phase>` |

## SystemState

```text
Boot → WifiConnecting → [WifiPortal] → WifiUp → ServicesUp → Ready
                                              ↘ Degraded ⇄ Ready
Ready/Services → Ota → Ready|Degraded|Recovering
any → Recovering (vor ESP.restart via Recovery)
```

## Status (additiv, D-014)

`/api/status`: `sysState`, `sysStateAgeMs`  
Nicht im Heartbeat-Register.

## OTA-Gate

`Lifecycle::setAllowOta(fn)` — Default erlaubt. Hub-`otaUrl` wird deferred (URL bleibt), solange `allowOta()` false. Web-Upload ist lokal und ungehindert.

## Abgrenzung (D-004)

| Schicht | Beispiel |
|---------|----------|
| SystemLifecycle | `SystemState::Ready` |
| Operation | `OtaService::State`, BLE-Link |
| Checkpoint | Wifi/Web/Hub/Ota enter/leave |
| ProgressWatch | Heartbeat/OTA Stall |

## Acceptance

- [ ] Compile ESP32 + ESP32-S3
- [ ] `/api/status` enthält `sysState`/`sysStateAgeMs` nach Boot (`ready`)
- [ ] Portal-Pfad setzt kurz `wifi_portal` (Serial/`[SYS]`)
- [ ] Hub-OTA mit Deny-Hook → Log `[OTA] deferred`, kein Flash
- [ ] Example-Modul (Flag): `examplePhase` / `examplePhaseAgeMs`
