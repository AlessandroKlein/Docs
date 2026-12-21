---
tags:
  - sema
  - testing
  - validation
---

# Testing and Validation

> **Type:** Reference | **State:** Stable | **Date:** 2026-12-17 | **Firmware:** v1.117.0

## 1. Actual Test State

SEMA has **three Arduino suites**, not a `native` environment nor framework mocks:

| Suite | File | What It Covers | Completion Message on Board |
|-------|------|----------------|----------------------------|
| DerivedCalculator | `test/test_derived_calculator/test_main.cpp` | Formulas, units, quality, and accumulators | `ALL TESTS PASSED` |
| ForecastEngine | `test/test_forecast/test_main.cpp` | Prediction by measure, horizons, persistence | `ALL FORECAST TESTS PASSED` |
| SemaSensorFactory | `test/test_sensor_factory/test_main.cpp` | Accepts ADC/PCNT and rejects UNKNOWN | `ALL SENSOR FACTORY TESTS PASSED` |

`platformio.ini` defines `test_build_src = true`. `src/main.cpp` excludes entry points with `#ifndef PIO_UNIT_TESTING`, so `src/` code can link with each runner.

On 2026-12-17, all three suites ran on an ESP32 WROOM connected through the Silicon Labs CP210x bridge at `COM4`. Direct serial captures at 115200 observed:

- DerivedCalculator: **14/14**, with `=== ALL TESTS PASSED ===`.
- ForecastEngine: **13/13**, with `=== ALL FORECAST TESTS PASSED ===`.
- SemaSensorFactory: **3/3**, with `=== ALL SENSOR FACTORY TESTS PASSED ===`.

These are hardware execution results, distinct from compilation/linking. The upload commands ended with `124` after `Testing...` because of the non-Unity runner; the results above come only from the serial counts and banners, not the PlatformIO exit status.

## 2. Test Compilation

```bash
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing
```

This command only answers "do they compile and link?". It does not load firmware, open the serial port, or test physical sensors. The final run collected and built all three suites, marked them `SKIPPED`, and reported `0 test cases`. Normal WROOM firmware was then rebuilt and its `1.117.0` / `esp32-wroom-4mb` identity was verified again.

To run with a connected WROOM:

```bash
pio test -e esp32doit-devkit-v1
```

Execution must confirm the three messages from the table via serial. Any hardware checklist must only be marked after observing that output.

## 3. ADC/PCNT Regression Test

`test_sensor_factory` builds `base::SensorSpec` and calls `SemaSensorFactory::instance().validateSpec(spec, &error)`:

- `model="ADC"`, enabled and valid pin → `true`.
- `model="PCNT"`, enabled and valid pin → `true`.
- `model="UNKNOWN"` → `false` and non-empty error message.

The factory uses `SEMA_USE_SENSOR_ADC` and `SEMA_USE_SENSOR_PCNT`; no longer depends on `displayName` to enable those models. This prevents a visual catalog label from changing functional validation.

## 4. Build Matrix

```bash
pio run -j 1 \
  -e esp32doit-devkit-v1 -e esp32-s3-devkitc-1 \
  -e esp32-c6-devkitc-1 -e esp32-c3-devkitm-1 \
  -e esp32-s2-saola-1 -e esp32-wroom-32u -e demo \
  -e esp32-wroom-w5500 -e esp32-wroom-32u-32mb \
  -e esp32-wroom-pcb-w5500
```

The matrix checks ten configurations, including:

- C3/S2 with `SEMA_USE_WEB=0`, to detect couplings to web server.
- WROOM W5500, S3 W5500, and PCB W5500, for unique PHY and pin selection.
- WROOM-32U 16/32 MB and their partition tables.
- `demo`, which inherits WROOM and adds `SEMA_DEMO=1`.

The final run ended with `10 succeeded` and no `[FAILED]` markers. All ten V3 checks confirmed `1.117.0`, absence of `0.14.1`, and the required board identities; they also confirmed that `/api/v1/status` is absent from C3/S2. The restored normal WROOM firmware passed the `esp32-wroom-4mb` identity check again.

## 5. Binary Identity

For PCB environment:

```bash
strings .pio/build/esp32-wroom-pcb-w5500/firmware.bin | grep -F '1.117.0'
strings .pio/build/esp32-wroom-pcb-w5500/firmware.bin | grep -F 'esp32-wroom-pcb-w5500'
```

