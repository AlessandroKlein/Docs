---
tags:
  - sema
  - development
---

# Development Guide (extending SEMA)

> **Type:** Guide | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

How to extend SEMA **for real**: add a sensor, a publisher, a rule, a derived magnitude, a REST endpoint, or a module, with the real repository paths, the conventions verified on every change, and the mandatory release flow.

Repo: <https://github.com/AlessandroKlein/SEMA> · Firmware: **v1.117.0**

## 1. Quick map: where everything lives

The infrastructure (`SemaCore`, ConfigManager, SensorManager, EventBus, storage, network, web, PowerManager, and ModuleRegistry) is in the **ESP32-Base 0.14.1** repository. The drivers, `SemaSensorFactory`, `SemaLocalSensorFactory`, DerivedCalculator, ForecastEngine, and the glue are in **SEMA**. Do not edit a local copy of infrastructure inside SEMA.

| I want to touch… | Header | Implementation |
|---------------|----------|----------------|
| Startup and orchestration | `include/core/SemaCore.hpp` | `src/core/SemaCore.cpp` |
| Configuration (JSON keys) | `include/core/ConfigManager.hpp` | `src/core/ConfigManager.cpp` |
| Sensors (interface and registration) | `include/core/sensors/Sensor.hpp` · `SensorManager.hpp` | `src/core/sensors/SensorManager.cpp` |
| Driver factory | `include/core/sensors/SemaSensorFactory.hpp` · `SemaLocalSensorFactory.hpp` | `src/core/sensors/SemaSensorFactory.cpp` · `SemaLocalSensorFactory.cpp` |
| A concrete driver | `include/core/sensors/<Modelo>Sensor.hpp` | `src/core/sensors/<Modelo>Sensor.cpp` |
| I²C detection | `include/core/sensors/I2cScanner.hpp` | `src/core/sensors/I2cScanner.cpp` |
| Data model | `include/core/Measurement.hpp` | — (header only) |
| Events | `include/core/EventBus.hpp` | `src/core/EventBus.cpp` |
| Rules and alarms | `include/core/alarms/Rule.hpp` · `RuleEngine.hpp` | `src/core/alarms/RuleEngine.cpp` |
| Derived | `include/core/derived/DerivedCalculator.hpp` | `src/core/derived/DerivedCalculator.cpp` |
| Publishers | `include/core/publishers/Publisher.hpp` · `PublisherManager.hpp` | `src/core/publishers/*.cpp` |
| API/web/dashboard | `include/core/web/HttpServer.hpp` | `src/core/web/HttpServer.cpp` |
| Storage | `include/core/storage/Storage.hpp` · `HistoryStore.hpp` | `src/core/storage/*.cpp` |
| Modules | `include/core/Module.hpp` · `ModuleRegistry.hpp` | `src/core/ModuleRegistry.cpp` |
| Network | `include/core/network/WiFiManager.hpp` | `src/core/network/WiFiManager.cpp` |
| Power | `include/core/PowerManager.hpp` | `src/core/PowerManager.cpp` |
| Hardware profile | `include/hw/HwProfile.hpp` · `include/core/BoardProfile.hpp` | — (build macros) |
| Version | `include/core/Version.hpp` | — |

`src/main.cpp` registers `sema::registerDomainHooks()` and calls
`base::SemaCore::instance()`; its entry points are guarded by `PIO_UNIT_TESTING`.
Weather logic lives in the SEMA domain and infrastructure in Base.

## 2. Repository conventions

1. **One class per file**: `.hpp` in `include/…`, `.cpp` in `src/…`, with the same
relative path (`include/core/sensors/MiSensor.hpp` ↔ `src/core/sensors/MiSensor.cpp`).
2. **Comment the why, not the what.** Every file cites the decision that justifies it
(e.g., `// D-0056`, `// README.md §173`). A `TODO`/`FIXME` includes a reason.
3. **Do not invent APIs, libraries, flags, or commands**: verify against the code or
official documentation. When in doubt, ask.
4. **Do not hardcode secrets** (keys, tokens): they go to configuration (LittleFS).
5. **Do not refactor** code you are not touching (except local cleanup < 10 lines).
6. **One commit per logical change**, in English and with Conventional Commits
(`feat(sensors): …`, `fix(web): …`, `docs: …`, `refactor: …`).
7. **Rioplatense Spanish** in documents and long comments; code identifiers in
English.
8. **No external libraries in Core** (D-0043): each driver encapsulates its
library and exposes only the SEMA interface.

