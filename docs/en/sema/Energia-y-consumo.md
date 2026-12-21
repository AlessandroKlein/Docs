---
tags:
  - sema
  - energy
  - consumption
---

# Energy and consumption

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

Management belongs to `base::PowerManager` and the `base::SemaCore` cycle. Battery
measurement and rain sensors belong to the SEMA domain.

## 1. Profiles

```cpp
enum class EnergyProfile : uint8_t {
  Performance, Normal, LowPower, UltraLowPower
};
```

| Profile | Configuration applied by `applyProfile()` | Deep sleep |
|---|---|---|
| `Performance` | Wi-Fi/BT not turned off for sleep; automatic light sleep off | No |
| `Normal` | Wi-Fi/BT off during sleep; light sleep from 100 ms | Does not enter by LowPower rule |
| `LowPower` | Light sleep from 500 ms; `sleepDurationSec=600` | Yes, if conditions are met |
| `UltraLowPower` | Light sleep from 1000 ms; `sleepDurationSec=3600` | Yes, if conditions are met |

`PowerManager::setProfile()` changes the profile and applies those values. The documented
`energy` JSON exposes `rain_pin`; do not assume a nonexistent web key `energy.profile`.
An application that wants to enable profiles must do so via the code API and verify
behavior on the board.

## 2. Automatic deep sleep cycle

After reading sensors, `SemaCore` evaluates:

```text
perfil LowPower o UltraLowPower
    + modo distinto de AP
    + al menos un sensor registrado
    + sleepDurationSec > 0
        → PowerManager::sleep(sources, sleepDuration)
```

Sources always include `Timer`; if `energy.rain_pin != 0`, GPIO is also configured
for rain. The call to `esp_deep_sleep_start()` does not return: the next boot must
be interpreted via the wake cause.

Therefore, **deep sleep already has a real caller in `SemaCore`**. It is not active in
the `Normal` profile by default nor in AP mode, and its electrical validation requires
hardware.

## 3. Energy API

| API | Function |
|---|---|
| `setProfile(EnergyProfile)` | Selects profile and applies parameters |
| `setConfig(const PowerEnergyConfig&)` | Adjusts energy configuration |
| `sleep(seconds)` | Deep sleep with configured duration and sources |
| `sleep(sources, seconds)` | Deep sleep with explicit sources |
| `prepareSleep(sources, seconds)` | Prepares wake sources without executing start in that function |
| `enableRainWakeup(pin)` | Configures rain gauge GPIO |
| `wakeReason()` | Returns ESP-IDF wake cause as integer |

`prepareSleep()` enables timer when duration is positive and processes GPIO, ULP,
touch, Wi-Fi/BT sources according to configuration and target capabilities.

## 4. Wake reasons

| Value | ESP-IDF Constant | Meaning |
|---:|---|---|
| 0 | `ESP_SLEEP_WAKEUP_UNDEFINED` | Reset not caused by exiting deep sleep |
| 2 | `ESP_SLEEP_WAKEUP_EXT0` | RTC_IO signal |
| 3 | `ESP_SLEEP_WAKEUP_EXT1` | RTC_CNTL signal |
| 4 | `ESP_SLEEP_WAKEUP_TIMER` | RTC Timer |
| 5 | `ESP_SLEEP_WAKEUP_TOUCHPAD` | Touchpad |
| 6 | `ESP_SLEEP_WAKEUP_ULP` | ULP program |
| 7 | `ESP_SLEEP_WAKEUP_GPIO` | GPIO on compatible targets/modes |
| 8 | `ESP_SLEEP_WAKEUP_UART` | UART on compatible modes |

Not all SoCs support all sources. The rain pin must be RTC-compatible and match the
configured level; wake and PCNT counting are independent functions.

## 5. Battery via ADC

An `ADC` sensor allows voltage measurement with a resistive divider:

```json
{
  "id": "BATT",
  "model": "ADC",
  "enabled": true,
  "pin": 34,
  "channel": "voltage",
  "unit": "V",
  "scale": 0.008864,
  "offset": 0.0,
  "samples": 16
}
```

The basic calculation is `value = raw × scale + offset`. The example corresponds
approximately to an 11:1 divider and 12-bit ADC with 3.3 V reference; it must be
adjusted to the actual circuit and calibrated. `samples` averages readings and
`filterConfig` allows the configurable filter supported by the driver.

Voltage appears in `/api/v1/sensors` and in history. The firmware does not derive
charge percentage, current, or Wh from that single channel on its own.

## 6. Rain, wake and counting

For a rain gauge, two conceptual configurations are needed:

1. A `PCNT` sensor with `channel="rain"`, pin, and correct `scale` to count pulses.
2. `energy.rain_pin` with a valid RTC GPIO if waking the station is desired.

`debounceUs` filters bounce in PCNT. Changing the wake pin does not configure the
sensor and vice versa.

## 7. Query and validation

```bash
curl http://sema-001.local/api/v1/energy
curl http://sema-001.local/api/v1/sensors
```

Hardware checklist:

- Profile applied and expected duration.
- No sleep entry in AP mode.
- Wake by timer at configured duration.
- Wake by a real rain pulse on a compatible pin.
- PCNT counting without duplicate bounce counts.
- Consumption measured with instrumentation, not estimated by profile name alone.
- Network reconnection and sensor resumption after each wake.

None of these measurements are claimed as executed in this documentation.

## 8. Pending

- Charge/MPPT management.
- Current and accumulated energy measurement.
- Discharge curves and state of charge by battery chemistry.
- Complete web configuration of profile and all wake sources.
- Autonomy validation on each PCB.

## See also

- [Sensors](Sensores.md) · [Storage and history](Almacenamiento-e-historico.md)
- [Diagnostics and health](Diagnostico-y-salud.md) · [ADR 0013](adr/0013-perfiles-energeticos-y-wake-por-lluvia.md)
