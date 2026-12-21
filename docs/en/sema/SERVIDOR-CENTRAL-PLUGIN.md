# SEMA — Central Server Plugin (Webs)

> **Type:** Technical Implementation | **Version:** 1.117.0 | **State:** In Development
> **Source:** `H:/Webs/plugins/sema/` (project `AlessandroKlein/Webs`)

This document describes the **real implementation of the SEMA plugin in the Central Server** (Webs project), complementing `CENTRAL-SERVER-INTEGRATION.md` which defines the contract from the SEMA station perspective.

---

## 1. Location and Structure

```
Webs/
├── plugins/
│   └── sema/
│       ├── plugin.json          # Metadatos del plugin
│       ├── package.json         # Dependencias npm
│       ├── tsconfig.json        # Config TypeScript
│       └── src/
│           ├── server.ts        # Lógica backend (polling, ingesta, eventos)
│           ├── parse.ts         # Transformación payload SEMA → métricas Webs
│           └── client.ts        # UI del dashboard (placeholder)
```

---

## 2. Plugin Metadata (`plugin.json`)

```json
{
  "name": "@webs/plugin-sema",
  "id": "sema",
  "version": "0.1.0",
  "type": "plugin",
  "displayName": { "en": "SEMA", "es": "SEMA" },
  "description": {
    "en": "SEMA environmental/energy monitoring node: REST telemetry and local time series.",
    "es": "Nodo de monitoreo ambiental/energía SEMA: telemetría REST y serie temporal local."
  },
  "author": "Webs",
  "license": "MIT",
  "category": "integracion",
  "entry": "./dist/server.js",
  "clientEntry": "./dist/client.js",
  "apiVersion": "1.0.0",
  "settings": {
    "type": "object",
    "properties": {
      "defaultPollIntervalMs": { "type": "integer", "default": 60000 },
      "ssrfAllowlist": {
        "type": "array",
        "items": { "type": "string" },
        "default": []
      }
    }
  }
}
```

**Device Configuration** (in DB, `iotDevice` table):
- `baseUrl`: SEMA station base URL (e.g., `http://192.168.1.50`)
- `tokenCipher`: Encrypted `api_key` (optional, for `X-API-Key` auth)
- `pollIntervalMs`: Polling interval (override default 60s)
- `enabled`: Enables/disables polling
- `kind`: `"sema"` (type identifier)

---

## 3. Backend Logic (`server.ts`)

### 3.1 Route Registration

The plugin mounts under **two prefixes** simultaneously:
- `/api/v1/plugins/sema` — Plugin API
- `/api/v1/blocks/sema` — UI blocks (same process)

```typescript
// Rutas base de @webs/iot (CRUD dispositivos + series temporales)
registerIotDeviceRoutes(fastify, {
  repo, store, encrypt, decrypt,
  kinds: ['sema'],
  kind: 'sema',
  allowlist: config.ssrfAllowlist
});

// Rutas específicas SEMA:
GET    /devices/:id           → Detalle dispositivo (sin token)
GET    /devices/:id/status    → Estado en vivo (poll bajo demanda a /api/v1/status)
GET    /devices/:id/events    → Histórico eventos/alarmas ingeridos
```

### 3.2 Collectors: Periodic Polling

**Two independent collectors per device:**

| Collector | Interval | SEMA Source | What It Does |
|-----------|----------|-------------|--------------|
| `startCollector` (measurements) | `pollIntervalMs` (default 60s) | `GET /api/v1/sensors` | Parse → `mapSemaToMeasurements` → writes to `IoTStore` (TimescaleDB) + updates `lastSeenAt` |
| `startEventCollector` (events) | 60s fixed | `GET /api/v1/events` | Ingests events/alarms into `iotDeviceEvent` with deduplication by `fingerprint` |

**Automatic reconciliation** every 60s:
- Detects new/enabled devices → starts collectors
- Detects disabled/deleted devices → stops collectors

### 3.3 Event Purge

```typescript
// Una vez al día: borra eventos > 90 días
await db.iotDeviceEvent.deleteMany({
  where: { receivedAt: { lt: cutoff_90_days_ago } }
});
```

### 3.4 Auth to SEMA

```typescript
const clientOf = (device) => {
  // tokenCipher está encriptado en BD → decrypt() → api_key
  const token = device.tokenCipher ? decrypt(device.tokenCipher) : undefined;
  return createIotDeviceClient({
    baseUrl: device.baseUrl,
    token,
    authMode: 'x-api-key',  // Header: X-API-Key: <token>
    allowlist: config.ssrfAllowlist
  });
};
```

**SSRF Protection:** Polling blocks loopback/private IPs by default. `ssrfAllowlist` allows explicit exceptions.

---

## 4. Data Transformation (`parse.ts`)

### 4.1 Input: `GET /api/v1/sensors` from SEMA

```json
{
  "measurements": [
    { "sensor_id": "BME280", "channel_id": "1", "measurement": "temperature", "value": 24.7, "unit": "°C" },
    { "sensor_id": "BME280", "channel_id": "2", "measurement": "humidity", "value": 65.2, "unit": "%" },
    { "sensor_id": "EXT", "channel_id": "1", "measurement": "rain", "value": 0, "unit": "mm" }
  ]
}
```

### 4.2 Output: `Measurement[]` for TimescaleDB

```typescript
// Métrica = "sensor_id.channel_id" (o "sensor_id.measurement")
{ ts: now, deviceId, metric: "BME280.1", value: 24.7, unit: "°C" }
{ ts: now, deviceId, metric: "BME280.2", value: 65.2, unit: "%" }
{ ts: now, deviceId, metric: "EXT.1", value: 0, unit: "mm" }
```

