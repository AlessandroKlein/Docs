# Architecture and Implementation — SEMA

> **Type:** Concept | **State:** Planning | **Date:** 2026-12-15 | **Version:** 1.117.0

Consolidates SEMA architecture from the `README.md` specification. It is the
reference for implementing the firmware in a modular way. The status of what's
done and what's missing lives in [`Mejoras-y-roadmap.md`](Mejoras-y-roadmap.md); decisions with
their rationale, in [`DUDAS-Y-DECISIONES.md`](DUDAS-Y-DECISIONES.md).

---

## 1. Architectural Principles

Rules governing all design (`README.md` §2, §4, §102, §105):

```text
SENSOR ≠ FUNCIÓN
GPIO   ≠ SENSOR
BUS    ≠ SENSOR
MODELO ≠ MAGNITUD
HARDWARE ≠ CONFIGURACIÓN
```

- Hardware defines capabilities; web configuration defines how they are used.
- Simple on the outside, modular on the inside.
- The Core never depends on optional modules.
- An optional failure doesn't stop acquisition.

---

## 2. Conceptual Architecture (`README.md` §78)

```text
                    SEMA CORE
                        │
        ┌───────────────┼────────────────┐
        │               │                │
    Hardware         Sensors          Services
        │               │                │
        │               │                ├── Web
        │               │                ├── API
        │               │                ├── MQTT
        │               │                ├── OTA
        │               │                └── Storage
        │               │
        ├── GPIO        ├── Temperature
        ├── I²C         ├── Humidity
        ├── SPI         ├── Pressure
        ├── UART        ├── Light
        ├── ADC         ├── UV
        ├── RS485       ├── CO₂
        ├── CAN         ├── PM
        ├── 1-Wire      ├── Wind
        ├── MCP23017    ├── Rain
        ├── 74HC595     ├── Solar
        ├── 74HC165     ├── Lightning
        └── ADS1115     ├── Soil
                        └── Energy
```

Three decoupled layers: **Hardware** exposes buses/expanders, **Sensors** expose
magnitudes (not models), and **Services** consume those magnitudes.

---

## 2.1 Multi-Generation Compatibility: Profiles and HAL

Compatibility between ESP32 variants **is not solved with scattered `#ifdef`**
(see [`DUDAS-Y-DECISIONES.md`](DUDAS-Y-DECISIONES.md) §2):

```text
SEMA Application
       │
       ▼
SEMA Core
       ├── Capability Manager
       ├── Resource Manager
       ├── Runtime Manager
       └── Hardware Abstraction Layer (HAL)
                    │
                    ▼
             Board/Chip Profile
```

- **Capability Manager** — what the platform can do (ADC, PCNT, PSRAM, SMP, Wi-Fi,
  802.15.4, CAN/TWAI, …).
- **Resource Manager** — assigns and validates resources (GPIO, peripherals,
  channels, buses) detecting conflicts.
- **Runtime Manager** — tasks and affinity (`AUTO` by default) over FreeRTOS.
- **HAL + Board/Chip Profile** — only boundary with concrete hardware.

---

## 3. Folder Structure (`README.md` §77)

```text
SEMA/
├── include/
│   └── core/          ← interfaces y cabeceras del Core
├── src/
│   ├── main.cpp       ← pequeño: initialize → register → start → loop
│   ├── core/          ← núcleo (registry, event bus, config, health)
│   ├── config/        ← configuración persistente (NVS) y validación
│   ├── hardware/      ← drivers de GPIO, ADC y periféricos internos
│   ├── buses/         ← I²C, SPI, UART, 1-Wire, RS485, CAN
│   ├── sensors/       ← drivers de sensores (abstracción por magnitud)
│   ├── actuators/     ← salidas digitales/PWM
│   ├── communications/← MQTT, HTTP, WebSocket, publicadores externos
│   ├── storage/       ← LittleFS/SD, histórico, eventos
│   ├── energy/        ← medición de batería/panel, sleep, wake
│   ├── alarms/        ← alarmas y umbrales
│   ├── diagnostics/   ← salud, logs, inventario, métricas
│   ├── web/           ← servidor web local y páginas
│   ├── api/           ← endpoints REST
│   ├── ota/           ← actualización de firmware
│   └── modules/       ← módulos opcionales (LoRa, Zigbee, …)
└── docs/
```

Details may evolve during development (`README.md` §77).

---

## 4. Core Modules (`README.md` §52, §200)

```text
CORE
 ├── Sensor Engine (medición + validación + calibración)
 ├── Configuration (persistencia, esquema versionado, migraciones)
 ├── Capability Manager / Resource Manager / Runtime Manager / HAL
 ├── Event Bus / Event Manager
 ├── Scheduler (tareas por capacidades)
 ├── Storage API (NVS / Flash / LittleFS / SD / externo)
 ├── Web Server / API / WebSocket
 └── Diagnostics (health, watchdog, observabilidad)

CAPACIDADES / INTERFACES (implementaciones, no módulos que contaminan el Core)
 ├── MQTT, HTTP, LoRa, Zigbee, RS485, CAN, OTA
 ├── Weather, Air Quality, Lightning, Soil, Energy
```

