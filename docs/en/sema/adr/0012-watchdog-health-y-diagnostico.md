---
tags:
  - sema
  - adr
  - diagnostics
---

# 0012. Hierarchical Watchdog, Health Monitor and Diagnostics

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin Decision:** D-0019, D-0020, D-0034

## Context

A field device without a screen or console can only be diagnosed over the network. We need (a) to ensure a lockup does not leave the station hung forever and (b) for an operator to see **which** subsystem is failing without being present.

## Decision

1. **D-0019 — Hierarchical Watchdog**: a system watchdog (TWDT) plus a per-task watchdog; each task registers its timeout and "feeds" it on each run.
2. **D-0020 — Health Monitor**: health status retrievable via API and diagnostics.
3. **D-0034 — Diagnostics and Observability**: structured logs (`timestamp, level, module, event, message, code`), metrics, and health.

Verifiable Implementation:

- `Watchdog::begin(10)` calls `esp_task_wdt_init(10, true)` and adds `loopTask`; `SemaCore::loop()` does `watchdog_.feed()` on each iteration (`src/core/SemaCore.cpp`).
- `HealthMonitor` registers two monitored tasks: `core.heartbeat` (timeout 30 s) and `sensors.read` (60 s); `status()` returns `HEALTHY`, `DEGRADED`, or `ERROR` based on online/total sensors, heartbeat, and stalled tasks.
- **D-0034** is exposed at `GET /api/v1/health` (status, uptime, `free_heap`, total/online/error sensors and per-task health) and `GET /api/v1/diagnostics` (firmware, reset reason, log entries and history maximum, tasks, modules, events, and detected I²C devices).

## Consequences

- ✅ If `loop()` blocks for more than 10 s, the TWDT resets the SoC.
- ✅ `restartCount` (the `boots` counter in NVS) and `reset_reason` allow distinguishing a watchdog reset from a manual one.
- ✅ Health status degrades before failing: a single down sensor yields `DEGRADED`, not `ERROR`.
- ⚠️ The "per-task hierarchical watchdog" is **logical**: since there are no FreeRTOS tasks (ADR 0008), `HealthMonitor` only **reports** the stalled task; it does not restart it nor feed the TWDT per task.
- ⚠️ **Structured logs pending**: currently output is `Serial.printf` with free-form text (e.g., `[cfg]`, `[ALARM]`, `I²C 0x76 → BME280`); there is no log JSON or error `code`.
- ⚠️ `system.log_level` is saved and shown in the web UI, but does not filter serial output.

## See Also

- [Decisions](../Decisiones.md) · [Diagnostics and Health](../Diagnostico-y-salud.md) · [Troubleshooting](../Solucion-de-problemas.md) · [Identity and States](../Identidad-y-estados.md)
