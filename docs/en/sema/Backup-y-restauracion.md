---
tags:
  - sema
  - configuration
  - backup
---

# Backup and restoration

> **Type:** Guide | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

SEMA exposes a **self-describing** backup of the configuration in
`GET /api/v1/backup` and restores it with `POST /api/v1/backup` (which uses the same
handler than `PUT /api/v1/config`, `onConfigPut()`). This page documents your
exact format, what goes in and what doesn't, and how to migrate the settings to another
team.

---

## 1. How it works

| Operation | Endpoint | Handler | Auth |
|-----------|----------|---------|------|
| Download | `GET /api/v1/backup` | `onBackup()` (`HttpServer.cpp:1375-1399`) | `webAuthed()` (session or `X-API-Key`) |
| Restore | `POST /api/v1/backup` (body JSON) | `onConfigPut()` (`HttpServer.cpp:1861-1898`) | `webAuthed()` |

`onBackup()` serializes the entire configuration with `toJson()`, re-serializes it
parse and adds four metadata fields:

```text
{"backup_format":"sema-backup", "backup_version":1, "firmware":"1.117.0", "timestamp":<segundos de uptime>, ...config completa...}
```

| Field | Actual value | Used when restoring |
|-------|------------|---------------------|
| `backup_format` | `"sema-backup"` (fixed) | ❌ It is ignored |
| `backup_version` | `1` (fixed) | ❌ It is ignored |
| `firmware` | Version that generated the backup (`SEMA_FW_VERSION`) | ❌ It is ignored |
| `timestamp` | `millis()/1000`: **seconds since boot**, not Unix epoch | ❌ It is ignored |

!!! warning "`timestamp` is not a date"
    The field is calculated with `millis()/1000` (`HttpServer.cpp:1395`), so okay
    zero after each reboot and grows with uptime. It is not used to date the backup:
    put the date in the file name when saving it.

There is no page or button for backup on the embedded web: the only way
is the API (`GET`/`POST /api/v1/backup`).

## 2. What is included and what is not

### 2.1 Includes

- **All** configuration keys: `schema_version`, `station`,
  `network`, `system`, `storage`, `security`, `energy`, `publishers`, `sensors[]`,
  `rules[]`, `calibrations[]`, `gpio[]`, `mcp23s17_cs`, `mcp23s17_pins`,
  `shift_registers[]`, `spi_expanders[]`, `modbus`, `can`, `lora`, `zigbee`,
  `ethernet`, `i2c_sda`, `i2c_scl`.
- **Secrets made clear**: `security.api_key`, `security.server_key`,
  `security.extra_keys`, `security.password`, `network.password`,
  `publishers.mqtt_pass`. Same as `GET /api/v1/config`, there is no masking.

### 2.2 Does not include

| Element | Where do you live | How to support it |
|----------|-----------|------------------|
| Measurement history | MicroSD (`HistoryStore`, `SD.open`) | Copy CSV/adds from SD |
| Events and alarms | LittleFS, partition `spiffs` (`EventLog`) | Flash/read the partition, or export by `/api/v1/events` |
| Reboot counter | NVS, key `boots` | Not applicable |
| Measurements in progress and status of buses | RAM | Not applicable |
| Energy profile (`EnergyProfile`) | RAM (`PowerManager`), not persisted | Not applicable |
| Central Server Configuration | Outside SEMA | Not applicable |

> `POST /api/v1/backup` restores **config only**. A restored computer
> It is left without history or events: it is local data of the device, not configuration.

## 3. File structure

Verified example (configure cut: in a real backup all the keys of
[Configuration reference](Referencia-configuracion.md) §1):

