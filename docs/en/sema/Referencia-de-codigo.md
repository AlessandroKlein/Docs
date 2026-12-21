---
tags:
  - sema
  - reference
  - code
---

# Code Reference

> **Type:** Reference | **State:** Stable | **Date:** 2026-12-17 | **Firmware:** v1.117.0  
> **ESP32-Base:** v0.14.1

## 1. Responsibility Boundary

SEMA is an application that consumes ESP32-Base. The `base::` namespace identifies
infrastructure; `sema::` identifies the weather domain.

| Layer | Owner | Contents |
|---|---|---|
| Application | SEMA | `src/main.cpp`, `sema::registerDomainHooks()` |
| Domain | SEMA | Sensors, factory, derived calculations, forecasting, weather publishers |
| Identity/hardware | SEMA | `config_master.h`, `core/Version.hpp`, `hw/HwProfile.hpp` |
| Runtime/infrastructure | ESP32-Base | `SemaCore`, ConfigManager, Scheduler, EventBus, network, web, storage, rules |
| Generic drivers | ESP32-Base | Ethernet, Modbus, CAN, LoRa, Zigbee, RTC, ADC SPI, expanders |

The production dependency is:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

## 2. Entry Point

`src/main.cpp` executes:

```cpp
void setup() {
  sema::registerDomainHooks();
  base::SemaCore::instance().setup();
}

void loop() {
  base::SemaCore::instance().loop();
}
```

Both functions are inside `#ifndef PIO_UNIT_TESTING`. This lets `test_build_src=true`
compile the production code without duplicating `setup()`/`loop()` in the Arduino runners.

## 3. Current SEMA Tree

```text
include/
├── config_master.h
├── core/
│   ├── Version.hpp
│   ├── BoardProfile.hpp
│   ├── SemaGlue.hpp
│   ├── SensorModule.hpp
│   ├── PublishersModule.hpp
│   ├── derived/DerivedCalculator.hpp
│   ├── prediction/ForecastEngine.hpp
│   ├── publishers/WeatherPublishers.hpp
│   └── sensors/
│       ├── SemaSensorFactory.hpp
│       ├── SemaLocalSensorFactory.hpp
│       ├── SensorFlags.hpp
│       ├── I2cScanner.hpp
│       └── <drivers>.hpp
└── hw/HwProfile.hpp

src/
├── main.cpp
└── core/
    ├── SemaGlue.cpp
    ├── derived/DerivedCalculator.cpp
    ├── prediction/ForecastEngine.cpp
    └── sensors/
        ├── SemaSensorFactory.cpp
        ├── SemaLocalSensorFactory.cpp
        ├── I2cScanner.cpp
        └── <drivers>.cpp

test/
├── test_derived_calculator/test_main.cpp
├── test_forecast/test_main.cpp
└── test_sensor_factory/test_main.cpp
```

There is no active SEMA copy of `SemaCore`, `ConfigManager`, `HttpServer`,
`HistoryStore`, or `EthernetManager`: they are included from Base.

## 4. Domain Bridge

`src/core/SemaGlue.cpp` populates `base::coreHooks()`:

| Hook | SEMA implementation |
|---|---|
| `createSensor` | Creation through `SemaSensorFactory`/local factory |
| `registerDefaultSensors` | Initial catalog and PCB sensors |
| `registerDefaultRules` | Initial weather rules |
| `registerDefaultCalibrations` | Initial calibrations |
| `derivedConfigure` | Configures `DerivedCalculator` |
| `computeDerived` | Calculates derived quantities |
| `forecastAddSample` | Feeds `ForecastEngine` |
| `getForecast` | Exposes `base::IForecast` |
| `periodicHourly` | Domain persistence/hourly tasks |
| `domainInit` | Specific scanning and initialization |
| `sensorCatalogJson`, `measurementLabelsJson` | Web catalog and labels |
| `sensorsJson`, `forecastJson` | Domain responses |
| `windNorthJson`, `windResistorsJson` | Wind vane calibration |

Consuming all hooks prevents Base from needing to know sensor models or weather formulas.

## 5. Active Domain

### `SemaSensorFactory`

- Validates individual specs and incompatible groups.
- Uses `SEMA_USE_SENSOR_*` flags; ADC and PCNT depend on
  `SEMA_USE_SENSOR_ADC`/`SEMA_USE_SENSOR_PCNT`.
