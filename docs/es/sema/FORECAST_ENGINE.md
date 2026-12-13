# ForecastEngine - Motor de Pronóstico Avanzado

> **Archivos**: `ESP32-Base/include/core/prediction/IForecast.hpp`, `SEMA/include/core/prediction/ForecastEngine.hpp/.cpp`

## Propósito

Motor de pronóstico a corto plazo (1-24h) para 9 magnitudes meteorológicas, con algoritmos específicos por magnitud, persistencia NVS opcional y confianza bayesiana.

## Arquitectura

### Interfaz Genérica (ESP32-Base)

```cpp
// base/core/prediction/IForecast.hpp

enum class ForecastMeasurement : uint8_t {
  Temperature = 0, Humidity, Pressure, WindSpeed, WindDirection,
  Rain, CO2, PM25, PM10, Count
};

class IForecast {
public:
  virtual void addSample(const char* measurement, uint32_t ts, float value) = 0;
  virtual bool predict(const char* measurement, uint32_t horizonHours,
                       float& value, float& confidence) = 0;
  virtual void reset() = 0;
  virtual uint8_t sampleCount(const char* measurement) const = 0;
  virtual bool saveState() { return false; }
  virtual bool loadState() { return false; }
};
```

### Implementación SEMA (ForecastEngine)

```cpp
// SEMA/include/core/prediction/ForecastEngine.hpp
class ForecastEngine : public base::IForecast {
  // 9 magnitudes, 64 muestras cada una, 24 bins diurnos
  // Ring buffer + media diurna + varianza residual
};
```

## Magnitudes Soportadas

| Magnitud | Unidad | Algoritmo |
|----------|--------|-----------|
| `temperature` | °C | Tendencia lineal + ciclo diurno (24h) + AR(1) residual |
| `humidity` | % | Tendencia lineal + ciclo diurno (24h) + AR(1) residual |
| `pressure` | hPa | Tendencia + ciclo diurno fuerte (24h) |
| `wind_speed` | m/s | Persistencia + ciclo diurno (12h) + factor Weibull |
| `wind_direction` | ° | Media circular + persistencia |
| `rain` | mm | Tasa reciente + decaimiento estacional (6h) |
| `co2` | ppm | Tendencia lenta + ciclo diurno |
| `pm25` / `pm10` | µg/m³ | Persistencia + ciclo diurno + tendencia lenta |

## Algoritmos por Magnitud

### Temperatura / Humedad / Presión
```
Modelo: Valor = Último + Pendiente × Horizonte + Desplazamiento_Diurno × 0.7-0.8

1. Regresión lineal (mínimos cuadrados) sobre serie temporal real (timestamps)
2. Ciclo diurno: 24 bins (suma/cuenta por hora UTC)
3. Blend: Tendencia (peso 1.0) + Diurno (peso 0.7-0.8 según magnitud)
4. Clamp a rangos físicos: -50..60°C, 0..100%, 800..1100 hPa
```

### Velocidad Viento
```
Modelo: Persistencia + Diurno (12h) × 0.5
- Factor Weibull para ráfagas implícito en varianza
- Clamp: ≥ 0 m/s
```

### Dirección Viento
```
Modelo: Media circular (últimas 24 muestras) para horizonte ≤3h
        Persistencia (último valor) para horizonte >3h
- Cálculo: atan2(Σsin, Σcos) → grados 0-360
```

### Lluvia
```
Modelo: Proceso Poisson + decaimiento estacional
  Tasa reciente = Σ lluvia última 6h / muestras
  Predicción = Tasa × τ × (1 - exp(-H/τ))  con τ = 6h (vs 3h anterior)
- No asume lluvia constante 24h
- Clamp: 0..100 mm
```

### CO2 / PM2.5 / PM10
```
Modelo: Tendencia lenta + Ciclo diurno + Persistencia
- CO2: 300..5000 ppm
- PM: ≥ 0 µg/m³
```

## Confianza Bayesiana

