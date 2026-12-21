---
tags:
  - sema
  - referencia
  - codigo
---

# Referencia de código

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-17 | **Firmware:** v1.117.0  
> **ESP32-Base:** v0.14.1

## 1. Frontera de responsabilidades

SEMA es una aplicación consumidora de ESP32-Base. El namespace `base::` identifica
infraestructura; `sema::`, el dominio meteorológico.

| Capa | Propietario | Contenido |
|---|---|---|
| Aplicación | SEMA | `src/main.cpp`, `sema::registerDomainHooks()` |
| Dominio | SEMA | Sensores, factoría, derivadas, pronóstico, publicadores meteorológicos |
| Identidad/hardware | SEMA | `config_master.h`, `core/Version.hpp`, `hw/HwProfile.hpp` |
| Runtime/infraestructura | ESP32-Base | `SemaCore`, ConfigManager, Scheduler, EventBus, red, web, storage, reglas |
| Drivers genéricos | ESP32-Base | Ethernet, Modbus, CAN, LoRa, Zigbee, RTC, ADC SPI, expansores |

La dependencia de producción es:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

## 2. Punto de entrada

`src/main.cpp` ejecuta:

```cpp
void setup() {
  sema::registerDomainHooks();
  base::SemaCore::instance().setup();
}

void loop() {
  base::SemaCore::instance().loop();
}
```

Ambas funciones están dentro de `#ifndef PIO_UNIT_TESTING`. Así `test_build_src=true`
compila el código de producción sin duplicar `setup()`/`loop()` en los runners Arduino.

## 3. Árbol SEMA actual

```text
include/
├── config_master.h
├── core/
│   ├── Version.hpp
│   ├── BoardProfile.hpp
│   ├── SemaGlue.hpp
│   ├── SensorModule.hpp
│   ├── PublishersModule.hpp
│   ├── derived/DerivedCalculator.hpp
│   ├── prediction/ForecastEngine.hpp
│   ├── publishers/WeatherPublishers.hpp
│   └── sensors/
│       ├── SemaSensorFactory.hpp
│       ├── SemaLocalSensorFactory.hpp
│       ├── SensorFlags.hpp
│       ├── I2cScanner.hpp
│       └── <drivers>.hpp
└── hw/HwProfile.hpp

src/
├── main.cpp
└── core/
    ├── SemaGlue.cpp
    ├── derived/DerivedCalculator.cpp
    ├── prediction/ForecastEngine.cpp
    └── sensors/
        ├── SemaSensorFactory.cpp
        ├── SemaLocalSensorFactory.cpp
        ├── I2cScanner.cpp
        └── <drivers>.cpp

test/
├── test_derived_calculator/test_main.cpp
├── test_forecast/test_main.cpp
└── test_sensor_factory/test_main.cpp
```

No existe una copia SEMA activa de `SemaCore`, `ConfigManager`, `HttpServer`,
`HistoryStore` o `EthernetManager`: se incluyen desde Base.

## 4. Puente de dominio

`src/core/SemaGlue.cpp` completa `base::coreHooks()`:

| Hook | Implementación SEMA |
|---|---|
| `createSensor` | Creación por `SemaSensorFactory`/factoría local |
| `registerDefaultSensors` | Catálogo inicial y sensores de PCB |
| `registerDefaultRules` | Reglas meteorológicas iniciales |
| `registerDefaultCalibrations` | Calibraciones iniciales |
| `derivedConfigure` | Configura `DerivedCalculator` |
| `computeDerived` | Calcula magnitudes derivadas |
| `forecastAddSample` | Alimenta `ForecastEngine` |
| `getForecast` | Expone `base::IForecast` |
| `periodicHourly` | Persistencia/tareas horarias del dominio |
| `domainInit` | Escaneo e inicialización específica |
| `sensorCatalogJson`, `measurementLabelsJson` | Catálogo y etiquetas web |
| `sensorsJson`, `forecastJson` | Respuestas de dominio |
| `windNorthJson`, `windResistorsJson` | Calibración de veleta |

El consumo completo de hooks evita que Base conozca modelos de sensores o fórmulas
meteorológicas.

## 5. Dominio activo

### `SemaSensorFactory`

- Valida specs individuales y grupos incompatibles.
- Usa flags `SEMA_USE_SENSOR_*`; ADC y PCNT dependen de
  `SEMA_USE_SENSOR_ADC`/`SEMA_USE_SENSOR_PCNT`.
