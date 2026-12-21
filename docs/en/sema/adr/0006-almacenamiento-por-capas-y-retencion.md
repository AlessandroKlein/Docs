---
tags:
  - sema
  - adr
  - storage
---

# 0006. Tiered storage and tiered retention

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decision:** D-0032, D-0046, D-0057

## Tracking in 1.117.0

The historical decision is preserved. In the current implementation `HistoryStore` supports
LittleFS, Flash, and SD selected by `storage.backend`, and `history.prune` runs
hourly. History no longer depends on microSD; internal selectors use the
LittleFS API in Base 0.14.1.

## Context

The station stores things of very different nature: critical configuration (must not
corrupt), measurement history (grows unbounded), events/alarms (few and valuable),
and logs. A single medium or format for everything complicates retention and exposes
configuration to mass deletion. Moreover, microSD cannot be a requirement: the
station must operate without it.

## Decision

**Tiered storage** (D-0032, D-0046) behind a Core abstraction, with
**tiered retention** (D-0057):

```text
Storage API (include/core/storage/Storage.hpp)
 ├── NVS (Preferences)        → contadores de arranque
 ├── LittleFS (flash)         → configuración (/config.json) + eventos/alarmas (/events.jsonl)
 └── microSD (SPI, opcional)  → histórico de mediciones (/history.jsonl + .agg)
```

- `KeyValueStore` is the abstract boundary (`begin`, `getString/putString`,
  `getUInt/putUInt`, `clear`); its only implementation today is `NvsStore` (used
  for `boots` and as a config read fallback). Since v1.114.0 config is written
  to LittleFS `/config.json` (D-0046).
- Retention: recent high resolution is kept and old data is aggregated into
  hourly averages in the `.agg` file instead of being discarded
  (`HistoryStore::aggregate()`, invoked hourly from `SemaCore::loop()`).

## Consequences

- ✅ `storage.retention_days` (default `30`) sets the retention window.
- ✅ Configuration survives a history wipe: they live on different media.
- ✅ `storage.backend` (`"littlefs" | "flash" | "sd"`) selects the history backend at
  runtime. LittleFS and Flash do not require microSD; SD remains optional.
- ✅ Events and configuration use LittleFS independently of the backend selected for
  measurements.
- ⚠️ Config is no longer saved to NVS (D-0046): `ConfigManager::save()` writes
  `/config.json` to LittleFS. NVS only keeps `boots`.

## See also

- [Decisions](../Decisiones.md) · [Storage and history](../Almacenamiento-e-historico.md) ·
  [Backup and restore](../Backup-y-restauracion.md) · [Configuration reference](../Referencia-configuracion.md)
