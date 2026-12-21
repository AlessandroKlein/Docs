# Questions and Decisions — SEMA

> **Type:** Convention | **Status:** Active with historical record | **Date:** 2026-12-15 | **Version:** 1.117.0

Architecture Decision Record (ADR) and question resolution. This document
is the **architectural contract** prior to development of the SEMA Core.
Format based on `ESTANDAR-DOCUMENTACION.md` §6.

---

## 1. Decision summary

| ID | Decision | Status |
|----|----------|--------|
| D-0001 | Configurable platform, not fixed station | Closed |
| D-0002 | Hardware / Sensor / Service separation | Closed |
| D-0003 | Storage and protocols as Core abstractions | Closed |
| D-0004 | Autonomous local web; Central Server optional | Closed |
| D-0005 | SemVer versioning with `v` prefix | Closed |
| D-0006 | REST API + WebSocket part of Core | Closed |
| D-0007 | Canonical Measurement Model | Closed |
| D-0008 | Internal Event Bus | Closed |
| D-0009 | Store & Forward for data | Closed |
| D-0010 | Decoupled external publishers | Closed |
| D-0011 | Optional Central Server | Closed |
| D-0012 | FreeRTOS as runtime | Closed |
| D-0013 | Adaptive SMP | Closed |
| D-0014 | Task Affinity `AUTO` by default | Closed |
| D-0015 | Compatibility based on Board/Chip Profiles | Closed |
| D-0016 | Capability Manager | Closed |
| D-0017 | Resource Manager and conflict detection | Closed |
| D-0018 | Event-driven + hybrid scheduler | Closed |
| D-0019 | Hierarchical watchdog | Closed |
| D-0020 | Health Monitor | Closed |
| D-0021 | Deep Sleep + Wake-up Manager | Closed |
| D-0022 | Rain GPIO/INT as wake-up source | Closed |
| D-0023 | Transactional configuration with rollback | Closed |
| D-0024 | Safe Mode / recovery | Closed |
| D-0025 | Calibration independent of driver | Closed |
| D-0026 | Quality Flags for measurements | Closed |
| D-0027 | OpenAPI/JSON Schema for API | Closed |
| D-0028 | Unique identity for station/device/sensor | Closed |
| D-0029 | Installable/enableable module system | Closed |
| D-0030 | Offline-First architecture | Closed |
| D-0031 | OTA with rollback | Closed |
| D-0032 | Layered storage | Closed |
| D-0033 | Event and alarm system | Closed |
| D-0034 | Diagnostics and observability | Closed |
| D-0035 | Role/capability-based security | Closed |
| D-0036 | Multi-station Central Server | Closed |
| D-0037 | Station ↔ Central sync API | Closed |
| D-0038 | ESP32 single-core and multicore compatibility | Closed |
| D-0039 | RT abstraction (no coupling SEMA to FreeRTOS) | Closed |
| D-0040 | Advanced Task config only in Expert Mode | Closed |
| D-0041 | REST API `/api/v1` and WebSocket | Closed |
| D-0042 | JSON Schema for configuration v1 | Closed |
| D-0043 | Driver selection policy | Closed |
| D-0044 | Definitive Canonical Data Model | Closed |
| D-0045 | Typed Event Bus | Closed |
| D-0046 | Storage API and backends | Closed |
| D-0047 | Station ↔ Central Server protocol | Closed |
| D-0048 | RBAC + API Keys authentication | Closed |
| D-0049 | OTA and rollback policy | Closed |
| D-0050 | Official Board/Chip Profiles | Closed |
| D-0051 | Capability Matrix | Closed |
| D-0052 | FreeRTOS profiles | Closed |
| D-0053 | Task Affinity `AUTO` | Closed |
| D-0054 | Power consumption profiles | Closed |
| D-0055 | Calibration framework | Closed |
| D-0056 | Quality Flags | Closed |
| D-0057 | Historical retention policy | Closed |
| D-0058 | Sensor discovery | Closed |
| D-0059 | Rules and alarm engine | Closed |
| D-0060 | External module interface | Closed |
| D-0061 | Base owns infrastructure; SEMA owns domain/config; GitHub with `gh` | Closed |

---

## 2. Key principle: compatibility by profiles, not `#ifdef`

Compatibility with `ESP32-WROOM-32E`, `ESP32-WROOM-32UE`, `ESP32`, `ESP32-S3`,
`ESP32-C5`, `ESP32-C6`, `ESP32-P4` and future variants **is not resolved with
`#ifdef` scattered throughout the code**.

