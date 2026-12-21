---
tags:
  - sema
  - reference
  - types
---

# Enumerations and Types

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Complete catalog of enumerations, canonical structs, and "string enums" of SEMA.
All verified against `include/core/**` and `include/hw/HwProfile.hpp`.

SEMA's `enum class` **do not declare explicit values**: the numeric code is the
implicit C++ one (0, 1, 2, …) in declaration order, with `uint8_t` as the
underlying type. Where the API exposes the name, the table shows the exact
string returned by the corresponding `*Name()` function.

## 1. `EventType` — `include/core/EventBus.hpp`

| Code | Value | API Name | Meaning |
|:----:|-------|----------|---------|
| 0 | `Sensor` | `sensor` | Sensor reading |
| 1 | `Rain` | `rain` | Rain event |
| 2 | `Lightning` | `lightning` | Lightning detected |
| 3 | `Battery` | `battery` | Battery status |
| 4 | `Network` | `network` | Network change |
| 5 | `Alarm` | `alarm` | Alarm triggered by a rule |
| 6 | `System` | `system` | System event (boot, …) |
| 7 | `Wake` | `wake` | Wake from deep sleep |
| 8 | `Sleep` | `sleep` | Enter deep sleep |

`parseEventType(name)`: names in **lowercase**; `nullptr` or unknown →
`EventType::System` (code 6). The enum **does not** have a `Count` sentinel:
`EventLog` iterates `0..Sleep` with a `TODO` in the code acknowledging it.

## 2. `Severity` — `include/core/EventBus.hpp`

| Code | Value | API Name | Meaning |
|:----:|-------|----------|---------|
| 0 | `Debug` | `DEBUG` | Debug |
| 1 | `Info` | `INFO` | Informational |
| 2 | `Notice` | `NOTICE` | Notice |
| 3 | `Warning` | `WARNING` | Warning (used by `RuleEngine` for alarms) |
| 4 | `Error` | `ERROR` | Error |
| 5 | `Critical` | `CRITICAL` | Critical |

`parseSeverity(name)`: names in **UPPERCASE**; unknown → `Severity::Info`.

## 3. `Quality` — `include/core/Measurement.hpp`

| Code | Value | API Name | Meaning |
|:----:|-------|----------|---------|
| 0 | `Valid` | `VALID` | Valid reading |
| 1 | `Invalid` | `INVALID` | Invalid reading |
| 2 | `Stale` | `STALE` | Stale data |
| 3 | `Timeout` | `TIMEOUT` | Read timeout |
| 4 | `OutOfRange` | `OUT_OF_RANGE` | Outside calibration range |
| 5 | `CalibrationError` | `CALIBRATION_ERROR` | Calibration error |
| 6 | `CommunicationError` | `COMMUNICATION_ERROR` | Communication error |
| 7 | `SensorDisconnected` | `SENSOR_DISCONNECTED` | Sensor disconnected |

`parseQuality(name)`: uppercase with underscore; unknown → `Quality::Valid`.
Only value the firmware assigns on its own: `OutOfRange`, from
`applyCalibration()`.

## 4. `RuleOp` — `include/core/alarms/Rule.hpp`

| Code | Value | Config String | Meaning |
|:----:|-------|---------------|---------|
| 0 | `Gt` | `gt` | `>` |
| 1 | `Lt` | `lt` | `<` |
| 2 | `Ge` | `ge` | `>=` |
| 3 | `Le` | `le` | `<=` |

`parseRuleOp(name)`: `"lt"`, `"ge"`, `"le"`; **any other value falls back to `Gt`**
(including `"gt"` and any future or misspelled operator).

## 5. `Capability` — `include/core/Capability.hpp`

| Code | Value | API Name | Meaning |
|:----:|-------|----------|---------|
| 0 | `WiFi` | `wifi` | Wi-Fi |
| 1 | `Bluetooth` | `bluetooth` | Bluetooth |
| 2 | `Ethernet` | `ethernet` | Ethernet |
| 3 | `Adc` | `adc` | ADC |
| 4 | `Dac` | `dac` | DAC |
| 5 | `Pcnt` | `pcnt` | Pulse counter |
| 6 | `LedcPwm` | `ledc_pwm` | LEDC PWM |
| 7 | `I2c` | `i2c` | I²C |
| 8 | `Spi` | `spi` | SPI |
| 9 | `Uart` | `uart` | UART |
| 10 | `Can` | `can` | CAN/TWAI |
| 11 | `Psram` | `psram` | PSRAM |
| 12 | `RtcGpio` | `rtc_gpio` | GPIO with RTC domain |
| 13 | `DeepSleep` | `deep_sleep` | Deep sleep |
| 14 | `DualCore` | `dual_core` | Dual core |
| 15 | `Ieee802154` | `ieee802154` | 802.15.4 |
| 16 | `Count` | `unknown` | Sentinel: number of capabilities (not a capability) |

