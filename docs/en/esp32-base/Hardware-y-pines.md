---
tags:
  - esp32-base
  - hardware
---

# Hardware and Pins

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

## Consumer Contract

Base does not impose a board. The project provides:

| Header | Contents |
|---|---|
| `hw/HwProfile.hpp` | `BASE_BOARD_ID`, flash, features, pins, and PHY |
| `core/Version.hpp` | Firmware/hardware/schema/protocol version |
| `config_master.h` | Project pins, addresses, flags, and validations |

`board_config.h` includes the first two with `__has_include` and applies `#ifndef` defaults.
The `config_master.h` include belongs to the consumer profile, as SEMA does before exporting
its macros to Base.

## Neutral Defaults

- Optional features: `BASE_OFF`.
- `BASE_USE_WEB`: `BASE_ON`.
- Flash: 4 MB if not defined.
- Board: `base-unknown` if not defined.
- Arduino SPI: SCK=18, MISO=19, MOSI=23, CS=5.
- SD CS=4, LoRa CS=10, and W5500 CS=5, unless overridden.

These values are not a universal electrical recommendation: the profile must set those for
the actual hardware.

## Fixed or Configurable Pins

| `BASE_PINS_FROM_FILE` | Meaning |
|---:|---|
| 0 | The consumer allows modular configuration according to its implementation |
| 1 | The profile fixes pins and restricts their editing |

Applying that policy to JSON/UI belongs to the consumer and `ConfigManager`.
A PCB can share CS/bus or use strapping pins; those decisions must remain in its profile and
hardware page, not in global defaults.

## Available Features

| Family | Main Flags |
|---|---|
| Network/buses | `BASE_USE_ETHERNET`, `BASE_USE_MODBUS`, `BASE_USE_CAN`, `BASE_USE_LORA`, `BASE_USE_ZIGBEE` |
| Services | `BASE_USE_WEB`, `BASE_USE_MODBUS_TCP`, `BASE_USE_BACNET`, `BASE_USE_MESH_ESPNOW` |
| Expansion | `BASE_USE_MCP23S17`, `BASE_USE_PCA9685`, `BASE_USE_PCF8574`, `BASE_USE_SHIFT` |
| Ports/mux/ADC | `BASE_USE_SC16IS752`, `BASE_USE_SC18IS602B`, `BASE_USE_MAX14830`, `BASE_USE_TCA9548A`, `BASE_USE_ADS1115` |
| RTC | `BASE_USE_RTC_DS3231`, `BASE_USE_RTC_DS3234`, `BASE_USE_RTC_PCF2129`, `BASE_USE_RTC_DS1305`, `BASE_USE_RTC_DS1302` |
| SPI ADC | `BASE_USE_MCP3008`, `BASE_USE_MCP3208` |
| Extras | `BASE_USE_74HC165_CASCADE`, `BASE_USE_MCP23S17_IRQ` |

Neutral `BASE_USE_SENSOR_*` flags also exist. The consumer factory decides which models it
accepts and how it validates each spec.

## PHY Selection

```cpp
#define BASE_ETH_PHY_LAN8720A 0
#define BASE_ETH_PHY_W5500 1
```

Without selectors, LAN8720A=1 and W5500=0. If only W5500=1 is defined, LAN8720A receives 0.
Without explicit `BASE_NATIVE_ETH`, the sum must be one or the preprocessor emits
`Select exactly one Ethernet PHY`.

## Header Visibility

`library.json` declares:

```json
"build": { "flags": "-I$PROJECT_DIR/include" }
```

This is necessary because library compilation must find the project's `include/`. Do not
copy identity headers into Base to fix an include path.

## References

- [Ethernet](Ethernet.md) · [RTC](RTC.md) · [SPI ADC](ADC-SPI.md)
- [GPIO Expansion](Expansion-GPIO.md) · [Integration](Integracion-consumidores.md)
