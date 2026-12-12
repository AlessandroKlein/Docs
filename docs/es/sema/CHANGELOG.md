---
tags:
  - sema
  - changelog
---

# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y el proyecto adhiere a [Versionado Semántico](https://semver.org/lang/es/).
Ver también [`inicio/Versionado.md`](../inicio/Versionado.md).

## [1.115.0] - 2026-12-11

### Added

**Commit 4cd6c42 (2026-12-10):**

- **PCB Custom W5500 SPI Ethernet** (`esp32-wroom-w5500` env): nueva variante de hardware con ESP32 clásico (4 MB) + W5500 por SPI. Pines fijos: I²C=21/22, DS18B20=27, MQ-7=34, S12SD UV=35, PMS5003 UART(15/2), WH-SP-WS01 wind speed=36, WH-SP-WD wind dir=26, WH-SP-RG rain=25, W5500 CS=15, SD CS=4, LoRa CS=5. Todos los sensores deshabilitados por defecto, configurables vía web cuando están físicamente conectados.
- **7 Publicadores de servicios meteorológicos**: Wunderground, Windy, Weathercloud, OpenWeatherMap, ThingSpeak, Blynk, InfluxDB. Cada uno con conversión de unidades automática (mm/h ↔ in/h, hPa ↔ inHg, °C ↔ °F, m/s ↔ mph/km/h, W/m² ↔ UV Index). Agregados flags de compilación `SEMA_USE_WEATHER_*` para activar/desactivar por entorno.
- **Sensor UV Analógico** (`UV_ANALOG`): driver para S12SD/GUVA-S12SD con escala y offset configurables vía web (ADC raw → W/m² / UV Index).
- **PCNT Multi-Unidad (0-7)**: `PcntSensor` extendido con fallback por interrupciones de software cuando el hardware PCNT no está disponible (ej. ESP32-C3/C6). Soporte para hasta 8 contadores simultáneos.
- **OTA Avanzado**: rollback manual (`/api/v1/ota/rollback`), estado de particiones (`/api/v1/ota/status`), check de releases GitHub (`/api/v1/ota/check`), descarga con HTTP Range para reanudación (`/api/v1/ota/download`), configuración mTLS (`/api/v1/ota/mtls`), descarga directa del binario compilado (`/api/v1/ota/binary`).
- **mTLS para OTA**: infraestructura completa con certificado cliente, clave privada y CA configurable vía web.
- **HTTP Range Requests**: soporte para descargas por bloques (reanudación) en OTA download y binary serving.
- **Partición Factory (Rescate)**: 1 MB añadida a todas las tablas de partición (4/8/16/32 MB) para imagen de rescate inmutable.
- **Watchdog Dual (TWDT + RWDT)**: `Watchdog` extendido con `WatchdogType::TWDT`, `RWDT`, `BOTH`. RWDT usa reloj RTC independiente, sobrevive a fallos del TWDT.
- **Gestión de Energía Extendida**: `PowerManager` con ULP coprocessor, múltiples wake sources (timer, GPIO/EXT0/EXT1, ULP, Touch, WiFi, BT), control WiFi/BT on/off, medición de energía (stub INA219/ADC), light sleep automático, callbacks de wake.
- **Flags de feature granulares**: cada sensor/publicador/periférico tiene su flag `SEMA_USE_*` para reducir firmware en boards que no lo necesitan.

**Commit 58722ba (2026-12-11):**

- **Deep Sleep Completo**: ciclo completo con wake-up por GPIO de pluviómetro (`energy.rainPin`). Perfiles energéticos (Performance/Normal/LowPower/UltraLowPower) integrados con `PowerManager`.
- **ConfigManager::migrate()**: migración automática de esquemas de configuración (`config_schema_version`), compatibilidad hacia atrás garantizada.
- **HistoryStore Multi-backend**: almacenamiento en LittleFS / Flash / SD con interfaz unificada. `prune()` programado cada hora para retención configurable.
- **SensorModule + PublishersModule**: módulos registrados con ciclo de vida completo (init/start/stop/deinit) vía `ModuleManager`.
- **Filtros ADC/PCNT**: `debounceUs` para PCNT, `samples` + moving average `filterConfig` para ADC.
- **Auto-backup OTA**: historial copiado de LittleFS → SD antes de actualización.
- **RBAC API**: roles `viewer`, `operator`, `admin`, `central_server` con permisos granulares configurables vía `security.roles`.
- **OTA Firmado (ECDSA/P-256)**: verificación de firma ASN.1 DER en header `X-Signature` con clave pública `security.otaPubKey` (PEM).
- **Dashboard Apple-style**: rediseño visual dark OLED (`#0F172A`), acento teal/cyan (`#22d3ee`), tipografía SF Mono, valores numéricos en monospace, glow sutil, transición suave de tema y `--warn` ámbar.
- **Pin config access con WiFi deshabilitado**: arreglado acceso a configuración de pines cuando `SEMA_USE_WIFI=0`.
- **Integración Servidor Central**: documentación completa (`CENTRAL-SERVER-INTEGRATION.md`) + arquitectura de plugins (`central-plugins/`, `central_sdk/`).
- **Plugins de ejemplo**: `weather-alerts` (alertas meteorológicas) y `station-monitor` (monitoreo de estaciones).

