---
tags:
  - sema
  - ota
---

# OTA y actualización

> **Tipo:** Guía | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

La implementación vive en ESP32-Base 0.14.1 (`HttpServer`). Incluye upload local,
particiones A/B, hash, firma ECDSA opcional, consulta de releases, descarga Range,
estado/rollback y configuración mTLS para conexiones salientes soportadas.

## 1. Particiones

Cada entorno selecciona su CSV. Todas las tablas actuales contienen `nvs`, `otadata`,
`app0`, `app1`, `factory` y `spiffs` (montada como LittleFS).

| Flash | app0/app1 | factory | LittleFS |
|---:|---|---|---|
| 4 MB | `0x1C0000` cada una | `0x100000` | `0x70000` |
| 8 MB | `0x300000` cada una | `0x100000` | `0x1F0000` |
| 16 MB | `0x300000` cada una | `0x100000` | `0x9F0000` |
| 32 MB | `0x400000` cada una | `0x100000` | `0x16F0000` |

En 4 MB, por ejemplo, `factory` está en `0x390000` y `spiffs` en `0x490000`; en 8 MB,
`0x610000` y `0x710000`. Consultá siempre el CSV: los offsets cambian con la flash.

La tabla define una región `factory`, pero no demuestra que una imagen de rescate haya
sido flasheada allí. Esa imagen debe generarse/cargarse por el procedimiento de release.

La OTA de aplicación no reescribe intencionalmente NVS ni LittleFS. El histórico puede
estar en memoria interna o SD; la SD no es requisito para conservarlo.

## 2. Upload local

```text
POST /api/v1/ota (multipart "firmware")
  → authorized()
  → Update.begin/write/end
  → X-SHA256 opcional: hash de la partición OTA completa
  → X-Signature opcional si hay otaPubKey: ECDSA sobre ese hash
  → respuesta y reinicio si las comprobaciones pasan
```

| Elemento | Comportamiento |
|---|---|
| Autorización | `X-API-Key`; no depende de la cookie web |
| `X-SHA256` | 64 hex; se compara con `otaPartitionSha256()` |
| `security.otaPubKey` | PEM X.509 SubjectPublicKeyInfo |
| `X-Signature` | Base64 de una firma ECDSA/P-256 ASN.1 DER |
| Resultado inválido | HTTP 400 `sha256 mismatch`; no reinicio desde `onOta()` |
| Válido | HTTP 200 y `ESP.restart()` |

!!! warning "Hash de partición, no hash directo del archivo"
    `otaPartitionSha256()` recorre el tamaño completo de la partición. El SHA-256 del
    archivo `.bin` en el manifest no es necesariamente el valor esperado por `X-SHA256`.
    Para automatizar, calculá el hash de la imagen rellenada exactamente como espera el
    firmware y validá el procedimiento en un equipo de prueba.

!!! warning "El chequeo ocurre después de escribir"
    Un hash/firma inválido evita el reinicio inmediato, pero no desescribe el slot. No
    reinicies el equipo hasta restaurar una imagen válida y conservá recuperación USB.

La firma solo se evalúa cuando hay clave pública y cabecera. Configurar una política que la
exija en todos los releases es responsabilidad del operador.

## 3. Backup antes de OTA

Si la SD está habilitada y el histórico activo es LittleFS/Flash, el upload intenta copiar
`/history.jsonl` y `/history.jsonl.agg` a SD antes de escribir. Esto no reemplaza un backup
externo ni valida que la copia sea legible después.

## 4. Procedimiento recomendado

1. Confirmar board/flash y `GET /api/v1/system`.
2. Descargar el artefacto de la release correspondiente.
3. Verificar el SHA-256 del archivo contra el manifest.
4. Verificar la firma ECDSA de la release y preparar `X-Signature` cuando se use.
5. Exportar configuración e histórico necesario.
6. Subir con una clave autorizada y el hash en el formato que espera el firmware.
7. Confirmar `firmware=1.117.0`, board, salud, sensores y persistencia.

```bash
curl -X POST http://<ip>/api/v1/ota \
  -H "X-API-Key: <clave>" \
  -H "X-SHA256: <hash-de-la-particion>" \
  -H "X-Signature: <firma-base64-DER>" \
  -F "firmware=@sema_1.117.0_<board>.bin"
```

La UI de upload y el backend no comparten necesariamente el mismo modo de autenticación.
Cuando haya claves, el procedimiento explícito con cabeceras es el más claro.

## 5. Estado y rollback

`GET /api/v1/ota/status` informa running/next y estados de particiones. Los estados pueden
incluir `NEW`, `PENDING_VERIFY`, `VALID`, `INVALID`, `ABORTED` y `UNDEFINED`.

`POST /api/v1/ota/rollback` selecciona la partición anterior disponible y reinicia. La
respuesta indica origen/destino. No sustituye conservar los binarios de releases previos ni
la recuperación USB.

```bash
curl -X POST http://<ip>/api/v1/ota/rollback -H "X-API-Key: <clave>"
curl http://<ip>/api/v1/ota/status -H "X-API-Key: <clave>"
```

## 6. Consulta y descarga

| Endpoint | Función |
|---|---|
| `GET /api/v1/update/check` | Consulta el manifest de versión |
| `GET /api/v1/ota/check` | Consulta release y metadatos OTA |
| `GET /api/v1/ota/download?url=...` | Descarga con soporte HTTP Range |
| `GET /api/v1/ota/binary` | Lee el binario de la partición running, también con Range |

Range acepta `bytes=START-END` o `bytes=START-`; una respuesta parcial usa 206 y
`Content-Range`. La descarga de un binario no implica que sea adecuado para otra board.

## 7. mTLS saliente

`GET/POST /api/v1/ota/mtls` administra certificado/clave/CA y verificación del servidor
para clientes OTA soportados. La configuración puede incluir `client_cert`, `client_key`,
`ca_cert`, `verify_server` y `enabled`.

Esto se refiere a conexiones salientes de actualización. **No convierte el servidor web
local en HTTPS** ni elimina la necesidad de proteger los secretos almacenados.

## 8. Artefactos y manifest

Convención 1.117.0:

```text
sema_1.117.0_<board>.bin
sema_1.117.0_<board>_littlefs.bin
sema_1.117.0_demo.bin            # demo fuera del manifest OTA
```

El manifest debe incluir los nueve boards no demo, versiones de esquema/protocolo y
SHA-256 reales. La existencia de la convención no afirma que la release esté publicada.

## 9. Validación posterior

- `GET /api/v1/status`: versión esperada.
- `GET /api/v1/system`: board/flash/reset correctos.
- `GET /api/v1/health` y `/diagnostics`: salud coherente.
- `GET /api/v1/config`: configuración preservada y sin exponerla en logs.
- `GET /api/v1/history?limit=10`: backend e histórico disponibles.
- Sensores y comunicaciones verificados en el hardware real.

## Ver también

- [Seguridad](Seguridad.md) · [Compilación y flasheo](Compilacion-y-flasheo.md)
- [Compatibilidad de versiones](Compatibilidad-de-versiones.md)
- [Backup y restauración](Backup-y-restauracion.md) · [ADR 0011](adr/0011-ota-con-rollback.md)