The Core knows the concept of storage and each capability, but concrete
implementations register by interface (`DUDAS-Y-DECISIONES.md` D-0003).

---

## 14. New Features v1.116.0

### 14.1 Master Configuration (`config_master.h`)

Single file `include/config_master.h` (copied from
`ESP32-Base/include/config_master.h.template`) centralizing:

- **GPIO pins** with compile-time `static_assert` validations
- **I²C addresses** with collision validations
- **Feature Flags** for sensors, peripherals, communication
- **Advanced config** (Ethernet PHY, RS485 transceiver, pin origin)

`static_assert` validations fail at compile time if pin or I²C address conflicts
exist, preventing runtime errors.

### 14.2 Universal SensorFactory (ESP32-Base)

```cpp
// base/core/sensors/SensorFactory.hpp
template <typename DomainFactory>
class SensorFactoryBase { ... };

class IDomainSensorFactory {
  virtual Sensor* create(const SensorSpec& spec) = 0;
  virtual const SensorModelInfo* getModelCatalog(uint8_t& count) const = 0;
  virtual bool validateSpec(const SensorSpec&, String*) const = 0;
  virtual bool validateSensorGroup(const vector<SensorSpec>&, String*) const = 0;
};
```

SEMA implements `SemaSensorFactory` with 28-model catalog and mutually exclusive
group validation.

### 14.3 IForecast Interface + ForecastEngine

```cpp
// base/core/prediction/IForecast.hpp
class IForecast {
  virtual void addSample(const char*, uint32_t, float) = 0;
  virtual bool predict(const char*, uint32_t, float&, float&) = 0;
  virtual bool saveState() = 0;
  virtual bool loadState() = 0;
};

// SEMA: ForecastEngine implementa 9 magnitudes
// - Temperatura/Humedad/Presión: tendencia + diurno + AR(1)
// - Viento: persistencia + diurno + Weibull / media circular
// - Lluvia: decaimiento estacional (6h)
// - CO2/PM: tendencia + diurno + persistencia
```

Bayesian confidence: `conf = 1/(1+var*0.1) * exp(-0.15*h) * min(1, N/32)`.

Automatic NVS persistence every hour via `periodicHourly` hook.

### 14.4 DerivedCalculator Extensions

New magnitudes:
- `absolute_humidity` (g/m³), `mixing_ratio` (g/kg), `enthalpy` (kJ/kg)
- `humidex`, `thi`, `apparent_temperature` (Steadman)
- `uvi` from VEML6075 (UVA/UVB)

`Quality` propagation: derived inherits worst input quality.

Fix `rain_accumulated`: accumulates only increment since last reading.

`convertUnit` completed for all magnitudes (metric/imperial).

### 14.3 Master Config in Hardware Profile

`HwProfile.hpp` simplified: pins and flags mapped from `config_master.h` via
`#define SEMA_PIN_X PIN_X`. Hardcoded code removed.

---

## 5. Module Lifecycle (`README.md` §53)

```text
AVAILABLE → INSTALLED → CONFIGURED → ENABLED → RUNNING
RUNNING   → DISABLED  → UNINSTALLED

Errores: INSTALL_ERROR · CONFIG_ERROR · RUNTIME_ERROR · UPDATE_ERROR
```

---

## 6. Data Flow (`README.md` §201, §222)

```text
MEDIR → VALIDAR → PROCESAR → ALMACENAR → PUBLICAR → SINCRONIZAR → DORMIR
                                                                      │
                                              DESPERTAR POR EVENTO ←──┘
```

```text
Hardware → Measurement Engine → Canonical Data → Storage / API / Publishers
```

- **Storage** → local history.
- **API** → JSON (`/api/*`).
- **Publishers** → MQTT, HTTP, cloud services.
- All governed by **System Core** (config, health, watchdog, NTP, security, OTA)
  and **Power Manager** (active / light sleep / deep sleep).

---

## 7. Event Bus and Event Manager (`README.md` §204-205)

Internal bus decouples modules:

```text
RAIN_START → Storage, Alarm, MQTT, Webhook, Dashboard, Wake Manager
```

Events with common structure:

```text
SensorEvent · RainEvent · LightningEvent · BatteryEvent
NetworkEvent · AlarmEvent · SystemEvent · WakeEvent · SleepEvent
```

---

## 8. Scheduler and Dynamic Resources (`README.md` §206-208)

Tasks are created **dynamically based on enabled modules**:

```text
No LoRa → no hay tarea LoRa
No SD   → no hay tarea SD
No PMS5003 → no hay tarea PMS
```