```text
SEMA Application
       │
       ▼
SEMA Core
       │
       ├── Capability Manager
       ├── Resource Manager
       ├── Runtime Manager
       └── Hardware Abstraction Layer (HAL)
                    │
                    ▼
             Board/Chip Profile
                    │
          ┌─────────┼─────────┐
          ▼         ▼         ▼
       ESP32      ESP32-S3   ESP32-C6
       Profile    Profile    Profile
```

SEMA code queries capabilities instead of querying by model:

```text
¿Tengo ADC? ¿Tengo PCNT? ¿Tengo PSRAM? ¿Tengo 2 cores? ¿Tengo SMP?
¿Tengo GPIO RTC? ¿Tengo Wi-Fi? ¿Tengo Bluetooth? ¿Tengo 802.15.4?
¿Tengo CAN/TWAI? ¿Cuántos UART? ¿Cuántos I²C?
```

instead of:

```cpp
#ifdef CONFIG_IDF_TARGET_ESP32C6
...
#elif ...
```

This is especially relevant for **FreeRTOS/SMP/Task Pinning**: SEMA uses
`AUTO` by default and queries real capabilities before using affinity.

---

## 3. Detailed decisions

### 3.1 Platform and hardware

- **D-0015 — Board/Chip Profiles.** Each board/chip has a profile declaring
  its capabilities; the application never uses `#ifdef` by model. See §2.
- **D-0038 — Single-core and multicore.** Code must work identically on ESP32
  single-core and multicore; the difference is runtime configuration, not code.
- **D-0016 — Capability Manager.** Single point of capability queries
  (`device.sensors.read`, `device.can`, `device.psram`, …). UI and modules
  ask before showing or executing.
- **D-0017 — Resource Manager.** Assigns and validates resources (GPIO,
  peripherals, ADC channels, buses) detecting conflicts before applying them.

### 3.2 Core and runtime

- **D-0012 — FreeRTOS as runtime.** Tasks, queues, semaphores and timers as
  concurrency base (`README.md` §202-203).
- **D-0013 — Adaptive SMP.** Leverages 2 cores when they exist, without
  depending on them.
- **D-0014 — Task Affinity `AUTO`.** No pinning by default; CPU is only fixed
  when there is a documented reason.
- **D-0039 — RT Abstraction.** Own task/queue layer to avoid coupling SEMA to
  FreeRTOS API; enables portability and tests.
- **D-0018 — Event-driven + hybrid scheduler.** Events for reacting
  (`RAIN_START`) and scheduler for periodic tasks (readings, uploads).
- **D-0019 — Hierarchical watchdog.** One system watchdog + per-task watchdogs.
- **D-0020 — Health Monitor.** State/health of each subsystem, retrievable via
  API and diagnostics.
- **D-0023 — Transactional configuration.** Validate → preview → apply →
  persist → verify; if it fails, rollback to previous state.
- **D-0024 — Safe Mode.** If configuration is invalid or boot fails, the
  station boots into minimal recovery mode (AP + basic web).

### 3.3 Data and sensors

- **D-0007 — Canonical Measurement Model.** Single measurement representation
  shared by acquisition, storage, API and publishers.
- **D-0026 — Quality Flags.** Every measurement carries state (see D-0056).
- **D-0025 — Calibration independent of driver.** Offset, gain, multipoint,
  min/max and filter live in sensor configuration, not in the driver.
- **D-0032 — Layered storage.** Configuration (NVS), historical, events and
  logs separated; LittleFS/SD based on availability.
- **D-0033 — Events and alarms.** Events generate alarms with severity,
  source, timestamp, state and acknowledgment (`ack`).
- **D-0028 — Unique identity.** Stable IDs for station, device, sensor and
  module (human-readable + technical).

### 3.4 Communication and distribution

- **D-0006 — REST + WebSocket in Core.** Station exposes local API and `/ws`
  channel without depending on any server.
- **D-0009 — Store & Forward.** Data is queued locally and forwarded when
  connection recovers, without losing measurements.
- **D-0010 — Decoupled publishers.** Each external service (ThingSpeak, Windy,
  Weathercloud, PWSWeather, MQTT, generic HTTP) is an independent publisher
  over the canonical model; never blocks acquisition.
- **D-0011 / D-0030 — Offline-First.** Station is autonomous; Internet, cloud,
  MQTT and server are complementary, not requirements.
- **D-0036 — Multi-station Central Server.** Independent component to manage
  N stations without removing their autonomy.
- **D-0037 — Station ↔ Central sync API.** Incremental sync with sequence
  identifier and Store & Forward.

### 3.5 Modules, operation and security

