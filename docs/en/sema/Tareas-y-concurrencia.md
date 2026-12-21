---
tags:
  - sema
  - concurrency
---

# Tasks and Concurrency

> **Type:** Reference | **State:** In Development | **Date:** 2026-10-08 | **Firmware:** v1.117.0

This page documents the real execution model of firmware v1.117.0. The main
conclusion, verified against the code, is that **SEMA creates no FreeRTOS tasks
of its own**: the entire firmware runs in the `loopTask` created by the
Arduino-ESP32 core.

## 1. Executive Summary

| Question | Verified Answer |
|----------|-----------------|
| How many FreeRTOS tasks does SEMA create? | **None** |
| Is there a single `loop()` task? | **Yes.** `setup()` and `loop()` run in `loopTask` |
| Are there core-pinned tasks? | **No** in SEMA code |
| Are there SEMA-assigned priorities? | **No** |
| Are there semaphores, mutexes, or critical sections? | **No** (zero occurrences of `SemaphoreHandle_t`, `xSemaphoreCreate*`, `portMUX_TYPE` in repo) |
| Are there inter-service queues? | **No** (zero `xQueueCreate`) |
| Is there a task watchdog? | **Yes**, 10 s TWDT on `loopTask`, plus a logical per-task watchdog in `HealthMonitor` |
| Are there race conditions? | No between own functions, since everything is a single thread; the ESP-IDF network stack does run in its own internal tasks |

## 2. Evidence: No Own Tasks

Search for `xTaskCreate`, `xTaskCreatePinnedToCore`, `Task(`, and `new Task` in all
project `.hpp`/`.cpp` files:

- **Only `xTaskCreate` occurrence**: `src/core/runtime/Task.cpp`, line 20,
  inside `sema::Task::start()`.
- **No `sema::Task` instantiation**: no `new Task`, no `Task` member object, no
  call to `.start()` on that class.
- `include/core/runtime/Task.hpp` is only included by
  `src/core/runtime/Task.cpp`. No other file uses it.

Conclusion: `sema::Task` is a **seed** of Runtime Manager (as its own header
comment describes: "Runtime Manager seed", D-0012/D-0039/D-0052/D-0053), compiled
but never exercised. ❌ No active Runtime Manager.

### Unused Class Detail

| Aspect | Value in `Task.hpp`/`Task.cpp` |
|--------|-------------------------------|
| Constructor signature | `Task(TaskFunction fn, const char* name, uint32_t stackBytes, uint32_t priority, void* arg = nullptr)` |
| Task function | `void (*)(void*)` |
| Creation | `xTaskCreate(...)` → affinity **AUTO** (`tskNO_AFFINITY`), per line 19 comment |
| `start()` | Returns `false` if handle exists; else `xTaskCreate` and compares with `pdPASS` |
| `stop()` | `vTaskDelete(handle)` and sets handle to `nullptr` |
| Destructor | Calls `stop()` |
| Copy | Disabled (`= delete`) |
| `running()` | `handle_ != nullptr` |

No concrete stack or priority values to document, since it's never instantiated.

## 3. The Real Task: `loopTask`

The Arduino-ESP32 framework creates `loopTask` before calling `setup()`. All
SEMA firmware runs there:

```text
FreeRTOS scheduler (esp32)
 ├── tareas internas del sistema: IDLE0/IDLE1, Tmr Svc, ipc0/ipc1, esp_timer,
 │   wifi/bt (IDs internos del IDF), tiT/lwIP, TWAI (si SEMA_USE_CAN),
 │   esp_eth (si hay Ethernet), etc.  ← NO las crea SEMA
 └── loopTask  ← creada por el core Arduino
       ├── setup()  → SemaCore::instance().setup()      [main.cpp:12-14]
       └── loop()   → SemaCore::instance().loop()       [main.cpp:16-18]
             ├── watchdog_.feed()
             ├── modules_.loopAll()        (lista vacía)
             ├── wifi_.loop()
             ├── http_.loop()  → server_.handleClient() + ws_.loop()
             ├── zigbee_.loop()            (si SEMA_USE_ZIGBEE)
             ├── ethernet_.loop()          (si SEMA_USE_ETHERNET; no-op)
             ├── agregación de histórico cada 3600 s
             └── scheduler_.run()          → tareas periódicas
```

