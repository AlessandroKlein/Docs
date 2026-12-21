---
tags:
  - sema
  - api
---

# REST API

> **Type:** API | **Status:** Stable
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

**Comprehensive** reference to the SEMA local HTTP API. Everything that follows is
verified against `src/core/web/HttpServer.cpp` (2637 lines) and
`include/core/web/HttpServer.hpp`, which is where routes are recorded
(`HttpServer::begin`, lines 52–121).

## 1. General considerations

| Data | Value |
|------|-------|
| Server | `WebServer` from Arduino-ESP32 (`::WebServer server_`) |
| HTTP port | **80** (the `WebServer` of Arduino always uses 80) |
| API Base | `/api/v1` |
| Coding | JSON UTF-8 in response body (`application/json`) |
| Entry body | `server_.arg("plain")` → Raw JSON, without `form-urlencoded` |
| Collected headers | `X-API-Key` and `Cookie` (`server_.collectHeaders`) |
| Session timeout | **3,600,000 ms (1 h)**, *sliding* (refreshes on each valid request) |
| 404 | `onNotFound()` → `404 {"error":"not found"}` |
| Demo mode | `-D SEMA_DEMO=1` replaces `/api/v1/sensors` and `/api/v1/history` with dummy data |

The embedded dashboard is HTML served by the same server (see §14). All the
frontend (HTML/CSS/JS) is **embedded in the firmware**: there are no external assets
nor web filesystem.

## 2. Authentication

There are **two independent mechanisms** and three control functions
(`HttpServer.cpp:1280–1301` and `1465–1494`):

| Function | Accept | Rule |
|---------|--------|-------|
| `authorized()` | `X-API-Key` | Compare against `security.api_key`, `security.server_key` and the values ​​of `security.extra_keys`. If **three** are empty → returns `true` (first configuration) |
| `sessionAuthorized()` | `Cookie: sema_auth=<token>` | Random 16 hex token (`esp_random`) generated in `begin()`; expires at the hour; refreshes upon validation |
| `webAuthed()` | cookie **o** `X-API-Key` | `sessionAuthorized() \|\| authorized()`. If `security.password` is empty → `true` |

Practical consequences:

- **`server_key`** (Central Server key) is accepted as `X-API-Key` in
  **all** paths that pass through `webAuthed()`, including write paths
  configuration.
- The state **read-only** paths (`status`, `health`, `system`,
  `capabilities`, `network`, `energy`, `diagnostics`, `sensors`, `history`,
  `events`, `alarms`, `gpio` GET, `shift` GET, `modbus`, `can` GET, `lora` GET,
  `zigbee` GET) **they do not call any access control**: they are public.
- `POST /api/v1/ota` is the **only** route that uses `authorized()` instead of
  `webAuthed()`: **session cookie does not work for OTA**. See §12.

### 2.1 Login and rate limiting

| Route | Method | Body | Answers |
|------|--------|--------|------------|
| `/login` | GET | — | `200` with the HTML form |
| `/login` | POST | `application/x-www-form-urlencoded`: `username`, `password` | `302` + `Set-Cookie: sema_auth=<token>; Path=/; HttpOnly; SameSite=Strict` if match; `401` with the form if not; `429 text/plain` if blocked |
| `/logout` | GET | — | `302` to `/` and `Set-Cookie: sema_auth=; Path=/; Max-Age=0; SameSite=Strict` |

- Expected user: `security.username` or `"admin"` if empty.
- Expected password: `security.password`. **If it is empty it cannot be started
  session** (`ok` requires `sec.password.length() > 0`): passwordless web access
  is now open by `webAuthed()`.
- Rate limiting (D-0048): after **5 failed attempts** the login is blocked
  for **60 s** (`lockoutUntilMs_ = now + 60000`); the counter is reset to
  block. The crash response is `429 "Demasiados intentos. Reintentá más tarde."`.

## 3. Complete route map

`A` = authentication. `pública` = no control; `web` = `webAuthed()` (cookie or
`X-API-Key`); `key` = `authorized()` (`X-API-Key` only).

| Method | Route | A | Area | Condition |
|--------|------|---|------|-----------|
| GET | `/api/v1/status` | public | status | — |
| GET | `/api/v1/health` | public | status | — |
| GET | `/api/v1/system` | public | system | — |
| GET | `/api/v1/capabilities` | public | system | — |
| GET | `/api/v1/network` | public | network | — |
| GET | `/api/v1/energy` | public | energy | — |
| GET | `/api/v1/diagnostics` | public | diagnosis | — |
| GET | `/api/v1/forecast` | public | forecast | — |
| GET | `/api/v1/sensors` | public | sensors | — |
| GET | `/api/v1/history` | public | historical | — |
| GET | `/api/v1/events` | public | events | — |
| GET | `/api/v1/alarms` | public | events | — |
| GET | `/api/v1/gpio` | public | GPIO | — |
| POST | `/api/v1/gpio` | website | GPIO | — |
| GET | `/api/v1/shift` | public | expanders | — |
| POST | `/api/v1/shift` | website | expanders | — |
| GET | `/api/v1/config` | website | configuration | — |
| PUT | `/api/v1/config` | website | configuration | — |
| POST | `/api/v1/config/network` | website | configuration | — |
| POST | `/api/v1/config/system` | website | configuration | — |
| POST | `/api/v1/config/sensors` | website | configuration | — |
| POST | `/api/v1/config/io` | website | configuration | — |
| POST | `/api/v1/config/buses` | website | configuration | — |
| GET | `/api/v1/wifi/scan` | website | network | — |
| POST | `/api/v1/security/keys` | website | security | — |
| GET | `/api/v1/update/check` | website | OTA | — |
| GET | `/api/v1/backup` | website | backup | — |
| POST | `/api/v1/backup` | website | backup | `PUT /config` alias |
| POST | `/api/v1/restart` | website | system | — |
| POST | `/api/v1/ota` | key | OTA | — |
| POST | `/api/v1/wind/north` | website | weather vane | — |
| POST | `/api/v1/wind/resistors` | website | weather vane | — |
| GET | `/api/v1/modbus` | public | bus Modbus | `SEMA_USE_MODBUS` |
| GET | `/api/v1/modbus_tcp` | public | Modbus TCP | `SEMA_USE_MODBUS_TCP` |
| GET | `/api/v1/bacnet` | public | BACnet/IP | `SEMA_USE_BACNET` |
| GET | `/api/v1/mesh` | public | mesh ESP-NOW | `SEMA_USE_MESH_ESPNOW` |
| GET | `/api/v1/can` | public | CAN bus | `SEMA_USE_CAN` |
| POST | `/api/v1/can` | website | CAN bus | `SEMA_USE_CAN` |
| GET | `/api/v1/lora` | public | radio LoRa | `SEMA_USE_LORA` |
| POST | `/api/v1/lora` | website | radio LoRa | `SEMA_USE_LORA` |
| GET | `/api/v1/zigbee` | public | radio Zigbee | `SEMA_USE_ZIGBEE` |
| POST | `/api/v1/zigbee` | website | radio Zigbee | `SEMA_USE_ZIGBEE` |

