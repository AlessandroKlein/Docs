---
tags:
  - sema
  - adr
  - hardware
---

# 0002. Compatibility by board/chip profiles and HAL, not `#ifdef`

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decisions:** D-0015, D-0016, D-0017, D-0038, D-0050, D-0051

## Context

The ESP32 family has variants with different capabilities (native Ethernet or not,
PSRAM or not, PCNT or not, 802.15.4 on C6, one or two cores). Solving this with
`#ifdef` scattered throughout the code produces unreadable firmware and multiplies
test paths. The specification explicitly asks **not** to do this
(`docs/DUDAS-Y-DECISIONES.md` §2).

## Decision

SEMA code **asks for capabilities** instead of asking for model, behind a HAL and
board/chip profiles:

```text
¿Tengo ADC? ¿PCNT? ¿PSRAM? ¿2 cores? ¿GPIO RTC? ¿Wi-Fi? ¿802.15.4? ¿CAN/TWAI?
```

- **D-0015 / D-0050** — each board/chip has a profile that declares its capabilities;
  the first official matrix covers ESP32-WROOM-32E/32UE, ESP32-S3, ESP32-C6, ESP32-C5,
  and ESP32-P4.
- **D-0016** — **Capability Manager**: single point of query
  (`device.sensors.read`, `device.can`, `device.psram`, …).
- **D-0017** — **Resource Manager**: allocates and validates resources (GPIO, peripherals,
  ADC channels, buses) detecting conflicts **before** applying them.
- **D-0038 / D-0051** — the same code runs on single-core and multicore; PCNT is an
  explicit capability (useful for rain gauge and anemometer).

## Consequences

- ✅ `Capability` (`include/core/Capability.hpp`) declares 16 capabilities + `Count`:
  `wifi`, `bluetooth`, `ethernet`, `adc`, `dac`, `pcnt`, `ledc_pwm`, `i2c`, `spi`,
  `uart`, `can`, `psram`, `rtc_gpio`, `deep_sleep`, `dual_core`, `ieee802154`.
- ✅ `GET /api/v1/capabilities` returns active capabilities
  (`src/core/web/HttpServer.cpp` §1988-2001).
- ✅ Board identity is compile-time: `SEMA_BOARD_ID`, `SEMA_FLASH_MB`,
  `SEMA_NATIVE_ETH` in `include/hw/HwProfile.hpp`, plus features
  `SEMA_USE_ETHERNET/LORA/MODBUS/CAN/ZIGBEE` and `SEMA_PINS_FROM_FILE`
  (`platformio.ini`).
- ⚠️ **Pending**: `CapabilityManager` is a singleton with manual `set()`; the base
  profile (classic ESP32) is hand-written in `SemaCore::setup()` §65-78
  (`src/core/SemaCore.cpp`) and is **not** loaded from a Board/Chip Profile. `Ethernet`,
  `Psram` and `Ieee802154` exist in the enum but the base profile does not declare them.
- ⚠️ **Pending**: no `ResourceManager` class exists yet; conflicts are handled in the
  pin web UI and published as `reserved_pins` in `GET /api/v1/system` (SPI SCK/MISO/MOSI
  and, with RMII Ethernet enabled, the 10 RMII pins).

## See also

- [Decisions](../Decisiones.md) · [Version Compatibility](../Compatibilidad-de-versiones.md) ·
  [Pin Guide](../Guia-de-pines.md) · [Hardware and Connections](../Hardware-y-Conexiones.md)
