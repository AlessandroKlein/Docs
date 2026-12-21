---
tags:
  - sema
  - guide
---

# Getting Started Guide

> **Type:** Guide | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0  
> **Dependency:** ESP32-Base v0.14.1

## 1. What is SEMA

SEMA (Autonomous Weather Station System) is a modular firmware for ESP32.
Connected sensors are declared in a JSON configuration and the core handles
measuring, calibrating, deriving, storing, and publishing.

> **Simple on the outside, modular on the inside.**

SEMA retains the meteorological domain. Common infrastructure lives in ESP32-Base and
is consumed via an immutable tag. The entry point registers domain hooks
and then delegates to `base::SemaCore`.

```text
Sensores → Measurement → calibración → DerivedCalculator → HistoryStore
                                      └→ ForecastEngine → web/MQTT/HTTP
```

## 2. What the current version includes

- Configurable sensor catalog validated by `SemaSensorFactory`.
- Derived values with `DerivedCalculator` and forecasting with `ForecastEngine`.
- Persistent configuration in LittleFS `/config.json`, with schema migration.
- JSONL history in LittleFS, Flash, or microSD depending on `storage.backend`.
- Dashboard, API `/api/v1`, WebSocket, MQTT, and webhook.
- RBAC (`viewer`, `operator`, `admin`, `central_server`) and additional keys.
- A/B OTA with SHA-256 and optional ECDSA/P-256 verification.
- Deep sleep with timer and rain wake-up in low-power profiles.

The Central Server remains a separate project. Native TLS and persistent Store & Forward
for all publishers are not part of this release.

## 3. Repositories and dependency

| Repository | URL |
|---|---|
| Firmware | <https://github.com/AlessandroKlein/SEMA> |
| Infrastructure | <https://github.com/AlessandroKlein/ESP32-Base> |
| Documentation | <https://github.com/AlessandroKlein/Docs> |

```bash
gh repo clone AlessandroKlein/SEMA
cd SEMA
```

`platformio.ini` consumes production with:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

## 4. Hardware and environments

The recommended initial environment is `esp32doit-devkit-v1` (ESP32-WROOM, 4 MB). SEMA defines
ten environments; `demo` generates synthetic data and is not an OTA variant.

| Group | Environments |
|---|---|
| ESP32 classic modular | `esp32doit-devkit-v1`, `esp32-wroom-w5500`, `demo` |
| Other SoCs | `esp32-s3-devkitc-1`, `esp32-c6-devkitc-1`, `esp32-c3-devkitm-1`, `esp32-s2-saola-1` |
| WROOM-32U / PCB | `esp32-wroom-32u`, `esp32-wroom-32u-32mb`, `esp32-wroom-pcb-w5500` |

`SEMA_PINS_FROM_FILE=0` preserves modular configuration; `=1` locks profile pins.
Do not change confirmed pins of a PCB to resolve a build conflict.
The electrical reference is in [Hardware and Connections](Hardware-y-Conexiones.md),
[Pin Guide](Guia-de-pines.md) and [Pins by Board](PINES-POR-BOARD.md).

## 5. Compile, test, and flash

Requirements: Python, PlatformIO Core or the VS Code extension, and for flashing, a USB cable with the corresponding driver.

```bash
# Build del entorno inicial
pio run -e esp32doit-devkit-v1

# Compilar/enlazar tests sin ejecutarlos en una placa
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing

# Flashear y monitorizar (requiere hardware)
pio run -e esp32doit-devkit-v1 -t upload
pio device monitor -b 115200
```

The binary ends up in `.pio/build/<entorno>/firmware.bin`. The three current suites are
`test_derived_calculator`, `test_forecast` and `test_sensor_factory`; its serial execution
requires a ESP32 connected. No hardware execution is claimed here nor the
result of the ten-build matrix.

## 6. First boot

1. The core mounts storage, loads `/config.json` or applies defaults.
2. Initializes the hardware profile, sensors, derived values, and forecast via hooks.
3. Configures Wi-Fi STA or AP, optional network, and web services.
4. Publishes the configured mDNS hostname (default `sema-001`).
5. The scheduler runs readings every 10 seconds and maintenance tasks.

Open:

```text
http://sema-001.local/
```

If mDNS does not resolve, use the serial monitor IP or `GET /api/v1/network`. The dashboard shows connected sensors and predictions; it no longer uses Gridstack.

## 7. Minimum configuration

The configuration has `schema_version: 1`. This example omits optional keys to show the flow, does not represent recommended credentials:

