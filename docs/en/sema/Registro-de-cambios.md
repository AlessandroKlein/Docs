---
tags:
  - sema
  - changes
---

# Per-file changelog

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-16 | **Firmware:** v1.117.0

Which files changed in each release and **why** (the commit message that motivated it). This is the
per-file companion to the [CHANGELOG](CHANGELOG.md): the CHANGELOG summarizes *what changed*
in each version, while this log states *which files* changed and with which commit.

- **v1.34.0 → v1.103.0**: entries generated from the actual git history
  (`git log --name-only`) — one row per file with the commit(s) that touched it.
- **v1.6.0 → v1.33.0**: manually curated entries (original format).
- The `CHANGELOG.md · firmware_manifest.json · include/core/Version.hpp · docs/*`
  rows group release housekeeping (version bump, manifest, documentation).
- For the functional details of each version, use the [CHANGELOG](CHANGELOG.md);
  for conventions, see [Versioning](VERSIONADO.md).

---

## v1.117.0 — 2026-12-16

| File | Change |
|---------|--------|
| `platformio.ini` | Version 1.117.0 in ten environments, `test_build_src`, Base 0.14.1 dependency by tag, and flag cleanup |
| `include/core/Version.hpp` | SEMA version and identity export to `BASE_*` |
| `include/hw/HwProfile.hpp` · `include/config_master.h` | SEMA/Base bridge, defaults, and single PHY selection |
| `src/main.cpp` | Hook registration and `PIO_UNIT_TESTING` guards |
| `src/core/sensors/SemaSensorFactory.cpp` | ADC/PCNT validation based on sensor flags |
| `test/test_derived_calculator/test_main.cpp` · `test/test_forecast/test_main.cpp` · `test/test_sensor_factory/test_main.cpp` | Three isolated Arduino suites; compilation/linking verified and 14/14, 13/13, and 3/3 execution on CP210x `COM4` |
| `include/core/prediction/ForecastEngine.hpp` · `src/core/prediction/ForecastEngine.cpp` | Signed rain exponent and PM10 model selection corrected |
| `src/core/SemaGlue.cpp` · `DerivedCalculator.*` | Active domain connected to `base::CoreHooks` |
| `src/core/EthernetManager.cpp` | SEMA copy removed; Base 0.14.1 owns the implementation |
| `Forecast.*` · `DerivedEngine.*` · `unity_build*` · `build_response_file.py` · `src/unity_build.cpp` | Legacy engines and workarounds with no consumers removed |
| `dist/sema_1.117.0_*.bin` · `firmware_manifest.json` | Nineteen binaries regenerated and 18 OTA hashes verified for nine boards; `demo` excluded from OTA |
| `CHANGELOG.md` · `README.md` · `docs/*` | Migration, cleanup, and `gh` workflow documented |

## v1.103.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): MAX14830 with 4 UART ports |
| `src/core/ConfigManager.cpp` | feat(web): MAX14830 with 4 UART ports |
| `src/core/web/HttpServer.cpp` | feat(web): MAX14830 with 4 UART ports |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): MAX14830 with 4 UART ports |



## v1.102.0 — 2026-10-08

| File | Change |
|---------|--------|
| `gen_gridstack.py` | chore(web): remove data/ + onStaticFile/LittleFS from the web UI |
| `include/core/web/HttpServer.hpp` | chore(web): remove data/ + onStaticFile/LittleFS from the web UI |
| `src/core/web/HttpServer.cpp` | chore(web): remove data/ + onStaticFile/LittleFS from the web UI |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | chore(web): remove data/ + onStaticFile/LittleFS from the web UI |


## v1.101.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): I2C/UART bus selector via SPI expanders |
| `src/core/ConfigManager.cpp` | feat(web): I2C/UART bus selector via SPI expanders |
| `src/core/web/HttpServer.cpp` | feat(web): I2C/UART bus selector via SPI expanders |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): I2C/UART bus selector via SPI expanders |


## v1.100.0 — 2026-10-08

| File | Change |
|---------|--------|
| `gen_gridstack.py` | feat(web): gridstack embedded in PROGMEM with gzip |
| `src/core/web/GridstackAssets.h` | feat(web): gridstack embedded in PROGMEM with gzip |
| `src/core/web/HttpServer.cpp` | feat(web): gridstack embedded in PROGMEM with gzip |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): gridstack embedded in PROGMEM with gzip |


