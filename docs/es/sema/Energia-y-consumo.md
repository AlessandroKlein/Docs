---
tags:
  - sema
  - energia
  - consumo
---

# Energía y consumo

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

La gestión pertenece a `base::PowerManager` y al ciclo de `base::SemaCore`. La medición
de batería y los sensores de lluvia pertenecen al dominio SEMA.

## 1. Perfiles

```cpp
enum class EnergyProfile : uint8_t {
  Performance, Normal, LowPower, UltraLowPower
};
```

| Perfil | Configuración aplicada por `applyProfile()` | Deep sleep |
|---|---|---|
| `Performance` | Wi-Fi/BT no se apagan para sleep; light sleep automático off | No |
| `Normal` | Wi-Fi/BT off durante sleep; light sleep desde 100 ms | No entra por la regla de LowPower |
| `LowPower` | Light sleep desde 500 ms; `sleepDurationSec=600` | Sí, si se cumplen las condiciones |
| `UltraLowPower` | Light sleep desde 1000 ms; `sleepDurationSec=3600` | Sí, si se cumplen las condiciones |

`PowerManager::setProfile()` cambia el perfil y aplica esos valores. El JSON `energy`
documentado expone `rain_pin`; no hay que asumir una clave web `energy.profile` inexistente.
Una aplicación que quiera activar los perfiles debe hacerlo por la API de código y
verificar el comportamiento en placa.

## 2. Ciclo automático de deep sleep

Después de leer los sensores, `SemaCore` evalúa:

```text
perfil LowPower o UltraLowPower
    + modo distinto de AP
    + al menos un sensor registrado
    + sleepDurationSec > 0
        → PowerManager::sleep(sources, sleepDuration)
```

Las fuentes siempre incluyen `Timer`; si `energy.rain_pin != 0`, también se configura GPIO
para lluvia. La llamada a `esp_deep_sleep_start()` no retorna: el siguiente arranque debe
interpretarse mediante la causa de wake.

Por tanto, **deep sleep ya tiene un llamador real en `SemaCore`**. No está activo en el
perfil `Normal` por defecto ni en modo AP, y su validación eléctrica requiere hardware.

## 3. API de energía

| API | Función |
|---|---|
| `setProfile(EnergyProfile)` | Selecciona perfil y aplica parámetros |
| `setConfig(const PowerEnergyConfig&)` | Ajusta configuración de energía |
| `sleep(seconds)` | Deep sleep con duración y fuentes configuradas |
| `sleep(sources, seconds)` | Deep sleep con fuentes explícitas |
| `prepareSleep(sources, seconds)` | Prepara wake sources sin ejecutar el inicio en esa función |
| `enableRainWakeup(pin)` | Configura GPIO del pluviómetro |
| `wakeReason()` | Devuelve la causa ESP-IDF como entero |

`prepareSleep()` habilita timer cuando la duración es positiva y procesa fuentes GPIO,
ULP, touch, Wi-Fi/BT según la configuración y capacidades del target.

## 4. Wake reasons

| Valor | Constante ESP-IDF | Significado |
|---:|---|---|
| 0 | `ESP_SLEEP_WAKEUP_UNDEFINED` | Reset no causado por salir de deep sleep |
| 2 | `ESP_SLEEP_WAKEUP_EXT0` | Señal RTC_IO |
| 3 | `ESP_SLEEP_WAKEUP_EXT1` | Señal RTC_CNTL |
| 4 | `ESP_SLEEP_WAKEUP_TIMER` | Timer RTC |
| 5 | `ESP_SLEEP_WAKEUP_TOUCHPAD` | Touchpad |
| 6 | `ESP_SLEEP_WAKEUP_ULP` | Programa ULP |
| 7 | `ESP_SLEEP_WAKEUP_GPIO` | GPIO en targets/modos compatibles |
| 8 | `ESP_SLEEP_WAKEUP_UART` | UART en modos compatibles |

No todos los SoC admiten todas las fuentes. El pin de lluvia debe ser compatible con RTC
y con el nivel configurado; el wake y el conteo PCNT son funciones independientes.

## 5. Batería por ADC

Un sensor `ADC` permite medir tensión con divisor resistivo:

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

El cálculo básico es `value = raw × scale + offset`. El ejemplo corresponde
aproximadamente a un divisor 11:1 y ADC de 12 bits con referencia 3,3 V; hay que ajustarlo
al circuito real y calibrarlo. `samples` promedia lecturas y `filterConfig` permite el
filtro configurable soportado por el driver.

La tensión aparece en `/api/v1/sensors` y en el histórico. El firmware no deriva por sí
solo porcentaje de carga, corriente ni Wh a partir de ese único canal.

## 6. Lluvia, wake y conteo

Para un pluviómetro se necesitan dos configuraciones conceptuales:

1. Un sensor `PCNT` con `channel="rain"`, pin y `scale` correctos para contar pulsos.
2. `energy.rain_pin` con un GPIO RTC válido si se desea despertar la estación.

`debounceUs` filtra rebotes en PCNT. Cambiar el pin de wake no configura el sensor y viceversa.

## 7. Consulta y validación

```bash
curl http://sema-001.local/api/v1/energy
curl http://sema-001.local/api/v1/sensors
```

Checklist con hardware:

- Perfil aplicado y duración esperada.
- No entrar en sleep en modo AP.
- Wake por timer a la duración configurada.
- Wake por un pulso real de lluvia en un pin compatible.
- Conteo PCNT sin rebotes duplicados.
- Consumo medido con instrumentación, no estimado solo por el nombre del perfil.
- Reconexión de red y reanudación de sensores tras cada wake.

Ninguna de esas mediciones se afirma como ejecutada en esta documentación.

## 8. Pendientes

- Gestión de carga/MPPT.
- Medición de corriente y energía acumulada.
- Curvas de descarga y estado de carga por química de batería.
- Configuración web completa del perfil y todas las fuentes de wake.
- Validación de autonomía en cada PCB.

## Ver también

- [Sensores](Sensores.md) · [Almacenamiento e histórico](Almacenamiento-e-historico.md)
- [Diagnóstico y salud](Diagnostico-y-salud.md) · [ADR 0013](adr/0013-perfiles-energeticos-y-wake-por-lluvia.md)
