---
tags:
  - invernadero
  - modbus
  - rs485
  - gateway
---

# Gateway Modbus RS485

> **Tipo:** Integración | **Estado:** Estable | **Fecha:** 2026-12-11

El gateway Modbus permite leer/escribir dispositivos RS485 (sensores, actuadores, variadores) de forma declarativa mediante **perfiles** e **instancias**. Expone los valores vía REST, MQTT y WebSocket sin necesidad de recompilar.

## 1. Arquitectura

```
┌──────────────────┐     RS485      ┌─────────────────────┐
│    ESP32         │ ◄────────────► │  Dispositivos       │
│  (Modbus Master) │   9600/19200   │  - Sensores T/H     │
│                  │   8N1/8E1      │  - Variadores VFDs  │
│  Perfiles JSON   │                │  - Medidores energía│
│  Instancias JSON │                │  - PLCs             │
└────────┬─────────┘                └─────────────────────┘
         │
         ▼
┌──────────────────┐
│  Interfaces      │
│  - REST /modbus  │
│  - MQTT          │
│  - WebSocket     │
└──────────────────┘
```

## 2. Perfiles (Plantillas)

Un **perfil** define la estructura de registros de un tipo de dispositivo. Se almacena en NVS (`ghmodbus`).

### 2.1 Estructura de Perfil

```json
{
  "name": "sensor_th_rs485",
  "description": "Sensor temperatura/humedad RS485 genérico",
  "baud": 9600,
  "parity": "none",
  "stop_bits": 1,
  "registers": [
    {
      "name": "temperature",
      "address": 0,
      "type": "int16",
      "scale": 0.1,
      "unit": "°C",
      "function": 4
    },
    {
      "name": "humidity",
      "address": 1,
      "type": "uint16",
      "scale": 0.1,
      "unit": "%",
      "function": 4
    }
  ]
}
```

### 2.2 Tipos de Registro Soportados

| Tipo | Tamaño | Descripción |
|------|--------|-------------|
| `int16` | 1 registro | Entero con signo |
| `uint16` | 1 registro | Entero sin signo |
| `int32` | 2 registros | Entero 32-bit (little-endian) |
| `uint32` | 2 registros | Entero 32-bit sin signo |
| `float32` | 2 registros | IEEE 754 float |
| `float32_swapped` | 2 registros | Float con palabras invertidas |

### 2.3 Funciones Modbus

| Código | Nombre | Uso |
|--------|--------|-----|
| 1 | Read Coils | Salidas digitales (R/W) |
| 2 | Read Discrete Inputs | Entradas digitales (RO) |
| 3 | Read Holding Registers | Registros R/W |
| 4 | Read Input Registers | Registros RO (sensores) |
| 5 | Write Single Coil | Escribir 1 coil |
| 6 | Write Single Register | Escribir 1 registro |
| 15 | Write Multiple Coils | Escribir varios coils |
| 16 | Write Multiple Registers | Escribir varios registros |

### 2.4 API: Gestión de Perfiles

```bash
# Listar perfiles
curl http://<IP>/api/v1/modbus/profiles

# Crear/actualizar perfil (requiere auth)
curl -X PUT -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"vfd_delta","description":"Delta VFD","registers":[...]}' \
  http://<IP>/api/v1/modbus/profiles
```

## 3. Instancias (Dispositivos Concretos)

Una **instancia** asocia un perfil a un esclavo (dirección Modbus) concreto.

### 3.1 Estructura de Instancia

```json
{
  "profile": "sensor_th_rs485",
  "slave_id": 1,
  "name": "Sensor TH Invernadero 1",
  "enabled": true,
  "poll_interval_ms": 5000,
  "timeout_ms": 1000,
  "retries": 2,
  "mapping": {
    "temperature": "temp_zone_1",
    "humidity": "hum_zone_1"
  }
}
```

### 3.2 API: Gateway Modbus

```bash
# Ver estado del gateway (instancias + valores)
curl http://<IP>/api/v1/modbus/gateway

# Respuesta:
{
  "instances": [
    {
      "id": 0,
      "profile": "sensor_th_rs485",
      "slave_id": 1,
      "name": "Sensor TH Invernadero 1",
      "enabled": true,
      "poll_interval_ms": 5000,
      "last_poll": 1733920000,
      "last_success": 1733920000,
      "consecutive_errors": 0,
      "values": {
        "temperature": 24.5,
        "humidity": 68.2
      },
      "mapped": {
        "temp_zone_1": 24.5,
        "hum_zone_1": 68.2
      }
    }
  ],
  "bus_stats": {
    "baud": 9600,
    "parity": "none",
    "tx_count": 12500,
    "rx_count": 12480,
    "crc_errors": 5,
    "timeouts": 12,
    "devices_found": 3
  }
}
```

