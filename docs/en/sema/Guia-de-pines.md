---
tags:
  - sema
  - hardware
  - pins
---

# Pinout Guide

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Pin assignment of SEMA for the **ten PlatformIO environments**, with the actual JSON configuration key, the default GPIO, the function, the electrical direction, and the applicable constraints. All keys were verified against `include/core/ConfigManager.hpp`, `src/core/ConfigManager.cpp`, and `src/core/web/HttpServer.cpp`; the fixed pins, against `include/hw/HwProfile.hpp` and `include/core/BoardProfile.hpp`.

## 1. How to read this guide

- **JSON Key**: the exact property written to `/api/v1/config` (or in the
endpoint indicated in §11). If it says `sensors[model=DS18B20].pin`, it is the `pin` field
  of the sensor object for that model.
- **GPIO**: default value in that environment. `0` in a key means
*disabled* for that key (not «GPIO 0»), unless otherwise clarified.
- **Direction**: ESP32 perspective (`entrada`, `salida`, `bidireccional`).
- Electrical values marked **(datasheet)** come from the manufacturer's
datasheet; the SEMA repository **does not** declare them and they were not verified in the code.

### 1.1 The fixed-pin switch

| Macro | File | What it fixes | Value in `platformio.ini` |
|-------|---------|----------|---------------------------|
| `SEMA_PINS_FROM_FILE` | `include/hw/HwProfile.hpp` | **Bus** pins (CAN, Modbus, Zigbee, LoRa, Ethernet) taken from `HwProfile.hpp` ignoring the web | `0` in modular profiles; `1` in `esp32-wroom-32u`, its 32 MB variant, and `esp32-wroom-pcb-w5500` |

With `SEMA_PINS_FROM_FILE=1`, `applyHwProfile()` is executed (`src/core/ConfigManager.cpp:13-41`), which overwrites `can.*`, `modbus.*`, `zigbee.*`, `lora.*`, and `ethernet.*` **after** parsing the JSON: what comes from the web is silently discarded. The sensor catalog has no switch of its own: if `sensors[]` is empty, the default catalog is used (`src/core/SemaCore.cpp` §282-298).

## 2. Fixed catalog pins (`BoardProfile.hpp`)

| JSON Key | GPIO | Function | Direction | Notes |
|------------|------|---------|-----------|-------|
| `sensors[].sda` (fallback) | 21 | Fixed catalog I²C SDA | bidirectional | `SEMA_PIN_I2C_SDA`; used at boot regardless of config |
| `sensors[].scl` (fallback) | 22 | Fixed catalog I²C SCL | bidirectional | `SEMA_PIN_I2C_SCL` |
| `sensors[model=DS18B20].pin` | 4 | 1-Wire (SOIL from fixed catalog) | bidirectional | `SEMA_PIN_ONEWIRE`; pull-up 4,7 kΩ (README §12) |
| `sensors[model=ADC].pin` | 34 | Battery ADC (BATT from fixed catalog) | input | `SEMA_PIN_BATTERY_ADC`; ADC1_CH6; divider 11:1, scale `3,3 × 11 / 4095` (`SemaCore.cpp:290`) |

> The fixed catalog of `SemaCore.cpp:284-297` also registers `BME280` (EXT), `SHT40` (INT),
> `BH1750` (LUX) and `AHT20` (AUX), all four on 21/22.

## 3. `esp32doit-devkit-v1` (ESP32-WROOM, 4 MB) — default environment

`board = esp32doit-devkit-v1` · `BOARD_ESP32_WROOM` · `SEMA_BOARD_ID "esp32-wroom-4mb"` · `SEMA_FLASH_MB 4` · `SEMA_NATIVE_ETH 1` · `SEMA_PINS_FROM_FILE=0` (**configurable pins**).

### 3.1 Buses and transceivers (configurable)

