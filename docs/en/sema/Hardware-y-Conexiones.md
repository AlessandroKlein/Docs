---
tags:
  - sema
  - hardware
  - connections
---

# Hardware and connections

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Connection sheet for **each component** that the firmware knows how to handle: interface, voltage, resistors, capacitors, pin-to-pin wiring, and notes. All pins and addresses come from the code (`include/hw/HwProfile.hpp`, `include/core/BoardProfile.hpp`, `include/core/ConfigManager.hpp`, each driver in `src/core/sensors/`) or from the project README; what is a **general recommendation** and not a repo value is marked as such.

Convention for the **Origin** column: `REPO` = value defined in the project code/README · `REC` = electronics best practice, not set by the repo · `NO VERIF.` = could not be verified in the repo.

## 1. Power supply

```text
Panel solar ──► Controlador de carga ──► Batería 12 V ──┬──► DC/DC 5 V ──► Periféricos 5 V
                                                        └──► DC/DC 3,3 V ──► ESP32 y lógica
GND común obligatorio entre todas las ramas
```

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Logic voltage | 3.3 V (ESP32 and all buses) | REPO |
| Signal logic level | 3.3 V; **never 5 V** on a GPIO of ESP32 | REPO |
| Station power supply | README §36: solar panel → solar controller → battery → SEMA | REPO |
| Measured battery voltage | Divider with factor `11.0` (README §37), GPIO 34 | REPO |
| 5 V rail | Required for PMS5003 and for relay modules with 5 V coil | REC |
| Per-component decoupling | 100 nF ceramic between VDD and GND, as close as possible to the chip | REC |
| Input protection | Fuse + reverse-polarity protection diode at the battery input | REC |
| Current per ESP32 pin | Keep currents low (≤ 12 mA per pin as a conservative criterion); for real loads use transistor/MOSFET/relay | REC |

> The README does not set decoupling capacitor, fuse, or regulator values: they are
> design recommendations, not firmware constants.

## 2. I²C Bus

Standard datasheet (applies to the 11 I²C models):

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Interface | I²C, shared bus | REPO |
| Default pins | SDA = GPIO 21, SCL = GPIO 22 (`Config.i2cSda` / `i2cScl`, `SEMA_PIN_I2C_SDA/SCL`) | REPO |
| Pins actually used | those of each `sensors[]` entry: each driver calls `Wire.begin(sda, scl)` with **its own** pins, not the global bus pins | REPO |
| Voltage | 3.3 V | REPO |
| Resistance | pull-up of 4.7 kΩ on SDA and SCL at 3.3 V | REC (the README §12 sets 4.7 kΩ for 1-Wire; for I²C it is the standard value, not a firmware constant) |
| Capacitor | 100 nF decoupling per device | REC |
| Connection | VDD→3V3 · GND→GND · SDA→GPIO21 · SCL→GPIO22 | REPO |
| Detection | `I2cScanner::scan()` at startup, on 21/22; result in `/api/v1/diagnostics` → `i2c_devices` | REPO |

```text
ESP32 3V3 ──┬── VCC (sensor)
            ├──[4,7 kΩ]── SDA (21)
            ├──[4,7 kΩ]── SCL (22)
ESP32 GND ──┴── GND (sensor)
```

> ⚠️ Many I²C breakout modules already come with 4.7 kΩ or 10 kΩ pull-ups soldered. When
> chaining multiple modules, the pull-ups end up **in parallel** and the resistance
> drops: if the bus fails to start, measure the effective resistance and remove the
> extra pull-ups.

### 2.1 Actual addresses by model

| Model | Address | Configurable? | Source |
|--------|-----------|-------------------------------|--------|
| BME280 | 0x76, if it fails try 0x77 | No (the `address` key is ignored) | REPO |
| BMP280 | 0x76 | No | REPO |
| SHT40 | 0x44 | No | REPO (library `Adafruit_SHT4x`) |
| SHT31 | 0x44 | No | REPO |
| AHT20 | 0x38 | No | REPO |
| BH1750 | 0x23 | No | REPO |
| VEML6075 | 0x10 | No | REPO (chip fixed address) |
| SCD30 | 0x61 | No | REPO |
| SGP30 | 0x58 | No | REPO |
| AS3935 | 0x03 | No | REPO |
| ADS1115 | 0x48 | No (library accepts 0x48–0x4B, driver does not expose it) | REPO |

### 2.2 I²C sensor datasheets

