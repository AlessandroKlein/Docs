---
tags:
  - sema
  - bom
  - materials
---

# Materials (BOM)

> **Type:** Reference | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Complete BOM by blocks to build a SEMA station, with real references from the
repo. Each row indicates whether the component is **mandatory** (minimum for a
PlatformIO environment to boot and publish measurements) or **optional** (enables
a concrete function). Models and library versions come from `platformio.ini`; pins
and transceivers, from `include/hw/HwProfile.hpp` and `include/core/BoardProfile.hpp`;
instruments, from the `README.md` (sections 12–37).

## 1. Core (mandatory)

| Component | Reference / Value | Qty | Env / Note | Source |
|-----------|-------------------|-----|--------------|--------|
| ESP32 board | `esp32doit-devkit-v1` (ESP32-WROOM, 4 MB) | 1 | **Default** PlatformIO env; native Ethernet MAC | REPO (`platformio.ini`) |
| — S3 alternative | `esp32-s3-devkitc-1` (8 MB) | 1 | For W5500 via SPI + FSPI free for LoRa/SD | REPO (`platformio.ini`) |
| — PCB alternative | `esp32-wroom-32u` (16 MB, `board = esp32dev`) | 1 | Future PCB, `SEMA_PINS_FROM_FILE=1`, fixed pins | REPO (`platformio.ini`) |
| 5 V supply | 5 V / 2 A with matching connector (micro-USB or USB-C) | 1 | Powers board and 5 V modules | REC |
| USB data cable | micro-USB or USB-C per board | 1 | Flashing and bench power | REC |
| Protoboard or PCB | 830 pts or custom board | 1 | Prototype assembly | REC |
| 3.3 V regulator | DC/DC 3.3 V module ≥ 1 A | 1 | Only if powering from battery instead of USB | REC |
| 12 V supply | 12 V ≥ 2 A (or 12 V battery + charger) | 1 | For battery divider and 12 V loads | REC |

## 2. Sensors (all optional, enabled in `sensors[]`)

| Component | Interface | Address | Typical Qty | Note | Source |
|-----------|-----------|---------|-------------|------|--------|
| BME280 | I²C | 0x76 / 0x77 | 1 | Temp, humidity, pressure (`EXT` in default catalog) | REPO |
| SHT40 | I²C | 0x44 | 1 | Temp, humidity (`INT` by default) | REPO |
| SHT31 | I²C | 0x44 | 0–1 | Alternative to SHT40 | REPO |
| AHT20 | I²C | 0x38 | 0–1 | Budget alternative (`AUX` by default) | REPO |
| BMP280 | I²C | 0x76 | 0–1 | Pressure and temp only | REPO |
| BH1750 | I²C | 0x23 | 1 | Illuminance in lux (`LUX` by default) | REPO |
| VEML6075 | I²C | 0x10 | 0–1 | UVA, UVB, UV index | REPO |
| SCD30 | I²C | 0x61 | 0–1 | CO₂ NDIR, temp, humidity | REPO |
| SGP30 | I²C | 0x58 | 0–1 | eCO₂, TVOC (air quality) | REPO |
| AS3935 | I²C | 0x03 | 0–1 | Lightning detector; ideally with own antenna | REPO |
| ADS1115 | I²C | 0x48 | 0–2 | External 16-bit ADC; config uses `pin` = channel A0–A3 | REPO |
| DS18B20 | 1-Wire | Own ROM | 1–N | Temp probes; multiple per bus (`SOIL` by default) | REPO |
| PMS5003 | UART | — | 0–1 | PM1/PM2.5/PM10 | REPO |
| Anemometer **WH-SP-WS01** | PCNT | — | 0–1 | Wind speed (pulses) | REPO (README §19) |
| Wind vane **WH-SP-WD** | ADC | — | 0–1 | Wind direction (resistor network) | REPO (README §19) |
| Rain gauge **WH-SP-RG** | PCNT | — | 0–1 | Rain (pulses) | REPO (README §20) |
| Analog CO sensor | ADC | — | 0–1 | `model = "CO"` (MQ-7, MICS-5524, ZE07-CO, 3-ULPSM-CO 968-001) | REPO (README §18) |
| Pyranometer / solar sensor | ADC or ADS1115 | — | 0–1 | `model = "SOLAR"` | REPO (README §21) |
| Capacitive soil sensor v1.2 | ADC or ADS1115 | — | 0–1 | Soil moisture (README §22) | REPO (README §22) |
| Rain sensor (rain/no rain) | Digital | — | 0–1 | Input in `gpio[]` or MCP23017 | REPO (README §26) |