| JSON Key | GPIO | Function | Direction | Notes |
|------------|------|---------|-----------|-------|
| `i2c_sda` | 21 | Shared I²C SDA | bidirectional | `Config.i2cSda`; boot also uses macro from `BoardProfile.hpp` |
| `i2c_scl` | 22 | Shared I²C SCL | bidirectional | `Config.i2cScl`; same caveat |
| `sensors[].sda` / `sensors[].scl` | 21 / 22 | Pins that each I²C driver passes to `Wire.begin()` | bidirectional | All share the `Wire` object: last `begin()` wins |
| `sensors[model=DS18B20].pin` | 4 | Bus 1-Wire (multiple DS18B20) | bidirectional | Pull-up 4,7 kΩ to 3,3 V; 16-hex ROM to distinguish them |
| `sensors[model=ADC].pin` | 0 | Analog input (wind vane, battery, CO, solar) | input | Use **ADC1** (32-39); `0` = unassigned |
| `sensors[model=PCNT].pin` | 0 | Pulses (anemometer, rain gauge) | input | `PcntSensor` fixes `PCNT_UNIT_0` for all |
| `system.wind_direction_pin` | 0 | ADC of WH-SP-WD wind vane | input | `0` = no wind vane; read with direct `analogRead` |
| `energy.rain_pin` | 0 | Wake on rain (`ext0`) | input | Requires GPIO with RTC capability (`PowerManager.cpp:19`) |
| `sensors[model=PMS5003].rx` / `.tx` | 0 / 0 | PMS5003 UART | input / output | `Serial2` at 9600 8N1; **conflicts with Modbus** |
| `modbus.rx` / `.tx` / `.de_re` | 16 / 17 / 0 | RS485 / Modbus RTU | input / output / output | `de_re = 0` → DE/RE without software control |
| `can.tx` / `can.rx` | 5 / 4 | CAN/TWAI | output / input | GPIO5 is SDIO strapping |
| `lora.cs` | 10 | SX1262 chip-select | output | `SEMA_CS_LORA` |
| `lora.rst` | 14 (web/header) · 32 (parse) | SX1262 reset | output | **Defaults discrepancy**, see §7 |
| `lora.dio1` | 26 | SX1262 DIO1 IRQ | input | GPIO26 = DAC2 |
| `lora.busy` | 27 | SX1262 BUSY | input | GPIO27 = RMII CRS_DV |
| `zigbee.rx` / `.tx` | 18 / 19 | CC2652P2 ZNP (`Serial1`) | input / output | 18/19 are RMII MDIO/TXD0 |
| `ethernet.mdc` / `.mdio` | 23 / 18 | LAN8720A PHY MDIO bus | output / bidirectional | Configurable in `ETH.begin()` |
| `ethernet.phy_addr` | 1 | PHY address | — | Strap PHYAD0 |
| `ethernet.enabled` | false | Enables RMII | — | With `true`, firmware reserves the 10 RMII pins |
| `sd_cs` | 4 | microSD chip-select | output | `SEMA_PIN_SD_CS`; conflicts with 1-Wire and with `can.rx` |
| `gpio[].pin` | 0 | Standalone GPIO (relays, LEDs) | per `gpio[].mode` | 34-39 input only |
| `gpio[].expander_addr` | 0 | MCP23017 I²C address | — | `0` = native pin; `0x20`+ = expander pin |
| `mcp23s17_cs` | 0 | MCP23S17 chip-select | output | Base driver available per flag; `0` = unassigned |
| `spi_expanders[].cs` | 0 | MAX14830 / SC18IS602B CS | output | Base managers available; consumer must apply configuration |
| `shift_registers[].latch_pin` | 0 | 74HC595 / 74HC165 LATCH | output | `SEMA_USE_SHIFT=0` in this environment (§7) |

### 3.2 Fixed SPI bus and Ethernet RMII pins (non-configurable)