| Sensor | Measurements | Connection notes | Source |
|--------|-----------|-------------------|--------|
| **BME280** | temperature, humidity, pressure | Tries 0x76 and if it fails 0x77 in the same `begin()`. Pressure converted to hPa in the driver. | REPO |
| **BMP280** | temperature, pressure | Only 0x76 in the driver. | REPO |
| **SHT40** | temperature, humidity | 0x44 fixed. | REPO |
| **SHT31** | temperature, humidity | 0x44 fixed (the web offers 0x44/0x45, but the driver does not use `address`). | REPO |
| **AHT20** | temperature, humidity | 0x38 fixed. | REPO |
| **BH1750** | illuminance (lux) | 0x23 fixed; configured in continuous high-resolution mode (`0x10`) and the driver calculates `lux = raw / 1.2`. | REPO |
| **VEML6075** | UVA, UVB, UV index | 0x10 fixed. | REPO |
| **SCD30** | CO₂ (ppm), temperature, humidity | 0x61 fixed; the sensor measures every 2 s and the driver only refreshes with `dataReady()`. | REPO |
| **SGP30** | eCO₂ (ppm), TVOC (ppb) | 0x58 fixed. | REPO |
| **AS3935** | storm distance (km) | 0x03; configured in `OUTDOOR` mode. Requires dedicated antenna (see §2.3). | REPO |
| **ADS1115** | generic channel 0–3 | 0x48; `pin` from the config **is the A0–A3 channel**. Default gain ±6.144 V (2/3×). | REPO |

### 2.3 AS3935: antenna and interrupt pins

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Interface | I²C at 0x03 | REPO |
| Antenna | Module induction antenna (most AS3935 breakouts include it) | REC |
| IRQ Pin | Driver **does not** use it: *polls* interrupt register via I²C | REPO |
| Lightning detection | Bit `0x08` of interrupt register (`LIGHTNING`) | REPO |
| Mode | `setIndoorOutdoor(OUTDOOR)` | REPO |
| Distance | `distanceToStorm()` with `unit = "km"` | REPO |
| Decoupling capacitor | 100 nF between VDD and GND, plus 10 µF bulk | REC |

## 3. Bus 1-Wire — DS18B20

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Interface | 1-Wire (Dallas) | REPO |
| Default pin | `SEMA_PIN_ONEWIRE` = GPIO 4 | REPO |
| Voltage | 3.3 V | REPO |
| Resistor | pull-up of **4.7 kΩ** between DATA and 3.3 V (**required**) | REPO (README §12) |
| Capacitor | 100 nF between VDD and GND next to sensor, on long cables | REC |
| Connection | DATA→GPIO4 · VDD→3V3 · GND→GND | REPO |
| Multi-device | Up to N DS18B20 in parallel on same pin | REPO (README §12) |
| Address | 64-bit ROM (16 hex) per sensor, optional | REPO |

```text
ESP32 GPIO4 ──┬── DATA (DS18B20)
              ├──[4,7 kΩ]── 3V3
ESP32 3V3 ────┼── VDD (DS18B20)
ESP32 GND ────┴── GND (DS18B20)
```

Driver notes (`Ds18b20Sensor.cpp`):

- With valid `rom` (16 hex chars) reads only that device with
`requestTemperaturesByAddress()`.
- Without `rom` iterates all on bus with `getDeviceCount()` + `getTempCByIndex()`;
first keeps the `id` and subsequent ones are named `<id>_1`, `<id>_2`, …
- `requestTemperatures()` takes ~750 ms at default resolution.
- If the reading returns `DEVICE_DISCONNECTED_C`, the `quality` is `SENSOR_DISCONNECTED`.

## 4. Analog sensors, internal ADC and battery divider

| Elemento | Valor / Detalle | Origen |
|----------|-----------------|--------|
| Interface | ESP32 internal ADC (`analogRead`), resolution fixed at **12 bits** | REPO |
| Range | 0…4095 counts (3.3 V nominal) | REPO |
| Default battery pin | `SEMA_PIN_BATTERY_ADC` = GPIO 34 | REPO |
| Battery scale | `scale = 3.3 × 11.0 / 4095 ≈ 0.008864` V/count | REPO |
| Divider factor | `11.0` (README §37) | REPO |
| R1 / R2 of the divider | 100 kΩ (top) / 10 kΩ (bottom) → ratio 11:1 | NOT VERIF. in repo (values from previous Docs repo page and common practice; README only sets factor 11.0) |
| Filter capacitor | 100 nF polyester between divider middle leg and GND, next to GPIO | REC |
| ADC Protection | Clamping diode to 3.3 V or zener clipping if the battery can exceed the range | REC |

```text
V_bat (12 V) ──[R1 100 kΩ]──┬──[R2 10 kΩ]── GND
                            │
                            └── GPIO34 (ADC)  ── 100 nF ── GND
```

> ⚠️ GPIO 34 is **input-only** on classic ESP32: cannot serve as output and has no
> usable internal pull-up. On ESP32-S3 the ADC pins are different; check
> [Pin Guide](Guia-de-pines.md).
>
> `scale = 3.3 × 11.0 / 4095` is the fixed catalog default. If your divider uses other
> resistors, recalculate `scale` (or use `offset`/per-channel calibration).

Other catalog analog sensors use the same mechanics with their own `scale`/`offset`: `ADC` (free channel and unit), `CO` (`channelId = "co"`, `unit = "ppm"`) and `SOLAR` (`channelId = "solar_radiation"`, `unit = "W/m2"`). `begin()` for all three always returns true: no hardware detection.

