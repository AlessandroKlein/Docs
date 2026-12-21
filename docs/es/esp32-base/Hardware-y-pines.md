---
tags:
  - esp32-base
  - hardware
---

# Hardware y pines

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

## Contrato del consumidor

Base no impone una placa. El proyecto provee:

| Header | Contenido |
|---|---|
| `hw/HwProfile.hpp` | `BASE_BOARD_ID`, flash, features, pines y PHY |
| `core/Version.hpp` | Versión de firmware/hardware/schema/protocolo |
| `config_master.h` | Pines, direcciones, flags y validaciones del proyecto |

`board_config.h` incluye los dos primeros con `__has_include` y aplica defaults `#ifndef`.
El include de `config_master.h` corresponde al perfil del consumidor, como hace SEMA antes
de exportar sus macros a Base.

## Defaults neutros

- Features opcionales: `BASE_OFF`.
- `BASE_USE_WEB`: `BASE_ON`.
- Flash: 4 MB si no se define.
- Board: `base-unknown` si no se define.
- SPI Arduino: SCK=18, MISO=19, MOSI=23, CS=5.
- SD CS=4, LoRa CS=10 y W5500 CS=5, salvo override.

Estos valores no son una recomendación eléctrica universal: el perfil debe fijar los del
hardware real.

## Pines fijos o configurables

| `BASE_PINS_FROM_FILE` | Significado |
|---:|---|
| 0 | El consumidor permite configuración modular según su implementación |
| 1 | El perfil fija pines y limita su edición |

La aplicación de esa política a JSON/UI pertenece al consumidor y a `ConfigManager`.
Una PCB puede compartir CS/bus o usar pines strapping; esas decisiones deben quedar en su
perfil y página de hardware, no en defaults globales.

## Features disponibles

| Familia | Flags principales |
|---|---|
| Red/buses | `BASE_USE_ETHERNET`, `BASE_USE_MODBUS`, `BASE_USE_CAN`, `BASE_USE_LORA`, `BASE_USE_ZIGBEE` |
| Servicios | `BASE_USE_WEB`, `BASE_USE_MODBUS_TCP`, `BASE_USE_BACNET`, `BASE_USE_MESH_ESPNOW` |
| Expansión | `BASE_USE_MCP23S17`, `BASE_USE_PCA9685`, `BASE_USE_PCF8574`, `BASE_USE_SHIFT` |
| Puertos/mux/ADC | `BASE_USE_SC16IS752`, `BASE_USE_SC18IS602B`, `BASE_USE_MAX14830`, `BASE_USE_TCA9548A`, `BASE_USE_ADS1115` |
| RTC | `BASE_USE_RTC_DS3231`, `BASE_USE_RTC_DS3234`, `BASE_USE_RTC_PCF2129`, `BASE_USE_RTC_DS1305`, `BASE_USE_RTC_DS1302` |
| ADC SPI | `BASE_USE_MCP3008`, `BASE_USE_MCP3208` |
| Extras | `BASE_USE_74HC165_CASCADE`, `BASE_USE_MCP23S17_IRQ` |

También existen `BASE_USE_SENSOR_*` neutros. La factoría del consumidor decide qué modelos
acepta y cómo valida cada spec.

## Selección PHY

```cpp
#define BASE_ETH_PHY_LAN8720A 0
#define BASE_ETH_PHY_W5500 1
```

Sin selectores, LAN8720A=1 y W5500=0. Si solo se define W5500=1, LAN8720A recibe 0.
Sin `BASE_NATIVE_ETH` explícito, la suma debe ser uno o el preprocesador emite
`Select exactly one Ethernet PHY`.

## Visibilidad de headers

`library.json` declara:

```json
"build": { "flags": "-I$PROJECT_DIR/include" }
```

Es necesario porque la compilación de la librería debe encontrar el `include/` del
proyecto. No copies headers de identidad dentro de Base para solucionar un include path.

## Referencias

- [Ethernet](Ethernet.md) · [RTC](RTC.md) · [ADC SPI](ADC-SPI.md)
- [Expansión GPIO](Expansion-GPIO.md) · [Integración](Integracion-consumidores.md)
