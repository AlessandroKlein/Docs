---
tags:
  - sema
  - decisions
  - adr
---

# Architecture decisions (ADR)

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

SEMA records its decisions at two levels: the **working log**
`docs/DUDAS-Y-DECISIONES.md` in the code repo (decisions `D-0001`…`D-0061`, with
rationale and consequences) and the **ADRs** in this wiki, which formalize the most
structural decisions with context / decision / consequences.

- Full register: <https://github.com/AlessandroKlein/SEMA/blob/main/docs/DUDAS-Y-DECISIONES.md>
- ADR format: `docs/ESTANDAR-DOCUMENTACION.md` §6.

## 1. ADR index

| ADR | Title | Origin decisions | Status |
|-----|-------|------------------|:------:|
| [0001](adr/0001-plataforma-configurable-y-separacion-de-capas.md) | SEMA is a configurable platform, not a fixed station | D-0001 · D-0002 · D-0003 | Accepted |
| [0002](adr/0002-perfiles-de-placa-capacidades-y-hal.md) | Compatibility by board/chip profiles and HAL, not `#ifdef` | D-0015 · D-0016 · D-0017 · D-0038 · D-0050 · D-0051 | Accepted |
| [0003](adr/0003-modelo-canonico-de-mediciones.md) | Canonical measurement model with quality flags | D-0007 · D-0026 · D-0028 · D-0044 · D-0056 | Accepted |
| [0004](adr/0004-event-bus-tipado.md) | Typed Event Bus to decouple modules | D-0008 · D-0045 | Accepted |
| [0005](adr/0005-calibracion-independiente-del-driver.md) | Calibration independent of driver | D-0025 · D-0055 | Accepted |
| [0006](adr/0006-almacenamiento-por-capas-y-retencion.md) | Tiered storage and retention by levels | D-0032 · D-0046 · D-0057 | Accepted |
| [0007](adr/0007-offline-first-y-publishers-desacoplados.md) | Offline-first with decoupled publishers | D-0009 · D-0010 · D-0011 · D-0030 · D-0036 · D-0037 · D-0047 | Accepted |
| [0008](adr/0008-runtime-freertos-y-afinidad-auto.md) | Runtime on FreeRTOS with adaptive SMP and `AUTO` affinity | D-0012 · D-0013 · D-0014 · D-0039 · D-0052 · D-0053 | Accepted |
| [0009](adr/0009-configuracion-transaccional-y-safe-mode.md) | Transactional configuration with rollback and Safe Mode | D-0023 · D-0024 · D-0042 | Accepted |
| [0010](adr/0010-api-rest-v1-y-seguridad.md) | REST API `/api/v1` in the Core and key-based security | D-0006 · D-0027 · D-0035 · D-0041 · D-0048 | Accepted |
| [0011](adr/0011-ota-con-rollback.md) | OTA with redundant partitions and rollback | D-0031 · D-0049 | Accepted |
| [0012](adr/0012-watchdog-health-y-diagnostico.md) | Hierarchical watchdog, Health Monitor and diagnostics | D-0019 · D-0020 · D-0034 | Accepted |
| [0013](adr/0013-perfiles-energeticos-y-wake-por-lluvia.md) | Energy profiles and wake-up by rain | D-0021 · D-0022 · D-0054 | Accepted |
| [0014](adr/0014-modulos-instalables-y-descubrimiento.md) | Installable modules, driver selection and discovery | D-0029 · D-0043 · D-0058 · D-0060 | Accepted |
| [0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md) | ESP32-Base 0.14, consumer boundary and publishing with `gh` | D-0061 | Accepted |

## 2. Full register `D-0001`…`D-0061`

All decisions are **closed** in the working register. The "ADR" column indicates
the wiki file that elaborates it; "—" means the decision is documented in the
topic page shown in "Area".

