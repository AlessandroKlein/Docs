---
tags:
  - sema
  - derivadas
---

# Magnitudes derivadas

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

Las fórmulas activas viven en `src/core/derived/DerivedCalculator.cpp`. No existe un
segundo motor `DerivedEngine` en 1.117.0.

## 1. Evaluación

`DerivedCalculator::compute(raw, out, units)` recibe mediciones crudas y agrega derivadas
cuando sus entradas están disponibles y son válidas. La salida conserva el modelo
`Measurement` para que almacenamiento, reglas, publicadores y web usen el mismo contrato.

- No se vuelve a calibrar una derivada como si fuera un driver independiente.
- La calidad se propaga desde las entradas; una entrada inválida no se convierte en una
  estimación `VALID` sin contexto.
- La conversión métrico/imperial usa `convertUnit` y nombres canónicos.
- Las fórmulas sin entradas suficientes se omiten.

## 2. Temperatura y humedad

### Punto de rocío

Forma de Magnus: con temperatura `T` y humedad relativa `RH`, se calcula
`γ = ln(RH/100) + aT/(b+T)` y `Td = bγ/(a-γ)`. Las constantes exactas son las del código
activo. Salida: `dew_point`, °C.

### Índice de calor y sensaciones

| Magnitud | Entradas | Significado |
|---|---|---|
| `heat_index` | T + RH | Índice de calor de Rothfusz |
| `humidex` | T + RH | Humidex canadiense |
| `thi` | T + RH | Índice temperatura-humedad |
| `apparent_temperature` | T + RH + viento | Sensación de Steadman |
| `wind_chill` | T + viento | Sensación por frío y viento |

Las fórmulas tienen dominios físicos; no se deben extrapolar fuera de ellos sin revisar la
implementación.

### Humedad del aire

| Magnitud | Unidad | Entradas |
|---|---|---|
| `vpd` | kPa | T + RH |
| `absolute_humidity` | g/m³ | T + RH |
| `mixing_ratio` | g/kg | T + RH + presión |
| `enthalpy` | kJ/kg | T + RH + presión |

## 3. Presión y altitud

| Magnitud | Unidad | Descripción |
|---|---|---|
| `qnh` | hPa | Presión reducida al nivel del mar usando presión, temperatura y altitud configurada |
| `barometric_altitude` | m | Altitud estimada a partir de presión |

La altitud de estación se configura en los datos de dominio de `SystemConfig`; no se
“descubre” desde un sensor de temperatura.

## 4. Radiación y aire

| Magnitud | Entrada | Salida |
|---|---|---|
| `uvi` | UVA + UVB del VEML6075 | Índice ultravioleta |
| `aqi` | PM2.5 | Índice AQI con tramos EPA implementados |

La calidad de entrada importa: una lectura UV o PM inválida no debe producir una salida
confiable.

## 5. Lluvia

| Magnitud | Unidad | Comportamiento |
|---|---|---|
| `rain_rate` | mm/h | Tasa calculada a partir de muestras y tiempo |
| `rain_accumulated` | mm | Suma incrementos entre lecturas |

El acumulador no vuelve a sumar el total del contador en cada ciclo. Su estado en RAM se
reinicia si no hay persistencia específica.

## 6. Viento

`wind_direction` se obtiene de la veleta y su red de resistencias/calibración. El offset
norte se normaliza en grados. `wind_speed` es una entrada para otras derivadas; su medición
PCNT no es una derivada.

## 7. Unidades y publicación

`convertUnit` cubre, entre otras, temperatura, presión, viento, lluvia, luz, radiación,
humedad absoluta, mixing ratio, entalpía, distancia de rayos y partículas. La unidad de la
respuesta cambia junto con el valor; no se convierte solo la etiqueta.

## 8. Extender

1. Identificar entradas canónicas y calidad requerida.
2. Implementar la fórmula en `DerivedCalculator`.
3. Emitir con unidad y calidad coherentes.
4. Agregar conversión y etiqueta JSON si se expone en web.
5. Añadir valores conocidos y casos límite al suite.
6. Actualizar [DERIVED](DERIVED.md) y la
   [referencia técnica completa](DERIVED_CALCULATOR.md).

## Ver también

- [DERIVED](DERIVED.md) · [DerivedCalculator técnico](DERIVED_CALCULATOR.md)
- [Calibración](Calibracion.md) · [Sensores](Sensores.md)
- [Pruebas y validación](Pruebas-y-validacion.md)
