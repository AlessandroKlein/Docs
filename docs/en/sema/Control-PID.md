---
tags:
  - sema
  - control
---

# PID Control (concept and future status)

> **Type:** Concept | **Status:** Future | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Explanation of **PID** (Proportional-Integral-Derivative) controllers and their **planned application** in SEMA. **Important: PID is not implemented** in `v1.117.0`; this page exists to document the idea, why thresholds are used today, and how it would be implemented.

## 1. What is a PID?

A PID controller adjusts an **output** (fan power, valve opening) to bring a **measured variable** (temperature, humidity) to a **target** (setpoint), starting from the error:

```text
error = setpoint − medición
```

```mermaid
flowchart LR
    SP["Setpoint"] --> ERR["Error e(t)"]
    PV["Medición (sensor)"] --> ERR
    ERR --> P["P: Kp·e(t)"]
    ERR --> I["I: Ki·∫e(t)dt"]
    ERR --> D["D: Kd·de(t)/dt"]
    P --> SUM["+"] --> OUT["Salida u(t) → actuador"]
    I --> SUM
    D --> SUM
    OUT --> PLANT["Planta"] --> PV
```

## 2. The Three Terms

| Term | Action | Effect of increasing coefficient |
|------|--------|----------------------------------|
| **P** (proportional) | corrects based on current error | faster response, tends to oscillate |
| **I** (integral) | accumulates error over time | eliminates steady-state error, may overshoot |
| **D** (derivative) | reacts to error trend | dampens, amplifies measurement noise |

```text
u(t) = Kp·e(t) + Ki·∫e(t) dt + Kd·de(t)/dt
```

## 3. Current State in SEMA: Thresholds, Not PID

What **does** exist today is the `RuleEngine` (`include/core/alarms/Rule.hpp`, `src/core/alarms/RuleEngine.cpp`), which compares a channel against a threshold:

| Aspect | Actual behavior in v1.117.0 |
|--------|------------------------------|
| Rule fields | `name`, `sensor_id` (`""` = any sensor), `channel_id`, `op`, `value` |
| Operators | `gt` (`>`), `lt` (`<`), `ge` (`>=`), `le` (`<=`); an unknown name falls back to `gt` |
| Generated event | `EventType::Alarm` with fixed **`Warning` severity** (`e.value = valor × 100`, `correlationId = id`) |
| Persistence | `EventLog` on LittleFS (last 100 entries by default) |
| Hysteresis | **Not implemented**: no dual threshold or timing. Can be emulated with two rules and external logic |
| Action on outputs | **No**: the engine only publishes the event; does not write GPIO or PWM |
| Automatic tuning | **No**: no closed loop (no setpoint or feedback) |

That is: today SEMA **detects and notifies**, it does not control. See [Alarms and Rules](Alarmas-y-reglas.md) and [Actuators and Outputs](Actuadores-y-Salidas.md).

## 4. What Is Used Today in Practice (Open Loop)

1. A [rule](Alarmas-y-reglas.md) monitors the channel (e.g., `temperature > 40`).
2. When the threshold is exceeded, an alarm event is emitted and persisted in the `EventLog`.
3. The event is published (MQTT/webhook) or queried via `GET /api/v1/alarms`.
4. **Something external** (a script, Node-RED, Home Assistant, or the Central Server) decides and writes the output with `POST /api/v1/gpio` or `POST /api/v1/shift`.

That "something external" is what currently provides hysteresis or the closed loop.

## 5. Threshold vs PID: When to Use Each

| Loop | Variable | Output | Recommended Control |
|------|----------|--------|---------------------|
| Ventilation | Temperature | Fan | Hysteresis (high inertia, avoids cycling) |
| Irrigation | Soil moisture | Valve/pump | Hysteresis + time limit |
| Heating | Temperature | Heater | Hysteresis; PID if precision is sought |
| CO₂ in greenhouse | CO₂ (SCD30) | Extractor | PID (reasonably fast loop) |
| Chamber humidity | Relative humidity | Humidifier | PID with anti-windup |

> In systems with high inertia (soil, ambient temperature), **hysteresis** is often more robust than a PID; PID helps when you need to eliminate *offset* or track a variable setpoint.

## 6. How It Would Be Implemented (Proposal, Not Implemented)

Tentative design for a future version:

```json
{
  "pid": [
    {
      "id": "co2_extractor",
      "sensor_id": "CO2",
      "channel_id": "co2",
      "setpoint": 800,
      "kp": 0.5, "ki": 0.05, "kd": 0.0,
      "output": { "gpio": 26, "type": "pwm", "min": 0, "max": 255 },
      "period_s": 10,
      "anti_windup": 100,
      "hysteresis": 20
    }
  ]
}
```

Technical requirements to resolve before implementing:

- **Own periodic task** in the `Scheduler` (not in the acquisition loop).
- **Real PWM output**: today PWM output via GPIO/expander is a capability to be confirmed; on 74HC595 it requires assisted *soft-PWM* (see `README.md` §29).
- **Safety**: output limits, maximum on-time, degraded mode if sensor goes offline (`quality != VALID`) and always turn off on failure.
- **Persistence**: config must be validated by `ConfigManager` (new section and bump of `SEMA_CONFIG_SCHEMA_VERSION`).
- **Traceability**: log setpoint, error, and output in the `EventLog`.

None of this exists yet; it is documented so that future implementation respects the "configuration, not firmware" principle.

---

## See Also

- [Alarms and Rules](Alarmas-y-reglas.md) · [Actuators and Outputs](Actuadores-y-Salidas.md) · [Future](Futuro.md)
- [Derived Magnitudes](Magnitudes-derivadas.md) · [Configuration Reference](Referencia-configuracion.md)