All seven bus routes are wrapped in `#if SEMA_USE_MODBUS|CAN|LORA|ZIGBEE|MODBUS_TCP|BACNET|MESH_ESPNOW`
(`HttpServer.cpp`): if the flag is `0`, the route **does not exist** and responds
`404 {"error":"not found"}`. `SEMA_USE_SHIFT` **does not** condition `/api/v1/shift`.
The five boards of `platformio.ini` compile with the four classic flags in `1`;
`SEMA_USE_MODBUS_TCP` and `SEMA_USE_BACNET` are set to `0` (OFF) by default;
`SEMA_USE_MESH_ESPNOW` remains in `1` (ON) in `esp32doit-devkit-v1`.

## 4. State and system

### 4.1 `GET /api/v1/status`

Buffer `DynamicJsonDocument(256)`. It is the minimum identity of the station.

```json
{ "station": "SEMA-001", "name": "Estación Norte", "firmware": "1.117.0", "uptime_s": 12345 }
```

### 4.2 `GET /api/v1/health`

Buffer `768`. `sensors.error` is `count() - onlineCount()`.

```json
{
  "status": "HEALTHY",
  "uptime_s": 120,
  "free_heap": 210000,
  "sensors": { "total": 6, "online": 6, "error": 0 },
  "tasks": [
    { "name": "core.heartbeat", "healthy": true },
    { "name": "sensors.read", "healthy": true }
  ]
}
```

`status` ∈ `HEALTHY` · `DEGRADED` · `ERROR` (criteria in
[Identity-and-states](Identidad-y-estados.md)). The tasks listed are
registered in `HealthMonitor`: in v1.117.0 they are only `core.heartbeat`
(timeout 30 s) and `sensors.read` (timeout 60 s).

### 4.3 `GET /api/v1/system`

Buffer `2048`. It is the most complete identity endpoint.

```json
{
  "id": "SEMA-001",
  "name": "Estación Norte",
  "firmware": "1.117.0",
  "hw": "rev0",
  "config_schema": 1,
  "protocol": 1,
  "board": "esp32-wroom-4mb",
  "flash_mb": 4,
  "pins_from_file": false,
  "ap_mode": true,
  "demo": false,
  "native_eth": true,
  "spi_sck": 14,
  "spi_miso": 12,
  "spi_mosi": 15,
  "sd_cs": 4,
  "sd_enabled": false,
  "history_available": false,
  "shift_enabled": false,
  "modbus_tcp_enabled": false,
  "bacnet_enabled": false,
  "esp_temp": 41.2,
  "restart_count": 12,
  "reset_reason": 1,
  "wifi_ssid": "MiRed",
  "wifi_ip": "192.168.1.50",
  "wifi_host": "sema-001",
  "wifi_mdns": true,
  "reserved_pins": [14, 12, 15],
  "firmware_file": "sema_1.117.0_esp32-wroom-4mb.bin"
}
```

| Field | Origin |
|-------|--------|
| `board` / `flash_mb` / `native_eth` | `SEMA_BOARD_ID`, `SEMA_FLASH_MB`, `SEMA_NATIVE_ETH` (`include/hw/HwProfile.hpp`) |
| `pins_from_file` | `(SEMA_PINS_FROM_FILE != 0)` — `true` in the PCB variant (fixed pins), `false` in the modular one |
| `ap_mode` | `core_->wifi().isAp()` — `true` when WiFi is in AP mode (including emergency AP) |
| `spi_sck` / `spi_miso` / `spi_mosi` | `SEMA_SPI_SCK`, `SEMA_SPI_MISO`, `SEMA_SPI_MOSI` (12/14/15 on WROOM; 13/12/11 on S3) |
| `esp_temp` | `temperatureRead() - 10.0f` (coarse internal sensor correction) |
| `reset_reason` | `esp_reset_reason()` as integer (0 `UNKNOWN`, 1 `POWERON`, 3 `SW`, 4 `PANIC`, …) |
| `history_available` | `core_->history().sdEnabled()` |
| `reserved_pins` | Always SCK/MISO/MOSI; also the 10 RMII pins **only** if `SEMA_NATIVE_ETH && SEMA_USE_ETHERNET` and `ethernet.enabled` |
| `modbus_tcp_enabled` / `bacnet_enabled` | `(SEMA_USE_MODBUS_TCP != 0)` / `(SEMA_USE_BACNET != 0)` — `false` default |
| `mesh_enabled` | `(SEMA_USE_MESH_ESPNOW != 0)` — `true` in `esp32doit-devkit-v1` |
| `firmware_file` | `"sema_" + SEMA_FW_VERSION + "_" + SEMA_BOARD_ID + ".bin"` |

### 4.4 `GET /api/v1/capabilities`

Buffer `1024`. Loop through the `Capability` enum and add the name of the active ones.

```json
{ "capabilities": ["wifi","bluetooth","adc","dac","pcnt","ledc_pwm","i2c","spi","uart","can","rtc_gpio","deep_sleep","dual_core"] }
```

⚠️ **Known discrepancy:** `Capability::Ethernet`, `Capability::Psram` and
`Capability::Ieee802154` **never activated**: `SemaCore::setup()` declares the
Classic ESP32 base profile with a fixed list (`SemaCore.cpp:65–78`). In the
S3 board (W5500 by SPI) the list returned is identical. `capabilityName()`
returns `"ethernet"`, `"psram"` and `"ieee802154"`, but they are not issued today.

### 4.5 `GET /api/v1/network`

Buffer `384`.

```json
{ "mode": "STA", "connected": true, "ip": "192.168.1.50", "rssi": -55,
  "ethernet": { "enabled": false, "connected": false, "ip": "" } }
```

`mode` is `"AP"` when `WiFiManager::isAp()` is true — that is, also
when `STA` was requested but **SSID is empty** (drops to emergency AP). In AP
`connected` is always `true` and `rssi` is always `0`.