- **D-0029 — Installable/enableable modules.** Lifecycle
  `AVAILABLE → INSTALLED → CONFIGURED → ENABLED → RUNNING` and error states.
- **D-0031 — OTA with rollback.** Dual partition, checksum and safe rollback.
- **D-0021 — Deep Sleep + Wake-up Manager.** Centralized sleep/wake cycle
  (RTC, GPIO INT, rain) based on power profile.
- **D-0022 — Rain as wake-up.** Rain gauge GPIO/INT wakes station and adds to
  pulse counter.
- **D-0034 — Diagnostics and observability.** Structured logs
  (`timestamp, level, module, event, message, code`), metrics and health.
- **D-0035 — Role/capability-based security.** RBAC + least privilege; API
  authenticated, revocable API Keys, rate limiting.
- **D-0027 — OpenAPI/JSON Schema.** API described with versioned schema to
  generate clients and validate.
- **D-0040 — Tasks only in Expert Mode.** Normal user works with magnitudes;
  task/priority config stays in expert mode.

### 3.6 Question resolutions (D-0041…D-0060)

- **D-0041 — REST API `/api/v1` and WebSocket.** Versioned HTTP/REST API at
  `/api/v1` with `status`, `health`, `capabilities`, `measurements`, `sensors`,
  `config`, `events`, `diagnostics`, `network` and `runtime`; WebSocket (`/ws`)
  for real-time data and events. Refines D-0006 (`README.md` §106-110, §226).
- **D-0042 — JSON Schema for configuration v1.** Hierarchical versioned schema
  (`schema_version`) separating identity, board, network, time, sensors,
  channels, buses, storage, publishers, power, security, modules and runtime,
  with validation before applying (`README.md` §51, §58).
- **D-0043 — Driver selection policy.** Prefer official ESP-IDF drivers when
  they exist; external sensors with maintained drivers encapsulated behind SEMA
  interface. No external library contaminates the Core.
- **D-0044 — Definitive Canonical Data Model.** Single measurement model with
  `timestamp`, `sensor_id`, `channel_id`, `measurement`, `value`, `unit`,
  `quality`, `sequence` and optional metadata (`README.md` §41, §109, §173).
- **D-0045 — Typed Event Bus.** Events with `event_id`, `timestamp`, `source`,
  `type`, `severity`, `payload`, `correlation_id` and optional destination;
  works between tasks without blocking acquisition (`README.md` §204-205, §111).
- **D-0046 — Storage API and backends.** NVS for configuration, files for
  configuration/logs, interchangeable historical backend Flash/LittleFS/SD. SD
  availability is never a requirement (`README.md` §40-41, §173).
- **D-0047 — Station ↔ Central Server protocol.** HTTPS/REST API + incremental
  sync with `device_id`, sequences, timestamps and Store & Forward; server does
  not directly control critical hardware (`README.md` §240-243, §250).
- **D-0048 — RBAC + API Keys authentication.** RBAC + capabilities with
  administrator, operator and viewer roles; API via Bearer/API Key revocable;
  critical functions with explicit permissions (`README.md` §72, §163-167).
- **D-0049 — OTA and rollback policy.** OTA with redundant partitions +
  validation + automatic rollback (ESP-IDF mechanism); update is verified
  before marking firmware as valid (`README.md` §71, §199).
- **D-0050 — Official Board/Chip Profiles.** First matrix: ESP32-WROOM-32E/32UE,
  ESP32-S3, ESP32-C6, ESP32-C5 and ESP32-P4; architecture open to new variants,
  with compatibility declared by profile (`README.md` §252-257).
- **D-0051 — Capability Matrix.** `Board/Chip Capability` matrix with GPIO, ADC,
  PCNT, PWM/MCPWM, UART, I²C, SPI, TWAI/CAN, Wi-Fi, Bluetooth, 802.15.4, PSRAM,
  RTC GPIO, sleep/wakeup, flash and pin restrictions. **PCNT is an explicit
  capability** (useful for rain gauges/anemometers; e.g. ESP32-C5 has PCNT with
  glitch filters).
- **D-0052 — FreeRTOS profiles.** Runtime profiles, not free priorities:
  critical → high; acquisition → medium/high; communications → medium; UI/logging
  → low. Values adjustable only in Expert Mode (D-0040).
- **D-0053 — Task Affinity `AUTO`.** No task fixed by default
  (`AUTO`/`tskNO_AFFINITY`); pinning only with justification (hardware, ISR,
  latency or benchmark). ESP-IDF FreeRTOS provides multicore SMP; SEMA abstracts
  the difference to work on single-core and multicore (D-0013, D-0038).