- Genera el catálogo web sin convertir etiquetas visuales en condiciones de compilación.
- `SemaLocalSensorFactory` conserva la creación local de drivers cuando corresponde.

### `DerivedCalculator`

- Único motor derivado activo.
- Calcula magnitudes meteorológicas, convierte unidades y propaga `Quality`.
- `rain_accumulated` suma incrementos, no el total acumulado del contador en cada ciclo.

### `ForecastEngine`

- Implementa `base::IForecast`.
- Admite temperatura, humedad, presión, viento (velocidad/dirección), lluvia, CO₂,
  PM2.5 y PM10.
- Recibe muestras por hook y se persiste en el trabajo horario.

### Módulos

`SensorModule` y `PublishersModule` implementan el contrato `base::Module` y se registran
en `ModuleRegistry`. La interfaz admite estados `Available`, `Installed`, `Configured`,
`Enabled`, `Running`, `Disabled`, `Uninstalled` y errores; no implica carga dinámica de
binarios en runtime.

## 6. Identidad y configuración de compilación

`include/core/Version.hpp` fija `SEMA_FW_VERSION="1.117.0"` y exporta versiones a Base.
`include/hw/HwProfile.hpp`:

1. Incluye `config_master.h`.
2. Resuelve board y defaults `SEMA_*`.
3. Exporta macros `BASE_*` únicamente si todavía no existen.
4. Comprueba coherencia web/Ethernet y selección única de PHY.

Esto mantiene los flags `SEMA_USE_*` para usuarios sin obligarlos a migrar a otro nombre.

## 7. Infraestructura Base consumida

| API | Responsabilidad |
|---|---|
| `base::SemaCore` | Setup/loop, apply*, accesores a servicios |
| `base::ConfigManager` | JSON, validación, migración y rollback |
| `base::SensorManager` | Registro/lectura/calibración y vector de mediciones |
| `base::HistoryStore` | LittleFS/Flash/SD, rotación, agregación y poda |
| `base::HttpServer` | Dashboard, REST, WebSocket, RBAC y OTA |
| `base::PowerManager` | Perfiles, wake sources y deep sleep |
| `base::EthernetManager` | LAN8720A/W5500; implementación en Base 0.14.1 |
| `base::RtcManager` | DS3231/DS3234/PCF2129/DS1305/DS1302 |
| `base::AdcSpiManager` | MCP3008/MCP3208 |
| `base::Mcp23s17Manager` | GPIO SPI, IRQ y multi-chip |
| `base::ShiftRegisterManager` | 74HC595 y cascada 74HC165 |

Las firmas se documentan en [ESP32-Base: API y módulos](../esp32-base/API-y-modulos.md).

## 8. Eliminaciones de 1.117.0

| Eliminado | Sustituto / motivo |
|---|---|
| `include/core/prediction/Forecast.hpp`, `src/core/prediction/Forecast.cpp` | `ForecastEngine` |
| `include/core/derived/DerivedEngine.hpp`, `src/core/derived/DerivedEngine.cpp` | `DerivedCalculator` |
| `src/core/EthernetManager.cpp` | Implementación `base::EthernetManager` en Base |
| `unity_build.py`, `unity_build_full.py`, `build_response_file.py`, `src/unity_build.cpp` | Builds PlatformIO normales; no hay generador Unity |
| `gen_gridstack.py` | Gridstack fue retirado en 1.114.0 |
| Workflow local ignorado sin `jobs` | No era CI funcional |
| Scripts/notas/planes obsoletos | Documentación canónica en Docs y ADR 0015 |

Las entradas antiguas del changelog pueden mencionar esos archivos como registro
histórico; no son instrucciones para reintroducirlos.

## 9. Tests

Los suites existentes cubren `DerivedCalculator`, `ForecastEngine` y `SemaSensorFactory`.
Compilan/enlazan en `esp32doit-devkit-v1` y fueron ejecutados en CP210x `COM4` con
resultados 14/14, 13/13 y 3/3, respectivamente. Los diez builds, las comprobaciones
V3/V4, las nueve imágenes LittleFS, los 19 binarios y los 18 hashes OTA se documentan
por comandos y resultados observados en [Pruebas y validación](Pruebas-y-validacion.md).

## Ver también

- [Arquitectura](Arquitectura.md) · [Guía de desarrollo](Guia-de-desarrollo.md)
- [DERIVED](DERIVED.md) · [FORECAST](FORECAST.md) · [SENSOR_FACTORY](SENSOR_FACTORY.md)
- [ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md)
