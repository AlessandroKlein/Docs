---
tags:
  - sema
  - adr
  - architecture
---

# 0001. SEMA is a configurable platform, not a fixed station

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Source decision:** D-0001, D-0002, D-0003

## Context

SEMA has to serve very different installations (indoor or outdoor, with or without
wind, with or without air quality) without maintaining a firmware per variant. There were two
paths: a specific firmware per station, or a **single platform** whose behavior
It is defined by configuration. In parallel, mix sensor drivers, measurement logic
and services (web, MQTT, storage) in the same block makes changing a sensor
Drag all the rest.

## Decision

The single platform is adopted and the system is separated into three decoupled layers
(D-0001, D-0002):

```text
Hardware (GPIO, I²C, SPI, UART, ADC, RS485, CAN, 1-Wire, expansores)
        │
        ▼
Sensores (magnitudes: temperatura, humedad, presión, luz, UV, CO₂, PM, viento, lluvia…)
        │
        ▼
Servicios (web, API REST, WebSocket, MQTT/HTTP, storage, OTA, energía)
```

Associated rules:

1. **Hardware defines capabilities; web settings define how they are used.**
2. **The Core never depends on optional modules**: an optional failure does not stop the
   acquisition.
3. The **storage and protocols are abstractions of the Core**, not modules that
   contaminate the meteorological core (corrected D-0003): SEMA works without microSD,
   but the Core **knows** the concept of storage.

## Consequences

- ✅ A single firmware: connecting a sensor means wiring it and declaring it in `sensors[]`.
- ✅ Interchangeable drivers after stable interfaces: `Sensor`
  (`include/core/sensors/Sensor.hpp`), `Publisher`
  (`include/core/publishers/Publisher.hpp`), `Module` (`include/core/Module.hpp`) and
  `KeyValueStore` (`include/core/storage/Storage.hpp`).
- ✅ `SemaCore::applySensors()` (`src/core/SemaCore.cpp` §270-315) assemble the catalog
  from `config.sensors[]` or drops to the fixed catalog of `BoardProfile.hpp`.
- ⚠️ Cost: each measurement is a `Measurement` with 5 `String`; the canonical model
  costs RAM and copies (see ADR 0003).
- ⚠️ "Modular" today means **compile + configuration**: no dynamic loading
  of modules in runtime (see ADR 0014).
- ⚠️ The `Capability` enum declares 16 capabilities, but the base profile is loaded by hand
  in `SemaCore::setup()` (see ADR 0002).

## See also

- [Decisions](../Decisiones.md) · [Architecture](../Arquitectura.md) ·
  [Modules and life cycle](../Modulos-y-ciclo-de-vida.md) ·
  [Code reference](../Referencia-de-codigo.md)
