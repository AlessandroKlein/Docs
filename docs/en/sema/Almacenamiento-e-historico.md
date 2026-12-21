---
tags:
  - sema
  - storage
  - history
---

# Storage and history

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

The implementation belongs to ESP32-Base 0.14.1 (`ConfigManager`, `NvsStore`,
`HistoryStore`, `EventLog`). SEMA contributes the measurements and domain
configuration.

## 1. Media and uses

| Medium | Content | Persistence |
|---|---|---|
| NVS (`Preferences`) | `boots` counter and small values | Survives reboot |
| LittleFS | `/config.json`, `/events.jsonl` and internal history | Survives reboot |
| microSD SPI | History when `storage.backend="sd"` | Survives if card is available |
| RAM | Cycle measurements, volatile state and non‑persisted accumulators | Lost on reboot |

`HistoryStore::Backend` offers `LittleFS`, `Flash` and `SD`. In this version, the
internal selectors `littlefs` and `flash` write via the LittleFS API; `sd` uses
`SD`. `hasStorage()` allows internal backends and requires an enabled SD for the
SD backend.

## 2. History selection

```json
{
  "storage": {
    "backend": "littlefs",
    "retention_days": 30,
    "sd_enabled": false,
    "sd_cs": 4
  }
}
```

| `storage.backend` | Destination |
|---|---|
| `littlefs` | `/history.jsonl` and `/history.jsonl.agg` on LittleFS |
| `flash` | Same files via internal LittleFS |
| `sd` | Same names on microSD; requires correct mount |

Therefore, **history can live in internal memory without microSD**. To use SD,
`sd_enabled` and `sd_cs` control the mount. The physical storage change is
verified after apply/reboot per the configuration path; it is not assumed to
copy data between backends.

Before OTA, Base can back up internal history files to SD when SD is enabled
and the active backend is not SD. That backup does not replace a periodic
export.

## 3. Configuration and events

`ConfigManager::save()` writes the full `/config.json`. Schema migration and
rollback belong to `ConfigManager`; NVS does not store the large JSON.

`EventLog` keeps events/alarms in `/events.jsonl`, maintains a bounded queue in
RAM and rotates the file. The web UI is served from PROGMEM and does not depend
on uploading assets to LittleFS.

## 4. JSONL format

Each measurement occupies one line:

```json
{"ts":1720000000,"sensor":"EXT","channel":"temperature","measurement":"temperature","value":23.4,"unit":"degC","quality":"VALID","seq":123}
```

| Field | Meaning |
|---|---|
| `ts` | UTC epoch; may reflect uptime until time sync |
| `sensor` / `channel` | Logical sensor identity and channel |
| `measurement` | Canonical magnitude |
| `value` / `unit` | Calibrated value and unit |
| `quality` | Measurement quality |
| `seq` | Producer sequence |

There is no enclosing array: the file is JSON Lines.

## 5. Limits and maintenance

| Mechanism | Behavior |
|---|---|
| Maximum | 10,000 entries by default (`setMaxEntries` allows changing via code) |
| Rotation | When maximum is reached, keeps the most recent half |
| Retention | `retention_days × 86400` seconds |
| Pruning | `history.prune` scheduled hourly |
| Aggregation | `aggregate(bucketSeconds, cutoffEpoch)` keeps recent data and averages old data per bucket |
| Aggregates | `/history.jsonl.agg`, queryable as aggregated series |

Retention also works without SD when the backend is internal. Operations read
and rewrite whole files on rotation/aggregation; the maximum size bounds the
cost, but does not eliminate latency or internal flash wear.

## 6. History API

```http
GET /api/v1/history?limit=50&series=recent&format=json
```

| Parameter | Values |
|---|---|
| `limit` | 1…3000; default 50 |
| `series` | `recent` or `aggregated` |
| `format` | `json` or `csv` |

CSV uses columns `ts,sensor,channel,measurement,value,unit,quality,seq`. In demo
mode synthetic data is generated instead of reading the file.

Examples:

```bash
curl "http://sema-001.local/api/v1/history?limit=100"
curl "http://sema-001.local/api/v1/history?limit=3000&format=csv" -o sema_history.csv
curl "http://sema-001.local/api/v1/history?series=aggregated&limit=100"
```

## 7. Reboot, backup and wipe

| Data | On reboot |
|---|---|
| Configuration and `boots` | Preserved |
| Persisted events/alarms | Reloaded from LittleFS |
| History | Preserved in the available backend |
| Last cycle measurements | Lost |
| RAM‑only accumulators | Re‑initialized |
| `HistoryStore::count_` | Recomputed from the file/backend |

A config backup does not include the full history. Export CSV or copy the files
from the corresponding medium. Flash erase removes configuration, events and
internal history; it is not a routine maintenance operation.

## 8. Wear considerations

- Configuration and rotations rewrite whole files.
- Internal history adds frequent writes to the same flash as events/config.
- SD reduces internal flash wear, but requires reliable hardware and handling
  of absence/corruption.
- Choose `retention_days` and read frequency based on real capacity; do not
  treat calculations from previous versions as a lifetime guarantee.

## See also

- [Configuration](Configuracion.md) · [Backup and restore](Backup-y-restauracion.md)
- [REST API](API-REST.md) · [Diagnostics and health](Diagnostico-y-salud.md)
- [ADR 0006](adr/0006-almacenamiento-por-capas-y-retencion.md)