## 5. Wind station and rain gauge (PCNT)

Instruments cited by README: anemometer **WH-SP-WS01**, wind vane **WH-SP-WD**, rain gauge **WH-SP-RG** (README §19 and §20).

### 5.1 WH-SP-WS01 Anemometer (speed)

| Elemento | Valor / Detalle | Origen |
|----------|-----------------|--------|
| Interface | PCNT pulse counter (`model = "PCNT"`, `interface() = "GPIO"`) | REPO |
| Pin | `pin` of the `sensors[]` input (UI default: unassigned) | REPO |
| Pull-up | 10 kΩ to 3.3 V on the DATA line | REPO (README §19: `DATA ├── 10 kΩ → 3.3 V`) |
| Capacitor | 100 nF from DATA to GND (debounce filter) | REPO (README §19) |
| Connection | DATA→GPIO · GND→GND | REPO |
| Published channel | configured `channel` (UI: `wind_speed`), `unit` and `scale` free | REPO |

```text
DATA ──┬──[10 kΩ]── 3,3 V
       ├── 100 nF ── GND
       └── GPIO (PCNT)
```

### 5.2 WH-SP-WD wind vane (direction)

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Interface | passive resistor network read by ADC (not PCNT) | REPO |
| Pin | `system.wind_direction_pin` (`0` = no wind vane) | REPO |
| External pull-up | `system.wind_rpull`, default `10000.0` Ω (10 kΩ to 3.3 V) | REPO |
| Capacitor | 1 µF from DATA to GND | REPO (README §19: `DATA └── 1 µF → GND`) |
| Resistor network | 8 values, datasheet order N, NE, E, SE, S, SW, W, NW | REPO |
| Default values | 33 kΩ, 8.2 kΩ, 1 kΩ, 2.2 kΩ, 3.9 kΩ, 16 kΩ, 120 kΩ, 64.9 kΩ | REPO (`SystemConfig::windResistors`) |
| Positions | 16 (22.5°): 8 direct + 8 in parallel `R[i] ∥ R[i+1]` | REPO |
| North adjustment | `system.wind_north_offset` (degrees) | REPO |
| Output | derived magnitude `wind_direction` in `deg` | REPO |

```text
3,3 V ──[Rpull 10 kΩ]──┬── GPIO (ADC, p.ej. 34)
                        │
WH-SP-WD (R1..R8) ──────┴── GND
```

The firmware calculates `ADC = 4095 × Req / (Req + Rpull)` for the 16 positions and chooses the closest to the reading (`DerivedCalculator::windVaneRawAngle`).

> ⚠️ **Use 3.3 V, not 5 V**: with 5 V the high-resistance positions (W = 120 kΩ,
> NW = 64.9 kΩ, N = 33 kΩ) would require more than 3.3 V and would saturate the ADC.
> The web allows rewriting the resistor network (`POST /api/v1/wind/resistors`) and the
> north (`POST /api/v1/wind/north`) if your wind vane is not the WH-SP-WD.

### 5.3 WH-SP-RG Rain Gauge (rain)

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Interface | PCNT (`model = "PCNT"`, `channel = "rain"`) | REPO |
| Pin | `pin` of the input (`energy.rain_pin` is **another** use: deep sleep wake-up) | REPO |
| Pull-up | 10 kΩ to 3.3 V | REC |
| Capacitor | 100 nF to GND (reed switch debounce) | REC |
| Conversion | `scale` pulses→mm, configurable from the web (README §20) | REPO |
| Derived magnitudes | `rain_rate` (mm/h) and `rain_accumulated` (mm) | REPO |
| Wake-up | `energy.rain_pin` enables `esp_sleep_enable_ext0_wakeup(pin, 1)`; requires RTC pin and pulse at **HIGH** level | REPO |

> ⚠️ `energy.rain_pin` does not measure: it only wakes the ESP32 (`PowerManager::enableRainWakeup`).
> Rain measurement is a separate `PCNT` input.

### 5.4 PCNT Driver Details

- All `PCNT` use `PCNT_UNIT_0` / `PCNT_CHANNEL_0`: **two lines cannot be counted simultaneously with different units**,
and the counter is cleared on each read, so the value is *pulses per 10 s interval*.
- Configuration: rising edge, `counter_h_lim = 32767`, `counter_l_lim = 0`.
- The pin must be capable of generating interrupts; avoid input-only pins
(34–39) for PCNT.

## 6. UART — PMS5003

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Interface | UART (`Serial2`), **9600 8N1** | REPO |
| Pins | `rx` / `tx` of the `sensors[]` input (the UI asks for them when `uart = 0`) | REPO |
| Supply voltage | 5 V (the PMS5003 module is powered at 5 V) | NOT VERIF. in repo (the previous repo Docs page indicated this; the driver only sets the serial port) |
| Logic level | 3.3 V (the ESP32 does not tolerate 5 V on RX/TX) | REC |
| Connection | PMS TX→RX of ESP32 · PMS RX→TX of ESP32 · VCC→5V · GND→GND | REPO |
| Channels | `pm1`, `pm25`, `pm10` in `ug/m3` | REPO |