| ID | Decision | Area | ADR |
|----|----------|------|-----|
| D-0001 | Configurable platform, not fixed station | Fundamentals | 0001 |
| D-0002 | Hardware / Sensor / Service separation | Fundamentals | 0001 |
| D-0003 | Storage and protocols as Core abstractions | Fundamentals | 0001 · 0006 |
| D-0004 | Autonomous local web; Central Server optional | Fundamentals | 0007 |
| D-0005 | SemVer versioning with `v` prefix | Fundamentals | — (see [Versioning](VERSIONADO.md)) |
| D-0006 | REST API + WebSocket are part of the Core | Communication | 0010 |
| D-0007 | Canonical Measurement Model | Data | 0003 |
| D-0008 | Internal Event Bus | Fundamentals | 0004 |
| D-0009 | Store & Forward for data | Communication | 0007 |
| D-0010 | Decoupled external publishers | Communication | 0007 |
| D-0011 | Optional Central Server | Communication | 0007 |
| D-0012 | FreeRTOS as runtime | Runtime | 0008 |
| D-0013 | Adaptive SMP | Runtime | 0008 |
| D-0014 | Task Affinity `AUTO` by default | Runtime | 0008 |
| D-0015 | Compatibility based on Board/Chip Profiles | Platform | 0002 |
| D-0016 | Capability Manager | Platform | 0002 |
| D-0017 | Resource Manager and conflict detection | Platform | 0002 |
| D-0018 | Event-driven + hybrid scheduler | Runtime | 0004 · 0008 |
| D-0019 | Hierarchical watchdog | Runtime | 0012 |
| D-0020 | Health Monitor | Runtime | 0012 |
| D-0021 | Deep Sleep + Wake-up Manager | Operation | 0013 |
| D-0022 | Rain GPIO/INT as wake-up source | Operation | 0013 |
| D-0023 | Transactional configuration with rollback | Configuration | 0009 |
| D-0024 | Safe Mode / recovery | Configuration | 0009 |
| D-0025 | Calibration independent of driver | Data | 0005 |
| D-0026 | Quality Flags for measurements | Data | 0003 |
| D-0027 | OpenAPI/JSON Schema for API | API | 0010 |
| D-0028 | Unique station/device/sensor identity | Data | 0003 |
| D-0029 | Installable/enableable module system | Modules | 0014 |
| D-0030 | Offline-First architecture | Communication | 0007 |
| D-0031 | OTA with rollback | Operation | 0011 |
| D-0032 | Tiered storage | Data | 0006 |
| D-0033 | Event and alarm system | Data | 0004 · [Alarms and rules](Alarmas-y-reglas.md) |
| D-0034 | Diagnostics and observability | Operation | 0012 |
| D-0035 | Role/capability security | Security | 0010 |
| D-0036 | Multi-station Central Server | Communication | 0007 |
| D-0037 | Station ↔ central sync API | Communication | 0007 |
| D-0038 | ESP32 single-core and multicore compatibility | Platform | 0002 · 0008 |
| D-0039 | RT abstraction (no coupling SEMA to FreeRTOS) | Runtime | 0008 |
| D-0040 | Advanced Task config only in Expert Mode | Runtime | 0008 |
| D-0041 | REST API `/api/v1` and WebSocket | API | 0010 |
| D-0042 | Configuration JSON Schema v1 | Configuration | 0009 |
| D-0043 | Driver selection policy | Sensors | 0014 |
| D-0044 | Final Canonical Data Model | Data | 0003 |
| D-0045 | Typed Event Bus | Fundamentals | 0004 |
| D-0046 | Storage API and backends | Storage | 0006 |
| D-0047 | Station ↔ Central Server protocol | Communication | 0007 |
| D-0048 | RBAC + API Keys authentication | Security | 0010 |
| D-0049 | OTA and rollback policy | Operation | 0011 |
| D-0050 | Official Board/Chip Profiles | Platform | 0002 |
| D-0051 | Capability Matrix | Platform | 0002 |
| D-0052 | FreeRTOS profiles | Runtime | 0008 |
| D-0053 | Task Affinity `AUTO` | Runtime | 0008 |
| D-0054 | Energy consumption profiles | Operation | 0013 |
| D-0055 | Calibration framework | Data | 0005 |
| D-0056 | Quality Flags | Data | 0003 |
| D-0057 | Historical retention policy | Data | 0006 |
| D-0058 | Sensor discovery | Sensors | 0014 |
| D-0059 | Rules and alarm engine | Alarms | [Alarms and rules](Alarmas-y-reglas.md) |
| D-0060 | External module interface | Modules | 0014 |
| D-0061 | Base: infrastructure; SEMA: domain/config; GitHub with `gh` | Architecture / Operation | 0015 |

## 3. Summary by area (verified status v1.117.0)

