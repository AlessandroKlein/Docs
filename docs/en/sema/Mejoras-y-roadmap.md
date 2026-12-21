---
tags:
  - sema
  - roadmap
---

# Improvements and Roadmap — SEMA

> **Type:** Roadmap | **State:** Stable | **Date:** 2026-12-15 | **Version:** 1.117.0

Consolidates legacy pending items and improvements with code-verified status.
Legend: ✅ implemented · 🔄 partial · ⬜ pending · — out of scope.

## 1. Current Definition of Done

| Area | Status | Verified Scope |
|------|:---:|----------------|
| Core and scheduler | ✅ | `base::SemaCore`, EventBus, modules and tasks |
| Configuration | ✅ | JSON, LittleFS, validation, migration, rollback |
| Sensors | ✅ | SEMA drivers and factory validation |
| Derived/Forecast | ✅ | `DerivedCalculator` and `ForecastEngine` |
| API/Dashboard/WebSocket | ✅ | In builds with web enabled |
| Alarms/Calibration | ✅ | Rules and per-channel calibration |
| History | ✅ | LittleFS/Flash/SD and hourly retention |
| RBAC | ✅ | `viewer`, `operator`, `admin`, `central_server` |
| OTA | ✅ | A/B, SHA-256 and optional ECDSA/P-256 |
| Deep sleep | ✅ | Timer/GPIO in LowPower/UltraLowPower profiles |
| Buses and expanders | ✅ | Per flags and profile hardware |
| Automated tests | 🔄 | Three Arduino suites; compile/link verified, hardware execution pending |
| Ten builds | 🔄 | Matrix defined; final result not asserted in this docs |

## 2. Software Pending Items

| Priority | Item | State | Next Observable Result |
|:---:|------|:---:|------------------------|
| 1 | TLS/HTTPS local | ⬜ | Server with cert and no cleartext credentials |
| 1 | Uniform Store & Forward | 🔄 | Persistent queue, retries, and verified recovery |
| 2 | Per-sensor diagnostics | 🔄 | Specific error, last contact, and cause by driver |
| 2 | Hardware tests | 🔄 | Three success messages observed via serial on WROOM |
| 2 | Firmware CI | ⬜ | Public workflow building declared configurations |
| 2 | Coverage and API tests | ⬜ | REST contracts and migrations with automated assertions |
| 3 | Installable module management | 🔄 | Real install/uninstall, permissions, error recovery |
| 3 | Current/energy measurement | ⬜ | Consumption in A/Wh and charge state, not just voltage |
| 3 | MPPT management | ⬜ | Solar charge control and telemetry validated with hardware |

## 3. Hardware to Validate

Driver presence does not prove physical device. These validations need modules, instrumentation, and real stations:

- MCP23017/MCP23S17, 74HC595/165, ADS1115 and MCP3008/MCP3208.
- AS3935, radiation by ADC, CO and air quality.
- RS485/Modbus, CAN, LoRa, Zigbee and transceivers.
- LAN8720A and W5500 in each design, including shared CS/IRQ and strapping pins.
- RTC with battery and wake by its alarms.
- Consumption and autonomy in low-power profiles.

None of these checks are marked executed by compiling an environment.

## 4. Domotic Expansion

| Phase | Scope | State |
|:---:|-------|:---:|
| 0 | GPIO/PWM/UART/SPI/mux/ADC expanders | ✅ Drivers included; MAX14830 per Base implementation |
| 1 | Modbus TCP, BACnet/IP and transceivers | ✅ Software implementation; physical validation separate |
| 2 | ESP-NOW mesh and C3/S2 nodes without web | ✅ Implemented |
| 3 | Coordinator and tree model Home→Room→Device→Capability | ⬜ |
| 4 | C6/H2 radio (Zigbee/Thread/Matter) and BLE concentrators | ⬜ |

Initial decision was to use ESP-NOW before a more complex mesh. Phases 3 and 4 must not be described as current capabilities.

## 5. Multi-SoC Compatibility

Chip abstraction and capabilities allow sharing code between targets, but only the ten environments listed in [Compilation and Flashing](Compilacion-y-flasheo.md) are active configurations. H2/C5/C61/P4 are not added to the matrix just for having names on a roadmap; P4 remains disabled.

Adding a SoC requires: real board, capability profile, partitions, flags, pin review, build, and tests of affected hardware.

## 6. Out of SEMA Scope

| Item | Reason |
|------|--------|
| Multi-station Central Server, maps, global alerts | Separate project; SEMA exposes API/MQTT/HTTP and auth |
| Multi-station aggregated dashboard | Belongs to that central layer |
| Radio protocols requiring non-integrated stack | Evaluated in future phases without announcing prior compatibility |

## 7. Debt Avoided in 1.117.0

- No restoration of `Forecast`/`DerivedEngine` legacy.
- No second SEMA copy of `EthernetManager`.
- No Unity workarounds nor permanent `-j 1` flags.
- No renaming of public `SEMA_USE_*` API: bridge to `BASE_*` lives in `HwProfile.hpp`.
- No pinning Base by branch or local path in production.
- No alteration of confirmed PCB pins to hide design conflicts.

## 8. Update Rule

An item moves to ✅ only with evidence of the indicated behavior. Compilation, hardware execution, and publication are different results. Uncommitted ideas go in [Future](Futuro.md); completed milestones in [CHANGELOG](CHANGELOG.md) and [Evolution](Evolucion.md).