```json
{
  "backup_format": "sema-backup",
  "backup_version": 1,
  "firmware": "1.117.0",
  "timestamp": 38421,
  "schema_version": 1,
  "station": { "id": "SEMA-001", "name": "Estación Norte" },
  "network": {
    "mode": "STA", "ssid": "MiRed", "password": "clave-wifi",
    "hostname": "sema-001", "mdns": true,
    "ip": "", "gateway": "", "subnet": "", "dns": ""
  },
  "system": {
    "timezone": "America/Argentina/Buenos_Aires", "ntp_server": "pool.ntp.org",
    "log_level": "INFO", "units": "metric", "lang": "es", "altitude": 25.0,
    "wind_north_offset": 0.0, "wind_direction_pin": 34, "wind_rpull": 10000.0,
    "wind_resistors": [33000.0, 8200.0, 1000.0, 2200.0, 3900.0, 16000.0, 120000.0, 64900.0]
  },
  "storage": { "backend": "littlefs", "retention_days": 30, "sd_enabled": true, "sd_cs": 4 },
  "security": {
    "api_key": "clave-web-local", "server_key": "clave-servidor-central",
    "username": "admin", "password": "clave-login",
    "extra_keys": "{\"Cliente 1\":\"2f9c1d4b7a0e83561cb2f47a9de01357\"}"
  },
  "energy": { "rain_pin": 4 },
  "publishers": {
    "webhook_url": "https://example.com/hook", "mqtt_host": "broker.local",
    "mqtt_port": 1883, "mqtt_topic": "sema/measurement",
    "mqtt_user": "sema", "mqtt_pass": "clave-mqtt"
  },
  "sensors": [
    { "id": "EXT", "model": "BME280", "enabled": true, "address": 0, "rom": "",
      "sda": 21, "scl": 22, "bus": 0, "uart": 0, "uart_port": 0, "pin": 0,
      "rx": 0, "tx": 0, "channel": "", "unit": "", "scale": 1.0, "offset": 0.0 }
  ],
  "rules": [
    { "name": "high_temp", "sensor_id": "EXT", "channel_id": "temperature", "op": "gt", "value": 40.0 }
  ],
  "calibrations": [
    { "sensor_id": "EXT", "channel_id": "temperature", "gain": 1.0, "offset": -0.5,
      "has_range": true, "min": -40.0, "max": 85.0 }
  ],
  "gpio": [
    { "id": "relay", "pin": 26, "mode": "output", "initial": 0, "expander_addr": 0 }
  ],
  "mcp23s17_cs": 0,
  "mcp23s17_pins": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
  "shift_registers": [],
  "spi_expanders": [],
  "modbus": {
    "enabled": true, "rx": 16, "tx": 17, "de_re": 18, "uart": 0, "uart_port": 0,
    "baud": 9600, "slave_id": 1, "register": 0, "count": 4
  },
  "can": { "enabled": true, "tx": 5, "rx": 4, "speed": 500000 },
  "lora": {
    "enabled": true, "cs": 10, "rst": 32, "dio1": 26, "busy": 27,
    "frequency": 915.0, "bandwidth": 125.0, "spreading": 7, "coding_rate": 5, "tx_power": 14
  },
  "zigbee": { "enabled": false, "rx": 18, "tx": 19, "uart": 0, "uart_port": 0, "baud": 115200 },
  "ethernet": {
    "enabled": true, "mdc": 23, "mdio": 18, "phy_addr": 1, "power": -1,
    "cs": 5, "rst": -1, "irq": 4, "sck": 18, "miso": 19, "mosi": 21
  },
  "i2c_sda": 21,
  "i2c_scl": 22
}
```

## 4. Procedure: download and restore

### 4.1 Download

```bash
curl -s http://sema-001.local/api/v1/backup \
  -H "X-API-Key: <api_key>" \
  -o "sema-backup_SEMA-001_2026-10-08.json"
```

With web login (cookie) it also works, because `GET /api/v1/backup` uses
`webAuthed()`:

```bash
curl -s -c cookies.txt -X POST http://sema-001.local/login \
  -d "username=admin&password=<clave-login>"
curl -s -b cookies.txt http://sema-001.local/api/v1/backup -o backup.json
```

### 4.2 Restore

```bash
curl -X POST http://sema-001.local/api/v1/backup \
  -H "X-API-Key: <api_key>" \
  -H "Content-Type: application/json" \
  --data-binary @sema-backup_SEMA-001_2026-10-08.json
# → {"ok":true}  |  400 {"error":"invalid config"}
```

Recommended sequence:

```text
1. GET /api/v1/backup del equipo origen (guardar el archivo)
2. Revisar/editar el JSON: station.id, station.name, pines, sd_cs, claves
3. Enviar el archivo con POST /api/v1/backup
4. POST /api/v1/restart           ← aplica red, SD, NTP y wake por lluvia
5. Verificar con GET /api/v1/config y GET /api/v1/system
6. Comprobar sensores (GET /api/v1/sensors) y SD (GET /api/v1/system → history_available)
```

