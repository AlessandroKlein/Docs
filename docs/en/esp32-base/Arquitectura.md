---
tags:
  - esp32-base
  - architecture
---

# Architecture

> **Type:** Concept | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

## 1. Separation of Responsibilities

```text
Aplicación consumidora
  ├─ identidad: Version.hpp / HwProfile.hpp / config_master.h
  ├─ dominio: sensores, reglas de negocio, JSON específico
  └─ main.cpp: registra CoreHooks y arranca SemaCore
                         │
                         ▼
ESP32-Base
  ├─ runtime: SemaCore, Scheduler, ModuleRegistry, EventBus
  ├─ datos: ConfigManager, Measurement, HistoryStore, EventLog
  ├─ servicios: WiFi/Ethernet, HttpServer, publishers, OTA
  └─ hardware genérico: GPIO, RTC, ADC, buses y expansores
                         │
                         ▼
Arduino-ESP32 / ESP-IDF / PlatformIO
```

Base does not know the meaning of a domain quantity. It works with `Measurement`,
`SensorSpec`, and callbacks.

## 2. `SemaCore`

`base::SemaCore` is a singleton and provides `setup()`/`loop()`. During setup it initializes
storage, configuration, capabilities, sensors, network, web, publishers, rules, scheduler,
and enabled modules. During loop it runs services and periodic jobs.

The `applySensors()`, `applyRules()`, `applyCalibrations()`, `applyGpio()`,
`applyPublishers()`, and conditional `apply*` methods reapply configuration. Accessors such
as `config()`, `sensors()`, `history()`, `events()`, and `modules()` expose the actual
services, not copies.

## 3. Modules

`base::Module` defines `id()` and `version()` as pure operations and a default lifecycle:

```text
Available → Installed → Configured → Enabled → Running
                    └→ Disabled / Uninstalled / *Error
```

`ModuleRegistry::registerModule(Module&)` stores references; the consumer retains ownership
and object lifetime. `enableAll()` drives enabling/startup and `loopAll()` runs registered
modules. There is no implicit dynamic binary loading.

## 4. Configuration and Measurements

`ConfigManager` maintains `Config`, validates, migrates, serializes, and applies JSON with
backup for rollback. `SensorManager` manages `Sensor` drivers and produces `Measurement`
with unit, quality, and sequence.

Derived quantities are calculated in the domain hook, not in a fixed Base formula.

## 5. Storage and Publishing

- `NvsStore`: `KeyValueStore` interface over Preferences.
- `HistoryStore`: JSONL, rotation, aggregation, pruning, and LittleFS/Flash/SD backends.
- `EventLog`: persistent events/alarms in LittleFS.
- `PublisherManager`: registered HTTP/MQTT publishers and an in-memory asynchronous
  publishing queue according to the implementation.

SD availability is not a requirement for internal history.

## 6. Network and Web

`WiFiManager` and `EthernetManager` are independent. `HttpServer` is compiled when
`BASE_USE_WEB=1` and provides a dashboard, REST, WebSocket, authentication, RBAC, and OTA.
Domain-specific endpoints arrive through JSON hooks.

## 7. Conditional Hardware

`BASE_USE_*` flags control each manager's includes, members, and calls. RTC, SPI ADC,
MCP23S17, and other expansions remain off by default unless enabled by the consumer.
PHY selection is numeric and exclusive.

## 8. Boundaries That Must Not Be Broken

- No concrete sensors in Base.
- No concrete consumer version/board in Base.
- No second Ethernet implementation in the project.
- No mandatory prefix change for users who already use their own flags: the consumer can
  translate them in its `HwProfile.hpp`.

See [Consumer Integration](Integracion-consumidores.md) and
[API and Modules](API-y-modulos.md).
