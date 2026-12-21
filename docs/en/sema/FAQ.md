---
tags:
  - sema
  - faq
---

# Frequently Asked Questions (FAQ)

> **Type:** Support | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Answers verified against `v1.117.0` code. What is not implemented is stated explicitly.

## 1. General

### What is SEMA?

An **Autonomous Weather Station System**: firmware for **ESP32** that measures, processes, stores, and publishes meteorological/environmental variables, fully configurable from a web interface. Guiding principle: *hardware defines capabilities; web configuration defines how they are used*.

### Can I use it for something other than meteorology?

Yes. The same firmware works for environmental monitoring, soil, air quality, solar energy, or industrial nodes (RS485/Modbus, CAN), because each channel is defined by configuration and not by code. See [Architecture](Arquitectura.md).

### Where is the code?

<https://github.com/AlessandroKlein/SEMA> (firmware) and <https://github.com/AlessandroKlein/Docs> (this documentation).

### What license does it have?

As of `v1.117.0` the repository **does not include a `LICENSE` file**: no license is declared. Before reusing it, consult with the author.

### How do I contribute?

See [Development Guide](Guia-de-desarrollo.md) and the repo's working rules (conventional commits, one logical change per commit, docs updated in the same cycle).

## 2. Hardware

### What is the minimum hardware?

An ESP32 module (for example **DOIT DevKit v1**) with 4 MB of flash and a 3.3 V power supply. Without sensors, the firmware boots and serves the web/API with an empty sensor catalog.

### Which boards does it support?

There are ten environments: WROOM 4 MB, S3, C6, C3, S2, WROOM-32U 16/32 MB, WROOM W5500, PCB WROOM W5500 and `demo`. C3/S2 are ESP-NOW nodes without web/Ethernet; the PCBs use fixed pins. The full table is in [Compatibility](Compatibilidad.md).

### How many sensors can I connect?

The code **imposes no fixed limit**: practical ceilings are I²C bus addresses, available GPIOs, configuration JSON size (up to 16 384 B), and RAM. With expanders (MCP23017, 74HC165, ADS1115) inputs are expanded.

### Does it support solar and battery power?

Yes to **measure** the battery (via ADC with configurable divider), apply power profiles and use *deep sleep* with wake by timer or rain. **No** includes charge management/MPPT: that depends on the external solar controller. See [Energy and consumption](Energia-y-consumo.md)

### Can it be left outdoors?

The firmware is designed for remote stations (deep sleep, reconnection, watchdog), but that does not protect the electronics: an IP65 enclosure, cable glands, protections, and shielding are required. See [Installation and Maintenance](Instalacion-y-mantenimiento.md).

## 3. Usage

### How do I access the web?

`http://<ip>/` or `http://sema-001.local/` (mDNS). If you configured `security.api_key` or `security.password`, it first prompts for login. See [Connectivity and Network](Conectividad-y-red.md).

### How do I configure the sensors?

From the dashboard (`/config/sensors`) or via API: `PUT /api/v1/config` (complete JSON, transactional) or `POST /api/v1/config/sensors` (only that section). If `sensors[]` is empty, the default catalog is used. See [Configuration Reference](Referencia-configuracion.md).

### Which sensors does it support?

**21 models** across 5 interfaces: I²C (including BME280/BMP280, SHT, AHT, CCS811, HDC1080, UV/CO₂/particulate sensors and ADS1115), 1-Wire (DS18B20), ADC (ADC, CO, SOLAR, S12SD), PCNT (pulses) and UART (PMS5003). Details in [Sensors](Sensores.md).

### How do you publish the data?

- **MQTT** to the topic `sema/measurement` (config: `publishers.mqtt_*`)
- Webhook HTTP to `publishers.webhook_url`.
- **WebSocket** local for the dashboard.
- **REST API** on demand.
See [MQTT and WebSocket](MQTT-y-WebSocket.md) and [API REST](API-REST.md).