| Resource | GPIO | Function | Direction | Notes |
|---------|------|---------|-----------|-------|
| `SEMA_SPI_SCK` | 14 | SPI bus clock of Arduino (LoRa/SD/shift) | output | Fixed in `HwProfile.hpp:107` |
| `SEMA_SPI_MISO` | 12 | SPI bus MISO | input | GPIO12 = MTDI (strapping) |
| `SEMA_SPI_MOSI` | 15 | SPI bus MOSI | output | GPIO15 = MTDO (strapping) |
| `SEMA_PIN_ETH_MDC` | 23 | RMII MDC | output | Also reported in `/api/v1/system` |
| `SEMA_PIN_ETH_MDIO` | 18 | RMII MDIO | bidirectional | |
| `SEMA_PIN_ETH_TXD0` | 19 | RMII TXD0 | output | Fixed by EMAC |
| `SEMA_PIN_ETH_TXD1` | 22 | RMII TXD1 | output | Fixed by EMAC |
| `SEMA_PIN_ETH_TX_EN` | 21 | RMII TX_EN | output | Fixed by EMAC |
| `SEMA_PIN_ETH_RXD0` | 25 | RMII RXD0 | input | Fixed by EMAC; GPIO25 = DAC1 |
| `SEMA_PIN_ETH_RXD1` | 26 | RMII RXD1 | input | Fixed by EMAC |
| `SEMA_PIN_ETH_CRS_DV` | 27 | RMII CRS_DV | input | Fixed by EMAC |
| `SEMA_PIN_ETH_RX_ER` | 13 | RMII RX_ER | input | Fixed by EMAC |
| `SEMA_PIN_ETH_REF_CLK` | 0 | Incoming 50 MHz clock (`ETH_CLOCK_GPIO0_IN`) | input | GPIO0 = BOOT button / strapping |
| `ethernet.power` | -1 | PHY power | — | `-1` = no control |
| `SEMA_CS_ETHERNET_W5500` | 5 | W5500 CS | output | **Not used** on this board (`SEMA_NATIVE_ETH=1`) |
| `SEMA_PIN_ETH_W5500_RST` | -1 | W5500 reset | — | Not used |
| `SEMA_PIN_ETH_W5500_IRQ` | 4 | W5500 IRQ | input | Not used; conflicts with 1-Wire and `sd_cs` |
| `SEMA_ETH_SPI_SCK/MISO/MOSI` | 14 / 12 / 13 | W5500 SPI2 host | output/input/output | Defined but **not used** on this board |

## 4. `esp32-s3-devkitc-1` (ESP32-S3, 8 MB)

`board = esp32-s3-devkitc-1` · `BOARD_ESP32_S3` · `SEMA_BOARD_ID "esp32-s3-8mb"` ·
`SEMA_FLASH_MB 8` · `SEMA_NATIVE_ETH 0` (W5500 via SPI) · `SEMA_PINS_FROM_FILE=0`
(**configurable pins**).

| JSON Key | GPIO | Function | Direction | Notes |
|------------|------|---------|-----------|-------|
| `i2c_sda` / `i2c_scl` | 21 / 22 | Shared I²C | bidirectional | Same as on WROOM |
| `sensors[].sda` / `.scl` | 21 / 22 | Per-sensor I²C | bidirectional | Last `Wire.begin()` wins |
| `sensors[model=DS18B20].pin` | 4 | 1-Wire | bidirectional | 4,7 kΩ pull-up |
| `sensors[model=ADC].pin` | 0 | Analog input | input | On S3 use ADC1 (GPIO1-10); ADC2 does not coexist with Wi-Fi |
| `sensors[model=PCNT].pin` | 0 | Pulses | input | `PCNT_UNIT_0` shared |
| `system.wind_direction_pin` | 0 | Wind vane (ADC) | input | `0` = no wind vane |
| `energy.rain_pin` | 0 | Rain wake | input | RTC-capable GPIO |
| `modbus.rx` / `.tx` / `.de_re` | 16 / 17 / 0 | RS485 / Modbus | input / output / output | `Serial2` |
| `can.tx` / `can.rx` | 5 / 4 | CAN/TWAI | output / input | **`can.tx=5` conflicts with `ethernet.cs`** |
| `lora.cs` | 10 | SX1262 CS | output | `SEMA_CS_LORA`; SPI bus is FSPI 12/13/11 |
| `lora.rst` | 14 (web/header) · 32 (parse) | SX1262 reset | output | Default discrepancy, see §7 |
| `lora.dio1` / `lora.busy` | 26 / 27 | DIO1 / BUSY of SX1262 | input / input | ⚠️ **GPIO26-32 are occupied by SPI flash** on ESP32-S3: move these two |
| `zigbee.rx` / `.tx` | 18 / 19 | ZNP of CC2652P2 | input / output | Conflicts with W5500 SPI host (18/19) |
| `ethernet.cs` (W5500) | 5 | CS of W5500 | output | `SEMA_CS_ETHERNET_W5500`; conflicts with `can.tx` |
| `ethernet.irq` | 4 | IRQ of W5500 | input | Conflicts with 1-Wire and `sd_cs` |
| `ethernet.rst` | -1 | Reset of W5500 | — | `-1` = no pin |
| `ethernet.phy_addr` | 1 | PHY address of W5500 | — | |
| `sd_cs` | 4 | CS of microSD | output | Shares FSPI with LoRa |
| `gpio[].pin` | 0 | Standalone GPIO (relays, LEDs) | per `mode` | |
| `mcp23s17_cs` | 0 | CS of MCP23S17 | output | No driver |
| `spi_expanders[].cs` | 0 | CS of MAX14830 / SC18IS602B | output | No driver |
| `shift_registers[].latch_pin` | 0 | LATCH of 74HC595 / 74HC165 | output | `SEMA_USE_SHIFT=0` |