## v1.99.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): show expanders with CS in Bus pins |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): show expanders with CS in Bus pins |


## v1.98.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): MAX14830/SC18IS602B SPI expanders |
| `src/core/ConfigManager.cpp` | feat(web): MAX14830/SC18IS602B SPI expanders |
| `src/core/web/HttpServer.cpp` | feat(web): MAX14830/SC18IS602B SPI expanders |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): MAX14830/SC18IS602B SPI expanders |


## v1.97.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/hw/HwProfile.hpp` | fix(hw): visible reserved pins + WROOM SPI remapped |
| `src/core/ConfigManager.cpp` | fix(hw): visible reserved pins + WROOM SPI remapped |
| `src/core/web/HttpServer.cpp` | fix(hw): visible reserved pins + WROOM SPI remapped |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(hw): visible reserved pins + WROOM SPI remapped |


## v1.96.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): I2C with its own save + restart |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): I2C with its own save + restart |


## v1.95.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(hw): reserve SPI + conditional RMII |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(hw): reserve SPI + conditional RMII |


## v1.94.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): editable bus pins + SD CS moved |
| `include/core/web/HttpServer.hpp` | feat(web): editable bus pins + SD CS moved |
| `src/core/ConfigManager.cpp` | feat(web): editable bus pins + SD CS moved |
| `src/core/web/HttpServer.cpp` | feat(web): editable bus pins + SD CS moved |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): editable bus pins + SD CS moved |


## v1.93.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): reserve MCP pins configured as in/out |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): reserve MCP pins configured as in/out |


## v1.92.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/ConfigManager.cpp` | feat(web): separate General section, SD CS dropdown, conditional buses, MCP23S17 demo |
| `src/core/web/HttpServer.cpp` | feat(web): separate General section, SD CS dropdown, conditional buses, MCP23S17 demo |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): separate General section, SD CS dropdown, conditional buses, MCP23S17 demo |


## v1.91.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): MCP23S17 as expander (pins in selectors) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): MCP23S17 as expander (pins in selectors); docs: pin table per board (WROOM + S3) |


## v1.90.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): custom modals (replace confirm/alert) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): custom modals (replace confirm/alert) |


## v1.89.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/ConfigManager.cpp` | fix(hw): reserved pins do not appear + non-overlapping defaults |
| `src/core/web/HttpServer.cpp` | fix(hw): reserved pins do not appear + non-overlapping defaults |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(hw): reserved pins do not appear + non-overlapping defaults |


## v1.88.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): polished CSS + occupied pins disabled |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): polished CSS + occupied pins disabled |


## v1.87.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): remove card footer (sensor_id/quality) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): remove card footer (sensor_id/quality) |


## v1.86.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): card names in Spanish + more translations |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): card names in Spanish + more translations; docs: clarify revocable keys (extra_keys) in PENDIENTES |


## v1.85.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): separate WiFi and mDNS + temp label |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): separate WiFi and mDNS + temp label |


## v1.84.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): increase JSON size for /api/v1/system for WiFi data |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): increase JSON size for /api/v1/system for WiFi data |


## v1.83.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/network/WiFiManager.hpp` | fix(web): ESP temp corrected, mDNS toggle, and styles |
| `src/core/SemaCore.cpp` | fix(web): ESP temp corrected, mDNS toggle, and styles |
| `src/core/network/WiFiManager.cpp` | fix(web): ESP temp corrected, mDNS toggle, and styles |
| `src/core/web/HttpServer.cpp` | fix(web): ESP temp corrected, mDNS toggle, and styles |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): ESP temp corrected, mDNS toggle, and styles |


## v1.82.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): password eye, advanced config, WiFi data, single I2C bus |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): password eye, advanced config, WiFi data, single I2C bus |


## v1.81.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/SemaCore.hpp` | feat(demo): derived quantities + ESP data in system |
| `src/core/SemaCore.cpp` | feat(demo): derived quantities + ESP data in system |
| `src/core/web/HttpServer.cpp` | feat(demo): derived quantities + ESP data in system |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(demo): derived quantities + ESP data in system |


