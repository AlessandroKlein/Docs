---
tags:
  - sema
  - adr
  - runtime
---

# 0008. FreeRTOS Runtime with Adaptive SMP and `AUTO` Affinity

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin Decisions:** D-0012, D-0013, D-0014, D-0039, D-0052, D-0053

## Context

The ESP32 has two cores and an SMP-enabled FreeRTOS; other variants (S2, C3, C6) have only one. Pinning tasks to a specific core or depending on two cores breaks portability. Furthermore, exposing FreeRTOS priorities to the end user turns configuration into a minefield.

## Decision

FreeRTOS is the runtime (D-0012), but **SEMA does not couple to its API**: there is a custom RT abstraction layer (D-0039, `include/core/runtime/Task.hpp`). Rules:

- **Adaptive SMP** (D-0013, D-0038): both cores are leveraged when they exist, without depending on them.
- **Task Affinity `AUTO`** by default (D-0014, D-0053): `xTaskCreate` with `tskNO_AFFINITY`; pinning is only justified by hardware, ISR, latency, or benchmark reasons, and is documented.
- **Runtime profiles**, not free priorities (D-0052): critical → high; acquisition → medium/high; communications → medium; UI/logging → low.
- Advanced task configuration remains in **Expert Mode** (D-0040); normal users work with magnitudes.

## Consequences

- ✅ The same code compiles and runs on both single-core and multicore ESP32.
- ✅ The priority order in the README (P1 core/safety/watchdog … P7 external services) describes the **design intent**.
- ⚠️ **Actual state v1.103.0**: the firmware is **single-threaded**. There is no `xTaskCreate` in use outside `src/core/runtime/Task.cpp`, which is not instantiated from any module today. Everything runs inside the Arduino `loop()` with a cooperative `Scheduler` based on `millis()` (`include/core/Scheduler.hpp`): `core.heartbeat` every 5 s and `sensors.read` every 10 s (`src/core/SemaCore.cpp` §180-198).
- ⚠️ For the same reason, there are no semaphores or queues in use either: "concurrency" is sequential and the `Watchdog` (10 s, `esp_task_wdt`) only monitors `loopTask`.
- ⚠️ The `ModuleRegistry::loopAll()` and `HttpServer::loop()` run on the same thread: a slow HTTP response delays the sensor cycle.

## See Also

- [Decisions](../Decisiones.md) · [Tasks and Concurrency](../Tareas-y-concurrencia.md) ·
  [Performance and Memory](../Rendimiento-y-memoria.md) · [Modules and Lifecycle](../Modulos-y-ciclo-de-vida.md)
