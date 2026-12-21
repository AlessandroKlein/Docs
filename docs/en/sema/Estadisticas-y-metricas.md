---
tags:
  - sema
  - metrics
---

# Statistics and metrics

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Two families of metrics: the **project** metrics (code size, releases, artifacts) and those **exposed by the firmware at runtime** for monitoring and diagnostics.

## 1. Project metrics (v1.103.0)

| Metric | Value |
|---------|-------|
| Firmware version | `1.117.0` |
| Hardware revision | `rev0` |
| `SEMA_CONFIG_SCHEMA_VERSION` | `1` |
| `SEMA_PROTOCOL_VERSION` | `1` |
| Development range | `v0.1.0` (2026-10-03) → `v1.103.0` (2026-10-08) |
| CHANGELOG entries | 160 |
| Semver tags / releases on GitHub | 159 / 159 |
| Code files (`.cpp`/`.h`/`.hpp`) | 111 (112 counting `include/README`) |
| Lines of code | 10 952 (10 989 counting `include/README`) |
| Registered HTTP routes | 53 |
| Sensor models | 17 |
| PlatformIO environments | 10 (`esp32doit-devkit-v1`, `esp32-s3-devkitc-1`, `esp32-c6-devkitc-1`, `esp32-c3-devkitm-1`, `esp32-s2-saola-1`, `esp32-wroom-32u`, `demo`, `esp32-wroom-w5500`, `esp32-wroom-32u-32mb`, `esp32-wroom-pcb-w5500`) |

> The repository advances at a pace of one release per logical increment: almost every
> relevant commit generates a version, tag, and release (see [Versioning](VERSIONADO.md)).

## 2. Code size by area

| Area | Files | Lines |
|------|:--------:|-------:|
| Core (`src/core/*.cpp` + `include/core/*.hpp`) | 40 | 3 042 |
| Web and dashboard (`core/web`) | 3 | 4 205 |
| Sensors (`core/sensors`) | 41 | 1 955 |
| Storage (`core/storage`) | 5 | 462 |
| Derived magnitudes (`core/derived`) | 4 | 400 |
| Events and alarms (`core/events`, `core/alarms`) | 5 | 268 |
| Publishers (`core/publishers`) | 7 | 234 |
| Network (`core/network`) | 2 | 124 |
| Runtime (`core/runtime`) | 2 | 68 |
| Hardware profile (`include/hw`) | 1 | 176 |
| `src/main.cpp` | 1 | 18 |
| **Total** | **111** | **10 952** |

Largest files (lines):

| File | Lines | What it contains |
|---------|-------:|--------------|
| `src/core/web/HttpServer.cpp` | 2 637 | Web server, 53 routes, dashboard and embedded config pages |
| `src/core/ConfigManager.cpp` | 483 | Defaults, parsing, serialization, validation and schema |
| `src/core/SemaCore.cpp` | 392 | Startup, tasks, measurement loop, pruning and aggregation |
| `src/core/storage/HistoryStore.cpp` | 304 | JSONL history, rotation, retention and aggregates |
| `include/core/ConfigManager.hpp` | 269 | Configuration structures (source of JSON keys) |
| `src/core/derived/DerivedCalculator.cpp` | 224 | Derived magnitude formulas |

## 3. Firmware artifacts

`firmware_manifest.json` publishes a binary per board with its SHA-256:

| Board | Chip | Flash | `firmware.bin` |
|-------|------|:-----:|---------------:|
| `esp32-wroom-4mb` | ESP32 | 4 MB | 1.390 MB |
| `esp32-s3-8mb` | ESP32-S3 | 8 MB | 1.335 MB |
| `esp32-c6-8mb` | ESP32-C6 | 8 MB | — |
| `esp32-c3-4mb` | ESP32-C3 | 4 MB | — |
| `esp32-s2-4mb` | ESP32-S2 | 4 MB | — |

Partitions (`partitions_4mb.csv`, 4 MB): `nvs` 0x5000 · `otadata` 0x2000 · `app0` 0x1C0000 · `app1` 0x1C0000 · `spiffs` 0x70000.

**Actual build of `esp32doit-devkit-v1` (v1.103.0, 2026-10-08):**

