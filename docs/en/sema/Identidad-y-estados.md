---
tags:
  - sema
  - identity
---

# Identity and States

> **Type:** Reference | **State:** Stable
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

Station identity and **all** states that the firmware exposes or manages:
health, measurement quality, energy, network, web session, events, and capabilities.

## 1. Station Identity

Sources: `station.id` and `station.name` in config (`include/core/ConfigManager.hpp`),
the `#define`s in `include/core/Version.hpp` and `include/hw/HwProfile.hpp`.

| Field | Source | Default / value in v1.117.0 | Where Seen |
|-------|--------|------------------------------|------------|
| `station.id` | config `station.id` | `"SEMA-001"` | `GET /api/v1/status` (`station`), `/api/v1/system` (`id`) |
| `station.name` | config `station.name` | `"Estación Norte"` | `status` (`name`), `system` (`name`) |
| `firmware` | `SEMA_FW_VERSION` | `"1.117.0"` | `status`, `system`, `diagnostics`, `backup` |
| `hw` | `SEMA_HW_VERSION` | `"rev0"` | `system`, `diagnostics` |
| `config_schema` | `SEMA_CONFIG_SCHEMA_VERSION` | `1` | `system` |
| `protocol` | `SEMA_PROTOCOL_VERSION` | `1` | `system` (protocol with Central Server) |
| `board` | `SEMA_BOARD_ID` | `esp32-wroom-4mb` · `esp32-s3-8mb` · `esp32-c6-8mb` · `esp32-c3-4mb` · `esp32-s2-4mb` · `esp32-wroom32u-16mb` · `esp32-wroom-w5500` · `esp32-wroom32u-32mb` · `esp32-wroom-pcb-w5500` | `system` |
| `flash_mb` | `SEMA_FLASH_MB` | `4` · `8` · `16` · `32` | `system` |
| `firmware_file` | constructed | `sema_1.117.0_<board>.bin` | `system` |
| `network.hostname` | config | `"sema-001"` | `system` (`wifi_host`), mDNS `<hostname>.local` |
| `restart_count` | NVS, key `boots` | cumulative counter | `system` |

Identity propagates via: `GET /api/v1/status`, `GET /api/v1/system`, the
`station` block of `GET /api/v1/config`, metadata of `GET /api/v1/backup`
(`backup_format`, `backup_version`, `firmware`, `timestamp`) and the serial boot
prefix (`SEMA v1.117.0 (hw rev0, schema 1, protocol 1)`).

### 1.1 `station.id` in Measurements

The Canonical Model has a `stationId` field (`Measurement.hpp:29`) and publishers
emit it as `station_id`… ⚠️ **but no one assigns it**: in the entire repo there
is not a single write to `Measurement::stationId` (the only uses are the
declaration, `MqttPublisher.cpp:47` and `HttpPublisher.cpp:20`). In v1.117.0 the
field travels **always as an empty string** (`"station_id": ""`), both in MQTT
and in the webhook. It also doesn't appear in `GET /api/v1/sensors` or WebSocket.

⚠️ **Consequence:** an external receiver cannot distinguish which station a
measurement comes from by the payload; must infer from MQTT topic or webhook URL.

### 1.2 Hardware Identity at Compile Time

| Macro | Where | Effect |
|-------|-------|--------|
| `BOARD_ESP32_WROOM` / `BOARD_ESP32_S3` / `BOARD_ESP32_C6` / `BOARD_ESP32_WROOM32U` | `platformio.ini` (`build_flags`) | Sets `SEMA_BOARD_ID`, `SEMA_FLASH_MB`, `SEMA_NATIVE_ETH`; if none defined, `#error` |
| `SEMA_NATIVE_ETH` | `HwProfile.hpp` | `1` = LAN8720A via RMII; `0` = W5500 via SPI |
| `SEMA_PINS_FROM_FILE` | `HwProfile.hpp` (default `0`) | `1` = fixed pins from `HwProfile.hpp` and web ignores them; `0` = pins via web |
| `SEMA_DEMO` | `HwProfile.hpp` (default `0`) | `1` = fake values in `/api/v1/sensors` and `/api/v1/history` (`demo` env) |
| `SEMA_MODBUS_ISOLATED` | `HwProfile.hpp` (default `1`) | RS485 transceiver: `TD501D485H` (isolated) vs `SN65HVD75DR` |

