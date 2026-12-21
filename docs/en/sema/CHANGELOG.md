# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
and the project adheres to [Semantic Versioning](https://semver.org/lang/es/).
See also [`VERSIONADO.md`](VERSIONADO.md).

## [1.117.0] - 2026-12-16

### Changed

- Integration of `ESP32-Base` 0.14.1 with an immutable tag dependency and a
  `SEMA_*` → `BASE_*` bridge in `HwProfile.hpp`.
- The consumer retains `HwProfile.hpp`, `Version.hpp`, and `config_master.h`; Base
  now includes the single implementation of `EthernetManager`.
- Ten environments declare SEMA `1.117.0`; `test_build_src=true` and entry-point
  guards allow tests to be compiled with production code.

### Fixed

- `SemaSensorFactory` validates ADC and PCNT using `SEMA_USE_SENSOR_ADC` and
  `SEMA_USE_SENSOR_PCNT`, without relying on catalog labels.
- Numeric and mutually exclusive LAN8720A/W5500 PHY selection.
- `ForecastEngine` prevents rain-decay overflow with
  `-static_cast<float>(horizonHours) / decayHours`.
- `PM10` prediction uses its own model instead of reading the `PM25` model.

### Removed

- Legacy `Forecast` and `DerivedEngine` engines; `ForecastEngine` and
  `DerivedCalculator` remain.
- SEMA copy of `EthernetManager.cpp`, Unity workarounds, and obsolete operational
  artifacts/documents.

### Validation

- The `test_derived_calculator`, `test_forecast`, and `test_sensor_factory` suites
  compile and link on `esp32doit-devkit-v1`; the compile-only pass marked them
  `SKIPPED` and reported `0 test cases`.
- Direct execution on CP210x `COM4`: DerivedCalculator 14/14, ForecastEngine 13/13,
  and SemaSensorFactory 3/3, confirmed by their exact serial banners.
- Ten normal builds finished with `10 succeeded`; V3/V4 passed, and normal WROOM
  firmware was rebuilt and verified.
- Nine LittleFS images and 19 binaries regenerated; 18 OTA hashes verified for nine
  boards, with `demo` excluded from OTA discovery.

### Dependencies

- `ESP32-Base` 0.12.0 → 0.14.1.

## [1.116.0] - 2026-12-13

### Added

- **Unified master configuration (`config_master.h`)**: Single file for pins, I²C addresses, feature flags, and compile-time validation. Pin and I²C address collision validation with `static_assert`, causing compilation to fail if conflicts exist. `config_master.h.template` in ESP32-Base for consumer projects (Invernadero, etc.) to copy and adapt.
- **Universal SensorFactory in ESP32-Base**: `base::SensorFactoryBase<DomainFactory>` pattern + `base::IDomainSensorFactory` interface with a model catalog, validation of individual specs and mutually exclusive groups (BME280/BMP280, SHT31/SHT40, AHT10/AHT20). SEMA implements `SemaSensorFactory` with a dynamic catalog for the web.
- **IForecast interface in ESP32-Base**: Generic `base::IForecast` interface with 9 quantities (temperature, humidity, pressure, wind_speed, wind_direction, rain, co2, pm25, pm10), optional NVS persistence, and a `periodicHourly` hook in `SemaCore` for automatic saving.
- **Improved ForecastEngine in SEMA**: 9 quantities, quantity-specific models (trend + diurnal + AR(1) residual for temp/hum/pressure, persistence + Weibull for wind, circular mean for direction, 6h seasonal decay for rain), Bayesian confidence based on residual variance, and NVS persistence.
- **DerivedCalculator extensions**: New derived quantities: `absolute_humidity` (g/m³), `mixing_ratio` (g/kg), `enthalpy` (kJ/kg), `humidex`, `thi`, `apparent_temperature` (Steadman), `uvi` from VEML6075 (UVA/UVB). Propagation of input `Quality` to derived values. Critical fix in `rain_accumulated` (accumulates only the increment, not the total value). `convertUnit` completed for all quantities (light→fc, solar_radiation→BTU/ft²/h, absolute_humidity→gr/ft³, mixing_ratio→gr/lb, enthalpy→BTU/lb, lightning_distance→mi, etc.).
- **Compile-time validation of mutually exclusive sensors**: `SemaSensorFactory::validateSensorGroup()` detects BME280+BMP280, SHT31+SHT40, AHT10+AHT20, and I²C collisions in the complete configuration.
- **Pre-build validation script**: `scripts/validate_config_master.py` in ESP32-Base, integrable into `platformio.ini` via `extra_scripts = pre:scripts/validate_config_master.py`.

### Changed

- **Simplified HwProfile.hpp**: Pins and flags mapped from `config_master.h`; hardcoded code removed. Single source of pins (`config_master.h`).
- **ESP32-Base v0.12.0**: `config_master.h.template`, `SensorFactory.hpp`, `IForecast.hpp`, `core_hooks.h` (`getForecast`, `periodicHourly` hooks), `validate_config_master.py`, `SemaCore` storage accessor, and `scheduler` hourly task.
- **Dynamic web catalog**: `sensorCatalogJson()` generated from `SemaSensorFactory::getModelCatalog()`.
- **Updated `measurementLabelsJson`**: Includes labels for new derived quantities.

### Fixed

- **Accumulated rain bug**: `rainTotal_` now adds only the increment since the last reading, not the counter's total value.
- **Propagated Quality**: Derived values inherit the worst `Quality` of their inputs (previously always `Valid`).
- **Known I²C conflicts**: BME280/BMP280 (0x76/0x77), SHT31/SHT40 (0x44), AHT10/AHT20 (0x38), PCF8574/HDC1080 (0x40), PCF8574/AHT20 (0x38), MCP23017/SHT31/SHT40 (0x44), CCS811/SGP30 (0x58/0x5A), BME280/SHT31/SHT40 validated in `config_master.h` and `SemaSensorFactory`.
- **`convertUnit` completed**: All supported quantities (light, solar_radiation, absolute_humidity, mixing_ratio, enthalpy, apparent_temperature, humidex, thi, wind_direction, co2/eco2, pm25/pm10, tvoc, uva/uvb, uvi, lightning_distance, vpd, aqi).
- **`strcmp` in IForecast**: Added `#include <cstring>`.
- **`NAN` in ForecastEngine**: Replaced with `std::numeric_limits<float>::quiet_NaN()` and `<limits>`.

### Dependencies

- `ESP32-Base` v0.11.0 → v0.12.0.

## [1.115.0] - 2026-12-11

### Added

- **ConfigManager::migrate()**: Automatic migration of configuration schema versions with detailed error messages in `/api/v1/config` when there is a schema mismatch.
- **Health endpoints**: `/api/v1/mdns` (mDNS status), `/api/v1/health/reset` (counter reset), `/api/v1/health/reeval` (forced re-evaluation).
- **update_channel in `/api/v1/update/check`**: Update channel (stable/beta/alpha) configurable in `system.updateChannel`.
- **HistoryStore multi-backend**: Support for LittleFS, Flash, and SD with automatic selection via `storage.backend`. Retention works without an SD card.
- **HistoryStore::prune()**: Scheduled cleanup every hour according to `storage.retentionDays`.
- **Real modules**: `SensorModule` and `PublishersModule` registered in `ModuleRegistry` with a complete lifecycle (install/configure/enable/start/loop/stop).
- **Expanded SPI/I2C drivers**: `MAX14830` (quad UART over SPI), `SC18IS602B` (I2C→SPI bridge), `MCP23S17` (16-pin GPIO over SPI).
- **Per-sensor signal filters**: `debounceUs` for PCNT (rain gauge/anemometer), `samples` for ADC (battery with moving average), `filterConfig` JSON for custom filters (e.g., moving_average).
- **Automatic Deep Sleep**: Complete cycle in `SemaCore` with `PowerManager::sleep()`, timer + GPIO wake sources (rain gauge via `energy.rainPin`).
- **Automatic backup before OTA**: Copies `/history.jsonl` and `/history.jsonl.agg` from LittleFS to SD if `storage.sdEnabled=true` and the backend is not SD.
- **RBAC (Roles) for the API**: `viewer` roles (GET only), `operator` (GET + non-critical configuration), `admin` (full), `central_server` (Central Server). Configurable via `security.roles` JSON.
- **Signed OTA**: ECDSA/P-256 firmware signature verification (`X-Signature` header + `security.otaPubKey` PEM) in addition to SHA-256.

### Changed

- `ESP32-Base` updated to v0.12.0 (ConfigManager migrate, HistoryStore backends, PowerManager sleep, HttpServer RBAC/OTA signed, Max14830Manager, Sc18is602bManager, ModuleRegistry).
- `PcntSensor` configurable debounce (`debounceUs`, default 1ms) to filter rain gauge/anemometer bounce.
- `AdcSensor` averages `samples` readings (default 16) + optional moving average via `filterConfig`.
- `HistoryStore::status()` returns `"ok"` or `"sd_absent"` for diagnostics.

### Fixed

- `SemaCore` loop variable scope for OTA signature verification (sha/shaComputed moved to the correct scope).
- `verifyOtaSignature` correctly uses `mbedtls_base64_decode` (malloc + 2 calls).
- `HttpServer` includes `LittleFS.h` and `SD.h` for automatic OTA backup.

### Dependencies

- `ESP32-Base` v0.11.0 → v0.12.0.

## [1.114.1] - 2026-11-16

### Fixed

- **TWDT watchdog with incorrect timeout**: If the Arduino core had already initialized the task watchdog (5 s), `Watchdog::begin()` ignored the configured timeout (10 s) and the firmware was reset by the watchdog after 5 s. The timeout is now reconfigured (`esp_task_wdt_reconfigure`). Via ESP32-Base v0.10.1.

## [1.114.0] - 2026-11-16

### Changed

- **Clean dashboard**: Removed the editable dashboard (Gridstack) and redesigned a page that displays only connected sensors (name, value + unit, status) and all forecasts by quantity and horizon (−40 KB flash).

### Fixed

- **Configuration saving**: The JSON configuration exceeded the 4 KB limit of an NVS entry (`nvs_set_str`), so all "save" forms failed. It is now persisted to LittleFS (`/config.json`, D-0046).
- **Incorrect time**: `nowEpoch()` returned local epoch (including offset), but consumers treated it as UTC → the time appeared shifted (−3 h in Buenos Aires). It now returns UTC.
- **Blank `/config/sensors` page**: The firmware's largest page made a duplicate copy of the body (~25 KB) before serving it, exhausting the heap. It is now replaced in place (without copying).

### Dependencies

- `ESP32-Base` v0.9.0 → v0.10.0.

## [1.113.0] - 2026-11-16

### Added

- **Lightweight slave firmware (Phase 2b)**: `SEMA_USE_WEB` flag (default ON) that allows the web server + its PROGMEM assets to be compiled out (−211 KB flash). Combined with `SEMA_USE_ETHERNET=0`, it enables a node that only publishes measurements via ESP-NOW to the master.
- **Slave environments**: `esp32-c3-devkitm-1` and `esp32-s2-saola-1` (4 MB) with web/Ethernet disabled and ESP-NOW mesh enabled.

### Changed

- `ESP32-Base` v0.8.0 → v0.9.0 (`SEMA_USE_WEB` flag).

### Fixed

- The version injected into `platformio.ini` (`SEMA_FW_VERSION`) had remained at `1.111.0` when v1.112.0 was released (the boot banner and OTA displayed the old version); it is now synchronized with `Version.hpp` at `1.113.0`.

## [1.112.0] - 2026-11-16

### Added

- **Ethernet PHY selector by flag**: `SEMA_ETH_PHY_LAN8720A` / `SEMA_ETH_PHY_W5500` choose between LAN8720A (RMII, native MAC) and W5500 (SPI) independently of the board. The flag overrides the board default, making it possible to "save pins" and move the W5500 wherever needed.
- **Custom SPI driver for W5500**: Honors the configurable `SEMA_ETH_SPI_*` pins instead of the host's fixed pins; fixes `ConfigManager` taking pins from the Arduino/LoRa bus instead of the Ethernet bus.
- **ESP-NOW Mesh (Phase 2a)**: Master/slave `MeshManager` (ANNOUNCE/SENSOR_DATA/COMMAND/ACK/HEARTBEAT) with `SEMA_USE_MESH_ESPNOW` flag + web route `/api/v1/mesh`. Transport for the node mesh (Phase 3), without depending on IP.

## [1.111.0] - 2026-11-15

### Added

- **Modbus TCP Server** (`SEMA_USE_MODBUS_TCP`): Holding registers + coils mapped to measurements/GPIO, over lwIP sockets (transport-agnostic, works with Ethernet and WiFi).
- **BACnet/IP Server** (`SEMA_USE_BACNET`): Who-Is→I-Am + ReadProperty→ComplexAck for Device/AnalogInput/BinaryInput objects, over lwIP UDP (port 47808). Minimal and self-contained.
- **RS-485 transceivers**: MAX3485ED / SN65HVD75DR / TD501D485H / ADM2483BRWZ (configurable enum).
- **CAN transceivers**: SN65HVD234DR / SN65HVD233DR (enum + optional RS standby pin).

### Changed

- `ESP32-Base` v0.5.0 → v0.7.0 (Modbus TCP v0.6.0 + BACnet/IP v0.7.0).

### Notes

- The `vitaly.ruhl/ESP32 BACnet Stack` library is **client-only** (no server); a minimal self-contained BACnet/IP server was implemented, so **there is no GPL dependency**.

## [1.110.0] - 2026-11-15

### Added

- **UART/SPI/mux/ADC expanders** (via `ESP32-Base` v0.4.0 → v0.5.0): SC16IS752 (dual UART over I²C), SC18IS602B (I²C→SPI bridge), TCA9548A (8-channel I²C mux), ADS1115 (4-channel 16-bit ADC). `SEMA_USE_SC16IS752/SC18IS602B/TCA9548A/ADS1115` flags (default OFF) + configuration + web routes. MAX14830 deferred (no library in the registry).

## [1.109.0] - 2026-11-15

### Changed

- **Visual redesign of the web dashboard**: Dark OLED palette (`#0F172A`), teal/cyan accent (`#22d3ee`), monospace numeric values, subtle glow, smooth theme transition, and amber `--warn`. Via `ESP32-Base` v0.3.1 → v0.4.0.

## [1.108.0] - 2026-11-15

### Changed

- Migration to **ESP-IDF core 3.x** (PlatformIO `espressif32` 8.0.0, arduino-esp32 3.x): Watchdog API (`esp_task_wdt_config_t`), W5500 Ethernet (`ETH_W5500_DEFAULT_CONFIG(spi_host, spi_devcfg)`, `ETH.begin(type, ...)`), and FreeRTOS `TaskHandle_t` (pointer to struct, no longer `void*`).
- `ESP32-Base` v0.1.0 → v0.3.1 (extraction + I²C expanders + chip detection + C6 compatibility).
- `SEMA_NATIVE_ETH` board detection now uses `CONFIG_IDF_TARGET_*` (sdkconfig) in `board_config.h`, not `__has_include("hw/HwProfile.hpp")` (which failed in library units).

### Added

- **ESP32-C6** environment (`esp32-c6-devkitc-1`, RISC-V, 8 MB): Matter/Thread/slave target; Ethernet/LoRa/Modbus/CAN/Zigbee disabled by flags.
- Compile-time chip detection (`include/base/chip.hpp`: `BASE_CHIP_NAME`, `BASE_HAVE_*`, `BASE_CORE_COUNT`, `BASE_IS_RISCV`) + runtime information (`base::ChipInfo`: `chipModel/chipRevision/flashSize/psramSize/coreCount`).
- I²C expanders: MCP23S17, PCA9685, PCF8574 (drivers + `SEMA_USE_*` flags + configuration + web).

### Fixed

- C6 compatibility: `PowerManager` deep-sleep GPIO wakeup (`esp_deep_sleep_enable_gpio_wakeup` when `SOC_PM_SUPPORT_EXT0_WAKEUP` is unavailable); `#if SEMA_USE_ETHERNET` guard in `onNetwork()`; OneWire pinned to a commit with C6 support.

## [1.107.0] - 2026-11-15

### Changed

- Extraction of the reusable `ESP32-Base` base (PlatformIO library, `namespace base::`): SEMA consumes it through `lib_deps` `https://github.com/AlessandroKlein/ESP32-Base.git#v0.1.0` (WiFi, Ethernet, web, NVS, runtime, publishers, alarms, buses, infrastructure).
- The 65 generic modules in `src/core/**`/`include/core/**` move to `ESP32-Base`; SEMA retains the meteorological domain (sensors, derived values, forecast) via `src/core/SemaGlue.cpp` (14 `base::CoreHooks` hooks).
- Derived quantities (dew_point, heat_index, qnh, vpd, …) now flow to history/publish/rules/forecast in addition to the web (calculated only once in `SensorManager::readAll()`).

### Fixed

- Duplication of derived quantities in `/api/v1/sensors` (they were emitted twice).
- Const-correctness: `const` getters in `SemaCore` and mutable wind hooks (`/api/v1/wind/north`, `/api/v1/wind/resistors`) without `const_cast`.
- Removed dead `SEMA_FIXED_HARDWARE` flag (consolidated into `SEMA_PINS_FROM_FILE`).

## [1.106.0] - 2026-11-14

### Added

- Runtime toggling of elements (sensors, buses, Ethernet, Modbus, CAN, LoRa, Zigbee) persisted in NVS, also in the PCB variant.
- Pin editing only in AP mode (`pinsLocked()`); in STA, pins are read-only with an i18n note (es/en).
- `ap_mode` and `pins_from_file` exposed in `/api/v1/system`.

## [1.105.0] - 2026-11-14

### Added

- AHT10 sensor as its own model (alias of the AHT20 driver; AHT10/AHT20 auto-detection).
- `docs/PCB-V1-CORRECCIONES.md` §9: User firmware requirements (elements that can be enabled by the end user, pin editing only in AP mode, reusable base repository).

### Changed

- Pin map v2: WH-SP-WD wind vane → GPIO14 (pulses/reed), WH-SP-WS01 anemometer → PCNT (3.3V/10k).

### Fixed

- `esp32-p4` environment disabled: The `esp32-p4-function-ev` board does not exist in the installed `espressif32 7.1.3` platform (requires `espressif32 ≥ 7.2`).

## [1.104.0] - 2026-11-14

### Added

- Short-term forecast (temperature/humidity/rain) with `/api/v1/forecast` endpoint and a "Forecast" section in the dashboard.
- Sensors in the web catalog: CCS811 (eCO₂/TVOC, I²C), HDC1080 (temperature/humidity, I²C), and S12SD (UV, analog); I²C addresses 0x5A/0x5B.
- `esp32-wroom32u-32mb` board identity (32 MB variant of the WROOM-32U PCB).

### Fixed

- `EthernetManager`: `g_eth_netif` declared under `#if !SEMA_NATIVE_ETH` (allows compiling ESP32-P4, which uses W5500).

## [1.103.0] - 2026-10-08

### Changed

- MAX14830 displays its 4 selectable UART ports (U0-U3).

## [1.102.0] - 2026-10-08

### Removed

- data/ folder removed; gridstack saved in docs/Optimizacion web/ and served from PROGMEM.
- onStaticFile and the web server's LittleFS dependency removed.

## [1.101.0] - 2026-10-08

### Added

- I2C bus selector on sensors (native or SC18IS602B).
- UART selector on sensors/modules (GPIO or MAX14830) for Zigbee and Modbus.

## [1.100.0] - 2026-10-08

### Changed

- gridstack (CSS/JS) embedded in PROGMEM and served with gzip (Content-Encoding), without depending on LittleFS.

## [1.99.0] - 2026-10-08

### Fixed

- MCP23S17 and SPI expanders (MAX14830/SC18IS602B) displayed with their CS in Bus Pins.

## [1.98.0] - 2026-10-08

### Added

- SPI expanders: MAX14830 (UART over SPI) and SC18IS602B (I2C over SPI), arbitrary quantity, only CS is configured.

## [1.97.0] - 2026-10-08

### Changed

- Reserved pins are displayed disabled as occupied (not hidden).
- WROOM SPI moved to 14/12/15 to avoid conflicts with RMII Ethernet; LoRa RST to 32.

## [1.96.0] - 2026-10-08

### Changed

- I2C with its own save button that restarts the device when SDA/SCL changes.

## [1.95.0] - 2026-10-08

### Changed

- SPI pins (SCK/MISO/MOSI) displayed and reserved.
- RMII Ethernet reserved only when enabled.

## [1.94.0] - 2026-10-08

### Added

- Editable bus pins: Enable/disable modules (Modbus/CAN/LoRa/Zigbee/Ethernet), select CS (SPI) and I2C (SDA/SCL).
- microSD chip-select moved to Bus Pins.

## [1.93.0] - 2026-10-08

### Fixed

- MCP23S17 pins configured as input/output remain reserved (they cannot be used as CS for other chips).

## [1.92.0] - 2026-10-08

### Changed

- General section separated from NTP (units/language).
- microSD chip-select as a pin dropdown.
- Bus pins are reserved only if the element is enabled.
- Demo: MCP23S17 connected (CS=5) with 16 outputs.

## [1.91.0] - 2026-10-08

### Added

- MCP23S17 as an expander: Its 16 pins (A0-B7) are added to the pin selectors when enabled.

## [1.90.0] - 2026-10-08

### Added

- Custom modals (replace confirm()/alert()).

## [1.89.0] - 2026-10-08

### Fixed

- Pins reserved by hardware (RMII Ethernet) do not appear in the pin selectors.
- Zigbee (18/19) and LoRa CS (10) defaults corrected to avoid overlap.

## [1.88.0] - 2026-10-08

### Changed

- More polished CSS (transitions, focus, shadows, modal with blur and animation).
- Occupied pins appear disabled (they cannot be selected).

## [1.87.0] - 2026-10-08

### Removed

- Card footer (sensor_id · quality) removed from the dashboard.

## [1.86.0] - 2026-10-08

### Changed

- Card names in Spanish with a tooltip (?).
- More strings translated (buttons and nav).

## [1.85.0] - 2026-10-08

### Changed

- /config/network separated: WiFi and mDNS with independent save buttons.
- Temperature label clarified (Chip temp, internal).

## [1.84.0] - 2026-10-08

### Fixed

- WiFi data (SSID/IP/mDNS) did not appear: The /api/v1/system JSON was too small and discarded those fields.

## [1.83.0] - 2026-10-08

### Fixed

- Internal ESP temperature corrected (approximately -10 C).
### Added

- mDNS toggle in /config/network (works with the config.network.mdns flag).
- Style of the password eye button and advanced configuration.

## [1.82.0] - 2026-10-08

### Added

- Eye button to view the WiFi password and collapsible advanced config (IP/gateway/mask/DNS).
- WiFi data (SSID, IP, mDNS) in /config/system.
- Shared I2C bus (SDA/SCL) as a single element; unique pins without repetition (PIN/RX/TX/CS).

## [1.81.0] - 2026-10-08

### Added

- Demo with derived quantities (dew point, heat index, QNH, VPD, AQI, etc.).
- ESP data in /config/system: Internal temperature, restarts, and reset reason.

## [1.80.0] - 2026-10-08

### Added

- GPIO pin selectors: Show only free pins and an unassigned option.

## [1.79.0] - 2026-10-08

### Changed

- More complete demo: Adds battery, solar radiation, PM10, and wind gusts.

## [1.78.0] - 2026-10-08

### Fixed

- Demo: When units are changed, numeric values are converted (not just the label).

## [1.77.0] - 2026-10-08

### Changed

- Unified menu (dashboard and config use the same nav) and translation of section titles (es/en).

## [1.76.0] - 2026-10-08

### Fixed

- Config saving: NVS out of space. Removed the config_bak backup and added automatic recovery (clear and retry).

## [1.75.0] - 2026-10-08

### Added

- Multi-language es/en in navigation and a language selector in /config/system.

## [1.74.0] - 2026-10-08

### Fixed

- Light/dark theme now works on all configuration pages (kThemeJs was missing).

## [1.73.0] - 2026-10-07

### Added

- Unit selector (metric/imperial) in /config/system.

## [1.72.0] - 2026-10-07

### Added

- Pages by section: /sensors (live readings) and /events (events).

## [1.71.0] - 2026-10-07

### Removed

- GPIO outputs/inputs section from /config/sensors.

## [1.70.0] - 2026-10-07

### Added

- Tiered history aggregation: Hourly averages of the oldest data (/api/v1/history?series=aggregated series).

## [1.69.0] - 2026-10-07

### Changed

- Shift registers (cascade) disabled by default (SEMA_USE_SHIFT flag, beta).

## [1.68.0] - 2026-10-07

### Added

- microSD (SPI) configurable from the web: Enable/disable + chip-select.
- History saved to microSD; without an SD card, charts remain empty (without using internal memory).

## [1.67.0] - 2026-10-07

### Added

- Hierarchical per-task watchdog: Each task sends a heartbeat with its timeout and is exposed in /api/v1/health.

## [1.66.0] - 2026-10-07

### Changed

- Bus pins per board: RMII Ethernet (WROOM) vs W5500 SPI (S3).
- MicroSD documented over SPI (not SDMMC) with its chip-select.

## [1.65.0] - 2026-10-07

### Added

- Time zone in timestamps (configTzTime + local epoch).
- Fail-safe config: config_bak backup and automatic restoration.

## [1.64.0] - 2026-10-07

### Added

- Cascaded shift registers: Add multiple 74HC595/74HC165 devices, each with LATCH and its 8 pins.
- Expander tooltips (?) with data types and voltages.

## [1.63.0] - 2026-10-07

### Changed

- LAN8720A Ethernet: Official Espressif RMII pins documented in HwProfile and visible in Bus Pins.

## [1.62.0] - 2026-10-07

### Changed

- MCP23017 -> MCP23S17 (SPI) with CS and configuration of the 16 pins.
- Shift register: Uses MOSI/SCLK from the SPI bus and only LATCH per chip.

## [1.61.0] - 2026-10-07

### Changed

- Expanders separated: MCP23017 (address), 74HC595/74HC165 (type+pins), and GPIO, each with its own entry.

## [1.60.0] - 2026-10-07

### Changed

- ADS1115: The A0-A3 channel is selected from each analog sensor (SOURCE=ADS1115), not from the chip.

## [1.59.0] - 2026-10-07

### Added

- ADS1115: Configurable A0-A3 channel and quantity (what it measures).

## [1.58.0] - 2026-10-07

### Added

- DS18B20: Reading by ROM address (getTempC by DeviceAddress).

## [1.57.0] - 2026-10-07

### Changed

- DS18B20: A single 1-Wire bus pin and a ROM address per sensor.

## [1.56.0] - 2026-10-07

### Added

- ADC source (native ESP32 or ADS1115) for analog sensors.
- Multiple DS18B20 sensors (add/remove with a name).

## [1.55.0] - 2026-10-07

### Changed

- Specific sensors: Wind Vane, Battery, Anemometer, and Rain Gauge (each with its input/channel).

## [1.54.0] - 2026-10-07

### Changed

- Sensors with descriptions (tooltip ?) and clarified names (wind vane, rain gauge, anemometer).

## [1.53.0] - 2026-10-07

### Fixed

- Sensor switches (toggle) now switch (label).

### Added

- Expanders and outputs section: 74HC595/74HC165 register + GPIO (native or MCP23017).
- POST /api/v1/config/io endpoint.

## [1.52.0] - 2026-10-07

### Changed

- Sensors: Disabled by default (safety), styled toggle, and I2C address selector.
- Save only enabled sensors (avoids NVS size error).

## [1.51.0] - 2026-10-07

### Added

- /config/sensors page: Configure enablement and pins for the 17 supported sensors.
- POST /api/v1/config/sensors endpoint.

## [1.50.0] - 2026-10-07

### Added

- Public dashboard without a session (theme + login only, no menu or editing).
- Footer with name/version/board (responsive).
- GET /login route.

## [1.49.0] - 2026-10-07

### Changed

- Layout: Positions preserved on reload (without compact).
- Edit/delete buttons visible only in Edit mode.
- Charts with fixed height.

### Debug

- Serial log of config save failure (putString).

## [1.48.0] - 2026-10-07

### Fixed

- Duplicate cards due to key collision (mkey includes measurement).
- Save layout in a separate NVS key (fixes 500 caused by size).
- Demo charts with fictitious history + slower refresh (60s).

## [1.47.0] - 2026-10-07

### Fixed

- Dashboard: Fixed the bug that left the page at Loading (orphaned wind vane IIFE).
- OTA: Progress bar and redirect to the dashboard.

## [1.46.0] - 2026-10-07

### Fixed

- JSON buffer enlarged (8 KB) in endpoints (possible truncation of demo measurements).
- /config/sensors displays the pins (I2C, Modbus, CAN, LoRa, Zigbee, Ethernet).

## [1.45.0] - 2026-10-07

### Fixed

- Save login/station: PUT /api/v1/config uses webAuthed() (previously authorized()).
- Clock card (NTP time) on the dashboard.

## [1.44.0] - 2026-10-07

### Added

- Demo mode (SEMA_DEMO): Fictitious values to test the web interface without sensors.
- /config/sensors page (listing + pin source).
- mDNS link in /config/network and OTA check via firmware_manifest.json.

### Changed

- mDNS: Sanitized hostname (verified against ESPmDNS core 3.x).

## [1.43.0] - 2026-10-07

### Changed

- Unified CSS: Dashboard uses the same variables/navbar as /config.
- mDNS: Hostname sanitization (alphanumeric characters and hyphens only).

## [1.42.0] - 2026-10-07

### Fixed

- Authentication of /config/* pages: Unified web access (no login configured = open).
- Config pages now display and save values correctly.

### Changed

- NTP/time zone with lists (offsets + servers + custom).
- Dashboard: Shared navbar + theme button in the header.

## [1.41.0] - 2026-10-07

### Changed

- Routes /config/network, /config/security, /config/system, /config/wind.
- Clean dashboard (grid + charts only).
- Centered CSS + improved navbar.

### Added

- NTP configuration (server + time zone) in /config/system.
- Check for updates from GitHub.

## [1.40.0] - 2026-10-07

### Added

- Multi-page: /network, /security, /system routes with a shared navbar.
- Static IP/DNS/gateway in network configuration.
- Additional named API keys (generate/revoke).

## [1.39.0] - 2026-10-07

### Fixed

- Dashboard: No flicker on refresh (single construction + value updates).
- WiFi scan: Retry and a valid response on failure.

## [1.38.0] - 2026-10-07

### Fixed

- Gridstack Dashboard: Fixed overlap when adding/removing cards (removeAll + compact).

## [1.37.0] - 2026-10-07

### Added

- WiFi scan + SSID autocompletion (GET /api/v1/wifi/scan).
- Username/password login (security.username/password).
- Navbar and automatic restart when saving the network.

## [1.36.0] - 2026-10-07

### Fixed

- Config: JSON buffer enlarged (16 KB) — fixes the save error.

### Changed

- WiFi network separated from station/security configuration (POST /api/v1/config/network).

## [1.35.0] - 2026-10-07

### Added

- OTA integrity verification (X-SHA256 header).

## [1.34.0] - 2026-10-07

### Added

- Persistent light/dark theme in the dashboard (🌓 button).

## [1.33.0] - 2026-10-06

### Added

- CSV export of history (`/api/v1/history?format=csv` + button in the dashboard).
- Time-based history retention (`storage.retention_days`).

## [1.32.0] - 2026-10-06

### Added

- Dashboard charts: Multiple series, axes with time/unit, and 1h/24h/7d ranges.
- Documentation `docs/ETHERNET-Y-BUILDFLAGS.md` (dual-chip Ethernet + build_flags).

### Changed

- `/api/v1/history` accepts up to 3000 records.

## [1.31.0] - 2026-10-06

### Added

- Dashboard: Add/remove cards and chart cards (last hour) by quantity.

## [1.30.0] - 2026-10-06

### Changed

- Gridstack.js served locally from LittleFS (no CDN): Offline dashboard.
- `data/` with `gridstack-all.min.js` + `gridstack.min.css` (flash with `uploadfs`).

## [1.29.0] - 2026-10-06

### Added

- Dashboard with Gridstack.js (editable, global layout, saved in config).
- Calibration of the WH-SP-WD wind vane using an 8-resistor table (web).
- `POST /api/v1/wind/resistors` and `POST /api/v1/dashboard/layout`.

### Changed

- Wind direction calculated using a resistor table (16 positions: 8 direct + 8 in parallel).

## [1.28.0] - 2026-10-06

### Added

- Metric/imperial units (config `system.units`).
- Derived quantities: Dew point, heat index, apparent temperature, QNH, VPD, AQI, barometric altitude, rain rate, wind direction.
- Wind vane north calibration (`POST /api/v1/wind/north`).
- `sensors[].enabled` to turn off sensors from the web.

### Changed

- `/api/v1/sensors` returns derived quantities + unit conversion.

## [1.27.0] - 2026-10-06

### Added

- Binaries per board + multi-chip `firmware_manifest.json` (OTA by chip).
- 4/8/16 MB partition tables.
- Future ESP32-WROOM-32U (16 MB) board in `platformio.ini` and `HwProfile.hpp`.

### Changed

- `/api/v1/system` exposes `board` and `flash_mb`.

## [1.26.0] - 2026-10-06

### Added

- Centralized hardware profile (`include/hw/HwProfile.hpp`) with `build_flags`: Features (`SEMA_USE_*`), Modbus transceiver (`SEMA_MODBUS_ISOLATED`), and pin source (`SEMA_PINS_FROM_FILE`).

### Changed

- Conditional compilation of buses; W5500 on a dedicated SPI peripheral (own CS), separate from the LoRa SPI.

## [1.25.0] - 2026-10-06

### Changed

- W5500 Ethernet (ESP32-S3): From a separate stack to an ESP-IDF `esp_eth` driver integrated with lwIP. The WebServer now serves over W5500.

## [1.24.0] - 2026-10-06

### Added

- Ethernet with two variants via `build_flags`: Native LAN8720A (`BOARD_ESP32_WROOM`) and W5500 SPI (`BOARD_ESP32_S3`).

## [1.23.0] - 2026-10-06

### Added

- Zigbee (RF-BM-2652P2 / CC2652P2, ZNP over UART) — `zigbee` config + `/api/v1/zigbee` API.

## [1.22.0] - 2026-10-06

### Added

- LoRa (SX1262) packet transmission/reception (`lora` config + `/api/v1/lora` API).

## [1.21.0] - 2026-10-06

### Added

- CAN 2.0 (TWAI) frame transmission/reception (`can` config + `/api/v1/can` API).

## [1.20.0] - 2026-10-06

### Added

- RS485/Modbus RTU master (`modbus` config + `/api/v1/modbus` API).

## [1.19.0] - 2026-10-06

### Added

- SOLAR sensor (solar radiation, analog pyranometer) — 17th sensor type.

## [1.18.0] - 2026-10-06

### Added

- CO sensor (carbon monoxide, analog) — 16th sensor type.

## [1.17.0] - 2026-10-06

### Added

- 74HC595/74HC165 shift registers (`shift_register` config + `/api/v1/shift` API).

## [1.16.0] - 2026-10-06

### Security

- Session cookie with `SameSite=Strict` (mitigates CSRF against `PUT /config`).

## [1.15.0] - 2026-10-06

### Added

- ADS1115 sensor (external 16-bit ADC, 4 channels) over I²C (15th sensor type).

## [1.14.0] - 2026-10-06

### Added

- MCP23017 expander in GPIO (`expander_addr`): 16 extra GPIOs over I²C.

## [1.13.0] - 2026-10-06

### Added

- AS3935 sensor (lightning detection) over I²C (14th sensor type).

## [1.12.0] - 2026-10-06

### Added

- Web login session expiration (1 h, sliding).

## [1.11.0] - 2026-10-06

### Added

- MQTT authentication (username/password) from configuration (`mqtt_user`/`mqtt_pass`).

## [1.10.0] - 2026-10-06

### Added

- SGP30 sensor (eCO₂ and TVOC) over I²C (13th sensor type).

## [1.9.0] - 2026-10-06

### Added

- Sensor hot reload: `PUT /config` re-creates the sensor catalog without restarting.

## [1.8.0] - 2026-10-06

### Added

- Publisher hot reload: `PUT /config` re-applies webhook and MQTT without restarting.

## [1.7.0] - 2026-10-06

### Added

- Configurable standalone GPIO (D-0050): Digital inputs/outputs via config +
  `/api/v1/gpio` API (GET reads, POST writes) and hot reload.

## [1.6.0] - 2026-10-06

### Added

- Login rate limiting (D-0048): Blocks for 60 s after 5 failed attempts.

## [1.5.0] - 2026-10-04

### Added

- Configuration editing from the UI: Form on the dashboard (name, WiFi,
  hostname, keys) + logout button.

## [1.4.0] - 2026-10-04

### Added

- Temperature chart on the dashboard (canvas, last 100 samples).

## [1.3.0] - 2026-10-04

### Added

- Advanced dashboard: History section on the web (last 20 measurements with
  date/time).

## [1.2.0] - 2026-10-04

### Added

- Reapply configuration without restarting: Rules and calibration are reapplied
  on `PUT /config` (sensors/publishers still require a restart).

## [1.1.0] - 2026-10-04

### Added

- `EventLog` rotation (D-0057): The event file retains the last N entries when
  it exceeds 2× the limit, instead of growing indefinitely.

## [1.0.0] - 2026-10-04

### First stable release

Complete SEMA base, ready for its primary scope:

- **Modular Core**: `SemaCore`, `EventBus`, `ConfigManager` (schema=1), Storage
  (NVS + LittleFS), `Scheduler`, `CapabilityManager`, `Watchdog`, `HealthMonitor`,
  `PowerManager`.
- **Sensors (12 types / 5 interfaces)**: I²C (BME280, BMP280, SHT40, SHT31, AHT20,
  BH1750, VEML6075, SCD30), 1-Wire (multi-device DS18B20), ADC, PCNT
  (rain/wind), UART (PMS5003). Factory-configurable catalog (D-0042) and
  Board Profile (D-0050) for PCBs.
- **Data**: MEASURE→VALIDATE→PROCESS→STORE→PUBLISH flow, derived values (dew
  point, heat index, vapor pressure, absolute humidity), history with
  rotation, and NTP/RTC (UTC epoch).
- **Web/API**: Dashboard with session login, complete REST `/api/v1`, WebSocket,
  persistent events/alarms.
- **Operation**: OTA with rollback, mDNS, WiFi reconnection, power (deep sleep +
  wake), backup/restore, diagnostics, and Health Monitor.

## [0.56.0] - 2026-10-03

### Added

- Web login with session (cookie): Access page for the dashboard and protection
  of `GET /config` and `GET /backup` (keys). Remains open if no keys are configured.

## [0.55.0] - 2026-10-03

### Added

- NTP/RTC (D-0044): NTP clock synchronization and real UTC epoch timestamps
  in measurements (`nowEpoch()` with fallback to uptime).

## [0.54.0] - 2026-10-03

### Added

- Board Profile (D-0050): `include/core/BoardProfile.hpp` with `SEMA_FIXED_HARDWARE`
  and fixed pins for a custom PCB (disables web pin configuration).

## [0.53.0] - 2026-10-03

### Added

- History rotation (D-0057): `HistoryStore` retains the most recent half and
  rewrites when reaching the limit (new measurements are no longer discarded).

## [0.52.0] - 2026-10-03

### Added

- Additional derived calculations (D-0044/§83): Vapor pressure (hPa) and absolute
  humidity (g/m³).

## [0.51.0] - 2026-10-03

### Added

- 1-Wire detection (`README.md` §12): `Ds18b20Sensor` reads all DS18B20 devices on
  the bus (multi-device, ids `SOIL`, `SOIL_1`, …).

## [0.50.0] - 2026-10-03

### Added

- `Pms5003Sensor` driver (PM1/PM2.5/PM10) over UART (Phase 5); `SensorSpec` with
  `rx`/`tx` pins.

## [0.49.0] - 2026-10-03

### Added

- `Scd30Sensor` driver (CO₂, temperature, and humidity) over I²C (Phase 5).

## [0.48.0] - 2026-10-03

### Added

- `Veml6075Sensor` driver (UV radiation: UVA/UVB/UV index) over I²C (Phase 4).

## [0.47.0] - 2026-10-03

### Added

- `PcntSensor` sensor (pulse counting via PCNT, D-0051/§21): Rain gauge,
  anemometer, etc. Integrated into the factory (`model: "PCNT"`).

## [0.46.0] - 2026-10-03

### Added

- Backup/restore (D-0044/D-0046): `GET/POST /api/v1/backup` with a self-describing
  artifact (config + metadata).

## [0.45.0] - 2026-10-03

### Added

- Configurable calibration (D-0055): `calibrations` in `schema=1` (gain/offset/range
  per channel).

## [0.44.0] - 2026-10-03

### Added

- Configurable alarm rules (D-0059): `rules` in `schema=1`; `Rule` now uses
  `String` (no risk of dangling pointers).

## [0.43.0] - 2026-10-03

### Added

- Configurable publishers (D-0010): `publishers` in `schema=1` (webhook URL,
  MQTT host/port/topic).

## [0.42.0] - 2026-10-03

### Added

- Enriched `/api/v1/diagnostics`: Firmware/hw, health, tasks, modules, events,
  and heap.

## [0.41.0] - 2026-10-03

### Added

- Health Monitor (D-0020): Aggregated health status (`HEALTHY`/`DEGRADED`/`ERROR`)
  and `/api/v1/health` with metrics (liveness + sensors + heap).

## [0.40.0] - 2026-10-03

### Added

- `security.server_key` (D-0048): Central Server → SEMA API key for
  API-based risk configuration; the local web interface uses `api_key`.

## [0.39.0] - 2026-10-03

### Added

- `Sht31Sensor` and `Bmp280Sensor` drivers (I²C) + factory entries; completes
  the Phase 2 catalog (`README.md` §9-10).

## [0.38.0] - 2026-10-03

### Added

- Configurable sensor catalog (D-0042): `sensors` in `schema=1` and
  `SensorFactory`; the configuration defines which drivers are instantiated.

## [0.37.0] - 2026-10-03

### Added

- WiFi reconnection policy with exponential backoff (`README.md` §183).

## [0.36.0] - 2026-10-03

### Added

- Hierarchical watchdog (D-0019): ESP32 task watchdog for the main loop.

## [0.35.0] - 2026-10-03

### Added

- Web dashboard (UI): HTML page served at `/` that consumes the local API and
  displays status + measurements with auto-refresh.

## [0.34.0] - 2026-10-03

### Added

- GPIO rain wake-up (D-0022): `PowerManager::enableRainWakeup()`.
- `energy.rain_pin` in `schema=1`.

## [0.33.0] - 2026-10-03

### Added

- `PowerManager` (D-0054): Power profiles and deep sleep with RTC timer wake.
- `GET /api/v1/energy` (profile and wake reason).

## [0.32.0] - 2026-10-03

### Added

- mDNS (`README.md` §61): The station resolves as `<hostname>.local`.
- `WiFiManager::mdnsStarted()`.

## [0.31.0] - 2026-10-03

### Added

- Generalized `EventLog` (D-0008/§205): Records and persists all event types;
  `system/boot` startup event.
- `GET /api/v1/events` (all events); `/api/v1/alarms` filters alarms.

## [0.30.0] - 2026-10-03

### Added

- `AdcSensor` analog sensor (internal ADC, D-0051/§32-33): Scale/offset.
- Battery voltage measurement (D-0021/§37) with a resistive divider.

## [0.29.0] - 2026-10-03

### Added

- OTA with rollback (D-0049): `POST /api/v1/ota` (multipart/form-data, protected)
  updates the firmware on redundant OTA partitions using `Update`.

## [0.28.0] - 2026-10-03

### Added

- `GET /api/v1/capabilities` (list of platform capabilities, D-0051).
- `GET /api/v1/network` (mode, connection, IP, RSSI).

## [0.27.0] - 2026-10-03

### Added

- `GET /api/v1/sensors` exposes the catalog (`catalog`: id, model, interface,
  healthy) alongside measurements (README §48).

## [0.26.0] - 2026-10-03

### Added

- `Aht20Sensor` driver (temperature and humidity) over I²C (`README.md` §9-10).
- Adafruit AHTx0 dependency.

## [0.25.0] - 2026-10-03

### Added

- Alarm persistence (D-0041/§87): `AlarmLog` stores `Alarm` events in
  LittleFS (JSONL) and reloads them at startup.

## [0.24.0] - 2026-10-03

### Added

- `Bh1750Sensor` driver (luminosity, lux) over I²C (`README.md` §13).

## [0.23.0] - 2026-10-03

### Added

- API authentication (D-0048): `security.api_key` in `schema=1`; write
  operations (`PUT /api/v1/config`, `POST /api/v1/restart`)
  require the `X-API-Key` header when the key is configured.
- `POST /api/v1/restart` endpoint.

## [0.22.0] - 2026-10-03

### Added

- WebSocket at `/ws` (port 81): Broadcasts measurements in real time to
  connected clients (D-0041/§226). WebSockets dependency.

## [0.21.0] - 2026-10-03

### Added

- Web-based configuration (D-0042): `PUT /api/v1/config` applies the
  configuration transactionally (validate → apply → persist → rollback).
- `ConfigManager::applyJson()`.

## [0.20.0] - 2026-10-03

### Added

- MQTT publisher (D-0010/§56): `MqttPublisher` that publishes the Canonical Model
  as JSON to a topic. PubSubClient dependency.

## [0.19.0] - 2026-10-03

### Added

- `AlarmLog`: Bounded alarm log fed from the Event Bus.
- `GET /api/v1/alarms` endpoint (D-0041) to query recent alarms.
- `Event` now owns its strings (String), avoiding dangling pointers.

## [0.18.0] - 2026-10-03

### Added

- Rule and alarm engine (D-0059): `RuleEngine` with `>`, `<`, `>=`, `<=` operators.
- Rules publish `Alarm` events to the Event Bus (D-0045); example subscriber
  that logs alarms to serial.

## [0.17.0] - 2026-10-03

### Added

- Publisher infrastructure (D-0010): `Publisher`, `PublisherManager`.
- `HttpPublisher` (generic webhook, D-0047/§113): JSON POST of the Canonical Model.
- Publishers run after each measurement is stored.

## [0.16.0] - 2026-10-03

### Added

- `Ds18b20Sensor` driver (temperature) over 1-Wire (`README.md` §12).
- OneWire and DallasTemperature dependencies.

## [0.15.0] - 2026-10-03

### Added

- Calibration and range validation (D-0055/§84): `Calibration` + `applyCalibration`.
- `SensorManager::setCalibration()` per channel; out-of-range measurements are
  marked `OUT_OF_RANGE` (D-0056).

## [0.14.0] - 2026-10-03

### Added

- Derived calculations (`README.md` §83): `DerivedEngine` with dew point and
  heat index, calculated from temperature and humidity.

## [0.13.0] - 2026-10-03

### Added

- I²C detection (D-0058): `I2cScanner` with a model catalog by address.
- Detected devices exposed in `/api/v1/diagnostics` (`i2c_devices`).

## [0.12.0] - 2026-10-03

### Added

- `Sht40Sensor` driver (temperature and humidity) over I²C (D-0002/D-0043).
- Adafruit SHT4x dependency.

## [0.11.0] - 2026-10-03

### Added

- `GET /api/v1/history?limit=N` endpoint (`README.md` §110) to query history.
- `HistoryStore::readRecent()` and `parseQuality()` (Quality Flags deserialization).

## [0.10.0] - 2026-10-03

### Added

- Persistent history (D-0046/D-0057): `HistoryStore` JSONL on LittleFS.
- Custom partition table (`partitions.csv`) with a `spiffs` data partition.
- Measurements are saved after each reading; `/api/v1/diagnostics` exposes the
  history entry count.

## [0.9.0] - 2026-10-03

### Added

- Phase 2 — Sensor Engine (first iteration):
  - `Sensor` (driver interface per quantity) and `SensorManager` (registration + reading).
  - `Bme280Sensor` driver (temperature, humidity, pressure) over I²C.
  - `GET /api/v1/sensors` endpoint and real counters in `/api/v1/health`.
- Adafruit BME280 dependencies (+ Unified Sensor, BusIO).

## [0.8.0] - 2026-10-03

### Added

- `Scheduler` (D-0018): Periodic tasks by interval.
- `WiFiManager`: STA connection or emergency Access Point (`README.md` §59-60).
- `HttpServer`: Local REST `/api/v1/status·health·system·config·diagnostics` (D-0041).
- `NetworkConfig.password` and `ConfigManager::toJson()`.

## [0.7.0] - 2026-10-03

### Added

- `include/core/Measurement.hpp`: Canonical Measurement Model (D-0044) with
  Quality Flags (D-0056).
- Typed Event Bus (D-0045): `Event` with `id`, `severity`, `correlation_id`, and
  `target`; `Severity` enum.
- `docs/IMPLEMENTACION.md` §13: Technical specification of D-0041, D-0042, D-0044,
  D-0045, and D-0046.

## [0.6.0] - 2026-10-03

### Added

- Phase 1 core:
  - `ConfigManager` (schema=1, transactional NVS with rollback).
  - Storage API + `NvsStore` backend (Preferences).
  - `CapabilityManager` + `Capability` enumeration.
  - `Task` (task abstraction over FreeRTOS, `AUTO` affinity).
- `ArduinoJson@6` dependency for configuration serialization.

## [0.5.0] - 2026-10-03

### Changed

- `docs/DUDAS-Y-DECISIONES.md`: The 20 questions (Q-0001…Q-0020) resolved and
  converted into decisions D-0041…D-0060. Section 5 is now
  "Resolution of open questions".
- Complete architectural contract: 60 closed decisions (D-0001…D-0060).

## [0.4.0] - 2026-10-03

### Added

- Implementation decisions D-0041…D-0045 that resolve the first questions:
  - D-0041: Minimum Phase 1 REST endpoints (`/api/v1/*`).
  - D-0042: Configuration JSON Schema `schema=1`.
  - D-0043: Canonical Measurement Model.
  - D-0044: Event Bus structure.
  - D-0045: Local storage schema (Storage API).

## [0.3.0] - 2026-10-03

### Changed

- `docs/DUDAS-Y-DECISIONES.md` turned into an architectural contract: 40 decisions
  (D-0001…D-0040) and 20 questions (Q-0001…Q-0020).
- `docs/IMPLEMENTACION.md` incorporates profile-based compatibility
  (Capability / Resource / Runtime Manager + HAL) and the Storage API.
- D-0003 correction: Storage and protocols as Core abstractions.

## [0.2.0] - 2026-10-03

### Added

- Planning and architecture documentation:
  - `docs/IMPLEMENTACION.md` (architecture and implementation).
  - `docs/MEJORAS.md` (phase-based roadmap).
  - `docs/DUDAS-Y-DECISIONES.md` (architecture decisions).
- Modular firmware core (start of Phase 1):
  - `include/core/Module.hpp` (module contract and lifecycle).
  - `include/core/ModuleRegistry.hpp` (module registry).
  - `include/core/EventBus.hpp` (internal event bus).
  - `include/core/SemaCore.hpp` (Core orchestrator).
- `src/main.cpp` reduced to starting the Core.

## [0.1.0] - 2026-10-03

### Added

- Initial bootstrapping of the **SEMA** project (Autonomous Weather Station System).
- Base firmware structure with PlatformIO (`esp32doit-devkit-v1`, Arduino framework).
- Firmware version constants in `include/core/Version.hpp`.
- Project startup conventions:
  - `docs/REGLAS-DE-TRABAJO.md`
  - `docs/ESTANDAR-DOCUMENTACION.md`
  - `docs/VERSIONADO.md`
  - `DESIGN-SYSTEM.md`
  - `SECURITY.md`

[1.117.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.117.0
[1.116.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.116.0
[1.115.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.115.0
[1.114.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.114.0
[1.113.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.113.0
[1.112.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.112.0
[1.111.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.111.0
[1.110.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.110.0
[1.109.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.109.0
[1.108.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.108.0
[1.107.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.107.0
[1.106.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.106.0
[1.105.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.105.0
[1.104.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.104.0
[1.103.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.103.0
[1.102.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.102.0
[1.101.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.101.0
[1.100.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.100.0
[1.99.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.99.0
[1.98.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.98.0
[1.97.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.97.0
[1.96.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.96.0
[1.95.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.95.0
[1.94.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.94.0
[1.93.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.93.0
[1.92.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.92.0
[1.91.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.91.0
[1.90.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.90.0
[1.89.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.89.0
[1.88.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.88.0
[1.87.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.87.0
[1.86.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.86.0
[1.85.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.85.0
[1.84.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.84.0
[1.83.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.83.0
[1.82.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.82.0
[1.81.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.81.0
[1.80.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.80.0
[1.79.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.79.0
[1.78.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.78.0
[1.77.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.77.0
[1.76.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.76.0
[1.75.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.75.0
[1.74.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.74.0
[1.73.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.73.0
[1.72.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.72.0
[1.71.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.71.0
[1.70.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.70.0
[1.69.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.69.0
[1.68.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.68.0
[1.67.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.67.0
[1.66.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.66.0
[1.65.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.65.0
[1.64.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.64.0
[1.63.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.63.0
[1.62.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.62.0
[1.61.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.61.0
[1.60.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.60.0
[1.59.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.59.0
[1.58.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.58.0
[1.57.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.57.0
[1.56.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.56.0
[1.55.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.55.0
[1.54.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.54.0
[1.53.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.53.0
[1.52.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.52.0
[1.51.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.51.0
[1.50.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.50.0
[1.49.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.49.0
[1.48.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.48.0
[1.47.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.47.0
[1.46.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.46.0
[1.45.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.45.0
[1.44.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.44.0
[1.43.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.43.0
[1.42.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.42.0
[1.41.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.41.0
[1.40.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.40.0
[1.39.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.39.0
[1.38.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.38.0
[1.37.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.37.0
[1.36.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.36.0
[1.35.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.35.0
[1.34.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.34.0
[1.33.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.33.0
[1.32.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.32.0
[1.31.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.31.0
[1.30.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.30.0
[1.29.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.29.0
[1.28.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.28.0
[1.27.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.27.0
[1.26.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.26.0
[1.25.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.25.0
[1.24.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.24.0
[1.23.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.23.0
[1.22.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.22.0
[1.21.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.21.0
[1.20.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.20.0
[1.19.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.19.0
[1.18.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.18.0
[1.17.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.17.0
[1.16.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.16.0
[1.15.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.15.0
[1.14.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.14.0
[1.13.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.13.0
[1.12.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.12.0
[1.11.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.11.0
[1.10.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.10.0
[1.9.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.9.0
[1.8.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.8.0
[1.7.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.7.0
[1.6.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.6.0
[1.5.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.5.0
[1.4.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.4.0
[1.3.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.3.0
[1.2.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.2.0
[1.1.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.1.0
[1.0.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.0.0
[0.56.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.56.0
[0.55.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.55.0
[0.54.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.54.0
[0.53.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.53.0
[0.52.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.52.0
[0.51.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.51.0
[0.50.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.50.0
[0.49.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.49.0
[0.48.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.48.0
[0.47.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.47.0
[0.46.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.46.0
[0.45.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.45.0
[0.44.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.44.0
[0.43.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.43.0
[0.42.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.42.0
[0.41.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.41.0
[0.40.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.40.0
[0.39.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.39.0
[0.38.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.38.0
[0.37.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.37.0
[0.36.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.36.0
[0.35.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.35.0
[0.34.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.34.0
[0.33.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.33.0
[0.32.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.32.0
[0.31.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.31.0
[0.30.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.30.0
[0.29.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.29.0
[0.28.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.28.0
[0.27.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.27.0
[0.26.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.26.0
[0.25.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.25.0
[0.24.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.24.0
[0.23.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.23.0
[0.22.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.22.0
[0.21.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.21.0
[0.20.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.20.0
[0.19.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.19.0
[0.18.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.18.0
[0.17.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.17.0
[0.16.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.16.0
[0.15.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.15.0
[0.14.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.14.0
[0.13.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.13.0
[0.12.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.12.0
[0.11.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.11.0
[0.10.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.10.0
[0.9.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.9.0
[0.8.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.8.0
[0.7.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.7.0
[0.6.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.6.0
[0.5.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.5.0
[0.4.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.4.0
[0.3.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.3.0
[0.2.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.2.0
[0.1.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.1.0
