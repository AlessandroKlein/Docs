---
tags:
  - sema
  - almacenamiento
  - historico
---

# Almacenamiento e histórico

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

La implementación pertenece a ESP32-Base 0.14.1 (`ConfigManager`, `NvsStore`,
`HistoryStore`, `EventLog`). SEMA aporta las mediciones y la configuración del dominio.

## 1. Medios y usos

| Medio | Contenido | Persistencia |
|---|---|---|
| NVS (`Preferences`) | Contador `boots` y valores pequeños | Sobrevive al reinicio |
| LittleFS | `/config.json`, `/events.jsonl` e histórico interno | Sobrevive al reinicio |
| microSD SPI | Histórico cuando `storage.backend="sd"` | Sobrevive si la tarjeta está disponible |
| RAM | Mediciones del ciclo, estado volátil y acumulados no persistidos | Se pierde al reiniciar |

`HistoryStore::Backend` ofrece `LittleFS`, `Flash` y `SD`. En esta versión, los selectores
internos `littlefs` y `flash` escriben mediante la API LittleFS; `sd` utiliza `SD`.
`hasStorage()` permite los backends internos y exige una SD habilitada para el backend SD.

## 2. Selección del histórico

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

| `storage.backend` | Destino |
|---|---|
| `littlefs` | `/history.jsonl` y `/history.jsonl.agg` en LittleFS |
| `flash` | Los mismos archivos mediante LittleFS interno |
| `sd` | Los mismos nombres en microSD; requiere montaje correcto |

Por tanto, **el histórico sí puede vivir en la memoria interna sin microSD**. Para usar
SD, `sd_enabled` y `sd_cs` controlan el montaje. El cambio de almacenamiento físico se
verifica después de aplicar/reiniciar según el camino de configuración; no se presupone
que copie datos entre backends.

Antes de OTA, Base puede respaldar en SD los archivos de histórico interno cuando la SD
está habilitada y el backend activo no es SD. Ese respaldo no sustituye una exportación
periódica.

## 3. Configuración y eventos

`ConfigManager::save()` escribe `/config.json` completo. La migración de esquema y el
rollback pertenecen a `ConfigManager`; NVS no almacena el JSON grande.

`EventLog` conserva eventos/alarmas en `/events.jsonl`, mantiene una cola acotada en RAM y
rota el archivo. La web se sirve desde PROGMEM y no depende de subir assets a LittleFS.

## 4. Formato JSONL

Cada medición ocupa una línea:

```json
{"ts":1720000000,"sensor":"EXT","channel":"temperature","measurement":"temperature","value":23.4,"unit":"degC","quality":"VALID","seq":123}
```

| Campo | Significado |
|---|---|
| `ts` | Época UTC; puede reflejar uptime hasta sincronizar hora |
| `sensor` / `channel` | Identidad lógica del sensor y canal |
| `measurement` | Magnitud canónica |
| `value` / `unit` | Valor calibrado y unidad |
| `quality` | Calidad de la medición |
| `seq` | Secuencia del productor |

No hay array contenedor: el archivo es JSON Lines.

## 5. Límites y mantenimiento

| Mecanismo | Comportamiento |
|---|---|
| Máximo | 10 000 entradas por defecto (`setMaxEntries` permite cambiarlo por código) |
| Rotación | Al llegar al máximo, conserva la mitad más reciente |
| Retención | `retention_days × 86400` segundos |
| Poda | `history.prune` programado cada hora |
| Agregación | `aggregate(bucketSeconds, cutoffEpoch)` conserva recientes y promedia datos antiguos por bucket |
| Agregados | `/history.jsonl.agg`, consultables como serie agregada |

La retención funciona también sin SD cuando el backend es interno. Las operaciones leen
y reescriben archivos completos en rotación/agregación; el tamaño máximo limita el costo,
pero no elimina la latencia ni el desgaste de la memoria interna.

## 6. API del histórico

```http
GET /api/v1/history?limit=50&series=recent&format=json
```

| Parámetro | Valores |
|---|---|
| `limit` | 1…3000; default 50 |
| `series` | `recent` o `aggregated` |
| `format` | `json` o `csv` |

El CSV usa columnas `ts,sensor,channel,measurement,value,unit,quality,seq`. En modo demo
se generan datos sintéticos en lugar de leer el archivo.

Ejemplos:

```bash
curl "http://sema-001.local/api/v1/history?limit=100"
curl "http://sema-001.local/api/v1/history?limit=3000&format=csv" -o sema_history.csv
curl "http://sema-001.local/api/v1/history?series=aggregated&limit=100"
```

## 7. Reinicio, backup y borrado

| Dato | Al reiniciar |
|---|---|
| Configuración y `boots` | Se conservan |
| Eventos/alarmas persistidos | Se recargan desde LittleFS |
| Histórico | Se conserva en el backend disponible |
| Mediciones del último ciclo | Se pierden |
| Acumulados solo en RAM | Se reinicializan |
| `HistoryStore::count_` | Se recalcula según el archivo/backend |

Un backup de configuración no incluye todo el histórico. Exportá CSV o copiá los archivos
del medio correspondiente. El borrado de flash elimina configuración, eventos e histórico
interno; no es una operación de mantenimiento rutinaria.

## 8. Consideraciones de desgaste

- Configuración y rotaciones reescriben archivos completos.
- El histórico interno agrega escrituras frecuentes a la misma memoria que eventos/config.
- SD reduce el desgaste de la flash interna, pero necesita hardware confiable y manejo de
  ausencia/corrupción.
- Elegí `retention_days` y frecuencia de lectura según capacidad real; no uses cálculos de
  versiones anteriores como garantía de duración.

## Ver también

- [Configuración](Configuracion.md) · [Backup y restauración](Backup-y-restauracion.md)
- [API REST](API-REST.md) · [Diagnóstico y salud](Diagnostico-y-salud.md)
- [ADR 0006](adr/0006-almacenamiento-por-capas-y-retencion.md)
