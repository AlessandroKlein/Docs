---
tags:
  - sema
  - glossary
---

# Glossary

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

All terms appearing in the SEMA documentation, in plain language. Those describing something **not implemented** in v1.117.0 are marked with ⚠️ and indicate what exists today.

## 1. Project and architecture

| Term | Meaning |
|---------|-------------|
| **SEMA** | Autonomous Weather Station System: modular platform on ESP32 configured from the browser without recompiling. |
| **Core** | Software nucleus that orchestrates everything (`SemaCore`): storage, configuration, sensors, network, web, scheduler, modules, and events. Does not depend on optional modules. |
| **Module** | Functional unit with its own lifecycle (`Module` in `include/core/Module.hpp`). `SensorModule` and `PublishersModule` use `ModuleRegistry`; dynamic binary loading is out of scope. |
| **Module lifecycle** | `AVAILABLE → INSTALLED → CONFIGURED → ENABLED → RUNNING`, with `DISABLED`, `UNINSTALLED` and the errors `INSTALL_ERROR`, `CONFIG_ERROR`, `RUNTIME_ERROR`, `UPDATE_ERROR`. |
| **Capability** | Function that the platform declares having (ADC, PCNT, Wi-Fi, CAN, PSRAM, dual core…). Code queries capabilities instead of querying chip model. |
| **Capability Manager** | Single point of capability query (`CapabilityManager::has()`). |
| **Resource Manager** | Component that allocates and validates resources (GPIO, peripherals, buses) detecting conflicts. ⚠️ Specified; does not exist as a class in v1.117.0. |
| **Runtime Manager** | Component that manages tasks and affinity on FreeRTOS. ⚠️ The abstraction `runtime/Task.hpp` exists, not a manager. |
| **HAL** | *Hardware Abstraction Layer*: layer that isolates the rest of the code from concrete hardware; relies on the board/chip profile. |
| **Board / Chip Profile** | Profile declaring what a specific board or chip can do (pins, features, capabilities). In code: `include/hw/HwProfile.hpp` and `include/core/BoardProfile.hpp`. |
| **Resource / Capability Matrix** | Table crossing each board/chip with the capabilities it offers (GPIO, ADC, PCNT, PWM, UART, I²C, SPI, TWAI, Wi-Fi, Bluetooth, 802.15.4, PSRAM, RTC GPIO, deep sleep, flash). |
| **Offline-first** | Design principle: the station operates fully without Internet or server; the cloud is complementary. |
| **Publishers / publisher** | Module that sends each measurement to an external service (HTTP webhook, MQTT). Runs after storage and cannot block acquisition. |
| **Store & Forward** | Queue data locally and resend it upon reconnection. Base has an asynchronous in-memory queue; persistence and uniform resend after outages remain pending. |
| **Central Server** | External multi-station component that aggregates several SEMA. ❌ Outside SEMA scope: only shares `security.server_key` and `SEMA_PROTOCOL_VERSION`. |
| **Schema version** | Version of the configuration JSON format. Today `SEMA_CONFIG_SCHEMA_VERSION = 1`. |
| **Protocol version** | Version of the dialogue protocol with the Central Server. Today `SEMA_PROTOCOL_VERSION = 1`. |
| **Expert Mode** | Mode that enables advanced configuration (task profiles, priorities). ⚠️ No runtime options are exposed yet. |
| **Safe Mode** | Recovery mode (AP + basic web) when configuration is invalid or boot fails. ⚠️ Specified; not implemented as a boot mode. |
| **Hot reload** | Re-apply configuration **without restarting**: sensors, rules, calibration, GPIO, publishers, and buses. |
| **ADR** | *Architecture Decision Record*: record of a decision with context, decision, and consequences. See [Decisions](Decisiones.md). |
| **SemVer** | Versioning `MAJOR.MINOR.PATCH` (`1.117.0`). Git tags and releases use lowercase `v` prefix (`v1.117.0`); firmware constant goes without `v`. |
| **DoD** | *Definition of Done*: list of requirements a version must meet to be considered complete. |
| **Demo (mode)** | Build `-D SEMA_DEMO=1` that generates fictitious values and a simulated catalog to test the web without connected sensors. |

## 2. Electronics, buses, and peripherals

