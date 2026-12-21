---
tags:
  - sema
  - derivadas
---

# Magnitudes derivadas con DerivedCalculator

> **Tipo:** Guía de referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

`DerivedCalculator` es el único motor derivado activo de SEMA. El antiguo
`DerivedEngine` fue eliminado en 1.117.0.

## Contrato y flujo

El hook `base::CoreHooks::derivedConfigure` configura la calculadora y
`computeDerived` la invoca sobre el vector de mediciones. Las entradas crudas se conservan
y las nuevas magnitudes se agregan al mismo modelo canónico para histórico, reglas,
publicación y pronóstico.

```text
Measurements crudas
    → DerivedCalculator::compute(raw, out, units)
    → crudas + derivadas con Quality propagada
    → HistoryStore / RuleEngine / PublisherManager / ForecastEngine
```

## Familias

| Entradas | Salidas representativas |
|---|---|
| Temperatura + humedad | `dew_point`, `heat_index`, `vpd`, `absolute_humidity`, `humidex`, `thi` |
| Temperatura + viento | `wind_chill` |
| Presión + temperatura/altitud | `qnh`, `barometric_altitude` |
| Temperatura + humedad + presión | `mixing_ratio`, `enthalpy` |
| Temperatura + humedad + viento | `apparent_temperature` |
| UVA + UVB | `uvi` |
| PM2.5 | `aqi` |
| Lluvia | `rain_rate`, `rain_accumulated` |
| Veleta | `wind_direction` |

La conversión `convertUnit` cubre las magnitudes soportadas en modo métrico/imperial.
Las salidas heredan la peor calidad de sus entradas para no presentar como válida una
fórmula basada en datos defectuosos.

## Reglas al extender

1. Declarar la magnitud canónica y su unidad.
2. No emitir si faltan entradas o son no finitas.
3. Propagar `Quality`.
4. Añadir conversión y etiquetas web cuando corresponda.
5. Añadir un caso concreto al suite `test_derived_calculator`.
6. Documentar fórmula, rango y dependencias.

`rain_accumulated` acumula solo el incremento desde la lectura anterior; no vuelve a sumar
el total del contador en cada ciclo.

## Referencia completa

Las fórmulas, unidades y tablas completas están en
[DerivedCalculator: referencia técnica](DERIVED_CALCULATOR.md). Para la vista conceptual
transversal, ver [Magnitudes derivadas](Magnitudes-derivadas.md); para pruebas,
[Pruebas y validación](Pruebas-y-validacion.md).
