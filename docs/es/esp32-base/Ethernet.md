---
tags:
  - esp32-base
  - ethernet
---

# Ethernet

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

ESP32-Base posee `src/core/EthernetManager.cpp`. Los consumidores no deben mantener una
segunda copia con otro prefijo.

## Selección de PHY

| PHY | Conexión | `BASE_NATIVE_ETH` derivado |
|---|---|---:|
| LAN8720A | RMII con MAC Ethernet del SoC | 1 |
| W5500 | SPI mediante driver ESP-IDF | 0 |

```cpp
#define BASE_USE_ETHERNET 1
#define BASE_ETH_PHY_LAN8720A 0
#define BASE_ETH_PHY_W5500 1
```

Los selectores son numéricos. Si ambos faltan, Base selecciona LAN8720A. Si solo se define
W5500=1, LAN8720A recibe 0. Sin `BASE_NATIVE_ETH` explícito, exactamente uno debe estar
activo o se produce `#error "Select exactly one Ethernet PHY"`.

## `EthernetConfig`

```cpp
bool enabled = false;
// LAN8720A
uint8_t mdcPin = 23;
uint8_t mdioPin = 18;
uint8_t phyAddr = 1;
int powerPin = -1;
// W5500
uint8_t csPin = 5;
int rstPin = -1;
int irqPin = 4;
uint8_t sckPin = 18;
uint8_t misoPin = 19;
uint8_t mosiPin = 21;
```

`powerPin=-1` omite control de alimentación; `rstPin=-1` omite reset. `irqPin` puede
configurarse para el modo soportado por el perfil. Los defaults no sustituyen la PCB real.

## API

```cpp
void apply(const EthernetConfig& cfg);
void loop();
bool enabled() const;
bool connected() const;
String localIP() const;
const EthernetConfig& config() const;
```

`SemaCore::applyEthernet()` y `ethernet()` están disponibles con `BASE_USE_ETHERNET=1`.
La implementación llama a `ETH.begin()` con la variante LAN8720 o W5500 seleccionada.

## Pines de compilación

Para W5500 se pueden definir `BASE_ETH_SPI_HOST`, `BASE_ETH_SPI_SCK`,
`BASE_ETH_SPI_MISO`, `BASE_ETH_SPI_MOSI`, `BASE_CS_ETHERNET_W5500`,
`BASE_PIN_ETH_W5500_RST` y `BASE_PIN_ETH_W5500_IRQ`.

Para LAN8720A, el perfil utiliza los macros RMII `BASE_PIN_ETH_*` disponibles en
`board_config.h`. No mezcles flags antiguos `SEMA_ETH_*` dentro de Base: el consumidor
los traduce en su `HwProfile.hpp`.

## Validación

1. Compilar un perfil por PHY y revisar que no haya doble selección.
2. Comprobar CS/IRQ/RST y bus compartido en el esquemático.
3. Verificar link, IP y gateway con hardware.
4. Probar coexistencia con SD/LoRa cuando comparten SPI.
5. Mantener documentadas las restricciones strapping; no cambiar pines confirmados para
   que una tabla se vea más simple.

Ver [Hardware y pines](Hardware-y-pines.md) y
[SEMA: conectividad](../sema/Conectividad-y-red.md).
