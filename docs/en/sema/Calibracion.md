---
tags:
  - sema
  - calibration
  - sensors
---

# Calibration

> **Type:** Guide
> **Status:** Stable
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

What calibration types SEMA supports, where they apply in the measurement chain, and how to calibrate each sensor in practice. Sources: `include/core/Calibration.hpp`, `src/core/Calibration.cpp`, `include/core/sensors/SensorManager.hpp`, `src/core/sensors/SensorManager.cpp`, `include/core/ConfigManager.hpp`, `src/core/ConfigManager.cpp`, `src/core/SemaCore.cpp`, `include/core/derived/DerivedCalculator.cpp`, `src/core/web/HttpServer.cpp`.

---

## 1. Model

```cpp
// include/core/Calibration.hpp
struct Calibration {
  float offset = 0.0f;
  float gain   = 1.0f;
  float min    = 0.0f;
  float max    = 0.0f;
  bool  hasRange = false;  // false → no se valida rango
  bool  enabled  = false;
};

void applyCalibration(Measurement& m, const Calibration& c);
```

```cpp
// src/core/Calibration.cpp — implementación completa
if (!c.enabled) return;
m.value = (m.value * c.gain) + c.offset;
if (c.hasRange && (m.value < c.min || m.value > c.max)) {
  m.quality = Quality::OutOfRange;
}
```

In configuration, the equivalent is `CalibrationSpec` (`include/core/ConfigManager.hpp`), without the `enabled` field: SemaCore forces `enabled = true` for **everything** coming from `calibrations[]`.

---

## 2. Supported types

| Calibration type | Supported? | How |
|---------------------|-------------|------|
| Offset (addition) | ✅ | `offset` |
| Gain / scale (product) | ✅ | `gain` |
| 2-point linear (`y = m·x + b`) | ✅ | It is the combination of `gain` + `offset` |
| Range validation | ✅ | `has_range` + `min` + `max` → `Quality::OutOfRange` |
| Multipoint / interpolation table | ❌ | D-0055 provides for it; no code exists |
| Polynomial curve | ❌ | same |
| Filters (moving average, median, IIR) | ❌ | the comment in `Calibration.hpp` says "and (later) filter" |
| Full-sensor calibration (affects all its channels) | ❌ | the key is by **channel** |
| `Quality::CalibrationError` | ❌ | the enum exists (`Measurement.hpp`), no code path assigns it |
| Calibration web page | ❌ | only via `PUT /api/v1/config` (or restoring a backup) |

---

## 3. Where it applies in the measurement chain

The only application point is `SensorManager::readAll()`, i.e. **once per 10 s cycle**, immediately after reading each driver and before derived values:

```cpp
// src/core/sensors/SensorManager.cpp
Measurement buffer[4];
for (Sensor* sensor : sensors_) {
  if (!sensor->healthy()) continue;
  const uint8_t n = sensor->measure(buffer, 4);
  for (uint8_t i = 0; i < n; ++i) {
    const String key = buffer[i].sensorId + ":" + buffer[i].channelId;
    auto it = calibrations_.find(key);
    if (it != calibrations_.end()) applyCalibration(buffer[i], it->second);
    measurements_.push_back(buffer[i]);
  }
}
coreHooks().computeDerived(measurements_); // DerivedCalculator; no se recalibra como driver
```

```text
driver ──► scale/offset del SensorSpec ──► applyCalibration(gain,offset) ──► rango/calidad
(solo ADC, PCNT, SOLAR, ADS1115, CO)              │
                                                  ▼
                        Vector<Measurement> ──► DerivedCalculator ──► histórico ──► MQTT/webhook
                                                  └──────────────► reglas de alarma
```

Fine points, all verifiable in code:

1. **Double scaling in analog sensors.** `AdcSensor::measure()` already applies
`value = raw * scale + offset` using the `scale`/`offset` fields from `SensorSpec`; then
   `applyCalibration()` applies `gain`/`offset` from `calibrations[]`. The net result is
   `(raw · scale + offsetSensor) · gain + offsetCal`.
2. **The key is `sensorId + ":" + channelId`.** It does not use `measurement` or the model. A
`sensor_id`/`channel_id` that do not match exactly simply **are not applied**, with no
   warning or error.