The `esp32-wroom-32u` board compiles with `SEMA_PINS_FROM_FILE=1`; the rest with
`0`. `GET /api/v1/system` reports effective state in `board`, `flash_mb`,
`pins_from_file`, `demo`, and `native_eth`.

## 2. Versions and Compatibility

| Version | Value | Changes When… |
|---------|-------|---------------|
| Firmware | `1.117.0` (SemVer, no `v` prefix) | Every release |
| Hardware | `rev0` | PCB design revised |
| Config schema | `1` | JSON shape changes; `migrate()` processes supported previous schemas and an incompatible schema is rejected |
| Protocol | `1` | Contract with Central Server changes |

Backup is self-describing: `backup_format: "sema-backup"`,
`backup_version: 1`. See [Version Compatibility](Compatibilidad-de-versiones.md)
and [Backup and Restore](Backup-y-restauracion.md).

## 3. Health States (`HealthMonitor`)

Source: `include/core/HealthMonitor.hpp` + `src/core/HealthMonitor.cpp`.
Exposed in `GET /api/v1/health` (`status`) and `GET /api/v1/diagnostics` (`health`).

| State | Exact Condition (evaluated in this order) |
|-------|-------------------------------------------|
| `ERROR` | `total > 0 && online == 0` — sensors configured and **none** responds |
| `DEGRADED` | `total > 0 && online < total` — some don't respond |
| `DEGRADED` | Heartbeat expired: `millis() - lastTickMs >= 30000` (heartbeat runs every 5 s) |
| `DEGRADED` | Some registered task exceeded its timeout (hierarchical watchdog) |
| `HEALTHY` | None of the above |

Registered tasks in v1.117.0 (`SemaCore::setup`):

| Task | Timeout | Runs Every | Registered In |
|------|---------|------------|---------------|
| `core.heartbeat` | **30,000 ms** | 5,000 ms | `SemaCore.cpp:180` |
| `sensors.read` | **60,000 ms** | 10,000 ms | `SemaCore.cpp:181` |

- `HealthMonitor::kMaxTasks = 10`: up to 10 monitored tasks.
- `taskHealthy(nombre)` returns `true` for an **unregistered** task (not evaluated).
- `uptime_s` from `/api/v1/health` comes from `HealthMonitor` (`millis() - startMs_`), not NTP clock.
- Sensor counters update on each read (`health_.setSensorStats(onlineCount, count)`).
- The **hardware watchdog** is independent: `Watchdog::begin(10)` configures the
  ESP-IDF TWDT with **10 s** and `loop()` feeds it each turn; if the loop blocks
  > 10 s, the SoC resets (does not go through `HEALTHY/DEGRADED/ERROR`).
- ❌ No intermediate states or per-sensor failure counters: `health` is an
  instantaneous snapshot, no hysteresis or averages.

## 4. Sensor States and Measurement Quality

### 4.1 Per-Sensor Health

Each entry in the `GET /api/v1/sensors` catalog carries `healthy` (`bool`) and
`interface` (bus used: `I2C`, `1-Wire`, `ADC`, `UART`, `PCNT`, `demo`…). The
`SensorManager` counts `onlineCount()` and `count()`; the difference is
`sensors.error` in `/api/v1/health`.

### 4.2 Quality Flags (`Quality`)

Eight states (`include/core/Measurement.hpp`), serialized with `qualityName()` and
read with `parseQuality()`:

| Enum | JSON Name | Meaning |
|------|-----------|---------|
| `Valid` | `VALID` | Valid measurement |
| `Invalid` | `INVALID` | Invalid reading |
| `Stale` | `STALE` | Stale data (not updated) |
| `Timeout` | `TIMEOUT` | Sensor didn't respond in time |
| `OutOfRange` | `OUT_OF_RANGE` | Outside calibration range |
| `CalibrationError` | `CALIBRATION_ERROR` | Calibration error |
| `CommunicationError` | `COMMUNICATION_ERROR` | Bus/communication error |
| `SensorDisconnected` | `SENSOR_DISCONNECTED` | Sensor absent |

- `parseQuality()` returns `Valid` for any unknown string **and** for
  `nullptr` (no parse error state).
- Default values of a new `Measurement` are `quality = Valid`, `sequence = 0`,
  `timestamp = 0`.
