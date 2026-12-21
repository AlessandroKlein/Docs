---
tags:
  - sema
  - performance
  - memory
---

# Performance and Memory

> **Type:** Reference | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

All numbers on this page come from a real firmware build and direct code reading.
Where a datum couldn't be measured, it is stated.

## 1. Actual Flash and RAM Usage

Build executed on **2026-10-08** with PlatformIO and the default environment:

```console
$ pio run -e esp32doit-devkit-v1
Building in release mode
Retrieving maximum program size .pio\build\esp32doit-devkit-v1\firmware.elf
Checking size .pio\build\esp32doit-devkit-v1\firmware.elf
RAM:   [==        ]  17.1% (used 56136 bytes from 327680 bytes)
Flash: [========  ]  79.1% (used 1450949 bytes from 1835008 bytes)
========================= [SUCCESS] Took 38.99 seconds =========================
```

| Metric | Value | Reading |
|--------|-------|---------|
| Static RAM used | **56,136 bytes** | Global variables and static buffers, calculated by linker |
| Total RAM considered by tool | **327,680 bytes** (320 KB) | ESP32 classic SRAM |
| RAM percentage reported | **17.1 %** | PlatformIO percentage isn't exactly `56136/327680` (17.13%); may differ due to bar rounding |
| Flash used | **1,450,949 bytes** (~1.38 MB) | Binary size |
| App partition Flash | **1,835,008 bytes** (`0x1C0000` = 1.75 MB) | Not the board's 4 MB: `partitions_4mb.csv` reserves two OTA partitions |
| Flash percentage reported | **79.1 %** | Matches `1450949 / 1835008` |
| Free Flash in app partition | **≈ 384,059 bytes** (~375 KB) | `1835008 − 1450949` |
| Compile time (link included, no dependency rebuild) | **38.99 s** | Incremental build with populated `.pio`; clean build takes longer |

### 1.1 Why App Partition Is 1.75 MB Not 4 MB

`partitions_4mb.csv` (env `esp32doit-devkit-v1`):

| Partition | Type | Offset | Size | Bytes |
|-----------|------|--------|------|-------|
| `nvs` | data/nvs | `0x9000` | `0x5000` | 20,480 |
| `otadata` | data/ota | `0xE000` | `0x2000` | 8,192 |
| `app0` | app/ota_0 | `0x10000` | `0x1C0000` | **1,835,008** |
| `app1` | app/ota_1 | `0x1D0000` | `0x1C0000` | 1,835,008 |
| `spiffs` | data/spiffs | `0x390000` | `0x70000` | 458,752 |

Redundant A/B OTA update is why ~375 KB margin remains in each slot. That margin
is the hard limit for adding code on this board: if binary exceeds 1,835,008
bytes, it won't fit.

### 1.2 Other Environments (Not Recompiled in This Verification)

The other three `platformio.ini` environments exist and can be built, but **were
not built in this pass** (single-build constraint). Their partitions differ:

| Env | Board | Flash | Partition File |
|-----|-------|-------|----------------|
| `esp32doit-devkit-v1` (default) | ESP32-WROOM-32 | 4 MB | `partitions_4mb.csv` |
| `esp32-s3-devkitc-1` | ESP32-S3 | 8 MB | `partitions_8mb.csv` |
| `esp32-wroom-32u` | ESP32-WROOM-32U | 16 MB | `partitions_16mb.csv` |
| `demo` | inherits `esp32doit-devkit-v1` + `-D SEMA_DEMO=1` | 4 MB | `partitions_4mb.csv` |

⚠️ **Not verified**: Flash/RAM usage of S3, 32U, and demo environments.
`docs/GUIA.md` publishes no size figures, so no documented number to cite as
alternative.

## 2. Relevant Buffers and Sizes

### 2.1 JSON Documents (ArduinoJson `DynamicJsonDocument`)

Allocated **on heap** at serialization time and freed on function exit. The large
ones are the main source of heap spikes:

