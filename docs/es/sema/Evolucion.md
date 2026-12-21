---
tags:
  - sema
  - roadmap
---

# Evolución

> **Tipo:** Roadmap histórico | **Estado:** Estable | **Fecha:** 2026-12-17 | **Firmware:** v1.117.0

Esta página consolida el estado de evolución y el antiguo documento de continuación.
Las versiones históricas describen cuándo llegó cada capacidad; el estado operativo
actual es **SEMA 1.117.0 + ESP32-Base 0.14.1**.

## 1. Fases de desarrollo

| Fase | Tema | Estado actual |
|:---:|---|---|
| 1 | Core, configuración, web y diagnóstico | ✅ Infraestructura en Base; configuración transaccional y migración |
| 2 | Sensores básicos | ✅ Drivers y factoría de dominio |
| 3 | Expansión GPIO/ADC | ✅ MCP23017/MCP23S17, 74HC595/165, ADS1115 y ADC SPI en Base |
| 4 | Meteorología | ✅ Viento, lluvia, radiación, UV, rayos, derivadas y pronóstico |
| 5 | Calidad ambiental | ✅ CO₂/eCO₂, partículas y CO según drivers habilitados |
| 6 | Industrial | ✅ Modbus RTU/TCP, CAN/TWAI y BACnet/IP según flags |
| 7 | Comunicaciones remotas | 🔄 LoRa, Zigbee, Ethernet, MQTT y mesh; Servidor Central externo |
| 8 | Energía | 🔄 Batería, perfiles y deep sleep; MPPT/consumo eléctrico pendientes |
| 9 | Plataforma distribuida | ⬜ Agregación multiestación, mapas y alertas en otro proyecto |

## 2. Hitos arquitectónicos

### Core y almacenamiento

- Configuración JSON versionada y persistencia en LittleFS `/config.json`.
- Eventos y alarmas en LittleFS; NVS para valores pequeños.
- Histórico LittleFS/Flash/SD con rotación, agregación y poda horaria.
- Scheduler, EventBus, HealthMonitor, Watchdog y ModuleRegistry en Base.

### Dominio meteorológico

- Catálogo configurable con detección I²C y drivers por interfaz.
- `DerivedCalculator` como único motor derivado activo, con propagación de `Quality`.
- `ForecastEngine` con modelos por magnitud y persistencia horaria.
- `SemaSensorFactory` con catálogo dinámico y validación ADC/PCNT por flags reales.

### Seguridad y operación

- API keys, sesión web, rate limiting y claves adicionales.
- RBAC `viewer`/`operator`/`admin`/`central_server`.
- OTA A/B, SHA-256 y verificación opcional ECDSA/P-256.
- Deep sleep desde el ciclo de `SemaCore` en perfiles de bajo consumo, con timer y GPIO.

## 3. Extracción y consumo de ESP32-Base

La separación comenzó moviendo runtime, configuración, red, web, almacenamiento y buses
fuera del árbol SEMA. Después se introdujeron hooks para que Base no conociera el
catálogo ni las fórmulas meteorológicas.

En 1.117.0 / Base 0.14.1 se completa la frontera:

```text
SEMA main.cpp
    └─ sema::registerDomainHooks()
          └─ base::coreHooks()
                └─ base::SemaCore::setup()/loop()
```

- Base posee `src/core/EthernetManager.cpp`.
- El consumidor posee `HwProfile.hpp`, `Version.hpp` y `config_master.h`.
- `HwProfile.hpp` traduce `SEMA_*` a `BASE_*` sin romper la API pública de SEMA.
- La dependencia se fija al tag `v0.14.1`.
- Se eliminan `Forecast` y `DerivedEngine` legacy, la copia local de Ethernet y los
  workarounds de Unity.

La decisión y los riesgos del plan original se conservan en
[ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).

## 4. Estado funcional actual

| Área | Estado |
|---|---|
| API/dashboard | Implementados en entornos con `SEMA_USE_WEB=1` |
| Nodos ligeros | C3/S2 sin web/Ethernet; ESP-NOW habilitado |
| Pines | Modular y PCB fija coexisten mediante `SEMA_PINS_FROM_FILE` |
| RBAC | Implementado para autorización API |
| OTA firmado | ECDSA/P-256 opcional con clave pública y `X-Signature` |
| Histórico sin SD | Implementado con LittleFS/Flash |
| Deep sleep | Implementado; condicionado a perfil, modo distinto de AP y sensores |
| Tests | Tres suites ejecutados en CP210x `COM4`: DerivedCalculator 14/14, ForecastEngine 13/13 y SemaSensorFactory 3/3 por serial directo |
| Matriz de diez builds | Diez entornos `SUCCESS`; identidades V3, puentes V4 y WROOM normal restaurado verificados |
| Artefactos | Nueve LittleFS, 19 binarios y 18 hashes OTA verificados; `demo` excluido solo de OTA |

## 5. Trabajo diferido

- TLS/HTTPS nativo.
- Store & Forward persistente y uniforme.
- Gestión MPPT, corriente y energía consumida.
- Coordinador domótico con modelo Casa→Habitación→Dispositivo→Capacidad.
- Integración radio C6/H2 para Thread/Matter y concentradores BLE.
- Servidor Central multiestación, que permanece fuera del repositorio SEMA.

El detalle accionable está en [Mejoras y roadmap](Mejoras-y-roadmap.md); las ideas
exploratorias, en [Futuro](Futuro.md).

## 6. Flujo de continuación

1. Leer [Referencia de código](Referencia-de-codigo.md) y la decisión D-0061.
2. Revisar el área temática y los ADR antes de modificar la frontera Base.
3. Compilar los entornos afectados y los tres suites sin confundir build con ejecución.
4. Actualizar versión, changelog, manifest y documentación cuando corresponda.
5. Realizar operaciones GitHub con `gh` y validar Docs con su script antes de MkDocs.

## Ver también

- [CHANGELOG](CHANGELOG.md) · [Registro de cambios](Registro-de-cambios.md)
- [Decisiones](Decisiones.md) · [Mejoras y roadmap](Mejoras-y-roadmap.md)
- [Compatibilidad de versiones](Compatibilidad-de-versiones.md)