| Term | Meaning |
|---------|-------------|
| **GPIO** | General-purpose digital pin: input or output, configurable via the web (`gpio[]`). |
| **ADC** | *Analog to Digital Converter*: converts a voltage into a number. The ESP32 has a 12-bit ADC (0…4095) and SEMA uses it for battery, CO, and solar radiation. |
| **DAC** | *Digital to Analog Converter*: analog output. The classic ESP32 has 2 channels; SEMA declares the capability but does not use it. |
| **PWM / LEDC** | Pulse-width modulation; the ESP32's LEDC peripheral generates it in hardware. ⚠️ SEMA declares the capability; no configurable PWM outputs exist yet. |
| **I²C** | Two-wire serial bus (SDA/SCL) with 7-bit addresses. In SEMA, SDA/SCL are configurable and default to GPIO 21/22. |
| **SPI** | 4-wire serial bus (SCK/MISO/MOSI/CS) for W5500, LoRa, microSD and expanders. On WROOM the default pins are SCK 14, MISO 12, MOSI 15. |
| **UART** | Asynchronous serial port (RX/TX). SEMA uses it for PMS5003 (Serial2, 9600 8N1), Modbus RTU, and Zigbee. |
| **1-Wire** | Single-wire bus for DS18B20; requires 4.7 kΩ pull-up resistor and supports multiple sensors on the same cable. |
| **PCNT** | *Pulse Counter*: hardware pulse-counting peripheral, used for rain gauge and anemometer. SEMA configures it with the ESP-IDF legacy `pcnt_*` API, rising edge, limit 32767. |
| **RS485** | Industrial differential bus, robust over distance and noise; in SEMA it carries Modbus RTU. |
| **Modbus RTU** | Industrial master/slave protocol over RS485. SEMA acts as **master** to one slave (up to 4 registers per read, default 9600 baud, slave 1). |
| **CAN / TWAI** | *Two-Wire Automotive Interface*: ESP32's CAN 2.0 controller. SEMA supports 125 000, 250 000, 500 000, and 1 000 000 bps (default 500 000). |
| **RMII** | *Reduced Media Independent Interface*: 50 MHz interface between the ESP32's internal Ethernet MAC and the external PHY. Its pins are fixed and not reassignable. |
| **PHY** | Chip that adapts the Ethernet signal to the physical medium. With classic ESP32, **LAN8720A** is used via RMII; on boards without native MAC, **W5500** via SPI. |
| **MCP23017** | 16-GPIO expander via I²C. SEMA uses it from `GpioManager` when a pin declares `expander_addr`. |
| **MCP23S17** | 16-GPIO expander via SPI (A0-A7/B0-B7), with Base driver, IRQ, and multi-chip selection per flags. |
| **74HC595** | Output shift register (8 bits, SPI-daisy-chainable). Requires one LATCH pin (RCLK) per chip. |
| **74HC165** | Input shift register (8 bits, SPI-daisy-chainable). Requires one LATCH pin (SH/LD) per chip. |
| **ADS1115** | External 16-bit, 4-channel ADC over I²C (address 0x48), for signals the internal ADC cannot resolve. |
| **MAX14830** | SPI-to-4 UART expander (ports U0-U3), with manager in ESP32-Base when its flag is enabled. |
| **SC18IS602B** | I²C→SPI bridge with manager in ESP32-Base when its flag is enabled. |
| **Pull-up** | Pull-up resistor that pulls a line high when no one is driving it (for example 4.7 kΩ in I²C and 1-Wire). |
| **Resistive divider** | Two resistors that reduce a voltage to measure it (for example 11:1 to read a 12 V battery with the 3.3 V ADC). |
| **RTC GPIO** | Pin that remains functional during deep sleep and can wake the chip. Required for rain wake-up. |
| **Reserved pin** | Pin occupied by hardware (SPI, Ethernet RMII), not available for sensors or outputs. |
| **Tipping-bucket rain gauge** | Rain sensor that closes a contact on each bucket tip; each pulse equals a fixed amount of mm. |
| **Anemometer** | Wind speed sensor; typically outputs pulses proportional to speed. |
| **Wind vane** | Wind direction sensor; the WH-SP-WD model is read as a variable resistance that SEMA converts to an angle using a table of 8 resistances. |
| **Pyranometer** | Global solar radiation sensor. In SEMA it is implemented with the `SOLAR` driver over ADC (W/m²). |
| **Weather shelter** | Ventilated, shaded enclosure housing temperature and humidity sensors, so they measure air, not sun. |

## 3. Software, data, and storage

