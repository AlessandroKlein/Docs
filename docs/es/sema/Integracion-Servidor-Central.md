---
tags:
  - sema
  - integracion
  - servidor-central
  - plugins
---

# SEMA — Integración con Servidor Central

> **Tipo:** Especificación técnica | **Versión:** 1.117.0 | **Estado:** En desarrollo

Este documento describe el contrato de datos entre estaciones SEMA y el Servidor Central (proyecto `Webs`), así como la arquitectura de plugins para extender la integración.

---

## 1. Arquitectura General

```
┌─────────────────┐     HTTPS / MQTT      ┌──────────────────┐
│   Estación      │ ◄───────────────────► │  Servidor        │
│   SEMA          │                       │  Central (Webs)  │
└─────────────────┘                       └──────────────────┘
       ▲                                        ▲
       │                                        │
       ▼                                        ▼
┌─────────────────┐                       ┌──────────────────┐
│  Publicadores   │                       │  Plugins de      │
│  (HTTP / MQTT)  │                       │  Integración     │
└─────────────────┘                       └──────────────────┘
```

---

## 2. Datos Enviados por SEMA → Servidor Central

### 2.1 Publicador HTTP (Webhook)

**Endpoint:** Configurable vía `publishers.webhookUrl` (ej: `https://central.example.com/api/v1/ingest`)

**Headers:**
```
Content-Type: application/json
X-API-Key: <server_key configurado en security.serverKey>
X-SEMA-Version: 1.117.0
X-SEMA-Board: esp32-wroom-4mb
```

**Payload (una medición por POST):**
```json
{
  "station_id": "SEMA-001",
  "sensor_id": "EXT",
  "channel_id": "1",
  "measurement": "temperature",
  "value": 24.7,
  "unit": "°C",
  "quality": "VALID",
  "sequence": 12345,
  "timestamp": 1700000000
}
```

**Frecuencia:** Cada lectura de sensores (configurable, default 10s)

**Retry:** Store & Forward en cola asíncrona (máx 5000 items, reintento cada 30s)

---

### 2.2 Publicador MQTT

**Broker:** Configurable vía `publishers.mqttHost` / `publishers.mqttPort`

**Topic base:** `publishers.mqttTopic` (default: `sema/measurement`)

**Topics publicados:**
```
sema/measurement/<station_id>        → mediciones (JSON)
sema/status/<station_id>             → heartbeat / estado
sema/events/<station_id>             → alarmas y eventos
sema/diagnostics/<station_id>        → diagnósticos (cada hora)
```

**Payload medición:**
```json
{
  "station_id": "SEMA-001",
  "sensor_id": "EXT",
  "channel_id": "1",
  "measurement": "temperature",
  "value": 24.7,
  "unit": "°C",
  "quality": "VALID",
  "sequence": 12345,
  "timestamp": 1700000000
}
```

**QoS:** 1 (at least once)
**Retain:** false
**LWT:** `sema/status/<station_id>` → `{"online": false}`

---

### 2.3 Publicadores de Servicios Meteorológicos (opcionales)

Flags de compilación: `SEMA_USE_WEATHER_*`

| Servicio | Topic/Endpoint | Formato |
|----------|----------------|---------|
| Weather Underground | HTTP POST `weatherstation/updateweatherstation.php` | WU protocol |
| Windy | HTTP POST `stations/update` | Windy API |
| Weathercloud | HTTP POST `wdata.php` | Weathercloud |
| OpenWeatherMap | HTTP POST `data/3.0/measurements` | OWM |
| ThingSpeak | HTTP POST `update` | ThingSpeak |
| Blynk | HTTP POST `external/api/update` | Blynk |
| InfluxDB | HTTP POST `api/v2/write` | Line Protocol |

**Conversión de unidades automática:**
- mm/h ↔ in/h (lluvia)
- hPa ↔ inHg (presión)
- °C ↔ °F (temperatura)
- m/s ↔ mph/km/h (viento)
- W/m² ↔ UV Index (radiación)

---

## 3. Datos Recibidos por SEMA ← Servidor Central

### 3.1 Configuración Remota

**Endpoint:** `PUT /api/v1/config` (autenticado con `server_key`)

**Headers requeridos:**
```
Authorization: Bearer <server_key>
Content-Type: application/json
```

**Payload:** Configuración completa o parcial (schema v1)

**Respuesta:** `200 OK` + config aplicada, o `400` con detalles

### 3.2 Comandos OTA

| Endpoint | Acción | Auth |
|----------|--------|------|
| `POST /api/v1/ota/check` | Verificar actualizaciones | server_key |
| `POST /api/v1/ota/download` | Descargar firmware | server_key |
| `POST /api/v1/ota` | Subir firmware (multipart) | server_key + X-SHA256 + X-Signature |