### Changed

- `ESP32-Base` actualizado a **v0.12.0** (PowerManager, Watchdog, HttpServer OTA, mTLS, Range, Deep Sleep, RBAC, ConfigManager migrate, HistoryStore backends, SensorModule, PublishersModule, OTA signed, Plugin SDK).
- `BOARD_ESP32_WROOM_W5500` añadido a `HwProfile.hpp` con identidad `esp32-wroom-w5500`.
- Tablas de partición actualizadas: `partitions_4mb.csv`, `partitions_8mb.csv`, `partitions_16mb.csv`, `partitions_32mb.csv` incluyen factory 1 MB.
- Versión alineada: **v1.115.0** en todos los archivos (`Version.hpp`, `platformio.ini`, `firmware_manifest.json`, banner de arranque).

### Fixed

- `EthernetManager` namespace corregido (`base` en lugar de `sema`).
- `HttpServer::onOtaStatus()` linkage de `otaStateName()` resuelto.
- `PcntSensor` variables miembro faltantes añadidas.
- Format specifiers en `SemaCore.cpp` corregidos (%lu para uint32_t).
- Acceso a configuración de pines con WiFi deshabilitado.

### Dependencies

- `ESP32-Base` v0.11.0 → **v0.12.0**.

## [1.114.1] - 2026-11-16

### Fixed

- **Watchdog TWDT con timeout incorrecto**: si el core de Arduino ya había inicializado el task watchdog (5 s), `Watchdog::begin()` ignoraba el timeout configurado (10 s) y el firmware se reiniciaba por watchdog a los 5 s. Ahora se reconfigura el timeout (`esp_task_wdt_reconfigure`). Vía ESP32-Base v0.10.1.

## [1.114.0] - 2026-11-16

### Changed

- **Dashboard limpio**: se elimina el tablero editable (Gridstack) y se rediseña una página que muestra solo los sensores conectados (nombre, valor + unidad, estado) y todas las predicciones por magnitud y horizonte (−40 KB flash).

### Fixed

- **Guardado de configuración**: la config JSON superaba el límite de 4 KB de una entrada NVS (`nvs_set_str`), por lo que todos los formularios de "guardar" fallaban. Ahora se persiste en LittleFS (`/config.json`, D-0046).
- **Hora corrida**: `nowEpoch()` devolvía la época local (offset incluido) pero los consumidores la tratan como UTC → la hora aparecía desplazada (−3 h en Buenos Aires). Ahora devuelve UTC.
- **Página `/config/sensors` en blanco**: la página más grande del firmware hacía doble copia del body (~25 KB) antes de servirlo, agotando el heap. Ahora se reemplaza in-place (sin copia).

### Dependencies

- `ESP32-Base` v0.9.0 → v0.10.0.

## [1.113.0] - 2026-11-16

### Added

- **Firmware esclavo ligero (Fase 2b)**: flag `SEMA_USE_WEB` (default ON) que permite compilar fuera el servidor web + sus assets PROGMEM (−211 KB flash). Combinado con `SEMA_USE_ETHERNET=0` habilita un nodo que solo publica mediciones por ESP-NOW al maestro.
- **Env de esclavos**: `esp32-c3-devkitm-1` y `esp32-s2-saola-1` (4 MB) con web/Ethernet deshabilitados y mesh ESP-NOW habilitado.

### Changed

- `ESP32-Base` v0.8.0 → v0.9.0 (flag `SEMA_USE_WEB`).

### Fixed

- La versión inyectada en `platformio.ini` (`SEMA_FW_VERSION`) había quedado en `1.111.0` al liberar v1.112.0 (banner de arranque y OTA mostraban la versión vieja); ahora se sincroniza con `Version.hpp` en `1.113.0`.