### 4.6 `GET /api/v1/energy`

Buffer `256`. `wake_reason` is numeric (`esp_sleep_get_wakeup_cause()`).

```json
{ "profile": "normal", "wake_reason": 0 }
```

`profile` ∈ `performance` · `normal` · `low_power` · `ultra_low_power`
(`energyProfileName`). The boot default is `normal`; **no endpoint for
change it** (internal `PowerManager::setProfile()` only). `wake_reason` is the
`esp_sleep_wakeup_cause_t` raw: 0 `UNDEFINED`, 2 `EXT0`, 3 `EXT1`, 4 `TIMER`,
5 `TOUCHPAD`, 6 `ULP`, 7 `GPIO`, 8 `UART`, 9 `WIFI` (see
[Identity-and-states](Identidad-y-estados.md) §5).

### 4.7 `GET /api/v1/diagnostics`

Buffer `1024`.

```json
{
  "firmware": "1.117.0", "hw": "rev0", "uptime_s": 3600, "free_heap": 198432,
  "reset_reason": 1, "health": "HEALTHY",
  "history": { "entries": 1200, "max": 10000 },
  "tasks": 2, "modules": 0, "events": 7,
  "i2c_devices": [ { "address": "0x76", "model": "BME280" } ]
}
```

`tasks` is the number of tasks in `Scheduler`, `modules` is the number of tasks in
`ModuleRegistry` (with `SensorModule` and `PublishersModule` registered by SemaGlue) and
`events` the size of `EventLog`. `i2c_devices` comes from the I²C scan of the
boot (`detectedDevices()`), with the formatted address `"0x%02X"`.

## 5. Sensors and history

### 5.1 `GET /api/v1/sensors`

Buffer `8192`. Returns catalog + current measurements + derived magnitudes +
the synthetic clock input.

```json
{
  "catalog": [ { "id": "EXT", "model": "BME280", "interface": "I2C", "healthy": true } ],
  "measurements": [
    { "sensor_id": "EXT", "channel_id": "temperature", "measurement": "temperature",
      "value": 23.4, "unit": "°C", "quality": "VALID", "sequence": 123 },
    { "sensor_id": "EXT", "channel_id": "dew_point", "measurement": "dew_point",
      "value": 11.2, "unit": "°C", "quality": "VALID", "sequence": 0 },
    { "sensor_id": "clock", "channel_id": "0", "measurement": "clock",
      "value": 1760000000, "unit": "epoch", "quality": "VALID", "sequence": 0 }
  ],
  "units": "metric"
}
```

- `unit` is converted according to `system.units` (`DerivedCalculator::convertUnit`): with
  `"imperial"` the temperature comes out in `°F`, the wind in `mph`, etc.
- `quality` uses `qualityName(Quality)` (see [Identity-and-states](Identidad-y-estados.md)).
- With `SEMA_DEMO=1` the complete response is fictitious (9 `interface:"demo"` sensors
  and ~18 magnitudes + derivatives), and `sequence` of the derivatives is `0`.

### 5.2 `GET /api/v1/history`

| Query | Values ​​| Default | Notes |
|-------|---------|---------|-------|
| `limit` | 1–**3000** | `50` | Out of range is ignored and remains 50 |
| `series` | `recent` \| `aggregated` | `recent` | `aggregated` read the hourly averages |
| `format` | `json` \| `csv` | `json` | `csv` adds `Content-Disposition: attachment; filename=sema_history.csv` and `Content-Type: text/csv` |

```json
{ "history": [ { "ts": 1760000000, "sensor": "EXT", "channel": "temperature",
                 "measurement": "temperature", "value": 23.4, "unit": "°C",
                 "quality": "VALID", "seq": 123 } ] }
```

Actual CSV (header + rows, `value` with 4 decimal places):

```csv
ts,sensor,channel,measurement,value,unit,quality,seq
1760000000,EXT,temperature,temperature,23.4000,°C,VALID,123
```

The dashboard uses `GET /api/v1/history?limit=3000` and the "Historical CSV" button uses
`?limit=3000&format=csv`. If microSD is disabled, the list returns empty
(no internal memory used). In `SEMA_DEMO=1` 320 dummy samples are returned
and **`limit`, `series` and `format`** are ignored.

### 5.3 `GET /api/v1/forecast`

Local short-term prediction of temperature, humidity, pressure, wind, rain,
CO₂, PM2.5 and PM10. Powered by `sema::ForecastEngine`
(`include/core/prediction/ForecastEngine.hpp`): each measurement comes through the hook
`forecastAddSample()` and the endpoint uses `forecastJson()`/`predict()`.

```json
{
  "predictions": [
    {
      "measurement": "temperature",
      "horizons": [
        { "hours": 3,  "available": true,  "value": 22.1, "confidence": 0.85 },
        { "hours": 6,  "available": true,  "value": 22.6, "confidence": 0.70 },
        { "hours": 12, "available": true,  "value": 21.9, "confidence": 0.55 },
        { "hours": 24, "available": true,  "value": 21.2, "confidence": 0.40 }
      ]
    },
    { "measurement": "humidity", "horizons": [ … ] },
    { "measurement": "rain", "horizons": [ … ] }
  ]
}
```

| Field | Detail |
|-------|---------|
| `measurement` | `temperature` · `humidity` · `rain` (always all three, in that order) |
| `hours` | Horizon: 3 · 6 · 12 · 24 |
| `available` | `false` if the magnitude does not have sufficient data (< 6 samples) or is unknown |
| `value` | Temperature/humidity in the sample unit; `rain` = expected additional precipitation (mm) on the horizon |
| `confidence` | [0..1], only valid when `available` is `true`; declines with the horizon and with little data |

The algorithm combines **linear regression** (trend over a window of up to 64
samples), **persistence** (last value) and **diurnal average** (24 bins per hour
UTC, for temperature/humidity only); for rainfall extrapolate the recent rate with
decay. Constant memory cost (~2 KB, no heap).

## 6. Events and alarms

### 6.1 `GET /api/v1/events`

Buffer `8192`. All of `EventLog` (maximum **100** entries).

```json
{ "events": [ { "ts": 123456, "type": "alarm", "source": "EXT",
                "rule": "high_temp", "severity": "WARNING", "value": 4150 } ] }
```