## 3. Passives and Protections

| Component | Value | Qty | Use | Source |
|-----------|-------|-----|-----|--------|
| Resistor | 4.7 kΩ | 1 | 1-Wire bus pull-up (DS18B20), mandatory | REPO (README §12) |
| Resistor | 4.7 kΩ | 2 (+2 per extra I²C device) | SDA/SCL pull-up to 3.3 V | REPO/REC |
| Resistor | 10 kΩ | 2 | Anemometer and wind vane pull-up (one per line) | REPO (README §19) |
| Resistor | 100 kΩ | 1 | Battery divider R1 | NOT VERIF. (repo fixes factor 11.0, not values) |
| Resistor | 10 kΩ | 1 | Battery divider R2 | NOT VERIF. (same) |
| Resistor | 120 Ω | 2 | RS485 bus termination (both ends) | REC |
| Resistor | 120 Ω | 2 | CAN bus termination (both ends) | REC |
| Resistor | 220–470 Ω | 1 per LED | LED indicator current limiting | REC |
| Resistor | 680 Ω | 2 | RS485 bias (polarizing) if no node provides it | REC |
| Ceramic capacitor | 100 nF | 1 per device | VDD–GND decoupling per chip | REC |
| Polyester capacitor | 100 nF | 1 | Anemometer line filter (`DATA`→GND) | REPO (README §19) |
| Capacitor | 1 µF | 1 | Wind vane line filter (`DATA`→GND) | REPO (README §19) |
| Electrolytic capacitor | 10 µF | 1 per module | Bulk near radio (LoRa/Zigbee) and Ethernet modules | REC |
| Diode | 1N4148 / 1N4007 | 1 per coil | Relay flyback (with own transistor) | REC |
| TVS diode | SMBJ 6.8CA or similar | 2 | A/B protection on RS485 and CANH/CANL | REC |
| Fuse | 2 A (glass or resettable) | 1 | Battery input protection | REC |
| Terminal block | 2.54 mm or 3.5 mm | per install | Field sensor connections | REC |
| Dupont/jumper cable | M-F and F-F | 1 set | Prototyping | REC |
| Shielded cable | 2–4 conductors | per distance | Long runs of 1-Wire, RS485, pulses | REC |
| IP65 conduit box | — | 1 | Outdoor enclosure with cable glands | REC |

## 4. Actuators and Outputs

| Component | Reference / Value | Qty | Note | Source |
|-----------|-------------------|-----|------|--------|
| Relay module | 1, 2, 4, or 8 ch, with optocoupler and transistor | 1 | Digital outputs; `gpio[].mode = "output"` | REPO |
| **MCP23017** | I²C 16 GPIO expander | 0–1 | `gpio[].expander_addr` = address (0x20 = 32 decimal); library `Adafruit MCP23X17@^2.3.0` | REPO |
| **MCP23S17** | SPI 16 GPIO expander | 0–8 per profile | Base driver with IRQ/multi-chip; `mcp23s17_cs` + modes/addresses per design | BASE |
| **74HC595** | 8-output shift register | 0–N | Requires `SEMA_USE_SHIFT=1`, **not** enabled in default envs | REPO |
| **74HC165** | 8-input shift register | 0–N | Same | REPO |
| **MAX14830** | UART expander via SPI (4 ports) | 0–1 | Only CS configured (`spi_expanders[]`); no driver uses it | REPO |
| **SC18IS602B** | I²C expander via SPI | 0–1 | Same | REPO |
| ULN2803A | 8-channel Darlington array | 0–1 | Alternative to relay module for low-voltage loads | REC |
| Logic-level MOSFET | IRLZ44N / AO3400 | 0–N | DC load switching (LED strips, 12 V pumps) | REC |
| Solid-state relay | SSR 3–32 VDC input | 0–N | Silent, no mechanical wear | REC |
| Actuator supply | 5 V / 12 V / 220 V per actuator | 1 | External supply separate from logic | REC |

