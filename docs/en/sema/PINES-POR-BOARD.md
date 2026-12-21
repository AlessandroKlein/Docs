# Pins by board — SEMA

> **Type:** Hardware reference | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Definitive pin table for each board. Pins **reserved** by the hardware do not
appear in the web selectors. **Shared** buses (I²C / SPI) can be used with
multiple devices on the same bus.

---

## 1. ESP32 WROOM (esp32doit-devkit-v1, 4 MB) — Ethernet LAN8720A (RMII)

### Pins reserved by RMII Ethernet (not configurable)

| Pin | RMII function |
|-----|---------------|
| IO0  | EMAC_REF_CLK (50 MHz) |
| IO13 | EMAC_RX_ER |
| IO18 | RMII_MDIO |
| IO19 | EMAC_TXD0 |
| IO21 | EMAC_TX_EN |
| IO22 | EMAC_TXD1 |
| IO23 | RMII_MDC |
| IO25 | EMAC_RXD0 |
| IO26 | EMAC_RXD1 |
| IO27 | EMAC_CRS_DV |

### Real conflicts on WROOM

| Bus / function | Pins | Status |
|----------------|------|--------|
| I²C (SDA/SCL) | 21 / 22 | ⚠️ conflicts with RMII (TX_EN=21, TXD1=22) |
| VSPI (SCK/MISO/MOSI) | 18 / 19 / 23 | ⚠️ conflicts with RMII (MDIO, TXD0, MDC) |
| HSPI (SCK/MISO/MOSI) | 14 / 12 / 13 | ⚠️ MOSI=13 conflicts with RMII RX_ER |

### WROOM conclusion

With **native Ethernet enabled**, the standard I²C/VSPI/HSPI buses are
compromised by RMII. **Recommendation:**

- If you use RMII Ethernet on WROOM → **do not use** LoRa/SD over standard SPI; use
  **I²C on free pins** (e.g. SDA=16, SCL=17) and **software SPI** on free pins
  (2/4/5/12/14/15/16/17/32/33) if needed.
- If you need LoRa + SD over SPI + Ethernet → **use ESP32-S3** (W5500 over SPI,
  FSPI free for LoRa/SD).

### Free pins (WROOM, with RMII)

`2, 4, 5, 12, 14, 15, 16, 17, 32, 33` (and `34/35/36/39` input only).

---

## 2. ESP32-S3 (esp32-s3-devkitc-1, 8 MB) — Ethernet W5500 (SPI)

| Function | Pins |
|----------|------|
| FSPI (LoRa + SD, SCK/MISO/MOSI/CS) | 12 / 13 / 11 / 10 |
| W5500 SPI host2 (SCK/MISO/MOSI/CS/RST/IRQ) | 18 / 19 / 21 / 5 / — / 4 |
| I²C (SDA/SCL) | configurable (default 21/22) |
| UART (Modbus/Zigbee) | configurable (default 16/17) |

S3 has no native Ethernet MAC, so **FSPI remains free** for LoRa + SD
(separate CS lines), and the W5500 uses a different SPI peripheral.

---

## 3. Current defaults (web configuration, `SEMA_PINS_FROM_FILE=0`)

| Function | Default |
|----------|---------|
| I²C SDA/SCL | 21 / 22 |
| Modbus RX/TX | 16 / 17 |
| CAN TX/RX | 5 / 4 |
| LoRa CS/RST/DIO1/BUSY | 10 / 14 / 26 / 27 |
| Zigbee RX/TX | 18 / 19 |
| SD SPI CS/MOSI/MISO/SCK | 4 / 23 / 19 / 18 |
| Ethernet RMII MDC/MDIO | 23 / 18 |

> ⚠️ On WROOM, the SD SPI defaults (23/19/18) and Ethernet MDC/MDIO (23/18)
> overlap; this is resolved by **disabling SD/LoRa SPI when RMII Ethernet is present**
> or moving SD/LoRa to software SPI on free pins.

---

## 4. MCP23S17 (SPI GPIO expander)

The MCP23S17 is an **SPI expander chip**: when enabled, it adds **16 GPIOs**
(A0-A7, B0-B7) that can be used as pins for other chips (e.g. the microSD CS,
LoRa CS, etc.).

- Its **CS** (chip select) is chosen from the free pins.
- Its 16 pins are **independent** of the ESP32's native GPIO.

---

## 5. Update rule

This file is updated when the hardware changes (new board, new transceiver) or
an overlap is resolved. It is **docs-only** (no release).