**Rules:**
- Ignores entries without valid numeric `value`
- Deduplicates by `metric` key (last wins)
- `quality` NOT exported as metric (out of scope)

---

## 5. Database Schema (Webs/Prisma)

### 5.1 `iotDevice` (Main Table)
```prisma
model IotDevice {
  id            String   @id @default(cuid())
  kind          String   // "sema"
  name          String
  baseUrl       String   // "http://192.168.1.50"
  tokenCipher   String?  // api_key encriptada
  pollIntervalMs Int     @default(60000)
  enabled       Boolean  @default(true)
  lastSeenAt    DateTime?
  organizationId String
  // ... campos de auditoría
}
```

### 5.2 `iotDeviceEvent` (Events/Alarms)
```prisma
model IotDeviceEvent {
  id            String   @id @default(cuid())
  deviceId      String
  organizationId String
  kind          String   // "alarm" | "event"
  type          String   // ej: "HIGH_TEMP", "RAIN_START"
  source        String?  // sensor_id
  rule          String?  // nombre regla
  severity      String?  // "info" | "warning" | "critical"
  value         Float?
  message       String?
  fingerprint   String   // hash para deduplicación
  tsRaw         BigInt   // timestamp original del dispositivo
  receivedAt    DateTime @default(now())
  // ... índices
}
```

### 5.3 `IoTStore` (TimescaleDB) — Time Series
Metrics stored as time-partitioned hypertables. Metric = `deviceId.metric` (e.g., `cm123.BME280.1`).

---

## 6. Client/UI (`client.ts`)

```typescript
// Placeholder — Dashboard y gráficos históricos se agregan en t175 (M13 UI)
export default defineClientPlugin(manifest, () => {
  return () => {};
});
```

---

## 7. Complete Integration Flow

```mermaid
sequenceDiagram
    participant SEMA as Estación SEMA
    participant Plugin as Plugin SEMA (Webs)
    participant DB as TimescaleDB / Prisma
    participant UI as Dashboard Webs

    loop Cada pollIntervalMs (default 60s)
        Plugin->>SEMA: GET /api/v1/sensors (X-API-Key)
        SEMA-->>Plugin: { measurements: [...] }
        Plugin->>Plugin: mapSemaToMeasurements()
        Plugin->>DB: IoTStore.writeBatch(metrics)
        Plugin->>DB: UPDATE iotDevice SET lastSeenAt=now()
    end

    loop Cada 60s (eventos)
        Plugin->>SEMA: GET /api/v1/events
        SEMA-->>Plugin: { events: [...] }
        Plugin->>DB: iotDeviceEvent.createMany() (dedup por fingerprint)
    end

    UI->>Plugin: GET /devices/:id/status
    Plugin->>SEMA: GET /api/v1/status
    SEMA-->>Plugin: { uptime, heap, wifi, sensors... }
    Plugin-->>UI: { device, status }

    UI->>Plugin: GET /devices/:id/events
    Plugin->>DB: SELECT * FROM iotDeviceEvent WHERE deviceId=:id
    DB-->>Plugin: [...]
    Plugin-->>UI: { events: [...] }
```

---

## 8. SEMA Station Configuration

For the plugin to work, the SEMA station must have:

### 8.1 `security.serverKey` (or `api_key`)
```json
// config.json (LittleFS) o vía web /api/v1/config
{
  "security": {
    "apiKey": "clave-secreta-estacion",
    "serverKey": "clave-servidor-central",  // opcional, para comandos OTA
    "extraKeys": { "webs-plugin": "clave-para-webs" }
  }
}
```

### 8.2 Required Accessible Endpoints
| Endpoint | Method | Auth | Use |
|----------|--------|------|-----|
| `/api/v1/sensors` | GET | `X-API-Key` | Sensor readings (metrics polling) |
| `/api/v1/events` | GET | `X-API-Key` | Events/alarms (events polling) |
| `/api/v1/status` | GET | `X-API-Key` | Live state (on-demand UI) |
| `/api/v1/config` | PUT | `Authorization: Bearer <serverKey>` | Remote config (optional) |
| `/api/v1/ota/*` | POST | `serverKey` + signature | Remote OTA (optional) |

### 8.3 Network
- Station must be **reachable from Webs server** (same LAN, VPN, or public IP)
- Default port: 80 (HTTP) — configurable in `baseUrl`

---

## 9. Differences with `CENTRAL-SERVER-INTEGRATION.md`

| Aspect | `CENTRAL-SERVER-INTEGRATION.md` | This Document (`SERVIDOR-CENTRAL-PLUGIN.md`) |
|--------|--------------------------------|---------------------------------------------|
| **Perspective** | SEMA Station → Server | Webs Server ← SEMA Station |
| **Direction** | Push (SEMA publishes) | Pull (Server polls) |
| **Authentication** | `server_key` in headers | `api_key` (X-API-Key) decrypted from DB |
| **Frequency** | Every reading (10s) | Configurable (default 60s) |
| **Storage** | Store & Forward local | TimescaleDB (infinite history) |
| **Events** | Published by SEMA | Polled + deduplicated by server |
| **Plugins** | Python architecture (central-plugins/) | TypeScript plugin (@webs/plugin-sema) |

> **Note:** Both modes coexist. SEMA can **push** to webhooks/MQTT AND the server can **pull** via plugin. The plugin is the native Webs server integration.

---

## 10. References

- **Source code:** `H:/Webs/plugins/sema/src/`
- **SEMA→Central contract:** `H:/SEMA/docs/CENTRAL-SERVER-INTEGRATION.md`
- **Webs Plugins SDK:** `@webs/plugin-sdk`, `@webs/iot`, `@webs/core`
- **Database:** Prisma + TimescaleDB (schema `iotDevice`, `iotDeviceEvent`, hypertables)