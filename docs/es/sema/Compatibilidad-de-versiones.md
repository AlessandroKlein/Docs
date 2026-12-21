---
tags:
  - sema
  - versiones
  - compatibilidad
---

# Compatibilidad de versiones

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

## 1. Matriz SEMA ↔ ESP32-Base

| SEMA | ESP32-Base | Consumo | Resultado documentado |
|---|---|---|---|
| **1.117.0** | **0.14.1** | `https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1` | Integración SEMA↔Base y tres suites compilados/enlazados; ejecución en hardware no realizada |
| 1.116.0 | 0.12.0 | Histórico | SensorFactory universal, ForecastEngine y DerivedCalculator ampliados |
| 1.115.0 | 0.12.0 | Histórico | RBAC, OTA ECDSA, deep sleep e histórico multi-backend |

Para producción no se usa una ruta local ni la rama `main`. La versión de Base vive en
`library.json`; la versión del firmware vive en el consumidor.

## 2. Cuatro números del firmware

`include/core/Version.hpp` define:

| Constante | Valor | Significado |
|---|---|---|
| `SEMA_FW_VERSION` | `"1.117.0"` | Versión SemVer del firmware |
| `SEMA_HW_VERSION` | `"rev0"` | Revisión de hardware |
| `SEMA_CONFIG_SCHEMA_VERSION` | `1` | Esquema JSON |
| `SEMA_PROTOCOL_VERSION` | `1` | Protocolo con servidor central |

El header exporta esos valores a `BASE_FW_VERSION`, `BASE_HW_VERSION`,
`BASE_CONFIG_SCHEMA_VERSION` y `BASE_PROTOCOL_VERSION`. Los diez entornos repiten
`SEMA_FW_VERSION` en build flags y deben mantenerse sincronizados.

## 3. Configuración y migración

`base::ConfigManager` proporciona `load()`, `save()`, `apply()`, `applyJson()` y
`migrate()`. La configuración se conserva en LittleFS `/config.json`; NVS se utiliza
para valores pequeños como el contador de arranques.

| Entrada | Comportamiento |
|---|---|
| Esquema actual | Valida y aplica |
| Esquema anterior soportado | `migrate()` actualiza antes de validar |
| Esquema incompatible | Se informa error; no se sustituye silenciosamente una aplicación válida |
| Claves desconocidas | El lector JSON las ignora |
| Error al persistir | La aplicación transaccional conserva/restaura la configuración anterior |

`system.updateChannel` y `/api/v1/update/check` reconocen canales de actualización. La
respuesta del chequeo no equivale a una verificación criptográfica del artefacto; OTA
usa SHA-256 y, cuando se configura, firma ECDSA/P-256.

## 4. Backups

`GET /api/v1/backup` devuelve configuración y metadatos; `POST /api/v1/backup` restaura
por el mismo camino transaccional de configuración.

- `backup_version` describe el formato de backup, no el esquema de configuración.
- `firmware` es trazabilidad del equipo que exportó.
- Las claves de seguridad y red viajan en claro: protegé el archivo.
- Histórico y eventos no se sustituyen por un backup de configuración.
- En pines fijos (`SEMA_PINS_FROM_FILE=1`), el perfil vuelve a imponer sus asignaciones.

## 5. OTA y compatibilidad de artefactos

Controles implementados:

- Autorización con rol suficiente.
- Particiones A/B y `otadata` para rollback.
- SHA-256 mediante `X-SHA256`.
- Verificación ECDSA/P-256 cuando `security.otaPubKey` y `X-Signature` están presentes.

La selección de artefacto sigue siendo responsabilidad del operador: board, flash y
particiones deben coincidir. No uses el binario `demo` como actualización OTA.

## 6. Entornos y artefactos

| Entorno | Board ID | Flash | OTA |
|---|---|---:|---|
| `esp32doit-devkit-v1` | `esp32-wroom-4mb` | 4 MB | Sí |
| `esp32-s3-devkitc-1` | `esp32-s3-8mb` | 8 MB | Sí |
| `esp32-c6-devkitc-1` | `esp32-c6-8mb` | 8 MB | Sí |
| `esp32-c3-devkitm-1` | `esp32-c3-4mb` | 4 MB | Sí |
| `esp32-s2-saola-1` | `esp32-s2-4mb` | 4 MB | Sí |
| `esp32-wroom-32u` | `esp32-wroom32u-16mb` | 16 MB | Sí |
| `esp32-wroom-w5500` | `esp32-wroom-w5500` | 4 MB | Sí |
| `esp32-wroom-32u-32mb` | `esp32-wroom32u-32mb` | 32 MB | Sí |
| `esp32-wroom-pcb-w5500` | `esp32-wroom-pcb-w5500` | 4 MB | Sí |
| `demo` | `esp32-wroom-4mb` | 4 MB | No entra en el manifiesto OTA |

La convención de nombre es `sema_1.117.0_<board>.bin` y
`sema_1.117.0_<board>_littlefs.bin`. El manifiesto de la release debe incluir los nueve
boards no demo y sus hashes reales; esta matriz no afirma que la publicación ya se haya
realizado.

## 7. Compatibilidad de flags y headers

SEMA mantiene `SEMA_USE_*` como API pública de configuración. `HwProfile.hpp` traduce
esos valores a `BASE_*` en la frontera:

- `BASE_USE_WEB == SEMA_USE_WEB`.
- `BASE_USE_ETHERNET == SEMA_USE_ETHERNET`.
- Exactamente una PHY: LAN8720A o W5500.
- `BASE_NATIVE_ETH` solo se activa para MAC Ethernet nativa.
- Los pines del perfil PCB conservan sus excepciones confirmadas.

Base 0.14.1 no distribuye headers concretos de identidad. El consumidor debe poseer:

```text
include/hw/HwProfile.hpp
include/core/Version.hpp
include/config_master.h
```

El flag `-I$PROJECT_DIR/include` de `library.json` permite descubrirlos al compilar la
librería.

## 8. Protocolo y Servidor Central

`SEMA_PROTOCOL_VERSION=1` se expone por sistema/diagnóstico. El Servidor Central
multiestación sigue fuera del alcance del firmware. La clave `server_key` y el rol
`central_server` autentican integraciones, pero no implican un handshake de negociación
de protocolo.

## 9. Política de actualización documental

Las entradas históricas de [CHANGELOG](CHANGELOG.md) y los ADR conservan el contexto de
su fecha. No se reescriben para aparentar que una capacidad ya existía. Las páginas
operativas sí deben reflejar la versión actual y distinguir build, ejecución en hardware
y publicación.

## Ver también

- [Compilación y flasheo](Compilacion-y-flasheo.md)
- [OTA y actualización](OTA-y-Actualizacion.md)
- [Backup y restauración](Backup-y-restauracion.md)
- [ESP32-Base: compatibilidad](../esp32-base/Compatibilidad-de-versiones.md)
