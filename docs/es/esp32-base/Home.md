---
tags:
  - esp32-base
  - general
---

# ESP32-Base

> **Tipo:** Biblioteca | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

Biblioteca reutilizable para firmware ESP32 con PlatformIO y Arduino. Separa la
infraestructura genérica del dominio de cada consumidor.

## Qué incluye

- `base::SemaCore`, Scheduler, ModuleRegistry y EventBus.
- Configuración JSON transaccional, migración y persistencia.
- Wi-Fi, Ethernet LAN8720A/W5500, web local, REST, WebSocket y OTA.
- NVS, histórico LittleFS/Flash/SD, eventos, reglas y calibración.
- Publicadores HTTP/MQTT y publishers por dominio.
- GPIO, shift registers, RTC, ADC SPI y expansores I²C/SPI/UART.
- Modbus RTU/TCP, CAN, LoRa, Zigbee, BACnet/IP y ESP-NOW según flags.

## Qué no incluye

- Sensores meteorológicos ni reglas de negocio de un proyecto concreto.
- Una board, un `platformio.ini` o un firmware listo para flashear.
- Los headers concretos `HwProfile.hpp`, `Version.hpp` y `config_master.h`: los provee
  el consumidor.

## Consumo

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

La versión `0.14.1` se declara en `library.json`. `BASE_FW_VERSION` es la versión del
firmware consumidor, no el número de la librería.

## Contrato mínimo

```text
consumidor/include/hw/HwProfile.hpp
consumidor/include/core/Version.hpp
consumidor/include/config_master.h
```

`library.json` añade `-I$PROJECT_DIR/include` para que Base encuentre esos archivos.
`include/base/board_config.h` aplica defaults neutros solo cuando una macro no existe.

## Documentación

| Tema | Página |
|---|---|
| Primeros pasos | [Guía de inicio](Guia-de-inicio.md) |
| Capas y runtime | [Arquitectura](Arquitectura.md) |
| Firmas públicas | [API y módulos](API-y-modulos.md) |
| Versiones | [Compatibilidad](Compatibilidad-de-versiones.md) |
| Pines y flags | [Hardware y pines](Hardware-y-pines.md) |
| RTC | [RTC](RTC.md) |
| MCP3008/MCP3208 | [ADC SPI](ADC-SPI.md) |
| MCP23S17/74HC165 | [Expansión GPIO](Expansion-GPIO.md) |
| LAN8720A/W5500 | [Ethernet](Ethernet.md) |
| Integración | [Consumidores](Integracion-consumidores.md) |

Ejemplo real: [SEMA 1.117.0](../sema/Home.md) registra su dominio con
`sema::registerDomainHooks()` y consume Base 0.14.1.
