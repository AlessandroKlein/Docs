---
tags:
  - sema
  - development
---

# Build and Flash

> **Type:** Guide | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0  
> **ESP32-Base:** v0.14.1

## 1. Requirements

- PlatformIO with `espressif32` platform and Arduino framework.
- Python for PlatformIO tools.
- USB and CP2102/CH340 driver only for upload or on-board execution.
- GitHub CLI (`gh`) for cloning and GitHub operations.

```bash
gh repo clone AlessandroKlein/SEMA
cd SEMA
```

The production dependency must be pinned as follows:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Do not use `main`, a floating branch, or `../ESP32-Base` in a published configuration.
`test_build_src = true` enables building the domain in the suites; `src/main.cpp`
guards `setup()`/`loop()` with `#ifndef PIO_UNIT_TESTING`.

## 2. The Ten Environments

| Environment | `SEMA_BOARD_ID` | Flash | Partitions | Notable Configuration |
|---|---|---:|---|---|
| `esp32doit-devkit-v1` | `esp32-wroom-4mb` | 4 MB | `partitions_4mb.csv` | LAN8720A, modular pins |
| `esp32-s3-devkitc-1` | `esp32-s3-8mb` | 8 MB | `partitions_8mb.csv` | W5500, modular pins |
| `esp32-c6-devkitc-1` | `esp32-c6-8mb` | 8 MB | `partitions_8mb.csv` | Ethernet/LoRa/Modbus/CAN/Zigbee off |
| `esp32-c3-devkitm-1` | `esp32-c3-4mb` | 4 MB | `partitions_4mb.csv` | Web/Ethernet off, ESP-NOW on, PCNT off |
| `esp32-s2-saola-1` | `esp32-s2-4mb` | 4 MB | `partitions_4mb.csv` | Web/Ethernet off, ESP-NOW on |
| `esp32-wroom-32u` | `esp32-wroom32u-16mb` | 16 MB | `partitions_16mb.csv` | Pins from file |
| `demo` | `esp32-wroom-4mb` | 4 MB | `partitions_4mb.csv` | Inherits WROOM + `SEMA_DEMO=1` |
| `esp32-wroom-w5500` | `esp32-wroom-w5500` | 4 MB | `partitions_4mb.csv` | Modular W5500, CS=15 |
| `esp32-wroom-32u-32mb` | `esp32-wroom32u-32mb` | 32 MB | `partitions_32mb.csv` | Inherits WROOM-32U |
| `esp32-wroom-pcb-w5500` | `esp32-wroom-pcb-w5500` | 4 MB | `partitions_4mb.csv` | Fixed PCB, W5500 CS=5, IRQ=4, RST=14 |

All declare `SEMA_FW_VERSION="1.117.0"`. `include/core/Version.hpp` exports that
identity to `BASE_FW_VERSION`; Base 0.14.1 must not appear as the SEMA firmware
version.

## 3. Flag Bridge

`include/hw/HwProfile.hpp` includes `config_master.h`, resolves the SEMA profiles and only
then translates macros to `BASE_*`. Among the rules:

- `BASE_USE_WEB` and `BASE_USE_ETHERNET` must match their SEMA equivalents.
- `BASE_NATIVE_ETH=1` only when `SEMA_NATIVE_ETH == 1`.
- `BASE_ETH_PHY_LAN8720A + BASE_ETH_PHY_W5500 == 1`.
- Public `SEMA_USE_*` flags do not change name for users.

W5500 selection is tested by compiling the corresponding profiles. Do not "fix"
strapping or shared pins on the PCB: their exceptions are limited to the explicit
profile and documented in [PCB v1 Corrections](PCB-V1-CORRECCIONES.md).

## 4. Build

```bash
# Entorno por defecto
pio run -e esp32doit-devkit-v1

# Ejemplos de perfiles con restricciones diferentes
pio run -e esp32-c3-devkitm-1
pio run -e esp32-wroom-pcb-w5500
```

Full matrix (parallelism is controlled in the command, not with `-j 1` in flags):

```bash
pio run -j 1 \
  -e esp32doit-devkit-v1 \
  -e esp32-s3-devkitc-1 \
  -e esp32-c6-devkitc-1 \
  -e esp32-c3-devkitm-1 \
  -e esp32-s2-saola-1 \
  -e esp32-wroom-32u \
  -e demo \
  -e esp32-wroom-w5500 \
  -e esp32-wroom-32u-32mb \
  -e esp32-wroom-pcb-w5500
```