### 4.1 Fixed pins of the two SPI buses on S3

| Resource | GPIO | Function | Direction | Notes |
|---------|------|---------|-----------|-------|
| `SEMA_SPI_SCK` | 12 | Clock of FSPI (LoRa + SD + shift) | output | `HwProfile.hpp:102` |
| `SEMA_SPI_MISO` | 13 | MISO of FSPI | input | |
| `SEMA_SPI_MOSI` | 11 | MOSI of FSPI | output | |
| `SEMA_ETH_SPI_SCK` | 18 | Clock of host SPI3 (W5500) | output | `SEMA_ETH_SPI_HOST 2` |
| `SEMA_ETH_SPI_MISO` | 19 | MISO of host SPI3 | input | ⚠️ GPIO19/20 are USB D-/D+ on DevKitC-1 |
| `SEMA_ETH_SPI_MOSI` | 21 | SPI3 host MOSI | output | |
| `SEMA_ETH_SPI_HOST` | 2 | Dedicated SPI3 peripheral | — | Separate from Arduino SPI to avoid clashing with RadioLib |

## 5. `esp32-wroom-32u` (ESP32-WROOM-32U, 16 MB) — future PCB

`board = esp32dev` · `BOARD_ESP32_WROOM32U` · `SEMA_BOARD_ID "esp32-wroom32u-16mb"` ·
`SEMA_FLASH_MB 16` · `SEMA_NATIVE_ETH 1` · **`SEMA_PINS_FROM_FILE=1` → fixed pins**.
The web UI shows the selectors, but `applyHwProfile()` overrides them: **they are not
configurable**. The SPI bus (14/12/15) and the RMII pins are the same as on devkit-v1.

