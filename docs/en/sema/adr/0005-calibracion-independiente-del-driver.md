---
tags:
  - sema
  - adr
  - sensors
---

# 0005. Driver independent calibration

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Source decision:** D-0025, D-0055

## Context

Each real sensor has its own error: an ADC offset, a different resistive divider,
a valid bounded range. If the correction lives inside the driver, calibrating forces
recompile and maintain one variant of code per installation; In addition, two units
of the same model need different corrections.

## Decision

Calibration lives in the **logical channel configuration**, not in the driver
(D-0025, D-0055). The framework supports `offset`, `gain`, multipoint calibration,
curve/polynomial, limits (`min`/`max`) and filters, and is saved next to the channel.

```cpp
// include/core/ConfigManager.hpp
struct CalibrationSpec {
  String sensorId, channelId;
  float gain = 1.0f, offset = 0.0f;
  bool hasRange = false;
  float min = 0.0f, max = 0.0f;
};
```

The application is by key `sensorId:channelId` on each newly created `Measurement`
measured (`SensorManager::readAll()`, `src/core/sensors/SensorManager.cpp` §31-35), and
reconfigure **without reboot** with `SemaCore::applyCalibrations()`.

## Consequences

- ✅ Calibrating a station is editing `calibrations[]` and applying (or using the web); I don't know
  recompile or touch the driver.
- ✅ The drivers remain simple and generic: they report the raw value converted to
  canonical unity.
- ✅ Default: if `calibrations[]` is empty, gain 1, offset 0 and range are applied
  `−40…85` to `EXT:temperature` and `INT:temperature`
  (`src/core/SemaCore.cpp` §227-251).
- ⚠️ `calibration.multipoint` and `curva/polinómica` are specified but **not
  implemented**: `Calibration` (`include/core/Calibration.hpp`) only has
  `gain`/`offset`/`hasRange`/`min`/`max`.
- ⚠️ **wind** calibration is a separate case: the WH-SP-WD weathervane is solved
  with table `system.wind_resistors[8]` + `wind_rpull` + `wind_north_offset`
  (`DerivedCalculator`), not with `calibrations[]`.

## See also

- [Decisions](../Decisiones.md) · [Calibration](../Calibracion.md) ·
  [Derived magnitudes](../Magnitudes-derivadas.md) · [Sensors](../Sensores.md)
