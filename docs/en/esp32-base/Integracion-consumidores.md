---
tags:
  - esp32-base
  - integration
---

# Consumer Integration

> **Type:** Guide | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

## 1. File Checklist

The Base package contains `library.json`, `include/base/`, `include/core/`, `src/core/`, and
the configuration template. The project must provide:

```text
include/hw/HwProfile.hpp
include/core/Version.hpp
include/config_master.h
```

Never copy those three concrete files into Base to resolve a collision.
`include/config_master.h.template` is the template maintained by Base.

## 2. Dependency and Resolution

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

`library.json` declares the ArduinoJson, WebSockets, PubSubClient, ModbusMaster, RadioLib,
and expander/ADC library dependencies. They do not need to be duplicated merely because
they are transitive dependencies; the consumer does declare dependencies for its own drivers.

The `build.flags = "-I$PROJECT_DIR/include"` flag is part of the visibility contract.

## 3. Macro Boundary

A project with its own flags can retain them:

```cpp
// En el HwProfile.hpp del consumidor, antes de defaults Base
#ifndef BASE_USE_WEB
#define BASE_USE_WEB MI_PROYECTO_USE_WEB
#endif
#ifndef BASE_BOARD_ID
#define BASE_BOARD_ID MI_PROYECTO_BOARD_ID
#endif
```

SEMA does this for `SEMA_*` and adds preprocessor errors if web/Ethernet diverge.
Do not introduce `SEMA_*` aliases in Base code.

## 4. Hooks and Object Ownership

- `createSensor` returns a `Sensor*` compatible with the manager's administration.
- `getForecast` returns an `IForecast*` instance with sufficient lifetime for the entire Core.
- JSON callbacks return a `String` with the document expected by the endpoint.
- `windNorthJson`/`windResistorsJson` also set the HTTP `status`.
- `periodicHourly` performs domain maintenance every hour.
- Modules registered with `registerModule(Module&)` must outlive the registry.

Do not capture references to temporary configurations or return pointers to stack objects.

## 5. Configuration

`ConfigManager::applyJson()` validates and applies transactionally; the overload with
`errorOut` returns the reason. `migrate()` is used for supported earlier schemas.

When extending `Config` or JSON:

1. Keep explicit defaults.
2. Serialize and deserialize in both directions.
3. Add migration if the schema changes.
4. Test missing/unknown keys and persistence errors.
5. Update backup, web, and documentation.

## 6. Minimum Consumer Validation

```bash
pio run -e mi_board -j 1
pio test -e mi_board --without-uploading --without-testing
pio pkg list -e mi_board
```

Additionally:

- Build with web on/off.
- Build LAN8720A/W5500 if Ethernet is used.
- Build with opposing expansions to detect ignored flags.
- Review version and board in strings or in `GET /api/v1/system` when hardware is available.
- Do not claim test execution if only `--without-testing` was used.

## 7. Base Packaging

```bash
pio pkg pack . -o dist/ESP32-Base-0.14.1.tar.gz
```

Inspect the tar:

```text
Debe contener:  include/base/**, src/core/EthernetManager.cpp
No debe contener: include/core/Version.hpp, include/hw/HwProfile.hpp,
                  include/config_master.h
```

## 8. SEMA Example

SEMA 1.117.0 registers all its hooks in `src/core/SemaGlue.cpp`, retains its drivers and
`DerivedCalculator`/`ForecastEngine` classes, and consumes Base 0.14.1. Its boundary
documentation is in [ADR 0015](../sema/adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).
