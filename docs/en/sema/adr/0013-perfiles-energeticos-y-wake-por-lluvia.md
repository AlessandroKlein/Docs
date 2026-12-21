---
tags:
  - sema
  - adr
  - energy
---

# 0013. Energy profiles and rain wake-up

> **Type:** Convention (ADR) | **Status:** Accepted | **Date:** 2026-10-03
> **Firmware:** v1.117.0 | **Origin decision:** D-0021, D-0022, D-0054

## Tracking in 1.117.0

`SemaCore` does invoke `PowerManager::sleep()` after reading sensors when the profile is
LowPower/UltraLowPower, not in AP, there are sensors, and the duration is positive. Timer and
rain wake are implemented; profile activation and actual consumption are validated
separately.

## Context

A battery-powered station cannot keep Wi-Fi, web, and continuous reading alive without draining.
But sleeping "blindly" loses precisely the event that matters: the start of
rain. A centralized sleep/wake cycle is needed that can also wake up
from the rain gauge.

## Decision

1. **D-0021 — Deep Sleep + Wake-up Manager**: centralized sleep/wake cycle (RTC,
   GPIO INT, rain) according to the energy profile.
2. **D-0022 — Rain as wake-up**: the rain gauge GPIO/INT wakes the station
   and increments the pulse counter.
3. **D-0054 — Four consumption profiles**: `Performance`, `Normal`, `LowPower`, and
   `UltraLowPower`; each defines reading frequency, connectivity, sleep, and
   wake-up sources according to capabilities.

Verifiable implementation (`include/core/PowerManager.hpp`,
`src/core/PowerManager.cpp`):

| Element | Status |
|---------|--------|
| `EnergyProfile` + `energyProfileName()` → `performance`, `normal`, `low_power`, `ultra_low_power` | ✅ |
| Default profile | `Normal` |
| `sleep(seconds)` → `esp_sleep_enable_timer_wakeup` + `esp_deep_sleep_start()` | ✅ (primitive) |
| `enableRainWakeup(pin)` → `esp_sleep_enable_ext0_wakeup(pin, 1)` | ✅ (armed if `energy.rain_pin != 0`) |
| `wakeReason()` → `esp_sleep_get_wakeup_cause()` | ✅ (exposed in `/api/v1/energy`) |

## Consequences

- ✅ The rain gauge can wake the station on a pulse (HIGH level) and the pulse
  count continues in PCNT.
- ✅ `GET /api/v1/energy` returns `profile` and `wake_reason`; the `wake_reason` is also
  printed at boot over serial.
- ✅ `SemaCore` calls `PowerManager::sleep()` in `LowPower`/`UltraLowPower` when AP mode
  is off, sensors exist, and the duration is positive. Timer and rain wake are implemented
  paths.
- ⚠️ Effective profile activation, physical wake, and real consumption require hardware
  validation; these code paths do not prove electrical autonomy.
- ⚠️ `energy.rain_pin` uses an RTC-capable GPIO and `ext0` (single pin, HIGH level);
  requires that the chosen pin supports RTC and is not occupied by another peripheral.

## See also

- [Decisions](../Decisiones.md) · [Energy and consumption](../Energia-y-consumo.md) ·
  [Sensors](../Sensores.md) · [Identity and states](../Identidad-y-estados.md)