`CapabilityManager::has()` indexes bit `1u << código` in a `uint32_t`; the
`Count` sentinel (16) fits within the 32-bit range.

Declared at runtime by `SemaCore::setup()` (13 of 16): Wi-Fi, Bluetooth, ADC,
DAC, PCNT, LEDC PWM, I²C, SPI, UART, CAN, RTC GPIO, DeepSleep, and DualCore.
**Not** declared: `Ethernet`, `Psram`, or `Ieee802154`. `/api/v1/capabilities`
lists only those that are enabled.

## 6. `ModuleState` — `include/core/Module.hpp`

| Code | Value | Meaning |
|:----:|-------|---------|
| 0 | `Available` | Available (initial state of `state_`) |
| 1 | `Installed` | Installed |
| 2 | `Configured` | Configured |
| 3 | `Enabled` | Enabled |
| 4 | `Running` | Running |
| 5 | `Disabled` | Disabled |
| 6 | `Uninstalled` | Uninstalled |
| 7 | `InstallError` | Install error |
| 8 | `ConfigError` | Configuration error |
| 9 | `RuntimeError` | Runtime error |
| 10 | `UpdateError` | Update error |

Lifecycle implemented by `ModuleRegistry::enableAll()`:
`Available → install() → configure() → enable() → start()`.
`loopAll()` invokes `loop()` only in `Enabled` (3) and `Running` (4). Values are
in PascalCase on purpose to avoid clashing with Arduino core macros (`DISABLED`,
`ENABLED`).

## 7. `EnergyProfile` — `include/core/PowerManager.hpp`

| Code | Value | API Name | Meaning |
|:----:|-------|----------|---------|
| 0 | `Performance` | `performance` | Maximum performance |
| 1 | `Normal` | `normal` | Default profile (`profile_ = EnergyProfile::Normal`) |
| 2 | `LowPower` | `low_power` | Low power |
| 3 | `UltraLowPower` | `ultra_low_power` | Ultra low power |

⚠️ The profile is informational: `setProfile()` only assigns the variable and no
driver consults it (`/api/v1/energy` exposes it as `profile`).

## 8. Wake Reasons (`PowerManager::wakeReason()`)

`wakeReason()` **does not** return a SEMA enum: it returns the raw value of
`esp_sleep_get_wakeup_cause()`, whose type is `esp_sleep_source_t` from ESP-IDF
(alias `esp_sleep_wakeup_cause_t`). Values from the SDK used by the project
(`framework-arduinoespressif32`, `esp_hw_support/include/esp_sleep.h`):

| Code | ESP-IDF Constant | Meaning |
|:----:|------------------|---------|
| 0 | `ESP_SLEEP_WAKEUP_UNDEFINED` | Reset not from deep sleep |
| 1 | `ESP_SLEEP_WAKEUP_ALL` | Not a reason: used to disable all sources |
| 2 | `ESP_SLEEP_WAKEUP_EXT0` | External signal via RTC_IO (case of `enableRainWakeup`) |
| 3 | `ESP_SLEEP_WAKEUP_EXT1` | External signal via RTC_CNTL |
| 4 | `ESP_SLEEP_WAKEUP_TIMER` | Timer (case of `sleep()`) |
| 5 | `ESP_SLEEP_WAKEUP_TOUCHPAD` | Touchpad |
| 6 | `ESP_SLEEP_WAKEUP_ULP` | ULP program |
| 7 | `ESP_SLEEP_WAKEUP_GPIO` | GPIO (light sleep only on ESP32/S2/S3) |
| 8 | `ESP_SLEEP_WAKEUP_UART` | UART (light sleep only) |
| 9 | `ESP_SLEEP_WAKEUP_WIFI` | Wi-Fi (light sleep only) |
| 10 | `ESP_SLEEP_WAKEUP_COCPU` | COCPU interrupt |
| 11 | `ESP_SLEEP_WAKEUP_COCPU_TRAP_TRIG` | COCPU crash |
| 12 | `ESP_SLEEP_WAKEUP_BT` | Bluetooth (light sleep only) |