### 3.3 Consultas de Estado

| Endpoint | Descripción |
|----------|-------------|
| `GET /api/v1/status` | Resumen general |
| `GET /api/v1/health` | Salud del sistema |
| `GET /api/v1/diagnostics` | Diagnóstico completo |
| `GET /api/v1/sensors` | Catálogo + lecturas |

---

## 4. Autenticación y Seguridad

### 4.1 Claves API

| Clave | Uso | Config |
|-------|-----|--------|
| `api_key` | Acceso web local + API | `security.apiKey` |
| `server_key` | Servidor Central → SEMA | `security.serverKey` |
| `extra_keys` | Claves nombradas revocables | `security.extraKeys` (JSON) |

### 4.2 RBAC (Roles)

| Rol | Permisos | Uso típico |
|-----|----------|------------|
| `viewer` | Solo GET `/api/v1/*` | Monitoreo |
| `operator` | GET + POST/PUT config no crítica | Operación |
| `admin` | Acceso completo (OTA, restart, security) | Administración |
| `central_server` | Acceso completo + comandos OTA | Servidor Central |

**Configuración:** `security.roles` (JSON: `{"clave":"role"}`)

### 4.3 OTA Firmado

- **Algoritmo:** ECDSA/P-256 (SHA-256)
- **Clave pública:** `security.otaPubKey` (PEM)
- **Header:** `X-Signature` (base64 ASN.1 DER)
- **Verificación:** SHA-256 de partición + firma ECDSA

---

## 5. Arquitectura de Plugins

### 5.1 Estructura de Plugin

```
central-plugins/
├── <plugin-name>/
│   ├── plugin.json          # Metadatos
│   ├── main.py              # Entry point
│   ├── requirements.txt     # Dependencias
│   ├── handlers/            # Handlers de eventos
│   │   ├── measurement.py   # Procesar mediciones
│   │   ├── alarm.py         # Procesar alarmas
│   │   └── status.py        # Procesar estado
│   └── tests/
```

### 5.2 plugin.json

```json
{
  "name": "weather-alerts",
  "version": "1.0.0",
  "description": "Genera alertas meteorológicas desde datos SEMA",
  "author": "Equipo SEMA",
  "entry_point": "main:app",
  "hooks": [
    "measurement.received",
    "alarm.triggered",
    "station.status_changed"
  ],
  "config_schema": {
    "type": "object",
    "properties": {
      "threshold_temp_high": {"type": "number", "default": 35},
      "threshold_wind_high": {"type": "number", "default": 20}
    }
  }
}
```

### 5.3 Ciclo de Vida del Plugin

```python
# main.py
from central_sdk import Plugin, event_handler

class WeatherAlertsPlugin(Plugin):
    name = "weather-alerts"
    
    @event_handler("measurement.received")
    async def on_measurement(self, data: dict):
        """Procesar cada medición entrante"""
        if data["measurement"] == "temperature" and data["value"] > self.config.threshold_temp_high:
            await self.emit("alarm.triggered", {
                "type": "HIGH_TEMP",
                "station": data["station_id"],
                "value": data["value"],
                "threshold": self.config.threshold_temp_high
            })
    
    @event_handler("alarm.triggered")
    async def on_alarm(self, alarm: dict):
        """Enviar notificación (email, webhook, push)"""
        await self.notify(alarm)

# Registro
app = WeatherAlertsPlugin()
```

### 5.4 SDK del Servidor Central

```python
# central_sdk/plugin.py
class Plugin:
    def __init__(self, name: str, config: dict = None):
        self.name = name
        self.config = config or {}
        self._handlers = {}
    
    def event_handler(self, event: str):
        def decorator(func):
            self._handlers[event] = func
            return func
        return decorator
    
    async def emit(self, event: str, data: dict):
        await self._bus.publish(event, data)
    
    async def notify(self, alarm: dict):
        # Webhook, email, push, etc.
        pass

# central_sdk/events.py
EVENTS = {
    "measurement.received": {"station_id", "sensor_id", "measurement", "value", "timestamp"},
    "alarm.triggered": {"type", "station", "value", "severity"},
    "station.status_changed": {"station_id", "old_status", "new_status"},
    "station.connected": {"station_id", "metadata"},
    "station.disconnected": {"station_id", "reason"},
}
```

---

## 6. Formatos de Datos (Schemas)

