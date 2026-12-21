---
tags:
  - sema
  - hardware
  - expansores
---

# Expansores de entrada/salida

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0  
> **Drivers genéricos:** ESP32-Base 0.14.1

Los drivers viven en Base y se compilan según los flags exportados por `HwProfile.hpp`.
La configuración JSON de SEMA selecciona pines/canales cuando el perfil lo permite.

## 1. Matriz

| Dispositivo | Bus | Capacidad | Estado del software |
|---|---|---|---|
| MCP23017 | I²C | 16 GPIO | `GpioManager` |
| MCP23S17 | SPI | 16 GPIO, INTA/INTB, multi-chip | `Mcp23s17Manager` |
| 74HC595 | Bit-banged/SPI pins | Salidas digitales | `ShiftRegisterManager` |
| 74HC165 | Bit-banged/SPI pins | Entradas, cascada 1…8 | `ShiftRegisterManager` |
| ADS1115 | I²C | ADC 16 bits, 4 canales | Sensor/manager según uso |
| MCP3008 / MCP3208 | SPI | ADC 10/12 bits, 8 canales | `AdcSpiManager` |
| PCA9685 | I²C | 16 PWM | `Pca9685Manager` |
| PCF8574 / PCF8575 | I²C | 8/16 GPIO | `Pcf8574Manager` |
| SC16IS752 | I²C | UART dual | `Sc16is752Manager` |
| MAX14830 | SPI | 4 UART | `Max14830Manager` |
| SC18IS602B | I²C | Puente a SPI | `Sc18is602bManager` |
| TCA9548A | I²C | Mux de 8 canales | `Tca9548aManager` |

No todos están habilitados en todos los entornos. Revisá `SEMA_USE_*`, pines y memoria del
perfil. La presencia de un manager no afirma una prueba física.

## 2. MCP23S17

`Mcp23s17Config` incluye `csPin`, `pinModes[16]`, INTA/INTB, espejo, open-drain,
polaridad, `spiAddresses[8]` y `chipCount`.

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

Con varios chips, `selectChip(index)` elige el índice antes de operar. `BASE_USE_MCP23S17`
y `BASE_USE_MCP23S17_IRQ` controlan compilación; SEMA exporta sus equivalentes.

## 3. Shift registers

`ShiftRegisterConfig.type` acepta `74HC595`, `74HC165` y `74HC165_CASCADE`; define
`latchPin`, modos y `cascadeCount`.

| Método | Uso |
|---|---|
| `writeByte(value)` | Salida 74HC595 |
| `readByte()` | Primer 74HC165 |
| `readWord()` / `readDword()` | 2/4 chips de entrada |
| `readCascade()` | Vector de bytes por chip |

`BASE_USE_SHIFT` y `BASE_USE_74HC165_CASCADE` habilitan las capacidades correspondientes.
DAT/CLK usan los pines SPI configurados; cada chip necesita su LATCH.

## 4. ADC externo

- ADS1115 por I²C: canal/dirección según driver y `SensorSpec`.
- MCP3008/MCP3208 por SPI: `AdcSpiConfig` con CS, reloj, canales y `vref`.

La resolución digital no garantiza precisión. Calibrá referencia, divisor y ruido con un
voltaje conocido.

## 5. UART e I²C expandidos

`SensorSpec` incluye `bus`, `uart` y `uartPort`; Modbus/Zigbee también tienen campos para
UART expandido. El driver concreto debe consumir esos campos para que cambien el hardware.
Base proporciona los managers; SEMA no debe afirmar que todos los sensores usan cualquier
expansor sin recorrer ese camino de código.

## 6. Pines y coexistencia

- CS independiente por dispositivo SPI.
- Direcciones I²C únicas o mux TCA9548A.
- INTA/INTB y LATCH no se tratan como CS genéricos.
- En cascada 74HC165, DOUT del último chip va a MISO.
- En PCB fija, las asignaciones del perfil tienen prioridad sobre la edición web.
- ADC2, strapping y flash siguen las restricciones del SoC/diseño.

## 7. API completa y validación

Las firmas de `Mcp23s17Manager`, `ShiftRegisterManager` y demás gestores están en
[ESP32-Base: expansión GPIO](../esp32-base/Expansion-GPIO.md),
[ADC SPI](../esp32-base/ADC-SPI.md) y [API y módulos](../esp32-base/API-y-modulos.md).

Validación mínima: build con el flag, revisión de mapa de pines, lectura/escritura de un
canal conocido, prueba de IRQ/cascada cuando aplique y comprobación de coexistencia con
otros dispositivos del bus. No se declara esa ejecución de hardware aquí.

## Ver también

- [Buses y periféricos](Buses-y-perifericos.md) · [Guía de pines](Guia-de-pines.md)
- [Hardware y conexiones](Hardware-y-Conexiones.md) · [Materiales](Materiales.md)
