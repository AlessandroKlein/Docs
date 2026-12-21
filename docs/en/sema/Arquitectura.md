---
tags:
  - sema
  - architecture
---

# Architecture

> **Type:** Concept | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0  
> **Infrastructure:** ESP32-Base v0.14.1

## 1. Principle

> **Hardware defines capabilities. Web settings define how they are used.**

SEMA separates hardware, drivers, measurement model, infrastructure services and logic
meteorological. Rule D-0061 establishes the current property: Infrastructure base; SEMA
domain and identity/configuration.

## 2. Layers

```text
┌──────────────────────────────────────────────────────────────┐
│ SEMA — dominio meteorológico                                │
│ drivers · SemaSensorFactory · DerivedCalculator             │
│ ForecastEngine · WeatherPublishers · SemaGlue               │
├──────────────────────────────────────────────────────────────┤
│ base::CoreHooks — frontera de dominio                       │
├──────────────────────────────────────────────────────────────┤
│ ESP32-Base — infraestructura                                │
│ SemaCore · ConfigManager · Scheduler · EventBus             │
│ SensorManager · HistoryStore · RuleEngine · HttpServer      │
│ WiFi/Ethernet · publishers HTTP/MQTT · buses/expansores     │
├──────────────────────────────────────────────────────────────┤
│ Consumidor — identidad y hardware                           │
│ config_master.h · Version.hpp · HwProfile.hpp               │
├──────────────────────────────────────────────────────────────┤
│ Arduino-ESP32 · ESP-IDF · FreeRTOS · PlatformIO             │
└──────────────────────────────────────────────────────────────┘
```

The three headers of the consumer layer belong to SEMA. Base does not publish copies that
They may impose another version or board.

## 3. Boot and hooks

`src/main.cpp` registers the domain and delegates to Base:

```cpp
sema::registerDomainHooks();
base::SemaCore::instance().setup();
```

`base::coreHooks()` contains pointers for creating sensors, defaults, derivatives,
forecast, web JSON, weather vane and hourly tasks. Base invokes only the configured hooks;
Does not include weather drivers.

The main loop executes `base::SemaCore::instance().loop()`, scheduler, modules and
enabled services.

## 4. Data flow

```text
SensorManager.readAll()
       │ Measurement{sensor, channel, measurement, value, unit, quality, sequence}
       ▼
calibración por canal
       ▼
CoreHooks.computeDerived → DerivedCalculator
       ▼
       ├─ HistoryStore.append → LittleFS / Flash / SD
       ├─ CoreHooks.forecastAddSample → ForecastEngine
       ├─ PublisherManager.enqueue → HTTP / MQTT
       ├─ RuleEngine.evaluate → EventBus → EventLog
       └─ HttpServer.broadcastMeasurements → WebSocket
```

`DerivedCalculator` is the only active derivative motor. `ForecastEngine` implements
`base::IForecast`; `Forecast` and `DerivedEngine` legacy were removed.

## 5. Configuration and identity

- `ConfigManager` loads/validates/migrates/applies JSON and preserves rollback.
- `/config.json` resides in LittleFS; NVS saves small values.
- `Version.hpp` exports SEMA 1.117.0 to `BASE_FW_VERSION`.
- `HwProfile.hpp` first resolves SEMA and then exports `BASE_*`.
- The public `SEMA_USE_*` flags remain stable.

Hardware selection is not a collection of scattered local changes: each environment
choose a profile and a partition CSV. Optional capabilities are compiled based on
flags and are configured in runtime when the profile allows it.

## 6. Modular and PCB

| Mode | Flag | Behavior |
|---|---|---|
| Modular | `SEMA_PINS_FROM_FILE=0` | Configurable pins/buses within profile restrictions |
| Fixed PCB | `SEMA_PINS_FROM_FILE=1` | Profile enforces pins and reduces runtime editing |

C3/S2 compile without web/Ethernet and use ESP-NOW. W5500 profiles select a single
PHY. The WROOM PCB retains shared CS/IRQ and documented strapping exceptions; those
Electrical decisions are not rewritten in the Base abstraction.

## 7. Storage

| Service | Responsibility |
|---|---|
| `NvsStore` | Small keys and boot counter |
| `ConfigManager` | `/config.json` in LittleFS |
| `EventLog` | `/events.jsonl` in LittleFS |
| `HistoryStore` | `/history.jsonl` and `.agg` in LittleFS/Flash/SD |

`storage.backend` selects the history. LittleFS and Flash use the internal LittleFS API
in this version; SD card required enabled. Pruning is scheduled every hour.

## 8. Security and OTA

`HttpServer` implements key/session authentication and RBAC with four roles. OTA uses
A/B partitions, SHA-256 and, when public key and header are configured, ECDSA/P-256.
Local transport is still HTTP without native TLS.

## 9. Energy

`PowerManager` applies wake profiles and sources. After a reading, `SemaCore` enters
deep sleep if the profile is LowPower/UltraLowPower, it is not in AP, there are sensors and the
Duration is positive. Timer is fallback; `energy.rain_pin` adds rain wake.

## 10. Concurrency and failures

The scheduler coordinates periodic jobs and `HealthMonitor` records heartbeats.
`Watchdog` protects the loop. The design should not be interpreted as proof that each bus
uses a separate FreeRTOS task: the current implementation is the source.

Optional faults should not invalidate the entire model: a sensor may be left
offline, an SD may be missing and a publisher may have no destination. The internal history
allows operating without SD; local telemetry does not depend on the Internet.

## 11. What does not belong to current architecture

- `Forecast`/`DerivedEngine` legacy classes.
- Copy SEMA of `EthernetManager.cpp`.
- Gridstack and its generator.
- Unity generators/build workarounds.
- Concrete identity headers distributed by Base.
- Multistation Central Server within the firmware.

Historical ADRs explain decisions from their date; this page and
[Code reference](Referencia-de-codigo.md) describe the current implementation.

## See also

- [Modules and life cycle](Modulos-y-ciclo-de-vida.md) · [Diagrams](Diagramas.md)
- [Tasks and concurrency](Tareas-y-concurrencia.md)
- [ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md)
- [ESP32-Base: architecture](../esp32-base/Arquitectura.md)