## v1.80.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): GPIO pin selectors (unassigned + free) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): GPIO pin selectors (unassigned + free) |


## v1.79.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(demo): more complete mock data (battery, solar, pm10, gusts) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(demo): more complete mock data (battery, solar, pm10, gusts) |


## v1.78.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(demo): convert values when changing units |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(demo): convert values when changing units |


## v1.77.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): unify nav and translate section titles |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): unify nav and translate section titles |


## v1.76.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/ConfigManager.cpp` | fix(core): recover saving when NVS is full |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(core): recover saving when NVS is full; docs: remove multi-language support (PENDIENTES.md) |


## v1.75.0 — 2026-10-08

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): multi-language es/en |
| `src/core/ConfigManager.cpp` | feat(web): multi-language es/en |
| `src/core/web/HttpServer.cpp` | feat(web): multi-language es/en |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): multi-language es/en |


## v1.74.0 — 2026-10-08

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): include kThemeJs on configuration pages |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): include kThemeJs on configuration pages |


## v1.73.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): metric/imperial unit selector |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): metric/imperial unit selector; docs: remove per-section pages (PENDIENTES.md) |


## v1.72.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | feat(web): per-section pages /sensors and /events |
| `src/core/web/HttpServer.cpp` | feat(web): per-section pages /sensors and /events |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): per-section pages /sensors and /events |


## v1.71.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | refactor(web): remove GPIO Outputs/Inputs section |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | refactor(web): remove GPIO Outputs/Inputs section; docs: remove tiered aggregation (PENDIENTES.md) |


## v1.70.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/storage/HistoryStore.hpp` | feat(storage): tiered aggregation of history |
| `src/core/SemaCore.cpp` | feat(storage): tiered aggregation of history |
| `src/core/storage/HistoryStore.cpp` | feat(storage): tiered aggregation of history |
| `src/core/web/HttpServer.cpp` | feat(storage): tiered aggregation of history |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(storage): tiered aggregation of history |


## v1.69.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/hw/HwProfile.hpp` | feat(hw): disable shift registers by flag |
| `src/core/SemaCore.cpp` | feat(hw): disable shift registers by flag |
| `src/core/web/HttpServer.cpp` | feat(hw): disable shift registers by flag |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(hw): disable shift registers by flag |


## v1.68.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(storage): configurable microSD + history on SD |
| `include/core/storage/HistoryStore.hpp` | feat(storage): configurable microSD + history on SD |
| `src/core/ConfigManager.cpp` | feat(storage): configurable microSD + history on SD |
| `src/core/SemaCore.cpp` | feat(storage): configurable microSD + history on SD |
| `src/core/storage/HistoryStore.cpp` | feat(storage): configurable microSD + history on SD |
| `src/core/web/HttpServer.cpp` | feat(storage): configurable microSD + history on SD |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(storage): configurable microSD + history on SD; docs: remove hierarchical watchdog (PENDIENTES.md) |


## v1.67.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/HealthMonitor.hpp` | feat(core): per-task hierarchical watchdog |
| `src/core/HealthMonitor.cpp` | feat(core): per-task hierarchical watchdog |
| `src/core/SemaCore.cpp` | feat(core): per-task hierarchical watchdog |
| `src/core/web/HttpServer.cpp` | feat(core): per-task hierarchical watchdog |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(core): per-task hierarchical watchdog |


## v1.66.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/hw/HwProfile.hpp` | feat(web): per-board bus pins + SPI SD |
| `src/core/web/HttpServer.cpp` | feat(web): per-board bus pins + SPI SD |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): per-board bus pins + SPI SD; docs: remove completed pending items (PENDIENTES.md) |


## v1.65.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/Time.hpp` | feat(core): time zone + fail-safe config |
| `src/core/ConfigManager.cpp` | feat(core): time zone + fail-safe config |
| `src/core/SemaCore.cpp` | feat(core): time zone + fail-safe config |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(core): time zone + fail-safe config |


## v1.64.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): cascaded registers + expander tooltips |
| `include/core/ShiftRegisterManager.hpp` | feat(web): cascaded registers + expander tooltips |
| `src/core/ConfigManager.cpp` | feat(web): cascaded registers + expander tooltips |
| `src/core/SemaCore.cpp` | feat(web): cascaded registers + expander tooltips |
| `src/core/ShiftRegisterManager.cpp` | feat(web): cascaded registers + expander tooltips |
| `src/core/web/HttpServer.cpp` | feat(web): cascaded registers + expander tooltips |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): cascaded registers + expander tooltips |


