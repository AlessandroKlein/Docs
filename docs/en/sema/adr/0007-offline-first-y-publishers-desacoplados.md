---
tags:
  - sema
  - adr
  - communications
---

# 0007. Offline-first with decoupled publishers

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decisions:** D-0009, D-0010, D-0011, D-0030, D-0036, D-0037, D-0047

## Context

A weather station is often located where there is no stable network. If the measurement
logic depended on the Internet, MQTT, or a central server, a network outage would stop
measurements. At the same time, each external service (ThingSpeak, Windy, Weathercloud,
PWSWeather, MQTT, webhook) has its own protocol, latency, and failure modes.

## Decision

**Offline-first** (D-0011, D-0030): the station is autonomous; Internet, cloud, MQTT, and
server are **complementary**, never required.

1. The station exposes API and local web without depending on any server (D-0006 → ADR 0010).
2. Each external service is an **independent publisher** over the canonical model
   (D-0010): `Publisher` (`id()`, `enabled()`, `publish()`), orchestrated by
   `PublisherManager::publishAll()` after storage. They never block acquisition: the
   webhook times out at 2 s (`HTTPClient::setTimeout(2000)`).
3. **Store & Forward** (D-0009): data is queued locally and forwarded when connectivity
   is restored.
4. The **Multi-station Central Server** (D-0036, D-0037, D-0047) is an independent
   component that does not remove autonomy from the station; it synchronizes
   incrementally with `device_id`, sequences, and timestamps and does **not** control
   critical hardware.

## Consequences

- ✅ With the network down the station continues measuring, storing, and serving its web.
- ✅ Adding a publisher does not touch acquisition or the other publishers.
- ✅ Today there are two real publishers: `HttpPublisher` (JSON webhook) and `MqttPublisher`
  (PubSubClient, default topic `sema/measurement`), both disabled if their configuration
  is empty.
- ❌ **Store & Forward not implemented**: no persistent forwarding queue; if the publisher
  fails, the measurement is lost for that publisher (remains only in history if SD is
  present).
- ❌ **Central Server out of scope**: it is a separate project. SEMA only authenticates
  against it with `security.server_key` and versions the dialogue with
  `SEMA_PROTOCOL_VERSION = 1`.
- ⚠️ `MqttPublisher` reconnects inside `publish()` and does not retry or queue; the
  webhook does not verify TLS.

## See also

- [Decisions](../Decisiones.md) · [MQTT and WebSocket](../MQTT-y-WebSocket.md) ·
  [Connectivity and network](../Conectividad-y-red.md) · [Remote communications](../Comunicaciones-remotas.md)