| Term | Meaning |
|---------|-------------|
| **Firmware** | Program running on the ESP32. Current version: **1.117.0** (`include/core/Version.hpp`). |
| **Driver (sensor)** | Class that knows how to communicate with a specific model and returns `Measurement`; implements `Sensor` (`id()`, `model()`, `interface()`, `begin()`, `measure()`, `healthy()`). |
| **SensorManager** | Registers sensors, initializes them, reads all, and applies per-channel calibration. |
| **SensorFactory** | Creates a driver from the configuration's `model` field. If the model is unknown, returns `nullptr`. |
| **Canonical Measurement** | `Measurement`: unique representation of a reading (station, sensor, channel, magnitude, value, unit, quality, sequence, timestamp) shared by acquisition, storage, API, and publishers. |
| **Channel (`channel_id`)** | Name of the magnitude provided by a sensor (`temperature`, `humidity`, `pm25`, `rain`…). A sensor can provide multiple channels. |
| **Magnitude (`measurement`)** | What is measured, with canonical name (`temperature`, `pressure`, `light`, `co2`, `wind_speed`…). |
| **Quality (quality flag)** | Validity status of a measurement. Values: `VALID`, `INVALID`, `STALE`, `TIMEOUT`, `OUT_OF_RANGE`, `CALIBRATION_ERROR`, `COMMUNICATION_ERROR`, `SENSOR_DISCONNECTED` (and `UNKNOWN` for an unrecognized value when deserializing). |
| **Sequence (`sequence`)** | Number that increases with each measurement from a sensor; allows detecting gaps and ordering. |
| **Timestamp** | Time mark. Measurements use epoch in seconds; events use `millis()` (milliseconds since startup). |
| **Epoch** | Seconds elapsed since 1/1/1970. It is the `timestamp` format in the API. |
| **NTP** | Network time synchronization protocol. If not synchronized, `nowEpoch()` returns uptime (`millis()/1000`) to avoid returning 0. |
| **IANA Time Zone** | Zone name (`America/Argentina/Buenos_Aires`); `SemaCore` translates it to a POSIX string for the clock. |
| **Derived Magnitude / Derived** | Value calculated from other measurements, without its own sensor. In SEMA: `dew_point`, `heat_index`, `vapor_pressure`, `absolute_humidity`, `vpd`, `wind_chill`, `qnh`, `barometric_altitude`, `aqi`, `rain_rate`, `rain_accumulated`, `wind_direction`. |
| **Dew point (`dew_point`)** | Temperature at which air saturates and begins to condense. |
| **Heat index (`heat_index`)** | Apparent temperature due to heat and humidity (Rothfusz regression). |
| **Wind chill (`wind_chill`)** | Perceived temperature due to wind effect. |
| **VPD** | *Vapor Pressure Deficit*: vapor pressure deficit (kPa), indicator of air evaporative demand. |
| **QNH** | Atmospheric pressure reduced to sea level, calculated with configured altitude. |
| **Barometric altitude** | Altitude estimated from pressure. |
| **AQI** | *Air Quality Index*: air quality index derived from PM2.5 using EPA breakpoints. |
| **Hysteresis** | Control technique with two thresholds (turn on below one, turn off above the other) to avoid oscillation. ⚠️ SEMA only evaluates simple thresholds; no hysteresis. |
| **PID** | Proportional-Integral-Derivative control. ⚠️ Not implemented in SEMA (see [PID Control](Control-PID.md)). |
| **Rule (`rules[]`)** | Configurable condition on a channel: `gt`, `lt`, `ge`, or `le` against a threshold. |
| **Alarm** | Event of type `Alarm` published by the rules engine when a condition is met. Stored in the `EventLog`. |
| **Event** | Typed notification from the Event Bus: `sensor`, `rain`, `lightning`, `battery`, `network`, `alarm`, `system`, `wake`, `sleep`. |
| **Severity** | Event level: `DEBUG`, `INFO`, `NOTICE`, `WARNING`, `ERROR`, `CRITICAL`. |
| **Event Bus** | Internal bus that decouples the detector of a fact from the reactor. Synchronous: the handler runs on the publishing thread. |
| **EventLog** | Persistent event log in LittleFS (`/events.jsonl`), with a 100-entry RAM buffer and rotation upon exceeding 200 lines. |
| **HistoryStore** | JSONL history (`/history.jsonl` + `.agg`) in LittleFS/Flash/microSD per `storage.backend`, with rotation, aggregation, and pruning. |
| **JSONL** | Format of one JSON line per record, used for history and events. |
| **Rotation** | When the file grows too large, the recent portion is kept and the old portion is discarded (history: half; events: the last 100 lines). |
| **Retention** | How long data is kept. `storage.retention_days`, default 30. |
| **Aggregation** | Downsampling old data: hourly averages are stored in the `.agg` file instead of being discarded. |
| **NVS** | *Non-Volatile Storage*: ESP-IDF key-value memory. SEMA stores the `boots` counter there (namespace `sema`). |
| **LittleFS** | File system on the flash `spiffs` partition; SEMA uses it for config (`/config.json`) and events. |
| **microSD** | Optional SPI card for the `sd` backend; LittleFS/Flash enable internal history without a card. |
| **SPIFFS** | Predecessor file system to LittleFS; the partition retains that name in `partitions_*.csv` even though LittleFS is mounted. |
| **Gridstack** | Web library for draggable cards used by the dashboard up to v1.113.0; removed in v1.114.0 (clean dashboard, no editable board). |
| **mDNS** | `<hostname>.local` name resolution without a DNS server. Default `http://sema-001.local/`. |
| **WebSocket** | Persistent bidirectional channel. SEMA broadcasts measurements on port **81**. |
| **OTA** | *Over-The-Air*: firmware update over the network, without a cable. |
| **A/B Partitions** | Two application partitions (`app0`, `app1`) plus `otadata`, allowing updates without losing the working version. |
| **SHA-256** | 32-byte (64 hex) cryptographic hash of the binary. Published in `firmware_manifest.json` and OTA can verify it via the `X-SHA256` header. |
| **Manifest (`firmware_manifest.json`)** | File containing the version, hardware, schema, protocol, and binaries with their hashes per board. |
| **Watchdog (TWDT)** | Timer that resets the chip if the program stops "feeding" it. SEMA configures it to 10 s. |
| **Heartbeat** | Periodic liveness signal. `core.heartbeat` beats every 5 s and `sensors.read` every 10 s. |
| **Health Monitor** | Component that calculates health state (`HEALTHY`, `DEGRADED`, `ERROR`) from online sensors, heartbeat, and watched tasks. |
| **Scheduler** | Cooperative scheduler by `millis()` that runs periodic tasks inside `loop()`. |
| **Task** | Execution unit. ⚠️ SEMA defines an abstraction (`runtime/Task.hpp`) but today does **not** create FreeRTOS tasks: everything runs on the `loop()` thread. |
| **Affinity (`AUTO`)** | Allow a task to run on any core (`tskNO_AFFINITY`). This is the SEMA default. |
| **SMP** | *Symmetric Multi-Processing*: use of both ESP32 cores by FreeRTOS. SEMA leverages it if present, without depending on it. |
| **Single-core / multicore** | ESP32 variants with one or two cores; the same code must work on both. |

