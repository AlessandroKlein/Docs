---
tags:
  - esp32-base
  - adc
---

# SPI ADC

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

`base::AdcSpiManager` handles eight-channel external ADCs over SPI.

## Models

| `AdcSpiType` | Resolution | Channels | Flag |
|---|---:|---:|---|
| `MCP3008` | 10 bits (0…1023) | 0…7 | `BASE_USE_MCP3008` |
| `MCP3208` | 12 bits (0…4095) | 0…7 | `BASE_USE_MCP3208` |
| `NONE` | — | — | Both off |

`SemaCore::adcSpi()` and `applyAdcSpi()` are available when one of the flags is active.

## Configuration

```cpp
struct AdcSpiConfig {
  AdcSpiType type = AdcSpiType::NONE;
  bool enabled = false;
  uint8_t csPin = 0;
  uint32_t spiClock = 1000000;
  uint8_t channels[8] = {0};
  float vref = 3.3f;
};
```

`channels[i]=1` marks channel i as used. `csPin=0` means not configured.
The header comment documents reference maximum clocks of 3.6 MHz for both chips; check the
supply voltage and datasheet before increasing it.

## API

```cpp
void apply(const AdcSpiConfig& cfg);
int16_t readChannel(uint8_t channel);
float readVoltage(uint8_t channel);
const AdcSpiConfig& config() const;
bool ready() const;
```

`readChannel()` returns the converter's raw value. `readVoltage()` uses the configured
reference and the model's resolution. A negative value or a `ready_=false` state must be
treated as an invalid reading, not as physical zero.

## Example

```cpp
base::AdcSpiConfig cfg;
cfg.type = base::AdcSpiType::MCP3208;
cfg.enabled = true;
cfg.csPin = 5;
cfg.vref = 3.3f;
cfg.channels[0] = 1;

auto& adc = base::SemaCore::instance().adcSpi();
adc.apply(cfg);
int16_t raw = adc.readChannel(0);
float volts = adc.readVoltage(0);
```

In the normal flow, `Config.adcSpi` is applied with `SemaCore::applyAdcSpi()`.

## Hardware

SPI shares SCK/MISO/MOSI, but each device needs an independent CS. The analog reference,
input range, divider, noise source, and calibration are the design's responsibility. A
compiled or simulated reading does not replace measuring a known voltage.

See [Hardware and Pins](Hardware-y-pines.md) and [API and Modules](API-y-modulos.md).
