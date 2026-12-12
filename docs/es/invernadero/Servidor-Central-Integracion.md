---
tags:
  - invernadero
  - servidor-central
  - mqtt
  - rest
  - integracion
---

# Integración con Servidor Central (Webs)

> **Tipo:** Integración | **Estado:** Estable | **Fecha:** 2026-12-11

Documenta los payloads MQTT y REST entre dispositivos Invernadero y el servidor central **Webs** (o compatible). Prefijo de tópicos: `invernadero/`.

## 1. Arquitectura de Comunicación

```
┌─────────────────┐                    ┌──────────────────┐
│   Dispositivo   │ ◄── MQTT/REST ──► │  Servidor Webs   │
│   (ESP32)       │                    │  (Central)       │
└─────────────────┘                    └──────────────────┘
       │                                       │
       │  - Telemetría (10s)                   │  - Comandos
       │  - Eventos (on-change)                │  - Configuración
       │  - Estado (10s)                       │  - OTA centralizada
       │  - Shadow sync                        │  - Provisioning
       ▼                                       ▼
```

**Protocolos soportados:**
- **MQTT** (principal): tiempo real, pub/sub, QoS 1
- **REST** (complementario): consultas puntuales, shadow, OTA
- **WebSocket** (opcional): streaming tiempo real en LAN

## 2. MQTT: Device → Server (Telemetría y Eventos)

### 2.1 Discovery / Anuncio de Dispositivo
**Tópico:** `invernadero/{device_uid}/discovery`
**Frecuencia:** Al boot + cada 1 hora
**QoS:** 1, Retain: true

```json
{
  "device_uid": "ESP32-A1B2C3",
  "device_id": "GH001",
  "name": "Invernadero Principal",
  "type": "OUTDOOR",
  "greenhouse_id": "GREENHOUSE-001",
  "firmware_version": "3.30.0",
  "hardware_profile": "ESP32-GH-V1",
  "config_schema": 2,
  "protocol_version": 3,
  "capabilities": ["WIFI", "I2C", "SPI", "RS485", "MODBUS", "OTA", "ETHERNET"],
  "ip": "192.168.1.50",
  "mac": "A1:B2:C3:D4:E5:F6",
  "boot_count": 42,
  "uptime_seconds": 3600,
  "timestamp": 1733920000
}
```

### 2.2 Telemetría de Sensores
**Tópico:** `invernadero/{device_id}/sensors`
**Frecuencia:** Cada 10 segundos (configurable)
**QoS:** 1

```json
{
  "device_id": "GH001",
  "timestamp": 1733920000,
  "sequence": 12345,
  "sensors": [
    {
      "type": "temperature",
      "name": "Temperatura",
      "zone": 0,
      "value": 24.5,
      "unit": "°C",
      "status": "ok",
      "raw": 1234
    },
    {
      "type": "humidity",
      "name": "Humedad",
      "zone": 0,
      "value": 68.2,
      "unit": "%",
      "status": "ok",
      "raw": 5678
    },
    {
      "type": "soil",
      "name": "Suelo Zona 1",
      "zone": 0,
      "value": 55.0,
      "unit": "%",
      "status": "ok",
      "raw": 2345
    },
    {
      "type": "tank",
      "name": "Tanque",
      "zone": 0,
      "value": 75.0,
      "unit": "%",
      "status": "ok"
    },
    {
      "type": "light",
      "name": "Luz",
      "zone": 0,
      "value": 45000,
      "unit": "lux",
      "status": "ok"
    }
  ]
}
```

**Tipos de sensor soportados:**
`temperature`, `humidity`, `pressure`, `light`, `soil`, `co2`, `wind`, `rain`, `flow`, `tank`, `ph`, `ec`, `vpd`, `dewpoint`

### 2.3 Estado de Actuadores
**Tópico:** `invernadero/{device_id}/actuators`
**Frecuencia:** Cada 10 segundos + on-change
**QoS:** 1

```json
{
  "device_id": "GH001",
  "timestamp": 1733920000,
  "actuators": [
    {
      "role": "pump",
      "index": 0,
      "name": "Bomba Principal",
      "zone": 0,
      "enabled": true,
      "mode": "auto",
      "output": 0,
      "kind": "digital",
      "fault": false,
      "last_change": 1733919000
    },
    {
      "role": "fan",
      "index": 0,
      "name": "Ventilador 1",
      "zone": 0,
      "enabled": true,
      "mode": "auto",
      "output": 60,
      "kind": "pwm",
      "fault": false,
      "last_change": 1733919500
    },
    {
      "role": "valve",
      "index": 0,
      "name": "Válvula Zona 1",
      "zone": 0,
      "enabled": true,
      "mode": "auto",
      "output": 100,
      "kind": "digital",
      "fault": false
    }
  ]
}
```

