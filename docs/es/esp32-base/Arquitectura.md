---
tags:
  - esp32-base
  - arquitectura
---

# Arquitectura

> **Tipo:** Concepto | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

## 1. Separación de responsabilidades

```text
Aplicación consumidora
  ├─ identidad: Version.hpp / HwProfile.hpp / config_master.h
  ├─ dominio: sensores, reglas de negocio, JSON específico
  └─ main.cpp: registra CoreHooks y arranca SemaCore
                         │
                         ▼
ESP32-Base
  ├─ runtime: SemaCore, Scheduler, ModuleRegistry, EventBus
  ├─ datos: ConfigManager, Measurement, HistoryStore, EventLog
  ├─ servicios: WiFi/Ethernet, HttpServer, publishers, OTA
  └─ hardware genérico: GPIO, RTC, ADC, buses y expansores
                         │
                         ▼
Arduino-ESP32 / ESP-IDF / PlatformIO
```

Base no conoce el significado de una magnitud de dominio. Trabaja con `Measurement`,
`SensorSpec` y callbacks.

## 2. `SemaCore`

`base::SemaCore` es singleton y ofrece `setup()`/`loop()`. En setup inicializa storage,
configuración, capacidades, sensores, red, web, publicadores, reglas, scheduler y módulos
habilitados. En loop ejecuta servicios y trabajos periódicos.

Los métodos `applySensors()`, `applyRules()`, `applyCalibrations()`, `applyGpio()`,
`applyPublishers()` y los `apply*` condicionales reaplican configuración. Los accessors
como `config()`, `sensors()`, `history()`, `events()` y `modules()` exponen los servicios
reales, no copias.

## 3. Módulos

`base::Module` define `id()` y `version()` como operaciones puras y un ciclo por defecto:

```text
Available → Installed → Configured → Enabled → Running
                    └→ Disabled / Uninstalled / *Error
```

`ModuleRegistry::registerModule(Module&)` almacena referencias; el consumidor conserva la
propiedad y vida de los objetos. `enableAll()` conduce habilitación/arranque y `loopAll()`
ejecuta los módulos registrados. No hay carga dinámica de binarios implícita.

## 4. Configuración y mediciones

`ConfigManager` mantiene `Config`, valida, migra, serializa y aplica JSON con backup para
rollback. `SensorManager` administra drivers `Sensor` y produce `Measurement` con unidad,
calidad y secuencia.

Las magnitudes derivadas se calculan en el hook de dominio, no en una fórmula fija de Base.

## 5. Almacenamiento y publicación

- `NvsStore`: interfaz `KeyValueStore` sobre Preferences.
- `HistoryStore`: JSONL, rotación, agregación, poda y backends LittleFS/Flash/SD.
- `EventLog`: eventos/alarmas persistentes en LittleFS.
- `PublisherManager`: publicadores HTTP/MQTT registrados y cola de publicación asíncrona
  en memoria según implementación.

La disponibilidad de SD no es requisito para el histórico interno.

## 6. Red y web

`WiFiManager` y `EthernetManager` son independientes. `HttpServer` se compila cuando
`BASE_USE_WEB=1` y ofrece dashboard, REST, WebSocket, autenticación, RBAC y OTA.
Los endpoints específicos del dominio llegan por hooks JSON.

## 7. Hardware condicional

Los `BASE_USE_*` controlan includes, miembros y llamadas de cada gestor. RTC, ADC SPI,
MCP23S17 y demás expansiones quedan off por defecto salvo activación del consumidor.
La selección PHY es numérica y exclusiva.

## 8. Frontera que no debe romperse

- Ningún sensor concreto en Base.
- Ninguna versión/board concreta del consumidor en Base.
- Ninguna segunda implementación de Ethernet en el proyecto.
- Ningún cambio de prefijo obligatorio para usuarios que ya usan flags propios: el
  consumidor puede traducirlos en su `HwProfile.hpp`.

Ver [Integración con consumidores](Integracion-consumidores.md) y
[API y módulos](API-y-modulos.md).
