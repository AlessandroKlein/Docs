---
tags:
  - esp32-base
  - gpio
---

# Expansión GPIO

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

Esta página cubre las capacidades nuevas MCP23S17 y 74HC165 en cascada. Base también
incluye `GpioManager` para GPIO nativo/MCP23017 y otros expansores condicionales.

## 1. MCP23S17 por SPI

`Mcp23s17Manager` controla 16 pines (puertos A/B), interrupciones y hasta ocho chips
seleccionables. El bus SPI debe estar inicializado por `SemaCore`.

### Configuración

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

Las direcciones hardware A2:A1:A0 distinguen chips; `selectChip()` elige el índice 0…7
antes de las operaciones. La tabla `spiAddresses` forma parte de la configuración del
proyecto y debe coincidir con el cableado.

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

`mode` de interrupción usa `CHANGE`, `FALLING` o `RISING`. Los flags de compilación son
`BASE_USE_MCP23S17` y, para las funciones IRQ, `BASE_USE_MCP23S17_IRQ`.

`intMirror`, open-drain y polaridad deben corresponder al circuito INTA/INTB. Las flags de
interrupción se leen y limpian explícitamente; no hay un callback de dominio implícito en
la firma pública.

## 2. 74HC595 y 74HC165

`ShiftRegisterManager` usa DAT/CLK del bus SPI configurado y un LATCH por dispositivo.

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

- `writeByte()` escribe en los 74HC595.
- `readByte()` lee el primer 74HC165.
- `readWord()`/`readDword()` leen 2/4 chips en cascada.
- `readCascade()` devuelve un byte por chip según la configuración.
- `BASE_USE_SHIFT` habilita el manager y `BASE_USE_74HC165_CASCADE`, la capacidad de cascada.

En cascada, DOUT del último chip va a MISO del ESP32. RCLK (595) y SH/LD (165) no se
confunden con CS SPI.

## 3. Otros expansores

| Manager | Función | Flag |
|---|---|---|
| `Pca9685Manager` | 16 canales PWM I²C | `BASE_USE_PCA9685` |
| `Pcf8574Manager` | GPIO I²C 8/16 pines | `BASE_USE_PCF8574` |
| `Sc16is752Manager` | UART dual I²C | `BASE_USE_SC16IS752` |
| `Sc18is602bManager` | Puente I²C→SPI | `BASE_USE_SC18IS602B` |
| `Max14830Manager` | UART SPI | `BASE_USE_MAX14830` |
| `Tca9548aManager` | Mux I²C 8 canales | `BASE_USE_TCA9548A` |
| `Ads1115Manager` | ADC I²C 16 bits | `BASE_USE_ADS1115` |

Cada manager tiene su propio struct en `ConfigManager.hpp`; no comparten una API de pines
genérica implícita.

## 4. Validación

Verificá direcciones, voltaje lógico, pull-ups, CS/LATCH, orden de cascada e IRQ con el
hardware. La presencia del driver y un build exitoso no prueban esas conexiones.

Ver [Hardware y pines](Hardware-y-pines.md) y [API y módulos](API-y-modulos.md).