## v1.63.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/hw/HwProfile.hpp` | feat(hw): official RMII Ethernet pins documented |
| `src/core/web/HttpServer.cpp` | feat(hw): official RMII Ethernet pins documented |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(hw): official RMII Ethernet pins documented |


## v1.62.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(hw): MCP23S17 (SPI) + register with per-chip LATCH |
| `include/core/ShiftRegisterManager.hpp` | feat(hw): MCP23S17 (SPI) + register with per-chip LATCH |
| `src/core/ConfigManager.cpp` | feat(hw): MCP23S17 (SPI) + register with per-chip LATCH |
| `src/core/ShiftRegisterManager.cpp` | feat(hw): MCP23S17 (SPI) + register with per-chip LATCH |
| `src/core/web/HttpServer.cpp` | feat(hw): MCP23S17 (SPI) + register with per-chip LATCH |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(hw): MCP23S17 (SPI) + register with per-chip LATCH |


## v1.61.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): separate expanders (MCP23017 + register + GPIO) |
| `src/core/ConfigManager.cpp` | feat(web): separate expanders (MCP23017 + register + GPIO) |
| `src/core/web/HttpServer.cpp` | feat(web): separate expanders (MCP23017 + register + GPIO) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): separate expanders (MCP23017 + register + GPIO) |


## v1.60.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): ADS1115 channel from analog sensor |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): ADS1115 channel from analog sensor |


## v1.59.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): ADS1115 channel + quantity |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): ADS1115 channel + quantity |


## v1.58.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/sensors/Ds18b20Sensor.hpp` | feat(sensors): DS18B20 reading by ROM address |
| `src/core/SemaCore.cpp` | feat(sensors): DS18B20 reading by ROM address |
| `src/core/sensors/Ds18b20Sensor.cpp` | feat(sensors): DS18B20 reading by ROM address |
| `src/core/sensors/SensorFactory.cpp` | feat(sensors): DS18B20 reading by ROM address |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(sensors): DS18B20 reading by ROM address |


## v1.57.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | fix(web): DS18B20 single pin + ROM address |
| `src/core/ConfigManager.cpp` | fix(web): DS18B20 single pin + ROM address |
| `src/core/web/HttpServer.cpp` | fix(web): DS18B20 single pin + ROM address |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): DS18B20 single pin + ROM address |


## v1.56.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): ADC source + multiple DS18B20 sensors |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): ADC source + multiple DS18B20 sensors |


## v1.55.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): specific sensors (wind vane, rain, wind, battery) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): specific sensors (wind vane, rain, wind, battery) |


## v1.54.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): sensor tooltips + clear names |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): sensor tooltips + clear names |


## v1.53.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | feat(web): fix switches + expanders/outputs |
| `src/core/web/HttpServer.cpp` | feat(web): fix switches + expanders/outputs |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): fix switches + expanders/outputs |


## v1.52.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | fix(web): sensors disabled by default + I2C address |
| `src/core/ConfigManager.cpp` | fix(web): sensors disabled by default + I2C address |
| `src/core/web/HttpServer.cpp` | fix(web): sensors disabled by default + I2C address |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): sensors disabled by default + I2C address |


## v1.51.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | feat(web): sensor config + pins |
| `src/core/web/HttpServer.cpp` | feat(web): sensor config + pins |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): sensor config + pins |


## v1.50.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | feat(web): public dashboard + footer |
| `src/core/web/HttpServer.cpp` | feat(web): public dashboard + footer |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): public dashboard + footer |


## v1.49.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/ConfigManager.cpp` | fix(web): persistent layout + edit mode + charts |
| `src/core/web/HttpServer.cpp` | fix(web): persistent layout + edit mode + charts |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): persistent layout + edit mode + charts |


## v1.48.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | fix(web): mkey collision + separate NVS layout + demo history |
| `include/core/web/HttpServer.hpp` | fix(web): mkey collision + separate NVS layout + demo history |
| `src/core/ConfigManager.cpp` | fix(web): mkey collision + separate NVS layout + demo history |
| `src/core/web/HttpServer.cpp` | fix(web): mkey collision + separate NVS layout + demo history |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): mkey collision + separate NVS layout + demo history |