### Does it integrate with Home Assistant, ThingSpeak, or Windy?

There is no dedicated integration in the firmware. The components to do so exist:
- Home Assistant**: via MQTT (use the HA MQTT integration pointing to the topic
`sema/measurement`, or the broker you already use).
- **ThingSpeak/Windy/or others**: the HTTP webhook is generic; those services expect their
its own format, so an intermediary (Node-RED, script) typically adapts the JSON.

### Does it save history?

Yes: JSONL logging to LittleFS (or microSD if `storage.sd_enabled`), with rotation (10 000 entries by default), time-based retention, hourly aggregates, and CSV export (`GET /api/v1/history?format=csv`). See [Storage and History](Almacenamiento-e-historico.md).

### Does it have alarms?

Yes: configurable rules (`rules[]`) with operators `gt`, `lt`, `ge`, `le` on a channel, which generate alarm-type events with severity and are stored in a persistent log. See [Alarms and Rules](Alarmas-y-reglas.md).

### Does it have PID control?

**Not implemented.** Current control is by thresholds/rules. PID is documented as a future idea in [PID Control](Control-PID.md).

### Can I connect actuators (relays, fans)?

Yes: digital outputs via GPIO (`gpio[]`), MCP23017, and 74HC595; they are written with `POST /api/v1/gpio` (or `/api/v1/shift`). Rules generate the event, but **do not** actuate the output by themselves: automation is performed by an external module/the Central Server. See [Actuators and Outputs](Actuadores-y-Salidas.md).

### How do I update the firmware?

Via **OTA** (`POST /api/v1/ota`, with SHA-256 integrity verification) or via **USB** (`pio run -t upload`). A/B partitions enable rollback. See [OTA and Update](OTA-y-Actualizacion.md).

### How do I back up and restore?

`GET /api/v1/backup` downloads a self-describing JSON (config + `backup_format`, `backup_version`, `firmware`, `timestamp`); `POST /api/v1/backup` restores it. See [Backup and Restore](Backup-y-restauracion.md).

### Can I change boards and keep the configuration?

Yes, generally: the backup is a portable configuration JSON. Pin keys may not be valid on the new board (non-existent or reserved GPIOs), so check [Pin Guide](Guia-de-pines.md) after restoring.

## 4. Reliability and Security

### Does it work without Internet?

Yes. Measurement, history, alarms, and the local web interface do not depend on Internet. Without connectivity, only NTP (time), update checks, and external publishers (MQTT/webhook) are lost.

### Is it secure?

It has revocable keys, login with rate limiting, RBAC (`viewer`, `operator`, `admin`, `central_server`) and OTA with SHA-256 plus optional ECDSA/P-256 signature.
**Important limitation: the local web uses HTTP without TLS** and the signature is only verified
when there is a public key and `X-Signature`. Do not expose it directly to the Internet:
use a trusted network, VLAN, or VPN. See [Security](Seguridad.md).

### Why did it restart on its own?

Check `GET /api/v1/diagnostics` → `reset_reason` (5/6/7 = watchdog; 4 = exception;
8 = wake from deep sleep). See [Troubleshooting](Solucion-de-problemas.md).

### How much does it consume / what is its battery life?

It depends on the hardware, the intervals, and the power profile; the firmware offers
profiles and deep sleep, but battery life is calculated for each installation. See
[Power and consumption](Energia-y-consumo.md).

### Can I have multiple stations?

Yes, each SEMA is independent and publishes via MQTT/webhook. The SEMA dashboard is for
**one** station; the multi-station view corresponds to the Central Server, which is
outside the scope of this project.

---

## See also

- [Troubleshooting](Solucion-de-problemas.md) · [Getting Started Guide](Guia-de-inicio.md) · [Glossary](Glosario.md)
- [Home](Home.md) · [Security](Seguridad.md) · [Sensors](Sensores.md)