- Generates the web catalog without turning display labels into compile-time conditions.
- `SemaLocalSensorFactory` retains local driver creation where appropriate.

### `DerivedCalculator`

- The only active derived engine.
- Calculates weather quantities, converts units, and propagates `Quality`.
- `rain_accumulated` adds increments, not the counter's accumulated total on every cycle.

### `ForecastEngine`

- Implements `base::IForecast`.
- Accepts temperature, humidity, pressure, wind (speed/direction), rain, CO₂,
  PM2.5, and PM10.
- Receives samples through a hook and is persisted during the hourly job.

### Modules

`SensorModule` and `PublishersModule` implement the `base::Module` contract and register
with `ModuleRegistry`. The interface supports `Available`, `Installed`, `Configured`,
`Enabled`, `Running`, `Disabled`, and `Uninstalled` states and errors; it does not imply
dynamic binary loading at runtime.

## 6. Build Identity and Configuration

`include/core/Version.hpp` sets `SEMA_FW_VERSION="1.117.0"` and exports versions to Base.
`include/hw/HwProfile.hpp`:

1. Includes `config_master.h`.
2. Resolves the board and `SEMA_*` defaults.
3. Exports `BASE_*` macros only if they do not already exist.
4. Checks web/Ethernet consistency and single PHY selection.

This keeps the `SEMA_USE_*` flags for users without requiring them to migrate to another name.

## 7. Consumed Base Infrastructure

| API | Responsibility |
|---|---|
| `base::SemaCore` | Setup/loop, apply*, service accessors |
| `base::ConfigManager` | JSON, validation, migration, and rollback |
| `base::SensorManager` | Registration/reading/calibration and measurement vector |
| `base::HistoryStore` | LittleFS/Flash/SD, rotation, aggregation, and pruning |
| `base::HttpServer` | Dashboard, REST, WebSocket, RBAC, and OTA |
| `base::PowerManager` | Profiles, wake sources, and deep sleep |
| `base::EthernetManager` | LAN8720A/W5500; implementation in Base 0.14.1 |
| `base::RtcManager` | DS3231/DS3234/PCF2129/DS1305/DS1302 |
| `base::AdcSpiManager` | MCP3008/MCP3208 |
| `base::Mcp23s17Manager` | SPI GPIO, IRQ, and multi-chip |
| `base::ShiftRegisterManager` | 74HC595 and 74HC165 cascade |

The signatures are documented in [ESP32-Base: API and modules](../esp32-base/API-y-modulos.md).

## 8. Removals in 1.117.0

| Removed | Replacement / reason |
|---|---|
| `include/core/prediction/Forecast.hpp`, `src/core/prediction/Forecast.cpp` | `ForecastEngine` |
| `include/core/derived/DerivedEngine.hpp`, `src/core/derived/DerivedEngine.cpp` | `DerivedCalculator` |
| `src/core/EthernetManager.cpp` | `base::EthernetManager` implementation in Base |
| `unity_build.py`, `unity_build_full.py`, `build_response_file.py`, `src/unity_build.cpp` | Normal PlatformIO builds; no Unity generator |
| `gen_gridstack.py` | Gridstack was removed in 1.114.0 |
| Ignored local workflow without `jobs` | It was not functional CI |
| Obsolete scripts/notes/plans | Canonical documentation in Docs and ADR 0015 |

Old changelog entries may mention those files as a historical record; they are not
instructions to reintroduce them.

## 9. Tests

The existing suites cover `DerivedCalculator`, `ForecastEngine`, and `SemaSensorFactory`.
They compile and link in `esp32doit-devkit-v1` and ran on CP210x `COM4` with results
of 14/14, 13/13, and 3/3, respectively. The ten builds, V3/V4 checks, nine LittleFS
images, 19 binaries, and 18 OTA hashes are documented with observed commands and
results in [Testing and Validation](Pruebas-y-validacion.md).

## See Also

- [Architecture](Arquitectura.md) · [Development Guide](Guia-de-desarrollo.md)
- [DERIVED](DERIVED.md) · [FORECAST](FORECAST.md) · [SENSOR_FACTORY](SENSOR_FACTORY.md)
- [ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md)