⚠️ `ts` is **`millis()` (uptime in ms)**, not epoch: `Event.timestampMs` is assigned
with `millis()` (`RuleEngine.cpp:35`, `SemaCore.cpp:210`).
`value` is `int32_t` and, for alarms triggered by rules, it is ok
**`valor_medido × 100`** (`static_cast<int32_t>(m.value * 100.0f)`): `4150` = 41.50.
`type` ∈ `sensor` · `rain` · `lightning` · `battery` · `network` · `alarm` ·
`system` · `wake` · `sleep`; `severity` ∈ `DEBUG` · `INFO` · `NOTICE` · `WARNING`
· `ERROR` · `CRITICAL`. `rule` is the `correlationId` (the name of the rule).

### 6.2 `GET /api/v1/alarms`

Buffer `8192`. Same as `events` but filtering `type == "alarm"`; **does not include
the key `type`**:

```json
{ "alarms": [ { "ts": 123456, "source": "EXT", "rule": "high_temp",
                "severity": "WARNING", "value": 4150 } ] }
```

## 7. Settings

### 7.1 `GET /api/v1/config` (web)

Returns the full configuration JSON **including keys**
(`security.api_key`, `security.server_key`, `security.password`). Buffer `16384` in
`ConfigManager::serialize`. Actual first-level keys (the field-by-field detail
is in [Configuration-reference](Referencia-configuracion.md)):

`schema_version` · `station` · `network` · `system` · `storage` · `security` ·
`energy` · `publishers` · `rules` · `calibrations` · `sensors` · `gpio` ·
`mcp23s17_cs` · `mcp23s17_pins` · `shift_registers` · `spi_expanders` · `modbus` ·
`can` · `modbus_tcp` · `bacnet` · `lora` · `zigbee` · `ethernet` · `i2c_sda` · `i2c_scl`.

Skeleton of the response (values = factory defaults):

```json
{
  "schema_version": 1,
  "station": { "id": "SEMA-001", "name": "Estación Norte" },
  "network": { "mode": "STA", "ssid": "", "password": "", "hostname": "sema-001",
               "mdns": true, "ip": "", "gateway": "", "subnet": "", "dns": "" },
  "system": { "timezone": "America/Argentina/Buenos_Aires", "ntp_server": "pool.ntp.org",
              "log_level": "INFO", "units": "metric", "lang": "es", "altitude": 0,
              "wind_north_offset": 0, "wind_direction_pin": 0, "wind_rpull": 10000,
              "wind_resistors": [8 valores] },
  "storage": { "backend": "littlefs", "retention_days": 30, "sd_enabled": false, "sd_cs": 4 },
  "security": { "api_key": "", "server_key": "", "username": "", "password": "", "extra_keys": "{}" },
  "energy": { "rain_pin": 0 },
  "publishers": { "webhook_url": "", "mqtt_host": "", "mqtt_port": 1883,
                  "mqtt_topic": "sema/measurement", "mqtt_user": "", "mqtt_pass": "" },
  "rules": [], "calibrations": [], "sensors": [], "gpio": [],
  "mcp23s17_cs": 0, "mcp23s17_pins": [16 valores],
  "shift_registers": [], "spi_expanders": [],
  "modbus": { "enabled": false, "rx": 16, "tx": 17, "de_re": 0, "uart": 0, "uart_port": 0,
              "baud": 9600, "slave_id": 1, "register": 0, "count": 4, "transceiver": 1 },
  "can": { "enabled": false, "tx": 5, "rx": 4, "speed": 500000, "transceiver": 1, "rs": 0 },
  "modbus_tcp": { "enabled": false, "port": 502, "unit_id": 1 },
  "bacnet": { "enabled": false, "device_instance": 1000, "network_number": 0, "udp_port": 47808 },
  "lora": { "enabled": false, "cs": 5, "rst": 14, "dio1": 26, "busy": 27,
            "frequency": 915, "bandwidth": 125, "spreading": 7, "coding_rate": 5, "tx_power": 14 },
  "zigbee": { "enabled": false, "rx": 16, "tx": 17, "uart": 0, "uart_port": 0, "baud": 115200 },
  "ethernet": { "enabled": false, "mdc": 23, "mdio": 18, "phy_addr": 1, "power": -1,
                "cs": 5, "rst": -1, "irq": 4, "sck": 18, "miso": 19, "mosi": 21 },
  "i2c_sda": 21, "i2c_scl": 22
}
```

`rules` and `calibrations` are empty by default, but are **not** empty in
runtime: without configured rules the kernel loads into memory
`high_temp` (`EXT`/`temperature`/`gt`/`40`) and no calibrations apply
`gain 1.0 / offset 0 / rango -40…85` to `EXT:temperature` and `INT:temperature`
(`SemaCore::applyRules` / `applyCalibrations`); those defaults are **not** reflected in
this JSON until they are saved.


### 7.2 `PUT /api/v1/config` (web)

Applies a complete JSON **transactionally** (`ConfigManager::applyJson` →
`validate()` + `save()` with rollback).

```
PUT /api/v1/config
Content-Type: application/json
Cookie: sema_auth=<token>

{ "schema_version": 1, "station": { "id": "SEMA-001", "name": "Norte" }, ... }
```

| Answer | When |
|-----------|--------|
| `200 {"ok":true}` | Applied and persisted |
| `400 {"error":"body required"}` | Without body |
| `400 {"error":"invalid config"}` | Invalid JSON or `validate()` fails |
| `401 {"error":"unauthorized"}` | No session or `X-API-Key` |

When applied, the handler re-applies hot: sensors, rulers, calibrations,
GPIO, publishers, shift and — depending on flags — Modbus, CAN, LoRa, Zigbee and Ethernet
(`HttpServer.cpp:1871–1897`). **Never restarts.**

Validation rules (`ConfigManager::validate`): `schema_version == 1`,
`station.id` non-empty, `network.mode` ∈ `STA`/`AP`,
`storage.backend` ∈ `littlefs`/`flash`/`sd`. Any other key is ignored
silently or takes its default (`|` from ArduinoJson).

### 7.3 `POST /api/v1/config/network` (web)

| Field | Default if missing |
|-------|------------------|
| `mode` | `"STA"` |
| `ssid`, `password`, `hostname`, `ip`, `gateway`, `subnet`, `dns` | `""` |
| `mdns` | `true` |

```json
{ "mode": "STA", "ssid": "MiRed", "password": "secreto", "hostname": "sema-001", "mdns": true }
```

