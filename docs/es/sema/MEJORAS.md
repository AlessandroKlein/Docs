# Mejoras y roadmap — SEMA

> **Tipo:** Roadmap | **Estado:** Estable | **Fecha:** 2026-12-13 | **Versión:** 1.116.0

Estado del desarrollo de SEMA. Las 9 fases provienen de `README.md` §104.
Estado de cada ítem: ✅ hecho · 🔄 en curso/parcial · ⬜ pendiente.

---

## 1. Fases de desarrollo

### Fase 1 — Core
```text
ESP32 · Web · Configuración · NVS · Diagnóstico
```
✅ esencial completa (v1.116.0): ConfigManager+NVS con migración schema, Storage API (LittleFS/SD/Flash backend), Capability/Runtime Manager, Scheduler, Web/REST `/api/v1`, WebSocket, mDNS, autenticación (API key + login web + RBAC), OTA con verificación SHA-256 y firma ECDSA. **Configuración maestra unificada (`config_master.h`) con validaciones compile-time de pines y direcciones I²C**. Diagnóstico completo (health monitor, tasks, endpoints `/api/v1/mdns`, `/api/v1/health/reset`, `/api/v1/health/reeval`).

### Fase 2 — Sensores básicos
```text
DS18B20 · AHT20/AHT21/AHT30 · SHT31/SHT40 · BME280 · BMP280 · BH1750
```
✅ (v0.39.0): BME280, SHT40, SHT31, DS18B20, BH1750, AHT20 y BMP280 + detección I²C.
✅ (v1.116.0): **SensorFactory universal en ESP32-Base** con catálogo dinámico, validación de specs individuales y grupos mutuamente excluyentes (BME280/BMP280, SHT31/SHT40, AHT10/AHT20). SEMA implementa `SemaSensorFactory` con catálogo web dinámico.

### Fase 3 — Expansión
```text
MCP23017 · 74HC595 · 74HC165 · ADS1115
```
✅ (v1.14–v1.17): MCP23017, ADS1115, 74HC595 y 74HC165.

### Fase 4 — Meteorología
```text
Viento · Lluvia · Radiación · UV · Rayos
```
✅ (v1.13–v1.19): lluvia/viento por PCNT, UV (VEML6075), rayos (AS3935) y
radiación (SOLAR).
✅ (v1.116.0): **ForecastEngine mejorado** — 9 magnitudes (temp, hum, presión, viento velocidad/dirección, lluvia, CO2, PM2.5, PM10), modelos específicos por magnitud (tendencia + diurno + AR(1), persistencia + Weibull, media circular, decaimiento estacional 6h), confianza bayesiana, persistencia NVS automática cada hora.

### Fase 5 — Calidad ambiental
```text
CO₂ · PM · CO
```
✅ (v1.18–v1.19): CO₂ (SCD30), PM (PMS5003) y CO.
✅ (v1.116.0): **DerivedCalculator extensiones** — Nuevas magnitudes: `absolute_humidity`, `mixing_ratio`, `enthalpy`, `humidex`, `thi`, `apparent_temperature` (Steadman), `uvi` desde VEML6075. Propagación de `Quality` de entradas a derivadas. Fix crítico `rain_accumulated` (acumula solo incremento). `convertUnit` completado para todas las magnitudes (light→fc, solar_radiation→BTU/ft²/h, etc.).

### Fase 6 — Industrial
```text
RS485 · Modbus · CAN
```
✅ (v1.20–v1.21): RS485/Modbus (TD501D485H) y CAN (TWAI).

### Fase 7 — Comunicaciones remotas
```text
LoRa · Zigbee · Ethernet · MQTT · Servidor central
```
✅ MQTT (publicador), LoRa, Zigbee y Ethernet listos; Servidor central pendiente
(fuera de alcance, proyecto separado). Agregado driver MAX14830 (UART por SPI) y SC18IS602B (I2C por SPI).

### Fase 8 — Energía
```text
Panel solar · Batería · Medición energética · Deep Sleep
```
✅ (v1.115.0): batería por ADC con filtro moving average, perfiles energéticos (Performance/Normal/LowPower/UltraLowPower), deep sleep automático con timer RTC y wake-up por GPIO (pluviómetro). PowerManager completo con capacidades ULP/Touch/WiFi/BT wake. Falta gestión de carga/MPPT del panel solar.

### Fase 9 — Plataforma distribuida
```text
Múltiples SEMA · Nodos remotos · Servidor central · Históricos · Mapas · Alertas
```
⬜ pendiente (futuro; depende del Servidor Central, fuera de alcance).

---

## 2. Definition of Done (`README.md` §103)

| Requisito | Estado |
|-----------|:------:|
| Core funcionando | ✅ |
| Configuración persistente | ✅ |
| Web local | ✅ |
| API | ✅ |
| Dashboard modular | ✅ (estado, histórico, gráfico y edición de config) |
| Sistema de módulos | ✅ (interfaz + registro + SensorModule + PublishersModule) |
| Sistema de sensores | ✅ |
| Catálogo de sensores | ✅ (configurable vía factoría) |
| Detección I²C | ✅ |
| Detección 1-Wire | ✅ (multi-dispositivo en el bus) |
| Configuración GPIO | ✅ (entradas/salidas + API `/api/v1/gpio`) |
| Configuración ADC | ✅ (AdcSensor configurable vía `sensors[]` con filtro moving average) |
| MCP23017 / 74HC595 / 74HC165 | ✅ |
| RS485 / Modbus RTU / CAN | ✅ |
| LoRa / Zigbee | ✅ |
| Medición energética | ✅ (batería por ADC con moving average, perfiles, deep sleep + rain wakeup) |
| Almacenamiento | ✅ |
| Histórico | ✅ |
| Alarmas | ✅ |
| Diagnóstico | ✅ (health monitor + endpoints mdns/health/reset/reeval) |
| Calibración | ✅ (configurable por canal) |
| Validación de configuración | ✅ |
| Backup / Importación / Exportación | ✅ (GET/POST `/backup`) |
| OTA | ✅ (SHA-256 + firma ECDSA) |
| Seguridad | ✅ (api_key + server_key + login web + rate limiting + RBAC + OTA signed) |
| Watchdog | ✅ |
| Documentación | ✅ |

---

## 3. Ítems pendientes y bloqueos

| Ítem | Estado | Notas / vía de solución |
|------|--------|--------------------------|
| Servidor Central | — | Fuera del alcance de SEMA (proyecto separado); SEMA se conecta con `server_key` |
| Expansión GPIO (MCP23017/ADS1115) | ✅ | Fase 3 |
| Buses industriales (RS485/CAN) | ✅ | Fase 6 |
| LoRa / Zigbee | ✅ | Fase 7 (MAX14830 UART por SPI, SC18IS602B I2C por SPI) |
| Rayos (AS3935) / CO / Radiación | ✅ | Fases 4/5 |
| ConfigManager::migrate() | ✅ | Migración schema version |
| HistoryStore backends | ✅ | LittleFS/SD/Flash |
| HistoryStore::prune() | ✅ | Programado cada hora |
| Filtros ADC/PCNT | ✅ | debounceUs, samples, filterConfig |
| Módulos reales | ✅ | SensorModule, PublishersModule |
| Firmware firmado OTA | ✅ | ECDSA/P-256 |
| RBAC API | ✅ | viewer/operator/admin/central_server |

---

## 4. Regla de actualización

Este archivo se actualiza en el mismo ciclo que el código (`REGLAS-DE-TRABAJO.md`
§2): cada ítem que cambia de estado se refleja aquí y en el repo `Docs`.
