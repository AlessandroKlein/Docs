---
tags:
  - sema
  - adr
  - sensors
---

# 0014. Installable modules, driver selection, and discovery

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decisions:** D-0029, D-0043, D-0058, D-0060

## Tracking in 1.117.0

`SemaGlue.cpp` registers `SensorModule` and `PublishersModule` in `ModuleRegistry`. This
exercises the actual lifecycle, not dynamic binary loading. MCP23S17, MAX14830,
SC18IS602B, and 74HC165 cascade have managers in Base 0.14.1.

## Context

A system that will grow with new sensors and buses needs clear rules to
(a) incorporate third-party code without polluting the core, (b) add optional
functionality without recompiling the Core every time, and (c) know what is
connected without the user declaring every device by hand.

## Decision

1. **D-0029 / D-0060 — Installable/enableable modules** with lifecycle
   `AVAILABLE → INSTALLED → CONFIGURED → ENABLED → RUNNING`, and error states
   `INSTALL_ERROR`, `CONFIG_ERROR`, `RUNTIME_ERROR`, `UPDATE_ERROR`. Each module
   communicates its capabilities and resources to the Core.
2. **D-0043 — Driver selection policy**: prefer official ESP-IDF drivers when
   they exist; encapsulate external drivers behind the SEMA interface.
   **No external library pollutes the Core.**
3. **D-0058 — Sensor discovery**: I²C and 1-Wire offer discovery when
   the protocol allows it; analog and GPIO require explicit configuration.

Verifiable implementation:

- `Module` (`include/core/Module.hpp`) defines `id()`, `version()`, `install()`,
  `configure()`, `enable()`, `start()`, `loop()`, `stop()`, `disable()`, and `state()`;
  `ModuleRegistry` ensures unique IDs and `enableAll()` traverses the full cycle for
  modules in `Available`.
- `I2cScanner::scan()` sweeps addresses `0x01…0x7E` at boot and suggests
  model by address; the result is printed to serial and exposed in
  `GET /api/v1/diagnostics` (`i2c_devices`).
- `SemaSensorFactory::create()` maps the config `model` to a driver; an
  unknown model returns `nullptr` and is reported over serial.
- `SEMA_DEMO=1` simulates catalog and measurements without hardware.

## Consequences

- ✅ External drivers live encapsulated: the Core only sees `Sensor`, `Publisher`,
  `Module`, and `Storage`.
- ✅ Adding a sensor extends the `SemaSensorFactory` catalog and hooks (see
  [Development Guide](../Guia-de-desarrollo.md)).
- ✅ I²C discovery suggests `BH1750` (0x23), `AHT20` (0x38/0x39),
  `SHT31/HTU21D` (0x40), `SHT40/SHT3x` (0x44/0x45), `AM2320` (0x5C), `SCD30` (0x61),
  `SCD40/SCD41` (0x62), `MPU6050/DS3231` (0x68), and `BME280/BMP280` (0x76/0x77).
- ✅ `SensorModule` and `PublishersModule` use the real `ModuleRegistry` lifecycle.
  Dynamic binary loading, uninstallation, and external permissions remain out of scope.
- ⚠️ Discovery is **I²C only**: no 1-Wire discovery (DS18B20 enumerates bus
  devices but does not self-register) nor Modbus discovery.
- ⚠️ The `address` field in `sensors[]` is parsed but **not used**: `SemaSensorFactory`
  does not pass it to drivers, which remain with their library's default address.

## See also

- [Decisions](../Decisiones.md) · [Modules and lifecycle](../Modulos-y-ciclo-de-vida.md) ·
  [Sensors](../Sensores.md) · [Development Guide](../Guia-de-desarrollo.md)