```text
PMS5003 TX ── RX2 (GPIO16)
PMS5003 RX ── TX2 (GPIO17)
PMS5003 VCC ── 5 V
PMS5003 GND ── GND
```

Notes:

- The driver uses `SERIAL_8N1` at 9600 baud and `Adafruit_PM25AQI::begin_UART(&Serial2)`.
- If there is no valid frame in the cycle, it returns 0 measurements (no error flag).
- If the PMS5003 is powered at 5 V, its RX expects 5 V levels: use a divider or a
level adapter on the ESP32 TX line toward the sensor.
- The `uart`/`uart_port` field (MAX14830) is saved but **not** used today.

## 7. Isolated RS485 — TD501D485H (Modbus RTU)

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Default transceiver | `TD501D485H` when `SEMA_MODBUS_ISOLATED = 1` (default) | REPO (`HwProfile.hpp`) |
| Non-isolated alternative | `SN65HVD75DR` when `SEMA_MODBUS_ISOLATED = 0` | REPO |
| Interface | UART half-duplex + direction control | REPO |
| Default pins | RX = GPIO 16, TX = GPIO 17 (`modbus.rx` / `modbus.tx`) | REPO |
| DE/RE Control | `modbus.de_re` (default `0` = no control; with `SEMA_PINS_FROM_FILE=1` it is `SEMA_PIN_MODBUS_DERE = 0`) | REPO |
| Baud rate | `modbus.baud`, default **9600** | REPO |
| Slave ID | `modbus.slave_id`, default 1 | REPO |
| Registers | `modbus.register` (default 0) and `modbus.count` (default 4) | REPO |
| Isolation | The TD501D485H galvanically isolates the logic side from the line | REPO (README §23 and transceiver name) |
| Line termination | 120 Ω at both ends of the bus | REC |
| Bus bias | Pull-up/pull-down bias (e.g. 680 Ω) if no node provides them | REC |
| Protection | TVS on A/B and fuse/resettable fuse on module power supply | REC |

```text
ESP32 TX (GPIO17) ── DI  (TXD)
ESP32 RX (GPIO16) ── RO  (RXD)
ESP32 GPIO(de_re) ── DE + RE  (unidos, half-duplex)
TD501D485H A ─────── A+ (bus RS485)
TD501D485H B ─────── B- (bus RS485)
TD501D485H VCC ───── 3,3 V (usar la variante de 3,3 V)
TD501D485H GND ───── GND lógico (el GND de línea queda aislado)
```

> README §23 generically mentions `ADM2483`; the transceiver that the firmware
> declares is **TD501D485H** (isolated) or **SN65HVD75DR** (non-isolated), depending on
> `SEMA_MODBUS_ISOLATED`.
> The endpoint `/api/v1/modbus` (GET) exists only if `SEMA_USE_MODBUS` is compiled
> (yes, in all three environments).

## 8. CAN — TWAI

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Transceiver | **SN65HVD23X** family (README §25) | REPO (README) |
| Default pins | TX = GPIO 5, RX = GPIO 4 (`can.tx` / `can.rx`) | REPO |
| Speed | `can.speed`, default **500000** bps; options 125000 / 250000 / 500000 / 1000000 | REPO |
| Voltage | 3.3 V transceiver, directly compatible with ESP32 | REPO (README/previous page) |
| Termination | 120 Ω at both ends of the bus | REC |
| Connection | Transceiver TXD ← GPIO5 · RXD → GPIO4 · CANH/CANL to bus | REPO |
| Enabling | requires `SEMA_USE_CAN=1` (compiled in all three environments) | REPO |

```text
ESP32 GPIO5 (TX) ── TXD (SN65HVD23X)
ESP32 GPIO4 (RX) ── RXD (SN65HVD23X)
CANH / CANL ─────── bus CAN (120 Ω en los extremos)
```

Exact CAN transceiver model: **not verified** in repo. README only names the `SN65HVD23X` family; `SN65HVD75DR` is the **RS485** non-isolated transceiver, not the CAN one. Do not confuse both families.

## 9. LoRa — SX1262PATR8-GC

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Module | Silicontra **SX1262PATR8-GC** (SX1262) | REPO (`ConfigManager.hpp` / README) |
| Interface | SPI (bus of Arduino, `SPI.begin(SEMA_SPI_SCK, MISO, MOSI)`) | REPO |
| SPI pins (WROOM/WROOM32U) | SCK = 14, MISO = 12, MOSI = 15 | REPO |
| SPI pins (ESP32-S3) | SCK = 12, MISO = 13, MOSI = 11 | REPO |
| CS | `lora.cs`, default **10** (`SEMA_CS_LORA`) | REPO |
| RST | `lora.rst`, default **14** (config) / `SEMA_PIN_LORA_RST = 32` (fixed pins) | REPO |
| DIO1 | `lora.dio1`, default **26** | REPO |
| BUSY | `lora.busy`, default **27** | REPO |
| Frequency | `lora.frequency`, default **915.0 MHz** | REPO |
| Bandwidth | `lora.bandwidth`, default **125.0 kHz** | REPO |
| Spreading factor | `lora.spreading`, default **7** (7…12) | REPO |
| Coding rate | `lora.coding_rate`, default **5** (5…8) | REPO |
| TX Power | `lora.tx_power`, default **14 dBm** | REPO |
| Antenna | 915 MHz connector/antenna (or 868 MHz depending on region) | REC |
| Capacitor | 100 nF + 10 µF next to the module | REC |

