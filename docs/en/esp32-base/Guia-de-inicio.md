---
tags:
  - esp32-base
  - guide
---

# Getting Started

> **Type:** Guide | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

## 1. Add the Dependency

ESP32-Base is a library, not a standalone PlatformIO project. In the consumer:

```ini
[env:mi_board]
platform = espressif32
framework = arduino
board = mi_board
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Use an immutable tag. Do not use `main` or a local path for production.

## 2. Provide Identity and Hardware

Create these files in the project's `include/`:

```text
hw/HwProfile.hpp
core/Version.hpp
config_master.h
```

The last one can be derived from `include/config_master.h.template` in the Base package. A
minimal `Version.hpp` defines the following, with guards if the project already has another
prefix:

```cpp
#pragma once
#define BASE_FW_VERSION "1.0.0"
#define BASE_HW_VERSION "rev0"
#define BASE_CONFIG_SCHEMA_VERSION 1
#define BASE_PROTOCOL_VERSION 1
```

`HwProfile.hpp` defines `BASE_BOARD_ID`, flash, pins, features, and PHY. Base does not
replace those values with an identity of its own.

## 3. Register the Domain

`base::CoreHooks` is populated before `SemaCore::setup()`:

```cpp
#include <Arduino.h>
#include "base/core_hooks.h"
#include "core/SemaCore.hpp"

void setup() {
  auto& hooks = base::coreHooks();
  hooks.createSensor = [](const base::SensorSpec& spec) -> base::Sensor* {
    return MiFactoria::create(spec); // dominio del consumidor
  };
  hooks.domainInit = []() {
    // Inicialización específica del proyecto
  };
  base::SemaCore::instance().setup();
}

void loop() {
  base::SemaCore::instance().loop();
}
```

Unused pointers remain `nullptr`. Do not register a function with a different signature:
the exact reference is in [API and Modules](API-y-modulos.md).

## 4. Configure Optional Ethernet

W5500:

```cpp
#define BASE_USE_ETHERNET 1
#define BASE_ETH_PHY_LAN8720A 0
#define BASE_ETH_PHY_W5500 1
#define BASE_ETH_SPI_SCK 18
#define BASE_ETH_SPI_MISO 19
#define BASE_ETH_SPI_MOSI 23
#define BASE_CS_ETHERNET_W5500 5
```

Exactly one PHY must remain active. If none is defined, Base uses LAN8720A by default.

## 5. Build and Check

From the consumer:

```bash
pio run -e mi_board -j 1
pio test -e mi_board --without-uploading --without-testing
pio pkg list -e mi_board
```

The last command must show ESP32-Base 0.14.1 and its Git/tag origin when the remote
dependency is resolved. These build actions do not test hardware.

Recommended checks:

1. One environment with web/Ethernet and another with `BASE_USE_WEB=0`.
2. LAN8720A and W5500 separately.
3. Consumer version and `BASE_BOARD_ID` in the binary.
4. Domain tests, distinguishing compilation from execution on the board.

## 6. Package Base (Maintainers)

```bash
pio pkg pack . -o dist/ESP32-Base-0.14.1.tar.gz
```

The package must contain `include/base/` and `src/core/EthernetManager.cpp`; it must not
contain the consumer's three concrete headers.

## Next Reading

- [Consumer Integration](Integracion-consumidores.md)
- [Hardware and Pins](Hardware-y-pines.md)
- [API and Modules](API-y-modulos.md)