Answers: `200 {"ok":true}` · `400 {"error":"body required"}` ·
`400 {"error":"invalid json"}` · `401` · `500 {"error":"config apply failed"}`.
⚠️ **Reboots alone**: after answering `delay(300)` and `ESP.restart()` ago. Also
resets if you only changed `hostname` or `mdns` (the network page uses this same
endpoint for mDNS). Parsing buffer: `512`.

### 7.4 `POST /api/v1/config/system` (web)

Buffer `512`. Accepted and default keys: `timezone` →
`"America/Argentina/Buenos_Aires"`, `ntp_server` → `"pool.ntp.org"`, `units` →
`"metric"`, `lang` → `"es"`, `sd_enabled` → `false`, `sd_cs` → `4`. **Does not restart**;
`sd_enabled` is applied only when restarting (`HistoryStore::enableSd` runs on
`setup()`), and the website itself warns "Saved (restart to apply)."

```json
{ "timezone": "America/Argentina/Buenos_Aires", "ntp_server": "pool.ntp.org" }
```

### 7.5 `POST /api/v1/config/sensors` (web)

Buffer `8192`. The `sensors` array **replaces** the entire list
(`next.sensors.clear()`). Keys per sensor and defaults:

| Key | Default | Field |
|-------|---------|-------|
| `id` | `""` | logical id |
| `model` | `""` | catalog model (21 unique chains; ADC/PCNT have descriptive variants) |
| `enabled` | `false` | enabled |
| `address` | `0` | I²C address |
| `rom` | `""` | 1-Wire ROM (16 hex) |
| `sda` / `scl` | `21` / `22` | I²C pins |
| `pin` | `0` | Generic GPIO |
| `rx` / `tx` | `0` / `0` | UART |
| `channel` | `""` | logical channel |
| `unit` | `""` | unit |
| `scale` / `offset` | `1.0` / `0.0` | scaling |

```json
{ "sensors": [ { "id": "EXT", "model": "BME280", "enabled": true,
                 "address": 118, "sda": 21, "scl": 22,
                 "channel": "temperature", "unit": "°C", "scale": 1, "offset": 0 } ] }
```

Answers: `200 {"ok":true}` (hot call `core_->applySensors()`) ·
`400` · `401` · `500`. ⚠️ The keys `bus`, `uart` and `uart_port` (expanders
SC18IS602B/MAX14830) **are read** from the config and the website **does send them**, but this
handler **does not** write them: saving sensors from the web loses them (they go back to `0`).
See §11 and [Remote-Communications](Comunicaciones-remotas.md).

### 7.6 `POST /api/v1/config/io` (web)

Buffer `4096`. Block `mcp23s17_cs` + `mcp23s17_pins[16]`,
`shift_registers[]` (only if `SEMA_USE_SHIFT`, which is **0** in all
plates), `spi_expanders[]` (`type`, `cs`) and `gpio[]` (`id`, `pin`, `mode`,
`initial`, `expander`). When you answer OK, call `applyGpio()` and `applyShift()`.

```json
{ "mcp23s17_cs": 0, "mcp23s17_pins": [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
  "shift_registers": [], "spi_expanders": [ { "type": "MAX14830", "cs": 15 } ],
  "gpio": [ { "id": "relay", "pin": 26, "mode": "output", "initial": 0, "expander": 0 } ] }
```

### 7.7 `POST /api/v1/config/buses` (web)

Buffer `4096`. Sub-objects and keys (with defaults):

| Block | Keys |
|--------|--------|
| root | `i2c_sda` (21), `i2c_scl` (22), `sd_cs` (4) |
| `modbus` | `enabled` (false), `rx` (16), `tx` (17), `de_re` (0), `uart` (0), `uart_port` (0), `transceiver` (1) |
| `can` | `enabled` (false), `tx` (5), `rx` (4), `transceiver` (1), `rs` (0) |
| `modbus_tcp` | `enabled` (false), `port` (502), `unit_id` (1) |
| `bacnet` | `enabled` (false), `device_instance` (1000), `network_number` (0), `udp_port` (47808) |
| `lora` | `enabled` (false), `cs` (10), `rst` (14), `dio1` (26), `busy` (27) |
| `zigbee` | `enabled` (false), `rx` (18), `tx` (19), `uart` (0), `uart_port` (0) |
| `ethernet` | `enabled` (false), `mdc` (23), `mdio` (18), `cs` (5) |

```json
{ "i2c_sda": 21, "i2c_scl": 22, "sd_cs": 4,
  "modbus": { "enabled": true, "rx": 16, "tx": 17, "de_re": 4, "uart": 0, "uart_port": 0 },
  "can": { "enabled": false, "tx": 5, "rx": 4 },
  "modbus_tcp": { "enabled": false, "port": 502, "unit_id": 1 },
  "bacnet": { "enabled": false, "device_instance": 1000, "network_number": 0, "udp_port": 47808 },
  "lora": { "enabled": false, "cs": 10, "rst": 14, "dio1": 26, "busy": 27 },
  "zigbee": { "enabled": false, "rx": 18, "tx": 19, "uart": 0, "uart_port": 0 },
  "ethernet": { "enabled": false, "mdc": 23, "mdio": 18, "cs": 5 } }
```

⚠️ This handler **only persists**: it does not call `applyModbus()`, `applyCan()`,
`applyModbusTcp()`, `applyBacnet()`, `applyLora()`, `applyZigbee()` or
`applyEthernet()`. Buses are not configured
this way: the web saves and then fires `POST /api/v1/restart`. Furthermore
**does not** expose `baud`, `slave_id`, `register`, `count` (Modbus), `speed` (CAN),
`frequency`/`bandwidth`/`spreading`/`coding_rate`/`tx_power` (LoRa), `baud`
(Zigbee) nor `phy_addr`/`power`/`rst`/`irq`/`sck`/`miso`/`mosi` (Ethernet): those
Values are only changed with `PUT /api/v1/config`. See
[Remote-Communications](Comunicaciones-remotas.md).

## 8. Network and WiFi

### 8.1 `GET /api/v1/wifi/scan` (web)

Buffer `8192`. Run `WiFi.scanNetworks()`; if it returns `< 0` wait 200 ms and
retry once; if it fails again, the list is empty (no HTTP error).
Returns at most **40** networks and clears the results with `WiFi.scanDelete()`.

```json
{ "networks": [ { "ssid": "MiRed", "rssi": -55, "secure": true } ] }
```

`rssi` in dBm; `secure` is `encryptionType(i) != WIFI_AUTH_OPEN`. The web orders
by client-side downstream `rssi`. In AP mode the scan can return
an empty list based on the radio status.

