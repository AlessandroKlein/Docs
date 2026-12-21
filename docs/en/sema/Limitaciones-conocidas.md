---
tags:
  - sema
  - support
  - limitations
---

# Known Limitations and Bugs

> **Type:** Reference / Support | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Current limitations derived from actual code. Does not repeat as pending: RBAC, OTA ECDSA, deep sleep, migration, real modules, tests, or internal history — those capabilities already exist. Presence of software does not equal physical validation.

## 1. Security

| Limitation | Impact / Mitigation |
|---|---|
| HTTP without native TLS | Credentials and telemetry travel in clear; use trusted network, VLAN/VPN or TLS proxy |
| Web without password stays open | Define `security.username` and `security.password`; `api_key` alone does not close `webAuthed()` |
| Telemetry reads and WebSocket without own auth | Restrict network and port 81; do not expose to Internet |
| Global web session | No multi-user nor independent sessions |
| OTA signature conditional | Without `security.otaPubKey` or `X-Signature` ECDSA not verified; release must require it by procedure |
| `server_key` and roles depend on config | Review `security.roles` and apply least privilege |
| Config/backups contain secrets | Encrypt and limit access to exports |

## 2. Configuration and Application

| Limitation | Detail |
|---|---|
| Uneven scope of partial endpoints | A form/`POST /config/*` may accept fewer fields than `PUT /config`; review handler |
| Fixed pins | With `SEMA_PINS_FROM_FILE=1`, profile overwrites covered resources even if web sends others |
| Spec application depends on driver | `address`, `bus`, `uart`, and `uart_port` do not have universal effect on all models |
| Physical changes may require restart | Network, SD, bus, and pins should not be assumed always hot |
| `system.log_level` is not a full logger | Does not replace instrumentation or audit |
| Migration limited to supported schemas | Test backup and migration with consumer's real JSON |

## 3. Hardware

- Factory knows incompatible groups, but does not detect all electrical conflicts.
- Multiple instances of same model depend on driver; a static object or fixed resource may limit them.
- PCNT not available on all SoCs and disabled on C3.
- ADC2 has restrictions with Wi-Fi on classic ESP32; strapping and flash pins reserved per board.
- Shared SPI needs correct CS and concurrency review of design.
- RS485/CAN transceivers, radios, RTC, and expanders require testing with real modules.
- W5500/LAN8720A selection by software does not fix an incompatible circuit.

PCB exceptions are in [PCB v1 corrections](PCB-V1-CORRECCIONES.md) and [Pins per board](PINES-POR-BOARD.md).

## 4. Energy and Data

| Limitation | Detail |
|---|---|
| Deep sleep not default | Requires LowPower/UltraLowPower profile, non-AP mode, sensors, and positive duration |
| No complete web profile config | `PowerManager::setProfile()` is the available code API |
| Battery via ADC measures voltage | Does not equal percentage, current, Wh, or MPPT |
| Accumulators only in RAM | Lost on restart if domain does not persist them |
| Internal history writes flash | Retention/rotation limit size, do not eliminate wear |
| `flash` backend | In this version uses LittleFS API, not an independent raw partition |
| Config backup does not export all history | Use CSV or copy backend files |

## 5. Communications and Automation

- Persistent, uniform Store & Forward not implemented for all publishers.
- MQTT/HTTP do not provide end-to-end TLS on all paths.
- Threshold rules do not replace a PLC: review hysteresis, actions, and repetition before actuating critical hardware.
- Multi-station Central Server is out of scope.
- LoRaWAN, Thread/Matter, and tree domotic coordinator are future work, not current capabilities despite having LoRa/ESP-NOW drivers.

## 6. OTA and Release

- Choosing the binary is operator's responsibility: board, flash, and partitions must match.
- `demo` is not an OTA entry.
- Version check does not replace hash/signature validation nor full SemVer comparison in all cases.
- A correct hash or signature does not prove firmware works on the hardware.
- Manifest and assets must be verified after generation; their naming scheme does not prove a release is published.

## 7. Validation

| Limitation | State |
|---|---|
| Test execution on hardware | Pending: no ESP32 connected; three suites only declared compiled/linked |
| Ten-build matrix | Result not asserted until process finishes |
| Firmware CI | No functional public workflow in locally audited tree |
| Native coverage | No `native` environment nor coverage measurement |
| Electrical tests | Require specific hardware and instrumentation |

## 8. How to Report

Include SEMA/Base version, environment, board, config without secrets, serial log, and output from `/api/v1/system` and `/api/v1/diagnostics`. Distinguish "compiles", "ran on board", and "published". For vulnerabilities, follow `SECURITY.md` and do not publish exploitable details.

## See Also

- [Troubleshooting](Solucion-de-problemas.md) · [Testing and Validation](Pruebas-y-validacion.md)
- [Security](Seguridad.md) · [Improvements and Roadmap](Mejoras-y-roadmap.md)
- [Configuration Reference](Referencia-configuracion.md)