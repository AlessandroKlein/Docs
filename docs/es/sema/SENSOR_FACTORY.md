# SensorFactory Universal (ESP32-Base)

> **Archivos**: `ESP32-Base/include/core/sensors/SensorFactory.hpp`, `SEMA/include/core/sensors/SemaSensorFactory.hpp/.cpp`

## Propósito

Patrón factory universal para que proyectos dominio (SEMA, Invernadero, etc.) registren sus sensores con:

1. **Catálogo dinámico** para web UI
2. **Validación de specs** individuales (compile-time + runtime)
3. **Validación de grupos** mutuamente excluyentes
4. **Extensibilidad** sin modificar ESP32-Base

## Arquitectura

### En ESP32-Base (Genérico)

```cpp
// base/core/sensors/SensorFactory.hpp

struct SensorModelInfo {
  const char* model;            // "BME280"
  const char* displayName;      // "BME280"
  const char* interface;        // "i2c", "spi", "uart", "1w", "ana", "pulse"
  const char* description;      // Para UI
  bool multiChannel;            // true si múltiples en mismo bus (ej. DS18B20)
  uint8_t defaultI2CAddr;       // 0 si no aplica
  bool configurableAddr;        // true si dirección I2C configurable
  const char* measures;         // CSV: "temperature,humidity,pressure"
};

// Interfaz que debe implementar el dominio
class IDomainSensorFactory {
public:
  virtual ~IDomainSensorFactory() = default;
  virtual Sensor* create(const SensorSpec& spec) = 0;
  virtual const SensorModelInfo* getModelCatalog(uint8_t& count) const = 0;
  virtual bool validateSpec(const SensorSpec& spec, String* errorOut) const = 0;
  virtual bool validateSensorGroup(const std::vector<SensorSpec>& specs, String* errorOut) const = 0;
};

// Template base
template <typename DomainFactory>
class SensorFactoryBase {
  static Sensor* create(const SensorSpec& spec) { return DomainFactory::instance().create(spec); }
  // ...
};
```

### En SEMA (Dominio)

```cpp
// include/core/sensors/SemaSensorFactory.hpp
class SemaSensorFactory : public base::IDomainSensorFactory {
public:
  static SemaSensorFactory& instance();
  
  Sensor* create(const base::SensorSpec& spec) override;
  const base::SensorModelInfo* getModelCatalog(uint8_t& count) const override;
  bool validateSpec(const base::SensorSpec& spec, String* errorOut) const override;
  bool validateSensorGroup(const std::vector<base::SensorSpec>& specs, String* errorOut) const override;
};
```

## Catálogo de Modelos (SEMA)

| Modelo | Interfaz | Descripción | Multi | Dir I²C | Configurable | Magnitudes |
|--------|----------|-------------|-------|---------|--------------|------------|
| BME280 | i2c | Temp, hum, presión (0x76/0x77) | No | 0x76 | Sí | temperature,humidity,pressure |
| BMP280 | i2c | Presión, temp (0x76) | No | 0x76 | No | temperature,pressure |
| SHT40 | i2c | Temp, hum alta precisión (0x44/0x45) | No | 0x44 | Sí | temperature,humidity |
| SHT31 | i2c | Temp, hum (0x44) | No | 0x44 | No | temperature,humidity |
| AHT20 | i2c | Temp, hum (0x38) | No | 0x38 | No | temperature,humidity |
| AHT10 | i2c | Temp, hum económica (0x38) | No | 0x38 | No | temperature,humidity |
| BH1750 | i2c | Luz lux (0x23) | No | 0x23 | No | light |
| VEML6075 | i2c | UVI, UVA, UVB (0x10) | No | 0x10 | No | uva,uvb,uvi |
| SCD30 | i2c | CO₂, temp, hum (0x61) | No | 0x61 | No | co2,temperature,humidity |
| SGP30 | i2c | eCO₂, TVOC (0x58) | No | 0x58 | No | eco2,tvoc |
| CCS811 | i2c | eCO₂, TVOC (0x5A/0x5B) | No | 0x5A | Sí | eco2,tvoc |
| HDC1080 | i2c | Temp, hum (0x40) | No | 0x40 | No | temperature,humidity |
| AS3935 | i2c | Detector rayos (0x03) | No | 0x03 | No | lightning_distance,lightning_energy |
| ADS1115 | i2c | ADC 16-bit 4ch (0x48-0x4B) | Sí | 0x48 | Sí | voltage (x4) |
| DS18B20 | 1w | Temp 1-Wire (múltiples) | Sí | 0 | No | temperature |
| PMS5003 | uart | PM1/2.5/10 (UART 9600) | No | 0 | No | pm1,pm25,pm10 |
| Veleta | ana | Dirección viento (resistencias) | No | 0 | No | wind_direction |
| Batería | ana | Tensión batería | No | 0 | No | voltage |
| Anemómetro | pulse | Velocidad viento (pulsos) | No | 0 | No | wind_speed |
| Pluviómetro | pulse | Lluvia (pulsos, mm/pulso) | No | 0 | No | rain |

## Validación de Spec Individual

```cpp
bool SemaSensorFactory::validateSpec(const SensorSpec& spec, String* errorOut) const {
  // 1. Modelo existe en catálogo
  // 2. Dirección I²C válida (si aplica)
  // 3. Feature flag habilitado (SEMA_USE_SENSOR_XXX=1)
  
  if (!enabled) {
    *errorOut = "Sensor " + spec.model + " deshabilitado por build flag";
    return false;
  }
  return true;
}
```

## Validación de Grupos Mutuamente Excluyentes