| JSON key | GPIO (fixed) | Function | Direction | Notes |
|------------|-------------|---------|-----------|-------|
| `can.tx` / `can.rx` | 5 / 4 | CAN/TWAI | output / input | `SEMA_PIN_CAN_TX` / `SEMA_PIN_CAN_RX` |
| `modbus.rx` / `.tx` / `.de_re` | 16 / 17 / 0 | RS485 / Modbus | input / output / output | ⚠️ `de_re=0` **clashes with RMII REF_CLK (GPIO0)** |
| `zigbee.rx` / `.tx` | 18 / 19 | CC2652P2 ZNP | input / output | ⚠️ Clashes with MDIO (18) and TXD0 (19) of RMII |
| `lora.cs` | 10 | SX1262 CS | output | `SEMA_CS_LORA` |
| `lora.rst` | 32 | SX1262 reset | output | `SEMA_PIN_LORA_RST` |
| `lora.dio1` | 26 | SX1262 DIO1 | input | ⚠️ Clashes with RMII RXD1 |
| `lora.busy` | 27 | SX1262 BUSY | input | ⚠️ Clashes with RMII CRS_DV |
| `ethernet.mdc` / `.mdio` | 23 / 18 | LAN8720A MDIO | output / bidirectional | `SEMA_PIN_ETH_MDC` / `SEMA_PIN_ETH_MDIO` |
| `ethernet.phy_addr` / `.power` | 1 / -1 | PHY address and power | — | `SEMA_PIN_ETH_PHY_ADDR` / `SEMA_PIN_ETH_POWER` |
| `ethernet.cs` / `.rst` / `.irq` | 5 / -1 / 4 | W5500 | — | `SEMA_NATIVE_ETH=1`: **not used** |
| `ethernet.sck` / `.miso` / `.mosi` | 14 / 12 / 15 | W5500 host SPI | — | Loaded from `SEMA_SPI_*`; **not used** |
| `sd_cs` | 4 | microSD CS | output | `SEMA_PIN_SD_CS`; `applyHwProfile()` does **not** touch it, so the web can change it |
| `i2c_sda` / `i2c_scl` | 21 / 22 | Shared I²C | bidirectional | `applyHwProfile()` does **not** touch them; boot uses `SEMA_PIN_I2C_*` |
| `sensors[model=DS18B20].pin` | 4 (default catalog) | 1-Wire | bidirectional | Only if `sensors[]` is empty |
| `sensors[model=ADC].pin` | 34 (fixed catalog) | Battery ADC | input | Divider 11:1 |
| `system.wind_direction_pin` | 0 | Wind vane (ADC) | input | `0` = no wind vane |
| `energy.rain_pin` | 0 | Rain wake | input | GPIO RTC-capable |
| `gpio[].pin` | 0 | Standalone GPIO (relays, LEDs) | per `mode` | 34-39 input only |
| `gpio[].expander_addr` | 0 | MCP23017 I²C address | — | `0` = native pin |
| `mcp23s17_cs` | 0 | MCP23S17 CS | output | No driver |
| `spi_expanders[].cs` | 0 | MAX14830 / SC18IS602B CS | output | No driver |
| `shift_registers[].latch_pin` | 0 | LATCH of 74HC595 / 74HC165 | output | `SEMA_USE_SHIFT=0` |

## 6. `demo`

`extends = env:esp32doit-devkit-v1` + `-D SEMA_DEMO=1`. Inherits **all** pins, the 4 MB partition, and `SEMA_NATIVE_ETH=1` from devkit-v1. Verified particularity in `src/core/ConfigManager.cpp:385-391`: in demo mode, if `mcp23s17_cs` is `0`, it is forced to **5** and the 16 MCP23S17 pins become **outputs** so the I/O page shows the expander even though the hardware does not exist.

## 7. Actual MCU Constraints

### 7.1 ESP32 Classic (WROOM / WROOM-32U)

| Constraint | Pins | Consequence in SEMA |
|-------------|-------|----------------------|
| Input only, no internal pull-up/pull-down | 34, 35, 36, 39 | Serve as ADC and digital inputs, never as output: cannot drive relays nor act as LATCH/CS |
| Integrated Flash SPI (SPI0/1) | 6, 7, 8, 9, 10, 11 | Do not use as GPIO; the web selector **does** offer them (1..39) |
| Console UART0 | 1, 3 | The web selector offers them; using them cuts the `Serial` log |
| ADC2 unusable with Wi-Fi active | 0, 2, 4, 12, 13, 14, 15, 25, 26, 27 | All analog inputs (wind vane, battery, CO, solar) must go to **ADC1 = 32-39** |
| Boot strapping | 0, 2, 5, 12, 15 | `12` (MTDI) must not be HIGH at boot (selects flash voltage); `15` (MTDO) must be HIGH; `0` (BOOT) HIGH; `5` is SDIO strapping |
| DAC | 25 (DAC1), 26 (DAC2) | No DAC API in SEMA (`Capability::Dac` is declared, not used) |
| RTC wake capability | 0, 2, 4, 12-15, 25-27, 32-39 | `energy.rain_pin` must fall within one of these |
| EMAC GPIO | 0, 13, 18, 19, 21, 22, 23, 25, 26, 27 | Reserved by hardware **only if `ethernet.enabled`** (`HttpServer.cpp:1434-1443`) |

### 7.2 ESP32-S3