Terminology note: in the code, the word "task" is used for two different
things. The **`Scheduler` tasks** (`core.heartbeat`, `sensors.read`) are
cooperative callbacks running in `loopTask`, not FreeRTOS tasks. The
**`HealthMonitor` tasks** are monitoring entries with name and timeout. Only
`loopTask` is a real FreeRTOS task.

## 4. `Scheduler` Tasks (Callbacks, Not Threads)

Registered in `SemaCore::setup()` (`src/core/SemaCore.cpp`, lines 183-198) and
executed by `Scheduler::run()` (`src/core/Scheduler.cpp`, lines 12-20) at the
end of each `loop()` iteration:

| Name | Interval | What It Does | Line |
|------|----------|--------------|------|
| `core.heartbeat` | 5,000 ms | `health_.tick()` + `health_.taskHeartbeat("core.heartbeat")` | SemaCore.cpp:183-186 |
| `sensors.read` | 10,000 ms | `sensors_.readAll()` → `setSensorStats()` → `taskHeartbeat()` → `broadcastMeasurements()` → `history_.append()` ×N → `publishers_.publishAll()` ×N → `rules_.evaluate()` | SemaCore.cpp:188-198 |

Scheduler characteristics:

- **Cooperative and polled**: `run()` iterates the vector and compares
  `millis() - task.lastRun >= task.intervalMs`. No hardware timers or
  notifications.
- **Load-dependent precision**: if a `loop()` iteration takes longer than an
  interval, the task still runs but cycles are lost. `lastRun` updates to the
  `millis()` at execution time, no catch-up accumulation.
- **No mutual exclusion**: tasks cannot overlap, since they run sequentially in
  the same thread.
- **`count()`** is just a registered task counter = **2** today; this is what the
  `tasks` field in `/api/v1/diagnostics` returns.

## 5. Watchdog

Two levels, don't confuse them:

### 5.1 ESP32 TWDT (Task Watchdog Timer)

`src/core/Watchdog.cpp` (24 lines):

```cpp
bool Watchdog::begin(uint32_t timeoutSeconds) {
  const esp_err_t err = esp_task_wdt_init(timeoutSeconds, true);   // panic = true
  if (err != ESP_OK && err != ESP_ERR_INVALID_STATE) return false;
  started_ = (esp_task_wdt_add(NULL) == ESP_OK);                    // NULL = tarea actual
  return started_;
}
void Watchdog::feed() { if (started_) esp_task_wdt_reset(); }
```

| Parameter | Value |
|-----------|-------|
| Timeout | **10 s** (`watchdog_.begin(10)` in `SemaCore.cpp:203`) |
| Action on expiry | `esp_task_wdt_init(10, true)` → **panic** and SoC reset |
| Watched task | Current task at `begin()`, i.e., `loopTask` (`esp_task_wdt_add(NULL)`) |
| Feeding | `watchdog_.feed()` at **start** of each `loop()` (`SemaCore.cpp:367`) |
| Double-init tolerance | If Arduino core already initialized TWDT, accepts `ESP_ERR_INVALID_STATE` and keeps that config |

Practical consequence: **any block > 10 s in the loop task resets the ESP32**.
Since all operations (HTTP, SD, MQTT, OTA) occur in that task, the 10 s timeout
is the max budget for any individual operation.

### 5.2 Hierarchical Logical Watchdog (`HealthMonitor`)

`src/core/HealthMonitor.cpp` implements a software watchdog, independent of the
TWDT, that **does not reset anything**: it only degrades reported health state.

