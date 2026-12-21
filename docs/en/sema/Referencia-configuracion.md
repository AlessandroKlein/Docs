---
tags:
  - sema
  - configuration
  - reference
---

# Configuration Reference (JSON)

> **Type:** Reference | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

**Exhaustive** reference of all keys that `ConfigManager` reads and writes
(`include/core/ConfigManager.hpp` + `src/core/ConfigManager.cpp`). This is the
same document persisted in LittleFS (`/config.json`) and exchanged via
`GET`/`PUT /api/v1/config` and `GET`/`POST /api/v1/backup`.

!!! info "How to read the tables"
    - **Key**: exact name in the JSON.
    - **Type**: value type as interpreted by ArduinoJson.
    - **Default**: the value used when the key is **missing**. It is the
      parser's default (`doc["..."] | <valor>`), which is what the device
      actually sees when you send an incomplete JSON or restore a backup.
    - **Req.**: `No` = optional; `Sí` = required; `Cond.` = conditional.
    - The entire JSON is a single object; no duplicate top-level keys.

---

## 1. Complete Verified Example

```json
{
  "schema_version": 1,
  "station": { "id": "SEMA-001", "name": "Estación Norte" },
  "network": {
    "mode": "STA",
    "ssid": "MiRed",
    "password": "clave-wifi",
    "hostname": "sema-001",
    "mdns": true,
    "ip": "",
    "gateway": "",
    "subnet": "",
    "dns": ""
  },
  "system": {
    "timezone": "America/Argentina/Buenos_Aires",
    "ntp_server": "pool.ntp.org",
    "log_level": "INFO",
    "units": "metric",
    "lang": "es",
    "altitude": 25.0,
    "wind_north_offset": 0.0,
    "wind_direction_pin": 34,
    "wind_rpull": 10000.0,
    "wind_resistors": [33000.0, 8200.0, 1000.0, 2200.0, 3900.0, 16000.0, 120000.0, 64900.0]
  },
  "storage": { "backend": "littlefs", "retention_days": 30, "sd_enabled": true, "sd_cs": 4 },
  "security": {
    "api_key": "clave-web-local",
    "server_key": "clave-servidor-central",
    "username": "admin",
    "password": "clave-login",
    "extra_keys": "{\"Cliente 1\":\"2f9c1d4b7a0e83561cb2f47a9de01357\"}"
  },
  "energy": { "rain_pin": 4 },
  "publishers": {
    "webhook_url": "https://example.com/hook",
    "mqtt_host": "broker.local",
    "mqtt_port": 1883,
    "mqtt_topic": "sema/measurement",
    "mqtt_user": "sema",
    "mqtt_pass": "clave-mqtt"
  },
  "sensors": [
    { "id": "EXT", "model": "BME280", "enabled": true, "address": 0, "rom": "",
      "sda": 21, "scl": 22, "bus": 0, "uart": 0, "uart_port": 0, "pin": 0,
      "rx": 0, "tx": 0, "channel": "", "unit": "", "scale": 1.0, "offset": 0.0 },
    { "id": "SOIL", "model": "DS18B20", "enabled": true, "address": 0,
      "rom": "28FF64A1B2C3D4E5", "sda": 21, "scl": 22, "bus": 0, "uart": 0,
      "uart_port": 0, "pin": 4, "rx": 0, "tx": 0, "channel": "", "unit": "",
      "scale": 1.0, "offset": 0.0 },
    { "id": "PM", "model": "PMS5003", "enabled": true, "address": 0, "rom": "",
      "sda": 21, "scl": 22, "bus": 0, "uart": 0, "uart_port": 0, "pin": 0,
      "rx": 16, "tx": 17, "channel": "", "unit": "", "scale": 1.0, "offset": 0.0 },
    { "id": "BATT", "model": "ADC", "enabled": true, "address": 0, "rom": "",
      "sda": 21, "scl": 22, "bus": 0, "uart": 0, "uart_port": 0, "pin": 34,
      "rx": 0, "tx": 0, "channel": "voltage", "unit": "V", "scale": 0.00887, "offset": 0.0 }
  ],
  "rules": [
    { "name": "high_temp", "sensor_id": "EXT", "channel_id": "temperature", "op": "gt", "value": 40.0 }
  ],
  "calibrations": [
    { "sensor_id": "EXT", "channel_id": "temperature", "gain": 1.0, "offset": -0.5,
      "has_range": true, "min": -40.0, "max": 85.0 }
  ],
  "gpio": [
    { "id": "relay", "pin": 26, "mode": "output", "initial": 0, "expander_addr": 0 },
    { "id": "mcp-in", "pin": 3, "mode": "input_pullup", "initial": 0, "expander_addr": 32 }
  ],
  "mcp23s17_cs": 0,
  "mcp23s17_pins": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
  "shift_registers": [
    { "type": "74HC595", "latch_pin": 15, "pins": [1, 1, 0, 0, 0, 0, 0, 0] }
  ],
  "spi_expanders": [
    { "type": "SC18IS602B", "cs": 32 }
  ],
  "modbus": {
    "enabled": true, "rx": 16, "tx": 17, "de_re": 18, "uart": 0, "uart_port": 0,
    "baud": 9600, "slave_id": 1, "register": 0, "count": 4
  },
  "can": { "enabled": true, "tx": 5, "rx": 4, "speed": 500000 },
  "lora": {
    "enabled": true, "cs": 10, "rst": 32, "dio1": 26, "busy": 27,
    "frequency": 915.0, "bandwidth": 125.0, "spreading": 7, "coding_rate": 5, "tx_power": 14
  },
  "zigbee": { "enabled": false, "rx": 18, "tx": 19, "uart": 0, "uart_port": 0, "baud": 115200 },
  "ethernet": {
    "enabled": true, "mdc": 23, "mdio": 18, "phy_addr": 1, "power": -1,
    "cs": 5, "rst": -1, "irq": 4, "sck": 18, "miso": 19, "mosi": 21
  },
  "i2c_sda": 21,
  "i2c_scl": 22
}
```

