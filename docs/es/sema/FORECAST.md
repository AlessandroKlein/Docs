---
tags:
  - sema
  - pronostico
---

# Pronóstico con ForecastEngine

> **Tipo:** Guía de referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

`ForecastEngine` es la implementación activa de `base::IForecast`. La clase `Forecast`
legacy fue eliminada en 1.117.0.

## Integración

Cada medición recorre el hook `forecastAddSample(measurement, timestamp, value)`. El hook
`getForecast` expone la instancia a Base y `forecastJson` genera la respuesta web. El
trabajo `periodicHourly` invoca la persistencia horaria del dominio.

```text
Measurement → CoreHooks.forecastAddSample → ForecastEngine
                                             ├─ predict(measurement, horizon, ...)
                                             ├─ forecastJson
                                             └─ saveState/loadState (NVS)
```

## Magnitudes y enfoque

| Magnitud | Enfoque |
|---|---|
| `temperature`, `humidity`, `pressure` | Tendencia, componente diurna y residual según modelo |
| `wind_speed` | Persistencia, variación diurna y modelo de distribución |
| `wind_direction` | Media circular y persistencia |
| `rain` | Tasa reciente y decaimiento temporal |
| `co2` | Tendencia lenta y componente diurna |
| `pm25`, `pm10` | Persistencia y tendencia/componente diurna |

La predicción incluye valor y confianza. No es un servicio meteorológico externo ni una
garantía: depende de cantidad, cobertura temporal y calidad de las muestras locales.

## API de la interfaz

```cpp
void addSample(const char* measurement, uint32_t ts, float value);
bool predict(const char* measurement, uint32_t horizonHours,
             float& value, float& confidence);
void reset();
uint8_t sampleCount(const char* measurement) const;
bool saveState();
bool loadState();
```

El horizonte de trabajo documentado es de 1 a 24 horas. Antes de interpretar una salida,
comprobar que `predict()` devuelva `true` y revisar `confidence`.

## Extensión y pruebas

- Mantener los nombres canónicos de magnitudes.
- Usar timestamps reales para tendencias y componentes diurnas.
- Limitar salidas a rangos físicos razonables sin ocultar datos inválidos.
- Conservar compatibilidad de estado persistido o reiniciarlo explícitamente.
- Añadir casos a `test/test_forecast/test_main.cpp` y compilar el suite; la ejecución en
  placa se reporta aparte.

## Referencia completa

Algoritmos, buffers, confianza y persistencia se detallan en
[ForecastEngine: referencia técnica](FORECAST_ENGINE.md). La integración de hooks está en
[Referencia de código](Referencia-de-codigo.md) y los tests, en
[Pruebas y validación](Pruebas-y-validacion.md).
