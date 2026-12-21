---
tags:
  - sema
  - configuracion
  - hardware
---

# Configuración maestra (`config_master.h`)

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0  
> **Propietario:** consumidor de ESP32-Base 0.14.1

`include/config_master.h` pertenece a SEMA. Base distribuye solamente
`include/config_master.h.template`; no publica una configuración concreta que pueda
colisionar con la del proyecto.

## 1. Responsabilidades

- Pines y chip-select por perfil.
- Direcciones I²C y grupos incompatibles.
- Feature flags de sensores, buses y periféricos.
- Origen modular/PCB y selección de PHY.
- Validaciones de preprocesador y `static_assert` cuando corresponda.

Cada directiva ocupa su propia línea. No combines `#ifndef`, `#define` y `#endif` en una
sola línea: no es preprocesador C/C++ válido.

## 2. Obtener la plantilla

Desde un paquete Base disponible, copiá `include/config_master.h.template` al
`include/config_master.h` del consumidor y ajustá el contenido al hardware. En producción
la librería se obtiene con:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Base declara `build.flags = "-I$PROJECT_DIR/include"` para encontrar los headers del
proyecto durante su propia compilación.

## 3. Pines

```cpp
#define PIN_I2C_SDA 21
#define PIN_I2C_SCL 22
#define PIN_ONEWIRE 27
#define PIN_ADC_BATTERY 34
#define PIN_PCNT_RAIN 25
#define PIN_PCNT_WIND_SPEED 26
```

El valor `0` significa “no usado” en las validaciones que así lo documentan; no implica que
GPIO0 siempre sea seguro. Las colisiones deliberadas de una PCB deben quedar limitadas a su
perfil y explicadas en su documentación eléctrica.

## 4. Direcciones I²C y grupos

```cpp
#define I2C_ADDR_BME280 0x76
#define I2C_ADDR_BMP280 0x76
#define I2C_ADDR_SHT31 0x44
#define I2C_ADDR_SHT40 0x44
#define I2C_ADDR_AHT20 0x38
#define I2C_ADDR_AHT10 0x38
```

| Grupo | Regla de usuario |
|---|---|
| BME280 / BMP280 | Elegir uno salvo una estrategia de direcciones compatible |
| SHT31 / SHT40 | Elegir uno |
| AHT10 / AHT20 | Elegir uno; comparten driver/dirección |

`SemaSensorFactory::validateSensorGroup()` repite la validación en runtime para el
catálogo JSON. Las `static_assert` detectan configuraciones conocidas en compilación; no
descubren todo conflicto físico.

## 5. Feature flags

```cpp
#ifndef USE_ETHERNET
#define USE_ETHERNET 1
#endif

#ifndef SEMA_USE_SENSOR_BME280
#define SEMA_USE_SENSOR_BME280 1
#endif

#ifndef SEMA_USE_SENSOR_ADC
#define SEMA_USE_SENSOR_ADC 1
#endif

#ifndef SEMA_USE_SENSOR_PCNT
#define SEMA_USE_SENSOR_PCNT 1
#endif
```

`HwProfile.hpp` incluye `config_master.h`, resuelve defaults SEMA y después exporta
`BASE_*`. Los usuarios conservan `SEMA_USE_*`; no hay que renombrar esos flags en ejemplos
o configuraciones existentes.

ADC y PCNT se validan con `SEMA_USE_SENSOR_ADC` y `SEMA_USE_SENSOR_PCNT`, no con el texto
`displayName` de una entrada del catálogo.

## 6. Modular, PCB y Ethernet

```cpp
#ifndef SEMA_PINS_FROM_FILE
#define SEMA_PINS_FROM_FILE 0
#endif

#ifndef SEMA_ETH_PHY_LAN8720A
#define SEMA_ETH_PHY_LAN8720A 0
#endif

#ifndef SEMA_ETH_PHY_W5500
#define SEMA_ETH_PHY_W5500 1
#endif
```

- `SEMA_PINS_FROM_FILE=0`: configuración modular.
- `=1`: pines impuestos por el perfil de PCB.
- Exactamente una PHY activa. `HwProfile.hpp` exporta los valores numéricos a Base.
- `SEMA_NATIVE_ETH=1` solo para MAC Ethernet nativa.

No cambies CS/IRQ compartidos o pines strapping confirmados para satisfacer una tabla
ideal: documentá la excepción en el perfil explícito.

## 7. Validación pre-build

Base mantiene `scripts/validate_config_master.py`, integrable en el consumidor:

```ini
extra_scripts = pre:scripts/validate_config_master.py
```

La ruta efectiva del script depende de cómo el proyecto empaquete sus herramientas; no es
una orden para copiar archivos desde una ruta local de Base en producción.

## 8. Headers relacionados

```text
include/config_master.h       # configuración SEMA concreta
include/hw/HwProfile.hpp      # perfiles + puente SEMA_* → BASE_*
include/core/Version.hpp      # SEMA 1.117.0 + versión exportada a Base
```

Los tres son del consumidor. El paquete Base contiene `include/base/board_config.h`,
defaults neutros y la plantilla, no esos archivos concretos.

## Ver también

- [Guía de pines](Guia-de-pines.md) · [Pines por board](PINES-POR-BOARD.md)
- [SENSOR_FACTORY](SENSOR_FACTORY.md) · [ETHERNET-Y-BUILDFLAGS](ETHERNET-Y-BUILDFLAGS.md)
- [ESP32-Base: hardware y pines](../esp32-base/Hardware-y-pines.md)
