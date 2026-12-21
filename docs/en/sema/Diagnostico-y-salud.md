---
tags:
  - sema
  - diagnostics
  - health
---

# Diagnostics and health

> **Type:** API | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

This page documents what SEMA measures about its own health, which endpoints expose it, and how to interpret each field. The focus is on four endpoints: `/api/v1/health`, `/api/v1/diagnostics`, `/api/v1/system` and `/api/v1/capabilities`.

## 1. The four diagnostic endpoints

| Endpoint | Method | Authentication | JSON Buffer | Handler |
|----------|--------|---------------|-------------|---------|
| `/api/v1/health` | GET | **Not required** | 768 B | `HttpServer::onHealth()` — `HttpServer.cpp:1355` |
| `/api/v1/diagnostics` | GET | **Not required** | 1 024 B | `HttpServer::onDiagnostics()` — `HttpServer.cpp:2026` |
| `/api/v1/system` | GET | **Not required** | 2 048 B | `HttpServer::onSystem()` — `HttpServer.cpp:1401` |
| `/api/v1/capabilities` | GET | **Not required** | 1 024 B | `HttpServer::onCapabilities()` — `HttpServer.cpp:1988` |
| `/api/v1/status` | GET | **Not required** | 256 B | `HttpServer::onStatus()` — `HttpServer.cpp:1344` |
| `/api/v1/network` | GET | **Not required** | 384 B | `HttpServer::onNetwork()` — `HttpServer.cpp:2003` |
| `/api/v1/energy` | GET | **Not required** | 256 B | `HttpServer::onEnergy()` — `HttpServer.cpp:2017` |

⚠️ Security note: these four endpoints **do not call `webAuthed()`**. Anyone who reaches the device IP obtains status, diagnostics, identity, and capabilities without credentials, even with login configured. Other read-only endpoints (`/api/v1/gpio`) are also open, while write endpoints and those exposing keys (`/api/v1/config`) do require authentication. The `webAuthed()` criterion is: if `security.password` is empty, **everything** stays open.

## 2. `GET /api/v1/health`

Returns the aggregated health status plus the detail of watched tasks.

### 2.1 Response structure

```json
{
  "status": "HEALTHY",
  "uptime_s": 12345,
  "free_heap": 198456,
  "sensors": { "total": 6, "online": 6, "error": 0 },
  "tasks": [
    { "name": "core.heartbeat", "healthy": true },
    { "name": "sensors.read",   "healthy": true }
  ]
}
```

| Field | Source in code | Meaning |
|-------|---------------------|-------------|
| `status` | `HealthMonitor::status()` | `"HEALTHY"` \| `"DEGRADED"` \| `"ERROR"` |
| `uptime_s` | `HealthMonitor::uptimeSeconds()` = `(millis() - startMs_) / 1000` | Seconds since `health_.begin()`, not since actual power-on |
| `free_heap` | `ESP.getFreeHeap()` | Free heap at the moment of the response |
| `sensors.total` | `SensorManager::count()` | Registered sensors (includes those that never responded) |
| `sensors.online` | `SensorManager::onlineCount()` | Sensors whose `healthy()` returns `true` |
| `sensors.error` | `count() − onlineCount()` | Calculated in the handler, not an internal counter |
| `tasks[]` | `HealthMonitor::taskName(i)` + `taskHealthy()` | Up to 10 entries; `healthy` compares the last heartbeat against the timeout |

Note: `tasks[]` **does not include the timeout** nor the time since the last heartbeat. To know why a task appears as unhealthy, you need to know the code timeouts (30 s for `core.heartbeat`, 60 s for `sensors.read`; see [Tasks-and-concurrency](Tareas-y-concurrencia.md)).

### 2.2 Health states and their exact logic

`HealthMonitor::status()` (`src/core/HealthMonitor.cpp`, lines 67-81) evaluates in **this order** and returns the first one that is met:

| Order | Condition | Result |
|-------|-----------|-----------|
| 1 | `total > 0` **and** `online == 0` | `ERROR` — sensors are configured and none respond |
| 2 | `total > 0` **and** `online < total` | `DEGRADED` — at least one sensor does not respond |
| 3 | `!heartbeatHealthy()` | `DEGRADED` — the heartbeat did not beat in the last 30 000 ms |
| 4 | `!allTasksHealthy()` | `DEGRADED` — some monitored task exceeded its timeout
| 5 | none of the above | `HEALTHY` |

Consequences worth keeping in mind:

- **If there are no registered sensors (`total == 0`), the status will never be `ERROR` nor
`DEGRADED` due to sensors**: falls to `HEALTHY` if heartbeats are up to date.
- **`sensors.read` always beats.** The `Scheduler` callback calls
`health_.taskHeartbeat("sensors.read")` at the end of the cycle regardless of whether any
  sensor failed. That `tasks[]` says `healthy: true` **does not** imply that the sensors
  measure: that is indicated by `sensors.online` / `status`.
- `HealthMonitor::tick()` only updates `lastTickMs_`; it does not perform any
active check.
- `setSensorStats()` is called **only** inside the `sensors.read` cycle. Between the
startup and the first execution (10 s) the counters remain at 0.

### 2.3 How to interpret `status`

| Value | What is happening | What to check |
|-------|------------------|-----------|
| `HEALTHY` | All sensors respond and heartbeats are up to date | — |
| `DEGRADED` with `sensors.online < sensors.total` | One or more sensors do not respond, but acquisition continues | `GET /api/v1/sensors` (`catalog[].healthy`), `i2c_devices` in `/diagnostics` |
| `DEGRADED` with `sensors` complete | The heartbeat or a monitored task fell behind | `tasks[]`, last cycle time |
| `ERROR` | No sensor responds | Wiring, I²C bus, power; see `detectedDevices` |

⚠️ There is no endpoint to reset a health counter or to force a
re-evaluation: `status()` is a pure function that is computed on each query.

## 3. `GET /api/v1/diagnostics`

It is the "all-in-one" endpoint for support. It combines firmware, memory, reset reason,
storage, counters, and the I²C bus inventory.

### 3.1 Response structure

```json
{
  "firmware": "1.117.0",
  "hw": "rev0",
  "uptime_s": 12345,
  "free_heap": 198456,
  "reset_reason": 1,
  "health": "HEALTHY",
  "history": { "entries": 1520, "max": 10000 },
  "tasks": 2,
  "modules": 0,
  "events": 37,
  "i2c_devices": [
    { "address": "0x76", "model": "BME280" },
    { "address": "0x44", "model": "SHT40" }
  ]
}
```

| Field | Source | Interpretation |
|-------|--------|----------------|
| `firmware` | `SEMA_FW_VERSION` | Firmware version (`include/core/Version.hpp`) |
| `hw` | `SEMA_HW_VERSION` | Hardware revision, currently `"rev0"` |
| `uptime_s` | `millis() / 1000` | Seconds since power-on (unlike `health.uptime_s`) |
| `free_heap` | `ESP.getFreeHeap()` | Current free heap |
| `reset_reason` | `esp_reset_reason()` as integer | Reason for last reset (see §3.3) |
| `health` | `HealthMonitor::status()` | Same value as in `/health` |
| `history.entries` | `HistoryStore::count()` | Entries of `/history.jsonl` counted when opening SD or after each append |
| `history.max` | `HistoryStore::maxEntries()` | Entry limit, currently **10 000** |
| `tasks` | `Scheduler::count()` | **Number of scheduler tasks, currently 2.** Not FreeRTOS tasks |
| `modules` | `ModuleRegistry::count()` | Registered modules. **Currently always 0** (see [Modules-and-Lifecycle](Modulos-y-ciclo-de-vida.md)) |
| `events` | `EventLog::events().size()` | Events in RAM, maximum 100 |
| `i2c_devices[]` | `SemaCore::detectedDevices()` | Result of `I2cScanner::scan()` **executed once, in `setup()`** |

⚠️ Three important interpretation warnings:

1. **`i2c_devices` is a boot snapshot.** `I2cScanner::scan()` is called once
in `SemaCore::setup()` (`SemaCore.cpp:113`) and populates
   `detectedDevices_`. If you connect a sensor after power-on, it won't appear until
   reboot. Also, `history.entries` without SD enabled is 0 and there is no
   "SD absent" indicator in this endpoint: for that you must check
   `history_available` in `/api/v1/system`.
2. **`tasks: 2` does not mean "2 FreeRTOS tasks**"**." It is the number of callbacks
registered in the `Scheduler` (`core.heartbeat`, `sensors.read`).
3. **`modules: 0` is the correct value today**, not an error: there are no modules
registered.

### 3.2 What else to check alongside this

| Question | Endpoint | Field |
|----------|----------|-------|
| Is there a microSD and does it work? | `/api/v1/system` | `sd_enabled` (config) and `history_available` (actual result of `enableSd`) |
| How many sensors respond? | `/api/v1/health` | `sensors.online` / `total` |
| What sensors are there and what model? | `/api/v1/sensors` | `catalog[]` with `id`, `model`, `interface`, `healthy` |
| Is the network up? | `/api/v1/network` | `mode`, `connected`, `ip`, `rssi`, `ethernet.*` |
| How many accumulated restarts? | `/api/v1/system` | `restart_count` |
| What events/alarms occurred? | `/api/v1/events`, `/api/v1/alarms` | arrays with `ts`, `type`, `source`, `rule`, `severity`, `value` |

### 3.3 `reset_reason`: how to read the integer

`esp_reset_reason()` returns a value from the `esp_reset_reason_t` enum of ESP-IDF. Both `/api/v1/system` and `/api/v1/diagnostics` deliver it **as a raw number** (`static_cast<int>`), without translating or adding a name. The correspondence:

| Value | IDF Name | What it means | What to do |
|-------|------------|---------------|-----------|
| 0 | `ESP_RST_UNKNOWN` | Undeterminable reason | — |
| 1 | `ESP_RST_POWERON` | Power-on or reset via EN pin | Normal boot |
| 2 | `ESP_RST_EXT` | External reset | Check reset hardware |
| 3 | `ESP_RST_SW` | Software restart (`ESP.restart()`) | Normal if you restarted from the web (`/api/v1/restart`, OTA, network change) |
| 4 | `ESP_RST_PANIC` | Exception or **TWDT panic** | Look for hangs > 10 s: check slow webhook/MQTT (see [Tasks-and-concurrency](Tareas-y-concurrencia.md)) |
| 5 | `ESP_RST_INT_WDT` | Interrupt watchdog | Task with interrupts disabled for too long |
| 6 | `ESP_RST_TASK_WDT` | Task watchdog | Same as `PANIC`, but triggered by the task TWDT |
| 7 | `ESP_RST_WDT` | Other watchdog | — |
| 8 | `ESP_RST_DEEPSLEEP` | Wake from deep sleep | Expected if you use `PowerManager::sleep()` |
| 9 | `ESP_RST_BROWNOUT` | Brownout | Check power supply and USB cable/source |
| 10 | `ESP_RST_SDIO` | SDIO reset | Unlikely on this hardware |

Related: `/api/v1/energy` exposes `wake_reason`, which is the value of
`esp_sleep_get_wakeup_cause()` (reason for **wakeup**, not restart). They are two
different things and it is advisable not to confuse them.

In practice: `1` (power-on) and `3` (software) are normal; `4` (PANIC) or `6`
(task WDT) indicate a hang of more than 10 s in the loop task; `9` (brownout)
points to power supply. Values `5`, `7`, `8` and `10` correspond to
interrupts, other watchdogs, deep sleep and SDIO, and are infrequent here.

## 4. `GET /api/v1/system`

Identity, versions, and hardware topology as compiled.