```text
ESP32 GPIO10 ── NSS (CS)
ESP32 GPIO14 ── SCK     (WROOM; en S3: GPIO12)
ESP32 GPIO15 ── MOSI    (WROOM; en S3: GPIO11)
ESP32 GPIO12 ── MISO    (WROOM; en S3: GPIO13)
ESP32 GPIO14 ── NRST    (default de config; con pines fijos: GPIO32)
ESP32 GPIO26 ── DIO1
ESP32 GPIO27 ── BUSY
```

> ⚠️ **Never power the LoRa module without an antenna connected.** Regarding the discrepancy
> `rst = 14` (config) vs `32` (HwProfile with `SEMA_PINS_FROM_FILE=1`) see
> [Pin Guide](Guia-de-pines.md) and §12 of this page.

## 10. Zigbee — RF-BM-2652P2 (CC2652P2)

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Module | **RF-BM-2652P2** (SoC CC2652P2), as network co-processor | REPO (README §35) |
| Interface | UART (ZNP) | REPO |
| Default pins | RX = GPIO 18, TX = GPIO 19 (`zigbee.rx` / `zigbee.tx`) | REPO (software defaults; with fixed pins: `SEMA_PIN_ZIGBEE_RX/TX = 18/19`) |
| Baud rate | `zigbee.baud`, default **115200** | REPO |
| Voltage | 3.3 V | REC |
| Module firmware | Must load **ZNP** firmware (Zigbee Network Processor) | REPO (previous repo Docs page) |
| Antenna | Module antenna / U.FL connector depending on variant | REC |
| Enabling | requires `SEMA_USE_ZIGBEE=1` (compiled in all three environments) | REPO |

```text
ESP32 TX (GPIO19) ── RX del CC2652P2
ESP32 RX (GPIO18) ── TX del CC2652P2
CC2652P2 VCC ─────── 3,3 V
CC2652P2 GND ─────── GND
```

> ⚠️ The previous repo Docs page indicated `ESP32 TX = GPIO17 / RX = GPIO16` for
> Zigbee; the code uses **18/19**. This change avoids conflict with Modbus (16/17).
> The maximum of 3.3 V and the peak consumption of the CC2652P2 require a source capable of
> delivering high instantaneous currents.

## 11. Ethernet

### 11.1 LAN8720A (RMII, native)

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Board | ESP32-WROOM / WROOM-32U (`SEMA_NATIVE_ETH = 1`) | REPO |
| Interface | RMII (internal EMAC MAC of ESP32) | REPO |
| MDC / MDIO | GPIO 23 / GPIO 18 (software-configurable: `ethernet.mdc` / `mdio`) | REPO |
| PHY address | `ethernet.phy_addr`, default **1** | REPO |
| Power control | `ethernet.power`, default **−1** (no control) | REPO |
| Fixed RMII pins | TXD0 = 19 · TXD1 = 22 · TX_EN = 21 · RXD0 = 25 · RXD1 = 26 · CRS_DV = 27 · RX_ER = 13 · REF_CLK = 0 (50 MHz input) | REPO |
| Voltage | PHY at 3.3 V | REPO |
| Crystal / clock | The ESP32 sources/receives the 50 MHz clock via REF_CLK (GPIO0); typical LAN8720 module uses its own 50 MHz oscillator | REPO (REF_CLK in `HwProfile.hpp`) |
| Pull-ups | 10 kΩ pull-up on MDIO and PHY strapping lines | REC |
| Transformer / RJ45 | RJ45 jack with integrated magnetics and terminations | REC |
| Notes | Most LAN8720 modules share the clock pin (nINT/REFCLKO) with the PHY strap; follow the module schematic | REC |

```text
LAN8720A TXD0 ── GPIO19        LAN8720A RXD0 ── GPIO25
LAN8720A TXD1 ── GPIO22        LAN8720A RXD1 ── GPIO26
LAN8720A TX_EN ─ GPIO21        LAN8720A CRS_DV ─ GPIO27
LAN8720A MDC ─── GPIO23        LAN8720A MDIO ── GPIO18
LAN8720A REFCLK ─ GPIO0        (reloj de 50 MHz)
LAN8720A VCC ─── 3,3 V         LAN8720A GND ── GND
```

> ⚠️ With RMII Ethernet enabled, all those GPIOs become **reserved** by the
> firmware (`/api/v1/system` → `reserved_pins`) and do not appear as available in the web UI.
> See §12.