| Registered Task | Timeout | Heartbeat In | Effect on Expiry |
|-----------------|---------|--------------|------------------|
| `core.heartbeat` | 30,000 ms | Every 5 s, from `Scheduler` | `allTasksHealthy()` → `false` → `status()` = `DEGRADED` |
| `sensors.read` | 60,000 ms | Every 10 s, from `Scheduler` | Same |

Verified details:

- `kMaxTasks = 10` (`include/core/HealthMonitor.hpp`): up to 10 monitored tasks; beyond that, `registerTask()` returns without registering.
- `registerTask()` sets `lastMs = millis()` at registration, not 0.
- `taskHealthy(nombre)` returns `true` if task **is not registered** (unknown not evaluated).
- Global monitor heartbeat considered healthy if it beat in the last **30,000 ms** (`heartbeatHealthy()`, fixed constant, not configurable).

### 5.3 Other Internal Watchdogs

`CanManager` uses `twai_transmit(&msg, pdMS_TO_TICKS(1000))`: if it can't transmit
in 1 s, returns `false`. **That second consumes loop task budget** when invoked
from web (`POST /api/v1/can`). `twai_receive` uses `pdMS_TO_TICKS(0)`, i.e.,
non-blocking.

## 6. Synchronization Primitives

**None whatsoever.** Verified inventory across entire tree:

| Primitive | Occurrences in SEMA Code |
|-----------|--------------------------|
| `SemaphoreHandle_t` | 0 |
| `xSemaphoreCreate*` | 0 |
| `xQueueCreate` | 0 |
| `portMUX_TYPE` / `portENTER_CRITICAL` | 0 |
| `std::mutex` / `std::atomic` | 0 |
| `volatile` for inter-task communication | Not used for that purpose |

Shared structures (`std::vector<Measurement> measurements_`,
`std::deque<Event> events_`, `std::vector<Sensor*> sensors_`) are accessed from
different code points, but **always in the same task**. Safety is positional,
not by construction: if a future FreeRTOS task touches `SensorManager` or
`EventLog`, synchronization will be needed, because these containers are not
reentrant.

## 7. What Can Block the Loop

All the following operations run in `loopTask` and consume the 10 s TWDT budget:

| Operation | Max Block | Where | Triggered From |
|-----------|-----------|-------|----------------|
| `HttpPublisher::publish()` | **2,000 ms** (`http.setTimeout(2000)`) | `HttpPublisher.cpp:35` | `sensors.read` cycle |
| `MqttPublisher::publish()` | Reconnect: `MQTT_SOCKET_TIMEOUT` = **15 s** default PubSubClient | `MqttPublisher.cpp:34-44` | `sensors.read` cycle |
| `HttpServer::onUpdateCheck()` | `http.setTimeout(8000)` + `delay(100)` | `HttpServer.cpp:1833`, `1857` | `GET /api/v1/update/check` |
| `HttpServer::onWifiScan()` | `delay(300)` + synchronous `WiFi.scanNetworks()` | `HttpServer.cpp:1526` | `GET /api/v1/wifi/scan` |
| `HttpServer::onConfigNetwork()` | `delay(300)` + `ESP.restart()` | `HttpServer.cpp:1526-1527` | `POST /api/v1/config/network` |
| `HttpServer::onRestart()` | `delay(200)` + `ESP.restart()` | `HttpServer.cpp:1708` | `POST /api/v1/restart` |
| `HttpServer::onOta()` / `onOtaUpload()` | `delay(100)` ×2 + firmware flash write | `HttpServer.cpp:1984` | `POST /api/v1/ota` |
| `HistoryStore::readRecent()` | Reads **entire file** line by line from SD | `HistoryStore.cpp:176-189` | `GET /api/v1/history` (up to `limit=3000`) |
| `HistoryStore::aggregate()` | Reads entire file, rewrites raw and adds to `.agg` | `HistoryStore.cpp:194-273` | Every 3,600 s in `loop()` |
| `HistoryStore::prune()` | Reads and rewrites entire file | `HistoryStore.cpp:131-163` | Defined, ⚠️ no verified calls |
| `EventLog::rotate()` | Reads up to 200 lines and rewrites file | `EventLog.cpp:44-72` | At `maxEntries_ * 2` lines |
| `HistoryStore::append()` | 1 open + write + close **per measurement** | `HistoryStore.cpp:97-129` | `sensors.read` cycle |
| `ModbusManager::read()` | Modbus RTU read with library's own timeout | `ModbusManager.cpp:50-63` | `GET /api/v1/modbus` |

