---
tags:
  - sema
  - mqtt
  - websocket
---

# MQTT and WebSocket

> **Type:** Reference | **State:** Stable
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

Real-time outputs from SEMA: **MQTT** and the **HTTP webhook** (outbound
publishers, `src/core/publishers/`) and the **WebSocket** served by the firmware
itself (`src/core/web/HttpServer.cpp`). Both share the same source: the
**Canonical Measurement Model** (`include/core/Measurement.hpp`).

## 1. Where Publication Is Triggered

Everything originates from a single `Scheduler` task, registered in
`SemaCore::setup()` (`src/core/SemaCore.cpp:188–198`) with period **10,000 ms**:

```text
sensors.read (cada 10 s)
  ├─ sensors_.readAll()
  ├─ health_.setSensorStats() + taskHeartbeat("sensors.read")
  ├─ http_.broadcastMeasurements(sensors_.measurements())   → WebSocket
  ├─ por CADA medición:
  │    ├─ history_.append(m)
  │    └─ publishers_.publishAll(m)                          → webhook → MQTT
  └─ rules_.evaluate(sensors_.measurements())                → EventLog (una vez por ciclo)
```

Consequences:

- MQTT, webhook, and WebSocket cadence is the **same: 10 s**, and all three
  emit from the same measurement batch (no on-change publication).
- `publishAll()` iterates publishers **in registration order**, which is
  `webhook_` first then `mqtt_` (`SemaCore.cpp:167–168`), skipping those with
  `enabled() == false`.
- Publishers receive the **raw** measurement: they preserve the sensor's base
  unit. Imperial conversion only happens inside `GET /api/v1/sensors` (API), not
  here.

## 2. MQTT Publisher

Implementation: `src/core/publishers/MqttPublisher.cpp` +
`include/core/publishers/MqttPublisher.hpp`, over **PubSubClient 2.8**
(`knolleary/PubSubClient@^2.8`) and a plain `WiFiClient`.

| Config (JSON config) | Default | Effect |
|----------------------|---------|--------|
| `publishers.mqtt_host` | `""` | Broker host. **Empty = publisher disabled** (`enabled()`) |
| `publishers.mqtt_port` | `1883` | TCP port |
| `publishers.mqtt_topic` | `"sema/measurement"` | Publish topic |
| `publishers.mqtt_user` | `""` | User. Empty = `connect(clientId)` without credentials |
| `publishers.mqtt_pass` | `""` | Password |

- These keys live inside the **`publishers`** object of the JSON config, not at
  the root (`ConfigManager.cpp:158–163`). Changed with `PUT /api/v1/config`.
- **No endpoint or page** dedicated to MQTT: web doesn't expose these fields.
- The MQTT `clientId` is the publisher id: the fixed string `"mqtt"`.
- `mqtt_host` cannot carry scheme (`mqtt://`) nor TLS: it's a plain TCP socket,
  no `WiFiClientSecure`, so **no MQTT over TLS (8883)**.
- **Lazy connection**: on each `publish()` checks `mqtt.connected()`; if not,
  does `setServer()` + `connect()` right there. No reconnection loop or backoff:
  if broker is down, each measurement (every 10 s) attempts a connection, which
  can block the loop until client timeout.
- No `setCallback()`, no subscriptions, no `setKeepAlive()`: keepalive stays at
  PubSubClient default (**15 s**), protocol version **MQTT 3.1.1**.
- No Last Will, no configurable `cleanSession`, no configurable QoS.

### 2.1 QoS and Retain

Uses `mqtt.publish(topic, body)` overload (`MqttPublisher.cpp:59`), which in
PubSubClient is `publish(topic, payload, /*retained=*/false)`. Therefore:

| Property | Actual Value |
|----------|--------------|
| QoS | **0** (PubSubClient only implements QoS 0) |
| Retain | **false** |
| DUP / packet id | N/A (QoS 0) |

### 2.2 Published Payload

One message per measurement, JSON serialized with ArduinoJson in a **256 B** buffer:

```json
{
  "station_id": "",
  "sensor_id": "EXT",
  "channel_id": "temperature",
  "measurement": "temperature",
  "value": 23.4,
  "unit": "°C",
  "quality": "VALID",
  "sequence": 123,
  "timestamp": 1760000000
}
```

