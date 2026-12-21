---
tags:
  - sema
  - derived
---

# Derived Measures

> **Type:** Reference | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Active formulas live in `src/core/derived/DerivedCalculator.cpp`. There is no second `DerivedEngine` in 1.117.0.

## 1. Evaluation

`DerivedCalculator::compute(raw, out, units)` receives raw measurements and adds derived ones when their inputs are available and valid. Output preserves the `Measurement` model so storage, rules, publishers, and web use the same contract.

- A derived measure is not re-calibrated as if it were an independent driver.
- Quality propagates from inputs; an invalid input does not become a `VALID` estimate without context.
- Metric/imperial conversion uses `convertUnit` and canonical names.
- Formulas without sufficient inputs are skipped.

## 2. Temperature and Humidity

### Dew Point

Magnus form: with temperature `T` and relative humidity `RH`, computes `γ = ln(RH/100) + aT/(b+T)` and `Td = bγ/(a-γ)`. Exact constants are those in active code. Output: `dew_point`, °C.

### Heat Index and Sensations

| Measure | Inputs | Meaning |
|---------|--------|---------|
| `heat_index` | T + RH | Rothfusz heat index |
| `humidex` | T + RH | Canadian humidex |
| `thi` | T + RH | Temperature-humidity index |
| `apparent_temperature` | T + RH + wind | Steadman apparent temperature |
| `wind_chill` | T + wind | Wind chill sensation |

Formulas have physical domains; do not extrapolate outside them without reviewing implementation.

### Air Humidity

| Measure | Unit | Inputs |
|---------|------|--------|
| `vpd` | kPa | T + RH |
| `absolute_humidity` | g/m³ | T + RH |
| `mixing_ratio` | g/kg | T + RH + pressure |
| `enthalpy` | kJ/kg | T + RH + pressure |

## 3. Pressure and Altitude

| Measure | Unit | Description |
|---------|------|-------------|
| `qnh` | hPa | Sea-level pressure using pressure, temperature, and configured altitude |
| `barometric_altitude` | m | Estimated altitude from pressure |

Station altitude is configured in `SystemConfig` domain data; not "discovered" from a temperature sensor.

## 4. Radiation and Air

| Measure | Input | Output |
|---------|-------|--------|
| `uvi` | UVA + UVB from VEML6075 | UV index |
| `aqi` | PM2.5 | AQI with EPA breakpoints implemented |

Input quality matters: an invalid UV or PM reading should not produce a reliable output.

## 5. Rain

| Measure | Unit | Behavior |
|---------|------|----------|
| `rain_rate` | mm/h | Rate calculated from samples and time |
| `rain_accumulated` | mm | Sums increments between readings |

Accumulator does not re-add the counter total each cycle. Its RAM state resets if no specific persistence.

## 6. Wind

`wind_direction` comes from wind vane and its resistor network/calibration. North offset is normalized in degrees. `wind_speed` is input for other derived measures; its PCNT measurement is not a derived measure.

## 7. Units and Publishing

`convertUnit` covers, among others, temperature, pressure, wind, rain, light, radiation, absolute humidity, mixing ratio, enthalpy, lightning distance, and particles. Response unit changes with value; not just label conversion.

## 8. Extending

1. Identify canonical inputs and required quality.
2. Implement formula in `DerivedCalculator`.
3. Emit with coherent unit and quality.
4. Add conversion and JSON label if exposed in web.
5. Add known values and edge cases to suite.
6. Update [DERIVED](DERIVED.md) and the [full technical reference](DERIVED_CALCULATOR.md).

## See Also

- [DERIVED](DERIVED.md) · [DerivedCalculator Technical](DERIVED_CALCULATOR.md)
- [Calibration](Calibracion.md) · [Sensors](Sensores.md)
- [Testing and Validation](Pruebas-y-validacion.md)