### 11.2 W5500 (SPI)

| Item | Value / Detail | Source |
|----------|-----------------|--------|
| Board | ESP32-S3 (`SEMA_NATIVE_ETH = 0`); W5500 uses ESP-IDF driver | REPO |
| Interface | SPI (dedicated peripheral, `SEMA_ETH_SPI_HOST = 2` on S3) | REPO |
| SCK / MISO / MOSI | 18 / 19 / 21 (config: `ethernet.sck` / `miso` / `mosi`) | REPO |
| CS | `ethernet.cs`, default **5** (`SEMA_CS_ETHERNET_W5500`) | REPO |
| RST | `ethernet.rst`, default **−1** (no GPIO reset) | REPO |
| IRQ | `ethernet.irq`, default **4** (`−1` = polling) | REPO |
| Voltage | 3.3 V (W5500 modules typically tolerate 5 V on VCC but logic is 3.3 V) | REPO / REC |
| Crystal | 25 MHz on the module | REC |
| RJ45 | Jack with integrated magnetics | REC |
| Capacitor | 100 nF + 10 µF decoupling | REC |

```text
W5500 SCS  ── GPIO5   (cs)
W5500 SCK  ── GPIO18  (sck)
W5500 MOSI ── GPIO21  (mosi)
W5500 MISO ── GPIO19  (miso)
W5500 INT  ── GPIO4   (irq, si se usa)
W5500 RST  ── (sin GPIO por defecto)
W5500 VCC  ── 3,3 V   ·  W5500 GND ── GND
```

## 12. Pins, shared buses and conflicts

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Shared SPI bus (WROOM/WROOM32U) | SCK = 14 · MISO = 12 · MOSI = 15 (`SPI.begin(...)` in `SemaCore::setup()`) | REPO |
| Shared SPI bus (S3) | SCK = 12 · MISO = 13 · MOSI = 11 | REPO |
| microSD (SPI) | CS = `SEMA_PIN_SD_CS` = 4 | REPO |
| LoRa (SPI) | CS = 10 | REPO |
| W5500 (SPI, S3) | CS = 5 | REPO |
| Pins reserved at boot | Those of the SPI bus + those of RMII (if native Ethernet is enabled) + those of the configured MCP23S17 | REPO |
| Pin selector | Only GPIO 1…39; pins occupied by point-to-point function (analog, RX/TX) are marked as occupied | REPO |

Discrepancies detected between `docs/PINES-POR-BOARD.md` and the code:

| Data | Document | Code | Comment |
|------|-----------|--------|------------|
| LoRa RST | 14 (web defaults) | `SEMA_PIN_LORA_RST = 32` with fixed pins | With `SEMA_PINS_FROM_FILE=0` the config default applies (14); with `=1` the HwProfile takes precedence (32) |
| LoRa CS | 10 | 10 | Matches |
| Zigbee RX/TX | 18 / 19 | 18 / 19 | Matches (`PINES-POR-BOARD.md` §3) |
| Ethernet W5500 sck/miso/mosi | 18 / 19 / 21 | 18 / 19 / 21 | Matches |
| SD SPI (CS/MOSI/MISO/SCK) | 4 / 23 / 19 / 18 | `sd_cs = 4`; MOSI/MISO/SCK = SPI bus (15/12/14 on WROOM) | The doc lists 23/19/18 (VSPI); the code uses the `SEMA_SPI_*` bus |

Documented real conflicts (WROOM with RMII):

| Bus / function | Pins | Status |
|---------------|-------|--------|
| I²C (SDA/SCL) | 21 / 22 | ⚠️ conflicts with RMII (TX_EN = 21, TXD1 = 22) |
| VSPI (SCK/MISO/MOSI) | 18 / 19 / 23 | ⚠️ conflicts with RMII (MDIO, TXD0, MDC) |
| HSPI (SCK/MISO/MOSI) | 14 / 12 / 13 | ⚠️ MOSI = 13 conflicts with RMII RX_ER |
| Free pins with RMII | 2, 4, 5, 12, 14, 15, 16, 17, 32, 33 (34/35/36/39 input only) | REPO |

> Operational conclusion: if you use **LAN8720A via RMII** on WROOM, move the I²C to pins
> free (e.g. SDA = 16, SCL = 17) and avoid LoRa/SD via standard SPI, or switch to
> **ESP32-S3 + W5500**, where the W5500's dedicated SPI does not conflict with the LoRa/SD bus.

## 13. Digital outputs, relays, and expanders

