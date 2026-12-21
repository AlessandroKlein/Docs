# PCB v1 — Pin Review and Corrections (Toward v2 SMD)

> **Date:** 2026-11-14 · **Base:** ESP32 devkit v1 (WROOM, 4 MB) · **Firmware:** v1.104.0
>
> **Confirmed user hardware:** board uses **W5500 (SPI Ethernet, CS=GPIO5)** + **VSPI (SCK18/MOSI23/MISO19)** + **microSD (CS=GPIO4)** + **I2C (SDA21/SCL22)** + **UART (TX17/RX16)**. **Does NOT use native RMII Ethernet.** Base is an **ESP32 devkit v1** (WROOM module, 4 MB), not a WROOM-32U.

Review of your PCB v1 pin assignment against (a) ESP32-WROOM golden rules and (b) actual board reservations (VSPI bus for SD/W5500). **ERROR** items are blocking; **WARNING** work with limitations.

---

## 1. ESP32-WROOM Golden Rules Affecting Your Board

1. **ADC1 (GPIO32–39)** works with WiFi active. **ADC2** (GPIO 0, 2, 4, 12, 13,
   14, 15, 25, 26, 27) **cannot be read while WiFi is on** — readings return
   noise/0.
2. **GPIO34–39 are input-only** (no internal pull-up and **cannot "write"**).
   Good for ADC, pulses, or digital inputs, **not** for 1-Wire or outputs.
3. **Strapping pins (boot):** GPIO0 (boot mode), GPIO2 (must be HIGH at boot),
   GPIO5 (SDIO), GPIO12 (VDD_SDIO, must be LOW), GPIO15 (must be LOW at boot).
   Using them for other purposes can prevent boot.
4. **SPI bus (VSPI)** reserves **GPIO 18 (SCK) / 23 (MOSI) / 19 (MISO)** with two
   chip-selects: **GPIO5 = W5500** and **GPIO4 = microSD**.
5. **RMII Ethernet (LAN8720A) does NOT apply to this board**: W5500 via SPI is used.

> ⚠️ **Firmware finding (W5500 optional/planned):** `include/hw/HwProfile.hpp`
> for `BOARD_ESP32_WROOM` defines `SEMA_NATIVE_ETH 1` (LAN8720A RMII) and the
> LoRa/SD SPI bus on GPIO 14/12/15. **Your real board uses W5500 (SPI) on VSPI
> 18/19/23** (currently planned, optional per user). To enable it, must consolidate
> W5500 to shared SPI bus (Arduino Ethernet driver) or add a second SPI bus. See §8–§9.

---

## 2. Final Pin Map (v2 SMD, corrected 2026-11-14)

| # | Sensor | Pin v2 | Type | Status |
|---|--------|--------|------|--------|
| 1 | BH1750 (light) | SDA 21 / SCL 22 | I2C `0x23` | ✅ OK |
| 2 | MQ-7 (CO) | GPIO34 | ADC1_CH6 | ✅ OK (see §3 heater) |
| 3 | S12SD (UV) | GPIO35 | ADC1_CH7 | ✅ OK |
| 4 | PMS5003 (particles) | RX 16 / TX 17 / SET 33 / RESET 32 | UART | ✅ OK |
| 5 | DS18B20 (1-Wire) | **GPIO27** | 1-Wire | ✅ corrected (was always here) |
| 6 | WH-SP-RG (rain gauge) | **GPIO13** | PCNT (pulses) | ✅ OK |
| 7 | WH-SP-WS01 (anemometer) | **GPIO39** | PCNT (pulses, 3.3V/10k) | ✅ corrected (see §4) |
| 8 | WH-SP-WD (wind vane) | **GPIO14** | pulses/reed (3.3V/10k) | ⚠️ see §4 |
| 9 | CCS811-HDC1080 | SDA 21 / SCL 22 | I2C `0x5A`/`0x40` | ✅ OK |
| 10 | BME280 + AHT20 | SDA 21 / SCL 22 | I2C `0x76`/`0x38` | ✅ OK |

> **Free pins (user confirmed):** GPIO **25, 26, 12, 15, 2**
> (GPIO14 now used for wind vane).
> As reserves remain strapping GPIO12 (MTDI), GPIO15 (MTDO), and GPIO2
> (strapping + onboard LED) — only use if absolutely necessary. GPIO25/26 are
> ADC2 (unreadable with WiFi active); serve as general-purpose digital GPIO.

---

## 3. Specific Corrections (Detail)

### MQ-7 (carbon monoxide) — GPIO34
- ADC reading is fine, but **MQ-7 needs a 5 V heater** drawing ~1.4 A: don't
  power it from ESP32 3V3. Drive heater with MOSFET/transistor + control pin
  (not in your list: add it).
- Requires **24–48 h preheat** before calibration and has **logarithmic**
  response (not linear): use a calibration table, not linear `scale`.
- Load resistor (RL) forms divider with sensor's internal resistance; fix it
  (10k typical) and calibrate against reference gas.

### S12SD (UV) — GPIO35
- Analog output ~0.1 V per UV index (GUVA-S12SD). With 12-bit ADC and
  11 dB attenuation (0–3.3 V), `uv_index = raw * (3.3/4095) / 0.1`.
- GPIO35 is ADC1_CH7 (works with WiFi). Reference divider adjustable via
  `scale`/`offset` in config.

### PMS5003 (particles) — UART
- RX 16 / TX 17 (UART 3.3 V). SET (standby) on GPIO33, RESET on GPIO32.
- Requires stable supply (fan draws peaks); ~100 µF cap near module avoids
  resets.

### DS18B20 (1-Wire) — GPIO27 (not 14, not 37)
- 1-Wire is **bidirectional open-drain**: master must be able to pull line low.
  GPIO34–39 are input-only, so GPIO37 **doesn't work**.
