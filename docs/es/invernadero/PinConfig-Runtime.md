---
tags:
  - invernadero
  - pines
  - gpio
  - runtime
  - configuracion
---

# Configuración de Pines en Runtime

> **Tipo:** Configuración | **Estado:** Estable | **Fecha:** 2026-12-11

Desde v3.18 (v3.29 actual), los pines GPIO y expansores se configuran **sin recompilar** mediante API REST y guardado en NVS. La web expone `/pins` para edición visual.

## 1. Conceptos Clave

| Concepto | Descripción |
|----------|-------------|
| **PinConfig** | Estructura JSON con todos los mapeos GPIO |
| **Pools** | Grupos de expansores: MCP23017, MCP23S17, ADC, HC165 |
| **Canales virtuales** | 32..95 mapeados a dispositivo/pin del pool |
| **NVS `ghpins`** | Almacenamiento persistente |
| **GH_PINS_LOCKED** | Macro de compilación: fija pines en PCB (deshabilita edición) |

## 2. Estructura PinConfig

```json
{
  "mcp23017": [
    {"name": "I2C Expander 1", "address": 0x20, "gpio": 21, "channels": 16},
    {"name": "I2C Expander 2", "address": 0x21, "gpio": 22, "channels": 16}
  ],
  "mcp23s17": [
    {"name": "SPI Expander 1", "cs_gpio": 5, "spi_bus": 0, "channels": 16}
  ],
  "adc": [
    {"name": "ADS1115", "address": 0x48, "gpio": 18, "channels": 4}
  ],
  "hc165": [
    {"name": "Shift In 1", "data_gpio": 19, "clock_gpio": 18, "latch_gpio": 17, "channels": 8}
  ],
  "gpios_direct": {
    "i2c_sda": 21,
    "i2c_scl": 22,
    "onewire": 4,
    "rs485_tx": 17,
    "rs485_rx": 16,
    "rs485_de": 4
  }
}
```

### 2.1 Mapeo de Canales Virtuales

| Rango | Origen |
|-------|--------|
| 0..31 | GPIOs directos del ESP32 (0-39, algunos reservados) |
| 32..47 | MCP23017 #0 (I2C addr 0x20) |
| 48..63 | MCP23017 #1 (I2C addr 0x21) |
| 64..79 | MCP23017 #2 (I2C addr 0x22) |
| 80..95 | MCP23017 #3 (I2C addr 0x23) |
| 96..111 | MCP23S17 #0 (SPI CS) |
| ... | ... |

Los sensores/actuadores referencian **canales virtuales** (0-95+), no GPIOs físicos.

## 3. API REST

### 3.1 Leer Configuración
```bash
curl http://<IP>/api/v1/pins
```

Respuesta:
```json
{
  "locked": false,
  "pins": {
    "mcp23017": [...],
    "mcp23s17": [...],
    "adc": [...],
    "hc165": [...],
    "gpios_direct": {...}
  }
}
```

- `locked`: `true` si `GH_PINS_LOCKED=1` (PCB fija)

### 3.2 Escribir Configuración
```bash
curl -X PUT -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"mcp23017":[...],"gpios_direct":{...}}' \
  http://<IP>/api/v1/pins
```

Respuesta:
```json
{"ok":true,"restart":true}
```

> **Reinicio requerido** para aplicar cambios.

### 3.3 Autodetección I²C
```bash
curl http://<IP>/api/v1/detect
```

Respuesta:
```json
[
  {"address":32,"type":"MCP23017","description":"I/O Expander"},
  {"address":72,"type":"ADS1115","description":"ADC 16-bit"},
  {"address":104,"type":"SHT31","description":"Temp/Hum Sensor"}
]
```

## 4. Interfaz Web (`/pins`)

### 4.1 Acceso
- **STA mode**: `http://<IP>/pins`
- **AP mode**: `http://192.168.4.1/pins`

### 4.2 Funcionalidades
- Formulario colapsable por pool
- Validación de GPIOs de strapping (0, 2, 5, 12, 15)
- Indicador visual de pines bloqueados
- Toast notifications (guardado, error, reinicio requerido)
- Botón "Detectar I²C" para autodetección
- Botón "Restablecer" para descartar cambios

### 4.3 Estados Visuales

| Estado | Descripción |
|--------|-------------|
| Normal | Select editable |
| Strapping | Badge "Strapping", disabled |
| Locked (`GH_PINS_LOCKED`) | Formulario completamente disabled, banner superior |

## 5. Strapping Pins (No Modificables)