This reduces RAM, CPU, consumption, and complexity.

---

## 9. Priorities and Non-Blocking (`README.md` §202-203)

```text
P1 Core / seguridad / watchdog
P2 Adquisición de sensores
P3 Procesamiento y almacenamiento
P4 Alarmas y eventos
P5 API local
P6 Comunicación
P7 Servicios externos
```

No external service can block `SensorTask`, `MeasurementTask`, `StorageTask`, or
`Watchdog`.

---

## 10. Visualization Levels (`README.md` §230)

```text
Nivel 1 — Estación autónoma (web local, sin servidor)
Nivel 2 — Estación + servicios externos (MQTT, ThingSpeak, Windy, …)
Nivel 3 — Sistema centralizado (Servidor Central opcional)
```

The three levels coexist; the Central Server is never mandatory.

---

## 11. Definition of Done (`README.md` §103)

A functional version requires, at minimum: Core, persistent config, local web,
API, modular dashboard, module and sensor system, catalog, I²C/1-Wire detection,
GPIO/ADC config, expanders, RS485/Modbus, CAN, LoRa, Zigbee, energy measurement,
storage, history, alarms, diagnostics, calibration, config validation, backup,
import/export, OTA, security, watchdog, and documentation. Modules not yet
implemented remain in `AVAILABLE`.

---

## 12. Implementation Plan

The 9 development phases (`README.md` §104) and their status are in
[`Mejoras-y-roadmap.md`](Mejoras-y-roadmap.md).

---

## 13. Core Base Technical Specification

Technical definitions of the five base pieces (D-0041, D-0042, D-0044, D-0045,
D-0046), derived from the contract in [`DUDAS-Y-DECISIONES.md`](DUDAS-Y-DECISIONES.md).

### 13.1 Config JSON Schema v1 (D-0042)

```json
{
  "schema_version": 1,
  "station":  { "id": "SEMA-001", "name": "Estación Norte" },
  "board":    { "profile": "esp32" },
  "network":  { "mode": "STA", "ssid": "", "password": "", "hostname": "sema-001", "mdns": true },
  "time":     { "timezone": "America/Argentina/Buenos_Aires", "ntp": true },
  "sensors":  [],
  "channels": [],
  "buses":    {},
  "storage":  { "backend": "littlefs", "retention_days": 30 },
  "publishers": {},
  "energy":   {},
  "security": { "log_level": "INFO" },
  "modules":  {},
  "runtime":  {}
}
```

Phase 1 implements `station`, `network`, `time`, `storage`, and `security`;
the rest are placeholders completed in later phases.

### 13.2 Canonical Data Model (D-0044)

```cpp
// include/core/Measurement.hpp
enum class Quality : uint8_t {
  Valid, Invalid, Stale, Timeout, OutOfRange,
  CalibrationError, CommunicationError, SensorDisconnected
};

struct Measurement {
  String stationId, sensorId, channelId, measurement, unit;
  float value;
  Quality quality;
  uint32_t sequence, timestamp;
};
```

Equivalent JSON (`README.md` §173):

```json
{
  "station_id": "SEMA-001", "sensor_id": "TEMP_EXT",
  "channel_id": "1", "measurement": "temperature",
  "value": 24.7, "unit": "degC", "quality": "VALID",
  "sequence": 1234, "timestamp": 1790000000
}
```

### 13.3 Event Bus (D-0045)

```cpp
// include/core/EventBus.hpp
enum class EventType : uint8_t {
  Sensor, Rain, Lightning, Battery, Network, Alarm, System, Wake, Sleep
};
enum class Severity : uint8_t {
  Debug, Info, Notice, Warning, Error, Critical
};

struct Event {
  uint32_t id, timestampMs;
  const char* source, *correlationId, *target;
  EventType type;
  Severity severity;
  int32_t value;   // payload numérico simple
};
```

### 13.4 Storage API (D-0046)

```text
Storage API
 ├── NVS        → configuración, identidad, contadores
 ├── Flash/LittleFS/SD → histórico, eventos, logs
```

Minimal interface implemented: `include/core/storage/Storage.hpp` (`begin`,
`getString/putString`, `getUInt/putUInt`, `clear`) + `NvsStore` (Preferences).

### 13.5 REST API `/api/v1` (D-0041)

```text
GET  /api/v1/status        resumen general
GET  /api/v1/health        salud (uptime, heap, wifi, sensores)
GET  /api/v1/system        identidad, firmware, versiones
GET  /api/v1/config        configuración (schema=1)
GET  /api/v1/diagnostics   diagnóstico (reset reason, tasks, buses, storage, power)

PUT  /api/v1/config        aplicar configuración (transaccional, autenticado)
POST /api/v1/restart       reinicio (autenticado)
```

WebSocket at `/ws` for real-time data and events.