| Area | Decisions | Implementation status |
|------|-----------|----------------------|
| Fundamentals | D-0001, D-0002, D-0003, D-0004, D-0005, D-0008, D-0045 | ✅ Configurable platform, separated layers and Event Bus operational. Autonomous local web. SemVer applied (`SEMA_FW_VERSION`). |
| Platform / HAL | D-0015, D-0016, D-0017, D-0038, D-0050, D-0051 | 🔄 `Capability` (16 capabilities) + `CapabilityManager` + board build profiles. Base profile loaded manually and **no** `ResourceManager` (see ADR 0002). |
| Runtime | D-0012, D-0013, D-0014, D-0018, D-0019, D-0020, D-0039, D-0052, D-0053 | 🔄 Cooperative `Scheduler` and `Task` abstraction present; firmware is **single-threaded** (no FreeRTOS tasks in use). TWDT watchdog + Health Monitor active (see ADR 0008 and 0012). |
| Configuration | D-0023, D-0024, D-0042 | 🔄 Transactional with rollback, `schema_version = 1` and `migrate()` operational. Full Safe Mode remains an extension (see ADR 0009). |
| Data and sensors | D-0007, D-0025, D-0026, D-0028, D-0044, D-0055, D-0056, D-0057, D-0058 | ✅ Canonical model, per-channel calibration and 8 quality flags defined. 🔄 Only `VALID`, `COMMUNICATION_ERROR` and `SENSOR_DISCONNECTED` emitted. ⚠️ Tiered retention only on microSD (see ADR 0003, 0005 and 0006). |
| Storage | D-0032, D-0046, D-0057 | ✅ LittleFS for config/events; historical LittleFS/Flash/SD selected by `storage.backend`; NVS for small values. |
| Communication | D-0006, D-0009, D-0010, D-0011, D-0030, D-0036, D-0037, D-0047 | 🔄 Local API/web, WebSocket, webhook and MQTT implemented. Store & Forward and Central Server **pending/out of scope** (see ADR 0007). |
| API and security | D-0027, D-0035, D-0048 | 🔄 Keys + web login + rate limiting + RBAC `viewer/operator/admin/central_server`. No native TLS or generated OpenAPI (see ADR 0010). |
| OTA | D-0031, D-0049 | ✅ A/B partitions + SHA-256 + optional ECDSA/P-256 verification + `update/check` (see ADR 0011). |
| Energy | D-0021, D-0022, D-0054 | ✅ `SemaCore` invokes deep sleep in LowPower/UltraLowPower outside AP; timer and rain wake available (see ADR 0013). |
| Modules | D-0029, D-0060 | 🔄 `Module` interface + `ModuleRegistry` with `SensorModule` and `PublishersModule`; no dynamic binary loading (see ADR 0014). |
| Alarms | D-0033, D-0059 | 🔄 Configurable `gt/lt/ge/le` rules publishing persistent `Alarm` events. No duration, logical combination or actions (see [Alarms and rules](Alarmas-y-reglas.md)). |
| Sensors / drivers | D-0043, D-0058 | ✅ Encapsulated drivers, dynamic catalog and validation with `SemaSensorFactory`; I²C discovery at boot. `address` application depends on each driver (see ADR 0014). |
| Base boundary | D-0061 | ✅ Base 0.14.1 owns infrastructure and Ethernet; SEMA 1.117.0 owns domain and identity; dependency by tag and publishing via `gh` (see ADR 0015). |

## 4. Key principle: profiles, not `#ifdef`

Compatibility between ESP32 variants **is not solved with scattered `#ifdef`**
(see [`DUDAS-Y-DECISIONES.md`](https://github.com/AlessandroKlein/SEMA/blob/main/docs/DUDAS-Y-DECISIONES.md) §2):

```text
SEMA Application → SEMA Core
                        ├── Capability Manager
                        ├── Resource Manager
                        ├── Runtime Manager
                        └── Hardware Abstraction Layer (HAL)
                                        │
                                        ▼
                                 Board/Chip Profile
```

The code asks for capabilities (`¿ADC? ¿PCNT? ¿PSRAM? ¿2 cores? ¿CAN/TWAI?`) instead of
asking for the model. Details in [ADR 0002](adr/0002-perfiles-de-placa-capacidades-y-hal.md)
and [Architecture](Arquitectura.md).

## 5. Update rule

Each new decision is recorded with rationale and consequences in
`docs/DUDAS-Y-DECISIONES.md`; when structural, it is formalized as an ADR here with
sequential numbering and linked from §1. Doubts `Q-xxxx` are closed with a decision
`D-xxxx` **before** implementing the affected area.

## See also

- [Architecture](Arquitectura.md) · [Evolution](Evolucion.md) · [Improvements and roadmap](Mejoras-y-roadmap.md)
- [Code reference](Referencia-de-codigo.md) · [Version compatibility](Compatibilidad-de-versiones.md)