3. **Derivatives are not calibrated** (they are created after the calibration loop).
4. **Quality propagates to the derived calculation**: `DerivedCalculator` inherits the worst quality from its inputs and does not emit when valid data is missing.
5. History **does** store the resulting quality (`OUT_OF_RANGE`, …), so a misconfigured
range is visible in `GET /api/v1/history` and in the charts.
6. Reinitialization is explicit: `SemaCore::applyCalibrations()` performs
`sensors_.clearCalibrations()` and reloads the entire map. It is invoked in `setup()` and
   on each `PUT /api/v1/config` / `POST /api/v1/backup`.

---

## 4. Actual calibration keys by driver

| Model | `channelId` to use in the key | Example `sensor_id`+`channel_id` |
|--------|------------------------------------------|-------------------------------------|
| `BME280` | `temperature`, `humidity`, `pressure` | `EXT` + `temperature` |
| `SHT40` / `SHT31` / `AHT20` | `temperature`, `humidity` | `INT` + `humidity` |
| `DS18B20` | `temperature` (`SOIL`, `SOIL_1`, … if multiple) | `SOIL` + `temperature` |
| `BH1750` | `light` | `LUX` + `light` |
| `SCD30` | `co2`, `temperature`, `humidity` | `CO2` + `co2` |
| `SGP30` | `eco2`, `tvoc` | `VOC` + `tvoc` |
| `VEML6075` | `uv_index`, `uva`, `uvb` | `UV` + `uv_index` |
| `AS3935` | `lightning_distance` | `RAYO` + `lightning_distance` |
| `PMS5003` | `pm1_0`, `pm2_5`, `pm10_0` | `PM` + `pm2_5` |
| `ADS1115` | the value of `spec.channel` | `ADC1` + `voltage` |
| `ADC` | the value of `spec.channel` (e.g. `voltage`, `soil_moisture`) | `BATT` + `voltage` |
| `PCNT` | the value of `spec.channel` (e.g. `rain`, `wind_speed`) | `RAIN` + `rain` |
| `SOLAR` | `solar_radiation` (fixed in the driver) | `PYRA` + `solar_radiation` |
| `CO` | `co` | `CO` + `co` |

In the default catalog (when `sensors[]` is empty) the ids are `EXT`, `INT`, `SOIL`, `LUX`, `AUX` and `BATT`.

---

## 5. Exact format of `calibrations[]`

```json
"calibrations": [
  { "sensor_id": "EXT",  "channel_id": "temperature", "gain": 1.0,   "offset": -0.5, "has_range": true, "min": -40.0, "max": 85.0 },
  { "sensor_id": "BATT", "channel_id": "voltage",     "gain": 1.021, "offset": -0.35, "has_range": true, "min": 9.0,  "max": 15.0 },
  { "sensor_id": "SOIL", "channel_id": "soil_moisture","gain": 1.0,  "offset": 0.0,  "has_range": true, "min": 0.0,  "max": 100.0 }
]
```

