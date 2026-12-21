---
tags:
  - esp32-base
  - rtc
---

# RTC

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

`base::RtcManager` implements I²C, SPI, and 3-wire clocks with native bit-banged drivers;
it does not add an external RTC dependency.

## Models and Flags

| `RtcType` | Bus | Flag |
|---|---|---|
| `DS3231_I2C` | I²C, default address `0x68` | `BASE_USE_RTC_DS3231` |
| `DS3234_SPI` | SPI | `BASE_USE_RTC_DS3234` |
| `PCF2129_SPI` | SPI; also PCF2127 | `BASE_USE_RTC_PCF2129` |
| `DS1305_SPI` | SPI; also DS1306 | `BASE_USE_RTC_DS1305` |
| `DS1302_SPI` | 3-wire RST/CLK/DAT | `BASE_USE_RTC_DS1302` |
| `NONE` | No RTC | All off |

All are disabled by default. `SemaCore` includes the manager and exposes `rtc()` when at
least one is active.

## `RtcConfig`

```cpp
RtcType type = RtcType::NONE;
bool enabled = false;
uint8_t csPin = 0;
uint8_t spiMode = 0;
uint32_t spiClock = 1000000;
uint8_t i2cAddress = 0x68;
uint8_t rstPin = 0;
uint8_t clkPin = 0;
uint8_t datPin = 0;
bool useTemperatureComp = false;
bool useTrickleCharge = false;
bool enableAlarm = false;
uint8_t alarmPin = 0;
```

The general `Config` contains `RtcConfig rtc`. Choose SPI mode and clock according to the
datasheet: the header comments indicate up to 4 MHz for DS3234 and 1 MHz for PCF2129; do not
use the default as electrical validation.

## API

```cpp
void apply(const RtcConfig& cfg);
bool begin();
bool setTime(time_t epoch);
time_t getTime();
float getTemperature();
bool setAlarm(time_t epoch, uint8_t match);
void disableAlarm();
bool isRunning() const;
const RtcConfig& config() const;
bool ready() const;
```

- `apply()` saves the configuration; `begin()` initializes the selected model.
- `setTime()`/`getTime()` use `time_t` epoch.
- `getTemperature()` applies to DS3231, DS3234, and PCF2129; it is not a universal capability.
- `setAlarm()` uses `match`: 0=second, 1=minute, 2=hour, 3=day.
- `ready()` reports successful initialization; it does not by itself prove battery or accuracy.

## DS3231 Example

```cpp
base::RtcConfig cfg;
cfg.type = base::RtcType::DS3231_I2C;
cfg.enabled = true;
cfg.i2cAddress = 0x68;

base::SemaCore::instance().rtc().apply(cfg);
bool ok = base::SemaCore::instance().rtc().begin();
```

In a normal application, configuration is loaded from `Config` and `SemaCore::applyRtc()`
performs the corresponding application.

## Hardware Validation

Check address, logic level, pull-ups, separate CS, battery, drift, and alarms with the actual
chip. Compiling a flag does not demonstrate that the clock is present or that it retains time.

See [Hardware and Pins](Hardware-y-pines.md) and [API and Modules](API-y-modulos.md).
