# Dual-chip Ethernet and `build_flags` (preprocessor)

> **Type:** Technical Reference | **Date:** 2026-10-06 | **Firmware:** v1.31.0

Reference document to understand how SEMA supports **two Ethernet variants** (depending on the chip) and how **all hardware** is selected via `build_flags` + preprocessor directives (`#if` / `#elif` / `#else` / `#endif`). Designed for future projects and updates.

---

## 1. Dual-chip Ethernet

SEMA has **two Ethernet paths** chosen at compile time based on the ESP32 chip.

| Board (`build_flags`) | Ethernet Chip | Physical Layer | Protocol / Driver |
|-----------------------|---------------|----------------|-------------------|
| `BOARD_ESP32_WROOM` | Native MAC | **LAN8720A** (RMII) | `ETH.h` (Arduino core) |
| `BOARD_ESP32_S3` | No native MAC | **W5500** (SPI) | `esp_eth` (ESP-IDF) + lwIP |

### 1.1 `BOARD_ESP32_WROOM` → LAN8720A (RMII, Native MAC)

Classic ESP32s (`ESP32-WROOM-32`, `WROVER`, `D0WDQ6`, `D0WD`, `S0WD`, `P4`) have an **integrated Ethernet MAC controller**. Only an external **PHY** (LAN8720A) needs to be connected via **RMII** (*Reduced Media Independent Interface*).

- Fixed RMII data pins from MAC: `TXD0=19`, `TXD1=22`, `TX_EN=21`, `RXD0=25`, `RXD1=26`, `CRS_DV=27`.
- Configurable pins: `MDC=23`, `MDIO=18` (MDIO management bus), `PHY_ADDR=1`.
- 50 MHz clock entering via `GPIO0` (`ETH_CLOCK_GPIO0_IN`).
- Driver: `ETH.begin(...)` from Arduino core (integrates with **lwIP**).

### 1.2 `BOARD_ESP32_S3` → W5500 (SPI, No Native MAC)

ESP32s **without Ethernet MAC** (`ESP32-S2/S3`, `C2/C3/C5/C6`, `H2`) use the **W5500** module (WIZnet) over **SPI**. The driver is from **ESP-IDF** (`esp_eth_mac_new_w5500`) and **integrates the W5500 into lwIP** (the same stack as WiFi), so `WebServer` serves over Ethernet without patches.

- SPI bus: `MISO/MOSI/SCK` configured in `HwProfile.hpp`.
- W5500 SPI device: `command_bits=16` (address) + `address_bits=8` (control phase).
- `esp_eth_mac_new_w5500(&w5500, &mac_cfg)` → `esp_eth_driver_install` → `esp_netif_new` + `esp_eth_set_default_handlers` + `esp_netif_attach` → `esp_eth_start` (DHCP).

> **Design note:** the W5500 goes on **SPI3** (dedicated peripheral) and LoRa (RadioLib) uses Arduino `SPI` (SPI2/FSPI). This avoids collisions, because the `esp_eth` driver and Arduino `SPI` are incompatible layers over the same peripheral. Each selects its own **CS**.

### 1.3 Historical Evolution

| Version | State |
|---------|-------|
| v1.24.0 | Ethernet with W5500 via separate stack (`arduino-libraries/Ethernet`): connection/client only, no WebServer. |
| v1.25.0 | W5500 via `esp_eth` (ESP-IDF) **integrated to lwIP**: WebServer serves over Ethernet. |
| v1.26.0 | `HwProfile.hpp` centralizes board + features + pins. |

---

## 2. `build_flags` and Preprocessor Directives

**Hardware is selected at compile time** via macros defined with `-D` in `platformio.ini` (`build_flags`), and code uses `#if defined(...)` / `#elif` / `#else` / `#endif`.

### 2.1 How It's Defined (platformio.ini)

