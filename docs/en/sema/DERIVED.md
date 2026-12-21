---
tags:
  - sema
  - derived
---

# Derived magnitudes with DerivedCalculator

> **Type:** Reference Guide | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

`DerivedCalculator` is the only active derived engine in SEMA. The legacy
`DerivedEngine` was removed in 1.117.0.

## Contract and flow

The `base::CoreHooks::derivedConfigure` hook configures the calculator and
`computeDerived` invokes it over the measurement vector. Raw inputs are preserved
and new magnitudes are added to the same canonical model for history, rules,
publishing, and forecasting.

```text
Measurements crudas
    → DerivedCalculator::compute(raw, out, units)
    → crudas + derivadas con Quality propagada
    → HistoryStore / RuleEngine / PublisherManager / ForecastEngine
```

## Families

| Inputs | Representative outputs |
|---|---|
| Temperature + humidity | `dew_point`, `heat_index`, `vpd`, `absolute_humidity`, `humidex`, `thi` |
| Temperature + wind | `wind_chill` |
| Pressure + temperature/altitude | `qnh`, `barometric_altitude` |
| Temperature + humidity + pressure | `mixing_ratio`, `enthalpy` |
| Temperature + humidity + wind | `apparent_temperature` |
| UVA + UVB | `uvi` |
| PM2.5 | `aqi` |
| Rain | `rain_rate`, `rain_accumulated` |
| Wind vane | `wind_direction` |

The `convertUnit` conversion covers supported magnitudes in metric/imperial mode.
Outputs inherit the worst quality of their inputs to avoid presenting a formula based on faulty data as valid.

## Rules for extending

1. Declare the canonical magnitude and its unit.
2. Do not emit if inputs are missing or non-finite.
3. Propagate `Quality`.
4. Add conversion and web labels when applicable.
5. Add a concrete case to the `test_derived_calculator` suite.
6. Document formula, range, and dependencies.

`rain_accumulated` accumulates only the increment since the previous reading; it does not re-add the counter total each cycle.

## Complete reference

Formulas, units, and complete tables are in
[DerivedCalculator: technical reference](DERIVED_CALCULATOR.md). For the cross-cutting conceptual view, see [Derived magnitudes](Magnitudes-derivadas.md); for tests, [Tests and validation](Pruebas-y-validacion.md).
