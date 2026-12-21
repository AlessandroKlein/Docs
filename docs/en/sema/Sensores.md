---
tags:
  - sema
  - sensors
---

# Sensors

> **Type:** Reference | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

SEMA declares sensors in `sensors[]`; `SemaSensorFactory` validates the model and `SemaLocalSensorFactory` creates the driver. There are **21 unique `model` strings** in the current catalog; ADC and PCNT appear with more than one visual description for different instruments.

## 1. Interfaces

| Interface | Models |
|-----------|--------|
| I²C | BME280, BMP280, SHT40, SHT31, AHT20, AHT10, BH1750, VEML6075, SCD30, SGP30, CCS811, HDC1080, AS3935, ADS1115 |
| 1-Wire | DS18B20 |
| Internal ADC | ADC, CO, SOLAR, S12SD |
| PCNT | PCNT (rain, wind, or other compatible pulse channel) |
| UART | PMS5003 |

Each model has a `SEMA_USE_SENSOR_*` flag; both compilation and spec must enable it. PCNT is disabled on C3 because that SoC does not expose the required peripheral.

## 2. Model Catalog

| `model` | Main Measures | Connection/Configuration |
|---------|---------------|--------------------------|
| `BME280` | `temperature`, `humidity`, `pressure` | I²C, SDA/SCL; driver probes 0x76/0x77 |
| `BMP280` | `temperature`, `pressure` | I²C |
| `SHT40` | `temperature`, `humidity` | I²C |
| `SHT31` | `temperature`, `humidity` | I²C |
| `AHT20` | `temperature`, `humidity` | I²C |
| `AHT10` | `temperature`, `humidity` | Alias creating `Aht20Sensor` with model AHT10 |
| `BH1750` | `light` | I²C |
| `VEML6075` | `uva`, `uvb`, `uvi` | I²C |
| `SCD30` | `co2`, `temperature`, `humidity` | I²C |
| `SGP30` | `eco2`, `tvoc` | I²C |
| `CCS811` | `eco2`, `tvoc` | I²C; this driver consumes `address` |
| `HDC1080` | `temperature`, `humidity` | I²C |
| `AS3935` | `lightning_distance` and driver data | I²C |
| `ADS1115` | Configurable channel/unit | I²C; `pin` selects channel A0–A3 |
| `DS18B20` | `temperature` | `pin` and optional `rom` |
| `PMS5003` | `pm1`, `pm25`, `pm10` | `rx`/`tx`, UART 9600 |
| `ADC` | Configurable channel/unit | `pin`, `scale`, `offset`, `samples`, `filterConfig` |
| `CO` | `co` | ADC `pin`, scale/offset |
| `SOLAR` | `solar_radiation` | ADC `pin`, scale/offset |
| `S12SD` | `uvi` | ADC `pin`, scale/offset |
| `PCNT` | Configurable channel/unit | `pin`, `scale`, `debounceUs` |

Exact measures and channel names returned by each driver prevail over a commercial description. Do not use `UV_ANALOG`: the current model for analog UV sensor is `S12SD`.

## 3. Relevant `SensorSpec`

| Field | Use |
|-------|-----|
| `id`, `model`, `enabled` | Identity, selection, and activation |
| `address` | Applied by drivers that support it, e.g. CCS811; not universal |
| `rom` | Optional 1-Wire address |
| `sda`, `scl` | I²C bus of the driver |
| `bus`, `uart`, `uartPort` | Expanders when driver consumes the path |
| `pin`, `rxPin`, `txPin` | GPIO/UART per model |
| `channel`, `unit` | Measure and unit for generic models |
| `scale`, `offset` | Basic raw value conversion |
| `debounceUs` | PCNT debounce filter |
| `samples` | ADC average |
| `filterConfig` | Driver-supported JSON filter config |

`enabled=false` in a spec prevents its use even if the model is compiled. ADC/PCNT validation uses `SEMA_USE_SENSOR_ADC` and `SEMA_USE_SENSOR_PCNT`, not `displayName`.

## 4. Incompatible Groups

`validateSensorGroup()` detects, among others:

- BME280 + BMP280.
- SHT31 + SHT40.
- AHT10 + AHT20.
- Duplicate I²C addresses in specs that declare an address.

The catalog may share bus hardware if addresses and design allow. A correct validation does not replace electrical review or testing each sensor.

## 5. Default Catalog and PCB

If `sensors[]` is empty, `registerDefaultSensors` hooks add the initial domain catalog. PCB profiles may register their fixed sensors from `BoardProfile.hpp`. `SEMA_PINS_FROM_FILE=1` limits editing of resources covered by the profile.

Web catalog comes from `SemaSensorFactory::getModelCatalog()` via `sensorCatalogJson`, not from a second model list maintained in Base.

## 6. Derived Measures and Forecast

Drivers produce `Measurement`; then:

- `DerivedCalculator` adds calculated measures and propagates `Quality`.
- `ForecastEngine` receives samples for nine measures.
- `HistoryStore`, rules, and publishers consume the same vector.

Do not declare a derived measure as if it were a physical model in `sensors[]`.

## 7. Adding a Model

1. Implement `base::Sensor` and its real measurements.
2. Add include and creation branch in `SemaLocalSensorFactory`.
3. Declare flag and `SensorModelInfo` entry.
4. Implement individual/group validation and address/pins.
5. Add labels and units without creating a second catalog.
6. Add acceptance/rejection tests in `test_sensor_factory`.
7. Compile and, if hardware exists, measure a known value.

## See Also

- [SENSOR_FACTORY](SENSOR_FACTORY.md) · [DERIVED](DERIVED.md) · [FORECAST](FORECAST.md)
- [Calibration](Calibracion.md) · [Hardware and Connections](Hardware-y-Conexiones.md)
- [Testing and Validation](Pruebas-y-validacion.md)