## v1.47.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): dashboard Loading (IIFE) + OTA progress |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): dashboard Loading (IIFE) + OTA progress |


## v1.46.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): JSON buffer + sensor pins |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): JSON buffer + sensor pins |


## v1.45.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): PUT config webAuthed + NTP clock card |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): PUT config webAuthed + NTP clock card |


## v1.44.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | feat(demo): demo mode + sensors page + mDNS + OTA manifest |
| `include/hw/HwProfile.hpp` | feat(demo): demo mode + sensors page + mDNS + OTA manifest |
| `platformio.ini` | feat(demo): demo mode + sensors page + mDNS + OTA manifest |
| `src/core/web/HttpServer.cpp` | feat(demo): demo mode + sensors page + mDNS + OTA manifest |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(demo): demo mode + sensors page + mDNS + OTA manifest |


## v1.43.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/network/WiFiManager.cpp` | feat(web): unified dashboard/config CSS + sanitized mDNS |
| `src/core/web/HttpServer.cpp` | feat(web): unified dashboard/config CSS + sanitized mDNS |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): unified dashboard/config CSS + sanitized mDNS |


## v1.42.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | fix(web): unified auth on config pages + NTP listing + dashboard |
| `src/core/web/HttpServer.cpp` | fix(web): unified auth on config pages + NTP listing + dashboard |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): unified auth on config pages + NTP listing + dashboard |


