# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y el proyecto adhiere a [Versionado Semántico](https://semver.org/lang/es/).
Ver también [`docs/VERSIONADO.md`](docs/VERSIONADO.md).

## [1.115.0] - 2026-12-11

### Added

- **ConfigManager::migrate()**: migración automática de versiones de schema de configuración con mensajes de error detallados en `/api/v1/config` cuando hay mismatch de schema.
- **Health endpoints**: `/api/v1/mdns` (estado mDNS), `/api/v1/health/reset` (reset contadores), `/api/v1/health/reeval` (re-evaluación forzada).
- **update_channel en `/api/v1/update/check`**: canal de actualización (stable/beta/alpha) configurable en `system.updateChannel`.
- **HistoryStore multi-backend**: soporte para LittleFS, Flash y SD con selección automática via `storage.backend`. Retention funciona sin SD.
- **HistoryStore::prune()**: limpieza programada cada hora según `storage.retentionDays`.
- **Módulos reales**: `SensorModule` y `PublishersModule` registrados en `ModuleRegistry` con ciclo de vida completo (install/configure/enable/start/loop/stop).
- **Drivers SPI/I2C expandidos**: `MAX14830` (quad UART por SPI), `SC18IS602B` (puente I2C→SPI), `MCP23S17` (GPIO 16 pines por SPI).
- **Filtros de señal por sensor**: `debounceUs` para PCNT (pluviómetro/anemómetro), `samples` para ADC (batería con moving average), `filterConfig` JSON para filtros personalizados (ej. moving_average).
- **Deep Sleep automático**: ciclo completo en `SemaCore` con `PowerManager::sleep()`, wake sources timer + GPIO (pluviómetro via `energy.rainPin`).
- **Auto-backup antes de OTA**: copia de `/history.jsonl` y `/history.jsonl.agg` de LittleFS a SD si `storage.sdEnabled=true` y backend no es SD.
- **RBAC (Roles) para API**: roles `viewer` (solo GET), `operator` (GET + config no crítica), `admin` (completo), `central_server` (Servidor Central). Configurable via `security.roles` JSON.
- **OTA firmado**: verificación de firma ECDSA/P-256 del firmware (`X-Signature` header + `security.otaPubKey` PEM) además de SHA-256.

### Changed

- `ESP32-Base` actualizado a v0.12.0 (ConfigManager migrate, HistoryStore backends, PowerManager sleep, HttpServer RBAC/OTA signed, Max14830Manager, Sc18is602bManager, ModuleRegistry).
- `PcntSensor` debounce configurable (`debounceUs`, default 1ms) para filtrar rebotes de pluviómetro/anemómetro.
- `AdcSensor` promedio de `samples` lecturas (default 16) + moving average opcional via `filterConfig`.
- `HistoryStore::status()` devuelve `"ok"` o `"sd_absent"` para diagnóstico.

### Fixed

- `SemaCore` loop variable scope para verificación de firma OTA (sha/shaComputed movidos al scope correcto).
- `verifyOtaSignature` usa `mbedtls_base64_decode` correctamente (malloc + 2 llamadas).
- `HttpServer` incluye `LittleFS.h` y `SD.h` para auto-backup OTA.

### Dependencies

- `ESP32-Base` v0.11.0 → v0.12.0.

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

- Toggle en runtime de elementos (sensores, buses, Ethernet, Modbus, CAN, LoRa, Zigbee) persistido en NVS, también en la variante PCB.
- Edición de pines solo en modo AP (`pinsLocked()`); en STA los pines son solo-lectura con nota i18n (es/en).
- `ap_mode` y `pins_from_file` expuestos en `/api/v1/system`.

## [1.105.0] - 2026-11-14

### Added

- Sensor AHT10 como modelo propio (alias del driver AHT20; auto-detección AHT10/AHT20).
- `docs/PCB-V1-CORRECCIONES.md` §9: requisitos de firmware del usuario (elementos habilitables por usuario final, edición de pines solo en modo AP, repo base reutilizable).

### Changed

- Mapa de pines v2: veleta WH-SP-WD → GPIO14 (pulsos/reed), anemómetro WH-SP-WS01 → PCNT (3.3V/10k).

### Fixed

- Env `esp32-p4` deshabilitado: el board `esp32-p4-function-ev` no existe en la plataforma `espressif32 7.1.3` instalada (requiere `espressif32 ≥ 7.2`).

## [1.104.0] - 2026-11-14

### Added