For modular WROOM repeat with `.pio/build/esp32doit-devkit-v1/firmware.bin` and `esp32-wroom-4mb`. `0.14.1` identifies the library in `library.json`, not the SEMA firmware.

At runtime, `GET /api/v1/system` must expose the same version and board. This on-device check requires hardware and is distinct from static string search.

## 6. Static Integration Validations

- No remaining `Forecast`, `DerivedEngine`, SEMA copy of `EthernetManager`, nor deleted Unity generators as active classes.
- `platformio.ini` does not contain a local `../ESP32-Base` dependency in production config nor SEMA 1.115/1.116 versions.
- `include/hw/HwProfile.hpp` exports `BASE_USE_WEB` and `BASE_USE_ETHERNET` consistent with `SEMA_USE_*` and contains preprocessor asserts to prevent divergences.
- Base does not publish `include/core/Version.hpp`, `include/hw/HwProfile.hpp`, nor `include/config_master.h`: those three files belong to the consumer.
- Base package contains `src/core/EthernetManager.cpp`.
- All four `test_sema_bridge.cpp` bridges (WROOM, C3, S2, and PCB/W5500) compiled and their executables exited `0`.
- The intentional C3 conflict with `BASE_USE_WEB=1` failed with the `BASE_USE_WEB must match SEMA_USE_WEB` diagnostic.
- Installed provenance is `ESP32-Base @ 0.14.1+sha.cd5854a`, required from `git+https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1`.

Base package inspection from its clone:

```bash
pio pkg pack . -o dist/ESP32-Base-0.14.1.tar.gz
```

File presence/absence must be checked inside the generated tar.

## 7. Runtime Functional Validations

With hardware and corresponding modules:

| Area | Check |
|------|-------|
| Configuration | `PUT /api/v1/config` valid persists; previous schema migrates; invalid rolls back |
| Sensors | Enabled models appear online and incompatible ones report error |
| History | `storage.backend=littlefs/flash/sd` writes to chosen backend; `history.prune` applies retention |
| RBAC | `viewer` cannot write, `operator` cannot execute admin functions, `admin` accesses OTA/restart |
| OTA | Incorrect SHA-256 rejected; with `otaPubKey`, invalid ECDSA signature rejected |
| Energy | In `LowPower`/`UltraLowPower`, outside AP and with sensors, sleep/wake observed by timer or rain |
| Network | LAN8720A and W5500 tested in their profiles, without assuming a build tests physical link |

No row is considered executed by compilation alone.

## 8. Manual Smoke Validation

1. Serial boot without errors and version `1.117.0`.
2. `GET /api/v1/system` with expected board, flash, and flags.
3. `GET /api/v1/health` consistent with connected sensors.
4. Config read/write with a key of appropriate role.
5. Backup export and controlled restore.
6. Recent and aggregated history in configured backend.
7. Dashboard and WebSocket in an environment with `SEMA_USE_WEB=1`.
8. OTA with artifact of same board and correct hash/signature.

## 9. Verified Final Artifacts

The final LittleFS generation ended with `9 succeeded`. Nineteen `dist/sema_1.117.0_*.bin` binaries were regenerated: nine production firmware images, nine filesystems, and one demo firmware image. The manifest retains nine boards, and all 18 OTA hashes were verified against the current files. `demo` remains outside `firmwares` and OTA discovery, but its binary is included in the prepared set.

The prepared release set contains 19 binaries plus `firmware_manifest.json` as the twentieth asset; this does not claim that the release is published. The final check printed `PASS: manifest version, 9 boards, 18 OTA hashes, 19 assets; demo excluded from OTA`.

## 10. Unimplemented Coverage

No native environment, code coverage, nor published firmware CI in the locally audited repo. Physical buses, analog precision, transceivers, and real battery life need instrumented tests. Documentation does not replace those measurements.

## See Also

- [Compilation and Flashing](Compilacion-y-flasheo.md)
- [Version Compatibility](Compatibilidad-de-versiones.md)
- [SENSOR_FACTORY](SENSOR_FACTORY.md) · [DERIVED](DERIVED.md) · [FORECAST](FORECAST.md)
- [ESP32-Base: integration](../esp32-base/Integracion-consumidores.md)