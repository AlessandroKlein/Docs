# Configuración Maestra de Hardware (`config_master.h`)

> **Ubicación**: `include/config_master.h` (copia de `ESP32-Base/include/config_master.h.template`)

## Propósito

Archivo único de configuración de hardware que centraliza:

1. **Pines GPIO** — Uno por línea, validados en compile-time
2. **Direcciones I²C** — Validadas para detectar colisiones
3. **Feature Flags** — Sensores, periféricos y comunicación
4. **Configuración avanzada** — PHY Ethernet, transceptor RS485, origen de pines

## Uso

```bash
# 1. Copiar template
cp ESP32-Base/include/config_master.h.template include/config_master.h

# 2. Ajustar pines, I²C y flags según tu hardware
# 3. Compilar — las validaciones static_assert fallarán si hay conflictos
```

## Estructura

### 1. Pines GPIO

```cpp
#define PIN_I2C_SDA           21
#define PIN_I2C_SCL           22
#define PIN_ONEWIRE           27
#define PIN_ADC_BATTERY       34
#define PIN_PCNT_RAIN         25
#define PIN_PCNT_WIND_SPEED   26
// ... etc
```

**Regla**: Usa `0` para "no usado". Las validaciones saltan pines = 0.

### 2. Validaciones de Pines (Compile-time)

```cpp
// Macro helper
#define _VALIDATE_PIN_UNIQUE(a, b, name_a, name_b) \
  static_assert((a) == 0 || (b) == 0 || (a) != (b), \
    "CONFLICTO PINES: " name_a " (" #a " = " #a ") == " name_b " (" #b " = " #b ")")

// Aplicación
_VALIDATE_PIN_UNIQUE(PIN_I2C_SDA, PIN_I2C_SCL, "PIN_I2C_SDA", "PIN_I2C_SCL");
_VALIDATE_PIN_UNIQUE(PIN_CS_W5500, PIN_CS_SD, "PIN_CS_W5500", "PIN_CS_SD");
// ... todos los pares
```

Si hay colisión → **error de compilación** con mensaje claro.

### 3. Direcciones I²C

```cpp
#define I2C_ADDR_BME280       0x76
#define I2C_ADDR_BMP280       0x76   // ← Conflicto conocido
#define I2C_ADDR_SHT31        0x44
#define I2C_ADDR_SHT40        0x44   // ← Conflicto conocido
#define I2C_ADDR_AHT20        0x38
#define I2C_ADDR_AHT10        0x38   // ← Mismo sensor
// ... etc
```

### 4. Validaciones I²C (Compile-time)

```cpp
#define _VALIDATE_I2C_UNIQUE(a, b, name_a, name_b) \
  static_assert((a) == 0 || (b) == 0 || (a) != (b), \
    "CONFLICTO I2C: " name_a " (0x" #a ") == " name_b " (0x" #b ")")

// Sensores mutuamente excluyentes (solo uno debe estar habilitado)
_VALIDATE_I2C_UNIQUE(I2C_ADDR_BME280, I2C_ADDR_BMP280, "I2C_ADDR_BME280", "I2C_ADDR_BMP280");
_VALIDATE_I2C_UNIQUE(I2C_ADDR_SHT31, I2C_ADDR_SHT40, "I2C_ADDR_SHT31", "I2C_ADDR_SHT40");
_VALIDATE_I2C_UNIQUE(I2C_ADDR_AHT20, I2C_ADDR_AHT10, "I2C_ADDR_AHT20", "I2C_ADDR_AHT10");
// ... otros pares
```

### 5. Feature Flags

```cpp
// Periféricos
#ifndef USE_ETHERNET   #define USE_ETHERNET   1 #endif
#ifndef USE_WIFI       #define USE_WIFI       1 #endif
#ifndef USE_LORA       #define USE_LORA       0 #endif

// Sensores
#ifndef SEMA_USE_SENSOR_BME280   #define SEMA_USE_SENSOR_BME280   1 #endif
#ifndef SEMA_USE_SENSOR_SHT40    #define SEMA_USE_SENSOR_SHT40    1 #endif
// ...
```

**Uso en `platformio.ini`**:
```ini
build_flags =
    -D SEMA_USE_SENSOR_BME280=0   # Excluir BME280 del firmware
    -D SEMA_USE_LORA=1            # Habilitar LoRa
```

### 6. Configuración Avanzada

```cpp
// PHY Ethernet
#ifndef SEMA_ETH_PHY_LAN8720A #define SEMA_ETH_PHY_LAN8720A 0 #endif
#ifndef SEMA_ETH_PHY_W5500    #define SEMA_ETH_PHY_W5500    0 #endif

// Origen de pines
#ifndef SEMA_PINS_FROM_FILE   #define SEMA_PINS_FROM_FILE   0 #endif  // 1 = PCB fijo
```

## Grupos de Sensores Mutuamente Excluyentes

| Grupo | Sensores | Dirección I²C | Nota |
|-------|----------|---------------|------|
| Temp/Hum alta precisión | **SHT31** \| **SHT40** | 0x44 / 0x44-0x45 | SHT40 es versión mejorada |
| Presión (+ humedad) | **BME280** \| **BMP280** | 0x76 / 0x77 | BME280 = temp+hum+pres; BMP280 = temp+pres |
| Temp/Hum bajo costo | **AHT10** \| **AHT20** | 0x38 | Mismo driver (Adafruit_AHTX0); AHT20 más preciso |

**Regla**: El usuario configura **uno solo** por grupo. La validación runtime en `SemaSensorFactory::validateSensorGroup()` detecta si se habilitan dos del mismo grupo.

## Integración con ESP32-Base

El template está en `ESP32-Base/include/config_master.h.template`. Proyectos consumidores (Invernadero, etc.):

1. Copian el template a su `include/config_master.h`
2. Ajustan pines/I²C/flags
3. Compilan — validaciones compile-time aseguran hardware consistente

## Script de Validación Pre-build

```bash
# En platformio.ini
extra_scripts = pre:scripts/validate_config_master.py
```

El script `ESP32-Base/scripts/validate_config_master.py` parsea `config_master.h` y reporta conflictos de pines/I²C antes de compilar.

## Mapeo a SEMA

En `config_master.h` se incluye mapeo a flags legacy:

```cpp
#define USE_SENSOR_BME280   SEMA_USE_SENSOR_BME280
#define USE_SENSOR_SHT40    SEMA_USE_SENSOR_SHT40
// ...
```

## Ejemplo de Error Compile-time

```
CONFLICTO I2C: I2C_ADDR_BME280 (0x76) == I2C_ADDR_BMP280 (0x76)
```

Esto evita errores en runtime difíciles de depurar.