- `sequence` is a monotonic counter **per sensor**; derived measures and the
  synthetic `clock` entry publish `sequence = 0`.
- Per-channel calibration (`CalibrationSpec`: `gain`, `offset`, `has_range`, `min`,
  `max`) is applied before publishing; `has_range` with `min`/`max` produces
  `OUT_OF_RANGE`. Without configured calibrations, firmware defaults to
  `gain = 1.0`, `offset = 0`, range `-40…85` for `EXT:temperature` and
  `INT:temperature` (`SemaCore::applyCalibrations`).

### 4.3 I²C Detection

On boot the I²C bus is scanned (`Wire.begin(SEMA_PIN_I2C_SDA, SEMA_PIN_I2C_SCL)`
→ `I2cScanner::scan`) and detected devices are stored with a **model suggestion**
by address. Exposed in `GET /api/v1/diagnostics` as `i2c_devices[]` (`address` as
`"0x%02X"`, `model`). Informational only: doesn't create sensors or change config.

## 5. Energy States

### 5.1 Profiles (`EnergyProfile`)

| Enum | JSON Name | Default |
|------|-----------|---------|
| `Performance` | `performance` | — |
| `Normal` | `normal` | ✅ (`profile_ = EnergyProfile::Normal`) |
| `LowPower` | `low_power` | — |
| `UltraLowPower` | `ultra_low_power` | — |

Read in `GET /api/v1/energy` (`profile`). ⚠️ **No endpoint or page to change
profile**: only `PowerManager::setProfile()` exists as internal API, and nobody
calls it. **Profiles don't alter any firmware behavior** (don't modify
frequencies, sensor intervals, or WiFi): they're a state label.

### 5.2 Wake Reasons (`esp_sleep_wakeup_cause_t`)

`PowerManager::wakeReason()` returns the raw value of
`esp_sleep_get_wakeup_cause()`, published as a number in `/api/v1/energy` and
printed on serial at boot (`Wake reason: N`).

| Value | Constant | Source |
|-------|----------|--------|
| 0 | `ESP_SLEEP_WAKEUP_UNDEFINED` | Not from deep sleep (boot, reset, OTA) |
| 1 | `ESP_SLEEP_WAKEUP_ALL` | Not a real cause (used to disable sources) |
| 2 | `ESP_SLEEP_WAKEUP_EXT0` | External signal via RTC_IO — **rain gauge uses this** (`enableRainWakeup` → `esp_sleep_enable_ext0_wakeup(pin, 1)`), level **HIGH** |
| 3 | `ESP_SLEEP_WAKEUP_EXT1` | External signal via RTC_CNTL |
| 4 | `ESP_SLEEP_WAKEUP_TIMER` | RTC timer — **used by `PowerManager::sleep(s)`** |
| 5 | `ESP_SLEEP_WAKEUP_TOUCHPAD` | Touchpad |
| 6 | `ESP_SLEEP_WAKEUP_ULP` | ULP program |
| 7 | `ESP_SLEEP_WAKEUP_GPIO` | GPIO (light sleep only on ESP32/S2/S3) |
| 8 | `ESP_SLEEP_WAKEUP_UART` | UART (light sleep only) |
| 9 | `ESP_SLEEP_WAKEUP_WIFI` | WiFi (light sleep only) |

⚠️ **Deep sleep is not wired in runtime:** `PowerManager::sleep()` exists but
**is never called** (no task, endpoint, or duty-cycle logic). Only
`enableRainWakeup(config.energy.rainPin)` runs in `setup()` **if
`energy.rain_pin != 0`** (default `0`), which arms the wakeup source without
ever sleeping. In practice `wake_reason` is always `0` unless the sleep cycle is
added.

## 6. Network States

### 6.1 WiFi and Ethernet

| Field (`GET /api/v1/network`) | Values | Note |
|-------------------------------|--------|------|
| `mode` | `"STA"` · `"AP"` | `"AP"` also when STA requested without SSID |
| `connected` | `true` · `false` | In AP **always `true`** |
| `ip` | IPv4 text | `localIP()` or `softAPIP()` |
| `rssi` | dBm (negative) | **`0`** in AP mode |
| `ethernet.enabled` | `true` · `false` | `ethernet.enabled` from config |
| `ethernet.connected` | `true` · `false` | `ETH.linkUp()` (native) or IP ≠ 0 (W5500) |
| `ethernet.ip` | IPv4 text | Empty if no IP |