| Buffer | Bytes | Where | Purpose |
|--------|-------|-------|---------|
| Configuration (serialize/deserialize) | **16,384** | `ConfigManager.cpp:121` and `:283` | Full config JSON (schema 1) |
| History (web response) | **16,384** | `HttpServer.cpp:2350` | Up to `limit=3000` measurements |
| Measurement broadcast (WebSocket) | **8,192** | `HttpServer.cpp:148` | Full measurement vector per cycle |
| Config backup | **8,192** | `HttpServer.cpp:1387` | Config + metadata |
| Sensors (`/api/v1/sensors` response) | **8,192** | `HttpServer.cpp:2141` | Catalog + measurements + derived + clock |
| Config PUT | **8,192** | `HttpServer.cpp:1539` | Incoming config body |
| Config sensors | **8,192** | `HttpServer.cpp:1582` | `/api/v1/config/sensors` body |
| Config IO | **8,192** | `HttpServer.cpp:1652` | `/api/v1/config/io` body |
| Config buses | **8,192** | `HttpServer.cpp:1714` | `/api/v1/config/buses` body |
| Events / Alarms | **8,192** | `HttpServer.cpp:2369` and `:2386` | Event log (max 100) |
| Update check | **8,192** | `HttpServer.cpp:1836` | Remote firmware manifest |
| Demo mode (`SEMA_DEMO`) | **8,192** | `HttpServer.cpp:2061` | Fake catalog and measurements |
| System (`/api/v1/system`) | **2,048** | `HttpServer.cpp:1402` | Identity, reserved pins, reset reason |
| Capabilities | **1,024** | `HttpServer.cpp:1989` | Capability list |
| Diagnostics | **1,024** | `HttpServer.cpp:2027` | Health, heap, I²C, counters |
| GPIO | **1,024** | `HttpServer.cpp:2405` | Specs and values |
| Modbus | **1,024** | `HttpServer.cpp:2470` | Read registers |
| Health | **768** | `HttpServer.cpp:1356` | State + monitored tasks |
| Network | **384** | `HttpServer.cpp:2004` | WiFi + Ethernet |

Small documents, repeated in hot paths:

| Buffer | Bytes | Where |
|--------|-------|-------|
| Individual event (EventLog) | 256 | `EventLog.cpp:80` (write) and `:104` (parse) |
| Individual measurement (HistoryStore) | 256 | `HistoryStore.cpp:12` (parse), `:107` (write), `:258` (aggregate) |
| Published measurement (MQTT) | 256 | `MqttPublisher.cpp:46` |
| Published measurement (webhook) | 256 | `HttpPublisher.cpp:19` |
| `/api/v1/status` | 256 | `HttpServer.cpp:1345` |
| Backup | 256 | `HttpServer.cpp:1781` |
| GpioWrite / CanWrite / LoraWrite / ZigbeeWrite | 256 | `HttpServer.cpp:2429`, `2491`, `2541`, `2614` |
| Shift GET/POST | 256 | `HttpServer.cpp:2441` and `:2457` |
| Sensors config GET | 512 | `HttpServer.cpp:1505` |
| Update check (response) | 512 | `HttpServer.cpp:1825` |
| Energy | 256 | `HttpServer.cpp:2018` |

Methodological note: ArduinoJson 6.21.6 allocates the **full pool** requested in
`DynamicJsonDocument`, even if the document uses less. Heap peak occurs on paths
combining large buffers: `GET /api/v1/history` with `limit=3000` (16 KB) and
`PUT /api/v1/config` (16 KB deserialization + 16 KB serialization to save in NVS).

### 2.2 Driver Stack and Heap Buffers