```json
{
  "schema_version": 1,
  "station": { "id": "SEMA-001", "name": "Estación Norte" },
  "network": {
    "mode": "STA",
    "ssid": "MiRed",
    "password": "cambiar",
    "hostname": "sema-001",
    "mdns": true
  },
  "storage": { "backend": "littlefs", "retention_days": 30 },
  "security": {
    "api_key": "clave-local-larga",
    "username": "admin",
    "password": "cambiar"
  },
  "sensors": [
    { "id": "EXT", "model": "BME280", "enabled": true, "sda": 21, "scl": 22 },
    { "id": "BATT", "model": "ADC", "enabled": true, "pin": 34,
      "channel": "voltage", "unit": "V", "scale": 0.008864, "samples": 16 }
  ]
}
```

- `sensors: []` requests the domain's default catalog.
- `ADC` and `PCNT` are validated with their actual sensor flags, not with descriptive text.
- `storage.backend` accepts `littlefs`, `flash`, or `sd`; with `sd`, the card must be
available for storage to exist.
- `security.roles` assigns roles to managed keys; `security.api_key` retains the
administrator role.
- For signed OTA, configure `security.otaPubKey` and send `X-Signature` in base64.

See [Configuration](Configuracion.md), [Configuration Reference](Referencia-configuracion.md) and [Reference of `config_master.h`](CONFIG_MASTER.md).

## 8. API and access

```bash
curl http://sema-001.local/api/v1/status
curl http://sema-001.local/api/v1/sensors
curl "http://sema-001.local/api/v1/history?limit=100&format=json"
```

Configuration writing:

```bash
curl -X PUT http://sema-001.local/api/v1/config \
  -H "Content-Type: application/json" \
  -H "X-API-Key: clave-local-larga" \
  --data-binary @config.json
```

OTA with hash (and signature when configured):

```bash
curl -X POST http://sema-001.local/api/v1/ota \
  -H "X-API-Key: clave-local-larga" \
  -H "X-SHA256: <64-hex>" \
  -H "X-Signature: <firma-base64-DER>" \
  -F "firmware=@.pio/build/esp32doit-devkit-v1/firmware.bin"
```

The signature is verified when there is a public key and header; the server does not convert HTTP to HTTPS. The list of routes and roles is in [REST API](API-REST.md) and [Security](Seguridad.md).

## 9. Code structure

```text
SEMA/
├── include/
│   ├── config_master.h              # configuración del consumidor
│   ├── core/Version.hpp             # 1.117.0 + frontera BASE_*
│   ├── core/SemaGlue.hpp            # registro de dominio
│   ├── core/{sensors,derived,prediction,publishers}/
│   └── hw/HwProfile.hpp             # perfiles + puente SEMA_* → BASE_*
├── src/
│   ├── main.cpp                     # hooks + SemaCore; excluido en unit tests
│   └── core/
│       ├── SemaGlue.cpp
│       ├── sensors/                 # drivers y SemaSensorFactory
│       ├── derived/DerivedCalculator.cpp
│       └── prediction/ForecastEngine.cpp
├── test/
│   ├── test_derived_calculator/test_main.cpp
│   ├── test_forecast/test_main.cpp
│   └── test_sensor_factory/test_main.cpp
└── platformio.ini                   # diez entornos + Base por tag
```

The legacy `Forecast` and `DerivedEngine` modules, the SEMA copy of `EthernetManager.cpp`, and the Unity workarounds were removed. They must not be used in new code.

## 10. Extend the firmware

- **Sensor:** implement the `base::Sensor` contract, register the model in the factory
of domain and add its flags/validations.
- **Derived:** add the calculation in `DerivedCalculator` and propagate `Quality`.
- **Forecast:** extend `ForecastEngine` and preserve the `base::IForecast` interface.
- **Infrastructure:** modify ESP32-Base, publish a new tag and update the
consumer's immutable dependency.
- **Domain endpoint:** use existing JSON hooks or extend the contract without
introducing weather sensors into Base.

More detail in [Development Guide](Guia-de-desarrollo.md) and [Code Reference](Referencia-de-codigo.md).

## 11. Operation and releases

```text
cambio → builds/tests disponibles → versión + CHANGELOG → artefactos por board
       → publicación GitHub con gh → actualización de Docs → validador + MkDocs
```

GitHub operations are performed with `gh`; do not copy historical flows based on `git add/commit/tag/push`. Binaries must correspond to the `SEMA_BOARD_ID` and flash size. `demo` is distributed as a demonstration, not as an OTA input.

## 12. Next reading

- [Installation and Maintenance](Instalacion-y-mantenimiento.md)
- [Compilation and Flashing](Compilacion-y-flasheo.md)
- [Testing and Validation](Pruebas-y-validacion.md)
- [Troubleshooting](Solucion-de-problemas.md)
- [ESP32-Base: getting started guide](../esp32-base/Guia-de-inicio.md)
