---
tags:
  - sema
  - compatibilidad
  - hardware
---

# Compatibilidad

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

Matriz de configuraciones y capacidades presentes en el código. Una fila indica soporte de
software, no validación eléctrica del hardware.

## 1. Entornos activos

| Entorno | SoC / flash | Web | Ethernet | Pines |
|---|---|---|---|---|
| `esp32doit-devkit-v1` | ESP32 / 4 MB | Sí | LAN8720A | Modular |
| `esp32-s3-devkitc-1` | ESP32-S3 / 8 MB | Sí | W5500 | Modular |
| `esp32-c6-devkitc-1` | ESP32-C6 / 8 MB | Sí | Off en perfil actual | Modular |
| `esp32-c3-devkitm-1` | ESP32-C3 / 4 MB | **No** | Off | Modular, ESP-NOW |
| `esp32-s2-saola-1` | ESP32-S2 / 4 MB | **No** | Off | Modular, ESP-NOW |
| `esp32-wroom-32u` | ESP32 / 16 MB | Sí | Según perfil | Archivo |
| `demo` | ESP32 / 4 MB | Sí | Hereda WROOM | Datos sintéticos |
| `esp32-wroom-w5500` | ESP32 / 4 MB | Sí | W5500 | Modular |
| `esp32-wroom-32u-32mb` | ESP32 / 32 MB | Sí | Hereda 32U | Archivo |
| `esp32-wroom-pcb-w5500` | ESP32 / 4 MB | Sí | W5500 | PCB fija |

P4 está deshabilitado. H2/C5/C61 no tienen entorno activo. No se agrega compatibilidad por
nombre de SoC sin board, perfil y build.

## 2. Interfaces y sensores

| Interfaz | Implementación |
|---|---|
| I²C | BME280/BMP280, SHT31/SHT40, AHT, BH1750, VEML6075, SCD30, SGP30, CCS811, HDC1080, AS3935, ADS1115 según flags |
| 1-Wire | DS18B20, incluida dirección ROM cuando el driver la admite |
| ADC interno | ADC genérico, CO, SOLAR, S12SD; escala, offset y muestras |
| PCNT | Pulsos de lluvia/viento según SoC; deshabilitado en C3 por falta de periférico |
| UART | PMS5003 y buses/expansores configurados |
| SPI | Ethernet W5500, SD, LoRa, RTC, ADC y expansores según perfil |

`SemaSensorFactory` valida catálogo y grupos. La aplicación efectiva de `address`, `bus`,
`uart` y `uart_port` depende del driver; no todas las etiquetas de configuración cambian
hardware por sí mismas.

## 3. Expansores y gestores Base

| Dispositivo | Software |
|---|---|
| MCP23017 / MCP23S17 | GPIO I²C/SPI; MCP23S17 incluye IRQ/multi-chip |
| 74HC595 / 74HC165 | Shift registers; 74HC165 admite cascada |
| ADS1115 | ADC I²C |
| MCP3008 / MCP3208 | ADC SPI |
| PCA9685 / PCF8574/8575 | PWM/GPIO I²C |
| SC16IS752 / MAX14830 | UART por I²C/SPI |
| SC18IS602B | Puente I²C→SPI |
| TCA9548A | Mux I²C |
| DS3231/DS3234/PCF2129/DS1305/DS1302 | RTC |

Todo está condicionado por flags `SEMA_USE_*` traducidos a `BASE_*`; no implica que todos
estén activos en cada environment.

## 4. Comunicaciones

- Wi-Fi STA/AP y mDNS.
- Ethernet LAN8720A o W5500 con exactamente un selector activo.
- RS485/Modbus RTU, Modbus TCP, CAN/TWAI y BACnet/IP según flags.
- LoRa SX1262 y Zigbee ZNP según drivers/perfiles.
- ESP-NOW maestro/esclavo; C3/S2 sin web/Ethernet.

El Servidor Central multiestación es externo. Los buses físicos y transceivers necesitan
validación en placa.

## 5. Flash, particiones e histórico

| Tamaño | CSV | Entornos |
|---:|---|---|
| 4 MB | `partitions_4mb.csv` | WROOM, C3, S2, W5500, PCB, demo |
| 8 MB | `partitions_8mb.csv` | S3, C6 |
| 16 MB | `partitions_16mb.csv` | WROOM-32U |
| 32 MB | `partitions_32mb.csv` | WROOM-32U-32MB |

Todas las tablas activas conservan NVS, `otadata`, app A/B y datos LittleFS. El histórico
puede usar la partición interna (`littlefs`/`flash`) o microSD (`sd`). **SD no es obligatoria**
para conservar histórico.

## 6. Web y clientes

El servidor y assets van embebidos. Dashboard, REST y WebSocket existen en builds con web.
C3/S2 no los incluyen intencionalmente. El navegador debe soportar JavaScript moderno;
mDNS depende de la red local.

La API ofrece RBAC y OTA con SHA-256/ECDSA opcional, pero el transporte local es HTTP sin
TLS nativo.

## 7. Firmware y dependencia

| Componente | Versión |
|---|---|
| SEMA | 1.117.0 |
| ESP32-Base | 0.14.1 |
| Hardware | `rev0` |
| Config schema / protocolo | 1 / 1 |

Base se consume por tag. El consumidor posee identidad, versión y `config_master.h`.

## 8. Límites de compatibilidad

- Dos dispositivos con la misma dirección I²C requieren selección/mux o configuración
  compatible; la factoría detecta grupos conocidos, no todas las instalaciones posibles.
- Pines strapping, ADC2 con Wi-Fi y buses compartidos dependen del diseño.
- Un driver compatible no prueba precisión, alimentación ni cableado.
- Un binario debe corresponder a board, flash y particiones.
- La lista de diez entornos no es una afirmación de diez builds exitosos hasta observar
  el resultado de la matriz.

## Ver también

- [Compilación y flasheo](Compilacion-y-flasheo.md) · [Guía de pines](Guia-de-pines.md)
- [Hardware y conexiones](Hardware-y-Conexiones.md) · [Pines por board](PINES-POR-BOARD.md)
- [ESP32-Base: hardware](../esp32-base/Hardware-y-pines.md)