## 9. Security

### 9.1 `POST /api/v1/security/keys` (web)

Buffer `1024`. Generates and revokes additional keys (`security.extra_keys`, a JSON
`{"nombre":"clave"}`).

```json
{ "action": "generate", "name": "Cliente 1" }
```

| Answer | Case |
|-----------|------|
| `200 {"ok":true,"name":"Cliente 1","key":"a1b2…"}` | `generate`: **32 hex** key (16 bytes of `esp_random`) |
| `200 {"ok":true,"name":"Cliente 1"}` | `revoke` (without `key`) |
| `400 {"error":"action/name required"}` | `action` or `name` is missing |
| `400 {"error":"unknown action"}` | `action` other than `generate`/`revoke` |
| `500 {"error":"extra_keys parse"}` | `extra_keys` corrupted in NVS |
| `500 {"error":"config apply failed"}` | Could not persist |

There is no dedicated endpoint for `api_key`, `server_key`, `username` or `password`:
They are edited with `PUT /api/v1/config` (this is what page `/config/security` does).

## 10. GPIO and expanders

| Route | Body | Answer |
|------|--------|-----------|
| `GET /api/v1/gpio` | — | `{"gpio":[{"id":"relay","pin":26,"mode":"output","value":0}]}` |
| `POST /api/v1/gpio` (web) | `{"pin":26,"value":1}` | `200 {"ok":true}` · `400 {"error":"missing body"}` · `400 {"error":"invalid json"}` |
| `GET /api/v1/shift` | — | `{"value":123}` |
| `POST /api/v1/shift` (web) | `{"value":255}` | `200 {"ok":true}` · `400 {"error":"missing body"}` · `400 {"error":"invalid json"}` |

`GET /api/v1/gpio` only lists the pins declared in `gpio[]` (with their `mode` and the
current reading of `GpioManager::read`). `POST` writes **without validating** that the pin
is declared: `value` is `int` and `pin` is `uint8_t` (a pin > 255 is truncated).
`POST /api/v1/shift` writes the byte to 74HC595 and `GET` reads it from 74HC165 or
returns the last value written. The shift registers driver is in **beta**:
`SEMA_USE_SHIFT` is `0` by default (`HwProfile.hpp:68`), so
`shift_enabled` in `/api/v1/system` is `false` even though the routes are responsive.

## 11. Buses Modbus / CAN / LoRa / Zigbee

### 11.1 `GET /api/v1/modbus` (`SEMA_USE_MODBUS`)

Buffer `1024`. **Triggers a reading** Modbus RTU (`readHoldingRegisters`) and
returns the result.

```json
{ "ready": true, "result": 0, "values": [ 512, 300, 0, 0 ] }
```

- `ready`: The bus has been configured (`apply()` with `enabled: true`).
- `result`: `ModbusMaster` error code — `0` = `ku8MBSuccess`; if the bus does not
  is ready, `read()` cuts with `0xFF` before touching the port.
- `values`: `registerCount` raw (unscaled) 16-bit registers from
  `registerAddr`.

Parameters (only for `PUT /api/v1/config` → `modbus`): `baud` (9600), `slave_id`
(1), `register` (0), `count` (4). He is **master of a single slave**.

### 11.2 `GET` / `POST /api/v1/can` (`SEMA_USE_CAN`)

`GET` (public, buffer `256`) tries to receive **a** frame and does not block:

```json
{ "ready": true, "received": true, "id": 291, "extd": false, "data": [1,2,3,4,5,6,7,8] }
```

No plot: `{ "ready": true, "received": false }`.

`POST` (web) transmits:

```json
{ "id": 291, "extd": false, "data": [1,2,3,4,5,6,7,8] }
```

| Answer | Case |
|-----------|------|
| `200 {"ok":true}` | `twai_transmit` OK (timeout 1000 ms) |
| `500 {"error":"send failed"}` | Not ready or transmission error |
| `400 {"error":"missing body"}` / `400 {"error":"invalid json"}` | Absent or invalid body |

The `data` is trimmed to **8 bytes** (`dlc`). The baudrate and pins come out of the
config (`speed` default 500000).

### 11.3 `GET` / `POST /api/v1/lora` (`SEMA_USE_LORA`)

`GET` (public, buffer `512`) tries to read a packet:

```json
{ "ready": true, "received": true, "data": [72, 111, 108, 97] }
```

`POST` (web) transmits an array of bytes (`data`, maximum **64**):

```json
{ "data": [72, 111, 108, 97] }
```

`200 {"ok":true}` or `500 {"error":"send failed"}` (in addition to `400`/`401`).
empty `data` or `len == 0` → `send()` returns `false` → `500`.

### 11.4 `GET` / `POST /api/v1/zigbee` (`SEMA_USE_ZIGBEE`)

`GET` (public, buffer `512`) consumes the last message received from
co-processor:

```json
{ "ready": true, "received": true, "src": 4660, "data": [1, 2, 3] }
```

`src` is the short source address (`lastSrc()`, in decimal) and is `0` otherwise
there is message

`POST` (web) sends a `AF_DATA_REQUEST`:

```json
{ "destination": 4660, "data": [1, 2, 3] }
```

`data` maximum **110** bytes; `destination` is `uint16` (destination/source endpoint
fixed in `0x01`, cluster `0x0001`). Answers `200 {"ok":true}` /
`500 {"error":"send failed"}` / `400` / `401`.

### 11.5 `GET /api/v1/modbus_tcp` (`SEMA_USE_MODBUS_TCP`)

`GET` (public, buffer `256`) returns the status of the Modbus TCP server (without
trigger readings):

```json
{ "ready": true, "enabled": false, "port": 502, "unit_id": 1, "holding_count": 64, "coil_count": 64 }
```

- `ready`: `apply()` was executed with `enabled: true` and the socket was left listening on
  `INADDR_ANY:502`.
- The 64 holding registers are mapped to the measurements (×100, big-endian) and the 64
  coils to the input GPIOs. They only exist when `SEMA_USE_MODBUS_TCP` compiles to `1`.

Configuration by `POST /api/v1/config/buses` → `modbus_tcp{enabled,port,unit_id}`.

### 11.6 `GET /api/v1/bacnet` (`SEMA_USE_BACNET`)

`GET` (public, buffer `256`) returns the status of device BACnet/IP:

```json
{ "ready": true, "enabled": false, "device_instance": 1000, "network_number": 0,
  "udp_port": 47808, "analog_count": 0, "binary_count": 0 }
```