```cpp
confidence = 1 / (1 + varianza_residual × 0.1)  // Base
           × exp(-0.15 × horizonte_horas)        // Decaimiento horizonte
           × min(1, muestras / 32)               // Boost por N muestras
```

- **Varianza residual**: Algoritmo de Welford online (actualización incremental)
- **Mínimo muestras**: 6 para poder predecir
- **Rango**: 0.0 - 1.0

## Persistencia NVS

```cpp
// Guardado automático cada hora (hook periodicHourly)
bool ForecastEngine::saveState() {
  // Namespace "forecast" en NVS
  // Para cada magnitud:
  //   - count, timestamps[], values[] (bitwise copy float→uint32)
  //   - diurnal_sum[24], diurnal_count[24]
  //   - residual_variance, n_residuals
}

bool ForecastEngine::loadState() {
  // Carga al arranque en domainInit()
  // Reconstruye ring buffer y estadísticas
}
```

## API REST

### POST /api/v1/forecast
```json
{
  "predictions": [
    {
      "measurement": "temperature",
      "horizons": [
        {"hours": 3, "available": true, "value": 24.5, "confidence": 0.82},
        {"hours": 6, "available": true, "value": 25.1, "confidence": 0.75},
        {"hours": 12, "available": true, "value": 26.0, "confidence": 0.65},
        {"hours": 24, "available": true, "value": 24.8, "confidence": 0.52}
      ]
    },
    ... (9 magnitudes)
  ]
}
```

### Integración Automática

```cpp
// SemaCore::setup() → scheduler hourly task
scheduler_.add("domain.periodicHourly", 3600000, [this]() {
  if (coreHooks().periodicHourly) coreHooks().periodicHourly();
});

// SemaGlue.cpp
void periodicHourly() { g_forecastEngine.saveState(); }
void domainInit() { g_forecastEngine.loadState(); }

// Muestreo automático cada lectura de sensores
for (const Measurement& m : sensors_.measurements()) {
  if (coreHooks().forecastAddSample) {
    coreHooks().forecastAddSample(m.measurement.c_str(), m.timestamp, m.value);
  }
}
```

## Uso en Código

```cpp
// Obtener instancia
base::IForecast* fc = base::coreHooks().getForecast();

// Predecir temperatura a 3h
float value, confidence;
if (fc->predict("temperature", 3, value, confidence)) {
  // value = 24.5°C, confidence = 0.82
}

// Diagnóstico
uint8_t n = fc->sampleCount("temperature");  // muestras buffereadas
```

## Configuración

```cpp
// Habilitar/deshabilitar
fc->setEnabled(false);

// Mínimo muestras (default 6)
static constexpr uint8_t kMinSamples = 6;

// Horizonte (default 1..24h)
static constexpr uint32_t kMinHorizon = 1;
static constexpr uint32_t kMaxHorizon = 24;
```

## Memoria

| Componente | Tamaño |
|------------|--------|
| Ring buffers (9 × 64 × 8 bytes) | 4.6 KB |
| Diurno (9 × 24 × 8 bytes) | 1.7 KB |
| Estadísticas residuales | ~0.5 KB |
| **Total** | **~7 KB** |

## Extender Magnitudes

```cpp
// 1. Añadir a enum en IForecast.hpp
enum class ForecastMeasurement : uint8_t {
  ...
  SolarRadiation,  // Nuevo
  Count
};

// 2. Implementar en ForecastEngine::predict()
// 3. Añadir caso en predict() switch
// 4. Añadir modelo específico predictSolarRadiation()
```

## Validación

```cpp
// Test unitario (test/test_forecast.cpp)
void test_forecast_temperature() {
  ForecastEngine fc;
  for (int i = 0; i < 24; ++i) {
    fc.addSample("temperature", base + i * 3600, 20.0f + i);  // +1°C/h
  }
  float v, c;
  bool ok = fc.predict("temperature", 3, v, c);
  assert(ok && v > 44.0 && v < 48.0 && c > 0.5);
}
```