```cpp
bool SemaSensorFactory::validateSensorGroup(const vector<SensorSpec>& specs, String* errorOut) const {
  bool hasSHT31 = false, hasSHT40 = false;
  bool hasBME280 = false, hasBMP280 = false;
  bool hasAHT10 = false, hasAHT20 = false;
  
  for (const auto& s : specs) {
    if (!s.enabled) continue;
    if (s.model == "SHT31") hasSHT31 = true;
    else if (s.model == "SHT40") hasSHT40 = true;
    else if (s.model == "BME280") hasBME280 = true;
    else if (s.model == "BMP280") hasBMP280 = true;
    else if (s.model == "AHT10") hasAHT10 = true;
    else if (s.model == "AHT20") hasAHT20 = true;
  }
  
  if (hasSHT31 && hasSHT40) {
    *errorOut = "Conflicto: SHT31 y SHT40 son mutuamente excluyentes (misma dirección I²C 0x44). Elija uno.";
    return false;
  }
  if (hasBME280 && hasBMP280) {
    *errorOut = "Conflicto: BME280 y BMP280 comparten dirección I²C (0x76/0x77). Elija uno (BME280 incluye humedad).";
    return false;
  }
  if (hasAHT10 && hasAHT20) {
    *errorOut = "Conflicto: AHT10 y AHT20 son el mismo sensor (dirección 0x38). Elija uno (AHT20 es más preciso).";
    return false;
  }
  
  // Validar colisiones I²C en configuración completa
  for (size_t i = 0; i < specs.size(); ++i) {
    if (!specs[i].enabled || specs[i].address == 0) continue;
    for (size_t j = i + 1; j < specs.size(); ++j) {
      if (!specs[j].enabled || specs[j].address == 0) continue;
      if (specs[i].address == specs[j].address) {
        *errorOut = "Conflicto I²C: " + specs[i].model + " y " + specs[j].model + 
                    " usan la misma dirección 0x" + String(specs[i].address, HEX);
        return false;
      }
    }
  }
  return true;
}
```

## Integración en SEMA

```cpp
// src/core/SemaGlue.cpp

void registerDomainHooks() {
  base::CoreHooks& h = base::coreHooks();
  
  // Factory de sensores
  h.createSensor = [](const SensorSpec& spec) -> Sensor* {
    return sema::SemaSensorFactory::instance().create(spec);
  };
  
  // Catálogo web dinámico
  h.sensorCatalogJson = []() -> String {
    uint8_t count = 0;
    const auto* catalog = sema::SemaSensorFactory::instance().getModelCatalog(count);
    
    String result = "[";
    for (uint8_t i = 0; i < count; ++i) {
      const auto& m = catalog[i];
      if (i > 0) result += ",";
      result += "{m:'" + String(m.model) + "',name:'" + String(m.displayName) + 
                "',i:'" + String(m.interface) + "',d:'" + String(m.description) + "'";
      if (m.multiChannel) result += ",multi:true";
      if (m.defaultI2CAddr != 0) result += ",addr:'0x" + String(m.defaultI2CAddr, HEX) + "'";
      if (m.configurableAddr) result += ",configAddr:true";
      if (m.measures && strlen(m.measures) > 0) result += ",meas:'" + String(m.measures) + "'";
      result += "}";
    }
    result += "]";
    return result;
  };
}
```

## Extender para Otro Proyecto (ej. Invernadero)

```cpp
// InvernaderoSensorFactory.hpp
class InvernaderoSensorFactory : public base::IDomainSensorFactory {
public:
  static InvernaderoSensorFactory& instance();
  
  Sensor* create(const base::SensorSpec& spec) override;
  const base::SensorModelInfo* getModelCatalog(uint8_t& count) const override;
  bool validateSpec(const base::SensorSpec& spec, String* errorOut) const override;
  bool validateSensorGroup(const std::vector<base::SensorSpec>& specs, String* errorOut) const override;
};

// InvernaderoSensorFactory.cpp
const base::SensorModelInfo InvernaderoSensorFactory::kModelCatalog[] = {
  {"SHT31", "SHT31", "i2c", "Temp/Hum invernadero (0x44)", false, 0x44, false, "temperature,humidity"},
  {"DS18B20", "DS18B20", "1w", "Temp suelo (1-Wire)", true, 0, false, "temperature"},
  {"ADS1115", "ADS1115", "i2c", "ADC 4ch para pH/EC (0x48)", true, 0x48, true, "voltage,voltage,voltage,voltage"},
  // ... solo sensores que usa Invernadero
};
```

```cpp
// Invernadero main.cpp
#include "base/core/SemaCore.hpp"
#include "base/core/sensors/SensorFactory.hpp"
#include "InvernaderoSensorFactory.hpp"

base::SensorFactoryBase<InvernaderoSensorFactory> sensorFactory;

void setup() {
  base::coreHooks().createSensor = [](const SensorSpec& spec) {
    return sensorFactory.create(spec);
  };
  base::SemaCore::instance().setup();
}
```

## Build Flags para Excluir Sensores

```ini
# platformio.ini
build_flags =
    -D SEMA_USE_SENSOR_BME280=0
    -D SEMA_USE_SENSOR_SHT40=0
    -D SEMA_USE_SENSOR_SCD30=0
```

El linker (`--gc-sections`) descarta el driver si nadie lo referencia.

## Resumen de Flujo

```
Web UI → sensorCatalogJson() → catálogo dinámico
         ↓
Usuario configura sensor → validateSpec() → OK
         ↓
Usuario guarda configuración → validateSensorGroup() → OK/Error
         ↓
SemaCore::setup() → createSensor(spec) → Driver instanciado
```