## 4. Network, security, and publishing

| Term | Meaning |
|---------|-------------|
| **STA** | Wi-Fi client mode: the station connects to a router. |
| **AP** | Access point mode: the station creates its own network (SSID = hostname, no password) for initial configuration. |
| **DHCP** | Automatic IP assignment by the router. This is the default mode (static IP empty). |
| **Static IP** | IP, gateway, netmask, and DNS fixed in configuration; applied only if all four are complete. |
| **Hostname** | Station name on the network (`sema-001` by default); the mDNS name is derived from it. |
| **RSSI** | Received Wi-Fi signal strength, in dBm (closer to 0 is better). |
| **Exponential backoff** | Retry with increasing intervals: SEMA retries Wi-Fi from 2 s up to a maximum of 60 s. |
| **REST** | API style over HTTP with methods (`GET`, `PUT`, `POST`) and JSON responses. |
| **REST API** | SEMA's HTTP interface, versioned at `/api/v1`. `HttpServer::begin()` registers **53 routes**: 11 web pages/actions, 40 API endpoints, and 2 gzip assets. |
| **API Key** | Key sent in the `X-API-Key` header to authenticate operations. |
| **`server_key`** | Key intended for the Central Server to query or configure the station. |
| **`extra_keys`** | Additional named keys in JSON (`{"nombre":"clave"}`), revocable by deleting the entry. |
| **RBAC** | *Role-Based Access Control*: permissions by role (administrator, operator, query). ⚠️ Specified; currently only "authenticated or not" exists. |
| **Web session** | Cookie `sema_auth` with random token, valid 1 h sliding; obtained at `POST /login`. |
| **Rate limiting** | Attempt limit: 5 failed logins block access for 60 s (HTTP 429). |
| **TLS / HTTPS** | Traffic encryption. ⚠️ The SEMA web and API are unencrypted HTTP. |
| **Webhook** | HTTP URL that receives each measurement as JSON (`publishers.webhook_url`). |
| **MQTT** | Publish/subscribe messaging protocol; SEMA publishes to `publishers.mqtt_topic` (default `sema/measurement`). |
| **Broker** | MQTT server the station connects to (`publishers.mqtt_host`/`mqtt_port`). |
| **Topic** | MQTT channel where it publishes. |
| **Update channel** | Update channel (`stable`, `beta`, `development`) that decides which pre-releases an installation accepts. |

