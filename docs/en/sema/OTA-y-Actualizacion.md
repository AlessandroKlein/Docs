---
tags:
  - sema
  - ota
---

# OTA and Update

> **Type:** Guide | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Implementation lives in ESP32-Base 0.14.1 (`HttpServer`). Includes local upload, A/B partitions, hash, optional ECDSA signature, release queries, Range download, status/rollback, and mTLS config for supported outgoing connections.

## 1. Partitions

Each environment selects its CSV. All current tables contain `nvs`, `otadata`, `app0`, `app1`, `factory` and `spiffs` (mounted as LittleFS).

| Flash | app0/app1 | factory | LittleFS |
|------:|---|---|---|
| 4 MB | `0x1C0000` each | `0x100000` | `0x70000` |
| 8 MB | `0x300000` each | `0x100000` | `0x1F0000` |
| 16 MB | `0x300000` each | `0x100000` | `0x9F0000` |
| 32 MB | `0x400000` each | `0x100000` | `0x16F0000` |

In 4 MB, for example, `factory` is at `0x390000` and `spiffs` at `0x490000`; in 8 MB, `0x610000` and `0x710000`. Always consult the CSV: offsets change with flash.

The table defines a `factory` region, but does not prove a rescue image was flashed there. That image must be generated/loaded by the release procedure.

Application OTA does not intentionally rewrite NVS or LittleFS. History may be in internal memory or SD; SD is not required to preserve it.

## 2. Local Upload

```text
POST /api/v1/ota (multipart "firmware")
  → authorized()
  → Update.begin/write/end
  → X-SHA256 opcional: hash de la partición OTA completa
  → X-Signature opcional si hay otaPubKey: ECDSA sobre ese hash
  → respuesta y reinicio si las comprobaciones pasan
```

| Element | Behavior |
|---|---|
| Authorization | `X-API-Key`; does not depend on web cookie |
| `X-SHA256` | 64 hex; compared with `otaPartitionSha256()` |
| `security.otaPubKey` | PEM X.509 SubjectPublicKeyInfo |
| `X-Signature` | Base64 of ECDSA/P-256 ASN.1 DER signature |
| Invalid result | HTTP 400 `sha256 mismatch`; no restart from `onOta()` |
| Valid | HTTP 200 and `ESP.restart()` |

!!! warning "Partition hash, not direct file hash"
    `otaPartitionSha256()` walks the full partition size. The SHA-256 of the `.bin` file in the manifest is not necessarily the value expected by `X-SHA256`. To automate, calculate the hash of the image padded exactly as firmware expects and validate the procedure on a test unit.

!!! warning "Check occurs after write"
    An invalid hash/signature prevents immediate restart, but does not un-describe the slot. Do not reboot the unit until a valid image is restored and keep USB recovery.

Signature is only evaluated when public key and header exist. Configuring a policy that requires it on all releases is the operator's responsibility.

## 3. Backup Before OTA

If SD is enabled and active history is LittleFS/Flash, upload attempts to copy `/history.jsonl` and `/history.jsonl.agg` to SD before writing. This does not replace external backup nor validate that the copy is readable afterwards.

## 4. Recommended Procedure

1. Confirm board/flash and `GET /api/v1/system`.
2. Download artifact from corresponding release.
3. Verify file SHA-256 against manifest.
4. Verify release ECDSA signature and prepare `X-Signature` when used.
5. Export config and required history.
6. Upload with authorized key and hash in the format firmware expects.
7. Confirm `firmware=1.117.0`, board, health, sensors, and persistence.

```bash
curl -X POST http://<ip>/api/v1/ota \
  -H "X-API-Key: <clave>" \
  -H "X-SHA256: <hash-de-la-particion>" \
  -H "X-Signature: <firma-base64-DER>" \
  -F "firmware=@sema_1.117.0_<board>.bin"
```

The upload UI and backend do not necessarily share the same auth mode. When keys exist, the explicit procedure with headers is clearest.

## 5. Status and Rollback

`GET /api/v1/ota/status` reports running/next and partition states. States may include `NEW`, `PENDING_VERIFY`, `VALID`, `INVALID`, `ABORTED` and `UNDEFINED`.

`POST /api/v1/ota/rollback` selects the previous available partition and restarts. Response indicates source/destination. Does not replace keeping binaries from previous releases nor USB recovery.

```bash
curl -X POST http://<ip>/api/v1/ota/rollback -H "X-API-Key: <clave>"
curl http://<ip>/api/v1/ota/status -H "X-API-Key: <clave>"
```

## 6. Query and Download

| Endpoint | Function |
|---|---|
| `GET /api/v1/update/check` | Queries version manifest |
| `GET /api/v1/ota/check` | Queries release and OTA metadata |
| `GET /api/v1/ota/download?url=...` | Download with HTTP Range support |
| `GET /api/v1/ota/binary` | Reads binary from running partition, also with Range |

Range accepts `bytes=START-END` or `bytes=START-`; partial response uses 206 and `Content-Range`. Downloading a binary does not imply it is suitable for another board.

## 7. Outgoing mTLS

`GET/POST /api/v1/ota/mtls` manages cert/key/CA and server verification for supported OTA clients. Config may include `client_cert`, `client_key`, `ca_cert`, `verify_server` and `enabled`.

This refers to outgoing update connections. **Does not make the local web server HTTPS** nor eliminate the need to protect stored secrets.

## 8. Artifacts and Manifest

v1.117.0 convention:

```text
sema_1.117.0_<board>.bin
sema_1.117.0_<board>_littlefs.bin
sema_1.117.0_demo.bin            # demo fuera del manifest OTA
```

Manifest must include the nine non-demo boards, schema/protocol versions, and real SHA-256. Existence of the convention does not assert the release is published.

## 9. Post-Validation

- `GET /api/v1/status`: expected version.
- `GET /api/v1/system`: correct board/flash/reset.
- `GET /api/v1/health` and `/diagnostics`: consistent health.
- `GET /api/v1/config`: config preserved and not exposed in logs.
- `GET /api/v1/history?limit=10`: backend and history available.
- Sensors and comms verified on real hardware.

## See Also

- [Security](Seguridad.md) · [Compilation and Flashing](Compilacion-y-flasheo.md)
- [Version Compatibility](Compatibilidad-de-versiones.md)
- [Backup and Restore](Backup-y-restauracion.md) · [ADR 0011](adr/0011-ota-con-rollback.md)