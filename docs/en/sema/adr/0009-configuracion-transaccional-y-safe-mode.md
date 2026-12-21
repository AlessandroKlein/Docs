---
tags:
  - sema
  - adr
  - configuration
---

# 0009. Transactional configuration with rollback and Safe Mode

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Source decision:** D-0023, D-0024, D-0042

## Tracking at 1.117.0

`ConfigManager::migrate()` is implemented together with validation, application
transactional and rollback. The full Safe Mode described as an extension is not a given.
implemented unless specifically evidenced in the code.

## Context

The configuration is edited from the browser, often remotely. A JSON
invalid, a wrong pin or a write failure can leave the station inaccessible. ago
Applying configuration needs to be an **atomic** operation: or it remains applied and
persisted, or nothing changes.

## Decision

**Transactional configuration with rollback** (D-0023) on a hierarchical scheme
versioned `schema_version = 1` (D-0042):

```text
validar → aplicar en memoria → persistir en LittleFS → verificar
                                   │
                                   └── si falla: restaurar el estado anterior
```

- `ConfigManager::apply()` saves a `backup_` before writing and restores it if
  `save()` fails (`src/core/ConfigManager.cpp` §89-101).
- `validate()` rejects `schema_version != 1`, `station.id` empty, `mode` other than
  `STA`/`AP` and `storage.backend` outside of `littlefs`/`flash`/`sd`.
- `applyJson()` parses to a new `Config` and only then applies: a malformed JSON
  does not touch the live configuration.
- **Safe Mode** (D-0024): If the configuration is invalid or the boot fails, the
  station boots in minimal recovery mode (AP + basic web).
- Each section has defaults; missing fields are completed with
  `doc["sección"]["clave"] | default`.

## Consequences

- ✅ An invalid `PUT /api/v1/config` responds with an error and leaves the station running.
- ✅ The config is self-describing and versionable: `schema_version` enables migrations
  future without breaking installations.
- ✅ Hot reload: after applying, the Core re-applies sensors, rules, calibration, GPIO,
  publishers and buses **without restart** (`HttpServer::onConfigPut()`, §1871-1894).
- ✅ `ConfigManager::migrate()` handles supported earlier schemas. Every new incompatible
  schema needs an explicit migration and tests with the consumer's JSON.
- ⚠️ **Safe Mode is not implemented** as a boot mode: if `load()` fails,
  they use defaults and it follows; recovery AP only appears when `network.mode`
  is other than `STA` or there is no SSID. Failed boot detection (counter
  reboots) registers (`boots` on NVS, `restartCount`) but does not change the mode.

## See also

- [Decisions](../Decisiones.md) · [Configuration](../Configuracion.md) ·
  [Configuration reference](../Referencia-configuracion.md) · [Identity and states](../Identidad-y-estados.md)
