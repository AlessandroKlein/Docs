---
tags:
  - invernadero
  - ota
---

# OTA y actualización

> **Tipo:** Embebidos | **Estado:** Estable | **Fecha:** 2026-10-02

## 1. Actualización OTA

- ArduinoOTA (hostname configurado, por defecto `invernadero`).
- Doble partición (app0/app1) → rollback automático si el firmware nuevo no arranca.
- Al finalizar se confirma (`esp_ota_mark_app_valid_cancel_rollback`).

## 2. Tabla de particiones

| Archivo | Flash | app0/app1 | SPIFFS |
|---------|-------|-----------|--------|
| `default.csv` | 4 MB | 1,25 MB c/u | 1,375 MB |
| `default_8MB.csv` | 8 MB | 3,19 MB c/u | 1,5 MB |
| `default_16MB.csv` | 16 MB | 6,25 MB c/u | 3,375 MB |

Por defecto: `default_8MB.csv` (8 MB).

## 3. Manifest de firmware

`firmware_manifest.json` (alojado en GitHub):

```json
{
  "project": "Invernadero",
  "channel": "stable",
  "version": "3.29.0",
  "firmware_url": "https://.../firmware.bin",
  "sha256": "...",
  "hardware_profile": "ESP32-GH-V1",
  "config_schema": 2
}
```

## 4. Canales

`stable` (default), `beta`, `development`.

## 5. Proceso de rollback

```text
Descarga → Verificación SHA-256 → Instalación → Reinicio →
Boot de prueba → Health Check → OK=CONFIRMAR / ERROR=ROLLBACK
```

### 5.1 Rollback manual vía UI

Desde la página **OTA** (`/ota` o `/api/v1/ota/status`):
1. El botón "Rollback" abre un modal de confirmación.
2. Al confirmar: `POST /api/v1/ota/rollback` → `esp_ota_set_boot_partition(next)` → reinicio.
3. El dispositivo arranca en la partición anterior.

### 5.2 Rollback automático en fallo de arranque

Si el firmware nuevo falla 3 veces consecutivas en el health check (configurable), el
watchdog o el health monitor disparan el rollback automático marcando la partición
actual como inválida y reiniciando.

## 6. OTA desde el servidor central

1. Subir `.bin` (`POST /api/v1/firmware/upload`), calcula SHA-256.
2. Actualizar (`POST /api/v1/devices/{id}/ota`) → comando MQTT.
3. El ESP32 descarga, verifica SHA-256 e instala sin perder NVS ni SPIFFS.

## 7. OTA por Ethernet (W5500) — resuelto en v3.16.0

| Caso | Implementación | Estado |
|------|----------------|--------|
| HTTP sobre WiFi | GET manual sobre `Client*` | ✅ |
| HTTP sobre Ethernet (W5500) | GET manual sobre `Client*` | ✅ v3.16.0 |
| HTTPS sobre WiFi | `HTTPClient` + `WiFiClientSecure` | ✅ |
| HTTPS sobre Ethernet | requiere TLS (W5500lwIP / ETH nativo) | ❌ pendiente |

Soporta `Content-Length` y `Transfer-Encoding: chunked` (necesario para servidores
como GitHub/S3).

> El bloqueo histórico era solo de `HTTPClient` (acepta únicamente `WiFiClient`),
> no de `Update`. Ver `docs/MEJORAS.md` §10.

## 8. Nuevos endpoints OTA (v3.30.0+)

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/api/v1/ota/rollback` | POST | Rollback a partición anterior (requiere auth) |
| `/api/v1/ota/check` | GET | Verifica actualizaciones en GitHub/releases o URL configurada (`otaCheckUrl`) |
| `/api/v1/ota/download` | GET | Stream firmware binario con soporte `Range` (resume) |
| `/api/v1/ota/status` | GET | Info de particiones: running/next/otadata con estados (valid/pending/invalid) |

### 8.1 Verificar actualizaciones (`/ota/check`)

```bash
curl -H "X-Auth-Token: <token>" http://<IP>/api/v1/ota/check
```

Respuesta:
```json
{
  "current_version": "3.29.0",
  "latest_version": "3.30.0",
  "update_available": true,
  "firmware_url": "https://github.com/.../firmware.bin",
  "release_notes": "Novedades...",
  "published_at": "2026-12-01T12:00:00Z"
}
```

URL configurable en `SystemConfig.otaCheckUrl` (default: GitHub releases API).

### 8.2 Descargar firmware (`/ota/download`)

```bash
curl -H "X-Auth-Token: <token>" \
  "http://<IP>/api/v1/ota/download?url=https://.../firmware.bin&sha256=abc123..."
```

- Soporte `Range` header para descargas reanudables.
- Verificación SHA-256 opcional pero recomendada.

### 8.3 Estado de particiones (`/ota/status`)

```bash
curl -H "X-Auth-Token: <token>" http://<IP>/api/v1/ota/status
```

Respuesta:
```json
{
  "running": { "label": "app0", "address": 0x10000, "size": 6553600, "state": "valid" },
  "next_update": { "label": "app1", "address": 0x650000, "size": 6553600, "state": "pending_verify" },
  "otadata": { "address": 0xE000, "size": 8192 },
  "current_version": "3.29.0"
}
```

Estados: `new`, `pending_verify`, `valid`, `invalid`, `aborted`, `undefined`.

## 9. UI Web para OTA

La página `/ota` incluye:
- Versión actual y canal
- Estado de particiones (visual)
- Botón "Verificar actualizaciones" → consulta GitHub
- Botón "Descargar e instalar" → progreso streaming
- Botón "Rollback" con confirmación modal
- Notas de la versión disponible

Accesible también en modo AP (`192.168.4.1/ota`).

## 6. OTA desde el servidor central

1. Subir `.bin` (`POST /api/v1/firmware/upload`), calcula SHA-256.
2. Actualizar (`POST /api/v1/devices/{id}/ota`) → comando MQTT.
3. El ESP32 descarga, verifica SHA-256 e instala sin perder NVS ni SPIFFS.

## 7. OTA por Ethernet (W5500) — resuelto en v3.16.0

`Update.h` es **agnóstico al origen del stream**: recibe bytes por
`Update.write()` desde cualquier `Client`. Por eso `OtaManager::applyFromUrl()`
hace un **GET HTTP manual** sobre el `Client*` activo (WiFi **o** `EthernetClient`)
y escribe el binario en la partición OTA.

| Caso | Implementación | Estado |
|------|----------------|--------|
| HTTP sobre WiFi | GET manual sobre `Client*` | ✅ |
| HTTP sobre Ethernet (W5500) | GET manual sobre `Client*` | ✅ v3.16.0 |
| HTTPS sobre WiFi | `HTTPClient` + `WiFiClientSecure` | ✅ |
| HTTPS sobre Ethernet | requiere TLS (W5500lwIP / ETH nativo) | ❌ pendiente |

Soporta `Content-Length` y `Transfer-Encoding: chunked` (necesario para servidores
como GitHub/S3).

> El bloqueo histórico era solo de `HTTPClient` (acepta únicamente `WiFiClient`),
> no de `Update`. Ver `docs/MEJORAS.md` §10.