Concrete and verifiable risk: `MQTT_SOCKET_TIMEOUT` defaults to **15 s**
(`.pio/libdeps/<env>/PubSubClient/src/PubSubClient.h`, lines 34-36) and
`MqttPublisher` doesn't adjust it with `setSocketTimeout()`. If broker doesn't
respond, reconnection can exceed 10 s TWDT and **reset the ESP32**. This is the
only blocker in the inventory that can by itself exceed the watchdog budget.

### What CANNOT Block

- `ZigbeeManager::loop()`: uses `while (Serial1.available() > 0)` over UART with
  buffer; drains available and returns.
- `EthernetManager::loop()`: empty body by design (lwIP handles DHCP).
- `CanManager::receive()`: `twai_receive(..., pdMS_TO_TICKS(0))`, non-blocking.
- `ModbusManager::apply()`, `CanManager::apply()`, `LoraManager::apply()`,
  `EthernetManager::apply()`: do `Serial2.begin()` / `twai_driver_install()` /
  radio `begin()` / `ETH.begin()`. Synchronous and can take time, but run in
  `setup()` or when applying config from web, not in periodic cycle.

## 8. Correct Mental Model

```text
        ┌──────────────────────── loopTask (única hebra de la aplicación) ─────────┐
        │                                                                          │
        │  watchdog.feed()                                                         │
        │  wifi.loop() ─ http.loop() ─ zigbee.loop() ─ ethernet.loop()             │
        │  [cada 3600 s] history.aggregate()                                       │
        │  scheduler.run()                                                         │
        │      ├── cada 5 s : health.tick + heartbeat                              │
        │      └── cada 10 s: readAll → append ×N → publishAll ×N → evaluate       │
        │                                                                          │
        │  Todo el estado del firmware vive acá. No hay locking porque           │
        │  no hay a quién bloquear.                                                │
        └──────────────────────────────────────────────────────────────────────────┘
                    ▲                                        ▲
                    │ HTTP :80 / WebSocket :81               │ SD (SPI), I²C, 1-Wire, UART, TWAI, SPI
                    │ (atendidos en la misma tarea)          │ (periféricos, no hebras)
```

## 9. Not Implemented

| Design Element | State |
|----------------|-------|
| Per-subsystem FreeRTOS tasks (`SensorTask`, `MeasurementTask`, `StorageTask`, …) | ❌ Not implemented |
| Core affinity (`AUTO` or pinning) | ❌ Unused; `Task.hpp` documents `AUTO` as future default |
| P1…P7 design priorities | ❌ Not implemented: no tasks to prioritize |
| Queue between acquisition and publishing | ❌ Not implemented: synchronous publishing |
| Mutex for shared resource (SD, I²C bus) | ❌ Not implemented nor needed today |
| `Scheduler` with web-configurable intervals | ⚠️ Intervals hardcoded in `SemaCore.cpp` (5 s and 10 s); no config key |
| `HealthMonitor` with configurable timeouts | ⚠️ Hardcoded in code (30 s and 60 s) |

---

## See Also

- [Architecture](Arquitectura.md) · [Diagrams](Diagramas.md)
- [Modules and Lifecycle](Modulos-y-ciclo-de-vida.md) · [Performance and Memory](Rendimiento-y-memoria.md)
- [Diagnostics and Health](Diagnostico-y-salud.md) · [Internal API Reference](Referencia-API-interna.md)
- [Storage and History](Almacenamiento-e-historico.md) · [MQTT and WebSocket](MQTT-y-WebSocket.md)