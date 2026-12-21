---
tags:
  - esp32-base
  - general
---

# ESP32-Base

> **Type:** Library | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

Reusable library for ESP32 firmware with PlatformIO and Arduino. It separates generic
infrastructure from each consumer's domain.

## What It Includes

- `base::SemaCore`, Scheduler, ModuleRegistry, and EventBus.
- Transactional JSON configuration, migration, and persistence.
- Wi-Fi, LAN8720A/W5500 Ethernet, local web, REST, WebSocket, and OTA.
- NVS, LittleFS/Flash/SD history, events, rules, and calibration.
- HTTP/MQTT publishers and domain-specific publishers.
- GPIO, shift registers, RTC, SPI ADC, and I²C/SPI/UART expanders.
- Modbus RTU/TCP, CAN, LoRa, Zigbee, BACnet/IP, and ESP-NOW according to flags.

## What It Does Not Include

- Weather sensors or business rules for a specific project.
- A board, a `platformio.ini`, or firmware ready to flash.
- The concrete `HwProfile.hpp`, `Version.hpp`, and `config_master.h` headers: the consumer
  provides them.

## Consumption

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Version `0.14.1` is declared in `library.json`. `BASE_FW_VERSION` is the consumer firmware
version, not the library number.

## Minimum Contract

```text
consumidor/include/hw/HwProfile.hpp
consumidor/include/core/Version.hpp
consumidor/include/config_master.h
```

`library.json` adds `-I$PROJECT_DIR/include` so Base can find those files.
`include/base/board_config.h` applies neutral defaults only when a macro does not exist.

## Documentation

| Topic | Page |
|---|---|
| Getting started | [Getting Started](Guia-de-inicio.md) |
| Layers and runtime | [Architecture](Arquitectura.md) |
| Public signatures | [API and Modules](API-y-modulos.md) |
| Versions | [Compatibility](Compatibilidad-de-versiones.md) |
| Pins and flags | [Hardware and Pins](Hardware-y-pines.md) |
| RTC | [RTC](RTC.md) |
| MCP3008/MCP3208 | [SPI ADC](ADC-SPI.md) |
| MCP23S17/74HC165 | [GPIO Expansion](Expansion-GPIO.md) |
| LAN8720A/W5500 | [Ethernet](Ethernet.md) |
| Integration | [Consumers](Integracion-consumidores.md) |

Real example: [SEMA 1.117.0](../sema/Home.md) registers its domain with
`sema::registerDomainHooks()` and consumes Base 0.14.1.
