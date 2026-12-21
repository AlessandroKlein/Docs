---
tags:
  - sema
  - adr
  - architecture
---

# 0004. Typed Event Bus to decouple modules

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Source decision:** D-0008, D-0045

## Context

React to what happens at the station (rain, lightning strike,
threshold alarm, network outage) cannot be resolved with direct calls between
modules: each new interested party would require modifying the module that detects the fact,
and slow external service could block the acquisition.

## Decision

An internal **Typed Event Bus** (D-0008, D-0045): Producers publish and
Consumers subscribe by type, without knowing each other.

```cpp
// include/core/EventBus.hpp
enum class EventType : uint8_t { Sensor, Rain, Lightning, Battery, Network,
                                 Alarm, System, Wake, Sleep };
enum class Severity : uint8_t { Debug, Info, Notice, Warning, Error, Critical };
struct Event { uint32_t id, timestampMs; String source;
               EventType type; Severity severity; int32_t value;
               String correlationId, target; };
```

- The bus (`EventBus::publish` / `subscribe`) is synchronous and cooperative: the handler
  runs in the context of who publishes.
- `EventLog` subscribes to **all** types in its constructor and persists events
  in LittleFS (`/events.jsonl`).
- The `RuleEngine` publishes `Alarm` events that the Core registers on the bus.

## Consequences

- ✅ Adding a consumer (MQTT, webhook, dashboard, wake manager) does not touch the
  producer.
- ✅ `GET /api/v1/events` and `GET /api/v1/alarms` read the `EventLog`
  (100 event buffer in RAM, rotation in LittleFS when reaching 200 lines).
- ⚠️ The payload is a single `int32_t`, insufficient for rich data (a measurement
  complete does not fit in one event); The final structure of the README provided for a payload
  generic.
- ⚠️ All handlers run in the same thread that publishes (there is no queue or
  isolation): A slow handler slows down the loop that published it.
- ⚠️ `EventType` does not have a sentinel `Count`: `EventLog` iterates until `Sleep`
  (`src/core/events/EventLog.cpp` §11, with `TODO` in the code itself).

## See also

- [Decisions](../Decisiones.md) · [Enumerations and types](../Enumeraciones-y-tipos.md) ·
  [Alarms and rules](../Alarmas-y-reglas.md) · [Tasks and concurrency](../Tareas-y-concurrencia.md)
