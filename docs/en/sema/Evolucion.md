---
tags:
  - sema
  - roadmap
---

# Evolution

> **Type:** Historical Roadmap | **Status:** Stable | **Date:** 2026-12-17 | **Firmware:** v1.117.0

This page consolidates the evolution status and the legacy continuation document.
Historical versions describe when each capability arrived; the current operational
status is **SEMA 1.117.0 + ESP32-Base 0.14.1**.

## 1. Development Phases

| Phase | Theme | Current Status |
|:---:|---|---|
| 1 | Core, configuration, web, and diagnostics | ✅ Infrastructure in Base; transactional configuration and migration |
| 2 | Basic sensors | ✅ Drivers and domain factory |
| 3 | GPIO/ADC expansion | ✅ MCP23017/MCP23S17, 74HC595/165, ADS1115, and SPI ADC in Base |
| 4 | Meteorology | ✅ Wind, rain, radiation, UV, lightning, derivatives, and forecast |
| 5 | Environmental quality | ✅ CO₂/eCO₂, particulates, and CO per enabled drivers |
| 6 | Industrial | ✅ Modbus RTU/TCP, CAN/TWAI, and BACnet/IP per flags |
| 7 | Remote communications | 🔄 LoRa, Zigbee, Ethernet, MQTT, and mesh; external Central Server |
| 8 | Energy | 🔄 Battery, profiles, and deep sleep; MPPT/electrical consumption pending |
| 9 | Distributed platform | ⬜ Multi-station aggregation, maps, and alerts in another project |

## 2. Architectural Milestones

### Core and Storage

- Versioned JSON configuration and persistence in LittleFS `/config.json`.
- Events and alarms in LittleFS; NVS for small values.
- Historical LittleFS/Flash/SD with rotation, aggregation, and hourly pruning.
- Scheduler, EventBus, HealthMonitor, Watchdog, and ModuleRegistry in Base.

### Meteorological Domain

- Configurable catalog with I²C detection and per-interface drivers.
- `DerivedCalculator` as the sole active derived engine, with `Quality` propagation.
- `ForecastEngine` with per-magnitude models and hourly persistence.
- `SemaSensorFactory` with dynamic catalog and ADC/PCNT validation via real flags.

### Security and Operation

- API keys, web session, rate limiting, and additional keys.
- RBAC `viewer`/`operator`/`admin`/`central_server`.
- OTA A/B, SHA-256, and optional ECDSA/P-256 verification.
- Deep sleep from the `SemaCore` cycle in low-power profiles, with timer and GPIO.

## 3. Extraction and consumption of ESP32-Base

The separation began by moving runtime, configuration, network, web, storage, and buses out of the SEMA tree. Then hooks were introduced so that Base would not know the catalog or the weather formulas.

In 1.117.0 / Base 0.14.1 the boundary is completed:

```text
SEMA main.cpp
    └─ sema::registerDomainHooks()
          └─ base::coreHooks()
                └─ base::SemaCore::setup()/loop()
```

- Base owns `src/core/EthernetManager.cpp`.
- The consumer owns `HwProfile.hpp`, `Version.hpp`, and `config_master.h`.
- `HwProfile.hpp` translates `SEMA_*` to `BASE_*` without breaking the public API of SEMA.
- The dependency is pinned to tag `v0.14.1`.
- Legacy `Forecast` and `DerivedEngine` are removed, the local Ethernet copy and the
Unity workarounds.

The decision and risks of the original plan are preserved in [ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).

## 4. Current functional status

| Area | Status |
|---|---|
| API/dashboard | Implemented in environments with `SEMA_USE_WEB=1` |
| Lightweight nodes | C3/S2 without web/Ethernet; ESP-NOW enabled |
| Pins | Modular and fixed PCB coexist via `SEMA_PINS_FROM_FILE` |
| RBAC | Implemented for API authorization |
| Signed OTA | Optional ECDSA/P-256 with public key and `X-Signature` |
| History without SD | Implemented with LittleFS/Flash |
| Deep sleep | Implemented; conditioned on profile, mode other than AP, and sensors |
| Tests | Three suites run on CP210x `COM4`: DerivedCalculator 14/14, ForecastEngine 13/13, and SemaSensorFactory 3/3 through direct serial |
| Ten-build matrix | Ten `SUCCESS` environments; V3 identities, V4 bridges, and restored normal WROOM verified |
| Artifacts | Nine LittleFS images, 19 binaries, and 18 OTA hashes verified; `demo` excluded only from OTA |

## 5. Deferred work

- Native TLS/HTTPS.
- Persistent and uniform Store & Forward.
- MPPT, current, and consumed energy management.
- Home automation coordinator with Home→Room→Device→Capability model.
- C6/H2 radio integration for Thread/Matter and BLE hubs.
- Multi-station Central Server, which remains outside the SEMA repository.

The actionable detail is in [Improvements and roadmap](Mejoras-y-roadmap.md); exploratory ideas, in [Future](Futuro.md).

## 6. Continuation flow

1. Read [Code Reference](Referencia-de-codigo.md) and decision D-0061.
2. Review the subject area and the ADRs before modifying the Base boundary.
3. Compile the affected environments and the three suites without confusing build with execution.
4. Update version, changelog, manifest, and documentation when applicable.
5. Perform GitHub operations with `gh` and validate Docs with its script before MkDocs.

## See also

- [CHANGELOG](CHANGELOG.md) · [Changelog](Registro-de-cambios.md)
- [Decisions](Decisiones.md) · [Improvements and roadmap](Mejoras-y-roadmap.md)
- [Version compatibility](Compatibilidad-de-versiones.md)