### 3.3 Lectura Puntual (Mantenimiento)

```bash
# Leer registros holding (func 3)
curl "http://<IP>/api/v1/modbus?slave=1&func=3&reg=0&qty=10"

# Leer input registers (func 4)
curl "http://<IP>/api/v1/modbus?slave=1&func=4&reg=0&qty=2"
```

### 3.4 Escritura (Control)

```bash
# Escribir 1 registro (func 6)
curl -X POST -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"slave":1,"func":6,"reg":10,"value":50}' \
  http://<IP>/api/v1/modbus
```

## 4. Configuración del Bus RS485

```json
// En SystemConfig (NVS)
{
  "rs485Baud": 9600,
  "rs485Parity": 0,      // 0=none, 1=even, 2=odd
  "rs485StopBits": 1
}
```

**Pines por defecto (configurables en `/pins`):**
- `rs485_tx`: GPIO 17
- `rs485_rx`: GPIO 16
- `rs485_de`: GPIO 4 (Driver Enable)
- `rs485_re`: GPIO 4 (Receiver Enable, shared con DE)

## 5. Publicación MQTT

Los valores del gateway se publican automáticamente:

**Tópico:** `invernadero/{device_id}/modbus`
**Frecuencia:** Cada 10 segundos (o `poll_interval` de la instancia)

```json
{
  "device_id": "GH001",
  "timestamp": 1733920000,
  "instances": [
    {
      "slave_id": 1,
      "name": "Sensor TH 1",
      "values": {
        "temperature": 24.5,
        "humidity": 68.2
      },
      "status": "ok",
      "last_update": 1733920000
    }
  ]
}
```

## 6. Estados de Instancia

| Estado | Descripción |
|--------|-------------|
| `ok` | Última lectura exitosa |
| `warning` | Errores intermitentes (< 3 consecutivos) |
| `error` | 3+ errores consecutivos, sin datos frescos |
| `disabled` | Instancia deshabilitada |

## 7. Ejemplo Completo: Variador VFD Delta

### Perfil (`vfd_delta`)
```json
{
  "name": "vfd_delta",
  "description": "Delta VFD-M/VFD-E serie",
  "baud": 9600,
  "parity": "even",
  "stop_bits": 1,
  "registers": [
    {"name":"frequency_cmd","address":2000,"type":"uint16","scale":0.01,"unit":"Hz","function":3},
    {"name":"frequency_out","address":2001,"type":"uint16","scale":0.01,"unit":"Hz","function":3},
    {"name":"current","address":2002,"type":"uint16","scale":0.1,"unit":"A","function":3},
    {"name":"voltage_dc","address":2003,"type":"uint16","scale":0.1,"unit":"V","function":3},
    {"name":"status","address":2004,"type":"uint16","scale":1,"unit":"","function":3},
    {"name":"run_cmd","address":2000,"type":"uint16","scale":1,"unit":"","function":6}
  ]
}
```

### Instancia
```json
{
  "profile": "vfd_delta",
  "slave_id": 5,
  "name": "VFD Bomba Principal",
  "enabled": true,
  "poll_interval_ms": 2000,
  "mapping": {
    "frequency_out": "vfd_freq",
    "current": "vfd_current",
    "status": "vfd_status"
  }
}
```

## 8. Diagnóstico y Troubleshooting

### Escaneo de Bus
```bash
# Detectar esclavos en el bus
curl -X POST -H "Authorization: Bearer <token>" http://<IP>/api/v1/rs485/scan

# Respuesta: [1, 5, 10, 15]
```

### Estadísticas del Bus
```bash
curl http://<IP>/api/v1/rs485

# Respuesta:
{
  "baud": 9600,
  "parity": "even",
  "stop_bits": 1,
  "tx_count": 50000,
  "rx_count": 49800,
  "crc_errors": 12,
  "timeouts": 8,
  "devices_found": 4
}
```

### Problemas Comunes

| Síntoma | Causa | Solución |
|---------|-------|----------|
| `crc_errors` altos | Ruido / cableado | Verificar blindaje, terminación 120Ω |
| `timeouts` | Esclavo no responde | Verificar dirección, baudrate, alimentación |
| Valores erráticos | Endianness incorrecto | Usar `float32_swapped` o ajustar orden registros |
| Dispositivo no detectado | DE/RE mal cableado | Verificar pines driver enable |

## 9. Referencias

- [API REST](API-REST.md#rs485-modbus) - Endpoints completos
- [Hardware y Conexiones](Hardware-y-Conexiones.md) - Esquemático RS485
- [Configuración](Configuracion.md) - Parámetros NVS