## 5. Buses and Communications

| Component | Exact Reference | Bus | Qty | Firmware State | Source |
|-----------|-----------------|-----|-----|----------------|--------|
| Isolated RS485 transceiver | **TD501D485H** | RS485/Modbus RTU | 1 | `SEMA_MODBUS_ISOLATED=1` (default); uses `modbus.rx/tx/de_re` | REPO (`HwProfile.hpp`) |
| Non-isolated RS485 transceiver | **SN65HVD75DR** | RS485/Modbus RTU | 1 | `SEMA_MODBUS_ISOLATED=0` | REPO (`HwProfile.hpp`) |
| CAN transceiver | **SN65HVD23X** family (3.3 V) | CAN/TWAI | 1 | `SEMA_USE_CAN=1`; `can.tx/rx`, 500 kbps default | REPO (README §25) |
| LoRa module | **SX1262PATR8-GC** (Silicontra, SX1262) | SPI | 1 | `SEMA_USE_LORA=1`; CS/RST/DIO1/BUSY, 915 MHz default | REPO |
| LoRa antenna | 915 MHz (or 868 MHz) with module connector | — | 1 | **Never power module without antenna** | REC |
| Zigbee module | **RF-BM-2652P2** (CC2652P2, ZNP firmware) | UART | 1 | `SEMA_USE_ZIGBEE=1`; 115200 baud default | REPO (README §35) |
| Native Ethernet PHY | **LAN8720A** | RMII | 1 | `SEMA_NATIVE_ETH=1` (WROOM/WROOM32U); MDC 23 / MDIO 18, PHY addr 1 | REPO |
| SPI Ethernet module | **W5500** | SPI | 1 | `SEMA_NATIVE_ETH=0` (S3); CS 5, IRQ 4 | REPO |
| RJ45 jack | With integrated magnetics | — | 1 | For LAN8720A or W5500 | REC |
| microSD | SPI reader module + card | SPI | 0–1 | `storage.sd_enabled` + `storage.sd_cs` (CS 4); stores history | REPO |
| UTP cable + connectors | Cat 5e/6, RJ45 | — | per run | Ethernet | REC |

> `SN65HVD23X` is the family named in README §25 for **CAN**; `SN65HVD75DR` is an
> **RS485** transceiver. They are not interchangeable.

## 6. Energy (optional)

| Component | Value / Reference | Qty | Note | Source |
|-----------|-------------------|-----|------|--------|
| Solar panel | 12 V, power per consumption | 1 | README §36: panel → controller → battery → SEMA | REPO |
| Solar charge controller | PWM or MPPT for 12 V | 1 | Protects battery | REC |
| Battery | 12 V (lead-acid or LiFePO4) | 1 | Voltage measured via 11:1 divider | REPO |
| DC/DC 5 V | Buck 12 V→5 V ≥ 2 A | 1 | Powers board and 5 V peripherals | REC |
| DC/DC 3.3 V | Buck 12 V→3.3 V ≥ 1 A | 1 | Alternative supply without USB | REC |
| Current sensor | INA219 / shunt + ADS1115 | 0–1 | For current magnitudes mentioned in README §36 (no specific driver) | REC |

> README §36 lists battery/panel voltage/current/power, but firmware only has
> drivers for **voltage** (`ADC`) and external ADC: current and power remain as
> derived measures or pending.

## 7. Tools

| Tool | Use | Source |
|------|-----|--------|
| Multimeter | Verify 3.3 V/5 V, continuity, pull-up resistance, consumption | REC |
| Logic analyzer (or `/api/v1/diagnostics`) | Debug I²C/SPI/UART | REC |
| Oscilloscope (desirable) | Verify PWM, PCNT edges, RS485/CAN bus quality | REC |
| Soldering station + solder | PCB and module assembly | REC |
| Cutter and stripper | Field cables | REC |
| PC with PlatformIO | Compile and flash `platformio.ini` environments | REPO |
| Adjustable bench supply | Test consumption and battery divider | REC |

## 8. Software Dependencies (pinned by `platformio.ini`)