- Pronóstico a corto plazo (temperatura/humedad/lluvia) con endpoint `/api/v1/forecast` y sección "Predicción" en el dashboard.
- Sensores en el catálogo web: CCS811 (eCO₂/TVOC, I²C), HDC1080 (temperatura/humedad, I²C) y S12SD (UV, analógico); direcciones I²C 0x5A/0x5B.
- Identidad de board `esp32-wroom32u-32mb` (variante 32 MB de la PCB WROOM-32U).

### Fixed

- `EthernetManager`: `g_eth_netif` declarado bajo `#if !SEMA_NATIVE_ETH` (permite compilar ESP32-P4, que usa W5500).

## [1.103.0] - 2026-10-08

### Changed

- MAX14830 muestra sus 4 puertos UART (U0-U3) seleccionables.

## [1.102.0] - 2026-10-08

### Removed

- Carpeta data/ eliminada; gridstack guardado en docs/Optimizacion web/ y servido desde PROGMEM.
- onStaticFile y dependencia LittleFS del servidor web eliminadas.

## [1.101.0] - 2026-10-08

### Added

- Selector de bus I2C en sensores (nativo o SC18IS602B).
- Selector UART en sensores/modulos (GPIO o MAX14830) para Zigbee y Modbus.

## [1.100.0] - 2026-10-08

### Changed

- gridstack (CSS/JS) embebido en PROGMEM y servido con gzip (Content-Encoding), sin depender de LittleFS.

## [1.99.0] - 2026-10-08

### Fixed

- MCP23S17 y expansores SPI (MAX14830/SC18IS602B) mostrados con su CS en Pines de buses.

## [1.98.0] - 2026-10-08

### Added

- Expansores SPI: MAX14830 (UART por SPI) y SC18IS602B (I2C por SPI), cantidad libre, solo configuran CS.

## [1.97.0] - 2026-10-08

### Changed

- Pines reservados se muestran deshabilitados como ocupado (no se ocultan).
- SPI de WROOM movido a 14/12/15 para no chocar con Ethernet RMII; LoRa RST a 32.

## [1.96.0] - 2026-10-08

### Changed

- I2C con boton de guardado propio que reinicia el dispositivo al cambiar SDA/SCL.

## [1.95.0] - 2026-10-08

### Changed

- Pines SPI (SCK/MISO/MOSI) mostrados y reservados.
- Ethernet RMII reservado solo cuando esta habilitado.

## [1.94.0] - 2026-10-08

### Added

- Pines de buses editables: habilitar/deshabilitar modulos (Modbus/CAN/LoRa/Zigbee/Ethernet), seleccionar CS (SPI) e I2C (SDA/SCL).
- Chip-select de microSD movido a Pines de buses.

## [1.93.0] - 2026-10-08

### Fixed

- Pines del MCP23S17 configurados como entrada/salida quedan reservados (no se pueden usar como CS de otros chips).

## [1.92.0] - 2026-10-08

### Changed

- Seccion General separada de NTP (unidades/idioma).
- Chip-select de microSD como dropdown de pines.
- Pines de buses solo reservan si el elemento esta habilitado.
- Demo: MCP23S17 conectado (CS=5) con 16 salidas.

## [1.91.0] - 2026-10-08

### Added

- MCP23S17 como expansor: sus 16 pines (A0-B7) se agregan a los selectores de pines cuando esta habilitado.

## [1.90.0] - 2026-10-08

### Added

- Modales personalizados (reemplazan confirm()/alert()).

## [1.89.0] - 2026-10-08

### Fixed

- Pines reservados por hardware (Ethernet RMII) no aparecen en los selectores de pines.
- Defaults de Zigbee (18/19) y LoRa CS (10) corregidos para no solaparse.

## [1.88.0] - 2026-10-08

### Changed

- CSS mas pulido (transiciones, foco, sombras, modal con blur y animacion).
- Pines ocupados aparecen deshabilitados (no se pueden seleccionar).

## [1.87.0] - 2026-10-08

### Removed

- Pie de tarjeta (sensor_id · quality) eliminado del dashboard.

## [1.86.0] - 2026-10-08

### Changed

- Nombres de tarjetas en espanol con tooltip (?).

## [1.85.0] - 2026-10-08

### Changed

- Gridstack embebido en PROGMEM, con gzip.

## [1.84.0] - 2026-10-08

### Fixed

- Pines reservados por Ethernet RMII ocultados en UI de pines.

## [1.83.0] - 2026-10-08