- **GPIO27** is a general-purpose GPIO (not strapping, not input-only) and was
  the sensor's original pin. 4.7 kΩ pull-up to 3V3.

---

## 4. Wind: WS01 (anemometer) and vane (WD) — resolved 2026-11-14

User confirmed **all wind/rain elements powered at 3V3 with 10 kΩ resistor** →
they are **pulse sensors (reed/hall)**, not analog. Read via **PCNT**, not ADC.

1. **Anemometer WH-SP-WS01 → GPIO39**: read via **PCNT** (pulses). GPIO39 is
   input-only, which works for pulse counting. The 10 kΩ is the reed pull-up.
2. **Vane WH-SP-WD → GPIO14** (moved by user on new PCB): if pulse/reed, works
   on GPIO14. ⚠️ **Careful**: GPIO14 is **ADC2** (unreadable with WiFi active,
   see §1 rule 1) and also **JTAG TMS**. If vane is actually a **resistive
   divider (analog)**, GPIO14 won't work — would need an ADC1 (32–39). Confirm
   real module type before fabricating v2.

> In SEMA, `WH-SP-WS01` and `WH-SP-RG` are modeled as **PCNT** (pulse count)
> and `WH-SP-WD` as **PCNT** (if reed) — verify against actual datasheet.

---

## 5. Pin Budget (W5500 + VSPI)

| Resource | Pins | Status |
|----------|------|--------|
| SPI VSPI (SD + W5500) | 18 (SCK), 23 (MOSI), 19 (MISO) + CS4/CS5 | ✅ Used |
| I2C (all I2C sensors) | 21 (SDA), 22 (SCL) | ✅ Used |
| UART (PMS5003 + serial) | 16 (RX), 17 (TX) | ✅ Used |
| ADC1 (34, 35) | MQ-7, S12SD | ✅ Used |
| 1-Wire | 27 (DS18B20) | ✅ Used |
| PCNT | 13 (rain), 39 (anemometer), 14 (vane) | ✅ Used |
| Free | 25, 26, 12, 15, 2 | ✅ 5 pins |

---

## 6. v2 Design Recommendations (SMD)

1. **Single I2C bus** (SDA=GPIO21, SCL=GPIO22) with 4.7 kΩ pull-ups: BH1750
   `0x23`, BME280 `0x76`, AHT20 `0x38`, CCS811 `0x5A`, HDC1080 `0x40`.
2. **ADC inputs to exterior** (UV, CO, wind): series resistor (1k) + 0.1 µF
   cap to GND + TVS/ESD for discharge protection.
3. **Pulse sensors** (rain gauge GPIO13, anemometer if PCNT): 10k pull-up to
   3V3 + 1 µF cap to GND (debounce).
4. **MQ-7**: dedicated heater stage (MOSFET + control pin) and 5 V connector.
5. **DS18B20**: GPIO27 + 4.7 kΩ pull-up.
6. **Debug pins**: leave GPIO1/GPIO3 (UART0) free for serial log.
7. **Don't touch strapping** (GPIO2, GPIO12, GPIO15) unless no alternative.

---

## 7. Note on ESP32-P4 (New on List)

The **ESP32-P4 is RISC-V and has no WiFi/Bluetooth** (nor native Ethernet MAC):
used for edge-AI/HMI with lots of RAM/CPU and Ethernet via SPI (W5500). In SEMA
it's an **experimental** profile: local config web depends on WiFi, so P4 only
applies as compute/concentrator node with Ethernet. Env `esp32-p4` was
**disabled** in `platformio.ini`: installed platform `espressif32 7.1.3` lacks
P4 board and RISC-V core (requires `espressif32 ≥ 7.2`). Code already prepared
(`BOARD_ESP32_P4` in `HwProfile.hpp`).

---

## 8. Firmware Actions Derived from This Map

1. **W5500 Ethernet (optional):** user has it **planned but optional** — like
   every element, must be **enable/disable by end user** (even in PCB variant,
   where a customer may not need some element). `include/hw/HwProfile.hpp`
   defines `SEMA_NATIVE_ETH 1` (RMII) for `BOARD_ESP32_WROOM`. To enable W5500
   must **consolidate W5500 to shared VSPI bus** (Arduino Ethernet driver) or
   **add a second SPI bus**. See §9.
2. **Sensor pins** (if `SEMA_PINS_FROM_FILE=1` variant): DS18B20→27,
   rain→13, anemometer→39 (PCNT), vane→14 (PCNT/reed), S12SD→35, MQ-7→34,
   PMS5003→16/17/33/32.
3. **32 MB identity**: already fixed in v1.104.0 (`esp32-wroom32u-32mb`), but
   real board is devkit v1 (4 MB), not WROOM-32U — env `esp32-wroom-32u*`
   doesn't apply to this PCB.

## 9. User Firmware Requirements (2026-11-14)

1. **Elements enable/disable by end user** — even in PCB variant
   (`SEMA_PINS_FROM_FILE=1`): PCB fixes *pins*, but user decides *what elements
   to activate* from web (e.g., no LoRa or W5500 if not used). Today elements
   compile with `-D SEMA_USE_*` (compile time); missing a **runtime toggle**
   (NVS) for PCB.
2. **Pin modification ONLY in AP mode** — in modular variant
   (`SEMA_PINS_FROM_FILE=0`), pin editing must be allowed **only in AP mode**
   (enter by holding button N seconds), to avoid hardware damage or accidental
   config exposure.
3. **Reusable base repo** — extract to own repo (WiFi, Ethernet, pin config,
   config web, buses) **without** weather-station specifics, for
   `gh repo clone` → new project.