| Field | Source | Note |
|-------|--------|------|
| `station_id` | `Measurement::stationId` | Check producer: field exists in model; don't assume complete if driver/hook doesn't assign it |
| `sensor_id` | logical sensor id | e.g., `EXT`, `INT`, `co2` |
| `channel_id` | logical channel | usually the magnitude itself |
| `measurement` | canonical magnitude | `temperature`, `humidity`, `pressure`, `co2`, `pm25`, `wind_speed`, … |
| `value` | `float` | Raw sensor value (with `gain`'s `offset`/`SensorManager` calibration applied) |
| `unit` | base unit | `°C`, `%`, `hPa`, `lux`, `ppm`, `µg/m³`, `m/s`, `mm`, `V`, `W/m²` |
| `quality` | `qualityName(Quality)` | `VALID`, `INVALID`, `STALE`, `TIMEOUT`, `OUT_OF_RANGE`, `CALIBRATION_ERROR`, `COMMUNICATION_ERROR`, `SENSOR_DISCONNECTED` |
| `sequence` | monotonic counter per sensor | `0` on derived magnitudes and `clock` entry |
| `timestamp` | `Measurement::timestamp` | UTC epoch seconds from `nowEpoch()` — **UTC epoch**, not local. Without synced NTP falls back to `millis()/1000` |

The exact same JSON object —field by field— is also emitted by the measurement
stored in history, allowing correlation of MQTT with `/api/v1/history`.

## 3. HTTP Publisher (webhook)

Implementation: `src/core/publishers/HttpPublisher.cpp`, publisher id
`"webhook"`, configured by `publishers.webhook_url` (empty = disabled).

| Property | Actual Value |
|----------|--------------|
| Method | `POST` |
| `Content-Type` | `application/json` |
| Timeout | **2000 ms** (`http.setTimeout(2000)`, D-0010: short to avoid blocking) |
| Success | `code > 0 && code < 400` |
| Body | Identical to MQTT (§2.2), same field list |
| Retries | ❌ None |
| Auth | ❌ No auth headers sent (not even `X-API-Key`) |

Created without TLS (`http.begin(url_)`), so `https://` URLs aren't supported in
practice (only `http://`).

## 4. WebSocket

| Item | Value |
|------|-------|
| Served by | `HttpServer` with `::WebSocketsServer ws_{81}` (`HttpServer.hpp:94`), lib `links2004/WebSockets@^2.4.1` |
| Port | **81** (fixed, hardcoded; HTTP WebServer uses 80) |
| Path | Constructor takes no path (`WebSocketsServer(port, origin, protocol)`): **accepts handshake on any path**. Canonical URL is `ws://<ip>:81/` |
| Startup | `ws_.begin()` at end of `HttpServer::begin()`; `ws_.loop()` each `HttpServer::loop()` |
| Simultaneous clients | Max **5** (`WEBSOCKETS_SERVER_CLIENT_MAX`) |
| Input | ❌ No `setCallback`: incoming frames discarded (output-only channel) |
| Ping/pong | ❌ Not configured (library default) |

⚠️ **URL `ws://<ip>/ws` is WRONG**: no `/ws` route exists, and default WebSocket
client port (80) isn't correct either. Must use `ws://<ip>:81/`.

### 4.1 Emitted Message

`HttpServer::broadcastMeasurements()` (`HttpServer.cpp:143–164`) builds a
`DynamicJsonDocument(8192)` with **message type + `data` array** and sends via
`ws_.broadcastTXT()`:

```json
{
  "type": "measurements",
  "data": [
    { "sensor_id": "EXT", "channel_id": "temperature", "measurement": "temperature",
      "value": 23.4, "unit": "°C", "quality": "VALID", "sequence": 123 }
  ]
}
```

- Wrapper keys: **`type` + `data`** (not `measurements`).
- **Does NOT include** `timestamp` or `station_id`, unlike MQTT/webhook.
- Value goes **raw** (base unit), no imperial conversion.
- If `ws_.connectedClients() == 0`, method returns immediately: nothing
  serialized (explicit optimization).
- Frequency: matches `scheduler` — **every 10 s** alongside sensor reading.

⚠️ **No consumer in firmware:** the embedded dashboard (`onRoot`) **opens no
WebSocket** — no `new WebSocket(...)` in entire repo. The WS server listens on
port 81 as interface for external clients, but firmware itself doesn't use it.
Page `/` updates via polling `GET /api/v1/sensors` every **5 s**.

## 5. Flow Diagram

```mermaid
flowchart LR
    T["scheduler: sensors.read (10 s)"] --> R["SensorManager::readAll"]
    R --> M["Measurement (Modelo Canónico)"]
    M --> W["broadcastMeasurements → ws:81<br/>type=measurements + data[]"]
    M --> H["HistoryStore::append"]
    M --> PM["PublisherManager::publishAll"]
    PM --> WEB["HttpPublisher webhook<br/>POST JSON, timeout 2 s"]
    PM --> MQ["MqttPublisher<br/>QoS 0, retain=false"]
    M --> RE["RuleEngine::evaluate → EventLog"]
```

Each measurement follows **MEASURE → VALIDATE → PROCESS → STORE → PUBLISH**:
first broadcast via WebSocket, then stored in history, then published outward.

## 6. Pending and Limitations

| Topic | State |
|-------|-------|
| `station_id` in payloads | ⚠️ Field present but always empty (never assigned) |
| MQTT over TLS / cert auth | ❌ Not implemented (TCP only, user/pass) |
| QoS 1/2, retain, Last Will | ❌ Not implemented (QoS 0, retain false) |
| MQTT command reception (subscribe) | ❌ Not implemented |
| WebSocket command reception | ❌ Not implemented (no `setCallback`) |
| Webhook/MQTT retries/backoff | 🔄 `PublisherManager` re-queues with bounded RAM retries; no persistent recovery after reboot |
| On-change publication | ❌ Not implemented: fixed 10 s cadence only |
| ThingSpeak / Windy publishers | ⚙️ SEMA includes weather publishers in `WeatherPublishers.hpp`; effective availability depends on registering/configuring them, not just existing as classes |
| Endpoint/page to configure MQTT | ❌ Doesn't exist: only `PUT /api/v1/config` with `publishers` block |

---

## See Also

- [API-REST](API-REST.md) · [Configuration](Configuracion.md) · [Configuration Reference](Referencia-configuracion.md)
- [Connectivity and Network](Conectividad-y-red.md) · [Remote Communications](Comunicaciones-remotas.md)
- [Identity and States](Identidad-y-estados.md) · [Architecture](Arquitectura.md) · [Diagrams](Diagramas.md)