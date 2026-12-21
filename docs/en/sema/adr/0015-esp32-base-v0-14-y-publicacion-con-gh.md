---
tags:
  - sema
  - adr
  - esp32-base
---

# ADR 0015 — ESP32-Base 0.14 and publishing with GitHub CLI

> **Status:** Accepted | **Date:** 2026-12-15 | **Decision:** D-0061  
> **Applies to:** SEMA 1.117.0 · ESP32-Base 0.14.1 · Docs

## Context

The original extraction plan identified two types of code:

- **Generic:** runtime, modules, events, scheduler, configuration, storage,
  network, buses, alarms, HTTP/MQTT publishers, web, GPIO and infrastructure.
- **Meteorological:** sensor drivers, domain factory, derivatives, forecast,
  catalog/labels and vane calibration.

The first pull moved infrastructure to ESP32-Base, but risks remained:

1. Specific Base headers could collide with the identity and pins of the
   consumer.
2. The `SEMA_USE_*` historical flags should continue working while Base was consuming
   `BASE_*`.
3. LAN8720A and W5500 needed mutually exclusive numerical selection.
4. SEMA kept a copy of `EthernetManager.cpp` and legacy engines without consumers.
5. Dependency by branch or local path did not provide an immutable artifact.
6. Historical flows mixed operational Git commands with the requirement to use only
   GitHub CLI for publishing.

## Decision

### 1. Layer property

**Base has infrastructure; SEMA has domain and configuration identity.**

Base includes `SemaCore`, ConfigManager, network, web, storage, alarms, publishers and
`src/core/EthernetManager.cpp`. SEMA retains sensors, `SemaSensorFactory`,
`DerivedCalculator`, `ForecastEngine`, weather publishers and their profiles.

The extension contract is `base::CoreHooks`, registered by
`sema::registerDomainHooks()` before starting the Core.

### 2. Consumer Headers

The consumer is the only source of:

```text
include/hw/HwProfile.hpp
include/core/Version.hpp
include/config_master.h
```

Base distributes `include/base/board_config.h` and
`include/config_master.h.template`, but not concrete copies of the three headers.
`library.json` declares `-I$PROJECT_DIR/include` to make them visible when compiling Base.

The library version lives in `library.json` (`0.14.1`). `BASE_FW_VERSION` is the
consumer firmware version; SEMA exports `1.117.0` to it.

### 3. Flags and PHY Compatibility

SEMA retains `SEMA_USE_*` as a public API. `HwProfile.hpp` defines the `BASE_*` from
the SEMA values before `board_config.h` applies defaults.

PHY selectors are `0/1` values; without explicit `BASE_NATIVE_ETH`, their sum must be
exactly one. W5500 does not also activate LAN8720A. The confirmed PCB pins and their
exceptions are not changed to simplify the abstraction.

### 4. Immutable dependency

The published form of consumption is:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

`main`, a submodule, vendorization, and `../ESP32-Base` are not used for production.
Upgrading Base requires choosing another tag, updating the consumer, and repeating the
verifications.

### 5. Cleaning and testing

The legacy `Forecast`/`DerivedEngine` engines, the SEMA copy of Ethernet, and
Unity workarounds with no consumers are removed. `ForecastEngine` and `DerivedCalculator`
are the active classes.

The three Arduino suites are compiled in isolated directories. Compilation/linking,
execution on hardware and complete matrix of environments are reported separately.

### 6. GitHub Operations

GitHub operations in this flow use `gh`. The operational documents do not indicate
`git add`, `git commit`, `git tag` or `git push` as release steps. The Base
`v0.14.1` release is published at commit `cd5854ac22692bbf6fb082d0597503f9eee8adc3`;
SEMA publication and remote verification of all ten builds are independent processes
that this ADR does not claim have been executed.

## Consequences

### Positive

- There is no collision between Base and consumer version/board.
- SEMA maintains compatibility for existing configurations.
- W5500 can be selected with only one active macro.
- The Ethernet infrastructure has a single maintained implementation.
- Releases are reproducible by tag.
- The ES/EN documentation shares the same canonical paths.

### Costs and limits

- Each Base change requires publishing a tag and updating consumers.
- The macro bridge must be maintained when adding a shared capability.
- Compiling all environments is not a substitute for electrical or board testing.
- Previous ADRs preserve historical decisions even if their implementation has been
  evolved; the current operational page indicates the current status.

## Alternatives considered

- **Vendorize Base:** rejected because it duplicates code and gets out of sync.
- **Submodule:** rejected for this flow because it adds another synchronization operation
  and does not improve immutability with respect to a tag in `lib_deps`.
- **Follow a branch:** Rejected because the content changes without modifying the consumer.
- **Rename all SEMA flags:** rejected for breaking configurations and public
  documentation without functional benefit.
- **Keep Ethernet aliases and legacy engines:** rejected because it hides real ownership
  and extends code without consumers.

## References

- [SEMA architecture](../Arquitectura.md)
- [Code reference](../Referencia-de-codigo.md)
- [Version Compatibility](../Compatibilidad-de-versiones.md)
- [ESP32-Base: integration](../../esp32-base/Integracion-consumidores.md)
- [Questions and decisions](../DUDAS-Y-DECISIONES.md)
