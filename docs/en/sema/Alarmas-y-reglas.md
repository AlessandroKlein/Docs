---
tags:
  - sema
  - alarms
  - rules
---

# Alarms and rules

> **Type:** Reference
> **Status:** In development
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

How SEMA alarms are defined, evaluated and logged. Sources:
`include/core/alarms/Rule.hpp`, `include/core/alarms/RuleEngine.hpp`,
`src/core/alarms/RuleEngine.cpp`, `include/core/ConfigManager.hpp`,
`src/core/ConfigManager.cpp`, `src/core/SemaCore.cpp`, `include/core/EventBus.hpp`,
`include/core/events/EventLog.hpp`, `src/core/web/HttpServer.cpp`.

---

## 1. Model: the ruler

`Rule` (`include/core/alarms/Rule.hpp`) has exactly five fields:

| C++ field | Type | Origin in config | Description |
|-----------|------|------------------|-------------|
| `id` | `String` | `rules[].name` | ruleId; travels as `correlationId` of the event |
| `sensorId` | `String` | `rules[].sensor_id` | Sensor to monitor; `""` = any sensor |
| `channelId` | `String` | `rules[].channel_id` | Logical channel to compare (`temperature`, `voltage`, …) |
| `op` | `RuleOp` | `rules[].op` | Comparison operator |
| `threshold` | `float` | `rules[].value` | Threshold |

`RuleOp` is a `enum class : uint8_t` with **four** values:

| Enum | Symbol | Name in config |
|------|---------|------------------|
| `RuleOp::Gt` | `>` | `gt` |
| `RuleOp::Lt` | `<` | `lt` |
| `RuleOp::Ge` | `>=` | `ge` |
| `RuleOp::Le` | `<=` | `le` |

`parseRuleOp()` (header, `inline`) compares to `strcmp`: any string other than
`"lt"`, `"ge"`, or `"le"`—including an explicit `nullptr` and `"gt"`—falls into
`RuleOp::Gt`. There is no configuration error due to unknown operator.
`RuleEngine` has no `removeRule()` or editing: only `addRule()`, `clear()` and `evaluate()`.

---

## 2. Exact format of `rules[]` in settings

`RuleSpec` (`include/core/ConfigManager.hpp`) is serialized like this
(`ConfigManager::serialize()`, read in `parseInto()`):

```json
"rules": [
  { "name": "high_temp",     "sensor_id": "EXT",   "channel_id": "temperature", "op": "gt", "value": 40.0 },
  { "name": "battery_low",   "sensor_id": "BATT",  "channel_id": "voltage",     "op": "lt", "value": 11.5 },
  { "name": "cualquier_gust","sensor_id": "",      "channel_id": "wind_gust",   "op": "ge", "value": 20.0 }
]
```

| Key | Type | Default if missing | Notes |
|-------|------|------------------|-------|
| `name` | str | `""` | If empty, the event exits with `rule: ""` (not validated) |
| `sensor_id` | str | `""` | `""` = compares against **all** sensors |
| `channel_id` | str | `""` | **Exact and case-sensitive** comparison against `Measurement::channelId` |
| `op` | str | `"gt"` | `gt` · `lt` · `ge` · `le`; another value → `gt` |
| `value` | float | `0.0` | Threshold |

Behavior Notes:

- The comparison is against **`channelId`**, not against `measurement`. For most of
  The drivers match, but it is advisable to verify it by driver (see
  [Calibration §4](Calibracion.md)).
- If `rules[]` is empty, `SemaCore::applyRules()` loads **a** factory rule with the
  code literal values: `id = "high_temp"`, `sensorId = "EXT"`,
  `channelId = "temperature"`, `op = RuleOp::Gt`, `threshold = 40.0f`.
- The rules do not have a `enabled` field: to deactivate one you have to delete it from the array.
- The rules live in the config (`/config.json`) and are re-applied without restarting when
  saved from `PUT /api/v1/config` or `POST /api/v1/backup`
  (`onConfigPut()` calls `core_->applyRules()`).

---

## 3. How they are evaluated

There is no periodic evaluation of alarms or subscription to events: the evaluation is
**per batch of measurements**, within the 10 s sensor cycle.

```cpp
// src/core/SemaCore.cpp — scheduler "sensors.read", cada 10 000 ms
sensors_.readAll();                       // drivers + calibración + DerivedCalculator
http_.broadcastMeasurements(...);
for (const Measurement& m : sensors_.measurements()) {
  history_.append(m);                     // 1) histórico
  publishers_.publishAll(m);              // 2) MQTT / webhook
}
rules_.evaluate(sensors_.measurements()); // 3) alarmas
```

`RuleEngine::evaluate()` runs through the Cartesian product **rules × measurements**:

```cpp
for (const Rule& r : rules_)
  for (const Measurement& m : measurements)
    if (matches(r, m)) { /* publica EventType::Alarm */ }
```

`matches()`:

1. If `r.sensorId` is not empty and `m.sensorId != r.sensorId` → does not match.
2. If `m.channelId != r.channelId` → does not match.
3. Apply the operator on `m.value` (float) against `r.threshold`.

```text
cada 10 s ─► readAll() ─► Vector<Measurement> ─► RuleEngine::evaluate()
                                                    │ por cada match
                                                    ▼
                                        Event{ type = Alarm } ─► EventBus
                                                                    ├─► EventLog (RAM + /events.jsonl)
                                                                    └─► handler serial [ALARM]
```

Verifiable consequences of this design:

- **No edge detection**: If the condition is maintained, the alarm is issued **once
  per cycle** (every 10 s), not once per transition.
- **No hysteresis, no cooldown, no minimum duration and no logical combination.**
- **No quality filter**: a measurement with `quality = OUT_OF_RANGE`,
  `SENSOR_DISCONNECTED` or `STALE` still triggers rules (only `value` is compared).
- **Includes derivatives**: `DerivedCalculator` adds its measurements (`sensorId = "DERIVED"`)
  before `evaluate()`, so a rule about `sensor_id: ""` and
  `channel_id: "heat_index"` is also evaluated.

---

## 4. The event that is published

`RuleEngine::evaluate()` builds the event by hand:

| Field `Event` | Value set by the motor | In `/api/v1/events` |
|---------------|---------------------------|---------------------|
| `id` | `0` (always) | is not exposed |
| `timestampMs` | `millis()` (uptime, **not** epoch) | `ts` |
| `source` | `m.sensorId` | `source` |
| `type` | `EventType::Alarm` | `type: "alarm"` |
| `severity` | `Severity::Warning` (**fixed**) | `severity: "WARNING"` |
| `value` | `static_cast<int32_t>(m.value * 100.0f)` | `value` |
| `correlationId` | `r.id` | `rule` |
| `target` | `""` | is not exposed |

Numerical details:

- `value` is the value **scaled ×100** and truncated to a 32-bit integer: 23.4 °C → `2340`;
  1013.25 hPa → `101325`. Casting truncates towards zero, so −0.5 → `-50`.
- The range of `int32` (±2 147 483 647) overflows if `|valor| > 21 474 836`, something possible
  in quantities with large units (e.g. a power in W or a pulse counter).
- `timestampMs = millis()` means that `ts` **is not a date**. The page `/events`
  formats with `new Date(e.ts).toLocaleString()`, that is, it interprets it as epoch in
  milliseconds: on a real computer the times displayed are from January 1970.

---

## 5. Possible actions (those that exist today)

| Action | Implemented? | Where |
|--------|----------------|-------|
| Post `EventType::Alarm` to the EventBus | ✅ | `RuleEngine::evaluate()` |
| Persistent event log | ✅ (no condition) | `EventLog::onEvent()` → `/events.jsonl` (LittleFS) |
| Log by serial | ✅ | Subscriber `EventType::Alarm` on `SemaCore::setup()`: `[ALARM] <regla> → <sensor> = <value>` |
| HTTP query | ✅ | `GET /api/v1/events` and `GET /api/v1/alarms` |
| Webhook/MQTT | ❌ | `PublisherManager::publishAll()` only receives **measurements**; events do not go through publishers |
| Local action (GPIO, relay, siren) | ❌ | The motor does not touch `GpioManager` |
| Notification (mail, push) | ❌ | — |
| Logical combination of rules | ❌ | — |
| Condition due to change, absence or duration | ❌ | — |

```text
Regla cumple ──► Event bus ──┬──► EventLog (RAM 100 + /events.jsonl, rota a 200)
                             ├──► Serial [ALARM]
                             └──► GET /api/v1/alarms
                                     ▲
                          módulo externo / script
                                     │
                                     └──► POST /api/v1/gpio  (actuación real)
```

!!! warning "Automatic action is NOT in the firmware"
    To close a relay based on an alarm, an external actor is required to consult
    `GET /api/v1/alarms` (or MQTT listener) and run `POST /api/v1/gpio`. Pattern
    documented in [Actuators and outputs](Actuadores-y-Salidas.md) and
    [PID](Control-PID.md) control.

!!! note "Severity is not configurable"
    `EventType`/`Severity` (`include/core/EventBus.hpp`) offer `DEBUG`, `INFO`,
    `NOTICE`, `WARNING`, `ERROR`, `CRITICAL`, but the rules engine always writes
    `Warning`. There is no severity or priority field in `rules[]`.