The documentation does not declare the result of that matrix: it must be recorded only
after the process finishes. Each environment's binary ends up in
`.pio/build/<entorno>/firmware.bin` and the filesystem, when generated, in
`.pio/build/<entorno>/littlefs.bin`.

## 5. Build Tests Without Running Them

```bash
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing
```

The three Arduino suites are in isolated directories. The migration verified their
compilation and linking. Without a connected ESP32 they were not executed and the
command above must not be interpreted as a hardware execution.

With a WROOM connected:

```bash
pio test -e esp32doit-devkit-v1
```

Expected serial messages are detailed in [Tests and Validation](Pruebas-y-validacion.md).

## 6. Flash via USB

```bash
pio run -e esp32doit-devkit-v1 -t upload
pio run -e esp32doit-devkit-v1 -t upload --upload-port COM3
pio device monitor -b 115200
```

!!! danger "Flash Erase"
    `pio run -e <entorno> -t erase` deletes configuration, events and history that may be
    in internal memory. Back up first and do not use it as a routine step.

After boot, verify `GET /api/v1/system`: `firmware` must be `1.117.0` and
`board`, the environment identifier. The presence of sensors and their actual state
are only verified with the corresponding hardware.

## 7. OTA

```bash
curl -X POST http://<ip>/api/v1/ota \
  -H "X-API-Key: <security.api_key>" \
  -H "X-SHA256: <sha256>" \
  -F "firmware=@.pio/build/esp32doit-devkit-v1/firmware.bin"
```

If using signature, add `X-Signature: <base64-DER>` and configure the PEM public key in
`security.otaPubKey`. The implemented algorithm is ECDSA/P-256 over the firmware hash.
The `app0`/`app1` and `otadata` partitions provide bootloader rollback.

The artifact must match board, flash and partition table. `demo` is not an
OTA target. Authentication and verification details are in
[OTA and Update](OTA-y-Actualizacion.md).

## 8. Partitions

| CSV | Flash | Use |
|---|---:|---|
| `partitions_4mb.csv` | 4 MB | WROOM, C3, S2, W5500 and PCB |
| `partitions_8mb.csv` | 8 MB | S3 and C6 |
| `partitions_16mb.csv` | 16 MB | WROOM-32U |
| `partitions_32mb.csv` | 32 MB | WROOM-32U 32 MB |

All preserve NVS, `otadata`, two applications and a data partition for LittleFS.
Do not reuse offset values from another version without reading the CSV of the
chosen environment.

## 9. Release Artifacts

Convention for the nine non-demo environments:

```text
sema_1.117.0_<SEMA_BOARD_ID>.bin
sema_1.117.0_<SEMA_BOARD_ID>_littlefs.bin
```

Demo generates `sema_1.117.0_demo.bin`, but does not enter `firmware_manifest.json` for
OTA. The manifest must contain SHA-256 hashes calculated from the effectively
published files. Generation and publication of those artifacts is a release stage;
their existence is not assumed on this page.

## 10. Common Issues

| Symptom | Check |
|---|---|
| Base does not find `HwProfile.hpp` or `Version.hpp` | Confirm `library.json` 0.14.1 with `build.flags = "-I$PROJECT_DIR/include"` and headers in consumer's `include/` |
| Binary reports another version | Check `SEMA_FW_VERSION` in the ten environments and the `BASE_FW_VERSION` bridge |
| Web missing on C3/S2 | Intentional: `SEMA_USE_WEB=0` |
| Wrong or dual PHY | Exactly one `BASE_ETH_PHY_*` selector must be active |
| Tests with duplicate entry points | Confirm `#ifndef PIO_UNIT_TESTING` in `src/main.cpp` |
| `pio` not found | Install PlatformIO Core and reopen terminal |

## See Also

- [Getting Started Guide](Guia-de-inicio.md) · [Tests and Validation](Pruebas-y-validacion.md)
- [Version Compatibility](Compatibilidad-de-versiones.md)
- [Ethernet and Build Flags](ETHERNET-Y-BUILDFLAGS.md)
- [ESP32-Base: Integration](../esp32-base/Integracion-consumidores.md)