!!! danger "Restoring is replacing, not mixing"
`POST /api/v1/backup` parses the body **from scratch**: any missing key returns
    to its default and any absent array remains **empty** (and with empty arrays
    the default catalogs of `sensors[]`, `rules[]` and
    `calibrations[]`). Sending a partial JSON is not a "patch": it is a replacement
    total. For specific changes, use `PUT /api/v1/config` over the complete JSON
    or partial endpoints.

### 4.3 What applies when restoring

Same as `PUT /api/v1/config` (see [Configuration](Configuracion.md) §5):
Sensors, rules, calibrations, GPIOs, publishers and buses are re-applied in
hot; **network, microSD, time zone/NTP and `energy.rain_pin` require
reboot**, hence step 4 of the procedure.

## 5. Compatibility between versions and schema changes

| Case | Behavior |
|------|----------------|
| `schema_version` different from `1` | ❌ The **complete** config is rejected and the computer starts with defaults; no migration (`ConfigManager::validate()`) |
| `backup_version` distinct | ✅ It is ignored: it is not validated or compared |
| Unknown keys in file | ✅ They are ignored (ArduinoJson only reads the ones it knows) |
| Missing keys | ⚠️ They return to their default: restoring an old backup can reset new keys to their factory value |
| `station.id` empty or absent | ❌ Invalid config (`400 invalid config`) |
| Order of keys | ✅ Irrelevant |
| Different plate | ⚠️ The backup pins are those of the source device (see §6) |

There is no backup version number to increment and no verification of
provenance: a file from another installation is accepted as is.

## 6. Migrate settings to another computer

1. **Same firmware/model**: the document is the same, but it is advisable that the
   version is not radically different (absent keys take defaults).
2. **Check the pins according to the destination board**:
   - `esp32doit-devkit-v1` (4 MB) and `esp32-s3-devkitc-1` (8 MB) have
     `SEMA_PINS_FROM_FILE=0`: backup pins are respected.
   - `esp32-wroom-32u` (16 MB) has `SEMA_PINS_FROM_FILE=1`: `applyHwProfile()`
     **overwrites** the pins of `can`, `modbus`, `zigbee`, `lora` and `ethernet`
     with those of `HwProfile.hpp` (`ConfigManager.cpp:13-41`) and those of the backup
     discarded for those buses.
   - `sd_cs` and sensor pins depend on the actual wiring of each device.
3. **Change identity**: if the two computers are on the same network or
   publish to the same server, put `station.id` and `station.name` different to
   do not mix telemetry.
4. **Rotate credentials if the source computer is still in service**: the backup copies
   `api_key`, `server_key`, `extra_keys` and `password`; two teams with the same
   key share configuration power.
5. **Check `network.*`**: a repeated `hostname` breaks the mDNS; a static IP
   repeated breaks the network.
6. **Restore, reboot and verify** (§4.2).
7. **Do not wait for historical data**: the history (SD) and the events (LittleFS)
   They do not travel in the backup.

## 7. Verification after a restore

| Checkup | How |
|---------|------|
| Applied config | `GET /api/v1/config` and compare with the restored file |
| Identity | `GET /api/v1/status` → `station`, `name`, `firmware` |
| Network | `GET /api/v1/network` → `mode`, `connected`, `ip` |
| Sensors | `GET /api/v1/sensors` → each expected sensor present and `healthy` |
| Rules and alarms | `GET /api/v1/alarms` after causing a value outside the threshold |
| Publishers | Publish a test measurement and verify webhook/MQTT |
| MicroSD | `GET /api/v1/system` → `sd_enabled` and `history_available` |
| GPIO | `GET /api/v1/gpio` and test `POST /api/v1/gpio` on a relay |

---

## See also

- [Configuration](Configuracion.md) · [Configuration Reference](Referencia-configuracion.md)
- [Modifiable variables](Variables-modificables.md) · [Security](Seguridad.md)
- [OTA and update](OTA-y-Actualizacion.md) · [Storage and history](Almacenamiento-e-historico.md)
