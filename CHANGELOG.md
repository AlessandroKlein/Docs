# CHANGELOG — Docs

## [1.1.0] — 2026-12-21

### SEMA 1.117.0
- Reorganized the SEMA navigation into thematic groups without moving stable public URLs.
- Audited the Spanish documentation against the firmware and added complete English mirrors, including ADRs and changelogs.
- Consolidated the guide, continuation, pending-work, improvements, and Base-extraction documents, with redirects for all five legacy URLs.
- Documented the ESP32-Base v0.14.1 integration, ADC/PCNT validation, and ForecastEngine signed rain-decay/PM10 model-selection fixes.
- Synchronized final observed verification: DerivedCalculator 14/14, ForecastEngine 13/13, and SemaSensorFactory 3/3 on CP210x COM4; ten successful normal builds and three compile/link-only suites; V3/V4 checks and restored WROOM firmware; nine LittleFS images, 19 prepared binaries, and 18 verified OTA hashes, with demo excluded only from OTA discovery. Compilation and hardware execution are explicitly distinguished, and no release publication is claimed.

### ESP32-Base 0.14.1
- Added a dedicated bilingual section covering getting started, architecture, real APIs/modules, compatibility, hardware/pins, RTC, SPI ADC, GPIO expansion, Ethernet, and consumer integration.
- Documented the consumer-owned header contract and the immutable tagged dependency model.

### Validation and deployment
- Added `scripts/validate_docs.py` for navigation coverage, English mirrors, redirect destinations, and relative Markdown links.
- Added `mkdocs-redirects` and PyYAML to the deployment workflow, with validation before `mkdocs build`.
