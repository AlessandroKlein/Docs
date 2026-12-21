---
tags:
  - esp32-base
  - gpio
---

# GPIO Expansion

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

This page covers the new MCP23S17 and cascaded 74HC165 capabilities. Base also includes
`GpioManager` for native/MCP23017 GPIO and other conditional expanders.

## 1. MCP23S17 over SPI

`Mcp23s17Manager` controls 16 pins (ports A/B), interrupts, and up to eight selectable chips.
The SPI bus must be initialized by `SemaCore`.

### Configuration

```cpp
struct Mcp23s17Config {
  uint8_t csPin = 0;
  uint8_t pinModes[16] = {0}; // 0=no usado, 1=salida, 2=entrada
  uint8_t intAPin = 0;
  uint8_t intBPin = 0;
  bool intMirror = true;
  bool intOpenDrain = false;
  bool intActiveLow = true;
  uint8_t spiAddresses[8] = {0};
  uint8_t chipCount = 1;
};
```

Hardware addresses A2:A1:A0 distinguish chips; `selectChip()` chooses index 0…7 before
operations. The `spiAddresses` table is part of the project configuration and must match
the wiring.

### API

```cpp
void apply(const Mcp23s17Config& cfg);
void pinMode(uint8_t pin, uint8_t mode);
void digitalWrite(uint8_t pin, uint8_t value);
int digitalRead(uint8_t pin) const;
void enableInterrupts(uint8_t port, uint16_t mask, uint8_t mode);
void disableInterrupts(uint8_t port);
uint16_t getInterruptFlags(uint8_t port);
void clearInterrupts(uint8_t port);
void selectChip(uint8_t chipIndex);
const Mcp23s17Config& config() const;
bool ready() const;
```

Interrupt `mode` uses `CHANGE`, `FALLING`, or `RISING`. The compile flags are
`BASE_USE_MCP23S17` and, for IRQ functions, `BASE_USE_MCP23S17_IRQ`.

`intMirror`, open-drain, and polarity must match the INTA/INTB circuit. Interrupt flags are
read and cleared explicitly; there is no implicit domain callback in the public signature.

## 2. 74HC595 and 74HC165

`ShiftRegisterManager` uses the configured SPI bus's DAT/CLK and one LATCH per device.

```cpp
struct ShiftRegisterConfig {
  String type = "74HC595"; // "74HC595" | "74HC165" | "74HC165_CASCADE"
  uint8_t latchPin = 0;
  uint8_t pinModes[8] = {0};
  uint8_t cascadeCount = 1; // 1…8
};
```

### API

```cpp
void apply(const std::vector<ShiftRegisterConfig>& cfg);
void writeByte(uint8_t value);
uint8_t readByte();
uint16_t readWord();
uint32_t readDword();
std::vector<uint8_t> readCascade();
bool configured() const;
bool hasOutput() const;
bool hasInput() const;
```

- `writeByte()` writes to the 74HC595s.
- `readByte()` reads the first 74HC165.
- `readWord()`/`readDword()` read 2/4 cascaded chips.
- `readCascade()` returns one byte per chip according to the configuration.
- `BASE_USE_SHIFT` enables the manager and `BASE_USE_74HC165_CASCADE` enables cascade capability.

In a cascade, DOUT from the last chip goes to the ESP32's MISO. RCLK (595) and SH/LD (165)
are not to be confused with SPI CS.

## 3. Other Expanders

| Manager | Function | Flag |
|---|---|---|
| `Pca9685Manager` | 16-channel I²C PWM | `BASE_USE_PCA9685` |
| `Pcf8574Manager` | 8/16-pin I²C GPIO | `BASE_USE_PCF8574` |
| `Sc16is752Manager` | Dual I²C UART | `BASE_USE_SC16IS752` |
| `Sc18is602bManager` | I²C→SPI bridge | `BASE_USE_SC18IS602B` |
| `Max14830Manager` | SPI UART | `BASE_USE_MAX14830` |
| `Tca9548aManager` | 8-channel I²C mux | `BASE_USE_TCA9548A` |
| `Ads1115Manager` | 16-bit I²C ADC | `BASE_USE_ADS1115` |

Each manager has its own struct in `ConfigManager.hpp`; they do not share an implicit generic
pin API.

## 4. Validation

Check addresses, logic voltage, pull-ups, CS/LATCH, cascade order, and IRQ with the hardware.
The presence of the driver and a successful build do not prove those connections.

See [Hardware and Pins](Hardware-y-pines.md) and [API and Modules](API-y-modulos.md).