## [1.112.0] - 2026-11-16

### Added

- **Selector de PHY Ethernet por flag**: `SEMA_ETH_PHY_LAN8720A` / `SEMA_ETH_PHY_W5500` eligen entre LAN8720A (RMII, MAC nativa) y W5500 (SPI) independientemente de la board. El flag gana sobre el default de board, para poder "ahorrar pines" y mover el W5500 donde convenga.
- **Driver SPI custom para W5500**: honra los pines `SEMA_ETH_SPI_*` (configurables) en lugar de los pines fijos del host; corrige que `ConfigManager` tomara los pines del bus Arduino/LoRa en vez del bus Ethernet.
- **Mesh ESP-NOW (Fase 2a)**: `MeshManager` maestro/esclavo (ANNOUNCE/SENSOR_DATA/COMMAND/ACK/HEARTBEAT) con flag `SEMA_USE_MESH_ESPNOW` + ruta web `/api/v1/mesh`. Transporte de la malla de nodos (Fase 3), sin depender de IP.

## [1.111.0] - 2026-11-15

### Added

- **Servidor Modbus TCP** (`SEMA_USE_MODBUS_TCP`): holding registers + coils mapeados a mediciones/GPIO, sobre sockets lwIP (transporte-agnóstico, funciona con Ethernet y WiFi).
- **Servidor BACnet/IP** (`SEMA_USE_BACNET`): Who-Is→I-Am + ReadProperty→ComplexAck para objetos Device/AnalogInput/BinaryInput, sobre UDP lwIP (puerto 47808). Mínimo y autocontenido.
- **Transceivers RS-485**: MAX3485ED / SN65HVD75DR / TD501D485H / ADM2483BRWZ (enum configurable).
- **Transceivers CAN**: SN65HVD234DR / SN65HVD233DR (enum + pin RS standby opcional).

### Changed

- `ESP32-Base` v0.5.0 → v0.7.0 (Modbus TCP v0.6.0 + BACnet/IP v0.7.0).

### Notas

- La librería `vitaly.ruhl/ESP32 BACnet Stack` es **client-only** (sin servidor); se implementó un servidor BACnet/IP mínimo autocontenido, por lo que **no hay dependencia GPL**.

## [1.110.0] - 2026-11-15

### Added

- **Expansores UART/SPI/mux/ADC** (vía `ESP32-Base` v0.4.0 → v0.5.0): SC16IS752 (UART dual por I²C), SC18IS602B (puente I²C→SPI), TCA9548A (mux I²C de 8 canales), ADS1115 (ADC 16-bit de 4 canales). Flags `SEMA_USE_SC16IS752/SC18IS602B/TCA9548A/ADS1115` (default OFF) + configuración + rutas web. MAX14830 diferido (sin librería en registry).

## [1.109.0] - 2026-11-15

### Changed

- **Rediseño visual del dashboard web**: paleta dark OLED (`#0F172A`), acento teal/cyan (`#22d3ee`), valores numéricos en monospace, glow sutil, transición suave de tema y `--warn` ámbar. Vía `ESP32-Base` v0.3.1 → v0.4.0.

## [1.108.0] - 2026-11-15

### Changed

- Migración a **ESP-IDF core 3.x** (PlatformIO `espressif32` 8.0.0, arduino-esp32 3.x): API de watchdog (`esp_task_wdt_config_t`), Ethernet W5500 (`ETH_W5500_DEFAULT_CONFIG(spi_host, spi_devcfg)`, `ETH.begin(type, ...)`), y FreeRTOS `TaskHandle_t` (puntero a struct, ya no `void*`).
- `ESP32-Base` v0.1.0 → v0.3.1 (extracción + expansores I²C + detección de chip + compat C6).
- Detección de placa `SEMA_NATIVE_ETH` ahora por `CONFIG_IDF_TARGET_*` (sdkconfig) en `board_config.h`, no por `__has_include("hw/HwProfile.hpp")` (fallaba en unidades de la librería).

### Added

- Entorno **ESP32-C6** (`esp32-c6-devkitc-1`, RISC-V, 8 MB): objetivo Matter/Thread/esclavo; Ethernet/LoRa/Modbus/CAN/Zigbee deshabilitados por flags.
- Detección de chip en compilación (`include/base/chip.hpp`: `BASE_CHIP_NAME`, `BASE_HAVE_*`, `BASE_CORE_COUNT`, `BASE_IS_RISCV`) + info en runtime (`base::ChipInfo`: `chipModel/chipRevision/flashSize/psramSize/coreCount`).
- Expansores I²C: MCP23S17, PCA9685, PCF8574 (drivers + flags `SEMA_USE_*` + configuración + web).