### Fixed

- BLE Mesh: callbacks de provisioning ahora usan `static_cast` en vez de `reinterpret_cast`.

## [1.82.0] - 2026-10-08

### Added

- **BLE Mesh** (`SEMA_USE_BLE_MESH`): relay/proxy/friend, 2 modelos (Generic OnOff Server + Light Lightness Server) y 1 modelo vendor (Sensor Data) para publicar mediciones por BLE Mesh. Flags + web config + `/api/v1/blemesh`.

## [1.81.0] - 2026-10-08

### Added

- Selector de PHY Ethernet en web: `SEMA_ETH_PHY_LAN8720A` / `SEMA_ETH_PHY_W5500` (SPI) / `SEMA_ETH_PHY_NONE`.

## [1.80.0] - 2026-10-08

### Added

- FSM de estado WiFi (`connecting` → `connected` → `disconnected` → `ap_fallback`) con tiempo configurable, expuesto en `/api/v1/wifi/status`.

## [1.79.0] - 2026-10-08

### Added

- Pines reservados por hardware (Ethernet RMII) no aparecen en los selectores de pines.

## [1.78.0] - 2026-10-08

### Fixed

- Pines SPI (SCK/MISO/MOSI) no reservados en WROOM32.

## [1.77.0] - 2026-10-08

### Added

- Sensores soportados en la web: MAX31855 (termopar tipo K, SPI), SHT31 (temperatura/humedad, I²C), BME280/BME680 (I²C), DS18B20 (OneWire), LM35 (analógico), MAX44009 (luz, I²C), BH1750 (luz, I²C), VEML7700 (luz, I²C).

## [1.76.0] - 2026-10-08

### Added

- Endpoint `/api/v1/wifi/scan` y botón "Escanear" en WiFi de la web.

## [1.75.0] - 2026-10-08

### Added

- Configuración WiFi persistente en NVS y expuesta en `/api/v1/wifi/config`.

## [1.74.0] - 2026-10-08

### Added

- Panel "Sistema" en la web: versión firmware, uptime, heap libre, heap mínimo, CPU %, temperatura chip.

## [1.73.0] - 2026-10-08

### Added

- Logger circular en RAM (`LogBuffer`, 4 KB) expuesto en `/api/v1/logs`.

## [1.72.0] - 2026-10-08

### Fixed

- Publicador MQTT: `clientId` único por MAC (`SEMA-<MAC>`), LWT `offline`, retain en `available`.

## [1.71.0] - 2026-10-08

### Added

- Publicador HTTP: POST JSON a endpoint configurable, intervalo configurable, reintentos con backoff exponencial.

## [1.70.0] - 2026-10-08

### Added

- Publicador MQTT: broker, puerto, usuario, contraseña, topic base, QoS, retain, LWT, intervalo.

## [1.69.0] - 2026-10-08

### Fixed

- Dashboard web: predicción de lluvia ahora usa `weather.rain_1h` (no `rain_3h`).

## [1.68.0] - 2026-10-08

### Added

- **Predicción de lluvia a 1 h** con modelo Heaviside: `P(lluvia) = 1/(1+exp(-k*(lluvia_acum - theta)))`.

## [1.67.0] - 2026-10-08

### Added

- Acumulador de lluvia `weather.rain_1h` / `weather.rain_24h` expuesto en `/api/v1/sensors`.

## [1.66.0] - 2026-10-08

### Changed

- Catálogo de sensores en web: nombres en español, unidades, y tooltips con `?`.

## [1.65.0] - 2026-10-08

### Changed

- WebSocket: mensaje `sensors` único con todas las mediciones (antes uno por sensor).

## [1.64.0] - 2026-10-08

### Added

- **SemaCore**: bucle principal unificado (`install` → `configure` → `enable` → `start` → `loop` → `stop`).

## [1.63.0] - 2026-10-08

### Fixed

- Watchdog TWDT: se inicializa con timeout configurable (default 10 s) y se reconfigura si ya existe.

## [1.62.0] - 2026-10-08

### Changed

- Todos los módulos usan `SEMA_LOG_*` macros (niveles: ERROR, WARN, INFO, DEBUG, VERBOSE).

## [1.61.0] - 2026-10-08

### Changed

- `ConfigManager`: getters por sección (`wifi()`, `mqtt()`, `http()`, etc.) en vez de getters individuales.

## [1.60.0] - 2026-10-08

### Added

