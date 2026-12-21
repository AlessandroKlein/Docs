---
tags:
  - sema
  - adr
  - api
  - security
---

# 0010. REST API `/api/v1` in Core and key-based security

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decision:** D-0006, D-0027, D-0035, D-0041, D-0048

## Tracking in 1.117.0

The API implements RBAC with `viewer`, `operator`, `admin`, and `central_server` via
`HttpServer::authorized(ApiRole)` and `security.roles`. HTTP without TLS and public
telemetry remain operational limits; the original decision is not rewritten.

## Context

The station must be operated from a browser and, at the same time, consumed by
external integrations (central server, scripts, dashboards). Exposing everything without
credentials allows anyone to restart the station or change pins; requiring a server to
configure it contradicts offline-first (ADR 0007).

## Decision

1. **D-0006 / D-0041** — REST + WebSocket are part of the Core: versioned HTTP API at
   **`/api/v1`** with `status`, `health`, `system`, `config`, `sensors`, `events`,
   `alarms`, `diagnostics`, `network`, `capabilities`, `energy`, `history`, `backup`,
   `restart`, `ota`, `gpio`, `shift`, `wind/*`, `wifi/scan`,
   `update/check`, `security/keys`, and the buses (`modbus`, `can`, `lora`, `zigbee`).
   The **WebSocket** runs on port **81** (`/ws`, `ws_` in `HttpServer.hpp`) and
   broadcasts `{"type":"measurements","data":[…]}`.
2. **D-0027** — the API is described with a versioned schema (OpenAPI/JSON Schema) to
   generate clients and validate.
3. **D-0035 / D-0048** — security by roles and capabilities: revocable API Key, RBAC,
   least privilege, rate limiting.

Verifiable implementation:

- `authorized()` accepts `X-API-Key` against `api_key`, `server_key`, or any key from
  `extra_keys` (JSON `{"nombre":"clave"}`); with no key configured it returns `true`
  (first-time setup).
- `webAuthed()` also accepts the session cookie `sema_auth`; if `security.password` is
  empty, web access remains open.
- Web login (`POST /login`) with username (`security.username`, default `admin`) and
  password (`security.password`); **5 failed attempts block for 60 s** (HTTP 429) and
  the session lasts **1 h sliding** (`kSessionTimeoutMs = 3600000`).
- `POST /api/v1/ota` validates `X-API-Key` and, if `X-SHA256` is sent (64 hex), the
  hash of the written partition before reboot.

## Consequences

- ✅ An external client integrates with a single key and no session.
- ✅ Local web continues working without Internet and without a server.
- ⚠️ **No TLS/HTTPS**: the key travels in cleartext if the network is not trusted.
- ✅ RBAC is implemented with `viewer`, `operator`, `admin`, and `central_server`;
  `HttpServer::authorized(ApiRole)` applies per-endpoint permissions using `security.roles`.
- ⚠️ **OpenAPI/JSON Schema not generated**: the live reference is `API-REST.md` and
  `HttpServer.cpp` itself.
- ⚠️ `extra_keys` allows revocation by deleting the entry, but there is no dedicated
  endpoint to list active keys.

## See also

- [Decisions](../Decisiones.md) · [REST API](../API-REST.md) · [Security](../Seguridad.md) ·
  [MQTT and WebSocket](../MQTT-y-WebSocket.md)