## 3. Add a new sensor

### 3.1 Create the driver

`include/core/sensors/MiSensor.hpp`:

```cpp
#pragma once

#include "core/sensors/Sensor.hpp"

namespace sema {

class MiSensor : public base::Sensor {
public:
  MiSensor(const char* id, uint8_t sda, uint8_t scl);

  const char* id() const override;         // id lógico ("EXT", "MI_01", …)
  const char* model() const override;      // "MI_SENSOR" (valor de la config)
  const char* interface() const override;  // "I2C" | "SPI" | "UART" | "ADC" | "GPIO" | "1-Wire"
  bool begin() override;                   // inicializa y detecta el hardware
  uint8_t measure(base::Measurement out[], uint8_t max) override;  // devuelve la cantidad
  bool healthy() const override;

private:
  const char* id_;
  uint8_t sda_, scl_;
  bool ok_ = false;
  uint32_t sequence_ = 0;
};

}  // namespace sema
```

`src/core/sensors/MiSensor.cpp` (real model: `Sht40Sensor.cpp`):

```cpp
#include "core/sensors/MiSensor.hpp"

#include <Wire.h>

namespace sema {

MiSensor::MiSensor(const char* id, uint8_t sda, uint8_t scl)
    : id_(id), sda_(sda), scl_(scl) {}

const char* MiSensor::id() const { return id_; }
const char* MiSensor::model() const { return "MI_SENSOR"; }
const char* MiSensor::interface() const { return "I2C"; }

bool MiSensor::begin() {
  Wire.begin(sda_, scl_);
  ok_ = /* inicializar la librería */ true;
  return ok_;
}

bool MiSensor::healthy() const { return ok_; }

uint8_t MiSensor::measure(base::Measurement out[], uint8_t max) {
  if (!ok_ || max < 1) {
    return 0;  // nunca escribir fuera del buffer
  }
  const uint32_t ts = nowEpoch();  // "core/Time.hpp": epoch, o uptime si no hay NTP

  out[0].sensorId = id_;
  out[0].channelId = "temperature";
  out[0].measurement = "temperature";
  out[0].value = 0.0f;  // valor medido
  out[0].unit = "degC";
  out[0].quality = base::Quality::Valid;
  out[0].sequence = ++sequence_;
  out[0].timestamp = ts;
  return 1;
}

}  // namespace sema
```

Contract rules:

- `measure()` returns **how many** measurements it wrote and **never** exceeds `max`.
`SensorManager` passes it a buffer of **4** (`Measurement buffer[4]`), so a driver that provides more than 4 measurements needs to enlarge that buffer.
- `begin()` is called once at startup (and on each `applySensors()`); it must be
idempotent.
- The driver **retains the pointer** to `id` (`const char*`), which points to the `String` in
the configuration: any path that changes `sensors[]` must call `SemaCore::applySensors()` again (done by `PUT /api/v1/config`).
- If the library has a global object (`static Adafruit_X x;`), **only one sensor of that model** can be
instantiated** per station.

### 3.2 Register it in the factory

`src/core/sensors/SensorFactory.cpp`:

```cpp
#include "core/sensors/MiSensor.hpp"      // arriba

  if (spec.model == "MI_SENSOR") {
    return new MiSensor(spec.id.c_str(), spec.sda, spec.scl);
  }
```

If the driver needs more fields, they are in `SensorSpec` (`include/core/ConfigManager.hpp`): `id`, `model`, `enabled`, `address`, `rom`, `sda`, `scl`, `bus`, `uart`, `uart_port`, `pin`, `rx`, `tx`, `channel`, `unit`, `scale`, `offset`.

### 3.3 Add the library

If the driver uses a new library, it is added in `platformio.ini` (section `[env:base]` → `lib_deps`, with pinned version) and verified that it compiles:

```ini
lib_deps =
    adafruit/Adafruit SHT4x Library@^1.0.0
    mi-fabricante/Mi Libreria@^1.2.3
```

### 3.4 Use it from the configuration

```json
{
  "sensors": [
    { "id": "MI_01", "model": "MI_SENSOR", "enabled": true, "sda": 21, "scl": 22,
      "channel": "temperature", "unit": "degC", "scale": 1.0, "offset": 0.0 }
  ]
}
```

