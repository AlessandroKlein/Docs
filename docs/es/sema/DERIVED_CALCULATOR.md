# DerivedCalculator - Magnitudes Derivadas

> **Archivos**: `SEMA/include/core/derived/DerivedCalculator.hpp`, `SEMA/src/core/derived/DerivedCalculator.cpp`

## Propósito

Calcula magnitudes meteorológicas derivadas a partir de mediciones crudas, con propagación de calidad, conversión de unidades (métrico/imperial) y extensibilidad para nuevas fórmulas.

## Flujo

```
Sensores crudos → DerivedCalculator::compute() → Magnitudes derivadas + crudas → History/Publish/Rules/Forecast
```

## Magnitudes Derivadas

### Básicas (T + RH)

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `dew_point` | Punto de rocío (Magnus) | °C | T, RH |
| `heat_index` | Índice de calor (Rothfusz) | °C | T, RH |
| `vpd` | Déficit presión vapor | kPa | T, RH |
| `absolute_humidity` | Humedad absoluta | g/m³ | T, RH |
| `humidex` | Índice Humidex (Canadá) | °C | T, RH |
| `thi` | Temp-Humidity Index | índice | T, RH |

### T + Viento

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `wind_chill` | Sensación térmica (NWS) | °C | T, viento |

### P + T

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `qnh` | Presión nivel mar | hPa | P, T |
| `barometric_altitude` | Altitud barométrica | m | P |

### T + RH + P

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `mixing_ratio` | Ratio mezcla | g/kg | T, RH, P |
| `enthalpy` | Entalpía aire húmedo | kJ/kg | T, RH, P |

### T + RH + Viento

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `apparent_temperature` | Sensación Steadman | °C | T, RH, viento |

### UVI (VEML6075)

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `uvi` | Índice UV | índice | UVA, UVB |

### Calidad Aire

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `aqi` | Air Quality Index (EPA) | índice | PM2.5 |

### Lluvia

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `rain_rate` | Tasa lluvia | mm/h | rain |
| `rain_accumulated` | Lluvia acumulada | mm | rain |

### Viento

| Magnitud | Fórmula | Unidad | Requiere |
|----------|---------|--------|----------|
| `wind_direction` | Dirección veleta | ° | ADC veleta |

## Fórmulas Detalladas

### Punto de Rocío (Magnus)
```
Td = b × γ / (a - γ)
γ = a×T/(b+T) + ln(RH/100)
a = 17.27, b = 237.7
```

### Índice de Calor (Rothfusz)
```
HI = -42.379 + 2.04901523×Tf + 10.14333127×RH
     - 0.22475541×Tf×RH - 0.00683783×Tf² - 0.05481717×RH²
     + 0.00122874×Tf²×RH + 0.00085282×Tf×RH² - 0.00000199×Tf²×RH²
(Tf = T×9/5+32, resultado en °C)
```

### Sensación Térmica (NWS)
```
WC = 35.74 + 0.6215×Tf - 35.75×V^0.16 + 0.4275×Tf×V^0.16
(V en mph, Tf en °F, válido Tf≤50°F y V≥3mph)
```

### QNH (Presión Nivel Mar)
```
QNH = P × (1 + 0.0065×H/(T+273.15))^5.257
(H = altitud estación, T en °C)
```

### Humedad Absoluta
```
AH = 2167 × e / (T + 273.15)  [g/m³]
e = 0.6108 × exp(17.27×T/(T+237.3)) × RH/100  [kPa]
```

### Ratio de Mezcla
```
w = 0.622 × e / (P - e)  [kg/kg] → ×1000 = g/kg
e = 0.6108 × exp(17.27×T/(T+237.3)) × RH/100  [kPa]
P en hPa → /10 = kPa
```

### Entalpía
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

### Sensación Steadman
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

### Lluvia Acumulada (Fix v1.116.0)
```cpp
// ANTES (bug): rainTotal_ += rain  // Suma valor total contador
// DESPUÉS (fix): 
if (lastRainRaw_ > 0 && rain >= lastRainRaw_) {
  rainTotal_ += (rain - lastRainRaw_);  // Solo incremento
}
lastRainRaw_ = rain;
```

## Propagación de Quality

```cpp
Quality deriveQuality(raw, "temperature", "humidity", "pressure") {
  Quality q = Quality::Valid;
  for (m : raw) {
    if (m.measurement coincide && m.quality > q) q = m.quality;
  }
  return q;
}
```

**Regla**: La derivada hereda la **peor** calidad de sus entradas.

| Entradas | Calidad Derivada |
|----------|------------------|
| Todas Valid | Valid |
| Alguna Stale | Stale |
| Alguna Invalid | Invalid |
| Alguna Timeout | Timeout |
| ... | La peor |

## Conversión de Unidades (Métrico ↔ Imperial)

```cpp
float convertUnit(value, measurement, unit, imperial, outUnit)
```

| Magnitud | Métrico → Imperial | Fórmula |
|----------|-------------------|---------|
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
| `wind_direction` | ° → ° | sin conversión |
| `co2`, `eco2` | ppm → ppm | sin conversión |
| `pm25`, `pm10` | µg/m³ → µg/m³ | sin conversión |
| `tvoc` | ppb → ppb | sin conversión |
| `uva`, `uvb` | count → count | sin conversión |
| `uvi` | índice → índice | sin conversión |
| `lightning_distance` | km → mi | /1.60934 |
| `vpd`, `aqi` | sin conversión | sin conversión |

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

## Uso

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

## Extender con Nueva Magnitud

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

## Memoria

- Sin heap: usa `std::vector` reservado + `emit()` push_back
- Estado persistente: `rainTotal_`, `lastRainTs_`, `lastRainRaw_` (3 floats + 1 uint32)

## Test Unitarios

```cpp
// test/test_derived_calculator.cpp
void test_dew_point() { ... }           // T=25°C, RH=60% → ~16.7°C
void test_heat_index() { ... }           // T=30°C, RH=70% → ~33-34°C
void test_rain_accumulation() { ... }    // Incrementos correctos
void test_convert_unit_imperial() { ... } // Todas las conversiones
void test_quality_propagation() { ... }  // Stale propaga a derivadas
```