| Buffer | Size | Where | Note |
|--------|------|-------|------|
| Per-sensor measurement buffer | **4 `Measurement`** | `SensorManager.cpp:24` (`Measurement buffer[4]`) | On `loopTask` stack. Driver can return max 4 measurements per read |
| Zigbee frame payload | **128 bytes** | `ZigbeeManager.cpp:56` | `send()` rejects `len > 110` |
| Zigbee RX buffer | `rxBuf_` | `include/core/ZigbeeManager.hpp` | Resets if full |
| Zigbee write payload (API) | **110 bytes** | `HttpServer.cpp:2620` | `uint8_t buf[110]` |
| CAN response buffer | **8 bytes** | `CanManager` (`data` field of `twai_message_t`) | CAN 2.0 classic; `dlc > 8` rejected |
| LoRa data payload | variable | `LoraManager::send(data, len)` | Bounded by caller's `maxLen` |
| Modbus registers | `registerCount` | `ModbusConfig` (default **4**) | Configurable; size of `values_` vector |
| Web session tokens | 24 chars | `HttpServer.cpp:126` | `%08lx%08lx` from two `esp_random()` |
| Collected header keys | 2 | `HttpServer.cpp:131-132` | `X-API-Key` and `Cookie` |

### 2.3 Embedded Web Assets

Since v1.114.0 no web assets are embedded in flash: dashboard is an HTML/CSS/JS
page served directly by `HttpServer` (no Gridstack or gzipped assets).

## 3. System Limits

| Limit | Value | Source |
|-------|-------|--------|
| Max sensors | **No explicit limit** | `ConfigManager::validate()` doesn't bound `sensors[]`; `SensorManager` uses `std::vector` |
| Measurements per sensor per read | **4** | Buffer `Measurement buffer[4]` in `SensorManager::readAll()` |
| Measurements in RAM | All from last cycle, **no cap** | `SensorManager::measurements_` cleared and repopulated every 10 s |
| History entries | **10,000** (`maxEntries_ = 10000`) | `include/core/storage/HistoryStore.hpp:46` |
| History retention | **`retentionDays` × 86,400 s**, default **30 days** | `ConfigManager.cpp:65` and `SemaCore.cpp:81` |
| Aggregation bucket | **3,600 s** (1 hour) | `SemaCore.cpp:386` |
| History rotation | Keeps **newer half** | `HistoryStore::rotate()` |
| Events in RAM | **100** (`maxEntries = 100`) | `include/core/EventLog.hpp:17` |
| Event log rotation | At **200** lines (`maxEntries_ × 2`) keeps last 100 | `EventLog.cpp:91` |
| Tasks monitored by `HealthMonitor` | **10** (`kMaxTasks`) | `include/core/HealthMonitor.hpp:16` |
| `Scheduler` tasks | Today **2** | `SemaCore.cpp:183` and `:188` |
| `HttpPublisher` timeout | **2,000 ms** | `HttpPublisher.cpp:35` |
| `MqttPublisher` socket timeout | **15,000 ms** (PubSubClient default) | `PubSubClient.h:34-36` |
| TWDT timeout | **10 s** with panic | `SemaCore.cpp:203` |
| `POST /api/v1/update/check` timeout | **8,000 ms** | `HttpServer.cpp:1833` |
| Max `limit` on `/api/v1/history` | **3,000** | `HttpServer.cpp:2288` |
| Default `limit` on `/api/v1/history` | **50** | `HttpServer.cpp:2285` |
| Web session duration | **3,600,000 ms** (1 h sliding) | `HttpServer.cpp:47` |
| Failed login attempts before block | **5** | `HttpServer.cpp:1329` |
| Failed login block duration | **60,000 ms** | `HttpServer.cpp:1331` |

## 4. Where Time and Memory Go

### 4.1 Costs Per Acquisition Cycle (Every 10 s)

Per measurement produced (typically 15-25 with default catalog plus 4 derived):

1. `history_.append(m)` → **one `SD.open(..., "a")` + `println` + `close()` per
   measurement** (`HistoryStore.cpp:120-125`). No buffering or batch write. This
   is the dominant I/O cost of the cycle.
2. `publishers_.publishAll(m)` → if webhook configured, **one HTTP POST per
   measurement** with 2 s timeout each. With 20 measurements and dead webhook,
   cycle can take up to 40 s: ⚠️ **exceeds 10 s TWDT** and can trigger reset.
   Most serious performance risk in current design.
