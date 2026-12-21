---
tags:
  - sema
  - configuration
  - hardware
---

# Master configuration (`config_master.h`)

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0  
> **Owner:** consumer of ESP32-Base 0.14.1

`include/config_master.h` belongs to SEMA. Base distributes only
`include/config_master.h.template`; it does not publish a concrete configuration that could
collide with the project's.

## 1. Responsibilities

- Pins and chip-select per profile.
- I²C addresses and incompatible groups.
- Feature flags for sensors, buses, and peripherals.
- Modular/PCB origin and PHY selection.
- Preprocessor validations and `static_assert` where applicable.

Each directive occupies its own line. Do not combine `#ifndef`, `#define`, and `#endif` on a
single line: it is not valid C/C++ preprocessor.

## 2. Get the template

From an available Base package, copy `include/config_master.h.template` to the
consumer's `include/config_master.h` and adjust the content to the hardware. In production
the library is obtained with:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Base declares `build.flags = "-I$PROJECT_DIR/include"` to find the project headers during
its own compilation.

## 3. Pins

```cpp
#define PIN_I2C_SDA 21
#define PIN_I2C_SCL 22
#define PIN_ONEWIRE 27
#define PIN_ADC_BATTERY 34
#define PIN_PCNT_RAIN 25
#define PIN_PCNT_WIND_SPEED 26
```

The value `0` means "unused" in the validations that document it as such; it does not imply
that GPIO0 is always safe. Deliberate PCB collisions must remain scoped to their profile
and explained in its electrical documentation.

## 4. I²C addresses and groups

```cpp
#define I2C_ADDR_BME280 0x76
#define I2C_ADDR_BMP280 0x76
#define I2C_ADDR_SHT31 0x44
#define I2C_ADDR_SHT40 0x44
#define I2C_ADDR_AHT20 0x38
#define I2C_ADDR_AHT10 0x38
```

| Group | User rule |
|---|---|
| BME280 / BMP280 | Choose one unless a compatible address strategy exists |
| SHT31 / SHT40 | Choose one |
| AHT10 / AHT20 | Choose one; they share driver/address |

`SemaSensorFactory::validateSensorGroup()` repeats the validation at runtime for the
JSON catalog. `static_assert` catches known configurations at compile time; it does not
discover every physical conflict.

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

`HwProfile.hpp` includes `config_master.h`, resolves SEMA defaults, and then exports
`BASE_*`. Users keep `SEMA_USE_*`; do not rename those flags in examples or existing
configurations.

ADC and PCNT are validated with `SEMA_USE_SENSOR_ADC` and `SEMA_USE_SENSOR_PCNT`, not with
the `displayName` text of a catalog entry.

## 6. Modular, PCB, and Ethernet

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

- `SEMA_PINS_FROM_FILE=0`: modular configuration.
- `=1`: pins imposed by the PCB profile.
- Exactly one active PHY. `HwProfile.hpp` exports the numeric values to Base.
- `SEMA_NATIVE_ETH=1` only for native Ethernet MAC.

Do not change shared CS/IRQ or confirmed strapping pins to satisfy an ideal table:
document the exception in the explicit profile.

## 7. Pre-build validation

Base maintains `scripts/validate_config_master.py`, integrable in the consumer:

```ini
extra_scripts = pre:scripts/validate_config_master.py
```

The effective script path depends on how the project packages its tools; it is not an
order to copy files from a local Base path in production.

## 8. Related headers

```text
include/config_master.h       # configuración SEMA concreta
include/hw/HwProfile.hpp      # perfiles + puente SEMA_* → BASE_*
include/core/Version.hpp      # SEMA 1.117.0 + versión exportada a Base
```

All three belong to the consumer. The Base package contains `include/base/board_config.h`,
neutral defaults, and the template, not those concrete files.

## See also

- [Pin guide](Guia-de-pines.md) · [Pins by board](PINES-POR-BOARD.md)
- [SENSOR_FACTORY](SENSOR_FACTORY.md) · [ETHERNET-Y-BUILDFLAGS](ETHERNET-Y-BUILDFLAGS.md)
- [ESP32-Base: hardware and pins](../esp32-base/Hardware-y-pines.md)