Additional fields without dedicated key: `wifi_mdns` and `wifi_host` in
`GET /api/v1/system`; reconnection backoff (2 s → 60 s) is internal, not
exposed. See [Connectivity and Network](Conectividad-y-red.md).

### 6.2 Data Bus States (CAN/LoRa/Zigbee/Modbus)

| Field | Routes | Values |
|-------|--------|--------|
| `ready` | `/modbus`, `/can`, `/lora`, `/zigbee` | Driver/bus initialized correctly |
| `received` | `/can`, `/lora`, `/zigbee` | If a frame/packet/message appeared in that call |
| `result` | `/modbus` | ModbusMaster code (`0` = success, `0xFF` = bus not ready) |
| `src` | `/zigbee` | Short address of last `AF_INCOMING_MSG` origin (`0` if none) |

No bus error state (bus-off, CRC, co-processor watchdog) exposed by API. See
[Remote Communications](Comunicaciones-remotas.md).

## 7. Session and Authentication States (web)

| Situation | `webAuthed()` | What Browser Sees |
|-----------|---------------|-------------------|
| `security.password` empty | `true` (no login configured) | Full dashboard with `window.SEMA_AUTH=true` |
| No session, password configured | `false` | `/` serves **public dashboard** with `SEMA_AUTH=false` (menu and editing hidden); `/sensors`, `/events`, `/config/*` serve **login form**; API responds `401` |
| Valid session (cookie `sema_auth`) | `true` | Full dashboard. Expires in 1 h, **sliding** |
| Expired session | `false` | Same as "no session" (`sessionStartMs_ = 0`) |
| `POST /login` with 5 failures | — | **60 s** block → `429` |

Session state details: token is 16 random hex (`esp_random` in `begin()`), travels
in `Cookie: sema_auth=<token>` with `HttpOnly` and `SameSite=Strict`, and **does
not change** on login/logout (same token for entire boot cycle). `GET /logout`
clears cookie with `Max-Age=0`. See [Security](Seguridad.md) and [API-REST](API-REST.md) §2.

## 8. Event States and Severities

Source: `include/core/EventBus.hpp`. API publishes **names**, not enums:

| `EventType` | Name | | `Severity` | Name |
|-------------|------|-|------------|------|
| `Sensor` | `sensor` | | `Debug` | `DEBUG` |
| `Rain` | `rain` | | `Info` | `INFO` |
| `Lightning` | `lightning` | | `Notice` | `NOTICE` |
| `Battery` | `battery` | | `Warning` | `WARNING` |
| `Network` | `network` | | `Error` | `ERROR` |
| `Alarm` | `alarm` | | `Critical` | `CRITICAL` |
| `System` | `system` | | | |
| `Wake` | `wake` | | | |
| `Sleep` | `sleep` | | | |

Events generated by firmware in v1.117.0:

| Event | Type | Severity | `source` | `value` | `rule` |
|-------|------|----------|----------|---------|--------|
| Boot | `system` | `INFO` | `core` | `0` | `boot` |
| Rule alarm | `alarm` | `WARNING` | `sensorId` from measurement | `valor × 100` (int) | rule name |

`EventLog` stores up to **100** events (circular buffer) and persists to
`/events.jsonl` (LittleFS). The only alarm subscriber prints to serial
(`[ALARM] <regla> → <sensor> = <valor×100>`). ⚠️ Note that `ts` in these events
via API is `millis()`, not epoch (see [API-REST](API-REST.md) §6).

### 8.1 Reset Reasons (`esp_reset_reason()`)

`GET /api/v1/system` (`reset_reason`) and `/api/v1/diagnostics` return the
integer. The `/config/system` page translates it with this exact table:

| Value | Name | Meaning |
|-------|------|---------|
| 0 | `UNKNOWN` | Unknown |
| 1 | `POWERON` | Power-on / cold boot |
| 2 | `EXTERNAL` | External reset (`ESP_RST_EXT`) |
| 3 | `SOFTWARE` | Software reset (`ESP.restart()`) |
| 4 | `PANIC` | Exception / panic |
| 5 | `INT_WDT` | Interrupt watchdog |
| 6 | `TASK_WDT` | Task watchdog (SEMA's 10 s TWDT) |
| 7 | `WDT` | Other watchdog |
| 8 | `DEEPSLEEP` | Wake from deep sleep |
| 9 | `BROWNOUT` | Brownout |
| 10 | `SDIO` | SDIO reset |

## 9. Capability States (`Capability`)

`GET /api/v1/capabilities` iterates the enum and returns active ones. The 16
declared capabilities and their real state in v1.117.0:

| Capability | JSON Name | Active? | | Capability | JSON Name | Active? |
|------------|-----------|---------|-|------------|-----------|---------|
| `WiFi` | `wifi` | ✅ | | `Uart` | `uart` | ✅ |
| `Bluetooth` | `bluetooth` | ✅ | | `Can` | `can` | ✅ |
| `Ethernet` | `ethernet` | ❌ | | `Psram` | `psram` | ❌ |
| `Adc` | `adc` | ✅ | | `RtcGpio` | `rtc_gpio` | ✅ |
| `Dac` | `dac` | ✅ | | `DeepSleep` | `deep_sleep` | ✅ |
| `Pcnt` | `pcnt` | ✅ | | `DualCore` | `dual_core` | ✅ |
| `LedcPwm` | `ledc_pwm` | ✅ | | `Ieee802154` | `ieee802154` | ❌ |
| `I2c` | `i2c` | ✅ | | | | |
| `Spi` | `spi` | ✅ | | | | |

⚠️ The list is built **manually** in `SemaCore::setup()` with the classic ESP32
profile: identical on all boards (including S3, which has W5500 but reports
`Ethernet` inactive, and doesn't report `psram` even though S3 has PSRAM). The
`Wire.begin()` also doesn't use config pins: uses `SEMA_PIN_I2C_SDA`/`SCL`
(21/22) from `BoardProfile`.

## 10. Dashboard States (Web Session)

| Element | Behavior |
|---------|----------|
| `window.SEMA_AUTH` | Injected by `onRoot()`: `true` with session (or no login configured), `false` without session |
| `SEMA_AUTH === false` | Hides nav bar and edit bar; shows only theme + login button |
| Auto-refresh | `/api/v1/status`, `/api/v1/system`, `/api/v1/sensors` every **5 s**; charts every **60 s** |
| Theme and language | `localStorage`: `sema_theme` (`light`/`dark`) and `sema_lang` (`es`/`en`) — client-side |

## 11. Tasks, Modules, and Events: Count in `/api/v1/diagnostics`

| Field | Source | Typical Value |
|-------|--------|---------------|
| `tasks` | `Scheduler::count()` | **2** (`core.heartbeat`, `sensors.read`) |
| `modules` | `ModuleRegistry::count()` | **0** — `modules_.enableAll()` registers none |
| `events` | `EventLog::events().size()` | 1 (boot) + alarms, max 100 |
| `history.entries` / `history.max` | `HistoryStore::count()` / `maxEntries()` | `maxEntries` = **10000** |

## 12. Pending and Limitations

| Topic | State |
|-------|-------|
| `station_id` in measurements and payloads | ⚠️ Field always empty |
| Endpoint/page for energy profile | ❌ Doesn't exist (and profiles don't change behavior) |
| Deep sleep cycle (`PowerManager::sleep`) | ❌ Defined but never invoked |
| Bus error states via API | ❌ Not exposed |
| Health hysteresis / history | ❌ `health` is instantaneous snapshot |
| Session token refresh | ❌ Fixed per boot |
| Per-board capabilities (Board/Chip Profile) | ⚠️ Fixed list from classic ESP32 |
| Wake by `energy.rain_pin` | ⚠️ Armed but never sleeps |

---

## See Also

- [API-REST](API-REST.md) · [Configuration](Configuracion.md) · [Configuration Reference](Referencia-configuracion.md)
- [Diagnostics and Health](Diagnostico-y-salud.md) · [Enumerations and Types](Enumeraciones-y-tipos.md) · [Version Compatibility](Compatibilidad-de-versiones.md)
- [Connectivity and Network](Conectividad-y-red.md) · [Remote Communications](Comunicaciones-remotas.md) · [MQTT and WebSocket](MQTT-y-WebSocket.md)
- [Security](Seguridad.md) · [Energy and Consumption](Energia-y-consumo.md) · [Alarms and Rules](Alarmas-y-reglas.md)