**Roles:** `pump`, `valve`, `fan`, `extractor`, `heater`, `humidifier`, `light`, `roof`, `window`, `shade`, `alarm`

**Modos:** `auto`, `manual`

### 2.4 Eventos y Alarmas
**Tópico:** `invernadero/{device_id}/events`
**Frecuencia:** On-change (inmediato)
**QoS:** 1

```json
{
  "device_id": "GH001",
  "timestamp": 1733920000,
  "event": {
    "type": "alarm",
    "severity": 3,
    "code": "TANK_LOW",
    "message": "Nivel de tanque crítico: 12%",
    "zone": 0,
    "source": "sensor:tank",
    "value": 12.0,
    "threshold": 15.0
  }
}
```

**Severidades:** 0=info, 1=warning, 2=error, 3=alarma

**Códigos de evento comunes:**
- `TANK_LOW`, `TANK_EMPTY`
- `TEMP_HIGH`, `TEMP_LOW`, `TEMP_EMERGENCY`
- `HUM_HIGH`, `HUM_LOW`
- `SOIL_DRY`, `SOIL_WET`
- `PUMP_FAULT`, `VALVE_FAULT`, `FAN_FAULT`
- `COMM_LOST`, `MQTT_DISCONNECTED`
- `OTA_STARTED`, `OTA_COMPLETED`, `OTA_FAILED`
- `BOOT`, `RESET`, `CONFIG_CHANGED`

### 2.5 Estado General del Dispositivo
**Tópico:** `invernadero/{device_id}/status`
**Frecuencia:** Cada 10 segundos
**QoS:** 1

```json
{
  "device_id": "GH001",
  "timestamp": 1733920000,
  "state": "RUN",
  "mode": "AUTO",
  "wifi_rssi": -45,
  "heap_free": 245000,
  "uptime": 7200,
  "sensors_ok": 8,
  "sensors_total": 10,
  "actuators_on": 2,
  "actuators_total": 5,
  "alarms_active": 0,
  "mqtt_connected": true,
  "ntp_synced": true,
  "last_config_change": 1733900000
}
```

### 2.6 Contadores de Arranque (Boot)
**Tópico:** `invernadero/{device_id}/boot`
**Frecuencia:** Al boot
**QoS:** 1, Retain: true

```json
{
  "device_id": "GH001",
  "timestamp": 1733920000,
  "boot_count": 42,
  "reset_causes": {
    "power_on": 20,
    "watchdog": 5,
    "brownout": 3,
    "panic": 2,
    "ota": 10,
    "software": 2
  },
  "last_reset_cause": "ota",
  "last_reset_reason": "OTA update completed"
}
```

## 3. MQTT: Server → Device (Comandos)

### 3.1 Comando de Actuador
**Tópico:** `invernadero/{device_id}/cmd/actuator`
**QoS:** 1

```json
{
  "command_id": "cmd-12345",
  "timestamp": 1733920000,
  "role": "pump",
  "index": 0,
  "output": 100,
  "duration_ms": 300000,
  "priority": "normal",
  "source": "scheduler"
}
```

- `duration_ms`: opcional, para pulsos temporizados
- `priority`: `low`, `normal`, `high`, `emergency`

### 3.2 Comando de Configuración
**Tópico:** `invernadero/{device_id}/cmd/config`
**QoS:** 1

```json
{
  "command_id": "cmd-12346",
  "timestamp": 1733920000,
  "config": {
    "climate": {
      "temp_target": 25.0,
      "hum_target": 70.0
    },
    "irrigation": {
      "soil_target": 60.0
    }
  },
  "persist": true,
  "source": "web_ui"
}
```

- `persist`: si true, guarda en NVS; si false, solo RAM hasta reboot
- Acepta configuración parcial (merge)

### 3.3 Comando OTA
**Tópico:** `invernadero/{device_id}/cmd/ota`
**QoS:** 1

```json
{
  "command_id": "cmd-12347",
  "timestamp": 1733920000,
  "url": "https://github.com/.../firmware_v3.30.0.bin",
  "sha256": "abc123...",
  "force": false,
  "channel": "stable"
}
```

- Dispara descarga e instalación inmediata
- `force`: ignora verificación de versión

### 3.4 Comando de Reset
**Tópico:** `invernadero/{device_id}/cmd/reset`
**QoS:** 1

```json
{
  "command_id": "cmd-12348",
  "timestamp": 1733920000,
  "level": "network",
  "reason": "Cambio de credenciales WiFi"
}
```

**Niveles:** `network` (solo WiFi/MQTT), `automation` (reglas), `factory` (completo)

### 3.5 Shadow Desired State
**Tópico:** `invernadero/{device_id}/cmd/shadow/desired`
**QoS:** 1

```json
{
  "version": 123,
  "timestamp": 1733920000,
  "state": {
    "climate": { "temp_target": 25.0 },
    "actuators": { "pump": { "mode": "auto" } }
  }
}
```