## 2. Root

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `schema_version` | int | `1` | Yes | Document schema; if not `1` config is discarded (§12) |
| `station` | object | — | No | Logical station identity |
| `network` | object | — | No | WiFi, IP, and mDNS |
| `system` | object | — | No | Time, units, language, altitude, and wind vane |
| `storage` | object | — | No | History retention and microSD |
| `security` | object | — | No | API keys and web login |
| `energy` | object | — | No | Rain wake |
| `publishers` | object | — | No | HTTP webhook and MQTT |
| `sensors` | array | `[]` | No | Sensor catalog (§9); empty = default catalog (§11) |
| `rules` | array | `[]` | No | Alarm rules (§9); empty = default rule (§11) |
| `calibrations` | array | `[]` | No | Per-channel calibration (§9); empty = default calibration (§11) |
| `gpio` | array | `[]` | No | Standalone GPIO and MCP23017 (§10) |
| `mcp23s17_cs` | int | `0` | No | SPI CS of MCP23S17 expander (`0` = don't use) |
| `mcp23s17_pins` | array[16] | `[0,…,0]` | No | Mode of each MCP23S17 pin: `0`=unused, `1`=output, `2`=input |
| `shift_registers` | array | `[]` | No | Chainable 74HC595/74HC165 (§10) |
| `spi_expanders` | array | `[]` | No | SPI expanders MAX14830/SC18IS602B (§10) |
| `modbus` | object | — | No | RS485/Modbus RTU |
| `can` | object | — | No | CAN (TWAI) |
| `lora` | object | — | No | SX1262 |
| `zigbee` | object | — | No | CC2652P2 over UART |
| `ethernet` | object | — | No | LAN8720A (RMII) or W5500 (SPI) |
| `i2c_sda` | int | `21` | No | Shared I²C bus SDA (informational today, §13) |
| `i2c_scl` | int | `22` | No | Shared I²C bus SCL (informational today, §13) |

## 3. `station`

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `id` | str | `"SEMA-001"` | **Yes** | Logical identifier; published as `station_id`. Empty ⇒ `validate()` rejects entire config |
| `name` | str | `"Estación Norte"` | No | Visible name on web, `/api/v1/status`, and `/api/v1/system` |

## 4. `network`

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `mode` | enum | `"STA"` | No | `"STA"` (client) · `"AP"` (access point). Any other value ⇒ invalid config |
| `ssid` | str | `""` | No | WiFi network SSID |
| `password` | str | `""` | No | WiFi password |
| `hostname` | str | `"sema-001"` | No | Hostname; used for mDNS (`http://<hostname>.local`) |
| `mdns` | bool | `true` | No | Enable mDNS |
| `ip` | str | `""` | No | Static IP; empty = DHCP |
| `gateway` | str | `""` | No | Gateway (static IP only) |
| `subnet` | str | `""` | No | Netmask (static IP only) |
| `dns` | str | `""` | No | DNS server (static IP only) |

Requires restart (see [Configuration](Configuracion.md) §5.2).

## 5. `system`

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `timezone` | str | `"America/Argentina/Buenos_Aires"` | No | IANA timezone; passed to `configTzTime()` at boot |
| `ntp_server` | str | `"pool.ntp.org"` | No | Primary NTP server (secondary is `time.nist.gov`) |
| `log_level` | enum | `"INFO"` | No | Persisted; **no module consumes it** |
| `units` | enum | `"metric"` | No | `"metric"` · `"imperial"`; affects API responses |
| `lang` | enum | `"es"` | No | `"es"` · `"en"`; language of embedded web |
| `altitude` | float | `0.0` | No | Altitude in meters (QNH and barometric altitude) |
| `wind_north_offset` | float | `0.0` | No | Wind vane north correction in degrees; written by `POST /api/v1/wind/north` |
| `wind_direction_pin` | int | `0` | No | WH-SP-WD wind vane ADC GPIO (`0` = no vane) |
| `wind_rpull` | float | `10000.0` | No | Wind vane pull-up resistance, in Ω |
| `wind_resistors` | array[8] | `[33000, 8200, 1000, 2200, 3900, 16000, 120000, 64900]` | No | Wind rose resistors in datasheet order: N, NE, E, SE, S, SW, W, NW (Ω) |

Vane fields and `altitude` apply hot because `applySensors()` calls `derived_.configure(system)` (`SemaCore.cpp:271`). `timezone` and `ntp_server` require restart.

## 6. `storage`

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `backend` | enum | `"littlefs"` | No | `"littlefs"` · `"flash"` · `"sd"`. Selects internal LittleFS or microSD history |
| `retention_days` | uint32 | `30` | No | History retention days; pruning reads it on each pass |
| `sd_enabled` | bool | `false` | No | Enables microSD (SPI) for history. Applied **only at boot** |
| `sd_cs` | int | `4` | No | microSD chip-select (`SEMA_PIN_SD_CS`). Applied **only at boot** |

## 7. `security`

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `api_key` | str | `""` | No | Local web/API key (`X-API-Key`). Empty = no key |
| `server_key` | str | `""` | No | Central Server → SEMA key (same semantics as `api_key`) |
| `username` | str | `""` | No | Web login user; empty = `admin` |
| `password` | str | `""` | No | Web login password; empty = **no login** (web open) |
| `extra_keys` | str (JSON) | `""` | No | **String** containing a `{"nombre":"clave"}` object with additional revocable API keys |

!!! warning "`extra_keys` is a string, not an object"
    The value is escaped JSON text, as written by
    `POST /api/v1/security/keys` (`HttpServer.cpp:1773-1775`). If you send a real
    object, the parser ignores it (stays empty) and you lose the additional keys.
    Keys in this map **only** work for `X-API-Key`; they don't enable web login.

## 8. `energy` and `publishers`

`energy`:

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `rain_pin` | int | `0` | No | Rain gauge GPIO for `ext0` wake (`0` = disabled). Applied **only at boot** |

`publishers`:

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `webhook_url` | str | `""` | No | HTTP webhook URL; empty = disabled |
| `mqtt_host` | str | `""` | No | MQTT broker host; empty = disabled |
| `mqtt_port` | uint16 | `1883` | No | MQTT broker port |
| `mqtt_topic` | str | `"sema/measurement"` | No | Publish topic |
| `mqtt_user` | str | `""` | No | MQTT user; empty = no auth |
| `mqtt_pass` | str | `""` | No | MQTT password |

## 9. `sensors[]`, `rules[]`, `calibrations[]`

`sensors[]` (`SensorSpec`):

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `id` | str | `""` | Cond. | Logical sensor id; key for `sensor_id` in rules and calibrations |
| `model` | str | `""` | Cond. | Catalog model (`BME280`, `SHT40`, `SHT31`, `BMP280`, `DS18B20`, `BH1750`, `AHT20`, `ADC`, `PCNT`, `VEML6075`, `SCD30`, `SGP30`, `PMS5003`, `AS3935`, `ADS1115`, `CO`, `SOLAR`). Unknown model = discarded with serial log |
| `enabled` | bool | `false` | No | **`false` = sensor off**: `applySensors()` skips it even if in list |
| `address` | int | `0` | No | I²C address (`0` = driver default). Stored, but `SensorFactory` doesn't use it |
| `rom` | str | `""` | No | DS18B20 1-Wire ROM (16 hex); empty = autodetect |
| `sda` | int | `21` | No | Sensor I²C SDA pin |
| `scl` | int | `22` | No | Sensor I²C SCL pin |
| `bus` | int | `0` | No | `0` = native I²C; non-`0` = CS of SC18IS602B. Stored, not applied |
| `uart` | int | `0` | No | `0` = native UART; non-`0` = CS of MAX14830. Stored, not applied |
| `uart_port` | int | `0` | No | MAX14830 UART port (`0`…`3`). Stored, not applied |
| `pin` | int | `0` | Cond. | Pin for 1-Wire/ADC/PCNT/CO/SOLAR; **channel index** in ADS1115 |
| `rx` | int | `0` | Cond. | RX pin for UART sensors (PMS5003) |
| `tx` | int | `0` | Cond. | TX pin for UART sensors (PMS5003) |
| `channel` | str | `""` | Cond. | Measure for generic sensors (ADC/PCNT/ADS1115), e.g. `"voltage"` |
| `unit` | str | `""` | Cond. | Published unit, e.g. `"V"` |
| `scale` | float | `1.0` | No | Scale factor applied to raw value |
| `offset` | float | `0.0` | No | Offset added to scaled value |

`rules[]` (`RuleSpec`):

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `name` | str | `""` | No | Rule name; used as `id` in alarm event |
| `sensor_id` | str | `""` | No | Target sensor; `""` = any sensor |
| `channel_id` | str | `""` | No | Measure to watch (`"temperature"`, `"humidity"`, `"pressure"`, `"light"`, `"co2"`, `"pm25"`, `"uvi"`, `"wind_speed"`, `"rain_rate"`, …) |
| `op` | enum | `"gt"` | No | `"gt"` · `"lt"` · `"ge"` · `"le"`; unknown value falls to `gt` (`parseRuleOp`) |
| `value` | float | `0.0` | No | Comparison threshold |

`calibrations[]` (`CalibrationSpec`):

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `sensor_id` | str | `""` | No | Calibrated sensor; concatenated as `"<sensor_id>:<channel_id>"` |
| `channel_id` | str | `""` | No | Calibrated channel |
| `gain` | float | `1.0` | No | Multiplicative gain |
| `offset` | float | `0.0` | No | Additive offset |
| `has_range` | bool | `false` | No | Whether calibration defines valid range |
| `min` | float | `0.0` | No | Minimum of valid range |
| `max` | float | `0.0` | No | Maximum of valid range |

## 10. `gpio[]`, expanders, and shift registers

`gpio[]` (`GpioSpec`):

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `id` | str | `""` | No | Logical pin id |
| `pin` | int | `0` | No | Native GPIO, or pin `0`…`15` of MCP23017 when `expander_addr != 0` |
| `mode` | enum | `"input"` | No | `"output"` · `"input"` · `"input_pullup"` · `"input_pulldown"` (in `POST /api/v1/config/io` default is `"output"`) |
| `initial` | int | `0` | No | Initial state of outputs (`0`/`1`); written on apply |
| `expander_addr` | int | `0` | No | `0` = native pin; non-`0` = I²C address of MCP23017 (e.g. `32` = `0x20`) |

`shift_registers[]` (`ShiftRegisterConfig`):


| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `type` | enum | `"74HC595"` | No | `"74HC595"` (output) · `"74HC165"` (input) |
| `latch_pin` | int | `0` | No | RCLK (595) / SH-LD (165). `POST /api/v1/config/io` uses name `latch` |
| `pins` | array[8] | `[0,…,0]` | No | Use of Q0…Q7 / D0…D7: `0`=unused, `1`=used |

`spi_expanders[]` (`SpiExpanderConfig`):

| Key | Type | Default | Req. | Description |
|-----|------|---------|:----:|-------------|
| `type` | enum | `""` | No | `"MAX14830"` (UART over SPI) · `"SC18IS602B"` (I²C over SPI) |
| `cs` | int | `0` | No | SPI chip-select (`0` = don't use) |

`mcp23s17_cs` / `mcp23s17_pins` are in the root table (§2): CS is a scalar and modes are a fixed array of 16 values.

⚠️ MCP23S17, MAX14830, SC18IS602B, and shift registers **have no driver** in
`src/`: they are config + UI only (see [Configuration](Configuracion.md) §5.3 and
[I/O Expanders](Expansores-de-entrada-salida.md)).

## 11. Defaults Applied When Arrays Are Empty

| Empty Array | What Firmware Uses | Code |
|-------------|-------------------|------|
| `sensors: []` | Fixed catalog: `EXT` BME280, `INT` SHT40, `SOIL` DS18B20, `LUX` BH1750, `AUX` AHT20, and `BATT` (ADC, `scale = 3.3·11/4095`, channel `voltage`, unit `V`), with pins from `HwProfile`/`BoardProfile` | `SemaCore.cpp:282-297` |
| `rules: []` | One rule: `high_temp`, `EXT`, `temperature`, `gt`, `40.0` | `SemaCore.cpp:255-256` |
| `calibrations: []` | `EXT:temperature` and `INT:temperature`, gain `1.0`, offset `0.0`, range `-40`…`85` | `SemaCore.cpp:229-238` |
| `gpio: []` | No GPIOs managed by `GpioManager` | `SemaCore.cpp:317-319` |
| `shift_registers: []` | No shift registers | `SemaCore.cpp:321-325` |
| `spi_expanders: []` | No SPI expanders | (no consumer) |

With `SEMA_PINS_FROM_FILE=1` (PCB variant, `include/hw/HwProfile.hpp`) the fixed
catalog is used **even if** `sensors[]` has content.

## 12. Validation Rules

`ConfigManager::validate()` (`ConfigManager.cpp:103-118`) accepts or rejects the
entire document with **four** conditions:

| # | Rule | If Fails |
|:-:|------|----------|
| 1 | `schema_version == 1` | Config invalid |
| 2 | `station.id.length() > 0` | Config invalid |
| 3 | `network.mode` ∈ {`"STA"`, `"AP"`} | Config invalid |
| 4 | `storage.backend` ∈ {`"littlefs"`, `"flash"`, `"sd"`} | Config invalid |

No validation of pin ranges, I²C addresses, duplicate `id`s, `op` coherence, or channels. A JSON with `schema_version: 2` (or any other value) **does not migrate**: it is discarded and the device boots with defaults in RAM (see [Configuration](Configuracion.md) §6).

## 13. Name Differences Between Partial Endpoints

Partial endpoints read a subset with their own names; if you automate against
them, use the name corresponding to each one:

| Field | Full JSON (`PUT /api/v1/config`, backup) | `POST /api/v1/config/io` |
|-------|------------------------------------------|--------------------------|
| Shift register latch | `latch_pin` | `latch` |
| GPIO expander | `expander_addr` | `expander` |
| Shift register type | `type` (default `"74HC595"`) | `type` (default `"74HC595"`) |
| SPI expander type | `type` (default `""`) | `type` (default `""`) |

Also, `POST /api/v1/config/sensors` **does not** read `address`, `rom`, `bus`,
`uart`, or `uart_port`: those fields stay `0`/empty even if the JSON brings them
(`HttpServer.cpp:1547-1564`). And `POST /api/v1/config/buses` does not read
`modbus.baud`, `modbus.slave_id`, `modbus.register`, `modbus.count`,
`can.speed`, `lora.frequency`, `lora.bandwidth`, `lora.spreading`,
`lora.coding_rate`, `lora.tx_power`, or `zigbee.baud`: for those values you must
use `PUT /api/v1/config` (`HttpServer.cpp:1657-1697`).

## 14. Keys Accepted But Not Applied

`system.log_level`, `storage.backend`, `sensors[].address`, `sensors[].bus`,
`sensors[].uart`, `sensors[].uart_port`, `mcp23s17_cs`, `mcp23s17_pins`,
`shift_registers[]` (with `SEMA_USE_SHIFT=0`), `spi_expanders[]`, `i2c_sda`,
`i2c_scl` are stored and returned, but no module reads them today. Details in
[Configuration](Configuracion.md) §5.3.

---

## 15. Compilation Feature Flags (v1.115.0)

Starting v1.115.0, each sensor, publisher, and peripheral has its `SEMA_USE_*`
compile flag to reduce firmware on boards that don't need it. Defined in
`platformio.ini` → `build_flags` or in `include/hw/HwProfile.hpp`.

### 15.1 Sensors

| Flag | Default | Description | Driver |
|------|---------|-------------|--------|
| `SEMA_USE_SENSOR_BME280` | ON | BME280 (temp/hum/pres) | `Bme280Sensor.cpp` |
| `SEMA_USE_SENSOR_BMP280` | ON | BMP280 (temp/pres) | `Bmp280Sensor.cpp` |
| `SEMA_USE_SENSOR_SHT40` | ON | SHT40 (temp/hum) | `Sht40Sensor.cpp` |
| `SEMA_USE_SENSOR_SHT31` | ON | SHT31 (temp/hum) | `Sht31Sensor.cpp` |
| `SEMA_USE_SENSOR_AHT20` | ON | AHT20 (temp/hum) | `Aht20Sensor.cpp` |
| `SEMA_USE_SENSOR_BH1750` | ON | BH1750 (lux) | `Bh1750Sensor.cpp` |
| `SEMA_USE_SENSOR_VEML6075` | ON | VEML6075 (UV Index) | `Veml6075Sensor.cpp` |
| `SEMA_USE_SENSOR_SCD30` | ON | SCD30 (CO2/temp/hum) | `Scd30Sensor.cpp` |
| `SEMA_USE_SENSOR_SGP30` | ON | SGP30 (TVOC/eCO2) | `Sgp30Sensor.cpp` |
| `SEMA_USE_SENSOR_AS3935` | ON | AS3935 (lightning) | `As3935Sensor.cpp` |
| `SEMA_USE_SENSOR_ADS1115` | ON | ADS1115 (ADC 16-bit) | `Ads1115Sensor.cpp` |
| `SEMA_USE_SENSOR_DS18B20` | ON | DS18B20 (temp 1-Wire) | `Ds18b20Sensor.cpp` |
| `SEMA_USE_SENSOR_ADC` | ON | Generic ADC | `AdcSensor.cpp` |
| `SEMA_USE_SENSOR_CO` | ON | Generic CO (ADC) | `CoSensor.cpp` |
| `SEMA_USE_SENSOR_SOLAR` | ON | Solar radiation (ADC) | `SolarSensor.cpp` |
| `SEMA_USE_SENSOR_PCNT` | ON | Pulse counter (PCNT) | `PcntSensor.cpp` |
| `SEMA_USE_SENSOR_PMS5003` | ON | PMS5003 (PM2.5/PM10 UART) | `Pms5003Sensor.cpp` |
| `SEMA_USE_SENSOR_MQ7` | ON | MQ-7 CO (ADC) | `Mq7Sensor.cpp` |
| `SEMA_USE_SENSOR_UV_ANALOG` | ON | **NEW** S12SD/GUVA-S12SD analog UV | `UvAnalogSensor.cpp` |
| `SEMA_USE_SENSOR_WIND` | ON | **NEW** Wind (speed + direction) | `WindSensor.cpp` |
| `SEMA_USE_SENSOR_RAIN` | ON | **NEW** Rain gauge (PCNT/EXT0) | `RainSensor.cpp` |

### 15.2 Weather Publishers

| Flag | Default | Description |
|------|---------|-------------|
| `SEMA_USE_WEATHER_WUNDERGROUND` | ON | Wunderground PWS |
| `SEMA_USE_WEATHER_WINDY` | ON | Windy Stations API v3 |
| `SEMA_USE_WEATHER_WEATHERCLOUD` | ON | Weathercloud |
| `SEMA_USE_WEATHER_OPENWEATHERMAP` | ON | OpenWeatherMap One Call 3.0 |
| `SEMA_USE_WEATHER_THINGSPEAK` | ON | ThingSpeak Channel API |
| `SEMA_USE_WEATHER_BLYNK` | ON | Blynk Cloud Virtual Pins |
| `SEMA_USE_WEATHER_INFLUXDB` | ON | InfluxDB v1/v2 Line Protocol |

### 15.3 Base Publishers

| Flag | Default | Description |
|------|---------|-------------|
| `SEMA_USE_WEBHOOK` | ON | HttpPublisher (generic webhook) |
| `SEMA_USE_MQTT` | ON | MqttPublisher |

### 15.4 Peripherals and Buses

| Flag | Default | Description |
|------|---------|-------------|
| `SEMA_USE_ETHERNET` | ON | EthernetManager (LAN8720A/W5500) |
| `SEMA_USE_LORA` | ON | LoRa SX1262 (RadioLib) |
| `SEMA_USE_MODBUS` | ON | Modbus RTU (Serial2) |
| `SEMA_USE_CAN` | ON | CAN TWAI |
| `SEMA_USE_ZIGBEE` | ON | Zigbee ZNP (Serial1) |
| `SEMA_USE_MESH_ESPNOW` | ON | Mesh ESP-NOW master/slave |
| `SEMA_USE_SHIFT` | OFF | Shift registers 74HC595/165 |
| `SEMA_USE_MCP23S17` | ON | MCP23S17 (SPI) |
| `SEMA_USE_PCA9685` | ON | PCA9685 (PWM I²C) |
| `SEMA_USE_PCF8574` | ON | PCF8574/8575 (GPIO I²C) |
| `SEMA_USE_SC16IS752` | ON | SC16IS752 (dual UART I²C) |
| `SEMA_USE_SC18IS602B` | ON | SC18IS602B (I²C→SPI) |
| `SEMA_USE_TCA9548A` | ON | TCA9548A (I²C mux 8ch) |
| `SEMA_USE_ADS1115` | ON | ADS1115 (ADC I²C) |
| `SEMA_USE_MODBUS_TCP` | ON | Modbus TCP Server |
| `SEMA_USE_BACNET` | ON | BACnet/IP Server |

### 15.5 Core and Advanced Features

| Flag | Default | Description |
|------|---------|-------------|
| `SEMA_USE_WEB` | ON | HTTP web server + WebSockets |
| `SEMA_USE_OTA` | ON | OTA (upload + rollback + status) |
| `SEMA_USE_MTLS` | ON | **NEW** mTLS for OTA |
| `SEMA_USE_RANGE_REQUESTS` | ON | **NEW** HTTP Range requests |
| `SEMA_USE_FACTORY_PARTITION` | ON | **NEW** Factory partition 1MB |
| `SEMA_USE_POWER_MANAGER` | ON | **NEW** Extended PowerManager |
| `SEMA_USE_WATCHDOG` | ON | **NEW** Dual watchdog TWDT+RWDT |

### 15.6 Example in `platformio.ini`

```ini
[env:esp32-wroom-w5500]
extends = env:base
board = esp32doit-devkit-v1
board_upload.flash_size = 4MB
board_build.partitions = partitions_4mb.csv
build_flags =
    -D SEMA_FW_VERSION="1.117.0"
    -D SEMA_HW_VERSION="rev0"
    -D SEMA_CONFIG_SCHEMA_VERSION=1
    -D SEMA_PROTOCOL_VERSION=1
    -D BOARD_ESP32_WROOM_W5500
    ; Sensores
    -D SEMA_USE_SENSOR_UV_ANALOG=1
    -D SEMA_USE_SENSOR_PCNT=1
    -D SEMA_USE_SENSOR_PMS5003=1
    -D SEMA_USE_SENSOR_MQ7=1
    -D SEMA_USE_SENSOR_WIND=1
    -D SEMA_USE_SENSOR_RAIN=1
    ; Publicadores meteorológicos
    -D SEMA_USE_WEATHER_WUNDERGROUND=1
    -D SEMA_USE_WEATHER_WINDY=1
    -D SEMA_USE_WEATHER_WEATHERCLOUD=1
    -D SEMA_USE_WEATHER_OPENWEATHERMAP=1
    -D SEMA_USE_WEATHER_THINGSPEAK=1
    -D SEMA_USE_WEATHER_BLYNK=1
    -D SEMA_USE_WEATHER_INFLUXDB=1
    ; Periféricos
    -D SEMA_USE_ETHERNET=1
    -D SEMA_ETH_PHY_W5500=1
    -D SEMA_NATIVE_ETH=0
    -D SEMA_ETH_SPI_HOST=1
    -D SEMA_ETH_SPI_CS=15
    -D SEMA_ETH_SPI_SCK=18
    -D SEMA_ETH_SPI_MISO=19
    -D SEMA_ETH_SPI_MOSI=23
    -D SEMA_ETH_SPI_IRQ=4
    -D SEMA_ETH_SPI_RST=5
    -D SEMA_USE_LORA=1
    -D SEMA_USE_MODBUS=1
    -D SEMA_MODBUS_ISOLATED=1
    -D SEMA_USE_CAN=1
    -D SEMA_USE_ZIGBEE=1
    -D SEMA_USE_MESH_ESPNOW=1
    -D SEMA_PINS_FROM_FILE=0
```

---

## See Also