## 5. Canonical units

| Unit | Magnitude | Note |
|--------|----------|------|
| `degC` | temperature, dew point, heat index, feels-like temperature | Converted to `degF` if `system.units = "imperial"`. |
| `percent` | relative humidity | 0–100 %. |
| `hPa` | pressure, QNH, vapor pressure | Converted to `inHg` in imperial (÷ 33.8639). |
| `lux` | illuminance (BH1750) | — |
| `W/m2` | solar radiation (driver `SOLAR`) | — |
| `µg/m³` | PM1.0, PM2.5, PM10 (PMS5003) | Unit as reported by the API. |
| `ppm` | CO | — |
| `mm` | accumulated rainfall | Converted to `in` in imperial (÷ 25.4). |
| `mm/h` | rain rate (`rain_rate`) | Converted to `in/h`. |
| `mph` | wind speed and gust in imperial | Metric: `wind_speed` in m/s. |
| `m/s` | wind speed (metric) | — |
| `deg` | wind direction (0–360°, 0 = north) | — |
| `kPa` | VPD | — |
| `g/m3` | absolute humidity | — |
| `index` | AQI (dimensionless) | — |
| `epoch` | clock (seconds since 1970) | Published as pseudo-measurement `clock`. |
| `dBm` | Wi-Fi RSSI | — |
| `V` | battery/ADC voltage | Per channel `scale` and `offset`. |

## 6. Acronyms

| Acronym | Meaning |
|-------|-------------|
| **ADC** | *Analog to Digital Converter* |
| **ADR** | *Architecture Decision Record* |
| **API** | *Application Programming Interface* |
| **AQI** | *Air Quality Index* |
| **CAN** | *Controller Area Network* |
| **DAC** | *Digital to Analog Converter* |
| **DoD** | *Definition of Done* |
| **eCO₂** | estimated equivalent CO₂ (SGP30) |
| **GPIO** | *General Purpose Input/Output* |
| **HAL** | *Hardware Abstraction Layer* |
| **I²C** | *Inter-Integrated Circuit* |
| **JSONL** | *JSON Lines* |
| **mDNS** | *multicast Domain Name System* |
| **MQTT** | *Message Queuing Telemetry Transport* |
| **NTP** | *Network Time Protocol* |
| **NVS** | *Non-Volatile Storage* |
| **OTA** | *Over-The-Air* |
| **PCNT** | *Pulse Counter* |
| **PID** | *Proportional-Integral-Derivative* |
| **PM1 / PM2.5 / PM10** | Particulate matter up to 1, 2.5, and 10 µm |
| **PWM** | *Pulse Width Modulation* |
| **RBAC** | *Role-Based Access Control* |
| **RMII** | *Reduced Media Independent Interface* |
| **RSSI** | *Received Signal Strength Indicator* |
| **RT** | *Real Time* |
| **SMP** | *Symmetric Multi-Processing* |
| **SPI** | *Serial Peripheral Interface* |
| **STA / AP** | *Station* / *Access Point* |
| **TLS** | *Transport Layer Security* |
| **TVOC** | *Total Volatile Organic Compounds* |
| **TWAI** | *Two-Wire Automotive Interface* (ESP32 CAN) |
| **UART** | *Universal Asynchronous Receiver-Transmitter* |
| **UVI** | *UV Index* |
| **VPD** | *Vapor Pressure Deficit* |

## See also

- [Home](Home.md) · [Getting Started Guide](Guia-de-inicio.md) · [Architecture](Arquitectura.md)
- [Enumerations and Types](Enumeraciones-y-tipos.md) · [Configuration Reference](Referencia-configuracion.md) ·
[Troubleshooting](Solucion-de-problemas.md) · [FAQ](FAQ.md)