- **D-0054 — Power consumption profiles.** Performance, Normal, Low Power and
  Ultra Low Power; each defines reading frequency, connectivity, sleep and
  wake-up sources (rain, RTC, GPIO/INT, timers) based on capabilities
  (`README.md` §137, §146-147).
- **D-0055 — Calibration framework.** Independent of driver: `offset`, `gain`,
  multipoint calibration, curve/polynomial, limits and filters; stored alongside
  the logical channel, not in sensor code (`README.md` §43, §193).
- **D-0056 — Quality Flags.** `VALID`, `INVALID`, `STALE`, `TIMEOUT`,
  `OUT_OF_RANGE`, `CALIBRATION_ERROR`, `COMMUNICATION_ERROR`,
  `SENSOR_DISCONNECTED`; additional flags allowed without breaking compatibility
  (`README.md` §42, §84).
- **D-0057 — Historical retention policy.** Tiered retention: high resolution
  short-term, aggregated data long-term, events/logs by capacity; configurable
  and dependent on available storage.
- **D-0058 — Sensor discovery.** Discovery by capabilities/protocol:
  I²C/1-Wire/Modbus offer discovery when protocol permits; analog/GPIO require
  explicit configuration (`README.md` §44, §210).
- **D-0059 — Rules and alarm engine.** Engine based on events and conditions
  (`>`, `<`, `>=`, `<=`, change, absence, duration, logical combination);
  actions: event, alarm, webhook, publisher, log and local action
  (`README.md` §63, §87).
- **D-0060 — External module interface.** Common module/capabilities interface
  with lifecycle `AVAILABLE → INSTALLED → CONFIGURED → ENABLED → RUNNING`; each
  module communicates its capabilities and resources to Core (`README.md` §52-53).
- **D-0061 — ESP32-Base boundary and GitHub operations.** ESP32-Base owns
  generic infrastructure and `src/core/EthernetManager.cpp`; SEMA owns sensors,
  derivatives, forecast, weather publishers, `HwProfile.hpp`, `Version.hpp` and
  `config_master.h`. SEMA retains `SEMA_*` flags and translates them to `BASE_*`
  at the boundary. Dependency pinned to tag `v0.14.1` and all GitHub workflow
  operations use `gh`. See
  [ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).

---

## 4. Conceptual corrections

### D-0003 (corrected) — Storage and protocols as Core abstractions

**SD is not "a module that loads no logic if it doesn't exist".** Storage is a
Core abstraction:

```text
Storage API
    │
    ├── Internal NVS
    ├── Flash partition
    ├── LittleFS
    ├── SD
    └── External storage
```

SEMA works perfectly without SD, but the Core **does know the concept of
storage**. The same applies to MQTT, HTTP, LoRa, Zigbee, RS485 and CAN: they are
**implementations of capabilities/interfaces**, not modules that contaminate the
weather core.

---

## 5. Open question resolutions

| # | Question | Resolution |
|---|----------|------------|
| Q-0001 | Minimum Phase 1 REST endpoints | → D-0041 |
| Q-0002 | Configuration JSON Schema `schema=1` | → D-0042 |
| Q-0003 | Select libraries/drivers by sensor | → D-0043 |
| Q-0004 | Exact Canonical Data Model structure | → D-0044 |
| Q-0005 | Event Bus structure | → D-0045 |
| Q-0006 | Local storage schema | → D-0046 |
| Q-0007 | Station ↔ Central Server protocol | → D-0047 |
| Q-0008 | API authentication and roles | → D-0048 |
| Q-0009 | Definitive OTA and rollback policy | → D-0049 |
| Q-0010 | Official ESP32 board profiles | → D-0050 |
| Q-0011 | Capability matrix by chip | → D-0051 |
| Q-0012 | FreeRTOS profiles and priorities | → D-0052 |
| Q-0013 | Which Tasks may use Task Pinning | → D-0053 |
| Q-0014 | Deep Sleep policy by profile | → D-0054 |
| Q-0015 | Calibration schema | → D-0055 |
| Q-0016 | Quality Flags | → D-0056 |
| Q-0017 | Historical retention | → D-0057 |
| Q-0018 | Sensor discovery | → D-0058 |
| Q-0019 | Alarm/rules system | → D-0059 |
| Q-0020 | External module communication protocol | → D-0060 |

---

## 6. Update rule

Each new decision is recorded here with rationale and consequences; when closed,
it is reflected in [`IMPLEMENTACION.md`](IMPLEMENTACION.md) and in the
`Docs` repo. Questions `Q-xxxx` are closed with a decision `D-xxxx` before
implementing the affected area.
