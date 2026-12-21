---
tags:
  - sema
  - forecast
---

# Forecasting with ForecastEngine

> **Type:** Reference Guide | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

`ForecastEngine` is the active implementation of `base::IForecast`. The legacy `Forecast` class was removed in 1.117.0.

## Integration

Each measurement passes through the hook `forecastAddSample(measurement, timestamp, value)`. The hook `getForecast` exposes the instance to Base and `forecastJson` generates the web response. The job `periodicHourly` invokes the domain's hourly persistence.

```text
Measurement → CoreHooks.forecastAddSample → ForecastEngine
                                             ├─ predict(measurement, horizon, ...)
                                             ├─ forecastJson
                                             └─ saveState/loadState (NVS)
```

## Variables and Approach

| Variable | Approach |
|---|---|
| `temperature`, `humidity`, `pressure` | Trend, diurnal component and residual per model |
| `wind_speed` | Persistence, diurnal variation and distribution model |
| `wind_direction` | Circular mean and persistence |
| `rain` | Recent rate and temporal decay |
| `co2` | Slow trend and diurnal component |
| `pm25`, `pm10` | Persistence and trend/diurnal component |

The prediction includes value and confidence. It is not an external weather service nor a guarantee: it depends on quantity, temporal coverage, and quality of local samples.

## Interface API

```cpp
void addSample(const char* measurement, uint32_t ts, float value);
bool predict(const char* measurement, uint32_t horizonHours,
             float& value, float& confidence);
void reset();
uint8_t sampleCount(const char* measurement) const;
bool saveState();
bool loadState();
```

The documented working horizon is 1 to 24 hours. Before interpreting an output, verify that `predict()` returns `true` and check `confidence`.

## Extension and Tests

- Maintain canonical variable names.
- Use real timestamps for trends and diurnal components.
- Limit outputs to reasonable physical ranges without hiding invalid data.
- Preserve persisted state compatibility or reset it explicitly.
- Add cases to `test/test_forecast/test_main.cpp` and compile the suite; execution on
board is reported separately.

## Complete Reference

Algorithms, buffers, confidence and persistence are detailed in [ForecastEngine: Technical Reference](FORECAST_ENGINE.md). Hook integration is in [Code Reference](Referencia-de-codigo.md) and tests in [Testing and Validation](Pruebas-y-validacion.md).