El dispositivo responde en `invernadero/{device_id}/shadow/reported` con el estado actual.

## 4. REST API: Server → Device

### 4.1 Obtener Info del Dispositivo
```http
GET /api/v1/invernadero/devices/{device_id}
Authorization: Bearer <central_token>
```

Response:
```json
{
  "device_id": "GH001",
  "name": "Invernadero Principal",
  "type": "OUTDOOR",
  "firmware_version": "3.30.0",
  "hardware_profile": "ESP32-GH-V1",
  "ip": "192.168.1.50",
  "online": true,
  "last_seen": 1733920000,
  "config_version": 42,
  "sensors_count": 10,
  "actuators_count": 5
}
```

### 4.2 Device Shadow (Desired/Reported/Actual)
```http
GET /api/v1/invernadero/devices/{device_id}/shadow
Authorization: Bearer <central_token>
```

Response:
```json
{
  "device_id": "GH001",
  "version": 123,
  "timestamp": 1733920000,
  "desired": {
    "climate": { "temp_target": 25.0, "hum_target": 70.0 },
    "actuators": { "pump": { "mode": "auto" } }
  },
  "reported": {
    "climate": { "temperature": 24.5, "humidity": 68.2 },
    "actuators": { "pump": { "mode": "auto", "output": 0 } }
  },
  "delta": {
    "climate": { "temp_target": 25.0 }
  }
}
```

### 4.3 Actualizar Shadow Desired
```http
PUT /api/v1/invernadero/devices/{device_id}/shadow
Authorization: Bearer <central_token>
Content-Type: application/json

{
  "desired": {
    "climate": { "temp_target": 26.0 }
  }
}
```

### 4.4 Disparar OTA desde Central
```http
POST /api/v1/invernadero/devices/{device_id}/ota
Authorization: Bearer <central_token>
Content-Type: application/json

{
  "url": "https://github.com/.../firmware_v3.30.0.bin",
  "sha256": "abc123...",
  "channel": "stable"
}
```

Response:
```json
{
  "ok": true,
  "command_id": "ota-12345",
  "status": "queued"
}
```

### 4.5 Store & Forward (Lecturas Históricas)
```http
GET /api/v1/invernadero/devices/{device_id}/readings?after_sequence=12345&limit=1000
Authorization: Bearer <central_token>
```

Response:
```json
{
  "device_id": "GH001",
  "readings": [
    { "sequence": 12346, "timestamp": 1733920010, "sensors": [...], "actuators": [...] },
    { "sequence": 12347, "timestamp": 1733920020, "sensors": [...], "actuators": [...] }
  ],
  "next_sequence": 12348,
  "has_more": false
}
```

## 5. Provisioning y Onboarding

### 5.1 Registro de Dispositivo (Primera vez)
1. Dispositivo en modo AP → conecta a `INVERNADERO-XXXXXX`
2. POST a `/api/v1/config` con credenciales WiFi + `central_url` + `central_token`
3. Dispositivo se conecta a WiFi y anuncia en `invernadero/{uid}/discovery`
4. Servidor central detecta y crea registro en BD
5. Servidor responde con configuración inicial (shadow desired)

### 5.2 Claiming (Asignación a Invernadero)
```http
POST /api/v1/invernadero/devices/claim
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "device_uid": "ESP32-A1B2C3",
  "greenhouse_id": "GREENHOUSE-001",
  "device_id": "GH005",
  "name": "Invernadero Norte"
}
```

## 6. Configuración en el Dispositivo

```json
// SystemConfig (NVS)
{
  "managedByCentral": true,
  "centralUrl": "https://webs.example.com",
  "centralPort": 443,
  "centralToken": "eyJhbGciOiJIUzI1NiIs...",
  "mqttHost": "mqtt.webs.example.com",
  "mqttPort": 8883,
  "mqttUser": "device_GH001",
  "mqttPass": "..."
}
```

- `managedByCentral`: habilita shadow sync y comandos centrales
- `centralToken`: JWT para autenticación REST en servidor central
- TLS recomendado para MQTT (puerto 8883) y REST (443)

## 7. Seguridad

| Capa | Mecanismo |
|------|-----------|
| MQTT | TLS 1.2+ + usuario/contraseña por dispositivo |
| REST | Bearer token (JWT) con scope `device:{id}` |
| OTA | SHA-256 + firma ECDSA P-256 (v3.30+) |
| Config | Token de API persistente (rotatable) |
| Shadow | Versionado optimista (campo `version`) |

## 8. Referencias

- [API REST](API-REST.md) - Endpoints locales
- [MQTT y WebSocket](MQTT-y-WebSocket.md) - Detalle de tópicos
- [OTA y Actualización](OTA-y-Actualizacion.md) - Proceso OTA
- [Compatibilidad](Compatibilidad.md) - Particiones y targets