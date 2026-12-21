---
tags:
  - sema
  - hardware
  - expanders
---

# I/O Expanders

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0  
> **Generic drivers:** ESP32-Base 0.14.1

Drivers live in Base and are compiled according to flags exported by `HwProfile.hpp`.
SEMA's JSON configuration selects pins/channels when the profile allows.

## 1. Matrix

| Device | Bus | Capacity | Software status |
|---|---|---|---|
| MCP23017 | I²C | 16 GPIO | `GpioManager` |
| MCP23S17 | SPI | 16 GPIO, INTA/INTB, multi-chip | `Mcp23s17Manager` |
| 74HC595 | Bit-banged/SPI pins | Digital outputs | `ShiftRegisterManager` |
| 74HC165 | Bit-banged/SPI pins | Inputs, cascade 1…8 | `ShiftRegisterManager` |
| ADS1115 | I²C | ADC 16 bits, 4 channels | Sensor/manager depending on use |
| MCP3008 / MCP3208 | SPI | ADC 10/12 bits, 8 channels | `AdcSpiManager` |
| PCA9685 | I²C | 16 PWM | `Pca9685Manager` |
| PCF8574 / PCF8575 | I²C | 8/16 GPIO | `Pcf8574Manager` |
| SC16IS752 | I²C | Dual UART | `Sc16is752Manager` |
| MAX14830 | SPI | 4 UART | `Max14830Manager` |
| SC18IS602B | I²C | SPI bridge | `Sc18is602bManager` |
| TCA9548A | I²C | 8-channel mux | `Tca9548aManager` |

Not all are enabled in all environments. Check `SEMA_USE_*`, pins, and profile memory. The presence of a manager does not imply physical testing.

## 2. MCP23S17

`Mcp23s17Config` includes `csPin`, `pinModes[16]`, INTA/INTB, mirror, open-drain,
polarity, `spiAddresses[8]` and `chipCount`.

```cpp
auto& gpio = base::SemaCore::instance().mcp23s17();
gpio.apply(config);
gpio.pinMode(0, OUTPUT);
gpio.digitalWrite(0, HIGH);
```

IRQ:

```cpp
gpio.enableInterrupts(0, 0x0003, CHANGE);
uint16_t flags = gpio.getInterruptFlags(0);
gpio.clearInterrupts(0);
```

With multiple chips, `selectChip(index)` selects the index before operating. `BASE_USE_MCP23S17`
and `BASE_USE_MCP23S17_IRQ` control compilation; SEMA exports their equivalents.

## 3. Shift registers

`ShiftRegisterConfig.type` accepts `74HC595`, `74HC165`, and `74HC165_CASCADE`; defines `latchPin`, modes, and `cascadeCount`.

| Method | Usage |
|---|---|
| `writeByte(value)` | 74HC595 output |
| `readByte()` | First 74HC165 |
| `readWord()` / `readDword()` | 2/4 input chips |
| `readCascade()` | Byte vector per chip |

`BASE_USE_SHIFT` and `BASE_USE_74HC165_CASCADE` enable the corresponding capabilities. DAT/CLK use the configured SPI pins; each chip needs its own LATCH.

## 4. External ADC

- ADS1115 via I²C: channel/address per driver and `SensorSpec`.
- MCP3008/MCP3208 via SPI: `AdcSpiConfig` with CS, clock, channels, and `vref`.

Digital resolution does not guarantee accuracy. Calibrate reference, divider, and noise with a known voltage.

## 5. Expanded UART and I²C

`SensorSpec` includes `bus`, `uart`, and `uartPort`; Modbus/Zigbee also have fields for expanded UART. The concrete driver must consume those fields for them to change the hardware. Base provides the managers; SEMA must not claim that all sensors use any expander without traversing that code path.

## 6. Pins and coexistence

- Independent CS per SPI device.
- Unique I²C addresses or TCA9548A mux.
- INTA/INTB and LATCH are not treated as generic CS.
- In 74HC165 cascade, DOUT of the last chip goes to MISO.
- On fixed PCB, profile assignments take precedence over web editing.
- ADC2, strapping, and flash follow SoC/design constraints.

## 7. Full API and validation

The signatures of `Mcp23s17Manager`, `ShiftRegisterManager`, and other managers are in [ESP32-Base: GPIO expansion](../esp32-base/Expansion-GPIO.md), [SPI ADC](../esp32-base/ADC-SPI.md), and [API and modules](../esp32-base/API-y-modulos.md).

Minimum validation: build with the flag, pin map review, read/write of a known channel, IRQ/cascade test when applicable, and coexistence check with other bus devices. That hardware run is not declared here.

## See also

- [Buses and peripherals](Buses-y-perifericos.md) · [Pinout guide](Guia-de-pines.md)
- [Hardware and connections](Hardware-y-Conexiones.md) · [Materials](Materiales.md)
