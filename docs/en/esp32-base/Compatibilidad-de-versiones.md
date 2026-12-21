---
tags:
  - esp32-base
  - versions
---

# Version Compatibility

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-16 | **Version:** 0.14.1

Release `v0.14.1` is published at commit
`cd5854ac22692bbf6fb082d0597503f9eee8adc3`.

## Library and Firmware Versioning

These numbers are independent:

| Number | Where It Lives | Example |
|---|---|---|
| ESP32-Base library | `library.json` and Git tag | `0.14.1` / `v0.14.1` |
| Consumer firmware | Project's `core/Version.hpp` | SEMA `1.117.0` |
| Hardware | Consumer header | `rev0` |
| Configuration schema | Consumer header | `1` |
| Protocol | Consumer header | `1` |

`BASE_FW_VERSION` must never become the library version.

## Known Matrix

| Consumer | Base | Integration |
|---|---|---|
| SEMA 1.117.0 | 0.14.1 | SEMA/Base bridge, Ethernet in Base, ADC/PCNT fixes, and three suites compiled/linked |

No hardware execution or full build matrix results are claimed.

## 0.14.1 Changes Relevant to Consumers

- The concrete headers `include/core/Version.hpp`,
  `include/hw/HwProfile.hpp`, and `include/config_master.h` are removed from the Base package.
- `src/core/EthernetManager.cpp` is added with `BASE_*` macros.
- `build.flags = "-I$PROJECT_DIR/include"` allows discovery of project headers.
- LAN8720A/W5500 use numeric selectors and validation of exactly one PHY.
- The `config_master.h.template` template keeps one directive per line.

## Configuration Compatibility

`ConfigManager::migrate()` handles supported earlier schemas. A consumer must test
backup/restore and migration with its own JSON; the presence of the function does not
guarantee migration for a schema invented by another application.

`BASE_USE_*` flags have neutral defaults. A project can retain its public API, for example
`SEMA_USE_*`, and translate it in `HwProfile.hpp` before the defaults.

## Rules for Choosing a New Tag

1. Review header, configuration, and dependency changes.
2. Update the tag in `lib_deps` explicitly.
3. Compile profiles with opposing features and both PHYs where applicable.
4. Verify consumer firmware version/board.
5. Compile tests and execute on hardware only when available.
6. Update the matrix and changelog with observed results.

See [Consumer Integration](Integracion-consumidores.md) and
[SEMA: compatibility](../sema/Compatibilidad-de-versiones.md).