!!! warning "Three common pitfalls"
    - `enabled: false` (default) makes `applySensors()` **skip** the sensor.
    - The `address` field is parsed but **does not reach the driver**: the address is that of the
code/library.
    - If the model does not exist in the factory, it prints
`Sensor desconocido: MI_01 (modelo MI_SENSOR)` and it is not registered.

## 4. Add a publisher

1. Implement the interface (`include/core/publishers/Publisher.hpp`):

```cpp
class MiPublisher : public Publisher {
public:
  const char* id() const override { return "mi_pub"; }
  bool enabled() const override { return url_.length() > 0; }
  bool publish(const Measurement& m) override;
private:
  String url_;
};
```

2. Instantiate it as a member of `SemaCore` (`include/core/SemaCore.hpp`) and register it
in `SemaCore::setup()`:

```cpp
publishers_.registerPublisher(&miPublisher_);
applyPublishers();   // configura desde config.publishers
```

3. Read its configuration in `SemaCore::applyPublishers()` and add the JSON keys in
`ConfigManager::serialize()`/`parseInto()` plus the `struct PublishersConfig`.
4. **Do not block**: the webhook uses `http.setTimeout(2000)` precisely for that
(D-0010). A slow publisher is discarded, it does not halt acquisition.

## 5. Add a rule

### 5.1 By configuration (the usual way)

```json
{ "rules": [ { "name": "helada", "sensor_id": "EXT", "channel_id": "temperature",
               "op": "lt", "value": 0.0 } ] }
```

- Valid operators: `gt`, `lt`, `ge`, `le` (`parseRuleOp()`; an unknown value falls
to `gt`).
- `sensor_id` empty (`""`) means **any sensor**; `channel_id` is mandatory
(no wildcard).
- Each rule that matches publishes an `Event{type=Alarm, severity=Warning}` with
`correlationId = name` and `value = valor × 100`; the `EventLog` persists it.

### 5.2 Default rule and evaluation in code

If `rules[]` is empty, `SemaCore::applyRules()` adds
`{high_temp, EXT, temperature, Gt, 40.0}`. Evaluation lives in
`RuleEngine::evaluate()`, which runs **every 10 s cycle** over recent
measurements.

!!! danger "Rules have no memory"
`RuleEngine` does not detect edges: while the condition remains true,
    it publishes an alarm **every cycle**. With sustained `temperature > 40` that is 6
    alarms per minute. If you need to notify only once, filter by
    `correlationId`+`sequence` in the consumer or implement hysteresis/state in the
    engine (does not exist today).

## 6. Add a derived magnitude

There are two paths, and it is advisable to choose based on where the value should appear:

| Path | File | When |
|--------|---------|--------|
| `DerivedCalculator::compute()` | `src/core/derived/DerivedCalculator.cpp` | The derived value must travel in the measurement vector to be stored and published. |
| `DerivedCalculator::compute()` | `src/core/derived/DerivedCalculator.cpp` | The derivative is for **presentation/API** (it is calculated when responding to `/api/v1/sensors`). |

Example in `DerivedCalculator` (real `vpd` pattern):

```cpp
// 1) fórmula en el namespace anónimo
float miIndice(float tC, float rh) { return tC * rh / 100.0f; }

// 2) dentro de compute(), sólo si están las entradas
if (!isnan(t) && !isnan(rh)) {
  emit(out, "mi_indice", miIndice(t, rh), "index");
}
```

- `emit()` publishes `sensorId = "DERIVED"`, `channelId = measurement` and
`quality = Valid`.
- If the magnitude has an imperial unit, add its conversion in
`DerivedCalculator::convertUnit()`.
- If the derivative depends on configuration (altitude, wind vane), read it from `sys_`
(`configure()` copies it from `SystemConfig`).

## 7. Add a REST endpoint

1. Declare the handler in `include/core/web/HttpServer.hpp`:

```cpp
void onMiEndpoint();
```

2. Register the route in `HttpServer::begin()` (`src/core/web/HttpServer.cpp` §52-121):

```cpp
server_.on("/api/v1/mi-endpoint", HTTP_GET, [this]() { onMiEndpoint(); });
```

3. Implement the handler: validate, build the JSON, and respond.

```cpp
void HttpServer::onMiEndpoint() {
  if (!webAuthed()) {                                  // sesión o X-API-Key
    server_.send(401, "application/json", "{\"error\":\"unauthorized\"}");
    return;
  }
  DynamicJsonDocument doc(512);                        // tamaño acorde al payload
  doc["mi_campo"] = core_->sensors().count();
  String out;
  serializeJson(doc, out);
  server_.send(200, "application/json", out);
}
```