`Serial` prints the number untranslated: on boot you see `Wake reason: N`.
`/api/v1/energy` returns that same number in `wake_reason`.

## 9. Canonical Structs

### 9.1 `Measurement` — `include/core/Measurement.hpp`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `stationId` | `String` | `""` | Station identity |
| `sensorId` | `String` | `""` | Logical sensor ID (e.g., `"EXT"`) |
| `channelId` | `String` | `""` | Logical channel (a sensor may provide multiple measurements) |
| `measurement` | `String` | `""` | Measurement name (`"temperature"`, `"humidity"`, …) |
| `value` | `float` | `0.0f` | Numeric value |
| `unit` | `String` | `""` | Canonical unit (`"degC"`, `"percent"`, `"hPa"`, …) |
| `quality` | `Quality` | `Quality::Valid` | Measurement quality |
| `sequence` | `uint32_t` | `0` | Monotonic sequence per sensor |
| `timestamp` | `uint32_t` | `0` | **UTC** epoch in seconds (`nowEpoch()`); falls back to `millis()/1000` without NTP |

### 9.2 `Event` — `include/core/EventBus.hpp`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `id` | `uint32_t` | `0` | `event_id` (sequence; currently always 0) |
| `timestampMs` | `uint32_t` | `0` | Monotonic `millis()` |
| `source` | `String` | `""` | Sensor or module ID |
| `type` | `EventType` | `EventType::System` | Type |
| `severity` | `Severity` | `Severity::Info` | Severity |
| `value` | `int32_t` | `0` | Simple numeric payload |
| `correlationId` | `String` | `""` | Correlation (rule ID, `"boot"`, …) |
| `target` | `String` | `""` | Optional target (unused currently) |

### 9.3 Other Domain Structs

| Struct | Header | Fields |
|--------|--------|--------|
| `SensorInfo` | `core/sensors/SensorManager.hpp` | `String id`, `String model`, `String interface`, `bool healthy` |
| `DetectedDevice` | `core/sensors/I2cScanner.hpp` | `uint8_t address = 0`, `String model` (`""` if unknown) |
| `Calibration` | `core/Calibration.hpp` | `float offset = 0.0f`, `float gain = 1.0f`, `float min = 0.0f`, `float max = 0.0f`, `bool hasRange = false`, `bool enabled = false` |
| `Rule` | `core/alarms/Rule.hpp` | `String id`, `String sensorId` (`""` = any), `String channelId`, `RuleOp op`, `float threshold` |
| `Scheduler::Task` | `core/Scheduler.hpp` | `const char* name`, `uint32_t intervalMs`, `uint32_t lastRun`, `std::function<void()> fn` |
| `HealthMonitor::TaskWatch` (private) | `core/HealthMonitor.hpp` | `const char* name`, `uint32_t timeoutMs`, `uint32_t lastMs` |

## 10. Configuration Structs (specs)

All in `include/core/ConfigManager.hpp`.

