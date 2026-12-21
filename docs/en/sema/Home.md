---
tags:
  - sema
  - general
---

# SEMA — Autonomous Weather Station System

> **Type:** Guide (homepage) | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0  
> **ESP32-Base:** v0.14.1 · **Hardware:** `rev0` · **Schema:** 1 · **Protocol:** 1

## 1. Executive Summary

SEMA is a modular platform for weather and environmental stations based on ESP32. The firmware acquires, calibrates, derives, stores, and publishes measurements; the local web interface allows configuring the catalog without recompiling.

> **Hardware defines capabilities. Web configuration defines how they are used.**

Since v1.117.0, the separation of concerns is explicit:

- **SEMA** owns the weather domain: sensor drivers, `SemaSensorFactory`, `DerivedCalculator`, `ForecastEngine`, weather publishers, firmware identity, and hardware profiles.
- **[ESP32-Base 0.14.1](../esp32-base/Home.md)** owns reusable infrastructure: `base::SemaCore`, configuration, scheduler, events, network, web, storage, alarms, HTTP/MQTT publishers, and bus/expander managers.
- `src/core/SemaGlue.cpp` registers domain hooks into `base::coreHooks()` before calling `base::SemaCore::instance().setup()`.

## 2. Implemented Capabilities

- Sensors via I²C, 1-Wire, ADC, PCNT, and UART, with configurable catalog and model/group validation via `SemaSensorFactory`.
- Derived measures and unit conversion with `DerivedCalculator`; forecast with `ForecastEngine` and hourly persistence via `periodicHourly` hook.
- Versioned JSON configuration, schema migration, and transactional application.
- JSONL history with **LittleFS, Flash, or SD** backends selected by `storage.backend`; scheduled hourly retention. microSD remains optional.
- REST API `/api/v1`, dashboard, WebSocket, MQTT, and HTTP webhook.
- Key-based and web session authentication, plus **RBAC** with `viewer`, `operator`, `admin`, and `central_server` roles.
- OTA A/B with SHA-256 and optional **ECDSA/P-256 signature verification** when `security.otaPubKey` and `X-Signature` header are configured.
- Deep sleep from `SemaCore` for `LowPower`/`UltraLowPower` profiles, with RTC timer and GPIO rain wake; no deep sleep in AP mode.
- Modular compatibility (`SEMA_PINS_FROM_FILE=0`) and fixed-pin PCB (`=1`).

### Limits Still in Effect

- Multi-station Central Server is a separate project.
- Local web server is HTTP; no native TLS.
- No persistent Store & Forward for all publishers.
- OTA signature verification does not replace a secure channel: local transport remains HTTP and version check uses configuration per [OTA and Update](OTA-y-Actualizacion.md).

## 3. Ten PlatformIO Environments

| Env | SEMA Identity | Flash | Key Trait |
|-----|---------------|------:|-----------|
| `esp32doit-devkit-v1` | `esp32-wroom-4mb` | 4 MB | WROOM modular, LAN8720A |
| `esp32-s3-devkitc-1` | `esp32-s3-8mb` | 8 MB | S3 with W5500 SPI |
| `esp32-c6-devkitc-1` | `esp32-c6-8mb` | 8 MB | C6, reduced remote peripherals |
| `esp32-c3-devkitm-1` | `esp32-c3-4mb` | 4 MB | ESP-NOW node without web/Ethernet |
| `esp32-s2-saola-1` | `esp32-s2-4mb` | 4 MB | ESP-NOW node without web/Ethernet |
| `esp32-wroom-32u` | `esp32-wroom32u-16mb` | 16 MB | Pins from file |
| `demo` | same as WROOM 4 MB | 4 MB | `SEMA_DEMO=1`; not OTA target |
| `esp32-wroom-w5500` | `esp32-wroom-w5500` | 4 MB | WROOM modular with W5500 |
| `esp32-wroom-32u-32mb` | `esp32-wroom32u-32mb` | 32 MB | WROOM-32U variant |
| `esp32-wroom-pcb-w5500` | `esp32-wroom-pcb-w5500` | 4 MB | PCB W5500 fixed pins |

The production dependency is pinned by tag, never by `main` or a local path:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

## 4. Quick Start

```bash
gh repo clone AlessandroKlein/SEMA
cd SEMA
pio run -e esp32doit-devkit-v1
pio run -e esp32doit-devkit-v1 -t upload
pio device monitor -b 115200
```

Then open `http://sema-001.local/` or the IP reported on serial. Full guide at [Getting Started](Guia-de-inicio.md); the ten environments and partitions at [Compilation and Flashing](Compilacion-y-flasheo.md).

### Verification Without Hardware

```bash
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing
```

This command compiles and links the three Arduino suites. Does not equal running them on an ESP32. See [Testing and Validation](Pruebas-y-validacion.md).

## 5. Documentation Map

| Area | Pages |
|------|-------|
| Getting Started | [Getting Started](Guia-de-inicio.md) · [Installation](Instalacion-y-mantenimiento.md) · [Compilation](Compilacion-y-flasheo.md) · [Development](Guia-de-desarrollo.md) |
| Architecture | [Architecture](Arquitectura.md) · [Modules](Modulos-y-ciclo-de-vida.md) · [Tasks](Tareas-y-concurrencia.md) · [Diagrams](Diagramas.md) |
| Reference | [Code](Referencia-de-codigo.md) · [Internal API](Referencia-API-interna.md) · [REST API](API-REST.md) · [Types](Enumeraciones-y-tipos.md) |
| Hardware | [Compatibility](Compatibilidad.md) · [Connections](Hardware-y-Conexiones.md) · [Pins](Guia-de-pines.md) · [Sensors](Sensores.md) · [Buses](Buses-y-perifericos.md) |
| Configuration | [Configuration](Configuracion.md) · [JSON](Referencia-configuracion.md) · [`config_master.h`](CONFIG_MASTER.md) · [Factory](SENSOR_FACTORY.md) |
| Operation | [History](Almacenamiento-e-historico.md) · [Energy](Energia-y-consumo.md) · [OTA](OTA-y-Actualizacion.md) · [Security](Seguridad.md) · [Network](Conectividad-y-red.md) |
| Support | [Troubleshooting](Solucion-de-problemas.md) · [FAQ](FAQ.md) · [Limitations](Limitaciones-conocidas.md) · [Glossary](Glosario.md) |
| Project | [Decisions](Decisiones.md) · [Evolution](Evolucion.md) · [Roadmap](Mejoras-y-roadmap.md) · [CHANGELOG](CHANGELOG.md) · [Per-file Changelog](Registro-de-cambios.md) |

## 6. Links

- Code: <https://github.com/AlessandroKlein/SEMA>
- Infrastructure: <https://github.com/AlessandroKlein/ESP32-Base>
- SEMA Releases: <https://github.com/AlessandroKlein/SEMA/releases>
- OTA Manifest: <https://raw.githubusercontent.com/AlessandroKlein/SEMA/refs/heads/main/firmware_manifest.json>
- [ESP32-Base in this docs](../esp32-base/Home.md)