3. `rules_.evaluate(m)` → double loop rules × measurements, O(R×M). Negligible
   with small R and M.

`broadcastMeasurements()` runs **once** per cycle and only if WebSocket clients
connected (`ws_.connectedClients() == 0` → early return,
`HttpServer.cpp:144-146`), avoiding 8 KB document build when unnecessary.

### 4.2 Memory Costs

- Firmware reserves **56,136 bytes** static RAM. Rest of SRAM for FreeRTOS heap,
  system task stacks, and network stacks.
- **Worst-case heap**: serving `history` with 3,000 entries (16 KB document +
  `Measurement` objects in `std::deque`, each with 5 `String`) while WebSocket
  broadcast in progress (8 KB). With 20 concurrent measurements not an issue;
  with 3,000 measurements there is heap pressure and fragmentation.
- `HistoryStore` **stores nothing in RAM**: `readRecent()` returns measurements
  in a `std::deque` caller frees after request.
- `EventLog` keeps a `std::deque<Event>` of up to 100 entries permanently in
  RAM; each `Event` has 4 `String` (`source`, `correlationId`, `target`, plus
  metadata), so it's a relatively expensive structure for 100 entries:
  ~100 × (4 × sizeof(String) + 12 bytes + string heap).
- History **can be stored in internal memory**: with `storage.backend` as
  `littlefs` or `flash`, `HistoryStore::append()` writes via LittleFS. Only `sd`
  backend returns `false` when card unavailable. When sizing wear and latency,
  include writes/rotations of chosen backend.

### 4.3 Future Optimization Points

| Observation | Impact | Solution Path |
|-------------|--------|---------------|
| One `open`/`close` SD per measurement | Latency and card wear each cycle | Batch cycle measurements and write in bulk |
| One HTTP POST per measurement in webhook | Up to 2 s × N measurements, exceeds TWDT | Batch publish or move to own task with queue |
| `MQTT_SOCKET_TIMEOUT` 15 s unadjusted | Can exceed 10 s TWDT and reset | Call `setSocketTimeout()` with value < 10 s |
| `HttpPublisher` 2 s timeout × N | Same as above | Same |
| `history.aggregate()` walks entire file inside `loop()` | Periodic block (hourly) proportional to file size | Run in separate task or in batches |
| `GET /api/v1/history` reads entire file and returns up to 3,000 entries | 16 KB heap peak and I/O block | Limit by time range and stream |
| 16 KB config document allocated on every save | Punctual heap peak | Acceptable today; keep in mind if adding keys |

## 5. How to Measure on Your Own Board

```text
1. Uso estático (lo que reporta este documento):
   pio run -e esp32doit-devkit-v1        → líneas RAM: y Flash:

2. Heap libre en runtime:
   GET /api/v1/health      → campo "free_heap"     (ESP.getFreeHeap())
   GET /api/v1/diagnostics → campo "free_heap"

3. Ocupación del histórico:
   GET /api/v1/diagnostics → "history": { "entries", "max" }

4. Tareas y salud:
   GET /api/v1/health      → array "tasks" con "name" y "healthy"
   GET /api/v1/diagnostics → "tasks" (cantidad de tareas del Scheduler) y
                             "modules" (módulos registrados, hoy 0)

5. Estado de la microSD:
   GET /api/v1/system      → "sd_enabled" (config) y "history_available" (real)
```

⚠️ No per-stage runtime instrumentation (no duration counters or performance
traces). Cost estimates in §4.1 come from code analysis, not on-board
measurement.

---

## See Also

- [Architecture](Arquitectura.md) · [Tasks and Concurrency](Tareas-y-concurrencia.md)
- [Diagnostics and Health](Diagnostico-y-salud.md) · [Storage and History](Almacenamiento-e-historico.md)
- [Modules and Lifecycle](Modulos-y-ciclo-de-vida.md) · [Configuration](Configuracion.md)
- [Energy and Consumption](Energia-y-consumo.md) · [Troubleshooting](Solucion-de-problemas.md)