| Field | Source | Notes |
|-------|--------|-------|
| `id`, `name` | `station.id`, `station.name` | Station identity (defaults `SEMA-001`, `Estación Norte`) |
| `firmware` | `SEMA_FW_VERSION` | `"1.117.0"` |
| `hw` | `SEMA_HW_VERSION` | `"rev0"` |
| `config_schema` | `SEMA_CONFIG_SCHEMA_VERSION` | `1` |
| `protocol` | `SEMA_PROTOCOL_VERSION` | `1` |
| `board` | `SEMA_BOARD_ID` | `"esp32-wroom-4mb"` / `"esp32-s3-8mb"` / `"esp32-c6-8mb"` / `"esp32-c3-4mb"` / `"esp32-s2-4mb"` / `"esp32-wroom32u-16mb"` |
| `flash_mb` | `SEMA_FLASH_MB` | 4 / 8 / 16 |
| `pins_from_file` | `SEMA_PINS_FROM_FILE != 0` | Pin source from file |
| `demo` | `SEMA_DEMO != 0` | Demo mode active |
| `native_eth` | `SEMA_NATIVE_ETH != 0` | 1 = Native Ethernet MAC (LAN8720A via RMII) |
| `spi_sck`, `spi_miso`, `spi_mosi` | `SEMA_SPI_*` | Arduino SPI bus pins (LoRa / SD) |
| `sd_cs` | `SEMA_PIN_SD_CS` | microSD chip-select |
| `sd_enabled` | `storage.sdEnabled` | What the configuration requests |
| `history_available` | `HistoryStore::sdEnabled()` | What actually managed to initialize the SD |
| `shift_enabled` | `SEMA_USE_SHIFT != 0` | Today **false** by default
| `esp_temp` | `temperatureRead() − 10.0f` | SoC internal sensor temperature, with an approximate −10 °C correction indicated in the code itself |
| `restart_count` | `SemaCore::restartCount()` | `boots` counter persisted in NVS; increments on each `setup()` |
| `reset_reason` | `esp_reset_reason()` | See §3.3 |
| `wifi_ssid`, `wifi_ip`, `wifi_host`, `wifi_mdns` | WiFiManager + config | Network status |
| `reserved_pins[]` | Calculated in the handler | Pins not available for sensors/outputs |
| `firmware_file` | `"sema_" + versión + "_" + board + ".bin"` | Expected OTA binary name |

Regarding `reserved_pins[]`: always includes the three SPI bus pins
(`SEMA_SPI_SCK`, `SEMA_SPI_MISO`, `SEMA_SPI_MOSI`). If the board has native Ethernet
**and** `ethernet.enabled` is active, add the 10 pins of the RMII
interface: `SEMA_PIN_ETH_MDC`, `MDC/MDIO`, `TXD0`, `TXD1`, `TX_EN`, `RXD0`, `RXD1`,
`CRS_DV`, `RX_ER` and `REF_CLK`.

Regarding `esp_temp`: it is the reading from the ESP32's internal temperature sensor with a fixed
correction of −10 °C. It is not a calibrated measurement; it serves to detect
heating, not as a thermometer.

## 5. `GET /api/v1/capabilities`

Lists the capabilities declared by the firmware. The handler iterates the enum
`Capability::Count` and adds the name of those that are enabled
(`capabilityName()` in `include/core/Capability.hpp`):

```json
{ "capabilities": ["wifi","bluetooth","adc","dac","pcnt","ledc_pwm","i2c","spi","uart","can","rtc_gpio","deep_sleep","dual_core"] }
```

`SemaCore::setup()` declares **13** capabilities (`SemaCore.cpp:65-78`):
`WiFi`, `Bluetooth`, `Adc`, `Dac`, `Pcnt`, `LedcPwm`, `I2c`, `Spi`, `Uart`, `Can`,
`RtcGpio`, `DeepSleep`, `DualCore`.