### 6.1 Medición (Measurement)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["station_id", "sensor_id", "measurement", "value", "unit", "quality", "sequence", "timestamp"],
  "properties": {
    "station_id": {"type": "string", "pattern": "^SEMA-[0-9]{3}$"},
    "sensor_id": {"type": "string", "maxLength": 32},
    "channel_id": {"type": "string", "maxLength": 16},
    "measurement": {"type": "string", "enum": ["temperature", "humidity", "pressure", "wind_speed", "wind_direction", "rain", "battery", "light", "co2", "pm25", "pm10", "uv", "dew_point", "heat_index", "qnh", "vpd"]},
    "value": {"type": "number"},
    "unit": {"type": "string", "maxLength": 16},
    "quality": {"type": "string", "enum": ["VALID", "INVALID", "STALE", "TIMEOUT", "OUT_OF_RANGE", "CALIBRATION_ERROR", "COMMUNICATION_ERROR", "SENSOR_DISCONNECTED"]},
    "sequence": {"type": "integer", "minimum": 0},
    "timestamp": {"type": "integer", "minimum": 0}
  }
}
```

### 6.2 Alarma (Alarm)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["type", "station_id", "timestamp", "severity"],
  "properties": {
    "type": {"type": "string", "enum": ["HIGH_TEMP", "LOW_TEMP", "HIGH_WIND", "HIGH_RAIN", "LOW_BATTERY", "SENSOR_OFFLINE", "COMMUNICATION_LOST", "CUSTOM"]},
    "station_id": {"type": "string"},
    "source": {"type": "string"},
    "value": {"type": "number"},
    "threshold": {"type": "number"},
    "severity": {"type": "string", "enum": ["INFO", "WARNING", "CRITICAL"]},
    "timestamp": {"type": "integer"},
    "acknowledged": {"type": "boolean", "default": false}
  }
}
```

### 6.3 Estado de Estación (Station Status)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["station_id", "online", "timestamp"],
  "properties": {
    "station_id": {"type": "string"},
    "online": {"type": "boolean"},
    "firmware": {"type": "string"},
    "uptime": {"type": "integer"},
    "free_heap": {"type": "integer"},
    "sensors": {"type": "integer"},
    "sensors_online": {"type": "integer"},
    "last_seen": {"type": "integer"},
    "ip": {"type": "string", "format": "ipv4"},
    "rssi": {"type": "integer"},
    "storage": {"type": "object"}
  }
}
```

---

## 7. Endpoints REST del Servidor Central (para plugins)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/api/v1/stations` | Listar estaciones |
| `GET` | `/api/v1/stations/{id}` | Detalle estación |
| `GET` | `/api/v1/stations/{id}/measurements` | Histórico mediciones |
| `GET` | `/api/v1/stations/{id}/alarms` | Alarmas activas/histórico |
| `POST` | `/api/v1/stations/{id}/config` | Enviar config remota |
| `POST` | `/api/v1/stations/{id}/command` | Enviar comando (reboot, calibrate, etc) |
| `GET` | `/api/v1/alarms` | Alarmas globales |
| `POST` | `/api/v1/alarms/{id}/ack` | Acknowledgment alarma |
| `GET` | `/api/v1/plugins` | Plugins instalados |
| `POST` | `/api/v1/plugins` | Instalar plugin |
| `DELETE` | `/api/v1/plugins/{name}` | Desinstalar plugin |

---

## 8. Despliegue y Operación

### 8.1 Requisitos

- Python 3.11+
- Redis (pub/sub para eventos)
- PostgreSQL (persistencia)
- nginx (reverse proxy + SSL)

### 8.2 Variables de Entorno

```bash
# Central Server
CENTRAL_DB_URL=postgresql://user:pass@db/central
CENTRAL_REDIS_URL=redis://redis:6379/0
CENTRAL_SECRET_KEY=<random>
CENTRAL_JWT_EXPIRE=3600

# Plugin System
PLUGIN_DIR=/opt/central/plugins
PLUGIN_AUTOLOAD=true
```

### 8.3 Instalación de Plugin

```bash
# Desde repositorio Git
central-plugin install git+https://github.com/org/weather-alerts@v1.0.0

# Desde archivo local
central-plugin install ./weather-alerts-1.0.0.tar.gz

# Habilitar/deshabilitar
central-plugin enable weather-alerts
central-plugin disable weather-alerts
```

---

## 9. Referencias

- `SEMA_FW_VERSION` ≥ 1.117.0
- `ESP32-Base` ≥ 0.14.1
- [`VERSIONADO.md`](VERSIONADO.md) — Versionado
- [`REGLAS-DE-TRABAJO.md`](REGLAS-DE-TRABAJO.md) — Flujo de desarrollo
- `README.md` §103 — Definition of Done