```ini
[env:esp32doit-devkit-v1]
build_flags =
    -D BOARD_ESP32_WROOM        ; variante de silicio
    -D SEMA_USE_ETHERNET=1      ; feature (1 = compilar)
    -D SEMA_USE_LORA=1
    -D SEMA_MODBUS_ISOLATED=1   ; TD501D485H (0 = SN65HVD75DR)
    -D SEMA_PINS_FROM_FILE=0    ; pines por web (1 = fijos en HwProfile)
```

### 2.2 How It's Consumed (Code)

```cpp
// include/hw/HwProfile.hpp
#if !defined(BOARD_ESP32_WROOM) && !defined(BOARD_ESP32_S3) && !defined(BOARD_ESP32_WROOM32U)
#error "Define BOARD_ESP32_WROOM, BOARD_ESP32_WROOM32U o BOARD_ESP32_S3"
#endif

#if defined(BOARD_ESP32_S3)
  #define SEMA_NATIVE_ETH 0          // W5500 por SPI
  #define SEMA_SPI_SCK 12
#else
  #define SEMA_NATIVE_ETH 1          // LAN8720A nativo
  #define SEMA_SPI_SCK 18
#endif
```

```cpp
// src/core/EthernetManager.cpp — dos implementaciones
#if SEMA_NATIVE_ETH
  #include <ETH.h>
#else
  #include <esp_eth.h>       // W5500 (ESP-IDF)
  #include <driver/spi_master.h>
#endif

void EthernetManager::apply(const EthernetConfig& cfg) {
#if SEMA_NATIVE_ETH
  ETH.begin(cfg.phyAddr, cfg.powerPin, cfg.mdcPin, cfg.mdioPin,
            ETH_PHY_LAN8720, ETH_CLOCK_GPIO0_IN);
#else
  spi_bus_initialize(SPI3_HOST, &buscfg, SPI_DMA_CH_AUTO);
  /* ... esp_eth_mac_new_w5500 + netif ... */
#endif
}
```

### 2.3 Feature Flags (Compile or Exclude a Module)

`#if SEMA_USE_LORA` excludes the module **and its library** from firmware (reduces flash). Example in `LoraManager.cpp`:

```cpp
#include "hw/HwProfile.hpp"
#if SEMA_USE_LORA
#include <RadioLib.h>
/* ... implementación ... */
#endif  // SEMA_USE_LORA
```

If `-D SEMA_USE_LORA=0`, RadioLib **is not linked** (the only include is inside the `#if`).

### 2.4 Pin Origin (`SEMA_PINS_FROM_FILE`)

- `0` (default): pins are configured **at runtime** from the web.
- `1` (PCB): pins are **fixed** (from `HwProfile.hpp`) and the web ignores them.

```cpp
// ConfigManager.cpp
static void applyHwProfile(Config& c) {
#if SEMA_PINS_FROM_FILE
  c.can.txPin   = SEMA_PIN_CAN_TX;
  c.modbus.rxPin = SEMA_PIN_MODBUS_RX;
  /* ... */
#endif
}
```

### 2.5 Directive Summary

| Directive | Use |
|-----------|-----|
| `#if defined(MACRO)` | checks if a macro is defined (by `-D`). |
| `#if MACRO` / `#if MACRO==1` | checks the value of a macro. |
| `#elif` | alternative branch (`else if`). |
| `#else` | default branch. |
| `#endif` | closes the block. |
| `#ifndef MACRO` | "if NOT defined". |
| `#define MACRO VAL` | defines (in code or via `-D`). |
| `#error "mensaje"` | aborts compilation (variant guard). |

---

## 3. Key Files

| File | Role |
|------|------|
| `platformio.ini` | `build_flags` per env + `board_build.partitions` + `filesystem`. |
| `include/hw/HwProfile.hpp` | Single source of truth for hardware (board, features, pins, SPI bus/CS). |
| `include/core/EthernetManager.hpp` / `.cpp` | Ethernet abstraction (native vs W5500). |
| `src/core/ConfigManager.cpp` | `applyHwProfile()` (fixed pins if `SEMA_PINS_FROM_FILE`). |
| `include/core/SemaCore.hpp` / `.cpp` | Conditional compilation of buses. |