Capabilities that the enum defines and that are **not** declared in this profile:
`Ethernet` (even though the hardware has it, it is not marked as a capability),
`Psram` (the classic ESP32 does not have it) and `Ieee802154` (Zigbee uses an external
CC2652P2 coprocessor via UART, so the ESP32's 802.15.4 radio is not used).

⚠️ The capabilities list is **static**: it is declared once in `setup()` with fixed values for the classic ESP32, ignoring `SEMA_BOARD_ID` and `SEMA_NATIVE_ETH`. The code comment acknowledges this: "In a later iteration this is loaded from the Board/Chip Profile instead of being declared here" (`SemaCore.cpp:63-64`). That is, on an S3 board the `/capabilities` response would still be that of the classic ESP32.

## 6. What the `HealthMonitor` measures —and what it does not measure—

`include/core/HealthMonitor.hpp` and `src/core/HealthMonitor.cpp` (92 lines) implement a deliberately simple monitor.

### 6.1 What it measures

| Dimension | How | Source |
|-----------|------|--------|
| Main loop liveness | `tick()` stores `lastTickMs_`; healthy if it beat within the last 30 000 ms | Scheduler, every 5 s |
| Sensors online | `setSensorStats(online, total)` — simple copy of two integers | Scheduler, every 10 s |
| Hierarchical watchdog per task | Up to 10 entries `{name, timeoutMs, lastMs}`; healthy if `millis() − lastMs < timeoutMs` | `registerTask()` / `taskHeartbeat()` |

It does not measure heap, temperature, CPU usage, bus errors, or latencies. Those data are obtained from `ESP.getFreeHeap()` and `temperatureRead()` directly in `/api/v1/diagnostics` and `/api/v1/system`.

### 6.2 What it does not measure

| Missing dimension | Consequence |
|-------------------|--------------|
| CPU usage or time per stage | Cannot know what consumes the loop from the API |
| Historical minimum heap (watermark) | Only instantaneous heap exists; a fleeting spike is not detected |
| Error counters per sensor or per bus | `sensors.error` is a derived subtraction, not an accumulator |
| Publish latency (webhook/MQTT) | Publisher failures are not reflected in health |
| I²C bus state at runtime | `i2c_devices` is from boot |
| Health persistence | No history of health states is saved |

## 7. Recommended diagnostic flow

```text
1. GET /api/v1/system        → ¿qué firmware, qué placa, hay SD?, ¿cuántos reinicios?
2. GET /api/v1/diagnostics   → reset_reason + free_heap + history + i2c_devices
3. GET /api/v1/health        → status + sensores online/total + tareas sanas
4. GET /api/v1/sensors       → detalle por sensor (modelo, interfaz, healthy)
5. GET /api/v1/events        → eventos registrados (máx. 100)
6. GET /api/v1/alarms        → solo las alarmas disparadas por reglas
7. GET /api/v1/network       → WiFi/Ethernet y RSSI
8. POST /api/v1/restart      → reiniciar (requiere autenticación)
```

Typical case — "the charts are empty":

```text
/api/v1/system → "sd_enabled": true  y  "history_available": false
   ⇒ la config pide SD pero SD.begin() falló → revisar tarjeta, CS y bus SPI
/api/v1/system → "sd_enabled": false
   ⇒ la microSD no está habilitada en la configuración → histórico deshabilitado a propósito
/api/v1/diagnostics → "history": { "entries": 0, "max": 10000 }
   ⇒ coherente con lo anterior: no hay entradas guardadas
```

Typical case — "the device reboots on its own":

```text
/api/v1/system → "reset_reason": 4 (ESP_RST_PANIC) o 6 (ESP_RST_TASK_WDT)
   ⇒ bloqueo > 10 s en la tarea del loop. Sospechosos en orden de probabilidad:
     webhook HTTP lento (2 s por medición), broker MQTT ausente (15 s de socket),
     lectura/agregación del histórico sobre una SD lenta.
/api/v1/system → "reset_reason": 3 (ESP_RST_SW)
   ⇒ reinicio pedido por software: OTA, /api/v1/restart o cambio de config de red.
/api/v1/system → "reset_reason": 9 (ESP_RST_BROWNOUT)
   ⇒ problema de alimentación.
```

---

## See also

- [Architecture](Arquitectura.md) · [Tasks-and-concurrency](Tareas-y-concurrencia.md)
- [Performance-and-memory](Rendimiento-y-memoria.md) · [REST-API](API-REST.md)
- [Modules-and-lifecycle](Modulos-y-ciclo-de-vida.md) · [Troubleshooting](Solucion-de-problemas.md)
- [Identity-and-states](Identidad-y-estados.md) · [Storage-and-history](Almacenamiento-e-historico.md)
- [Pinout-guide](Guia-de-pines.md) · [Compatibility](Compatibilidad.md)