API conventions:

| Situation | Response |
|-----------|-----------|
| Missing body | `400 {"error":"body required"}` |
| Invalid JSON | `400 {"error":"invalid json"}` |
| Unauthorized | `401 {"error":"unauthorized"}` |
| Login blocked | `429` |
| Internal error | `500 {"error":"…"}` |
| Write success | `200 {"ok":true}` |

- For **risk** endpoints (restart, OTA, pin writes) use `webAuthed()`
at minimum; OTA additionally validates `authorized()` on upload.
- If you change the configuration, after `apply()` call the `applyXxx()`
corresponding ones so the change takes effect **without restarting**.
- Document the route in [REST API](API-REST.md) and in
[Code Reference](Referencia-de-codigo.md) (work rule §2-bis).

## 8. Add a module

`Module` (`include/core/Module.hpp`) defines the contract:

```cpp
class MiModulo : public Module {
public:
  const char* id() const override { return "mi.modulo"; }
  const char* version() const override { return "1.0.0"; }
  bool install() override;    // recursos
  bool configure() override;  // lee su configuración
  bool enable() override;     // habilita
  void start() override;      // arranca
  void loop() override;       // trabajo periódico
  void stop() override;
  bool disable() override;
};
```

It is registered in the Core's `ModuleRegistry`:

```cpp
modules_.registerModule(miModulo_);   // id único; el registro rechaza duplicados
```

`SemaCore::setup()` calls `modules_.enableAll()` (iterates `install → configure → enable → start` for modules in `Available`) and `loopAll()` runs them on each `loop()` iteration if they are `Enabled` or `Running`.

!!! warning "Module state"
There is no runtime installation/uninstallation or permissions: `enableAll()` enables them all at startup. A module with a duplicate `id` is not registered (`registerModule()` returns `false`).

## 9. Modifying the configuration

Every new key is touched in **three places** of `ConfigManager`:

1. `struct` corresponding in `include/core/ConfigManager.hpp` (default in the
declaration).
2. `serialize()` → `doc["seccion"]["clave"] = …`.
3. `parseInto()` → `c.seccion.clave = doc["seccion"]["clave"] | <default>;`
4. If the key is essential, add validation in `validate()`.

Limits and warnings:

- The JSON document is `DynamicJsonDocument doc(16384)`: **16 KB** of configuration.
A configuration that fails to parse is usually one that exceeded the size limit.
- The configuration window is **transactional**: `apply()` backs up, saves, and
reverts if it fails. If your key depends on hardware, validate it beforehand.
- Since v1.114.0 (D-0046) the config is saved in LittleFS `/config.json` (previously
in NVS, where it exceeded the 4 KB limit of a single entry).
- Changing the meaning of an existing key is a **MAJOR** version change
(see [Versioning](VERSIONADO.md)); adding a key with a default is MINOR.

## 10. Mandatory workflow

After **every** code change (`docs/REGLAS-DE-TRABAJO.md` §1), in this order:

```text
1. pio run -e esp32doit-devkit-v1          → debe dar SUCCESS
2. Bump SemVer en include/core/Version.hpp → SEMA_FW_VERSION sin "v"
   (feat → MINOR · fix → PATCH · BREAKING CHANGE → MAJOR)
3. CHANGELOG.md                            → entrada ## [X.Y.Z] - AAAA-MM-DD
4. firmware_manifest.json                  → version + SHA-256 real del .bin
5. Commit (Conventional Commits)           → un cambio lógico = un commit
6. Commit + actualización de main          → gh api (fast-forward, sin force)
7. Release en GitHub                       → gh release create vX.Y.Z --target <commit> … firmware.bin
8. Documentación                           → repo SEMA (docs/*) y repo Docs (docs/es/sema/*)
```

Release checklist (`REGLAS-DE-TRABAJO.md` §6):

- [ ] Tag `vX.Y.Z` created.
- [ ] GitHub Release with notes and artifacts (`.bin`, filesystem).
- [ ] `firmware_manifest.json` with the **actual** SHA-256 of the binary.
- [ ] `CHANGELOG.md` updated (Keep a Changelog: Added/Changed/Fixed/Removed).
- [ ] `README.md` of the repo updated if behavior changed.
- [ ] Docs repo pages synchronized.
- [ ] `python -m mkdocs build` in SUCCESS before publishing documentation.