- `ready`: `apply()` was executed with `enabled: true` and the UDP socket was left in the
  port BAC0 (47808).
- `analog_count` / `binary_count`: number of Analog/Binary Input objects mapped
  from measurements and GPIOs (≤ 32 each).
- Services: Who-Is→I-Am and ReadProperty→ComplexAck. No VOCs, alarms or BBMD.

Configuration by `POST /api/v1/config/buses` → `bacnet{enabled,device_instance,network_number,udp_port}`.

## 12. OTA, backup, reboot and update

### 12.1 `POST /api/v1/ota` (`X-API-Key` only)

```
POST /api/v1/ota
X-API-Key: <api_key|server_key|extra_key>
Content-Type: multipart/form-data
X-SHA256: <64 hex opcional>

<form-data con el .bin>
```

It is a mixed path: `server_.on("/api/v1/ota", HTTP_POST, onOta, onOtaUpload)`. The
upload runs first (`onOtaUpload`) and then the closing handler (`onOta`).

| Answer | Case |
|-----------|------|
| `200 {"ok":true}` (and restart after 100 ms) | Written firmware and correct/missing SHA |
| `401 {"error":"unauthorized"}` | `authorized()` false |
| `400 {"error":"sha256 mismatch"}` | `X-SHA256` present (64 hex) and the SHA-256 of the partition does not match |

Actual behavior: authorization is evaluated **when starting** the upload; if it fails,
nothing is written. The SHA-256 verification is calculated by reading the partition
Full update with mbedTLS. Without header `X-SHA256` (or with length ≠ 64)
there is no verification and the firmware is applied the same.

⚠️ **Functional discrepancy:** since this route uses `authorized()` and not
`webAuthed()`, **session cookie not enough**. The `/config/system` page
upload firmware with `XMLHttpRequest` + `FormData` (`firmware` field) **without**
send `X-API-Key`, so uploading from the web only works while
`api_key`, `server_key` and `extra_keys` are all empty. with a key
configured, the website shows "Uploading N%" and the server responds `401`.

### 12.2 `GET /api/v1/backup` (web)

Buffer `8192`. Complete config + self-describing metadata:

```json
{ "schema_version": 1, "station": { "...": "..." },
  "backup_format": "sema-backup", "backup_version": 1,
  "firmware": "1.117.0", "timestamp": 12345 }
```

`timestamp` is `millis()/1000` (uptime, not epoch). The fields `backup_*`,
`firmware` and `timestamp` **are ignored when restoring**. Errors:
`401 {"error":"unauthorized"}` · `500 {"error":"serialization failed"}` ·
`500 {"error":"internal"}`.

### 12.3 `POST /api/v1/backup` (web)

Exact alias of `PUT /api/v1/config`: restores the configuration. Same
answers (`200 {"ok":true}` / `400 {"error":"invalid config"}`).

### 12.4 `POST /api/v1/restart` (web)

Without body. Responds `200 {"ok":true}` and restarts after 100 ms.

### 12.5 `GET /api/v1/update/check` (web)

Buffer `512`. Query `https://raw.githubusercontent.com/AlessandroKlein/SEMA/refs/heads/main/firmware_manifest.json`
with `WiFiClientSecure::setInsecure()` and timeout of 8 s.

```json
{ "current": "1.116.0", "latest": "1.117.0", "update": true,
  "url": "https://github.com/AlessandroKlein/SEMA/releases/tag/v1.117.0" }
```

- If the download fails, `latest` remains `""` and `update` in `false` (HTTP `200`
  same: the website shows "Could not consult GitHub").
- `setInsecure()` is used **only** to read the version; the real OTA does not validate
  certificate, validates SHA-256 optional.
- This route opens a TLS connection: **without Internet** takes up to 8 s and returns
  `latest: ""`.

### 12.6 OTA Advanced v1.115.0

New endpoints added in v1.115.0 for full firmware lifecycle management.

#### 12.6.1 `POST /api/v1/ota/rollback` (web)

Manual rollback to the previous partition.

```
POST /api/v1/ota/rollback
X-API-Key: <api_key|server_key|extra_key>  (o cookie de sesión)
```

**Answer**:
```json
{ "ok": true, "from": "ota_1", "to": "factory" }
```

Change the boot partition to the previous one (`esp_ota_set_boot_partition(previous)`) and reboot after 100 ms.

#### 12.6.2 `GET /api/v1/ota/status` (web)

Status of OTA partitions.

```
GET /api/v1/ota/status
Cookie: sema_auth=<token>  (o X-API-Key)
```

**Answer**:
```json
{
  "partitions": [
    {
      "label": "ota_0",
      "type": "app",
      "subtype": 16,
      "address": "0x10000",
      "size": 1835008,
      "running": true,
      "state": "VALID"
    },
    {
      "label": "ota_1",
      "type": "app",
      "subtype": 16,
      "address": "0x1D0000",
      "size": 1835008,
      "running": false,
      "state": "NEW"
    },
    {
      "label": "otadata",
      "type": "data",
      "subtype": "ota",
      "address": "0xE000",
      "size": 8192,
      "running": false,
      "state": "metadata"
    }
  ]
}
```

States: `NEW`, `PENDING_VERIFY`, `VALID`, `INVALID`, `ABORTED`, `UNDEFINED`.

#### 12.6.3 `GET /api/v1/ota/check` (web)

Check release in GitHub (improvement of legacy endpoint `/api/v1/update/check`).

```
GET /api/v1/ota/check
Cookie: sema_auth=<token>  (o X-API-Key)
```

**Answer**:
```json
{
  "current": "1.117.0",
  "latest": "1.117.0",
  "update": false,
  "url": "https://github.com/AlessandroKlein/SEMA/releases/tag/v1.117.0",
  "sha256": "DE792E9217493E682BA246E413F32AA2DA7875EC273476460971B09D2A030224",
  "notes": "Release notes..."
}
```

Uses GitHub (`/repos/AlessandroKlein/SEMA/releases/latest`) API with `WiFiClientSecure` (configurable with mTLS).

#### 12.6.4 `GET /api/v1/ota/download` (web)

Download firmware from URL (GitHub Release) with **HTTP Range support** for resuming.

```
GET /api/v1/ota/download?url=<github_asset_url>&sha256=<64_hex>
Cookie: sema_auth=<token>  (o X-API-Key)
```

