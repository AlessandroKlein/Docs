---
tags:
  - esp32-base
  - rtc
---

# RTC

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

`base::RtcManager` implementa relojes I²C, SPI y 3-wire con drivers nativos bit-banged;
no añade una dependencia RTC externa.

## Modelos y flags

| `RtcType` | Bus | Flag |
|---|---|---|
| `DS3231_I2C` | I²C, dirección default `0x68` | `BASE_USE_RTC_DS3231` |
| `DS3234_SPI` | SPI | `BASE_USE_RTC_DS3234` |
| `PCF2129_SPI` | SPI; también PCF2127 | `BASE_USE_RTC_PCF2129` |
| `DS1305_SPI` | SPI; también DS1306 | `BASE_USE_RTC_DS1305` |
| `DS1302_SPI` | 3-wire RST/CLK/DAT | `BASE_USE_RTC_DS1302` |
| `NONE` | Sin RTC | Todos off |

Todos quedan deshabilitados por defecto. `SemaCore` incluye el manager y expone `rtc()`
cuando al menos uno está activo.

## `RtcConfig`

```cpp
RtcType type = RtcType::NONE;
bool enabled = false;
uint8_t csPin = 0;
uint8_t spiMode = 0;
uint32_t spiClock = 1000000;
uint8_t i2cAddress = 0x68;
uint8_t rstPin = 0;
uint8_t clkPin = 0;
uint8_t datPin = 0;
bool useTemperatureComp = false;
bool useTrickleCharge = false;
bool enableAlarm = false;
uint8_t alarmPin = 0;
```

El `Config` general contiene `RtcConfig rtc`. Elegí modo y reloj SPI según el datasheet:
los comentarios del header indican hasta 4 MHz para DS3234 y 1 MHz para PCF2129; no uses
el default como validación eléctrica.

## API

```cpp
void apply(const RtcConfig& cfg);
bool begin();
bool setTime(time_t epoch);
time_t getTime();
float getTemperature();
bool setAlarm(time_t epoch, uint8_t match);
void disableAlarm();
bool isRunning() const;
const RtcConfig& config() const;
bool ready() const;
```

- `apply()` guarda la configuración; `begin()` inicializa el modelo seleccionado.
- `setTime()`/`getTime()` usan `time_t` epoch.
- `getTemperature()` aplica a DS3231, DS3234 y PCF2129; no es una capacidad universal.
- `setAlarm()` usa `match`: 0=segundo, 1=minuto, 2=hora, 3=día.
- `ready()` informa inicialización correcta; no prueba por sí solo la batería o precisión.

## Ejemplo DS3231

```cpp
base::RtcConfig cfg;
cfg.type = base::RtcType::DS3231_I2C;
cfg.enabled = true;
cfg.i2cAddress = 0x68;

base::SemaCore::instance().rtc().apply(cfg);
bool ok = base::SemaCore::instance().rtc().begin();
```

En una aplicación normal, la configuración se carga desde `Config` y `SemaCore::applyRtc()`
realiza la aplicación correspondiente.

## Validación con hardware

Comprobar dirección, nivel lógico, pull-ups, CS separado, batería, deriva y alarmas con el
chip real. La compilación de un flag no demuestra que el reloj esté presente ni que
conserve la hora.

Ver [Hardware y pines](Hardware-y-pines.md) y [API y módulos](API-y-modulos.md).