Map «what changed → what page to update» (summary):

| Change | Page |
|--------|--------|
| New or modified endpoint | [REST API](API-REST.md) + [Code reference](Referencia-de-codigo.md) |
| New configuration key | [Configuration reference](Referencia-configuracion.md) + [Modifiable variables](Variables-modificables.md) |
| New sensor | [Sensors](Sensores.md) + [Compatibility](Compatibilidad.md) + [Code reference](Referencia-de-codigo.md) |
| New or changed pin | [Pin guide](Guia-de-pines.md) + [Hardware and connections](Hardware-y-Conexiones.md) |
| New class or module | [Internal API reference](Referencia-API-interna.md) + [Code reference](Referencia-de-codigo.md) |
| New enum or value | [Enumerations and types](Enumeraciones-y-tipos.md) |
| Architecture decision | [Decisions](Decisiones.md) (+ new ADR) |
| New limitation or blocker | [Improvements and roadmap](Mejoras-y-roadmap.md) + the affected page |
| Release | [CHANGELOG](CHANGELOG.md) + [Change log](Registro-de-cambios.md) + [Evolution](Evolucion.md) |

!!! info "Docs-only does not generate release"
A commit that only touches documentation **does not** bump version or create tag.

## 11. Common errors

| Error | What happens | How to avoid it |
|-------|----------|---------------|
| Writing more than `max` measurements in `measure()` | Memory corruption (buffer is 4) | Respect `max` and return actual count |
| Returning `true` in `begin()` without verifying hardware | Sensor shows as `healthy` and returns garbage | Store actual library result in `ok_` |
| Forgetting `enabled: true` in `sensors[]` | The sensor is not registered and there is no visible error | Check the console: unknown models are warned, disabled ones are not |
| Using `address` from config expecting it to change the address | Has no effect | The address lives in the driver/library |
| Two drivers of the same model with internal `static` | The second overwrites the first | One object per model; encapsulate the instance in the class if needed |
| Two `PCNT` sensors | The driver uses fixed `PCNT_UNIT_0`: the second reconfigures the first | Only one PCNT sensor per station |
| Changing `sensors[]` without calling `applySensors()` | Freed `String` pointers (dangling) | Use `PUT /api/v1/config` or call `applySensors()` |
| Rule without `channel_id` | Never matches (no channel wildcard) | Set correct `channel_id` or `sensor_id: ""` for any |
| Confusing rule with hysteresis | Alarm repeated every 10 s | See §5: the engine has no state |
| Configuration over 16 KB | `parseInto()` fails and config is not applied | Reduce JSON (layout goes separately) |
| Blocking publisher | Stalls the 10 s cycle and the watchdog may reboot | Short timeouts and no internal retries |
| `Serial.printf` with `String` | Weird output or crash | Use `.c_str()` |
| Bumping version on a docs-only change | Unnecessary release | Only `feat`/`fix`/BREAKING bump |
| New `struct` not serialized in `ConfigManager` | Value is lost on reboot | Touch `serialize()` **and** `parseInto()` |

## 12. Debugging

| Tool | Purpose |
|-------------|----------|
| `pio device monitor -b 115200` | Boot banner, I²C detection, registered sensors, alarms |
| `GET /api/v1/health` | Status, free heap, online sensors, and per-task health |
| `GET /api/v1/diagnostics` | Reset reason, history, tasks, modules, events, and I²C devices |
| `GET /api/v1/system` | Board, flash, reserved pins, `pins_from_file`, `demo`, `native_eth` |
| `GET /api/v1/sensors` | Catalog with `healthy` per sensor and all measurements |
| `GET /api/v1/config` | Live configuration (requires session or `X-API-Key`) |
| `GET /api/v1/events` | What events were generated and with what severity |
| Build `demo` (`pio run -e demo`) | Test the web interface and charts without hardware |

## See also

- [Home](Home.md) · [Getting Started](Guia-de-inicio.md) · [Build and Flash](Compilacion-y-flasheo.md)
- [Architecture](Arquitectura.md) · [Code Reference](Referencia-de-codigo.md) ·
[Internal API Reference](Referencia-API-interna.md) · [Modules and Lifecycle](Modulos-y-ciclo-de-vida.md)
- [Decisions](Decisiones.md) · [Testing and Validation](Pruebas-y-validacion.md) ·
[Changelog](Registro-de-cambios.md)