**Supported headers**:
- `Range: bytes=START-END` or `Range: bytes=START-`
- Response `206 Partial Content` with `Content-Range`, `Accept-Ranges: bytes`

**Parameters**:
- `url` (required): Asset URL in GitHub Release
- `sha256` (optional): SHA-256 expected for verification

#### 12.6.5 `GET/POST /api/v1/ota/mtls` (web)

mTLS configuration for secure OTA.

**GET** - View current configuration:
```
GET /api/v1/ota/mtls
Cookie: sema_auth=<token>  (o X-API-Key)
```

**POST** - Configure certificates:
```
POST /api/v1/ota/mtls
Content-Type: application/json
Cookie: sema_auth=<token>  (o X-API-Key)

{
  "client_cert": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----",
  "client_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----",
  "ca_cert": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----",
  "verify_server": true,
  "enabled": true
}
```

**GET response**:
```json
{
  "mtls_enabled": true,
  "verify_server": true,
  "has_client_cert": true,
  "has_client_key": true,
  "has_ca_cert": true
}
```

Certificates are stored in memory and used in `WiFiClientSecure` for OTA connections to GitHub.

#### 12.6.6 `GET /api/v1/ota/binary` (web)

Download the **compiled and flashed** firmware directly from the running partition with Range support.

```
GET /api/v1/ota/binary
Cookie: sema_auth=<token>  (o X-API-Key)
```

**Response headers**:
- `Content-Type: application/octet-stream`
- `Content-Disposition: attachment; filename="sema_1.117.0_esp32-wroom-4mb.bin"`
- `Accept-Ranges: bytes`
- `Content-Range: bytes START-END/TOTAL` (if Range)
- `Content-Length: SIZE`

Supports header `Range` for block downloads.

## 13. Dashboard

The dashboard on the cover (`GET /`) is an embedded HTML page (without Gridstack since
v1.114.0): connected sensor cards and predictions section. There are no routes
external assets: the HTML/CSS/JS is embedded in PROGMEM (`HttpServer.cpp`), so
there is no `/favicon.ico` or any other asset; any other route falls into `onNotFound`
→ `404` JSON.

## 14. HTML pages

They all return `200 text/html`. Except `/login`, they serve the **login screen** if
`webAuthed()` is false instead of a `401`.

| Route | Content |
|------|-----------|
| `GET /` | Cover (clean dashboard): connected sensor cards + predictions. Inject `window.SEMA_AUTH=<true\|false>`; no session hides the menu and editing controls. Refreshes `/api/v1/sensors` every **5 s** |
| `GET /sensors` | Sensor view (refresh every 5 s) |
| `GET /events` | View of events and alarms (refresh every 5 s) |
| `GET /config/network` | WiFi (STA/AP), Static IP, mDNS, Scanning |
| `GET /config/security` | Station name, login, API keys |
| `GET /config/system` | Status, NTP/Zone, Drives, Language, microSD, OTA, CSV, Reset |
| `GET /config/wind` | Vane: resistances and north calibration |
| `GET /config/sensors` | Catalog of sensors, bus pins, expanders |

Pages use own i18n (`es`/`en`) in `localStorage` (`sema_lang`) and theme
light/dark (`sema_theme`).

## 15. Error codes

| Code | Typical body | Meaning |
|--------|---------------|-------------|
| `200` | `{"ok":true}` / payload | Success |
| `302` | — | Successful login/logout (with `Location`) |
| `400` | `{"error":"body required"}` | The body is missing (`plain`) |
| `400` | `{"error":"invalid json"}` | Malformed JSON |
| `400` | `{"error":"invalid config"}` | `PUT /config` or `/backup`: validation failed |
| `400` | `{"error":"missing body"}` | Same as `body required` in GPIO/shift/wind CAN/LoRa/Zigbee |
| `400` | `{"error":"action/name required"}` · `unknown action` | `/security/keys` |
| `400` | `{"error":"wind direction not configured"}` | `/wind/north` with `wind_direction_pin = 0` |
| `400` | `{"error":"sha256 mismatch"}` | OTA with wrong SHA |
| `401` | `{"error":"unauthorized"}` | `webAuthed()`/`authorized()` false |
| `401` | Form HTML | `POST /login` with incorrect credentials |
| `404` | `{"error":"not found"}` | Non-existent route or bus not compiled |
| `429` | `text/plain` | Login blocked for 60 seconds due to 5 failures |
| `500` | `{"error":"config apply failed"}` | Config persistence failed |
| `500` | `{"error":"serialization failed"}` / `internal` | `/config` or `/backup` |
| `500` | `{"error":"send failed"}` | CAN/LoRa/Zigbee transmission failed |

## 16. Implementation limits

| Appearance | Actual value |
|---------|------------|
| History buffer | `limit` maximum **3000** entries per request |
| `EventLog` buffer | **100** events |
| `HistoryStore::maxEntries` | **10000** |
| Networks by scanning | **40** |
| Bytes per CAN frame | **8** |
| Bytes per packet LoRa | **64** (`GET` and `POST`) |
| Bytes per message Zigbee | **110** |
| Extra keys | **32 hex** key |
| `update/check` TLS Timeout | **8000 ms** |
| Webhook HTTP Timeout | **2000 ms** (see [MQTT-and-WebSocket](MQTT-y-WebSocket.md)) |
| JSON Documents | `256`–`16384` according to handler (`/sensors` 8192, `/history` 16384, `/config` 16384) |

❌ **Not implemented:** pagination, filters by date range in `/history`,
role authentication, local HTTPS, CORS, `OPTIONS`, `DELETE`, endpoint for
change power profile, endpoint for `altitude`/`rain_pin`/`rules`/
`calibrations` (via `PUT /api/v1/config` only), and automatic discovery
(mDNS advertises `_http._tcp` on port 80 but there is no `_sema._tcp`).

---

## See also

- [Configuration](Configuracion.md) · [Configuration-reference](Referencia-configuracion.md) · [Modifiable-variables](Variables-modificables.md)
- [Security](Seguridad.md) · [OTA-and-Update](OTA-y-Actualizacion.md) · [Backup-and-restore](Backup-y-restauracion.md)
- [Connectivity-and-network](Conectividad-y-red.md) · [Remote-communications](Comunicaciones-remotas.md) · [MQTT-and-WebSocket](MQTT-y-WebSocket.md)
- [Identity-and-states](Identidad-y-estados.md) · [Enumerations-and-types](Enumeraciones-y-tipos.md) · [Storage-and-history](Almacenamiento-e-historico.md)
