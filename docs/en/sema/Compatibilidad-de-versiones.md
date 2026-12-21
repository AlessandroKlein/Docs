---
tags:
  - sema
  - versions
  - compatibility
---

# Version Compatibility

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

## 1. SEMA ↔ ESP32-Base Matrix

| SEMA | ESP32-Base | Consumption | Documented Result |
|---|---|---|---|
| **1.117.0** | **0.14.1** | `https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1` | SEMA↔Base integration and three suites compiled/linked; execution on hardware not performed |
| 1.116.0 | 0.12.0 | Historical | Universal SensorFactory, ForecastEngine, and DerivedCalculator expanded |
| 1.115.0 | 0.12.0 | Historical | RBAC, OTA ECDSA, deep sleep, and multi-backend history |

For production, neither a local path nor the `main` branch is used. The Base version lives in
`library.json`; the firmware version lives in the consumer.

## 2. Four Firmware Numbers

`include/core/Version.hpp` defines:

| Constant | Value | Meaning |
|---|---|---|
| `SEMA_FW_VERSION` | `"1.117.0"` | Firmware SemVer version |
| `SEMA_HW_VERSION` | `"rev0"` | Hardware revision |
| `SEMA_CONFIG_SCHEMA_VERSION` | `1` | JSON schema |
| `SEMA_PROTOCOL_VERSION` | `1` | Protocol with central server |

The header exports those values to `BASE_FW_VERSION`, `BASE_HW_VERSION`,
`BASE_CONFIG_SCHEMA_VERSION`, and `BASE_PROTOCOL_VERSION`. The ten environments repeat
`SEMA_FW_VERSION` in build flags and must stay in sync.

## 3. Configuration and Migration

`base::ConfigManager` provides `load()`, `save()`, `apply()`, `applyJson()`, and
`migrate()`. Configuration is stored in LittleFS `/config.json`; NVS is used
for small values like the boot counter.

| Input | Behavior |
|---|---|
| Current schema | Validates and applies |
| Supported legacy schema | `migrate()` updates before validating |
| Incompatible schema | Reports error; does not silently replace a valid application |
| Unknown keys | JSON reader ignores them |
| Persistence failure | Transactional application preserves/restores previous configuration |

`system.updateChannel` and `/api/v1/update/check` recognize update channels. The
check response does not equal a cryptographic verification of the artifact; OTA
uses SHA-256 and, when configured, ECDSA/P-256 signature.

## 4. Backups

`GET /api/v1/backup` returns configuration and metadata; `POST /api/v1/backup` restores
via the same transactional configuration path.

- `backup_version` describes the backup format, not the configuration schema.
- `firmware` is traceability of the exporting device.
- Security and network keys travel in cleartext: protect the file.
- History and events are not replaced by a configuration backup.
- On fixed pins (`SEMA_PINS_FROM_FILE=1`), the profile re-imposes its assignments.

## 5. OTA and Artifact Compatibility

Implemented controls:

- Authorization with sufficient role.
- A/B partitions and `otadata` for rollback.
- SHA-256 via `X-SHA256`.
- ECDSA/P-256 verification when `security.otaPubKey` and `X-Signature` are present.

Artifact selection remains the operator's responsibility: board, flash, and
partitions must match. Do not use the `demo` binary as an OTA update.

## 6. Environments and Artifacts

| Environment | Board ID | Flash | OTA |
|---|---|---:|---|
| `esp32doit-devkit-v1` | `esp32-wroom-4mb` | 4 MB | Yes |
| `esp32-s3-devkitc-1` | `esp32-s3-8mb` | 8 MB | Yes |
| `esp32-c6-devkitc-1` | `esp32-c6-8mb` | 8 MB | Yes |
| `esp32-c3-devkitm-1` | `esp32-c3-4mb` | 4 MB | Yes |
| `esp32-s2-saola-1` | `esp32-s2-4mb` | 4 MB | Yes |
| `esp32-wroom-32u` | `esp32-wroom32u-16mb` | 16 MB | Yes |
| `esp32-wroom-w5500` | `esp32-wroom-w5500` | 4 MB | Yes |
| `esp32-wroom-32u-32mb` | `esp32-wroom32u-32mb` | 32 MB | Yes |
| `esp32-wroom-pcb-w5500` | `esp32-wroom-pcb-w5500` | 4 MB | Yes |
| `demo` | `esp32-wroom-4mb` | 4 MB | Not included in OTA manifest |

The naming convention is `sema_1.117.0_<board>.bin` and
`sema_1.117.0_<board>_littlefs.bin`. The release manifest must include the nine
non-demo boards and their real hashes; this matrix does not assert that the release
has already been published.

## 7. Flags and Headers Compatibility

SEMA maintains `SEMA_USE_*` as public configuration API. `HwProfile.hpp` translates
those values to `BASE_*` at the boundary:

- `BASE_USE_WEB == SEMA_USE_WEB`.
- `BASE_USE_ETHERNET == SEMA_USE_ETHERNET`.
- Exactly one PHY: LAN8720A or W5500.
- `BASE_NATIVE_ETH` is only enabled for native Ethernet MAC.
- PCB profile pins keep their confirmed exceptions.

Base 0.14.1 does not distribute concrete identity headers. The consumer must own:

```text
include/hw/HwProfile.hpp
include/core/Version.hpp
include/config_master.h
```

The `-I$PROJECT_DIR/include` flag from `library.json` allows discovering them when
compiling the library.

## 8. Protocol and Central Server

`SEMA_PROTOCOL_VERSION=1` is exposed via system/diagnostics. The multi-station
Central Server remains out of firmware scope. The `server_key` and `central_server`
role authenticate integrations, but do not imply a protocol-negotiation handshake.

## 9. Documentation Update Policy

Historical entries in [CHANGELOG](CHANGELOG.md) and ADRs preserve the context of
their date. They are not rewritten to pretend a capability already existed. Operational
pages must reflect the current version and distinguish build, hardware execution,
and publication.

## See Also

- [Build and Flash](Compilacion-y-flasheo.md)
- [OTA and Update](OTA-y-Actualizacion.md)
- [Backup and Restore](Backup-y-restauracion.md)
- [ESP32-Base: compatibility](../esp32-base/Compatibilidad-de-versiones.md)
