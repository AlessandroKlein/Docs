# DerivedCalculator - Derived Magnitudes

> **Files**: `SEMA/include/core/derived/DerivedCalculator.hpp`, `SEMA/src/core/derived/DerivedCalculator.cpp`

## Purpose

Calculates derived meteorological magnitudes from raw measurements, with quality propagation, unit conversion (metric/imperial), and extensibility for new formulas.

## Flow

```
Sensores crudos → DerivedCalculator::compute() → Magnitudes derivadas + crudas → History/Publish/Rules/Forecast
```

## Derived Magnitudes

### Basic (T + RH)

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `dew_point` | Dew point (Magnus) | °C | T, RH |
| `heat_index` | Heat index (Rothfusz) | °C | T, RH |
| `vpd` | Vapor pressure deficit | kPa | T, RH |
| `absolute_humidity` | Absolute humidity | g/m³ | T, RH |
| `humidex` | Humidex index (Canada) | °C | T, RH |
| `thi` | Temperature-Humidity Index | index | T, RH |

### T + Wind

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `wind_chill` | Wind chill (NWS) | °C | T, wind |

### P + T

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `qnh` | Sea-level pressure | hPa | P, T |
| `barometric_altitude` | Barometric altitude | m | P |

### T + RH + P

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `mixing_ratio` | Mixing ratio | g/kg | T, RH, P |
| `enthalpy` | Moist air enthalpy | kJ/kg | T, RH, P |

### T + RH + Wind

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `apparent_temperature` | Steadman apparent temperature | °C | T, RH, wind |

### UVI (VEML6075)

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `uvi` | UV Index | index | UVA, UVB |

### Air Quality

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `aqi` | Air Quality Index (EPA) | index | PM2.5 |

### Rain

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `rain_rate` | Rain rate | mm/h | rain |
| `rain_accumulated` | Accumulated rain | mm | rain |

### Wind

| Magnitude | Formula | Unit | Requires |
|-----------|---------|------|----------|
| `wind_direction` | Wind vane direction | ° | wind vane ADC |

## Detailed Formulas

### Dew Point (Magnus)
```
Td = b × γ / (a - γ)
γ = a×T/(b+T) + ln(RH/100)
a = 17.27, b = 237.7
```

### Heat Index (Rothfusz)
```
HI = -42.379 + 2.04901523×Tf + 10.14333127×RH
     - 0.22475541×Tf×RH - 0.00683783×Tf² - 0.05481717×RH²
     + 0.00122874×Tf²×RH + 0.00085282×Tf×RH² - 0.00000199×Tf²×RH²
(Tf = T×9/5+32, resultado en °C)
```

### Wind Chill (NWS)
```
WC = 35.74 + 0.6215×Tf - 35.75×V^0.16 + 0.4275×Tf×V^0.16
(V en mph, Tf en °F, válido Tf≤50°F y V≥3mph)
```

### QNH (Sea-Level Pressure)
```
QNH = P × (1 + 0.0065×H/(T+273.15))^5.257
(H = altitud estación, T en °C)
```

### Absolute Humidity
```
AH = 2167 × e / (T + 273.15)  [g/m³]
e = 0.6108 × exp(17.27×T/(T+237.3)) × RH/100  [kPa]
```

### Mixing Ratio
```
w = 0.622 × e / (P - e)  [kg/kg] → ×1000 = g/kg
e = 0.6108 × exp(17.27×T/(T+237.3)) × RH/100  [kPa]
P en hPa → /10 = kPa
```

### Enthalpy
```
h = 1.006×T + w×(2501 + 1.86×T)  [kJ/kg]
w = ratio mezcla en kg/kg
```

### Humidex
```
H = T + 0.5555 × (e×10 - 10)  [°C]
e en kPa → ×10 = hPa
```

### THI
```
THI = 0.8×T + RH/100×(T - 14.4) + 46.4
```

### Steadman Apparent Temperature
```
AT = T + 0.33×e×10 - 0.7×V - 4.0  [°C]
e en kPa, V en m/s
```

### UVI (VEML6075)
```
UVI = (UVA×0.001461 + UVB×0.002591) / 2
(UVA, UVB en cuentas compensadas del sensor)
```

### AQI (PM2.5)
```
Breakpoints EPA: 0-12→0-50, 12.1-35.4→51-100, 35.5-55.4→101-150,
55.5-150.4→151-200, 150.5-250.4→201-300, 250.5-350.4→301-400, 350.5-500.4→401-500
```