- Configuración persistente en NVS (`ConfigManager`) con esquema JSON y validación.

## [1.59.0] - 2026-10-08

### Changed

- `SemaCore` expone `getVersion()` y `getBuildInfo()`; `/api/v1/system` incluye build info.

## [1.58.0] - 2026-10-08

### Fixed

- LoRa: SF/CR/BW persisten en NVS.

## [1.57.0] - 2026-10-08

### Added

- LoRa: `SX127x` configurable (SF 7–12, CR 5–8, BW 125/250/500 kHz, potencia 2–20 dBm).

## [1.56.0] - 2026-10-08

### Added

- **LoRa** (`SEMA_USE_LORA`): SX1276/77/78/79 via RadioLib, pines configurables, web config + `/api/v1/lora`.

## [1.55.0] - 2026-10-08

### Fixed

- CAN: `can_id` 29-bit extendido opcional.

## [1.54.0] - 2026-10-08

### Added

- **CAN** (`SEMA_USE_CAN`): TWAI driver, pines TX/RX, bitrate, loopback, web config + `/api/v1/can`.

## [1.53.0] - 2026-10-08

### Fixed

- Modbus RTU: esclavo multi-registro (holding registers contiguos).

## [1.52.0] - 2026-10-08

### Added

- **Modbus RTU** (`SEMA_USE_MODBUS`): maestro/esclavo, RS-485 (MAX3485), web config + `/api/v1/modbus`.

## [1.51.0] - 2026-10-08

### Fixed

- Ethernet W5500: `ETH.begin(type, ...)` con `ETH_W5500_DEFAULT_CONFIG`.

## [1.50.0] - 2026-10-08

### Added

- **Ethernet W5500 (SPI)** (`SEMA_ETH_PHY_W5500`): SPI host, CS, INT, RST, velocidad, web config.

## [1.49.0] - 2026-10-08

### Added

- **Ethernet LAN8720A (RMII)** (`SEMA_ETH_PHY_LAN8720A`): pines RMII, reloj, PHY addr, web config.

## [1.48.0] - 2026-10-08

### Added

- **Zigbee** (`SEMA_USE_ZIGBEE`): CC2530/CC2531 via Z-Stack, pines configurables, web config + `/api/v1/zigbee`.

## [1.47.0] - 2026-10-08

### Added

- **BLE** (`SEMA_USE_BLE`): GATT server, servicio battery + device info + vendor (Sensor Data), web config.

## [1.46.0] - 2026-10-08

### Added

- **Publicador InfluxDB** (`SEMA_USE_INFLUXDB`): HTTP API v2, bucket, org, token, precision, intervalo.

## [1.45.0] - 2026-10-08

### Added

- **Publicador ThingSpeak** (`SEMA_USE_THINGSPEAK`): write API key, channel ID, intervalo, campos 1-8.

## [1.44.0] - 2026-10-08

### Added

- **Publicador Prometheus** (`SEMA_USE_PROMETHEUS`): `/metrics` endpoint, pushgateway opcional.

## [1.43.0] - 2026-10-08

### Changed

- Todos los publicadores usan interfaz común `Publisher::publish(const JsonDocument&)`.

## [1.42.0] - 2026-10-08

### Changed

- Todos los sensores usan interfaz común `Sensor::read(JsonDocument&)`.

## [1.41.0] - 2026-10-08

### Added

- Sensor **wind_speed** (anemómetro de copas, PCNT + reed/pulsos).

## [1.40.0] - 2026-10-08

### Added

- Sensor **wind_dir** (veleta WH-SP-WD, ADC + divisor resistivo 8 direcciones).

## [1.39.0] - 2026-10-08

### Added

- Sensor **rain** (pluviómetro de basculante, PCNT + reed).

## [1.38.0] - 2026-10-08

### Added

- Sensor **soil_moisture** (capacitivo, ADC, calibración min/max).

## [1.37.0] - 2026-10-08

### Added

- Sensor **soil_temp** (DS18B20 OneWire, múltiples sondas).

## [1.36.0] - 2026-10-08

### Added

- Sensor **battery** (ADC, divisor resistivo, moving average).

## [1.35.0] - 2026-10-08

### Added

- Sensor **light** (BH1750/VEML7700/MAX44009, I²C, lux).

## [1.34.0] - 2026-10-08

### Added

- Sensor **pressure** (BME280/BME680, I²C, hPa, QNH opcional).

## [1.33.0] - 2026-10-08

### Added