---

## 6. HTTP: `GET /api/v1/events` and `GET /api/v1/alarms`

Both handlers respond from the **queue in RAM** of `EventLog` (maximum 100 events, the
latest), not from the archive, and **does not require authentication**.

```json
{ "events": [ { "ts": 523410, "type": "alarm", "source": "EXT", "rule": "high_temp",
                "severity": "WARNING", "value": 4100 } ] }
```

`/api/v1/alarms` uses the same format with the root key `alarms` and discards everything that is not
be `type == "alarm"`:

```json
{ "alarms": [ { "ts": 523410, "source": "EXT", "rule": "high_temp",
                "severity": "WARNING", "value": 4100 } ] }
```

| Endpoint | Root key | Filter | Limit/`limit` |
|----------|-----------|--------|----------------|
| `GET /api/v1/events` | `events` | none (includes `system`) | ❌ does not accept parameters; tail-bounded size of 100 |
| `GET /api/v1/alarms` | `alarms` | `type == alarm` | ❌ does not accept parameters |

In practice, and without extra modules, the queue contains only two types of events: `system`
(one per startup, `rule: "boot"`) and `alarm` (those from the rules engine). No other
public component on the bus.

---

## 7. real examples

All three examples are valid against the current code (the `channel_id`s exist in the
corresponding drivers) and are applied with `PUT /api/v1/config`:

**High outside temperature (the factory rule)**

```json
{ "name": "high_temp", "sensor_id": "EXT", "channel_id": "temperature", "op": "gt", "value": 40.0 }
```

**Low battery** (requires `ADC` sensor with `id: "BATT"`, `channel: "voltage"`)

```json
{ "name": "battery_low", "sensor_id": "BATT", "channel_id": "voltage", "op": "lt", "value": 11.5 }
```

**Strong burst, no matter which sensor measures it**

```json
{ "name": "strong_gust", "sensor_id": "", "channel_id": "wind_gust", "op": "ge", "value": 20.0 }
```

**Low soil moisture** (analog channel defined by configuration; see
[Calibration §7](Calibracion.md))

```json
{ "name": "soil_dry", "sensor_id": "SOIL", "channel_id": "soil_moisture", "op": "lt", "value": 25.0 }
```

Quick verification over HTTP:

```bash
curl -X PUT http://sema.local/api/v1/config -H 'X-API-Key: <api_key>' \
     -H 'Content-Type: application/json' --data @config.json
curl http://sema.local/api/v1/alarms
```

---

## 8. Specification vs. implementation

`README.md` §63 requests that each alarm allow *Enable, Disable, Threshold,
Hysteresis, Time, Priority, Action and Notification*; `D-0059` (docs/DOUBTS-AND-DECISIONS.md)
extends to conditions for *change, absence, duration and logical combination* with actions of
*webhook, publisher, registration and local action*.

| Requirement | Status |
|-----------|--------|
| Threshold with `>`, `<`, `>=`, `<=` | ✅ |
| Configurable over HTTP (config in LittleFS) | ✅ |
| Persistent event log | ✅ |
| Multiple sensors and rulers | ✅ |
| Enable/disable by rule | ❌ (delete from array) |
| Hysteresis | ❌ (`README.md` §63) |
| Time / minimum duration / cooldown | ❌ |
| Configurable priority and severity | ❌ (always `WARNING`) |
| Automatic local action (GPIO) | ❌ (requires external module) |
| Notification (webhook/MQTT events) | ❌ |
| Logical combination of conditions | ❌ |
| Condition for change / absence | ❌ |
| Quality rules (STALE, OUT_OF_RANGE) | ❌ |

**Reasonable solution paths** (without breaking the `schema_version: 1` scheme):

1. Add `enabled`, `severity`, `hysteresis` and `cooldown_s` to `RuleSpec`/`Rule`, with
   state by rule in RAM (last time triggered and last value).
2. Evaluate by edge: save `matched` per rule and publish only on transition.
3. Publish events by `PublisherManager` (today it only accepts `Measurement`).
4. Add an optional local action (`gpio_pin` + `gpio_value` in the rule) by reusing
   `GpioManager::write()`, with the safety caveat that the outputs are physical.

---

## See also

- [Storage and history](Almacenamiento-e-historico.md) · [Calibration](Calibracion.md)
- [Derived quantities](Magnitudes-derivadas.md) · [Energy and consumption](Energia-y-consumo.md)
- [REST API](API-REST.md) · [Configuration Reference](Referencia-configuracion.md)
- [Actuators and outputs](Actuadores-y-Salidas.md) · [PID control](Control-PID.md)
- [Enumerations and types](Enumeraciones-y-tipos.md)