| Element | Value / Detail | Source |
|----------|-----------------|--------|
| Definition | array `gpio[]` (`GpioSpec`): `id`, `pin`, `mode`, `initial`, `expander_addr` | REPO |
| Modes | `output`, `input`, `input_pullup`, `input_pulldown` | REPO |
| API | `GET /api/v1/gpio` (status) · `POST /api/v1/gpio` `{"pin":N,"value":0|1}` | REPO |
| I²C expander | MCP23017 (`Adafruit_MCP23X17`), pins 0–15, address 0x20–0x27 | REPO |
| SPI expander | MCP23S17 (config `mcp23s17_cs` + `mcp23s17_pins[16]`) | REPO (configuration) |
| Shift registers | 74HC595 (output) / 74HC165 (input), `SEMA_USE_SHIFT` **disabled** by default | REPO |
| Relay | Module with transistor + optocoupler; the coil **never** to GPIO | REPO (previous page) / REC |
| Flyback diode | 1N4148/1N4007 in parallel with the coil if you drive the relay with your own transistor | REC |
| Indicator LED | Current-limiting resistor of 220–470 Ω | REC |

The electrical detail, output types, and automation are in
[Actuators and outputs](Actuadores-y-Salidas.md) and
[I/O expanders](Expansores-de-entrada-salida.md).

## 14. General map

```mermaid
flowchart TB
    ESP["ESP32 (3,3 V)"]
    ESP --> I2C["I²C: BME280, SHT40, SHT31, AHT20, BH1750, VEML6075, SCD30, SGP30, AS3935, ADS1115"]
    ESP --> OW["1-Wire: DS18B20 (GPIO4, pull-up 4,7 kΩ)"]
    ESP --> ADC["ADC: batería (GPIO34, divisor 11:1), CO, SOLAR"]
    ESP --> PCNT["PCNT: pluviómetro, anemómetro"]
    ESP --> VANE["ADC: veleta WH-SP-WD (Rpull 10 kΩ)"]
    ESP --> UART["UART: PMS5003 (9600 8N1)"]
    ESP --> RS485["RS485 aislado: TD501D485H"]
    ESP --> CAN["CAN: SN65HVD23X"]
    ESP --> SPI["SPI: LoRa SX1262 (CS10), microSD (CS4)"]
    ESP --> ETH["Ethernet: LAN8720A RMII / W5500 SPI"]
    ESP --> ZIG["UART: RF-BM-2652P2 (Zigbee)"]
    ESP --> OUT["GPIO: relés y salidas"]
    OUT --> MCP["MCP23017 I²C (16 GPIO)"]
    OUT --> SH["74HC595 (8 salidas por chip)"]
```

---

## 15. Custom PCB — W5500 SPI Ethernet (v1.115.0)

New hardware variant for classic ESP32 (WROOM-32, 4 MB) with **W5500 via SPI** instead of LAN8720A RMII. Profile: `BOARD_ESP32_WROOM_W5500`, env `esp32-wroom-w5500`.

### 15.1 Complete pin map

| Function | Pin ESP32 | Type | Component | Notes |
|---------|-----------|------|------------|-------|
| I²C SDA | GPIO 21 | GPIO | BME280, SHT40, BH1750, AHT20 | Shared bus, pull-up 4.7 kΩ |
| I²C SCL | GPIO 22 | GPIO | BME280, SHT40, BH1750, AHT20 | Shared bus, pull-up 4.7 kΩ |
| OneWire | GPIO 27 | GPIO | DS18B20 (soil) | Pull-up 4.7 kΩ |
| MQ-7 CO | GPIO 34 | ADC1_CH6 | Input only (input only) | CO sensor |
| S12SD UV | GPIO 35 | ADC1_CH7 | Input only | Analog UV sensor |
| Battery | GPIO 36 | ADC1_CH0 | Input only + divider 11:1 | 12V measurement |
| PMS5003 TX | GPIO 15 | GPIO | UART2 TX | PM2.5/PM10 sensor |
| PMS5003 RX | GPIO 2 | GPIO | UART2 RX | PM2.5/PM10 sensor |
| Wind Speed | GPIO 36 | PCNT / ADC | WH-SP-WS01 | Shared with battery (configure one) |
| Wind Dir | GPIO 26 | ADC2_CH9 | WH-SP-WD | ADC2 (caution: WiFi uses ADC2) |
| Rain Gauge | GPIO 25 | PCNT / EXT0 | WH-SP-RG | Wake source deep sleep |
| W5500 CS | GPIO 15 | GPIO | VSPI CS | Chip Select Ethernet |
| W5500 SCK | GPIO 18 | GPIO | VSPI CLK | Clock SPI |
| W5500 MISO | GPIO 19 | GPIO | VSPI Q (MISO) | MISO |
| W5500 MOSI | GPIO 23 | GPIO | VSPI D (MOSI) | MOSI |
| W5500 IRQ | GPIO 4 | GPIO | Interrupt | Ethernet interrupt |
| W5500 RST | GPIO 5 | GPIO | Reset | Reset W5500 |
| SD CS | GPIO 4 | GPIO | Shared SPI | **Conflict**: shared with W5500 IRQ |
| LoRa CS | GPIO 5 | GPIO | Shared SPI | **Conflict**: shared with W5500 RST |

### 15.2 Connection diagram