| Metric | Value |
|---------|-------|
| Flash (app) | 1 450 949 B of 1 835 008 B → **79.1 %** |
| Static RAM | 56 136 B of 327 680 B → **17.1 %** |
| Free flash in `app0` | ≈ 384 KB |
| Build time | 38.99 s |

> The values of ≈63 % / ≈16 % cited in `docs/GUIA.md` correspond to a previous revision
> : the current measurement is the one above. Details are in
> [Performance and memory](Rendimiento-y-memoria.md).

## 4. Runtime metrics

### 4.1 `GET /api/v1/diagnostics`

| Metric | Description |
|---------|-------------|
| `firmware` | Firmware version |
| `hw` | Hardware revision |
| `uptime_s` | Seconds powered on |
| `free_heap` | Free heap (bytes) |
| `reset_reason` | Code of the last reset cause (`esp_reset_reason()`) |
| `health` | Aggregated health status |
| `history.entries` / `history.max` | Current entries and history limit |
| `tasks` | Tasks registered in the `Scheduler` |
| `modules` | Registered modules |
| `events` | In-memory events |
| `i2c_devices[]` | Detected I²C devices (address + suggested model) |

### 4.2 `GET /api/v1/health`

| Metric | Description |
|---------|-------------|
| `status` | `HEALTHY` · `DEGRADED` · `ERROR` |
| `uptime_s` | Uptime |
| `free_heap` | Free heap |
| `sensors.total` | Registered sensors |
| `sensors.online` | Responding sensors |
| `sensors.error` | Sensors with error (`total − online`) |

### 4.3 Health status (`HealthMonitor`)

| Status | Criterion |
|--------|----------|
| `HEALTHY` | Heartbeat up to date and all sensors online |
| `DEGRADED` | Some sensor offline or delayed heartbeat |
| `ERROR` | Lost heartbeat (lockup) or critical failure |

### 4.4 Reset causes (`esp_reset_reason()`)

| Code | Meaning |
|:------:|-------------|
| 1 | Power-on |
| 2 | External reset (EN pin) |
| 3 | Software reset (`ESP.restart()`) |
| 4 | Exception / panic |
| 5 | Interrupt watchdog |
| 6 | Task watchdog |
| 7 | Other watchdog |
| 8 | Deep-sleep wake |

### 4.5 Power profiles (`PowerManager`)

| Profile | API name |
|--------|------------------|
| Performance | `performance` |
| Normal (default) | `normal` |
| Low power | `low_power` |
| Ultra low power | `ultra_low_power` |

## 5. System limits

| Limit | Value | Source |
|--------|-------|--------|
| History entries | 10 000 by default (`maxEntries_`) | `HistoryStore.hpp` |
| `EventLog` entries | 100 by default | `EventLog.hpp` |
| History retention | `storage.retention_days` (0 = disabled) | `SemaCore`, `HistoryStore` |
| Historical aggregation | buckets of 3 600 s invoked from `SemaCore` | `SemaCore.cpp` |
| Configuration JSON document | up to 16 384 B (`DynamicJsonDocument`) | `ConfigManager.cpp` |
| Web session | 3 600 000 ms (1 h, sliding) | `HttpServer.cpp` |
| Login rate limit | 5 attempts / 60 s | `HttpServer.cpp` |
| MCP23017 channels | 16 (2 ports × 8) | `ConfigManager.hpp` (`pinModes[16]`) |
| 74HC595 outputs | 8 per IC | `ConfigManager.hpp` (`pinModes[8]`) |
| Wind vane table | 8 resistors | `ConfigManager.hpp` (`windResistors[8]`) |
| MAX14830 UART ports | 4 (0–3) | `ConfigManager.hpp` (`uartPort`) |

## 6. Typical usage

```bash
curl http://sema-001.local/api/v1/diagnostics
curl http://sema-001.local/api/v1/health
curl http://sema-001.local/api/v1/system
```

---

## See also

- [Performance and memory](Rendimiento-y-memoria.md) · [Diagnostics and health](Diagnostico-y-salud.md)
- [CHANGELOG](CHANGELOG.md) · [Change log](Registro-de-cambios.md) · [Evolution](Evolucion.md)