## v1.41.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): /config/* routes + NTP + OTA check + clean dashboard |
| `include/core/web/HttpServer.hpp` | feat(web): /config/* routes + NTP + OTA check + clean dashboard |
| `src/core/ConfigManager.cpp` | feat(web): /config/* routes + NTP + OTA check + clean dashboard |
| `src/core/SemaCore.cpp` | feat(web): /config/* routes + NTP + OTA check + clean dashboard |
| `src/core/web/HttpServer.cpp` | feat(web): /config/* routes + NTP + OTA check + clean dashboard |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): /config/* routes + NTP + OTA check + clean dashboard |


## v1.40.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): multi-page + static IP + API keys |
| `include/core/network/WiFiManager.hpp` | feat(web): multi-page + static IP + API keys |
| `include/core/web/HttpServer.hpp` | feat(web): multi-page + static IP + API keys |
| `src/core/ConfigManager.cpp` | feat(web): multi-page + static IP + API keys |
| `src/core/SemaCore.cpp` | feat(web): multi-page + static IP + API keys |
| `src/core/network/WiFiManager.cpp` | feat(web): multi-page + static IP + API keys |
| `src/core/web/HttpServer.cpp` | feat(web): multi-page + static IP + API keys |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): multi-page + static IP + API keys |


## v1.39.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): no flicker + robust WiFi scan |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): no flicker + robust WiFi scan |


## v1.38.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | fix(web): gridstack without overlap (removeAll + compact) |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(web): gridstack without overlap (removeAll + compact) |


## v1.37.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/ConfigManager.hpp` | feat(web): WiFi scan, user/pass login, navbar, auto-restart |
| `include/core/web/HttpServer.hpp` | feat(web): WiFi scan, user/pass login, navbar, auto-restart |
| `src/core/ConfigManager.cpp` | feat(web): WiFi scan, user/pass login, navbar, auto-restart |
| `src/core/web/HttpServer.cpp` | feat(web): WiFi scan, user/pass login, navbar, auto-restart |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): WiFi scan, user/pass login, navbar, auto-restart |


## v1.36.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | fix(config): 16KB JSON buffer + separate WiFi network |
| `src/core/ConfigManager.cpp` | fix(config): 16KB JSON buffer + separate WiFi network |
| `src/core/web/HttpServer.cpp` | fix(config): 16KB JSON buffer + separate WiFi network |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | fix(config): 16KB JSON buffer + separate WiFi network |


## v1.35.0 — 2026-10-07

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` | feat(ota): SHA-256 integrity verification |
| `src/core/web/HttpServer.cpp` | feat(ota): SHA-256 integrity verification |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(ota): SHA-256 integrity verification |


## v1.34.0 — 2026-10-07

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | feat(web): persistent light/dark theme |
| `CHANGELOG.md` · `firmware_manifest.json` · `include/core/Version.hpp` · `docs/*` | feat(web): persistent light/dark theme |

## v1.33.0

| File | Change |
|---------|--------|
| `src/core/storage/HistoryStore.*` | time-based retention (`prune`) |
| `src/core/web/HttpServer.cpp` | `/api/v1/history?format=csv` + CSV button |
| `src/core/SemaCore.cpp` | periodic history pruning |

## v1.32.0

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | charts with series, axes, and ranges |
| `docs/ETHERNET-Y-BUILDFLAGS.md` | Ethernet documentation + build_flags |

## v1.31.0

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | card catalog + add/remove + charts |

## v1.30.0

| File | Change |
|---------|--------|
| `data/gridstack-all.min.js` + `gridstack.min.css` | Gridstack served from LittleFS |
| `src/core/web/HttpServer.*` | `/gridstack.min.css` and `/gridstack-all.min.js` routes |
| `platformio.ini` | `board_build.filesystem = littlefs` |

## v1.29.0

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | Gridstack dashboard + `/wind/resistors` and `/dashboard/layout` endpoints |
| `src/core/derived/DerivedCalculator.cpp` | wind vane using an 8-resistor table |
| `ConfigManager` | `system.wind_resistors[]`, `wind_rpull`, `dashboard_layout` |

## v1.28.0

| File | Change |
|---------|--------|
| `include/core/derived/DerivedCalculator.hpp` + `.cpp` | derived quantities + units |
| `include/core/ConfigManager.hpp` + `.cpp` | `system.units`/`altitude`/wind vane + `sensors[].enabled` |
| `src/core/web/HttpServer.*` | `/api/v1/sensors` (derived) + `/api/v1/wind/north` |

## v1.27.0

| File | Change |
|---------|--------|
| `firmware_manifest.json` | multi-chip (one binary + SHA per board) |
| `partitions_{4,8,16}mb.csv` | partition tables by flash size |
| `platformio.ini` | `esp32-wroom-32u` env (16 MB) + partitions per env |
| `HwProfile.hpp` | `SEMA_BOARD_ID` + `SEMA_FLASH_MB` + `BOARD_ESP32_WROOM32U` |

## v1.26.0

| File | Change |
|---------|--------|
| `include/hw/HwProfile.hpp` | hardware profile (board + features + pins) |
| `platformio.ini` | feature and variant `build_flags` |
| `SemaCore`/`HttpServer`/managers | conditional compilation `#if SEMA_USE_*` |

## v1.25.0

| File | Change |
|---------|--------|
| `src/core/EthernetManager.cpp` | W5500 via ESP-IDF `esp_eth` driver (integrated with lwIP) |
| `include/core/ConfigManager.hpp` + `.cpp` | `irq`/`sck`/`miso`/`mosi` fields |

## v1.24.0

| File | Change |
|---------|--------|
| `include/core/EthernetManager.hpp` + `.cpp` | LAN8720A Ethernet (native) / W5500 (SPI) |
| `include/core/ConfigManager.hpp` + `.cpp` | `ethernet` section |
| `platformio.ini` | `[env:base]` + `build_flags` (`BOARD_ESP32_WROOM`/`BOARD_ESP32_S3`) |

## v1.23.0

| File | Change |
|---------|--------|
| `include/core/ZigbeeManager.hpp` + `.cpp` | new Zigbee support (ZNP over UART) |
| `include/core/ConfigManager.hpp` + `.cpp` | `zigbee` section |
| `src/core/web/HttpServer.*` | `/api/v1/zigbee` GET/POST |

## v1.22.0

| File | Change |
|---------|--------|
| `include/core/LoraManager.hpp` + `.cpp` | new LoRa SX1262 support (RadioLib) |
| `include/core/ConfigManager.hpp` + `.cpp` | `lora` section |
| `src/core/web/HttpServer.*` | `/api/v1/lora` GET/POST |

## v1.21.0

| File | Change |
|---------|--------|
| `include/core/CanManager.hpp` + `.cpp` | new CAN/TWAI support |
| `include/core/ConfigManager.hpp` + `.cpp` | `can` section |
| `src/core/web/HttpServer.*` | `/api/v1/can` GET/POST |

## v1.20.0

| File | Change |
|---------|--------|
| `include/core/ModbusManager.hpp` + `.cpp` | new Modbus RTU master |
| `include/core/ConfigManager.hpp` + `.cpp` | `modbus` section |
| `src/core/web/HttpServer.*` | `/api/v1/modbus` |

## v1.19.0

| File | Change |
|---------|--------|
| `include/core/sensors/SolarSensor.hpp` + `.cpp` | new SOLAR driver |
| `src/core/sensors/SensorFactory.cpp` | `"SOLAR"` registration |

## v1.18.0

| File | Change |
|---------|--------|
| `include/core/sensors/CoSensor.hpp` + `.cpp` | new CO driver |
| `src/core/sensors/SensorFactory.cpp` | `"CO"` registration |

## v1.17.0

| File | Change |
|---------|--------|
| `include/core/ShiftRegisterManager.hpp` + `.cpp` | new (74HC595/74HC165) |
| `include/core/ConfigManager.hpp` + `.cpp` | `shift_register` section |
| `src/core/web/HttpServer.*` | `/api/v1/shift` GET/POST |

## v1.16.0

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | `SameSite=Strict` cookie on login/logout |
| `include/core/Version.hpp` | `1.16.0` |
| `firmware_manifest.json`, `CHANGELOG.md`, `docs/*` | version and docs |

## v1.15.0

| File | Change |
|---------|--------|
| `include/core/sensors/Ads1115Sensor.hpp` + `.cpp` | new ADS1115 driver |
| `src/core/sensors/SensorFactory.cpp` | `"ADS1115"` registration |
| `platformio.ini` | ADS1X15 library |

## v1.14.0

| File | Change |
|---------|--------|
| `include/core/GpioManager.hpp` + `.cpp` | MCP23017 support (`expander_addr`) |
| `include/core/ConfigManager.hpp` + `.cpp` | `expander_addr` field in `GpioSpec` |
| `platformio.ini` | MCP23017 library |

## v1.13.0

| File | Change |
|---------|--------|
| `include/core/sensors/As3935Sensor.hpp` + `.cpp` | new AS3935 driver |
| `src/core/sensors/SensorFactory.cpp` | `"AS3935"` registration |
| `platformio.ini` | SparkFun AS3935 library |

## v1.12.0

| File | Change |
|---------|--------|
| `include/core/web/HttpServer.hpp` + `.cpp` | session expiration (1 h) |

## v1.11.0

| File | Change |
|---------|--------|
| `include/core/publishers/MqttPublisher.hpp` + `.cpp` | `configure(..., user, pass)` |
| `include/core/ConfigManager.hpp` + `.cpp` | `mqtt_user` / `mqtt_pass` |

## v1.10.0

| File | Change |
|---------|--------|
| `include/core/sensors/Sgp30Sensor.hpp` + `.cpp` | new SGP30 driver |
| `platformio.ini` | SGP30 library |

## v1.9.0

| File | Change |
|---------|--------|
| `include/core/sensors/SensorManager.hpp` | `clear()` |
| `src/core/SemaCore.cpp` + `.hpp` | `applySensors()` (sensor hot reload) |

## v1.8.0

| File | Change |
|---------|--------|
| `include/core/publishers/HttpPublisher.hpp` / `MqttPublisher.hpp` | config setters |
| `src/core/SemaCore.cpp` + `.hpp` | `applyPublishers()` + publishers as members |

## v1.7.0

| File | Change |
|---------|--------|
| `include/core/GpioManager.hpp` + `.cpp` | new (standalone GPIO) |
| `include/core/ConfigManager.hpp` + `.cpp` | `gpio[]` |
| `src/core/web/HttpServer.*` | `/api/v1/gpio` GET/POST |

## v1.6.0

| File | Change |
|---------|--------|
| `src/core/web/HttpServer.cpp` | login rate limiting |

---

## See also

- [CHANGELOG](CHANGELOG.md) · [Evolution](Evolucion.md) · [Improvements and roadmap](Mejoras-y-roadmap.md)
- [Code reference](Referencia-de-codigo.md) · [Development guide](Guia-de-desarrollo.md) · [Home](Home.md)