| Struct | Fields (type · default) |
|--------|-------------------------|
| `StationConfig` | `String id` · `String name` |
| `NetworkConfig` | `String mode` (comment: `"STA"`\|`"AP"`) · `String ssid` · `String password` · `String hostname` · `bool mdns` · `String ip` (empty = DHCP) · `String gateway` · `String subnet` · `String dns` |
| `SystemConfig` | `String timezone` · `String ntpServer` = `"pool.ntp.org"` · `String logLevel` · `String units` = `"metric"` · `String lang` = `"es"` · `float altitude` = `0.0f` m · `float windNorthOffset` = `0.0f` ° · `uint8_t windDirectionPin` = `0` (0 = no wind vane) · `float windRpull` = `10000.0f` Ω · `float windResistors[8]` = `{33000, 8200, 1000, 2200, 3900, 16000, 120000, 64900}` (order N, NE, E, SE, S, SW, W, NW) · `String dashboardLayout` |
| `StorageConfig` | `String backend` · `uint32_t retentionDays` · `bool sdEnabled` = `false` · `uint8_t sdCsPin` = `4` |
| `SecurityConfig` | `String apiKey` · `String serverKey` · `String username` (empty = `"admin"`) · `String password` (empty = no login) · `String extraKeys` (JSON `{"nombre":"clave"}`) |
| `EnergyConfig` | `uint8_t rainPin` = `0` (0 = disabled) |
| `PublishersConfig` | `String webhookUrl` · `String mqttHost` · `uint16_t mqttPort` = `1883` · `String mqttTopic` = `"sema/measurement"` · `String mqttUser` · `String mqttPass` |
| `RuleSpec` | `String name` · `String sensorId` (`""` = any) · `String channelId` · `String op` (`"gt"`\|`"lt"`\|`"ge"`\|`"le"`) · `float value` = `0.0f` |
| `CalibrationSpec` | `String sensorId` · `String channelId` · `float gain` = `1.0f` · `float offset` = `0.0f` · `bool hasRange` = `false` · `float min` = `0.0f` · `float max` = `0.0f` |
| `SensorSpec` | `String id` · `String model` · `bool enabled` = `false` · `uint8_t address` = `0` · `String rom` · `uint8_t sda` = `21` · `uint8_t scl` = `22` · `uint8_t bus` = `0` (≠0 = CS of SC18IS602B) · `uint8_t uart` = `0` (≠0 = CS of MAX14830) · `uint8_t uartPort` = `0` (0..3) · `uint8_t pin` = `0` · `uint8_t rxPin` = `0` · `uint8_t txPin` = `0` · `String channel` · `String unit` · `float scale` = `1.0f` · `float offset` = `0.0f` |
| `GpioSpec` | `String id` · `uint8_t pin` = `0` · `String mode` · `uint8_t initial` = `0` · `uint8_t expanderAddr` = `0` (≠0 = MCP23017 at that address) |
| `ShiftRegisterConfig` | `String type` = `"74HC595"` · `uint8_t latchPin` = `0` (RCLK/SH-LD) · `uint8_t pinModes[8]` = `{0}` (0 = unused, 1 = used) |
| `Mcp23s17Config` | `uint8_t csPin` = `0` (0 = don't use) · `uint8_t pinModes[16]` = `{0}` (0 = unused, 1 = output, 2 = input) |
| `SpiExpanderConfig` | `String type` = `"MAX14830"` (`"MAX14830"` UART \| `"SC18IS602B"` I²C) · `uint8_t csPin` = `0` |
| `ModbusConfig` | `bool enabled` = `false` · `uint8_t rxPin` = `16` · `uint8_t txPin` = `17` · `uint8_t deRePin` = `0` · `uint8_t uart` = `0` · `uint8_t uartPort` = `0` · `uint32_t baud` = `9600` · `uint8_t slaveId` = `1` · `uint16_t registerAddr` = `0` · `uint16_t registerCount` = `4` |
| `CanConfig` | `bool enabled` = `false` · `uint8_t txPin` = `5` · `uint8_t rxPin` = `4` · `uint32_t speed` = `500000` (125000 \| 250000 \| 500000 \| 1000000) |
| `LoraConfig` | `bool enabled` = `false` · `uint8_t csPin` = `5` · `uint8_t rstPin` = `14` · `uint8_t dio1Pin` = `26` · `uint8_t busyPin` = `27` · `float frequency` = `915.0f` MHz · `float bandwidth` = `125.0f` kHz · `uint8_t spreading` = `7` (7..12) · `uint8_t codingRate` = `5` (5..8) · `int8_t txPower` = `14` dBm |
| `ZigbeeConfig` | `bool enabled` = `false` · `uint8_t rxPin` = `16` · `uint8_t txPin` = `17` · `uint8_t uart` = `0` · `uint8_t uartPort` = `0` · `uint32_t baud` = `115200` |
| `EthernetConfig` | `bool enabled` = `false` · `uint8_t mdcPin` = `23` · `uint8_t mdioPin` = `18` · `uint8_t phyAddr` = `1` · `int powerPin` = `-1` · `uint8_t csPin` = `5` · `int rstPin` = `-1` · `int irqPin` = `4` · `uint8_t sckPin` = `18` · `uint8_t misoPin` = `19` · `uint8_t mosiPin` = `21` |
| `Config` | `uint32_t schemaVersion` = `1` + `station`, `network`, `system`, `storage`, `security`, `energy`, `publishers`, `std::vector<SensorSpec> sensors`, `std::vector<RuleSpec> rules`, `std::vector<CalibrationSpec> calibrations`, `std::vector<GpioSpec> gpio`, `Mcp23s17Config mcp23s17`, `std::vector<ShiftRegisterConfig> shiftRegisters`, `std::vector<SpiExpanderConfig> spiExpanders`, `ModbusConfig modbus`, `CanConfig can`, `LoraConfig lora`, `ZigbeeConfig zigbee`, `EthernetConfig ethernet`, `uint8_t i2cSda` = `21`, `uint8_t i2cScl` = `22` |

## 11. String Enums (validated as text, not enum)

These "enums" exist only as strings in config or code. The tables list the
values the firmware actually recognizes.

### 11.1 `network.mode`

| Value | Real Effect (`WiFiManager::begin`) |
|-------|------------------------------------|
| `"STA"` | With non-empty `ssid` → client; with empty `ssid` falls back to AP |
| `"AP"` | Access point with `hostname` as SSID |

Any other value **invalidates the config** (`ConfigManager::validate`) and, if
it reached runtime, would fall back to `startAp()`.

### 11.2 `gpio[].mode`

| Value | Arduino Constant |
|-------|------------------|
| `"output"` | `OUTPUT` (+ `initial`) |
| `"input"` | `INPUT` (also the implicit default: any unknown string) |
| `"input_pullup"` | `INPUT_PULLUP` |
| `"input_pulldown"` | `INPUT_PULLDOWN` |

### 11.3 `storage.backend`

| Value | Real Status |
|-------|-------------|
| `"littlefs"` | Accepted by `validate()`; **no** code selects backend via this field |
| `"flash"` | Accepted by `validate()`; no associated implementation |
| `"sd"` | Accepted by `validate()`; historical storage on SD is enabled via `storage.sdEnabled`, not this field |

### 11.4 `shift_registers[].type`

| Value | Role |
|-------|------|
| `"74HC595"` | Output |
| `"74HC165"` | Input from one chip |
| `"74HC165_CASCADE"` | Input from 1…8 cascaded chips |

Compiled only with `SEMA_USE_SHIFT=1`, which **defaults to 0**.

### 11.5 `spi_expanders[].type`

| Value | Role |
|-------|------|
| `"MAX14830"` | UART expander via SPI (4 ports U0–U3 per CHANGELOG) |
| `"SC18IS602B"` | I²C expander via SPI |

Base 0.14.1 includes `Max14830Manager` and `Sc18is602bManager`. Options compile
according to flags and the consumer must apply the configuration in the
corresponding driver.

### 11.6 `sensors[].model` — 21 models in the current factory

| Model | Driver | Driver's Actual `model()` | Interface | `measure()` Fills |
|-------|--------|---------------------------|-----------|-------------------|
| `ADC` | `AdcSensor` | `ESP32-ADC` | `ADC` | 1 (channel/unit from config) |
| `ADS1115` | `Ads1115Sensor` | `ADS1115` | `I2C` | 1 (channel `pin` 0..3) |
| `AHT20` | `Aht20Sensor` | `AHT20` | `I2C` | 2 |
| `AHT10` | `Aht20Sensor` | `AHT10` | `I2C` | 2 |
| `AS3935` | `As3935Sensor` | `AS3935` | `I2C` | 1 |
| `BH1750` | `Bh1750Sensor` | `BH1750` | `I2C` | 1 |
| `BME280` | `Bme280Sensor` | `BME280` | `I2C` | 3 |
| `BMP280` | `Bmp280Sensor` | `BMP280` | `I2C` | 2 |
| `CO` | `CoSensor` | `CO` | `ADC` | 1 |
| `CCS811` | `Ccs811Sensor` | `CCS811` | `I2C` | 2 |
| `HDC1080` | `Hdc1080Sensor` | `HDC1080` | `I2C` | 2 |
| `DS18B20` | `Ds18b20Sensor` | `DS18B20` | `1-Wire` | 1 per device |
| `PCNT` | `PcntSensor` | `PCNT` | `GPIO` | 1 |
| `PMS5003` | `Pms5003Sensor` | `PMS5003` | `UART` | 3 |
| `SCD30` | `Scd30Sensor` | `SCD30` | `I2C` | 3 |
| `SGP30` | `Sgp30Sensor` | `SGP30` | `I2C` | 2 |
| `S12SD` | `S12sdSensor` | `S12SD` | `ADC` | 1 |
| `SHT31` | `Sht31Sensor` | `SHT31` | `I2C` | 2 |
| `SHT40` | `Sht40Sensor` | `SHT40` | `I2C` | 2 |
| `SOLAR` | `SolarSensor` | `SOLAR` | `ADC` | 1 |
| `VEML6075` | `Veml6075Sensor` | `VEML6075` | `I2C` | 3 |

⚠️ The config value and the driver's `model()` **do not always match**: `ADC`
(config) → `ESP32-ADC` (driver). Any other `model` leaves `create()` as
`nullptr` and `SemaCore::applySensors()` prints `Sensor desconocido: <id> (modelo <model>)`.

### 11.7 `Sensor::interface()` — Possible Values

`"I2C"` · `"1-Wire"` (with hyphen) · `"ADC"` · `"GPIO"` (the PCNT driver) · `"UART"`.

### 11.8 Boards and Features (compile-time, `include/hw/HwProfile.hpp`)
| Board (`build_flags`) | `SEMA_BOARD_ID` | `SEMA_FLASH_MB` | `SEMA_NATIVE_ETH` |
|-----------------------|-----------------|----------------:|:-----------------:|
| `BOARD_ESP32_WROOM` | `esp32-wroom-4mb` | 4 | 1 |
| `BOARD_ESP32_WROOM32U` | `esp32-wroom32u-16mb` | 16 | 1 |
| `BOARD_ESP32_S3` | `esp32-s3-8mb` | 8 | 0 |
| `BOARD_ESP32_C6` | `esp32-c6-8mb` | 8 | 0 |
| `BOARD_ESP32_C3` | `esp32-c3-4mb` | 4 | 0 |
| `BOARD_ESP32_S2` | `esp32-s2-4mb` | 4 | 0 |
| `BOARD_ESP32_WROOM_W5500` | `esp32-wroom-w5500` | 4 | 0 |
| `BOARD_ESP32_WROOM32U_32MB` | `esp32-wroom32u-32mb` | 32 | 1 |
| `BOARD_ESP32_WROOM_PCB_W5500` | `esp32-wroom-pcb-w5500` | 4 | 0 |

**RS-485 Transceivers** (enum `ModbusTransceiver`, runtime `modbus.transceiver`; default `AUTO`):

| Value | Enum | Description |
|-------|------|-------------|
| 0 | `NONE` | No transceiver |
| 1 | `AUTO` | Auto (default) |
| 2 | `MAX3485ED` | Half-duplex 3.3 V, non-isolated |
| 3 | `SN65HVD75DR` | Half-duplex 3.3 V, non-isolated (limited slew-rate) |
| 4 | `TD501D485H` | Galvanically isolated, pin-compatible ADM2483 |
| 5 | `ADM2483BRWZ` | Isolated half-duplex, up to 500 kbps |

All half-duplex with active-high DE/RE and the same DE/RE control; the only practical difference is galvanic isolation. The selection is **informational** (does not change bus code).

**CAN Transceivers** (enum `CanTransceiver`, runtime `can.transceiver`; default `AUTO`):

| Value | Enum | Description |
|-------|------|-------------|
| 0 | `NONE` | No transceiver |
| 1 | `AUTO` | Auto (default) |
| 2 | `SN65HVD233DR` | 3.3 V, RS pin (standby) |
| 3 | `SN65HVD234DR` | 3.3 V, 5 V tolerant bus, RS pin (standby) |

The `can.rs` pin (if not `0`) is left `HIGH` = normal mode (standby disabled).

---

## See also

- [Internal API Reference](Referencia-API-interna.md) · [Code Reference](Referencia-de-codigo.md) · [Configuration Reference](Referencia-configuracion.md) · [Architecture](Arquitectura.md) · [Modules and Lifecycle](Modulos-y-ciclo-de-vida.md) · [Power and Consumption](Energia-y-consumo.md) · [Alarms and Rules](Alarmas-y-reglas.md) · [Version Compatibility](Compatibilidad-de-versiones.md)