| Constraint | Pins | Consequence in SEMA |
|-------------|-------|----------------------|
| Integrated SPI Flash (SPI0/1) | 26, 27, 28, 29, 30, 31, 32 | ⚠️ LoRa defaults `dio1=26` and `busy=27` fall here: **must reassign them** |
| Native USB / USB-JTAG of DevKitC-1 | 19, 20 | `SEMA_ETH_SPI_MISO=19` competes with native USB port; use UART port (CP2102) for flashing |
| Input only | 46 (strapping/input) | — |
| ADC2 does not coexist with Wi-Fi | 11-20 | For analog, use **ADC1 (GPIO1-10)** |
| PSRAM (only N8R8/R8 modules) | 33-37 | The environment uses `esp32-s3-devkitc-1` **N8** (no PSRAM): those pins remain free |
| No Ethernet MAC | — | Ethernet only via W5500 SPI (`SEMA_NATIVE_ETH 0`) |

## 8. Conflicts between default values

### 8.1 `esp32doit-devkit-v1` (with `ethernet.enabled=true`)

| Signal A | GPIO | Signal B | GPIO | Effect |
|---------|------|---------|------|--------|
| `i2c_sda` | 21 | RMII `TX_EN` | 21 | I²C unusable with native Ethernet |
| `i2c_scl` | 22 | RMII `TXD1` | 22 | I²C unusable with native Ethernet |
| `zigbee.rx` | 18 | RMII `MDIO` | 18 | Zigbee unusable with native Ethernet
| `zigbee.tx` | 19 | RMII `TXD0` | 19 | Zigbee unusable with native Ethernet
| `lora.dio1` | 26 | RMII `RXD1` | 26 | LoRa unusable with native Ethernet
| `lora.busy` | 27 | RMII `CRS_DV` | 27 | LoRa unusable with native Ethernet
| `sd_cs` | 4 | 1-Wire (fixed catalog) | 4 | MicroSD and DS18B20 share pin
| `sd_cs` | 4 | `can.rx` | 4 | MicroSD and CAN share pin
| `can.tx` | 5 | `SEMA_CS_ETHERNET_W5500` | 5 | Irrelevant here (W5500 not used on WROOM)
| `lora.rst` | 14 | `SEMA_SPI_SCK` | 14 | With the web/header default, the LoRa reset steps on the SPI clock
| `lora.rst` | 32 | — | — | The parsing default (32) is indeed free

### 8.2 `esp32-s3-devkitc-1`

| Signal A | GPIO | Signal B | GPIO | Effect |
|---------|------|---------|------|--------|
| `can.tx` | 5 | `ethernet.cs` (W5500) | 5 | CAN and W5500 share chip-select
| `zigbee.rx` / `.tx` | 18 / 19 | `SEMA_ETH_SPI_SCK` / `_MISO` | 18 / 19 | Zigbee unusable with W5500 active
| `ethernet.irq` | 4 | `sd_cs` y 1-Wire | 4 | Three functions on the same GPIO
| `lora.dio1` / `.busy` | 26 / 27 | Embedded Flash SPI | 26 / 27 | ⚠️ LoRa does not boot with defaults |
| `sd_cs` | 4 | `can.rx` | 4 | MicroSD and CAN share pin |

### 8.3 `esp32-wroom-32u` (fixed pins, native Ethernet)

| Signal A | GPIO | Signal B | GPIO | Effect |
|---------|------|---------|------|--------|
| `modbus.de_re` | 0 | RMII `REF_CLK` | 0 | ⚠️ Conflict **between two fixed pins** of the same profile: cannot be resolved via web |
| `zigbee.rx` / `.tx` | 18 / 19 | RMII `MDIO` / `TXD0` | 18 / 19 | Zigbee and native Ethernet are mutually exclusive |
| `lora.dio1` / `.busy` | 26 / 27 | RMII `RXD1` / `CRS_DV` | 26 / 27 | LoRa and native Ethernet are mutually exclusive |
| `ethernet.cs` / `.irq` | 5 / 4 | `can.tx` / `sd_cs` | 5 / 4 | Irrelevant while `SEMA_NATIVE_ETH=1` |
| `sd_cs` | 4 | 1-Wire (fixed catalog) | 4 | MicroSD and DS18B20 share pin |