### Accumulated Rain (Fix v1.116.0)
```cpp
// ANTES (bug): rainTotal_ += rain  // Suma valor total contador
// DESPUÉS (fix): 
if (lastRainRaw_ > 0 && rain >= lastRainRaw_) {
  rainTotal_ += (rain - lastRainRaw_);  // Solo incremento
}
lastRainRaw_ = rain;
```

## Quality Propagation

```cpp
Quality deriveQuality(raw, "temperature", "humidity", "pressure") {
  Quality q = Quality::Valid;
  for (m : raw) {
    if (m.measurement coincide && m.quality > q) q = m.quality;
  }
  return q;
}
```

**Rule**: The derived magnitude inherits the **worst** quality of its inputs.

| Inputs | Derived Quality |
|--------|-----------------|
| All Valid | Valid |
| Any Stale | Stale |
| Any Invalid | Invalid |
| Any Timeout | Timeout |
| ... | The worst |

## Unit Conversion (Metric ↔ Imperial)

```cpp
float convertUnit(value, measurement, unit, imperial, outUnit)
```

| Magnitude | Metric → Imperial | Formula |
|-----------|-------------------|---------|
| `temperature`, `dew_point`, `heat_index`, `wind_chill`, `apparent_temperature`, `humidex`, `thi` | °C → °F | ×9/5 + 32 |
| `pressure`, `qnh` | hPa → inHg | /33.8639 |
| `wind_speed`, `wind_gust` | m/s → mph | ×2.23694 |
| `rain`, `precipitation`, `rain_accumulated` | mm → in | /25.4 |
| `rain_rate` | mm/h → in/h | /25.4 |
| `barometric_altitude` | m → ft | ×3.28084 |
| `light` | lux → fc | /10.764 |
| `solar_radiation` | W/m² → BTU/ft²/h | ×0.316998 |
| `absolute_humidity` | g/m³ → gr/ft³ | ×0.436996 |
| `mixing_ratio` | g/kg → gr/lb | ×7.0 |
| `enthalpy` | kJ/kg → BTU/lb | ×0.429923 |
| `wind_direction` | ° → ° | no conversion |
| `co2`, `eco2` | ppm → ppm | no conversion |
| `pm25`, `pm10` | µg/m³ → µg/m³ | no conversion |
| `tvoc` | ppb → ppb | no conversion |
| `uva`, `uvb` | count → count | no conversion |
| `uvi` | index → index | no conversion |
| `lightning_distance` | km → mi | /1.60934 |
| `vpd`, `aqi` | no conversion | no conversion |

## API

```cpp
class DerivedCalculator {
public:
  void configure(const SystemConfig& sys);  // Altitud, config veleta
  
  void compute(const vector<Measurement>& raw,
               vector<Measurement>& out,
               const String& units);  // "metric" o "imperial"
  
  static float convertUnit(float value, const String& measurement,
                           const String& unit, bool imperial,
                           String& outUnit);
  
  static float windVaneRawAngle(uint16_t adc, const SystemConfig& sys);
  static float windDirection(uint16_t adc, const SystemConfig& sys);
};
```

## Usage

```cpp
DerivedCalculator calc;
calc.configure(sys);  // sys.weather.altitude, sys.weather.windResistors[], etc.

vector<Measurement> raw = sensors.readAll();
vector<Measurement> out;
calc.compute(raw, out, "metric");  // o "imperial"

// out contiene crudas + derivadas
for (auto& m : out) {
  if (m.measurement == "dew_point") { ... }
}
```

## Extend with New Magnitude

```cpp
// 1. Añadir fórmula helper en namespace anónimo
float nuevaMagnitud(float t, float rh, float p) { ... }

// 2. En compute():
if (!isnan(t) && !isnan(rh) && !isnan(p)) {
  Quality q = deriveQuality(raw, "temperature", "humidity", "pressure");
  emit(out, "nueva_magnitud", 
       convertUnit(nuevaMagnitud(t, rh, p), "nueva_magnitud", "unidad", imperial, u),
       u.c_str(), q);
}

// 3. Añadir en convertUnit() si necesita conversión imperial
// 4. Añadir en measurementLabelsJson() (SemaGlue.cpp)
```

## Memory

- No heap: uses reserved `std::vector` + `emit()` push_back
- Persistent state: `rainTotal_`, `lastRainTs_`, `lastRainRaw_` (3 floats + 1 uint32)

## Unit Tests

```cpp
// test/test_derived_calculator.cpp
void test_dew_point() { ... }           // T=25°C, RH=60% → ~16.7°C
void test_heat_index() { ... }           // T=30°C, RH=70% → ~33-34°C
void test_rain_accumulation() { ... }    // Incrementos correctos
void test_convert_unit_imperial() { ... } // Todas las conversiones
void test_quality_propagation() { ... }  // Stale propaga a derivadas
```
