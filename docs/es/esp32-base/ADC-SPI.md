---
tags:
  - esp32-base
  - adc
---

# ADC SPI

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

`base::AdcSpiManager` maneja ADC externos de ocho canales por SPI.

## Modelos

| `AdcSpiType` | Resolución | Canales | Flag |
|---|---:|---:|---|
| `MCP3008` | 10 bits (0…1023) | 0…7 | `BASE_USE_MCP3008` |
| `MCP3208` | 12 bits (0…4095) | 0…7 | `BASE_USE_MCP3208` |
| `NONE` | — | — | Ambos off |

`SemaCore::adcSpi()` y `applyAdcSpi()` están disponibles cuando uno de los flags está
activo.

## Configuración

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

`channels[i]=1` marca el canal i como utilizado. `csPin=0` significa no configurado.
El comentario del header documenta relojes máximos de referencia de 3,6 MHz para ambos
chips; verificá tensión de alimentación y datasheet antes de aumentarlo.

## API

```cpp
void apply(const AdcSpiConfig& cfg);
int16_t readChannel(uint8_t channel);
float readVoltage(uint8_t channel);
const AdcSpiConfig& config() const;
bool ready() const;
```

`readChannel()` devuelve el valor crudo del convertidor. `readVoltage()` usa la referencia
configurada y la resolución del modelo. Un valor negativo o un estado `ready_=false` debe
tratarse como lectura no válida, no como cero físico.

## Ejemplo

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

En el flujo normal, `Config.adcSpi` se aplica con `SemaCore::applyAdcSpi()`.

## Hardware

SPI comparte SCK/MISO/MOSI, pero cada dispositivo necesita CS independiente. La referencia
analógica, rango de entrada, divisor, fuente de ruido y calibración son responsabilidad del
diseño. Una lectura compilada o simulada no reemplaza medir un voltaje conocido.

Ver [Hardware y pines](Hardware-y-pines.md) y [API y módulos](API-y-modulos.md).
