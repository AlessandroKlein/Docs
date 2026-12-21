---
tags:
  - esp32-base
  - integracion
---

# Integración con consumidores

> **Tipo:** Guía | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

## 1. Checklist de archivos

El paquete Base contiene `library.json`, `include/base/`, `include/core/`, `src/core/` y
la plantilla de configuración. El proyecto debe aportar:

```text
include/hw/HwProfile.hpp
include/core/Version.hpp
include/config_master.h
```

Nunca copies esos tres archivos concretos dentro de Base para resolver una colisión.
`include/config_master.h.template` es la plantilla mantenida por Base.

## 2. Dependencia y resolución

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

`library.json` declara las dependencias ArduinoJson, WebSockets, PubSubClient,
ModbusMaster, RadioLib y librerías de expansores/ADC. No hace falta duplicarlas solo por
ser dependencias transitivas; el consumidor sí declara las de sus propios drivers.

El flag `build.flags = "-I$PROJECT_DIR/include"` es parte del contrato de visibilidad.

## 3. Frontera de macros

Un proyecto con flags propios puede conservarlos:

```cpp
// En el HwProfile.hpp del consumidor, antes de defaults Base
#ifndef BASE_USE_WEB
#define BASE_USE_WEB MI_PROYECTO_USE_WEB
#endif
#ifndef BASE_BOARD_ID
#define BASE_BOARD_ID MI_PROYECTO_BOARD_ID
#endif
```

SEMA hace esto para `SEMA_*` y añade errores de preprocesador si web/Ethernet divergen.
No introduzcas aliases `SEMA_*` en el código Base.

## 4. Hooks y propiedad de objetos

- `createSensor` devuelve un `Sensor*` compatible con la administración del manager.
- `getForecast` devuelve una instancia `IForecast*` con vida suficiente para todo el Core.
- Los callbacks JSON devuelven `String` con el documento que el endpoint espera.
- `windNorthJson`/`windResistorsJson` también fijan `status` HTTP.
- `periodicHourly` ejecuta mantenimiento del dominio cada hora.
- Los módulos registrados con `registerModule(Module&)` deben sobrevivir al registry.

No captures referencias a configuraciones temporales ni devuelvas punteros a objetos de
stack.

## 5. Configuración

`ConfigManager::applyJson()` valida y aplica de forma transaccional; la sobrecarga con
`errorOut` devuelve el motivo. `migrate()` se usa para esquemas anteriores soportados.

Al extender `Config` o JSON:

1. Mantener defaults explícitos.
2. Serializar y deserializar ambos sentidos.
3. Añadir migración si cambia el esquema.
4. Probar claves ausentes/desconocidas y error de persistencia.
5. Actualizar backup, web y documentación.

## 6. Validación mínima del consumidor

```bash
pio run -e mi_board -j 1
pio test -e mi_board --without-uploading --without-testing
pio pkg list -e mi_board
```

Además:

- Build web on/off.
- Build LAN8720A/W5500 si Ethernet se usa.
- Build con expansiones opuestas para detectar flags ignorados.
- Revisar versión y board en strings o en `GET /api/v1/system` cuando haya hardware.
- No afirmar ejecución de tests si solo se usó `--without-testing`.

## 7. Empaquetado de Base

```bash
pio pkg pack . -o dist/ESP32-Base-0.14.1.tar.gz
```

Inspeccionar el tar:

```text
Debe contener:  include/base/**, src/core/EthernetManager.cpp
No debe contener: include/core/Version.hpp, include/hw/HwProfile.hpp,
                  include/config_master.h
```

## 8. Ejemplo SEMA

SEMA 1.117.0 registra todos sus hooks en `src/core/SemaGlue.cpp`, mantiene sus drivers y
clases `DerivedCalculator`/`ForecastEngine`, y consume Base 0.14.1. Su documentación de
frontera está en [ADR 0015](../sema/adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).
