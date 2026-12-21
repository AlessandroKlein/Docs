---
tags:
  - sema
  - configuration
---

# Configuration

> **Type:** Configuration | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

SEMA uses a JSON document with `schema_version: 1`, managed by `base::ConfigManager` from ESP32-Base 0.14.1.

## 1. Persistence

| Data | Location |
|---|---|
| Configuration | LittleFS `/config.json` |
| Boot counter | NVS namespace `sema`, key `boots` |
| Events/alarms | LittleFS `/events.jsonl` |
| Historical | LittleFS/Flash/SD per `storage.backend` |

`storage.backend` does not change the location of `/config.json`: it selects the **historical** backend. `littlefs` and `flash` use the internal LittleFS API; `sd` requires an available card.

## 2. Structure

The `Config` object includes:

| Section | Content |
|---|---|
| `station` | ID and name |
| `network` | STA/AP, credentials, hostname, mDNS, and IP |
| `system` | Time zone, NTP, units, language, update channel, and domain data |
| `storage` | Backend, retention, SD, and CS |
| `security` | Keys, login, roles, and OTA public key |
| `energy` | Rain wake pin |
| `publishers` | Webhook and MQTT |
| `sensors[]` | Sensor catalog |
| `rules[]` / `calibrations[]` | Alarms and calibration |
| `gpio[]` / expanders | GPIO, RTC, ADC SPI, MCP23S17, shift, and other managers |
| `modbus`, `can`, `lora`, `zigbee`, `ethernet` | Optional communications |
| `i2c_sda`, `i2c_scl` | Shared I²C bus |

Missing keys take defaults when parsing; unknown ones are ignored. The key-by-key reference is in [Configuration Reference](Referencia-configuracion.md).

## 3. Editing

| Method | Scope |
|---|---|
| Web `/config/*` | Network, system, security, wind vane, sensors, and buses sections |
| `PUT /api/v1/config` | Full document |
| `POST /api/v1/config/<sección>` | Handler-specific scope |
| `POST /api/v1/backup` | Restoration via transactional path |
| `POST /api/v1/security/keys` | Addition/removal of additional keys |

Authentication depends on the handler and the required role. OTA requires an appropriate key/role; a cookie is not sufficient when the handler explicitly calls `authorized()`.

## 4. Transactional application and migration

```text
JSON → parseInto → migración de esquema si corresponde → validate
     → backup en RAM → apply → save en LittleFS
     → OK o rollback de la copia anterior
```

`ConfigManager::migrate()` is implemented. The overload `applyJson(json, &error)` allows reporting the rejection reason. A configuration from a previously supported schema version must not be treated as invalid merely because it has a different number.

The transaction protects the in-RAM copy against validation/persistence failure. It does not replace an external backup or a reboot test.

## 5. Hot application and reboot

`SemaCore` offers `applySensors`, `applyRules`, `applyCalibrations`, `applyGpio`, `applyPublishers`, `applyShift` and conditional methods for RTC, SPI ADC, expansions, and buses. Handlers reuse those methods according to their scope.

| Change | Application |
|---|---|
| Rules/calibrations/publishers | Hot via `apply*` |
| Sensors and derivatives | Hot when rebuilding the catalog |
| Security keys | Read on subsequent checks |
| `storage.retention_days` | Used by scheduled pruning |
| `storage.backend` | Selects the backend at setup/configuration; verify the application point before changing media |
| Network, SD, and profile pins | May require reboot or be blocked by `SEMA_PINS_FROM_FILE=1` |
| Flags `SEMA_USE_*`, board, version | Recompilation |

Do not assume that a partial endpoint accepts all keys from the full document. The UI and the specific handler determine which fields are edited.

## 6. Fixed pins

With `SEMA_PINS_FROM_FILE=1`, `ConfigManager::applyHwProfile()` enforces the profile pins for the covered resources. The web configuration must not be presented as a way to redefine a fixed PCB. With `=0`, modular configuration remains limited by valid GPIOs, SoC peripherals, and electrical conflicts.

`config_master.h` centralizes compile-time definitions and validations; `HwProfile.hpp` exports the `SEMA_*` → `BASE_*` bridge.

## 7. History and security

Internal storage example:

```json
"storage": {
  "backend": "littlefs",
  "retention_days": 30,
  "sd_enabled": false,
  "sd_cs": 4
}
```

Example of roles and OTA (illustrative values, not real credentials):

```json
"security": {
  "api_key": "cambiar-admin",
  "extra_keys": "{\"lectura\":\"cambiar-lectura\"}",
  "roles": "{\"lectura\":\"viewer\"}",
  "otaPubKey": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"
}
```

Do not publish the full JSON without reviewing secrets: configuration and backups may include Wi-Fi, API, MQTT keys and passwords.

## 8. Diagnostics

```bash
curl -H "X-API-Key: <clave>" http://sema-001.local/api/v1/config
curl http://sema-001.local/api/v1/system
curl http://sema-001.local/api/v1/diagnostics
```

Before saving: validate JSON, role, board, and backend. After: verify persistence with a read and, when the change requires it, a controlled reboot.

## See also

- [Configuration Reference](Referencia-configuracion.md)
- [Modifiable Variables](Variables-modificables.md) · [CONFIG_MASTER](CONFIG_MASTER.md)
- [Storage and History](Almacenamiento-e-historico.md) · [Security](Seguridad.md)