```mermaid
flowchart LR
    subgraph ESP32["ESP32 DevKit V1 (WROOM-32, 4 MB)"]
        direction TB
        I2C["I²C Bus<br/>SDA=21 · SCL=22"]
        ONEW["OneWire<br/>DS18B20=27"]
        ADC["ADC<br/>MQ-7 CO=34<br/>S12SD UV=35<br/>Batería=36"]
        UART["UART2<br/>PMS5003 TX=15 · RX=2"]
        PCNT["PCNT/ADC<br/>Wind Speed=36 (PCNT)<br/>Wind Dir=26 (ADC)"]
        EXT0["EXT0 Wake<br/>Rain Gauge=25"]
        SPI_ETH["VSPI (SPI2_HOST)<br/>W5500 Ethernet"]
        SPI_SD["SPI Compartido<br/>microSD"]
        SPI_LORA["SPI Compartido<br/>LoRa SX1262"]
    end

    subgraph W5500["W5500 Ethernet (SPI)"]
        CS["CS=15"]
        SCK["SCK=18"]
        MISO["MISO=19"]
        MOSI["MOSI=23"]
        IRQ["IRQ=4"]
        RST["RST=5"]
    end

    subgraph SD["microSD Card"]
        SD_CS["CS=4"]
    end

    subgraph LORA["LoRa SX1262"]
        LORA_CS["CS=5"]
    end

    I2C -->|Sensors: BME280, SHT40,<br/>BH1750, AHT20| SENSORS
    ONEW -->|Soil Temp| DS18B20
    ADC -->|Gas / UV / Battery| GAS_UV_BATT
    UART -->|PM2.5/PM10| PMS5003
    PCNT -->|Anemómetro / Veleta| WIND
    EXT0 -->|Pluviómetro| RAIN
    SPI_ETH -->|ETH.begin()| W5500
    W5500 -->|CS/SCK/MISO/MOSI/IRQ/RST| ETH_PHY
    SD -->|SPI shared| SD_CS
    LORA -->|SPI shared| LORA_CS
```

### 15.3 Known Pin Conflicts

⚠️ **Physical PCB Conflicts** (require resolution in board design):

| Pin | Conflict | Recommended Solution |
|-----|-----------|---------------------|
| GPIO 4 | SD CS = W5500 IRQ | Use separate pins on PCB; SD on GPIO 2 or GPIO 13 |
| GPIO 5 | LoRa CS = W5500 RST | Use separate pins; LoRa RST on GPIO 32, CS on GPIO 10 |
| GPIO 36 | Wind Speed = Battery ADC | Configure only one; Wind Speed uses PCNT, Battery uses ADC |

### 15.4 Configuration in `platformio.ini`

```ini
[env:esp32-wroom-w5500]
extends = env:base
board = esp32doit-devkit-v1
board_upload.flash_size = 4MB
board_build.partitions = partitions_4mb.csv
build_flags =
    -D SEMA_FW_VERSION="1.117.0"
    -D SEMA_HW_VERSION="rev0"
    -D SEMA_CONFIG_SCHEMA_VERSION=1
    -D SEMA_PROTOCOL_VERSION=1
    -D BOARD_ESP32_WROOM_W5500
    -D SEMA_USE_ETHERNET=1
    -D SEMA_ETH_PHY_W5500=1
    -D SEMA_NATIVE_ETH=0
    -D SEMA_ETH_SPI_HOST=1
    -D SEMA_ETH_SPI_CS=15
    -D SEMA_ETH_SPI_SCK=18
    -D SEMA_ETH_SPI_MISO=19
    -D SEMA_ETH_SPI_MOSI=23
    -D SEMA_ETH_SPI_IRQ=4
    -D SEMA_ETH_SPI_RST=5
    -D SEMA_USE_LORA=1
    -D SEMA_USE_MODBUS=1
    -D SEMA_MODBUS_ISOLATED=1
    -D SEMA_USE_CAN=1
    -D SEMA_USE_ZIGBEE=1
    -D SEMA_USE_MESH_ESPNOW=1
    -D SEMA_PINS_FROM_FILE=0
```

### 15.5 Granular feature flags

```ini
; Sensores específicos
-D SEMA_USE_SENSOR_UV_ANALOG=1
-D SEMA_USE_SENSOR_PCNT=1
-D SEMA_USE_SENSOR_PMS5003=1
-D SEMA_USE_SENSOR_MQ7=1
-D SEMA_USE_SENSOR_WIND=1
-D SEMA_USE_SENSOR_RAIN=1

; Publicadores meteorológicos (activar según necesidad)
-D SEMA_USE_WEATHER_WUNDERGROUND=1
-D SEMA_USE_WEATHER_WINDY=1
-D SEMA_USE_WEATHER_WEATHERCLOUD=1
-D SEMA_USE_WEATHER_OPENWEATHERMAP=1
-D SEMA_USE_WEATHER_THINGSPEAK=1
-D SEMA_USE_WEATHER_BLYNK=1
-D SEMA_USE_WEATHER_INFLUXDB=1
```

---

## See also