| Key | Type | Default | Description |
|-------|------|---------|-------------|
| `sensor_id` | str | `""` | Logical sensor id; concatenated with `channel_id` to form the key |
| `channel_id` | str | `""` | Logical channel to calibrate |
| `gain` | float | `1.0` | Multiplicative factor |
| `offset` | float | `0.0` | Additive term (in the channel's unit) |
| `has_range` | bool | `false` | If `false`, `min`/`max` are ignored
| `min` | float | `0.0` | Lower limit
| `max` | float | `0.0` | Upper limit

**Default calibration** (when `calibrations[]` is empty) — the code creates a single structure and registers it for two channels:

```text
enabled = true · gain = 1.0 · offset = 0.0 · has_range = true · min = -40.0 · max = 85.0
→ "EXT:temperature"
→ "INT:temperature"
```

That is: from the factory **only** outdoor and indoor temperature have range validation. All other channels remain uncalibrated.

!!! danger "`has_range: true` with `min`/`max` at 0"
Since the defaults for `min` and `max` are `0.0`, enabling `has_range` without setting limits marks **every** value other than 0 as `OUT_OF_RANGE`. There is no validation to prevent it.

---

## 6. Orders of magnitude and numerical examples

### Battery via ADC (divider 11:1)

In the fixed catalog (`src/core/SemaCore.cpp`):

```cpp
static AdcSensor battery("BATT", SEMA_PIN_BATTERY_ADC, "voltage", "V",
                         3.3f * 11.0f / 4095.0f, 0.0f);
```

- Pin: `SEMA_PIN_BATTERY_ADC` = **GPIO 34** (`include/core/BoardProfile.hpp`); 12-bit ADC
bits (`analogReadResolution(12)`), reading 0–4095.
- Sensor scale: `3.3 × 11 / 4095` = **0.0088645 V/count** → full scale 36.3 V.
- Channel/magnitude: `voltage`, unit `V`.

Numerical example (own arithmetic on that data):

| `raw` | `value = raw × 0,0088645` | With `gain 1,021`, `offset −0,35` |
|-------|---------------------------|-----------------------------------|
| 1000 | 8.86 V | 8.70 V |
| 1240 | 10.99 V | 10.87 V |
| 1350 | 11.97 V | 11.87 V |
| 1500 | 13.30 V | 13.23 V |
| 1860 | 16.49 V | 16.49 V |

The `gain`/`offset` pair is obtained by comparing against a multimeter: `gain` corrects the divider's scale error and `offset` the ADC's zero error. Two well-separated reference points (e.g., 11.0 V and 14.0 V) suffice to determine both.

### Soil moisture

There is no dedicated soil moisture driver among the 21 models (`src/core/sensors/SensorFactory.cpp`): an analog `ADC` sensor is used with `channel: "soil_moisture"` and `unit: "%"`, whose `scale`/`offset` map the raw reading to percentage. Example configuration consistent with the driver:

```json
{ "id": "SOIL", "model": "ADC", "pin": 35, "channel": "soil_moisture", "unit": "%",
  "scale": -0.02442, "offset": 100.0, "enabled": true }
```

With that scale, `raw 4095` → ≈ 0 % and `raw 0` → 100 % (capacitive sensor: more voltage = drier). Fine adjustment with `calibrations[]`: if saturated soil (100 %) reads 96 %, `gain = 100/96 = 1,0417`; if dry soil (0 %) reads 2 %, `offset = -2,0`.

### Pressure (BME280)

Against a reference station: `gain = 1.0` and `offset` equal to the measured difference (e.g., the sensor reads 1011.2 hPa and the reference 1013.3 hPa → `offset: +2.1`). The BME280 pressure already comes in hPa (`readPressure() / 100.0f`).

### WH-SP-WD wind vane (resistance table)

The wind vane **does not** use `calibrations[]`. It is calibrated with two `system` keys:

| Key | Default | Role |
|-------|---------|-----|
| `wind_resistors[8]` | `33000, 8200, 1000, 2200, 3900, 16000, 120000, 64900` Ω | One resistor per position, in datasheet order: N, NE, E, SE, S, SW, W, NW |
| `wind_rpull` | `10000.0` Ω | Divider pull-up resistance |
| `wind_direction_pin` | `0` | Wind vane ADC pin; `0` = no vane (no `wind_direction` emitted) |
| `wind_north_offset` | `0.0`° | North offset, in degrees |

The calculation for each position (`DerivedCalculator::windVanePositions()`) is a 12-bit resistive divider:

```text
posición directa:    ADC_i   = round(4095 · R_i / (R_i + Rpull))         ángulo = i · 45°
posición intermedia: R_par   = R_i · R_(i+1) / (R_i + R_(i+1))           ángulo = i · 45° + 22,5°
                     ADC_par = round(4095 · R_par / (R_par + Rpull))
```

`windVaneRawAngle()` returns the angle of the position whose `ADC_i` is closest to the read value (distance in counts, linear search over 16 positions). `windDirection()` subtracts `wind_north_offset` and normalizes to 0–360.

Table of the 16 positions with the **repo defaults** *(counts calculated with the formula above; for reference only, not in code)*:

| # | Direction | Angle | Source | R (Ω) | Expected ADC |
|---|-----------|--------|--------|-------|--------------|
| 0 | N | 0° | direct | 33 000 | 3143 |
| 1 | NNE | 22.5° | 33 k ∥ 8.2 k | 6568 | 1623 |
| 2 | NE | 45° | direct | 8 200 | 1845 |
| 3 | JAN | 67.5° | 8.2 k ∥ 1 k | 891 | 335 |
| 4 | E | 90° | direct | 1 000 | 372 |
| 5 | ESE | 112.5° | 1 k ∥ 2.2 k | 688 | 263 |
| 6 | SE | 135° | direct | 2 200 | 738 |
| 7 | SSE | 157.5° | 2.2 k ∥ 3.9 k | 1407 | 505 |
| 8 | S | 180° | direct | 3 900 | 1149 |
| 9 | SSO | 202.5° | 3.9 k ∥ 16 k | 3136 | 978 |
| 10 | SO | 225° | direct | 16 000 | 2520 |
| 11 | WSW | 247.5° | 16 k ∥ 120 k | 14 118 | 2397 |
| 12 | W | 270° | direct | 120 000 | 3780 |
| 13 | WNW | 292.5° | 120 k ∥ 64.9 k | 42 120 | 3309 |
| 14 | NW | 315° | direct | 64 900 | 3548 |
| 15 | NNW | 337.5° | 64.9 k ∥ 33 k | 21 876 | 2810 |

Procedure:

1. Measure the 8 actual resistances of the vane and the pull-up with a multimeter, and load them
into the «Vane» page (or `POST /api/v1/wind/resistors`) — the POST accepts `rpull` and the
   array `resistors` of 8 elements.
2. Point the vane to true north and use «🧭 Calibrate north»
(`POST /api/v1/wind/north`): saves the current raw angle as `wind_north_offset`.
3. Verify with `GET /api/v1/sensors` the value of `wind_direction` (unit `deg`).
4. Check that each quarter turn falls on the expected angle; if a position jumps to
its neighbor, check the corresponding resistor or the value of `wind_rpull`.

!!! note "Wind direction is calculated on demand, not in the cycle"
`DerivedCalculator::compute()` —where the vane ADC reading lives— runs
    from `GET /api/v1/sensors`, not from the 10 s cycle. That is why `wind_direction`
    appears in the API but **is not** saved in `/history.jsonl`.

### Pyranometer / solar radiation

There is no specific pyranometer driver: `model: "SOLAR"` (`SolarSensor`) is used, which is a
generic ADC with fixed channel and unit `solar_radiation` / `W/m2`. The `scale` converts
sensor mV to W/m² and the `offset` corrects the nighttime zero:

```json
{ "id": "PYRA", "model": "SOLAR", "pin": 36, "scale": 0.2, "offset": 0.0, "enabled": true }
```

Example: `raw 1500` with `scale 0.2` → 300 W/m²; if at night the sensor reads 12 W/m²,
`offset: -12.0`. A reasonable physical ceiling is enforced with `calibrations[]`
(`has_range: true`, `min: 0`, `max: 1500`) so that an out-of-range reading is
flagged as `OUT_OF_RANGE` instead of polluting the history.

---

## 7. General calibration procedure

1. **Stabilize**: leave the sensor for at least 2 reading cycles (20 s) in the
reference condition (thermal bath, saturated air, pressure standard).
2. **Read raw**: `GET /api/v1/sensors` and note `value` for the target `sensor_id`/`channel_id`
(do not confuse with `DERIVED` values).
3. **Calculate**: `gain = (ref_alto − ref_bajo) / (med_alto − med_bajo)`;
`offset = ref_bajo − gain · med_bajo`.
4. **Load** with `PUT /api/v1/config` including the full `calibrations[]` array (the
`PUT` replaces the entire config; `parseInto()` rebuilds the vector from scratch).
5. **Verify** without restart: `onConfigPut()` reapplies calibrations on the fly
(`applyCalibrations()`), so the next cycle already comes out calibrated.
6. **Persist**: config ends up in LittleFS (`/config.json`); a backup (`GET /api/v1/backup`) includes it
and `POST /api/v1/backup` restores it.

```bash
# 1) ver el valor actual
curl -s http://sema.local/api/v1/sensors | jq '.measurements[] | select(.sensor_id=="BATT")'
# 2) subir la calibración (config completa)
curl -X PUT http://sema.local/api/v1/config -H 'X-API-Key: <api_key>' \
     -H 'Content-Type: application/json' --data @config.json
```

---

## See also

- [Sensors](Sensores.md) · [Derived magnitudes](Magnitudes-derivadas.md)
- [Alarms and rules](Alarmas-y-reglas.md) · [Energy and consumption](Energia-y-consumo.md)
- [Storage and history](Almacenamiento-e-historico.md)
- [Configuration Reference](Referencia-configuracion.md) · [API REST](API-REST.md)
- [Pin guide](Guia-de-pines.md) · [Enumerations and types](Enumeraciones-y-tipos.md)
