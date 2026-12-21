# SEMA — Plugin del Servidor Central (Webs)

> **Tipo:** Implementación técnica | **Versión:** 1.117.0 | **Estado:** En desarrollo
> **Fuente:** `H:/Webs/plugins/sema/` (proyecto `AlessandroKlein/Webs`)

Este documento describe la **implementación real del plugin SEMA en el Servidor Central** (proyecto Webs), complementando `CENTRAL-SERVER-INTEGRATION.md` que define el contrato desde la perspectiva de la estación SEMA.

---

## 1. Ubicación y Estructura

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

## 2. Metadatos del Plugin (`plugin.json`)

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

**Configuración por dispositivo** (en BD, tabla `iotDevice`):
- `baseUrl`: URL base de la estación SEMA (ej: `http://192.168.1.50`)
- `tokenCipher`: `api_key` encriptada (opcional, para auth `X-API-Key`)
- `pollIntervalMs`: Intervalo de sondeo (override del default 60s)
- `enabled`: Habilita/deshabilita el sondeo
- `kind`: `"sema"` (identificador de tipo)

---

## 3. Lógica de Backend (`server.ts`)

### 3.1 Registro de Rutas

El plugin se monta en **dos prefijos** simultáneamente:
- `/api/v1/plugins/sema` — API del plugin
- `/api/v1/blocks/sema` — Bloques UI (mismo proceso)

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

### 3.2 Collectors: Sondeo Periódico

**Dos collectors independientes por dispositivo:**

| Collector | Intervalo | Fuente SEMA | Qué hace |
|-----------|-----------|-------------|----------|
| `startCollector` (medidas) | `pollIntervalMs` (default 60s) | `GET /api/v1/sensors` | Parse → `mapSemaToMeasurements` → escribe en `IoTStore` (TimescaleDB) + actualiza `lastSeenAt` |
| `startEventCollector` (eventos) | 60s fijo | `GET /api/v1/events` | Ingesta eventos/alarmas en `iotDeviceEvent` con deduplicación por `fingerprint` |

**Reconciliación automática** cada 60s:
- Detecta dispositivos nuevos/habilitados → arranca collectors
- Detecta dispositivos deshabilitados/borrados → para collectors

### 3.3 Purga de Eventos

```typescript
// Una vez al día: borra eventos > 90 días
await db.iotDeviceEvent.deleteMany({
  where: { receivedAt: { lt: cutoff_90_days_ago } }
});
```

### 3.4 Autenticación hacia SEMA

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

**SSRF Protection:** El sondeo bloquea IPs loopback/privadas por defecto. `ssrfAllowlist` permite excepciones explícitas.

---

## 4. Transformación de Datos (`parse.ts`)

### 4.1 Entrada: `GET /api/v1/sensors` de SEMA

```json
{
  "measurements": [
    { "sensor_id": "BME280", "channel_id": "1", "measurement": "temperature", "value": 24.7, "unit": "°C" },
    { "sensor_id": "BME280", "channel_id": "2", "measurement": "humidity", "value": 65.2, "unit": "%" },
    { "sensor_id": "EXT", "channel_id": "1", "measurement": "rain", "value": 0, "unit": "mm" }
  ]
}
```

### 4.2 Salida: `Measurement[]` para TimescaleDB

```typescript
// Métrica = "sensor_id.channel_id" (o "sensor_id.measurement")
{ ts: now, deviceId, metric: "BME280.1", value: 24.7, unit: "°C" }
{ ts: now, deviceId, metric: "BME280.2", value: 65.2, unit: "%" }
{ ts: now, deviceId, metric: "EXT.1", value: 0, unit: "mm" }
```

**Reglas:**
- Ignora entradas sin `value` numérico válido
- Deduplica por clave `metric` (última gana)
- `quality` NO se exporta como métrica (fuera de alcance)

---

## 5. Esquema de Base de Datos (Webs/Prisma)

### 5.1 `iotDevice` (tabla principal)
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

### 5.2 `iotDeviceEvent` (eventos/alarmas)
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

### 5.3 `IoTStore` (TimescaleDB) — Series temporales
Métricas almacenadas como hypertables particionadas por tiempo. Métrica = `deviceId.metric` (ej: `cm123.BME280.1`).

---

## 6. Cliente/UI (`client.ts`)

```typescript
// Placeholder — Dashboard y gráficos históricos se agregan en t175 (M13 UI)
export default defineClientPlugin(manifest, () => {
  return () => {};
});
```

---

## 7. Flujo Completo de Integración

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

## 8. Configuración en la Estación SEMA

Para que el plugin funcione, la estación SEMA debe tener:

### 8.1 `security.serverKey` (o `api_key`)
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

### 8.2 Endpoints requeridos accesibles
| Endpoint | Método | Auth | Uso |
|----------|--------|------|-----|
| `/api/v1/sensors` | GET | `X-API-Key` | Lecturas de sensores (polling métricas) |
| `/api/v1/events` | GET | `X-API-Key` | Eventos/alarmas (polling eventos) |
| `/api/v1/status` | GET | `X-API-Key` | Estado en vivo (bajo demanda UI) |
| `/api/v1/config` | PUT | `Authorization: Bearer <serverKey>` | Config remota (opcional) |
| `/api/v1/ota/*` | POST | `serverKey` + firma | OTA remoto (opcional) |

### 8.3 Red
- La estación debe ser **alcanzable desde el servidor Webs** (misma LAN, VPN, o IP pública)
- Puerto por defecto: 80 (HTTP) — configurable en `baseUrl`

---

## 9. Diferencias con `CENTRAL-SERVER-INTEGRATION.md`

| Aspecto | `CENTRAL-SERVER-INTEGRATION.md` | Este documento (`SERVIDOR-CENTRAL-PLUGIN.md`) |
|---------|--------------------------------|-----------------------------------------------|
| **Perspectiva** | Estación SEMA → Servidor | Servidor Webs ← Estación SEMA |
| **Dirección** | Push (SEMA publica) | Pull (Servidor sondea) |
| **Autenticación** | `server_key` en headers | `api_key` (X-API-Key) desencriptada de BD |
| **Frecuencia** | Cada lectura (10s) | Configurable (default 60s) |
| **Almacenamiento** | Store & Forward local | TimescaleDB (histórico infinito) |
| **Eventos** | Publicados por SEMA | Sondeados + deduplicados por servidor |
| **Plugins** | Arquitectura Python (central-plugins/) | Plugin TypeScript (@webs/plugin-sema) |

> **Nota:** Ambos modos coexisten. SEMA puede **push** a webhooks/MQTT Y el servidor puede **pull** vía plugin. El plugin es la integración nativa del servidor Webs.

---

## 10. Referencias

- **Código fuente:** `H:/Webs/plugins/sema/src/`
- **Contrato SEMA→Central:** `H:/SEMA/docs/CENTRAL-SERVER-INTEGRATION.md`
- **SDK Plugins Webs:** `@webs/plugin-sdk`, `@webs/iot`, `@webs/core`
- **Base de datos:** Prisma + TimescaleDB (esquema `iotDevice`, `iotDeviceEvent`, hypertables)