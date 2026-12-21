---
tags:
  - sema
  - future
---

# Optional and future improvements — SEMA

> **Type:** Idea catalog | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Non-committed ideas. Does not repeat already implemented capabilities: RBAC, revocable keys, OTA SHA-256/ECDSA, deep sleep, multi-backend history, retention, aggregation, CSV export, real modules, RTC, expansion drivers, multi-language/theme dashboard, and per-task watchdog.

## 1. Security

| Idea | Desired outcome |
|---|---|
| Local TLS/HTTPS | Encrypt web, API, and login without relying on a proxy |
| Multi-user management | Independent sessions and per-actor auditing |
| Assisted key rotation | Renewal without interrupting integrations |
| Mandatory OTA policy | Reject images without valid signature and verify board/version before writing |

## 2. Communications

| Idea | Desired outcome |
|---|---|
| LoRaWAN | Network over the existing LoRa driver |
| Zigbee multi-device | Network and remote device management |
| BLE | Configuration and gateways |
| CoAP / MQTT-SN | Additional lightweight protocols |
| Thread/Matter on compatible targets | Integration with the appropriate stack and real validation |

## 3. Energy

| Idea | Desired outcome |
|---|---|
| MPPT and solar charging | Charger telemetry/control |
| Battery chemistries | Discharge curves and state of charge |
| Current and energy | A/Wh measurement and estimated autonomy |
| Time-based profiles | Consumption and wake scheduling |

## 4. Data and reliability

| Idea | Desired outcome |
|---|---|
| Uniform persistent Store & Forward | Resend after connectivity recovery without loss |
| Per-sensor diagnostics | Cause, last contact, and recovery by driver |
| Full Safe Mode | Minimal recovery for boot/configuration failures |
| CI and coverage | Automatic matrix, API contracts, and native pure logic tests |
| HIL validation | Real buses and sensors on a repeatable bench |

## 5. Platform

| Idea | Desired outcome |
|---|---|
| Tree home automation coordinator | Home→Room→Device→Capability |
| Central multi-station | Aggregated dashboard, maps, and alerts in the Central Server project |
| Installable modules with permissions | Real installation/uninstallation and error recovery |

## Update rule

An idea leaves this page when implementation and evidence exist in [CHANGELOG](CHANGELOG.md). Actionable commitments go in [Improvements and roadmap](Mejoras-y-roadmap.md); historical status, in [Evolution](Evolucion.md).
