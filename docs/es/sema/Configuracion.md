---
tags:
  - sema
  - configuracion
---

# Configuración

> **Tipo:** Configuración | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

SEMA utiliza un documento JSON con `schema_version: 1`, administrado por
`base::ConfigManager` de ESP32-Base 0.14.1.

## 1. Persistencia

| Dato | Ubicación |
|---|---|
| Configuración | LittleFS `/config.json` |
| Contador de arranques | NVS namespace `sema`, clave `boots` |
| Eventos/alarmas | LittleFS `/events.jsonl` |
| Histórico | LittleFS/Flash/SD según `storage.backend` |

`storage.backend` no cambia la ubicación de `/config.json`: selecciona el backend del
**histórico**. `littlefs` y `flash` usan la API LittleFS interna; `sd` necesita una tarjeta
disponible.

## 2. Estructura

El objeto `Config` reúne:

| Sección | Contenido |
|---|---|
| `station` | ID y nombre |
| `network` | STA/AP, credenciales, hostname, mDNS e IP |
| `system` | Zona horaria, NTP, unidades, idioma, canal de update y datos de dominio |
| `storage` | Backend, retención, SD y CS |
| `security` | Claves, login, roles y clave pública OTA |
| `energy` | Pin de wake por lluvia |
| `publishers` | Webhook y MQTT |
| `sensors[]` | Catálogo de sensores |
| `rules[]` / `calibrations[]` | Alarmas y calibración |
| `gpio[]` / expansores | GPIO, RTC, ADC SPI, MCP23S17, shift y otros gestores |
| `modbus`, `can`, `lora`, `zigbee`, `ethernet` | Comunicaciones opcionales |
| `i2c_sda`, `i2c_scl` | Bus I²C compartido |

Las claves ausentes toman defaults al parsear; las desconocidas se ignoran. La referencia
clave por clave está en [Referencia de configuración](Referencia-configuracion.md).

## 3. Edición

| Vía | Alcance |
|---|---|
| Web `/config/*` | Secciones de red, sistema, seguridad, veleta, sensores y buses |
| `PUT /api/v1/config` | Documento completo |
| `POST /api/v1/config/<sección>` | Alcance específico del handler |
| `POST /api/v1/backup` | Restauración por el camino transaccional |
| `POST /api/v1/security/keys` | Alta/baja de claves adicionales |

La autenticación depende del handler y del rol requerido. OTA exige clave/rol apropiado;
no basta una cookie cuando el handler llama a `authorized()` explícitamente.

## 4. Aplicación transaccional y migración

```text
JSON → parseInto → migración de esquema si corresponde → validate
     → backup en RAM → apply → save en LittleFS
     → OK o rollback de la copia anterior
```

`ConfigManager::migrate()` está implementado. La sobrecarga
`applyJson(json, &error)` permite informar el motivo de rechazo. Una configuración de
esquema anterior soportado no debe tratarse como inválida solo por tener otro número.

La transacción protege la copia en RAM ante fallo de validación/persistencia. No sustituye
un backup externo ni una prueba de reinicio.

## 5. Aplicación en caliente y reinicio

`SemaCore` ofrece `applySensors`, `applyRules`, `applyCalibrations`, `applyGpio`,
`applyPublishers`, `applyShift` y métodos condicionales para RTC, ADC SPI, expansiones y
buses. Los handlers reutilizan esos métodos según su alcance.

| Cambio | Aplicación |
|---|---|
| Reglas/calibraciones/publicadores | Caliente mediante `apply*` |
| Sensores y derivadas | Caliente al reconstruir el catálogo |
| Claves de seguridad | Se leen en las comprobaciones siguientes |
| `storage.retention_days` | Lo usa la poda programada |
| `storage.backend` | Selecciona el backend en setup/configuración; verificar el punto de aplicación antes de cambiar de medio |
| Red, SD y pines de perfil | Puede requerir reinicio o quedar bloqueado por `SEMA_PINS_FROM_FILE=1` |
| Flags `SEMA_USE_*`, board, versión | Recompilación |

No asumas que un endpoint parcial acepta todas las claves del documento completo. La UI y
el handler concreto determinan qué campos se editan.

## 6. Pines fijos

Con `SEMA_PINS_FROM_FILE=1`, `ConfigManager::applyHwProfile()` impone los pines del perfil
para los recursos cubiertos. La configuración web no debe presentarse como forma de
redefinir una PCB fija. Con `=0`, la configuración modular sigue limitada por GPIO válidos,
periféricos del SoC y conflictos eléctricos.

`config_master.h` concentra las definiciones y validaciones de compilación;
`HwProfile.hpp` exporta el puente `SEMA_*` → `BASE_*`.

## 7. Histórico y seguridad

Ejemplo de almacenamiento interno:

```json
"storage": {
  "backend": "littlefs",
  "retention_days": 30,
  "sd_enabled": false,
  "sd_cs": 4
}
```

Ejemplo de roles y OTA (valores ilustrativos, no credenciales reales):

```json
"security": {
  "api_key": "cambiar-admin",
  "extra_keys": "{\"lectura\":\"cambiar-lectura\"}",
  "roles": "{\"lectura\":\"viewer\"}",
  "otaPubKey": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"
}
```

No publiques el JSON completo sin revisar secretos: configuración y backups pueden incluir
claves Wi-Fi, API, MQTT y contraseñas.

## 8. Diagnóstico

```bash
curl -H "X-API-Key: <clave>" http://sema-001.local/api/v1/config
curl http://sema-001.local/api/v1/system
curl http://sema-001.local/api/v1/diagnostics
```

Antes de guardar: validá JSON, rol, board y backend. Después: comprobá persistencia con una
lectura y, cuando el cambio lo requiera, reinicio controlado.

## Ver también

- [Referencia de configuración](Referencia-configuracion.md)
- [Variables modificables](Variables-modificables.md) · [CONFIG_MASTER](CONFIG_MASTER.md)
- [Almacenamiento e histórico](Almacenamiento-e-historico.md) · [Seguridad](Seguridad.md)
