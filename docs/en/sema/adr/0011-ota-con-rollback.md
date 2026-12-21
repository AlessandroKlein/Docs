---
tags:
  - sema
  - adr
  - ota
---

# 0011. OTA with redundant partitions and rollback

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decision:** D-0031, D-0049

## Tracking in 1.117.0

In addition to A/B and SHA-256, OTA supports ECDSA/P-256 verification with `security.otaPubKey`
and `X-Signature`. The signature is optional in code and is computed over the partition
hash, so the release procedure must explicitly require it.

## Context

A station installed in the field cannot be taken down for USB reflashing. An update that
fails halfway through, or firmware that boots poorly, would leave the equipment
inaccessible without a service visit.

## Decision

**OTA with rollback** (D-0031, D-0049) over ESP-IDF redundant partitions:

```text
partitions_4mb.csv
 nvs      0x9000   0x5000
 otadata  0xe000   0x2000
 app0    0x10000  0x1C0000   ← aplicación A
 app1    0x1D0000 0x1C0000   ← aplicación B
 spiffs  0x390000 0x70000
```

- The update is written to the **free** partition (`esp_ota_get_next_update_partition`)
  and `otadata` decides which one boots.
- The update is **verified before marking the firmware as valid**: if the client sends
  `X-SHA256`, the handler recalculates the SHA-256 of the written partition and
  responds `400 {"error":"sha256 mismatch"}` without rebooting when it doesn't match.
- The firmware only boots if verification passes; otherwise, the previous version is
  retained.

Partitions by flash size: `partitions_4mb.csv` (WROOM),
`partitions_8mb.csv` (S3), `partitions_16mb.csv` (WROOM-32U).

## Consequences

- ✅ A failed OTA does not leave the station without firmware: the previous copy always
  remains.
- ✅ The binary and its hash are published by release: `firmware_manifest.json` lists
  `board`, `chip`, `flash_mb`, `firmware`, `sha256`, `filesystem` and
  `filesystem_sha256`.
- ✅ `GET /api/v1/update/check` compares `SEMA_FW_VERSION` against the `version` in the
  manifest at `raw.githubusercontent.com/AlessandroKlein/SEMA/refs/heads/main` and
  returns `current`, `latest`, `update` and the release `url`.
- ⚠️ The update check uses `WiFiClientSecure::setInsecure()` (no certificate
  validation); the code comment justifies this because the actual OTA is validated by
  SHA-256, but the **manifest** can be spoofed and show a fake version.
- ⚠️ ECDSA/P-256 verification is implemented but optional: without
  `security.otaPubKey` and `X-Signature`, the binary is not authenticated by signature.
  The release procedure must require it, and local transport remains HTTP.
- ⚠️ Automatic rollback depends on the ESP-IDF mechanism and `otadata`; there is no
  custom failed-boot counter nor explicit "recovery mode".

## See also

- [Decisions](../Decisiones.md) · [OTA and Update](../OTA-y-Actualizacion.md) ·
  [Backup and Restore](../Backup-y-restauracion.md) · [Build and Flash](../Compilacion-y-flasheo.md)