| Library | Version | Use | Source |
|---------|---------|-----|--------|
| `bblanchon/ArduinoJson` | ^6.21.5 | Config, API, events | REPO |
| `adafruit/Adafruit BME280 Library` | ^2.2.2 | BME280 | REPO |
| `adafruit/Adafruit Unified Sensor` | ^1.1.14 | Adafruit sensor base | REPO |
| `adafruit/Adafruit BusIO` | ^1.14.5 | Common I²C/SPI | REPO |
| `adafruit/Adafruit MCP23017 Arduino Library` | ^2.3.0 | MCP23017 | REPO |
| `adafruit/Adafruit SHT4x Library` | ^1.0.0 | SHT40 | REPO |
| `adafruit/Adafruit SHT31 Library` | ^2.2.0 | SHT31 | REPO |
| `adafruit/Adafruit AHTx0` | ^2.0.0 | AHT20 | REPO |
| `adafruit/Adafruit BMP280 Library` | ^2.6.7 | BMP280 | REPO |
| `adafruit/Adafruit VEML6075 Library` | ^2.0.0 | VEML6075 | REPO |
| `adafruit/Adafruit SCD30` | ^1.0.6 | SCD30 | REPO |
| `adafruit/Adafruit SGP30 Sensor` | ^2.0.0 | SGP30 | REPO |
| `adafruit/Adafruit ADS1X15` | ^2.0.0 | ADS1115 | REPO |
| `adafruit/Adafruit PM25 AQI Sensor` | ^1.0.6 | PMS5003 | REPO |
| `sparkfun/SparkFun AS3935 Lightning Detector Arduino Library` | ^1.4.9 | AS3935 | REPO |
| `paulstoffregen/OneWire` | ^2.3.7 | 1-Wire bus | REPO |
| `milesburton/DallasTemperature` | ^3.9.1 | DS18B20 | REPO |
| `knolleary/PubSubClient` | ^2.8 | MQTT | REPO |
| `links2004/WebSockets` | ^2.4.1 | Dashboard WebSocket | REPO |
| `4-20ma/ModbusMaster` | ^2.0.1 | Modbus RTU | REPO |
| `jgromes/RadioLib` | ^6.0.0 | LoRa SX1262 | REPO |

## 9. What's Mandatory and What's Not

| Block | Mandatory? | Why |
|-------|------------|-----|
| ESP32 board + supply + USB cable | **Yes** | No board = no firmware; PlatformIO needs cable to flash |
| At least one sensor | **Yes, for data** | With empty `sensors[]` default catalog of 6 sensors registers, but if hardware not connected none is `healthy` and nothing publishes |
| 1-Wire 4.7 kΩ pull-up | **Yes, if using DS18B20** | Without pull-up 1-Wire bus doesn't work (README §12) |
| Battery divider | **Only for battery measurement** | `BATT` is in default catalog; without divider reading is meaningless |
| I²C pull-ups | **Yes, if module lacks them** | Bus won't start without pull-ups |
| Wind station + rain gauge | No | Enable `wind_*` and `rain` |
| Radio modules (LoRa, Zigbee) | No | Can compile but remain unused |
| Ethernet | No | Station works on WiFi without Ethernet |
| MCP23017 / MCP23S17 / 74HC595 / 74HC165 | No | Only if you need more GPIOs than available |
| Relay module + loads | No | Only if there's something to actuate |
| Solar panel, controller, battery | No | Only for autonomous operation |
| microSD | **Optional** | Only needed with `storage.backend="sd"`; `littlefs` and `flash` backends keep history in internal memory. CS and SPI bus depend on profile |

---

## See Also

- [Hardware and Connections](Hardware-y-Conexiones.md) · [Sensors](Sensores.md) ·
  [Actuators and Outputs](Actuadores-y-Salidas.md) · [Pin Guide](Guia-de-pines.md)
- [Buses and Peripherals](Buses-y-perifericos.md) ·
  [I/O Expanders](Expansores-de-entrada-salida.md) ·
  [Compatibility](Compatibilidad.md)
- [Energy and Consumption](Energia-y-consumo.md) · [Installation and Maintenance](Instalacion-y-mantenimiento.md)