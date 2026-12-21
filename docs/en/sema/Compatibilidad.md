---
tags:
  - sema
  - compatibility
  - hardware
---

# Compatibility

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Matrix of configurations and capabilities present in the code. A row indicates software
support, not electrical hardware validation.

## 1. Active environments

| Environment | SoC / flash | Web | Ethernet | Pins |
|---|---|---|---|---|
| `esp32doit-devkit-v1` | ESP32 / 4 MB | Yes | LAN8720A | Modular |
| `esp32-s3-devkitc-1` | ESP32-S3 / 8 MB | Yes | W5500 | Modular |
| `esp32-c6-devkitc-1` | ESP32-C6 / 8 MB | Yes | Off in current profile | Modular |
| `esp32-c3-devkitm-1` | ESP32-C3 / 4 MB | **No** | Off | Modular, ESP-NOW |
| `esp32-s2-saola-1` | ESP32-S2 / 4 MB | **No** | Off | Modular, ESP-NOW |
| `esp32-wroom-32u` | ESP32 / 16 MB | Yes | Per profile | File |
| `demo` | ESP32 / 4 MB | Yes | Inherits WROOM | Synthetic data |
| `esp32-wroom-w5500` | ESP32 / 4 MB | Yes | W5500 | Modular |
| `esp32-wroom-32u-32mb` | ESP32 / 32 MB | Yes | Inherits 32U | File |
| `esp32-wroom-pcb-w5500` | ESP32 / 4 MB | Yes | W5500 | Fixed PCB |

P4 is disabled. H2/C5/C61 have no active environment. Compatibility is not added
by SoC name alone without board, profile, and build.

## 2. Interfaces and sensors

| Interface | Implementation |
|---|---|
| I²C | BME280/BMP280, SHT31/SHT40, AHT, BH1750, VEML6075, SCD30, SGP30, CCS811, HDC1080, AS3935, ADS1115 per flags |
| 1-Wire | DS18B20, including ROM address when driver supports it |
| Internal ADC | Generic ADC, CO, SOLAR, S12SD; scale, offset, and samples |
| PCNT | Rain/wind pulses per SoC; disabled on C3 due to missing peripheral |
| UART | PMS5003 and configured buses/expanders |
| SPI | Ethernet W5500, SD, LoRa, RTC, ADC, and expanders per profile |

`SemaSensorFactory` validates catalog and groups. Effective application of `address`,
`bus`, `uart`, and `uart_port` depends on the driver; not all configuration tags
change hardware by themselves.

## 3. Expanders and Base managers

| Device | Software |
|---|---|
| MCP23017 / MCP23S17 | GPIO I²C/SPI; MCP23S17 includes IRQ/multi-chip |
| 74HC595 / 74HC165 | Shift registers; 74HC165 supports cascade |
| ADS1115 | ADC I²C |
| MCP3008 / MCP3208 | ADC SPI |
| PCA9685 / PCF8574/8575 | PWM/GPIO I²C |
| SC16IS752 / MAX14830 | UART over I²C/SPI |
| SC18IS602B | I²C→SPI bridge |
| TCA9548A | I²C mux |
| DS3231/DS3234/PCF2129/DS1305/DS1302 | RTC |

All are gated by `SEMA_USE_*` flags translated to `BASE_*`; does not imply all are
active in every environment.

## 4. Communications

- Wi-Fi STA/AP and mDNS.
- Ethernet LAN8720A or W5500 with exactly one active selector.
- RS485/Modbus RTU, Modbus TCP, CAN/TWAI, and BACnet/IP per flags.
- LoRa SX1262 and Zigbee ZNP per drivers/profiles.
- ESP-NOW master/slave; C3/S2 without web/Ethernet.

The multi-station Central Server is external. Physical buses and transceivers
require on-board validation.

## 5. Flash, partitions, and history

| Size | CSV | Environments |
|---:|---|---|
| 4 MB | `partitions_4mb.csv` | WROOM, C3, S2, W5500, PCB, demo |
| 8 MB | `partitions_8mb.csv` | S3, C6 |
| 16 MB | `partitions_16mb.csv` | WROOM-32U |
| 32 MB | `partitions_32mb.csv` | WROOM-32U-32MB |

All active tables preserve NVS, `otadata`, app A/B, and LittleFS data. History
can use the internal partition (`littlefs`/`flash`) or microSD (`sd`). **SD is not
mandatory** to retain history.

## 6. Web and clients

The server and assets are embedded. Dashboard, REST, and WebSocket exist in builds
with web. C3/S2 intentionally omit them. The browser must support modern JavaScript;
mDNS depends on the local network.

The API provides RBAC and OTA with optional SHA-256/ECDSA, but local transport is
HTTP without native TLS.

## 7. Firmware and dependency

| Component | Version |
|---|---|
| SEMA | 1.117.0 |
| ESP32-Base | 0.14.1 |
| Hardware | `rev0` |
| Config schema / protocol | 1 / 1 |

Base is consumed by tag. The consumer owns identity, version, and `config_master.h`.

## 8. Compatibility limits

- Two devices with the same I²C address require selection/mux or compatible
  configuration; the factory detects known groups, not every possible installation.
- Strapping pins, ADC2 with Wi-Fi, and shared buses depend on the design.
- A compatible driver does not prove accuracy, power, or wiring.
- A binary must match board, flash, and partitions.
- The list of ten environments is not a claim of ten successful builds until the
  matrix result is observed.

## See also

- [Build and flash](Compilacion-y-flasheo.md) · [Pin guide](Guia-de-pines.md)
- [Hardware and connections](Hardware-y-Conexiones.md) · [Pins by board](PINES-POR-BOARD.md)
- [ESP32-Base: hardware](../esp32-base/Hardware-y-pines.md)
