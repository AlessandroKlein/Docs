---
tags:
  - esp32-base
  - guia
---

# Guía de inicio

> **Tipo:** Guía | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

## 1. Añadir la dependencia

ESP32-Base es una librería, no un proyecto PlatformIO independiente. En el consumidor:

```ini
[env:mi_board]
platform = espressif32
framework = arduino
board = mi_board
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Usá un tag inmutable. No uses `main` ni una ruta local para producción.

## 2. Proveer identidad y hardware

Creá en el `include/` del proyecto:

```text
hw/HwProfile.hpp
core/Version.hpp
config_master.h
```

El último puede derivarse de `include/config_master.h.template` del paquete Base. Un
`Version.hpp` mínimo define, con guardas si el proyecto ya tiene otro prefijo:

```cpp
#pragma once
#define BASE_FW_VERSION "1.0.0"
#define BASE_HW_VERSION "rev0"
#define BASE_CONFIG_SCHEMA_VERSION 1
#define BASE_PROTOCOL_VERSION 1
```

`HwProfile.hpp` define `BASE_BOARD_ID`, flash, pines, features y PHY. Base no sustituye
esos valores por una identidad propia.

## 3. Registrar el dominio

`base::CoreHooks` se completa antes de `SemaCore::setup()`:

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

Los punteros no utilizados permanecen `nullptr`. No registres una función con otra firma:
la referencia exacta está en [API y módulos](API-y-modulos.md).

## 4. Configurar Ethernet opcional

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

Debe quedar una sola PHY activa. Si no se define ninguna, Base usa LAN8720A por defecto.

## 5. Compilar y comprobar

Desde el consumidor:

```bash
pio run -e mi_board -j 1
pio test -e mi_board --without-uploading --without-testing
pio pkg list -e mi_board
```

El último comando debe mostrar ESP32-Base 0.14.1 y su origen Git/tag cuando la dependencia
remota esté resuelta. Estas acciones de build no prueban hardware.

Comprobaciones recomendadas:

1. Un environment con web/Ethernet y otro con `BASE_USE_WEB=0`.
2. LAN8720A y W5500 por separado.
3. Versión y `BASE_BOARD_ID` del consumidor en el binario.
4. Tests del dominio diferenciando compilación de ejecución en placa.

## 6. Empaquetar Base (mantenedores)

```bash
pio pkg pack . -o dist/ESP32-Base-0.14.1.tar.gz
```

El paquete debe contener `include/base/` y `src/core/EthernetManager.cpp`; no debe
contener los tres headers concretos del consumidor.

## Siguiente lectura

- [Integración con consumidores](Integracion-consumidores.md)
- [Hardware y pines](Hardware-y-pines.md)
- [API y módulos](API-y-modulos.md)