Estos GPIOs afectan el boot del ESP32 y **no deben usarse** como I/O general:

| GPIO | Función Boot | Riesgo |
|------|-------------|--------|
| 0 | Boot mode (LOW = download) | Brick si LOW en boot |
| 2 | Boot + SD card | Inestable |
| 5 | Strapping | Silent data corruption |
| 12 | Flash voltage (MTDI) | Flash failure |
| 15 | Boot mode (HIGH = download) | Brick si HIGH en boot |

La UI marca estos con badge naranja "Strapping" y los deshabilita.

## 6. PCB Fija (`GH_PINS_LOCKED`)

Para placas con pines fijos (no configurables):

```ini
# platformio.ini
build_flags = ${env.build_flags} -D GH_PINS_LOCKED=1
```

Efectos:
- `GET /api/v1/pins` → `"locked": true`
- `PUT /api/v1/pins` → `403 Forbidden`
- Web `/pins` → formulario disabled + banner
- Compilación usa `PinConfig` hardcodeado en `src/core/PinConfig.cpp`

## 6. Ejemplos de Configuración

### 6.1 Solo GPIOs Directos (Mínimo)
```json
{
  "gpios_direct": {
    "i2c_sda": 21,
    "i2c_scl": 22,
    "onewire": 4,
    "rs485_tx": 17,
    "rs485_rx": 16,
    "rs485_de": 4
  }
}
```

### 6.2 Con MCP23017 (I²C) x2
```json
{
  "mcp23017": [
    {"name": "Expansor Entradas", "address": 32, "gpio": 21, "channels": 16},
    {"name": "Expansor Salidas", "address": 33, "gpio": 22, "channels": 16}
  ],
  "gpios_direct": {
    "i2c_sda": 21,
    "i2c_scl": 22
  }
}
```

### 6.3 Completo (I²C + SPI + ADC + Shift)
```json
{
  "mcp23017": [
    {"name": "I2C Exp 1", "address": 32, "channels": 16},
    {"name": "I2C Exp 2", "address": 33, "channels": 16}
  ],
  "mcp23s17": [
    {"name": "SPI Exp 1", "cs_gpio": 5, "spi_bus": 0, "channels": 16}
  ],
  "adc": [
    {"name": "ADS1115", "address": 72, "gpio": 18, "channels": 4}
  ],
  "hc165": [
    {"name": "Shift In", "data_gpio": 19, "clock_gpio": 18, "latch_gpio": 17, "channels": 8}
  ],
  "gpios_direct": {
    "i2c_sda": 21,
    "i2c_scl": 22,
    "onewire": 4,
    "rs485_tx": 17,
    "rs485_rx": 16,
    "rs485_de": 4,
    "spi_mosi": 23,
    "spi_miso": 19,
    "spi_clk": 18,
    "spi_cs0": 5
  }
}
```

## 7. Migración y Versionado

### 7.1 Schema Version
```json
// En SystemConfig
{
  "schemaVersion": 2,
  "configVersion": 42
}
```

### 7.2 Migración Automática
Al leer NVS, `ConfigManager` migra:
- v1 → v2: Agrega pools MCP23S17, ADC, HC165
- Valores por defecto seguros para nuevos campos

### 7.3 Rollback de Configuración
```bash
# REST
curl -X POST -H "Authorization: Bearer <token>" http://<IP>/api/v1/config/rollback

# Web: botón en página Config
```

Restaura `PinConfig` anterior (guardado automáticamente en cada `PUT`).

## 8. Troubleshooting

| Problema | Causa | Solución |
|----------|-------|----------|
| `locked: true` | `GH_PINS_LOCKED=1` | PCB fija; modificar `PinConfig.cpp` y recompilar |
| `403 pins locked` | Idem | Idem |
| Cambios no aplican | Falta reinicio | Reiniciar tras `PUT /pins` |
| I²C no detecta | Pines SDA/SCL incorrectos | Verificar `gpios_direct.i2c_sda/scl` |
| GPIO strapping usado | Usuario asignó GPIO 0/2/5/12/15 | UI lo previene; revisar JSON manual |
| Expansor no responde | Dirección I²C errónea | Usar `/detect` para ver direcciones reales |

## 9. Referencias

- [API REST](API-REST.md#modularidad-runtime-v318-v329) - Endpoints `/pins`
- [Hardware y Conexiones](Hardware-y-Conexiones.md) - Esquemáticos
- [Configuración](Configuracion.md) - NVS y versionado
- [Compatibilidad](Compatibilidad.md) - GPIOs por target