### Fixed

- Compat C6: `PowerManager` deep-sleep GPIO wakeup (`esp_deep_sleep_enable_gpio_wakeup` cuando no hay `SOC_PM_SUPPORT_EXT0_WAKEUP`); guard `#if SEMA_USE_ETHERNET` en `onNetwork()`; OneWire pineado a commit con soporte C6.

## [1.107.0] - 2026-11-15

### Changed

- Extracción de la base reutilizable `ESP32-Base` (librería PlatformIO, `namespace base::`): SEMA la consume por `lib_deps` `https://github.com/AlessandroKlein/ESP32-Base.git#v0.1.0` (WiFi, Ethernet, web, NVS, runtime, publicadores, alarmas, buses, infraestructura).
- Los 65 módulos genéricos de `src/core/**`/`include/core/**` pasan a `ESP32-Base`; SEMA conserva el dominio meteorológico (sensores, derivadas, pronóstico) vía `src/core/SemaGlue.cpp` (14 hooks `base::CoreHooks`).
- Las magnitudes derivadas (dew_point, heat_index, qnh, vpd, …) ahora fluyen a history/publish/rules/forecast además de la web (se calculan una sola vez en `SensorManager::readAll()`).

### Fixed

- Duplicación de magnitudes derivadas en `/api/v1/sensors` (se emitían dos veces).
- Const-correctness: getters `const` en `SemaCore` y hooks de viento mutables (`/api/v1/wind/north`, `/api/v1/wind/resistors`) sin `const_cast`.
- Flag muerto `SEMA_FIXED_HARDWARE` eliminado (consolidado en `SEMA_PINS_FROM_FILE`).

## [1.106.0] - 2026-11-14

### Added

- **Particiones OTA rollback automático**: `esp_ota_mark_app_valid_cancel_rollback()` al boot exitoso; si falla 3 veces, vuelve a la partición anterior.
- **mDNS configurable**: hostname + servicio `http` + TTL; fallback a IP si mDNS falla.
- **Watchdog jerárquico por tarea**: cada tarea registra timeout y late en cada ejecución; `HealthMonitor` degrada estado si una tarea se estanca.
- **`scheduler_.add()`** con `TaskHandle_t` (FreeRTOS 3.x) en lugar de `void*`.

### Changed

- `ESP32-Base` v0.1.0 → v0.3.1 (extracción + expansores I²C + detección de chip + compat C6).

## [1.105.0] - 2026-11-14

### Added

- **Firmware manifest** para OTA (`firmware_manifest.json` con versión, SHA256, board, timestamp).
- **Webhook con firma HMAC**: `X-Signature` SHA256 con clave compartida.
- **Variables de entorno** `.env` para secretos (tokens, claves) fuera del repo.
- **Fallback WiFi AP** configurable (SSID, pass, canal, IP fija) cuando no hay red STA.

### Changed

- `ESP32-Base` v0.3.1 → v0.4.0 (webhook HMAC, .env, AP fallback).

## [1.104.0] - 2026-11-13

### Added

- **PCB Custom W5500 SPI Ethernet** (proyecto base para `esp32-wroom-w5500`).
- **7 Publicadores meteorológicos** base (Wunderground, Windy, Weathercloud, OWM, ThingSpeak, Blynk, InfluxDB).
- **Sensor UV Analógico** (`UV_ANALOG`).
- **PCNT Multi-Unidad** por software interrupt.
- **OTA Avanzado**: rollback, status, check, download (Range), mTLS, binary.
- **mTLS infraestructura** para OTA.
- **HTTP Range Requests** para OTA y binary.
- **Partición Factory** 1 MB en todas las tablas.
- **Watchdog Dual** (TWDT + RWDT).
- **PowerManager Extendido**: ULP, wake sources, WiFi/BT control, medición energía.
- **Flags granulares** `SEMA_USE_*`.

### Changed

- `ESP32-Base` → v0.11.0.
- `BOARD_ESP32_WROOM_W5500` en `HwProfile.hpp`.
- Tablas de partición con factory 1 MB.

### Fixed

- `EthernetManager` namespace.
- `HttpServer::onOtaStatus()` linkage.
- `PcntSensor` variables miembro.
- Format specifiers.