---
tags:
  - sema
  - roadmap
---

# Mejoras y roadmap — SEMA

> **Tipo:** Roadmap | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 1.117.0

Consolida los antiguos pendientes y mejoras con el estado verificado del código.
Leyenda: ✅ implementado · 🔄 parcial · ⬜ pendiente · — fuera de alcance.

## 1. Definition of Done actual

| Área | Estado | Alcance verificado |
|---|:---:|---|
| Core y scheduler | ✅ | `base::SemaCore`, EventBus, módulos y tareas |
| Configuración | ✅ | JSON, LittleFS, validación, migración y rollback |
| Sensores | ✅ | Drivers SEMA y validación de factoría |
| Derivadas/pronóstico | ✅ | `DerivedCalculator` y `ForecastEngine` |
| API/dashboard/WebSocket | ✅ | En builds con web habilitada |
| Alarmas/calibración | ✅ | Reglas y calibración por canal |
| Histórico | ✅ | LittleFS/Flash/SD y retención horaria |
| RBAC | ✅ | `viewer`, `operator`, `admin`, `central_server` |
| OTA | ✅ | A/B, SHA-256 y ECDSA/P-256 opcional |
| Deep sleep | ✅ | Timer/GPIO en perfiles LowPower/UltraLowPower |
| Buses y expansores | ✅ | Según flags y hardware del perfil |
| Tests automatizados | 🔄 | Tres suites Arduino; compilación/enlazado verificado, ejecución en hardware pendiente |
| Diez builds | 🔄 | Matriz definida; resultado final no afirmado en esta documentación |

## 2. Pendientes de software

| Prioridad | Ítem | Estado | Siguiente resultado observable |
|:---:|---|:---:|---|
| 1 | TLS/HTTPS local | ⬜ | Servidor con certificado y sin credenciales en claro |
| 1 | Store & Forward uniforme | 🔄 | Cola persistente, reintentos y recuperación comprobada |
| 2 | Diagnóstico por sensor | 🔄 | Error específico, último contacto y causa por driver |
| 2 | Pruebas en hardware | 🔄 | Los tres mensajes de éxito observados por serial en WROOM |
| 2 | CI de firmware | ⬜ | Workflow público que construya las configuraciones declaradas |
| 2 | Cobertura y tests de API | ⬜ | Contratos REST y migraciones con aserciones automatizadas |
| 3 | Gestión de módulos instalables | 🔄 | Instalación/desinstalación real, permisos y recuperación de errores |
| 3 | Medición de corriente/energía | ⬜ | Consumo en A/Wh y estado de carga, no solo tensión |
| 3 | Gestión MPPT | ⬜ | Control y telemetría de carga solar validados con hardware |

## 3. Hardware por validar

La presencia de un driver no prueba el dispositivo físico. Estas validaciones necesitan
módulos, instrumentación y estaciones reales:

- MCP23017/MCP23S17, 74HC595/165, ADS1115 y MCP3008/MCP3208.
- AS3935, radiación por ADC, CO y calidad de aire.
- RS485/Modbus, CAN, LoRa, Zigbee y transceivers.
- LAN8720A y W5500 en cada diseño, incluidos CS/IRQ compartidos y pines strapping.
- RTC con batería y wake por sus alarmas.
- Consumo y autonomía en perfiles de bajo consumo.

No se marca ninguna de estas comprobaciones como ejecutada por compilar un environment.

## 4. Expansión domótica

| Fase | Alcance | Estado |
|:---:|---|:---:|
| 0 | Expansores GPIO/PWM/UART/SPI/mux/ADC | ✅ Drivers incorporados; MAX14830 según implementación Base |
| 1 | Modbus TCP, BACnet/IP y transceivers | ✅ Implementación software; validación física separada |
| 2 | Mesh ESP-NOW y nodos C3/S2 sin web | ✅ Implementado |
| 3 | Coordinador y modelo árbol Casa→Habitación→Dispositivo→Capacidad | ⬜ |
| 4 | Radio C6/H2 (Zigbee/Thread/Matter) y concentradores BLE | ⬜ |

La decisión inicial fue usar ESP-NOW antes de una malla más compleja. Las fases 3 y 4 no
deben describirse como capacidades actuales.

## 5. Compatibilidad multi-SoC

La abstracción de chip y las capabilities permiten compartir código entre targets, pero
solo los diez entornos listados en [Compilación y flasheo](Compilacion-y-flasheo.md) son
configuraciones activas. H2/C5/C61/P4 no se agregan a la matriz por tener nombres en una
hoja de ruta; P4 permanece deshabilitado.

Al agregar un SoC hacen falta: board real, perfil de capacidades, particiones, flags,
revisión de pines, build y pruebas del hardware afectado.

## 6. Fuera de alcance de SEMA

| Ítem | Motivo |
|---|---|
| Servidor Central multiestación, mapas y alertas globales | Proyecto separado; SEMA expone API/MQTT/HTTP y autenticación |
| Dashboard agregado de múltiples estaciones | Pertenece a esa capa central |
| Protocolos de radio que requieran otro stack no integrado | Se evalúan en fases futuras sin anunciar compatibilidad previa |

## 7. Deuda evitada en 1.117.0

- No se restauran `Forecast`/`DerivedEngine` legacy.
- No se mantiene una segunda copia SEMA de `EthernetManager`.
- No se agregan workarounds Unity ni flags `-j 1` permanentes.
- No se renombra la API pública `SEMA_USE_*`: el puente a `BASE_*` vive en `HwProfile.hpp`.
- No se fija Base por rama o ruta local en producción.
- No se alteran pines PCB confirmados para ocultar conflictos de diseño.

## 8. Regla de actualización

Un ítem pasa a ✅ solo con evidencia del comportamiento indicado. Compilación, ejecución
en hardware y publicación son resultados diferentes. Las ideas no comprometidas van en
[Futuro](Futuro.md); los hitos completados, en [CHANGELOG](CHANGELOG.md) y
[Evolución](Evolucion.md).