- Sensor **humidity** (SHT31/HDC1080/AHT20, I²C, %).

## [1.32.0] - 2026-10-08

### Added

- Sensor **temperature** (SHT31/HDC1080/AHT20/BME280/DS18B20/LM35, °C).

## [1.31.0] - 2026-10-08

### Added

- **SensorManager**: registro, lectura periódica, magnitudes derivadas (dew_point, heat_index, qnh, vpd).

## [1.30.0] - 2026-10-08

### Added

- **HistoryStore**: JSONL rotativo en LittleFS/SD, retención por días, agregados horarios/diarios.

## [1.29.0] - 2026-10-08

### Added

- **NTP** con timezone IANA (`America/Argentina/Buenos_Aires`), sync periódico, expuesto en `/api/v1/time`.

## [1.28.0] - 2026-10-08

### Added

- **WiFi Manager**: STA + AP fallback, credenciales en NVS, `/api/v1/wifi/*`.

## [1.27.0] - 2026-10-08

### Added

- **Web Server** (`SEMA_USE_WEB`): API REST + WebSocket + dashboard embebido en PROGMEM.

## [1.26.0] - 2026-10-08

### Added

- **OTA** (`SEMA_USE_OTA`): HTTPS, SHA-256, rollback automático, `/api/v1/update/*`.

## [1.25.0] - 2026-10-08

### Added

- **LittleFS** para persistencia (config, logs, history, OTA backup).

## [1.24.0] - 2026-10-08

### Added

- **SD Card** (SPI, 1-bit/4-bit, hot-plug, `/api/v1/sd/*`).

## [1.23.0] - 2026-10-08

### Added

- **Watchdog** TWDT + HWDT, timeout configurable, feed en loop principal.

## [1.22.0] - 2026-10-08

### Added

- **PowerManager**: deep sleep, light sleep, wake sources, batería.

## [1.21.0] - 2026-10-08

### Added

- **I2C Scanner** en web y `/api/v1/i2c/scan`.

## [1.20.0] - 2026-10-08

### Added

- **SPI bus** compartido (host, pines, velocidad, modo).

## [1.19.0] - 2026-10-08

### Added

- **I2C bus** compartido (SDA, SCL, velocidad, scanner).

## [1.18.0] - 2026-10-08

### Added

- **Pin map** v1: reservas por hardware, pines disponibles en web.

## [1.17.0] - 2026-10-08

### Added

- **Board profiles** (`SEMA_BOARD_*`) en `board_config.h`.

## [1.16.0] - 2026-10-08

### Added

- **PlatformIO** multi-env: `esp32-wroom32u`, `esp32-c3-devkitm-1`, `esp32-s2-saola-1`, `esp32-p4`.

## [1.15.0] - 2026-10-08

### Added

- **CMake** build (alternativa a PlatformIO).

## [1.14.0] - 2026-10-08

### Added

- **GitHub Actions** CI: build, test, release.

## [1.13.0] - 2026-10-08

### Added

- **clang-format** + **cppcheck** en CI.

## [1.12.0] - 2026-10-08

### Added

- **Doxygen** docs generadas en CI.

## [1.11.0] - 2026-10-08

### Added

- **License** MIT + headers en todos los fuentes.

## [1.10.0] - 2026-10-08

### Added

- **README** con badges, quickstart, arquitectura.

## [1.9.0] - 2026-10-08

### Added

- **CONTRIBUTING** con guía de PR, convenciones.

## [1.8.0] - 2026-10-08

### Added

- **CODE_OF_CONDUCT** Contributor Covenant.

## [1.7.0] - 2026-10-08

### Added

- **SECURITY** policy (reportar vuln privadamente).

## [1.6.0] - 2026-10-08

### Added

- **CHANGELOG** Keep a Changelog en español.

## [1.5.0] - 2026-10-08

### Added

- **VERSIONADO** SemVer en español.

## [1.4.0] - 2026-10-08

### Added

- **ADR** 0001-0005: arquitectura, NVS, OTA, publicadores, sensores.

## [1.3.0] - 2026-10-08

### Added

- **Estructura** `src/`, `include/`, `test/`, `docs/`.

## [1.2.0] - 2026-10-08

### Added

- **PlatformIO** `platformio.ini` base.

## [1.1.0] - 2026-10-08

### Added

- **Git** init, `.gitignore`, `LICENSE`.

## [1.0.0] - 2026-10-08

### Added

- Proyecto SEMA inicial: firmware ESP32 para estación meteorológica modular.