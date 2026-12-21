---
tags:
  - sema
  - integration
  - central-server
  - plugins
---

# SEMA — Central Server Integration

> **Type:** Technical Specification | **Version:** 1.117.0 | **State:** In Development

This document describes the data contract between SEMA stations and the Central Server (project `Webs`), as well as the plugin architecture to extend the integration.

---

## 1. General Architecture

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

## 2. Data Sent by SEMA → Central Server

### 2.1 HTTP Publisher (Webhook)

**Endpoint:** Configurable via `publishers.webhookUrl` (e.g., `https://central.example.com/api/v1/ingest`)

**Headers:**
```
Content-Type: application/json
X-API-Key: <server_key configurado en security.serverKey>
X-SEMA-Version: 1.117.0
X-SEMA-Board: esp32-wroom-4mb
```

**Payload (one measurement per POST):**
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

**Frequency:** Each sensor reading (configurable, default 10s)

**Retry:** Store & Forward in async queue (max 5000 items, retry every 30s)

---

### 2.2 MQTT Publisher

**Broker:** Configurable via `publishers.mqttHost` / `publishers.mqttPort`

**Topic base:** `publishers.mqttTopic` (default: `sema/measurement`)

**Published topics:**
```
sema/measurement/<station_id>        → mediciones (JSON)
sema/status/<station_id>             → heartbeat / estado
sema/events/<station_id>             → alarmas y eventos
sema/diagnostics/<station_id>        → diagnósticos (cada hora)
```

**Measurement payload:**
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

### 2.3 Weather Service Publishers (Optional)

Compile flags: `SEMA_USE_WEATHER_*`

| Service | Topic/Endpoint | Format |
|---------|----------------|--------|
| Weather Underground | HTTP POST `weatherstation/updateweatherstation.php` | WU protocol |
| Windy | HTTP POST `stations/update` | Windy API |
| Weathercloud | HTTP POST `wdata.php` | Weathercloud |
| OpenWeatherMap | HTTP POST `data/3.0/measurements` | OWM |
| ThingSpeak | HTTP POST `update` | ThingSpeak |
| Blynk | HTTP POST `external/api/update` | Blynk |
| InfluxDB | HTTP POST `api/v2/write` | Line Protocol |

**Automatic unit conversion:**
- mm/h ↔ in/h (rain)
- hPa ↔ inHg (pressure)
- °C ↔ °F (temperature)
- m/s ↔ mph/km/h (wind)
- W/m² ↔ UV Index (radiation)

---

## 3. Data Received by SEMA ← Central Server

### 3.1 Remote Configuration

**Endpoint:** `PUT /api/v1/config` (authenticated with `server_key`)

**Required headers:**
```
Authorization: Bearer <server_key>
Content-Type: application/json
```

**Payload:** Full or partial configuration (schema v1)

**Response:** `200 OK` + applied config, or `400` with details

### 3.2 OTA Commands

| Endpoint | Action | Auth |
|----------|--------|------|
| `POST /api/v1/ota/check` | Check for updates | server_key |
| `POST /api/v1/ota/download` | Download firmware | server_key |
| `POST /api/v1/ota` | Upload firmware (multipart) | server_key + X-SHA256 + X-Signature |

### 3.3 Status Queries

| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/status` | General summary |
| `GET /api/v1/health` | System health |
| `GET /api/v1/diagnostics` | Full diagnostics |
| `GET /api/v1/sensors` | Catalog + readings |

---

## 4. Authentication and Security

### 4.1 API Keys

| Key | Use | Config |
|-----|-----|--------|
| `api_key` | Local web/API access | `security.apiKey` |
| `server_key` | Central Server → SEMA | `security.serverKey` |
| `extra_keys` | Named revocable keys | `security.extraKeys` (JSON) |

### 4.2 RBAC (Roles)

| Role | Permissions | Typical Use |
|------|-------------|-------------|
| `viewer` | Only GET `/api/v1/*` | Monitoring |
| `operator` | GET + POST/PUT non-critical config | Operation |
| `admin` | Full access (OTA, restart, security) | Administration |
| `central_server` | Full access + OTA commands | Central Server |

**Configuration:** `security.roles` (JSON: `{"clave":"role"}`)

### 4.3 Signed OTA

- **Algorithm:** ECDSA/P-256 (SHA-256)
- **Public key:** `security.otaPubKey` (PEM)
- **Header:** `X-Signature` (base64 ASN.1 DER)
- **Verification:** SHA-256 of partition + ECDSA signature

---

## 5. Plugin Architecture

### 5.1 Plugin Structure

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

### 5.3 Plugin Lifecycle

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

### 5.4 Central Server SDK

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

## 6. Data Formats (Schemas)

### 6.1 Measurement (Measurement)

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

### 6.2 Alarm (Alarm)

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

### 6.3 Station Status (Station Status)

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

## 7. Central Server REST Endpoints (for plugins)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/stations` | List stations |
| `GET` | `/api/v1/stations/{id}` | Station detail |
| `GET` | `/api/v1/stations/{id}/measurements` | Measurement history |
| `GET` | `/api/v1/stations/{id}/alarms` | Active/historical alarms |
| `POST` | `/api/v1/stations/{id}/config` | Send remote config |
| `POST` | `/api/v1/stations/{id}/command` | Send command (reboot, calibrate, etc) |
| `GET` | `/api/v1/alarms` | Global alarms |
| `POST` | `/api/v1/alarms/{id}/ack` | Acknowledge alarm |
| `GET` | `/api/v1/plugins` | Installed plugins |
| `POST` | `/api/v1/plugins` | Install plugin |
| `DELETE` | `/api/v1/plugins/{name}` | Uninstall plugin |

---

## 8. Deployment and Operation

### 8.1 Requirements

- Python 3.11+
- Redis (pub/sub for events)
- PostgreSQL (persistence)
- nginx (reverse proxy + SSL)

### 8.2 Environment Variables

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

### 8.3 Plugin Installation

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

## 9. References

- `SEMA_FW_VERSION` ≥ 1.117.0
- `ESP32-Base` ≥ 0.14.1
- [`VERSIONADO.md`](VERSIONADO.md) — Versioning
- [`REGLAS-DE-TRABAJO.md`](REGLAS-DE-TRABAJO.md) — Development flow
- `README.md` §103 — Definition of Done