### 8.4 Resource conflicts not visible in the pinout

| Resource | Consumed by | Consequence |
|---------|---------------|--------------|
| `Serial2` | Modbus **and** PMS5003 | Cannot use both at once: the second `begin()` reconfigures the peripheral |
| `PCNT_UNIT_0` / `PCNT_CHANNEL_0` | All `PCNT` sensors | Anemometer and rain gauge simultaneously: the last `begin()` wins the pin |
| `Wire` object | All I²C drivers | `Wire.begin(sda, scl)` per sensor: the effective pins are those of the last sensor initialized |
| MCP23017 Expander | `GpioManager::apply()` | Only initializes **one** address (that of the first non-null `expander_addr`); the rest of the addresses are written against that same chip |
| Web I²C address selector | 15 I²C drivers | `SensorSpec.address` is **never** passed to the driver: addresses are hardcoded in the code |

## 9. Reserved pins reported to the frontend

`GET /api/v1/system` returns `reserved_pins` (`src/core/web/HttpServer.cpp:1428-1443`):

1. Always: `SEMA_SPI_SCK`, `SEMA_SPI_MISO`, `SEMA_SPI_MOSI` → 14/12/15 on WROOM and
WROOM-32U; 12/13/11 on S3.
2. Only if `SEMA_NATIVE_ETH && SEMA_USE_ETHERNET && ethernet.enabled`: the 10 RMII pins
   (0, 13, 18, 19, 21, 22, 23, 25, 26, 27).

The frontend pin selector iterates **GPIO 1..39** and disables those that are in `reserved_pins` or already used (`usedPins()`, `HttpServer.cpp:1004-1021`). It does not filter GPIO6-11 (flash) or GPIO1/3 (console), so validation of those cases is left to the installer's discretion.

## 10. How pins are changed

| Endpoint | Method | What it accepts |
|----------|--------|------------|
| `/api/v1/config/buses` | POST | `i2c_sda`, `i2c_scl`, `sd_cs`, `modbus{enabled,rx,tx,de_re,uart,uart_port}`, `can{enabled,tx,rx}`, `lora{enabled,cs,rst,dio1,busy}`, `zigbee{enabled,rx,tx,uart,uart_port}`, `ethernet{enabled,mdc,mdio,cs}` |
| `/api/v1/config/io` | POST | `mcp23s17_cs`, `mcp23s17_pins[16]`, `shift_registers[{type,latch,pins[8]}]` (only with `SEMA_USE_SHIFT=1`), `spi_expanders[{type,cs}]`, `gpio[{id,pin,mode,initial,expander}]` |
| `/api/v1/config/sensors` | POST | `sensors[{id,model,enabled,address,rom,sda,scl,pin,rx,tx,channel,unit,scale,offset}]` — does **not** accept `bus`, `uart`, or `uart_port` |
| `/api/v1/config` | PUT | Full config, including `modbus.baud`, `modbus.slave_id`, `modbus.register`, `modbus.count`, `can.speed`, `lora.frequency`, `ethernet.phy_addr`, `ethernet.rst`, `ethernet.irq`, `storage.sd_cs`, `sensors[].bus/uart/uart_port` |
| `/api/v1/gpio` | POST | `{pin, value}` on a configured `gpio[].pin` (requires authentication) |
| `/api/v1/shift` | POST | `{value}` (0-255) to the 74HC595 (requires authentication) |

> With `SEMA_PINS_FROM_FILE=1` (board `esp32-wroom-32u`), writing `can`, `modbus`, `zigbee`,
> `lora` or `ethernet` via the web **has no effect**: `applyHwProfile()` overwrites them.

---

## See also

- [Hardware and connections](Hardware-y-Conexiones.md) · [Buses and peripherals](Buses-y-perifericos.md) · [I/O expanders](Expansores-de-entrada-salida.md)
- [Compatibility](Compatibilidad.md) · [Sensors](Sensores.md) · [Actuators and outputs](Actuadores-y-Salidas.md)
- [Configuration reference](Referencia-configuracion.md) · [Materials](Materiales.md) · [REST API](API-REST.md)
