---
tags:
  - esp32-base
  - ethernet
---

# Ethernet

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

ESP32-Base owns `src/core/EthernetManager.cpp`. Consumers must not maintain a second copy
with another prefix.

## PHY Selection

| PHY | Connection | Derived `BASE_NATIVE_ETH` |
|---|---|---:|
| LAN8720A | RMII with the SoC Ethernet MAC | 1 |
| W5500 | SPI through the ESP-IDF driver | 0 |

```cpp
#define BASE_USE_ETHERNET 1
#define BASE_ETH_PHY_LAN8720A 0
#define BASE_ETH_PHY_W5500 1
```

The selectors are numeric. If both are missing, Base selects LAN8720A. If only W5500=1 is
defined, LAN8720A receives 0. Without explicit `BASE_NATIVE_ETH`, exactly one must be active
or `#error "Select exactly one Ethernet PHY"` occurs.

## `EthernetConfig`

```cpp
bool enabled = false;
// LAN8720A
uint8_t mdcPin = 23;
uint8_t mdioPin = 18;
uint8_t phyAddr = 1;
int powerPin = -1;
// W5500
uint8_t csPin = 5;
int rstPin = -1;
int irqPin = 4;
uint8_t sckPin = 18;
uint8_t misoPin = 19;
uint8_t mosiPin = 21;
```

`powerPin=-1` omits power control; `rstPin=-1` omits reset. `irqPin` can be configured for
the mode supported by the profile. Defaults do not replace the actual PCB.

## API

```cpp
void apply(const EthernetConfig& cfg);
void loop();
bool enabled() const;
bool connected() const;
String localIP() const;
const EthernetConfig& config() const;
```

`SemaCore::applyEthernet()` and `ethernet()` are available with `BASE_USE_ETHERNET=1`.
The implementation calls `ETH.begin()` with the selected LAN8720 or W5500 variant.

## Compile-Time Pins

For W5500, you can define `BASE_ETH_SPI_HOST`, `BASE_ETH_SPI_SCK`,
`BASE_ETH_SPI_MISO`, `BASE_ETH_SPI_MOSI`, `BASE_CS_ETHERNET_W5500`,
`BASE_PIN_ETH_W5500_RST`, and `BASE_PIN_ETH_W5500_IRQ`.

For LAN8720A, the profile uses the available `BASE_PIN_ETH_*` RMII macros in
`board_config.h`. Do not mix legacy `SEMA_ETH_*` flags inside Base: the consumer translates
them in its `HwProfile.hpp`.

## Validation

1. Compile one profile per PHY and check that there is no double selection.
2. Check CS/IRQ/RST and the shared bus in the schematic.
3. Verify link, IP, and gateway with hardware.
4. Test coexistence with SD/LoRa when they share SPI.
5. Keep strapping restrictions documented; do not change confirmed pins to make a table
   look simpler.

See [Hardware and Pins](Hardware-y-pines.md) and
[SEMA: connectivity](../sema/Conectividad-y-red.md).
