---
tags:
  - sema
  - sensores
---

# Sensores

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

SEMA declara sensores en `sensors[]`; `SemaSensorFactory` valida el modelo y
`SemaLocalSensorFactory` crea el driver. Hay **21 cadenas `model` únicas** en el catálogo
actual; ADC y PCNT aparecen con más de una descripción visual para instrumentos distintos.

## 1. Interfaces

| Interfaz | Modelos |
|---|---|
| I²C | BME280, BMP280, SHT40, SHT31, AHT20, AHT10, BH1750, VEML6075, SCD30, SGP30, CCS811, HDC1080, AS3935, ADS1115 |
| 1-Wire | DS18B20 |
| ADC interno | ADC, CO, SOLAR, S12SD |
| PCNT | PCNT (lluvia, viento u otro canal de pulsos compatible) |
| UART | PMS5003 |

Cada modelo tiene un flag `SEMA_USE_SENSOR_*`; la compilación y la spec deben habilitarlo.
PCNT se desactiva en C3 porque ese SoC no expone el periférico requerido.

## 2. Catálogo de modelos

| `model` | Magnitudes principales | Conexión/configuración |
|---|---|---|
| `BME280` | `temperature`, `humidity`, `pressure` | I²C, SDA/SCL; driver prueba 0x76/0x77 |
| `BMP280` | `temperature`, `pressure` | I²C |
| `SHT40` | `temperature`, `humidity` | I²C |
| `SHT31` | `temperature`, `humidity` | I²C |
| `AHT20` | `temperature`, `humidity` | I²C |
| `AHT10` | `temperature`, `humidity` | Alias que crea `Aht20Sensor` con modelo AHT10 |
| `BH1750` | `light` | I²C |
| `VEML6075` | `uva`, `uvb`, `uvi` | I²C |
| `SCD30` | `co2`, `temperature`, `humidity` | I²C |
| `SGP30` | `eco2`, `tvoc` | I²C |
| `CCS811` | `eco2`, `tvoc` | I²C; este driver consume `address` |
| `HDC1080` | `temperature`, `humidity` | I²C |
| `AS3935` | `lightning_distance` y datos del driver | I²C |
| `ADS1115` | Canal/unidad configurados | I²C; `pin` selecciona canal A0–A3 |
| `DS18B20` | `temperature` | `pin` y `rom` opcional |
| `PMS5003` | `pm1`, `pm25`, `pm10` | `rx`/`tx`, UART 9600 |
| `ADC` | Canal/unidad configurados | `pin`, `scale`, `offset`, `samples`, `filterConfig` |
| `CO` | `co` | ADC `pin`, escala/offset |
| `SOLAR` | `solar_radiation` | ADC `pin`, escala/offset |
| `S12SD` | `uvi` | ADC `pin`, escala/offset |
| `PCNT` | Canal/unidad configurados | `pin`, `scale`, `debounceUs` |

Las magnitudes exactas y nombres de canal devueltos por cada driver prevalecen sobre una
descripción comercial. No uses `UV_ANALOG`: el modelo actual para el sensor analógico UV
es `S12SD`.

## 3. `SensorSpec` relevante

| Campo | Uso |
|---|---|
| `id`, `model`, `enabled` | Identidad, selección y activación |
| `address` | Aplicado por drivers que lo soportan, como CCS811; no es universal |
| `rom` | Dirección 1-Wire opcional |
| `sda`, `scl` | Bus I²C del driver |
| `bus`, `uart`, `uartPort` | Expansores cuando el camino del driver los consume |
| `pin`, `rxPin`, `txPin` | GPIO/UART según modelo |
| `channel`, `unit` | Magnitud y unidad para modelos genéricos |
| `scale`, `offset` | Conversión básica de valores crudos |
| `debounceUs` | Filtro de rebote PCNT |
| `samples` | Promedio ADC |
| `filterConfig` | Configuración JSON de filtro soportada por el driver |

`enabled=false` en una spec impide su uso aunque el modelo esté compilado. La validación
ADC/PCNT usa `SEMA_USE_SENSOR_ADC` y `SEMA_USE_SENSOR_PCNT`, no `displayName`.

## 4. Grupos incompatibles

`validateSensorGroup()` detecta, entre otros:

- BME280 + BMP280.
- SHT31 + SHT40.
- AHT10 + AHT20.
- Direcciones I²C duplicadas en specs que declaran una dirección.

El catálogo puede compartir hardware del bus si las direcciones y el diseño lo permiten.
Una validación correcta no reemplaza la revisión eléctrica ni la prueba de cada sensor.

## 5. Catálogo por defecto y PCB

Si `sensors[]` está vacío, los hooks `registerDefaultSensors` agregan el catálogo inicial
del dominio. Los perfiles PCB pueden registrar sus sensores fijos desde `BoardProfile.hpp`.
`SEMA_PINS_FROM_FILE=1` limita la edición de recursos cubiertos por el perfil.

El catálogo web se obtiene de `SemaSensorFactory::getModelCatalog()` mediante
`sensorCatalogJson`, no de una segunda lista de modelos mantenida en Base.

## 6. Derivadas y pronóstico

Los drivers producen `Measurement`; después:

- `DerivedCalculator` agrega magnitudes calculadas y propaga `Quality`.
- `ForecastEngine` recibe muestras para nueve magnitudes.
- `HistoryStore`, reglas y publicadores consumen el mismo vector.

No declares una derivada como si fuera un modelo físico de `sensors[]`.

## 7. Añadir un modelo

1. Implementar `base::Sensor` y sus mediciones reales.
2. Añadir include y rama de creación en `SemaLocalSensorFactory`.
3. Declarar flag y entrada `SensorModelInfo`.
4. Implementar validación individual/grupal y address/pines.
5. Añadir etiquetas y unidades sin crear un segundo catálogo.
6. Añadir pruebas de aceptación/rechazo en `test_sensor_factory`.
7. Compilar y, si hay hardware, medir un valor conocido.

## Ver también

- [SENSOR_FACTORY](SENSOR_FACTORY.md) · [DERIVED](DERIVED.md) · [FORECAST](FORECAST.md)
- [Calibración](Calibracion.md) · [Hardware y conexiones](Hardware-y-Conexiones.md)
- [Pruebas y validación](Pruebas-y-validacion.md)
