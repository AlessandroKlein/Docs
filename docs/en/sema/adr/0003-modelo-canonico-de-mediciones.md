---
tags:
  - sema
  - adr
  - data
---

# 0003. Canonical measurement model with quality flags

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decisions:** D-0007, D-0026, D-0028, D-0044, D-0056

## Context

Each sensor delivers data in its own shape (a temperature float, three PM
particles, a pulse counter). If every consumer —storage, API, publishers,
dashboard— read the driver format, adding a sensor would require touching all
of them. Moreover, the system needs to distinguish "no data" from "data is
stale" or "out of range".

## Decision

A **single representation** of the measurement, the *Canonical Model*
(D-0007, D-0044), shared by acquisition, calibration, storage, API and
publishers:

```cpp
// include/core/Measurement.hpp
struct Measurement {
  String stationId, sensorId, channelId, measurement, unit;
  float value;
  Quality quality;
  uint32_t sequence, timestamp;
};
```

- **D-0028** — stable identity: station, device, sensor and channel.
- **D-0026 / D-0056** — every measurement carries a **Quality Flag**, with 8
  fixed values:
  `VALID`, `INVALID`, `STALE`, `TIMEOUT`, `OUT_OF_RANGE`, `CALIBRATION_ERROR`,
  `COMMUNICATION_ERROR`, `SENSOR_DISCONNECTED`; `qualityName()`/`parseQuality()`
  serialize and deserialize, and `UNKNOWN` is returned for an unrecognized value.
- Equivalent JSON in the API:

```json
{ "sensor_id": "EXT", "channel_id": "temperature", "measurement": "temperature",
  "value": 24.7, "unit": "degC", "quality": "VALID", "sequence": 1234,
  "timestamp": 1790000000 }
```

## Consequences

- ✅ A new sensor only implements `measure(Measurement out[], uint8_t max)`; no
  need to touch storage, API or publishers.
- ✅ `quality` travels to JSON: dashboard and central can discard data.
- ✅ **Derivation** also produces `Measurement` with `sensorId = "DERIVED"`
  (see ADR 0005).
- ⚠️ RAM/CPU cost: 5 `String` per measurement and copies by value
  (`std::vector<Measurement>`), sensitive on a 4 MB ESP32.
- ⚠️ `timestamp` is real **UTC** epoch since v1.114.0: `nowEpoch()`
  (`include/core/Time.hpp`) uses `time()` if NTP synchronized and falls back to
  `millis()/1000` if not; events use `timestampMs` (monotonic millis) and not
  epoch.
- ⚠️ Of the 8 flags, only **3** are generated today: `VALID`,
  `COMMUNICATION_ERROR` (BMP280, SHT31, BH1750 with invalid reading) and
  `SENSOR_DISCONNECTED` (BH1750 and DS18B20 disconnected). `INVALID`, `STALE`,
  `TIMEOUT`, `OUT_OF_RANGE` and `CALIBRATION_ERROR` are defined but no driver
  emits them.

## See also

- [Decisions](../Decisiones.md) · [Enumerations and types](../Enumeraciones-y-tipos.md) ·
  [Derived magnitudes](../Magnitudes-derivadas.md) · [Storage and history](../Almacenamiento-e-historico.md)
