---
tags:
  - sema
  - arquitectura
---

# Arquitectura

> **Tipo:** Concepto | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0  
> **Infraestructura:** ESP32-Base v0.14.1

## 1. Principio

> **El hardware define las capacidades. La configuración web define cómo se utilizan.**

SEMA separa hardware, drivers, modelo de medición, servicios de infraestructura y lógica
meteorológica. La regla D-0061 fija la propiedad actual: Base infraestructura; SEMA
dominio e identidad/configuración.

## 2. Capas

```text
┌──────────────────────────────────────────────────────────────┐
│ SEMA — dominio meteorológico                                │
│ drivers · SemaSensorFactory · DerivedCalculator             │
│ ForecastEngine · WeatherPublishers · SemaGlue               │
├──────────────────────────────────────────────────────────────┤
│ base::CoreHooks — frontera de dominio                       │
├──────────────────────────────────────────────────────────────┤
│ ESP32-Base — infraestructura                                │
│ SemaCore · ConfigManager · Scheduler · EventBus             │
│ SensorManager · HistoryStore · RuleEngine · HttpServer      │
│ WiFi/Ethernet · publishers HTTP/MQTT · buses/expansores     │
├──────────────────────────────────────────────────────────────┤
│ Consumidor — identidad y hardware                           │
│ config_master.h · Version.hpp · HwProfile.hpp               │
├──────────────────────────────────────────────────────────────┤
│ Arduino-ESP32 · ESP-IDF · FreeRTOS · PlatformIO             │
└──────────────────────────────────────────────────────────────┘
```

Los tres headers de la capa consumidor pertenecen a SEMA. Base no publica copias que
puedan imponer otra versión o board.

## 3. Arranque y hooks

`src/main.cpp` registra el dominio y delega en Base:

```cpp
sema::registerDomainHooks();
base::SemaCore::instance().setup();
```

`base::coreHooks()` contiene punteros para creación de sensores, defaults, derivadas,
pronóstico, JSON web, veleta y tareas horarias. Base invoca solo los hooks configurados;
no incluye drivers meteorológicos.

El ciclo principal ejecuta `base::SemaCore::instance().loop()`, scheduler, módulos y
servicios habilitados.

## 4. Flujo de datos

```text
SensorManager.readAll()
       │ Measurement{sensor, channel, measurement, value, unit, quality, sequence}
       ▼
calibración por canal
       ▼
CoreHooks.computeDerived → DerivedCalculator
       ▼
       ├─ HistoryStore.append → LittleFS / Flash / SD
       ├─ CoreHooks.forecastAddSample → ForecastEngine
       ├─ PublisherManager.enqueue → HTTP / MQTT
       ├─ RuleEngine.evaluate → EventBus → EventLog
       └─ HttpServer.broadcastMeasurements → WebSocket
```

`DerivedCalculator` es el único motor derivado activo. `ForecastEngine` implementa
`base::IForecast`; `Forecast` y `DerivedEngine` legacy fueron eliminados.

## 5. Configuración e identidad

- `ConfigManager` carga/valida/migra/aplica JSON y conserva rollback.
- `/config.json` reside en LittleFS; NVS guarda valores pequeños.
- `Version.hpp` exporta SEMA 1.117.0 a `BASE_FW_VERSION`.
- `HwProfile.hpp` resuelve primero SEMA y después exporta `BASE_*`.
- Los flags públicos `SEMA_USE_*` permanecen estables.

La selección de hardware no es una colección de cambios locales dispersos: cada entorno
elige un perfil y un CSV de particiones. Las capacidades opcionales se compilan según
flags y se configuran en runtime cuando el perfil lo permite.

## 6. Modular y PCB

| Modo | Flag | Comportamiento |
|---|---|---|
| Modular | `SEMA_PINS_FROM_FILE=0` | Pines/buses configurables dentro de las restricciones del perfil |
| PCB fija | `SEMA_PINS_FROM_FILE=1` | El perfil impone pines y reduce edición runtime |

C3/S2 compilan sin web/Ethernet y usan ESP-NOW. Los perfiles W5500 seleccionan una única
PHY. La PCB WROOM conserva CS/IRQ compartidos y excepciones strapping documentadas; esas
decisiones eléctricas no se reescriben en la abstracción Base.

## 7. Almacenamiento

| Servicio | Responsabilidad |
|---|---|
| `NvsStore` | Claves pequeñas y contador de arranques |
| `ConfigManager` | `/config.json` en LittleFS |
| `EventLog` | `/events.jsonl` en LittleFS |
| `HistoryStore` | `/history.jsonl` y `.agg` en LittleFS/Flash/SD |

`storage.backend` selecciona el histórico. LittleFS y Flash usan la API LittleFS interna
en esta versión; SD requiere tarjeta habilitada. La poda se programa cada hora.

## 8. Seguridad y OTA

`HttpServer` implementa autenticación por clave/sesión y RBAC con cuatro roles. OTA usa
particiones A/B, SHA-256 y, cuando se configuran clave pública y cabecera, ECDSA/P-256.
El transporte local sigue siendo HTTP sin TLS nativo.

## 9. Energía

`PowerManager` aplica perfiles y fuentes de wake. Tras una lectura, `SemaCore` entra en
deep sleep si el perfil es LowPower/UltraLowPower, no está en AP, hay sensores y la
duración es positiva. Timer es fallback; `energy.rain_pin` agrega wake por lluvia.

## 10. Concurrencia y fallos

El scheduler coordina trabajos periódicos y `HealthMonitor` registra heartbeats.
`Watchdog` protege el loop. El diseño no debe interpretarse como prueba de que cada bus
usa una task FreeRTOS independiente: la implementación vigente es la fuente.

Los fallos opcionales no deben invalidar el modelo completo: un sensor puede quedar
offline, una SD puede faltar y un publicador puede no tener destino. El histórico interno
permite operar sin SD; la telemetría local no depende de Internet.

## 11. Qué no pertenece a la arquitectura actual

- Clases `Forecast`/`DerivedEngine` legacy.
- Copia SEMA de `EthernetManager.cpp`.
- Gridstack y su generador.
- Generadores Unity/workarounds de build.
- Headers de identidad concretos distribuidos por Base.
- Servidor Central multiestación dentro del firmware.

Los ADR históricos explican decisiones de su fecha; esta página y la
[Referencia de código](Referencia-de-codigo.md) describen la implementación actual.

## Ver también

- [Módulos y ciclo de vida](Modulos-y-ciclo-de-vida.md) · [Diagramas](Diagramas.md)
- [Tareas y concurrencia](Tareas-y-concurrencia.md)
- [ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md)
- [ESP32-Base: arquitectura](../esp32-base/Arquitectura.md)
