---
tags:
  - sema
  - security
---

# Security

> **Type:** Reference | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Model implemented in ESP32-Base 0.14.1 (`HttpServer` and `ConfigManager`): API keys,
web session, RBAC, OTA with hash/signature, and HTTP transport without native TLS.

## 1. Credentials and Session

| Configuration | Use |
|---|---|
| `security.api_key` | Administrator key for `X-API-Key` |
| `security.server_key` | Central Server key; its role is evaluated in `security.roles` |
| `security.extra_keys` | JSON of additional keys that can be generated/revoked |
| `security.roles` | Association of key identifiers with RBAC roles |
| `security.username` / `security.password` | Web login; default user `admin` |
| `security.otaPubKey` | X.509 PEM public key for ECDSA/P-256 |

If there is no `api_key`, `server_key`, or `extra_keys`, key-based authorization permits
initial access. If `security.password` is empty, `webAuthed()` leaves the web interface open.
Setting only `api_key` does not close paths protected by the web session: also define
a username and password.

The `sema_auth` cookie is `HttpOnly` and `SameSite=Strict`, with a one-hour sliding
window. The token is regenerated at boot, and there is one global session per device.
Login applies a temporary lockout after five failed attempts.

## 2. Implemented RBAC

`HttpServer::authorized(ApiRole requiredRole)` compares the key against the required role:

| Role | Value | Purpose |
|---|---:|---|
| `viewer` | 1 | GET reads |
| `operator` | 2 | Reads and non-critical configuration |
| `admin` | 3 | Full functions, including security, restart, and OTA |
| `central_server` | 4 | Central Server integration |

`api_key` retains administrator privileges. Server and additional keys require a valid
association in `security.roles` to authorize the corresponding role. Handlers use the
level required by the operation; a web session does not replace key checking on routes
that explicitly require `authorized()`.

```json
{
  "security": {
    "api_key": "clave-admin-larga",
    "server_key": "clave-central-larga",
    "extra_keys": "{\"lectura\":\"clave-generada\"}",
    "roles": "{\"clave-central-larga\":\"central_server\",\"lectura\":\"viewer\"}"
  }
}
```

The example illustrates the JSON structure; do not use those credentials. The identifier
that associates an additional key with its role must match the name used in `extra_keys`.

## 3. Public and Protected Surface

### Public reads

Telemetry routes that do not require authentication include `status`, `health`,
`system`, `network`, `energy`, `diagnostics`, `capabilities`, `sensors`, `history`,
`events`, `alarms`, and GPIO/bus states. The WebSocket on port 81 broadcasts measurements
without its own authentication.

### Configuration and operations

Configuration, backup/restore, GPIO/bus writes, wind vane calibration, key generation,
and restart require a session or key depending on the handler. OTA requires key
authorization and the appropriate role; the cookie alone is not the upload contract.

The normative per-route table is in [REST API](API-REST.md). If there is a discrepancy,
the `HttpServer.cpp` handler is the source of truth.

## 4. OTA: Integrity and Signature

The `POST /api/v1/ota` upload accepts multipart `firmware` and offers two controls:

| Header/configuration | Check |
|---|---|
| `X-SHA256: <64 hex>` | SHA-256 of the written partition |
| `security.otaPubKey` + `X-Signature: <base64>` | ECDSA/P-256 signature in ASN.1 DER format over the hash |

The public key is expected in X.509 SubjectPublicKeyInfo PEM format. If the public key
and header are present, an invalid signature rejects the update. The signature is
optional in the code: the operator is responsible for configuring a release policy that
requires it.

SHA-256 detects corruption but does not authenticate the sender. ECDSA authenticates the
content with the corresponding private key; it does not encrypt transport or select the
board for you either.

## 5. Transport and Secrets

| Element | State |
|---|---|
| HTTP/API/login | Cleartext; no native TLS |
| WebSocket :81 | No encryption or authentication of its own |
| `GET /api/v1/config` and backups | Include secrets depending on configuration; handle as sensitive files |
| Cookie | Cannot usefully carry `Secure` without HTTPS |
| Update check | The client uses the insecure configuration indicated in the code; it is not a release authentication channel |

Do not expose SEMA directly to the Internet. Use a trusted network, VLAN/VPN, or reverse
proxy with TLS and additional controls.

## 6. Recommendations

1. Set `security.password` and a long `api_key` before connecting the device.
2. Assign the minimum necessary role to additional keys and the Central Server.
3. Restrict ports 80/81 with a firewall and protect backups as secrets.
4. Sign binaries with ECDSA/P-256, distribute only the public key, and verify the
   artifact before uploading it.
5. Select the binary by `SEMA_BOARD_ID`, flash, and partitions.
6. Rotate keys after sharing an untrusted network and log out on shared computers.
7. Do not record keys or complete backups in issues or documentation.

## 7. Current Limitations

- No native TLS, WebSocket protection, or complete access auditing.
- The session is global, and there is no multiuser administration.
- The described rate limiting is concentrated on login.
- Public diagnostic/telemetry data can reveal network and hardware details.
- Signature verification does not run if the public key or header is missing.
- `central_server` is an authorization role; it does not imply protocol negotiation.

## See Also

- [REST API](API-REST.md) · [OTA and Update](OTA-y-Actualizacion.md)
- [Configuration](Configuracion.md) · [Backup and Restore](Backup-y-restauracion.md)
- [ADR 0010](adr/0010-api-rest-v1-y-seguridad.md) · [ADR 0011](adr/0011-ota-con-rollback.md)
