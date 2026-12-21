# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y el proyecto adhiere a [Versionado Semántico](https://semver.org/lang/es/).
Ver también [`VERSIONADO.md`](VERSIONADO.md).

## [1.117.0] - 2026-12-16

### Changed

- Integración de `ESP32-Base` 0.14.1 con dependencia inmutable por tag y puente
  `SEMA_*` → `BASE_*` en `HwProfile.hpp`.
- El consumidor conserva `HwProfile.hpp`, `Version.hpp` y `config_master.h`; Base
  incorpora la implementación única de `EthernetManager`.
- Diez entornos declaran SEMA `1.117.0`; `test_build_src=true` y guardas de entry
  point permiten compilar los tests con el código de producción.

### Fixed

- `SemaSensorFactory` valida ADC y PCNT mediante `SEMA_USE_SENSOR_ADC` y
  `SEMA_USE_SENSOR_PCNT`, sin depender de etiquetas del catálogo.
- Selección numérica y mutuamente excluyente de PHY LAN8720A/W5500.
- `ForecastEngine` evita el desbordamiento del decaimiento de lluvia con
  `-static_cast<float>(horizonHours) / decayHours`.
- La predicción `PM10` usa su propio modelo en lugar de leer el modelo `PM25`.

### Removed

- Motores legacy `Forecast` y `DerivedEngine`; permanecen `ForecastEngine` y
  `DerivedCalculator`.
- Copia SEMA de `EthernetManager.cpp`, workarounds Unity y artefactos/documentos
  operativos obsoletos.

### Validation

- Los suites `test_derived_calculator`, `test_forecast` y `test_sensor_factory`
  compilan y enlazan en `esp32doit-devkit-v1`; la pasada solo de compilación los marcó
  `SKIPPED` y reportó `0 test cases`.
- Ejecución directa en CP210x `COM4`: DerivedCalculator 14/14, ForecastEngine 13/13 y
  SemaSensorFactory 3/3, confirmados por sus banners seriales exactos.
- Diez builds normales finalizaron con `10 succeeded`; V3/V4 pasaron y el firmware
  WROOM normal fue reconstruido y verificado.
- Nueve imágenes LittleFS y 19 binarios regenerados; 18 hashes OTA verificados para
  nueve boards, con `demo` excluido del descubrimiento OTA.

### Dependencies

- `ESP32-Base` 0.12.0 → 0.14.1.

## [1.116.0] - 2026-12-13

### Added

- **Configuración maestra unificada (`config_master.h`)**: Archivo único para pines, direcciones I²C, feature flags y validaciones compile-time. Validaciones de colisión de pines y direcciones I²C con `static_assert` que fallan en compilación si hay conflictos. Template `config_master.h.template` en ESP32-Base para que proyectos consumidores (Invernadero, etc.) copien y adapten.
- **SensorFactory universal en ESP32-Base**: Patrón `base::SensorFactoryBase<DomainFactory>` + interfaz `base::IDomainSensorFactory` con catálogo de modelos, validación de specs individuales y de grupos mutuamente excluyentes (BME280/BMP280, SHT31/SHT40, AHT10/AHT20). SEMA implementa `SemaSensorFactory` con catálogo dinámico para web.
- **IForecast interface en ESP32-Base**: Interfaz genérica `base::IForecast` con 9 magnitudes (temperature, humidity, pressure, wind_speed, wind_direction, rain, co2, pm25, pm10), persistencia NVS opcional, hook `periodicHourly` en `SemaCore` para guardado automático.
- **ForecastEngine mejorado en SEMA**: 9 magnitudes, modelos específicos por magnitud (tendencia + diurno + residual AR(1) para temp/hum/pressure, persistencia + Weibull para viento, media circular para dirección, decaimiento estacional 6h para lluvia), confianza bayesiana basada en varianza residual, persistencia NVS.
- **DerivedCalculator extensiones**: Nuevas magnitudes derivadas: `absolute_humidity` (g/m³), `mixing_ratio` (g/kg), `enthalpy` (kJ/kg), `humidex`, `thi`, `apparent_temperature` (Steadman), `uvi` desde VEML6075 (UVA/UVB). Propagación de `Quality` de entradas a derivadas. Fix crítico en `rain_accumulated` (acumula solo incremento, no valor total). `convertUnit` completado para todas las magnitudes (light→fc, solar_radiation→BTU/ft²/h, absolute_humidity→gr/ft³, mixing_ratio→gr/lb, enthalpy→BTU/lb, lightning_distance→mi, etc.).
- **Validación compile-time de sensores mutuamente excluyentes**: `SemaSensorFactory::validateSensorGroup()` detecta BME280+BMP280, SHT31+SHT40, AHT10+AHT20 y colisiones I²C en configuración completa.
- **Script de validación pre-build**: `scripts/validate_config_master.py` en ESP32-Base integrable en `platformio.ini` via `extra_scripts = pre:scripts/validate_config_master.py`.

### Changed

- **HwProfile.hpp simplificado**: Pines y flags mapeados desde `config_master.h`; código hardcodeado eliminado. Origen de pines único (`config_master.h`).
- **ESP32-Base v0.12.0**: `config_master.h.template`, `SensorFactory.hpp`, `IForecast.hpp`, `core_hooks.h` (hook `getForecast`, `periodicHourly`), `validate_config_master.py`, `SemaCore` storage accessor, `scheduler` hourly task.
- **catálogo web dinámico**: `sensorCatalogJson()` generado desde `SemaSensorFactory::getModelCatalog()`.
- **`measurementLabelsJson` actualizado**: Incluye etiquetas para nuevas magnitudes derivadas.

### Fixed

- **Bug lluvia acumulada**: `rainTotal_` ahora suma solo incremento desde última lectura, no valor total del contador.
- **Quality propagada**: Derivadas heredan peor `Quality` de sus entradas (antes siempre `Valid`).
- **Conflictos I²C conocidos**: BME280/BMP280 (0x76/0x77), SHT31/SHT40 (0x44), AHT10/AHT20 (0x38), PCF8574/HDC1080 (0x40), PCF8574/AHT20 (0x38), MCP23017/SHT31/SHT40 (0x44), CCS811/SGP30 (0x58/0x5A), BME280/SHT31/SHT40 validados en `config_master.h` y `SemaSensorFactory`.
- **`convertUnit` completado**: Todas las magnitudes soportadas (light, solar_radiation, absolute_humidity, mixing_ratio, enthalpy, apparent_temperature, humidex, thi, wind_direction, co2/eco2, pm25/pm10, tvoc, uva/uvb, uvi, lightning_distance, vpd, aqi).
- **`strcmp` en IForecast**: Añadido `#include <cstring>`.
- **`NAN` en ForecastEngine**: Reemplazado por `std::numeric_limits<float>::quiet_NaN()` con `<limits>`.

### Dependencies

- `ESP32-Base` v0.11.0 → v0.12.0.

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
- Mas cadenas traducidas (botones y nav).

## [1.85.0] - 2026-10-08

### Changed

- /config/network separado: WiFi y mDNS con botones de guardado independientes.
- Etiqueta de temperatura aclarada (Temp chip, interna).

## [1.84.0] - 2026-10-08

### Fixed

- Datos WiFi (SSID/IP/mDNS) no aparecian: el JSON de /api/v1/system era demasiado chico y descartaba esos campos.

## [1.83.0] - 2026-10-08

### Fixed

- Temperatura interna del ESP corregida (-10 C aproximado).
### Added

- Toggle mDNS en /config/network (funciona con el flag config.network.mdns).
- Estilo del boton ojo de contrasena y de configuracion avanzada.

## [1.82.0] - 2026-10-08

### Added

- Boton ojo para ver contrasena WiFi y config avanzada (IP/gateway/mascara/DNS) plegable.
- Datos WiFi (SSID, IP, mDNS) en /config/system.
- Bus I2C compartido (SDA/SCL) como elemento unico; pines unicos sin repetir (PIN/RX/TX/CS).

## [1.81.0] - 2026-10-08

### Added

- Demo con magnitudes derivadas (rocio, indice de calor, QNH, VPD, AQI, etc).
- Datos del ESP en /config/system: temperatura interna, reinicios y motivo de reset.

## [1.80.0] - 2026-10-08

### Added

- Selectores de pines GPIO: solo muestran pines libres y una opcion sin asignar.

## [1.79.0] - 2026-10-08

### Changed

- Demo mas completa: agrega bateria, radiacion solar, PM10 y rafagas de viento.

## [1.78.0] - 2026-10-08

### Fixed

- Demo: al cambiar unidades se convierten los valores numericos (no solo la etiqueta).

## [1.77.0] - 2026-10-08

### Changed

- Menu unificado (dashboard y config usan el mismo nav) y traduccion de titulos de seccion (es/en).

## [1.76.0] - 2026-10-08

### Fixed

- Guardado de config: NVS sin espacio. Se quito el respaldo config_bak y se agrego recuperacion automatica (limpiar y reintentar).

## [1.75.0] - 2026-10-08

### Added

- Multi-idioma es/en en la navegacion y selector de idioma en /config/system.

## [1.74.0] - 2026-10-08

### Fixed

- Tema claro/oscuro ahora funciona en todas las paginas de configuracion (faltaba incluir kThemeJs).

## [1.73.0] - 2026-10-07

### Added

- Selector de unidades (metrico/imperial) en /config/system.

## [1.72.0] - 2026-10-07

### Added

- Paginas por seccion: /sensors (lecturas en vivo) y /events (eventos).

## [1.71.0] - 2026-10-07

### Removed

- Seccion Salidas/entradas GPIO de /config/sensors.

## [1.70.0] - 2026-10-07

### Added

- Agregacion por niveles del historico: promedios horarios de lo mas viejo (serie /api/v1/history?series=aggregated).

## [1.69.0] - 2026-10-07

### Changed

- Registros de desplazamiento (cascada) deshabilitados por defecto (flag SEMA_USE_SHIFT, beta).

## [1.68.0] - 2026-10-07

### Added

- microSD (SPI) configurable desde la web: habilitar/deshabilitar + chip-select.
- Historico guardado en microSD; sin SD las graficas quedan vacias (sin gastar memoria interna).

## [1.67.0] - 2026-10-07

### Added

- Watchdog jerarquico por tarea: cada tarea late con su timeout y se expone en /api/v1/health.

## [1.66.0] - 2026-10-07

### Changed

- Pines de buses por board: Ethernet RMII (WROOM) vs W5500 SPI (S3).
- MicroSD documentada por SPI (no SDMMC) con su chip-select.

## [1.65.0] - 2026-10-07

### Added

- Zona horaria en timestamps (configTzTime + epoch local).
- Config fail-safe: respaldo config_bak y restauracion automatica.

## [1.64.0] - 2026-10-07

### Added

- Registros de desplazamiento en cascada: agregar varios 74HC595/74HC165, cada uno con LATCH y sus 8 pines.
- Tooltips (?) de expansores con tipo de datos y voltajes.

## [1.63.0] - 2026-10-07

### Changed

- Ethernet LAN8720A: pines RMII oficiales Espressif documentados en HwProfile y visibles en Pines de buses.

## [1.62.0] - 2026-10-07

### Changed

- MCP23017 -> MCP23S17 (SPI) con CS y configuracion de los 16 pines.
- Registro de desplazamiento: usa MOSI/SCLK del bus SPI y solo LATCH por chip.

## [1.61.0] - 2026-10-07

### Changed

- Expansores separados: MCP23017 (direccion), 74HC595/74HC165 (tipo+pines) y GPIO, cada uno con su entrada.

## [1.60.0] - 2026-10-07

### Changed

- ADS1115: el canal A0-A3 se elige desde cada sensor analogico (FUENTE=ADS1115), no desde el chip.

## [1.59.0] - 2026-10-07

### Added

- ADS1115: canal A0-A3 y magnitud (que mide) configurables.

## [1.58.0] - 2026-10-07

### Added

- DS18B20: lectura por direccion ROM (getTempC por DeviceAddress).

## [1.57.0] - 2026-10-07

### Changed

- DS18B20: un unico pin de bus 1-Wire y direccion ROM por sensor.

## [1.56.0] - 2026-10-07

### Added

- Fuente ADC (ESP32 nativo o ADS1115) para sensores analogicos.
- Multiples DS18B20 (agregar/eliminar con nombre).

## [1.55.0] - 2026-10-07

### Changed

- Sensores especificos: Veleta, Bateria, Anemometro y Pluviometro (cada uno con su entrada/canal).

## [1.54.0] - 2026-10-07

### Changed

- Sensores con descripcion (tooltip ?) y nombres aclarados (veleta, pluviometro, anemometro).

## [1.53.0] - 2026-10-07

### Fixed

- Switches de sensores (toggle) ahora conmutan (label).

### Added

- Seccion Expansores y salidas: registro 74HC595/74HC165 + GPIO (nativo o MCP23017).
- Endpoint POST /api/v1/config/io.

## [1.52.0] - 2026-10-07

### Changed

- Sensores: deshabilitados por defecto (seguridad), toggle con estilo y selector de direccion I2C.
- Guardar solo los sensores habilitados (evita error de tamano NVS).

## [1.51.0] - 2026-10-07

### Added

- Pagina /config/sensors: configurar habilitacion y pines de los 17 sensores soportados.
- Endpoint POST /api/v1/config/sensors.

## [1.50.0] - 2026-10-07

### Added

- Dashboard publico sin sesion (solo tema + login, sin menu ni edicion).
- Footer con nombre/version/board (adaptable).
- Ruta GET /login.

## [1.49.0] - 2026-10-07

### Changed

- Layout: posiciones preservadas al recargar (sin compact).
- Botones de edicion/borrar solo visibles en modo Editar.
- Graficas con altura fija.

### Debug

- Log serial de fallo al guardar config (putString).

## [1.48.0] - 2026-10-07

### Fixed

- Tarjetas duplicadas por colision de clave (mkey incluye measurement).
- Guardar layout en clave NVS separada (arregla 500 por tamano).
- Graficas demo con historico ficticio + refresco mas lento (60s).

## [1.47.0] - 2026-10-07

### Fixed

- Dashboard: arreglo del bug que dejaba la pagina en Cargando (IIFE de veleta huérfana).
- OTA: barra de progreso y redireccion al dashboard.

## [1.46.0] - 2026-10-07

### Fixed

- Buffer JSON ampliado (8 KB) en endpoints (posible truncado de mediciones demo).
- /config/sensors muestra los pines (I2C, Modbus, CAN, LoRa, Zigbee, Ethernet).

## [1.45.0] - 2026-10-07

### Fixed

- Guardar login/estacion: PUT /api/v1/config usa webAuthed() (antes authorized()).
- Tarjeta de reloj (hora NTP) en el dashboard.

## [1.44.0] - 2026-10-07

### Added

- Modo demo (SEMA_DEMO): valores ficticios para probar la web sin sensores.
- Pagina /config/sensors (listado + origen de pines).
- Enlace mDNS en /config/network y OTA check via firmware_manifest.json.

### Changed

- mDNS: hostname saneado (corroborado contra ESPmDNS core 3.x).

## [1.43.0] - 2026-10-07

### Changed

- CSS unificado: dashboard usa las mismas variables/navbar que /config.
- mDNS: saneamiento del hostname (solo alfanumerico y guiones).

## [1.42.0] - 2026-10-07

### Fixed

- Autenticacion de las paginas /config/*: acceso web unificado (sin login configurado = abierto).
- Paginas de config ahora muestran y guardan valores correctamente.

### Changed

- NTP/zona horaria con listados (offsets + servidores + personalizado).
- Dashboard: navbar compartida + boton tema en el header.

## [1.41.0] - 2026-10-07

### Changed

- Rutas /config/network, /config/security, /config/system, /config/wind.
- Dashboard limpio (solo grid + graficos).
- CSS centrado + navbar mejorada.

### Added

- Config NTP (servidor + zona horaria) en /config/system.
- Comprobar actualizacion desde GitHub.

## [1.40.0] - 2026-10-07

### Added

- Multi-pagina: rutas /network, /security, /system con navbar compartida.
- IP estatica/DNS/gateway en la config de red.
- Claves API adicionales con nombre (generar/revocar).

## [1.39.0] - 2026-10-07

### Fixed

- Dashboard: sin parpadeo al refrescar (construccion unica + actualizacion de valores).
- Escaneo WiFi: reintento y respuesta valida ante fallo.

## [1.38.0] - 2026-10-07

### Fixed

- Dashboard Gridstack: arreglo de superposicion al anadir/eliminar tarjetas (removeAll + compact).

## [1.37.0] - 2026-10-07

### Added

- Escaneo WiFi + autocompletado de SSID (GET /api/v1/wifi/scan).
- Login por usuario/contrasena (security.username/password).
- Navbar y auto-reinicio al guardar la red.

## [1.36.0] - 2026-10-07

### Fixed

- Config: buffer JSON ampliado (16 KB) — arregla el error al guardar.

### Changed

- Red WiFi separada de la config de estacion/seguridad (POST /api/v1/config/network).

## [1.35.0] - 2026-10-07

### Added

- Verificación de integridad OTA (cabecera X-SHA256).

## [1.34.0] - 2026-10-07

### Added

- Tema claro/oscuro persistente en el dashboard (botón 🌓).

## [1.33.0] - 2026-10-06

### Added

- Export CSV del histórico (`/api/v1/history?format=csv` + botón en el dashboard).
- Retención por tiempo del histórico (`storage.retention_days`).

## [1.32.0] - 2026-10-06

### Added

- Gráficos del dashboard: series múltiples, ejes con tiempo/unidad y rangos 1h/24h/7d.
- Documentación `docs/ETHERNET-Y-BUILDFLAGS.md` (Ethernet dual-chip + build_flags).

### Changed

- `/api/v1/history` acepta hasta 3000 registros.

## [1.31.0] - 2026-10-06

### Added

- Dashboard: añadir/eliminar tarjetas y tarjetas de gráficos (última hora) por magnitud.

## [1.30.0] - 2026-10-06

### Changed

- Gridstack.js servido localmente desde LittleFS (sin CDN): dashboard offline.
- `data/` con `gridstack-all.min.js` + `gridstack.min.css` (flashear con `uploadfs`).

## [1.29.0] - 2026-10-06

### Added

- Dashboard con Gridstack.js (layout editable, global, guardado en config).
- Calibración de la veleta WH-SP-WD por tabla de 8 resistencias (web).
- `POST /api/v1/wind/resistors` y `POST /api/v1/dashboard/layout`.

### Changed

- Dirección de viento calculada por tabla de resistencias (16 posiciones: 8 directas + 8 en paralelo).

## [1.28.0] - 2026-10-06

### Added

- Unidades métricas/imperiales (config `system.units`).
- Magnitudes derivadas: punto de rocío, índice de calor, sensación térmica, QNH, VPD, AQI, altitud barométrica, tasa de lluvia, dirección de viento.
- Calibración de norte de la veleta (`POST /api/v1/wind/north`).
- `sensors[].enabled` para apagar sensores desde la web.

### Changed

- `/api/v1/sensors` devuelve magnitudes derivadas + conversión de unidades.

## [1.27.0] - 2026-10-06

### Added

- Binarios por board + `firmware_manifest.json` multi-chip (OTA por chip).
- Tablas de particiones 4/8/16 MB.
- Board futura ESP32-WROOM-32U (16 MB) en `platformio.ini` y `HwProfile.hpp`.

### Changed

- `/api/v1/system` expone `board` y `flash_mb`.

## [1.26.0] - 2026-10-06

### Added

- Perfil de hardware centralizado (`include/hw/HwProfile.hpp`) con `build_flags`: features (`SEMA_USE_*`), transceiver Modbus (`SEMA_MODBUS_ISOLATED`) y origen de pines (`SEMA_PINS_FROM_FILE`).

### Changed

- Compilación condicional de los buses; W5500 en periférico SPI dedicado (CS propio), separado del SPI de LoRa.

## [1.25.0] - 2026-10-06

### Changed

- Ethernet W5500 (ESP32-S3): de pila separada a driver ESP-IDF `esp_eth` integrado a lwIP. El WebServer ahora sirve sobre W5500.

## [1.24.0] - 2026-10-06

### Added

- Ethernet con dos variantes por `build_flags`: LAN8720A nativo (`BOARD_ESP32_WROOM`) y W5500 SPI (`BOARD_ESP32_S3`).

## [1.23.0] - 2026-10-06

### Added

- Zigbee (RF-BM-2652P2 / CC2652P2, ZNP por UART) — config `zigbee` + API `/api/v1/zigbee`.

## [1.22.0] - 2026-10-06

### Added

- LoRa (SX1262) envío/recepción de paquetes (config `lora` + API `/api/v1/lora`).

## [1.21.0] - 2026-10-06

### Added

- CAN 2.0 (TWAI) envío/recepción de tramas (config `can` + API `/api/v1/can`).

## [1.20.0] - 2026-10-06

### Added

- RS485/Modbus RTU maestro (config `modbus` + API `/api/v1/modbus`).

## [1.19.0] - 2026-10-06

### Added

- Sensor SOLAR (radiación solar, piranómetro analógico) — 17º tipo de sensor.

## [1.18.0] - 2026-10-06

### Added

- Sensor CO (monóxido de carbono, analógico) — 16º tipo de sensor.

## [1.17.0] - 2026-10-06

### Added

- Shift registers 74HC595/74HC165 (config `shift_register` + API `/api/v1/shift`).

## [1.16.0] - 2026-10-06

### Security

- Cookie de sesión con `SameSite=Strict` (mitiga CSRF contra `PUT /config`).

## [1.15.0] - 2026-10-06

### Added

- Sensor ADS1115 (ADC externo 16 bits, 4 canales) sobre I²C (15º tipo de sensor).

## [1.14.0] - 2026-10-06

### Added

- Expansor MCP23017 en GPIO (`expander_addr`): 16 GPIO extra por I²C.

## [1.13.0] - 2026-10-06

### Added

- Sensor AS3935 (detección de rayos) sobre I²C (14º tipo de sensor).

## [1.12.0] - 2026-10-06

### Added

- Expiración de sesión del login web (1 h, deslizante).

## [1.11.0] - 2026-10-06

### Added

- Autenticación MQTT (usuario/contraseña) desde configuración (`mqtt_user`/`mqtt_pass`).

## [1.10.0] - 2026-10-06

### Added

- Sensor SGP30 (eCO₂ y TVOC) sobre I²C (13º tipo de sensor).

## [1.9.0] - 2026-10-06

### Added

- Hot reload de sensores: `PUT /config` re-crea el catálogo de sensores sin reinicio.

## [1.8.0] - 2026-10-06

### Added

- Hot reload de publicadores: `PUT /config` re-aplica webhook y MQTT sin reinicio.

## [1.7.0] - 2026-10-06

### Added

- GPIO standalone configurable (D-0050): entradas/salidas digitales por config +
  API `/api/v1/gpio` (GET lee, POST escribe) y hot reload.

## [1.6.0] - 2026-10-06

### Added

- Rate limiting en el login (D-0048): bloquea tras 5 intentos fallidos durante 60 s.

## [1.5.0] - 2026-10-04

### Added

- Edición de configuración desde la UI: formulario en el dashboard (nombre, WiFi,
  hostname, claves) + botón cerrar sesión.

## [1.4.0] - 2026-10-04

### Added

- Gráfico de temperatura en el dashboard (canvas, últimas 100 muestras).

## [1.3.0] - 2026-10-04

### Added

- Dashboard avanzado: sección de histórico en la web (últimas 20 mediciones con
  fecha/hora).

## [1.2.0] - 2026-10-04

### Added

- Re-aplicar configuración sin reinicio: reglas y calibración se re-aplican al
  hacer `PUT /config` (sensores/publicadores aún requieren reinicio).

## [1.1.0] - 2026-10-04

### Added

- Rotación del `EventLog` (D-0057): el archivo de eventos conserva los últimos N al
  superar 2× el límite, en lugar de crecer sin límite.

## [1.0.0] - 2026-10-04

### Primera versión estable

Base completa de SEMA, lista para su alcance principal:

- **Core modular**: `SemaCore`, `EventBus`, `ConfigManager` (schema=1), Storage
  (NVS + LittleFS), `Scheduler`, `CapabilityManager`, `Watchdog`, `HealthMonitor`,
  `PowerManager`.
- **Sensores (12 tipos / 5 interfaces)**: I²C (BME280, BMP280, SHT40, SHT31, AHT20,
  BH1750, VEML6075, SCD30), 1-Wire (DS18B20 multi-dispositivo), ADC, PCNT
  (lluvia/viento), UART (PMS5003). Catálogo configurable por factoría (D-0042) y
  Board Profile (D-0050) para PCBs.
- **Datos**: flujo MEDIR→VALIDAR→PROCESAR→ALMACENAR→PUBLICAR, derivadas (punto de
  rocío, índice de calor, presión de vapor, humedad absoluta), histórico con
  rotación y NTP/RTC (epoch UTC).
- **Web/API**: dashboard con login por sesión, REST `/api/v1` completa, WebSocket,
  eventos/alarmas persistentes.
- **Operación**: OTA con rollback, mDNS, reconexión WiFi, energía (deep sleep +
  wake), backup/restore, diagnóstico y Health Monitor.

## [0.56.0] - 2026-10-03

### Added

- Login web con sesión (cookie): página de acceso para el dashboard y protección
  de `GET /config` y `GET /backup` (claves). Sin claves configuradas queda abierto.

## [0.55.0] - 2026-10-03

### Added

- NTP/RTC (D-0044): sincronización de reloj por NTP y timestamps epoch UTC reales
  en las mediciones (`nowEpoch()` con fallback a uptime).

## [0.54.0] - 2026-10-03

### Added

- Board Profile (D-0050): `include/core/BoardProfile.hpp` con `SEMA_FIXED_HARDWARE`
  y pines fijos para PCB personalizada (deshabilita la configuración de pines por web).

## [0.53.0] - 2026-10-03

### Added

- Rotación del histórico (D-0057): `HistoryStore` conserva la mitad más reciente y
  reescribe al alcanzar el límite (ya no descarta las mediciones nuevas).

## [0.52.0] - 2026-10-03

### Added

- Cálculos derivados adicionales (D-0044/§83): presión de vapor (hPa) y humedad
  absoluta (g/m³).

## [0.51.0] - 2026-10-03

### Added

- Detección 1-Wire (`README.md` §12): `Ds18b20Sensor` lee todos los DS18B20 del
  bus (multi-dispositivo, ids `SOIL`, `SOIL_1`, …).

## [0.50.0] - 2026-10-03

### Added

- Driver `Pms5003Sensor` (PM1/PM2.5/PM10) por UART (Fase 5); `SensorSpec` con
  pines `rx`/`tx`.

## [0.49.0] - 2026-10-03

### Added

- Driver `Scd30Sensor` (CO₂, temperatura y humedad) sobre I²C (Fase 5).

## [0.48.0] - 2026-10-03

### Added

- Driver `Veml6075Sensor` (radiación UV: UVA/UVB/índice UV) sobre I²C (Fase 4).

## [0.47.0] - 2026-10-03

### Added

- Sensor `PcntSensor` (conteo de pulsos por PCNT, D-0051/§21): pluviómetro,
  anemómetro, etc. Integrado en la factoría (`model: "PCNT"`).

## [0.46.0] - 2026-10-03

### Added

- Respaldo/restauración (D-0044/D-0046): `GET/POST /api/v1/backup` con artefacto
  autodescriptivo (config + metadatos).

## [0.45.0] - 2026-10-03

### Added

- Calibración configurable (D-0055): `calibrations` en `schema=1` (gain/offset/rango
  por canal).

## [0.44.0] - 2026-10-03

### Added

- Reglas de alarma configurables (D-0059): `rules` en `schema=1`; `Rule` ahora usa
  `String` (sin riesgo de punteros colgantes).

## [0.43.0] - 2026-10-03

### Added

- Publicadores configurables (D-0010): `publishers` en `schema=1` (webhook URL,
  MQTT host/puerto/topic).

## [0.42.0] - 2026-10-03

### Added

- `/api/v1/diagnostics` enriquecido: firmware/hw, salud, tareas, módulos, eventos
  y heap.

## [0.41.0] - 2026-10-03

### Added

- Health Monitor (D-0020): estado de salud agregado (`HEALTHY`/`DEGRADED`/`ERROR`)
  y `/api/v1/health` con métricas (liveness + sensores + heap).

## [0.40.0] - 2026-10-03

### Added

- `security.server_key` (D-0048): clave API del Servidor Central → SEMA para
  configuración de riesgo por API; la web local usa `api_key`.

## [0.39.0] - 2026-10-03

### Added

- Drivers `Sht31Sensor` y `Bmp280Sensor` (I²C) + entradas en la factoría; completa
  el catálogo de Fase 2 (`README.md` §9-10).

## [0.38.0] - 2026-10-03

### Added

- Catálogo de sensores configurable (D-0042): `sensors` en `schema=1` y
  `SensorFactory`; la configuración define qué drivers se instancian.

## [0.37.0] - 2026-10-03

### Added

- Política de reconexión WiFi con backoff exponencial (`README.md` §183).

## [0.36.0] - 2026-10-03

### Added

- Watchdog jerárquico (D-0019): task watchdog del ESP32 para el bucle principal.

## [0.35.0] - 2026-10-03

### Added

- Dashboard web (UI): página HTML servida en `/` que consume la API local y
  muestra estado + mediciones con auto-refresco.

## [0.34.0] - 2026-10-03

### Added

- Wake-up por GPIO de lluvia (D-0022): `PowerManager::enableRainWakeup()`.
- `energy.rain_pin` en `schema=1`.

## [0.33.0] - 2026-10-03

### Added

- `PowerManager` (D-0054): perfiles energéticos y deep sleep con wake por timer RTC.
- `GET /api/v1/energy` (perfil y motivo de wake).

## [0.32.0] - 2026-10-03

### Added

- mDNS (`README.md` §61): la estación se resuelve como `<hostname>.local`.
- `WiFiManager::mdnsStarted()`.

## [0.31.0] - 2026-10-03

### Added

- `EventLog` generalizado (D-0008/§205): registra y persiste todos los tipos de
  evento; evento de arranque `system/boot`.
- `GET /api/v1/events` (todos los eventos); `/api/v1/alarms` filtra alarmas.

## [0.30.0] - 2026-10-03

### Added

- Sensor analógico `AdcSensor` (ADC interno, D-0051/§32-33): escala/offset.
- Medición de tensión de batería (D-0021/§37) con divisor resistivo.

## [0.29.0] - 2026-10-03

### Added

- OTA con rollback (D-0049): `POST /api/v1/ota` (multipart/form-data, protegido)
  actualiza el firmware sobre las particiones OTA redundantes mediante `Update`.

## [0.28.0] - 2026-10-03

### Added

- `GET /api/v1/capabilities` (lista de capacidades de la plataforma, D-0051).
- `GET /api/v1/network` (modo, conexión, IP, RSSI).

## [0.27.0] - 2026-10-03

### Added

- `GET /api/v1/sensors` expone el catálogo (`catalog`: id, model, interface,
  healthy) junto a las mediciones (README §48).

## [0.26.0] - 2026-10-03

### Added

- Driver `Aht20Sensor` (temperatura y humedad) sobre I²C (`README.md` §9-10).
- Dependencia Adafruit AHTx0.

## [0.25.0] - 2026-10-03

### Added

- Persistencia de alarmas (D-0041/§87): `AlarmLog` guarda los eventos `Alarm` en
  LittleFS (JSONL) y los recarga al arrancar.

## [0.24.0] - 2026-10-03

### Added

- Driver `Bh1750Sensor` (luminosidad, lux) sobre I²C (`README.md` §13).

## [0.23.0] - 2026-10-03

### Added

- Autenticación de API (D-0048): `security.api_key` en `schema=1`; las
  operaciones de escritura (`PUT /api/v1/config`, `POST /api/v1/restart`)
  exigen el header `X-API-Key` cuando la clave está configurada.
- Endpoint `POST /api/v1/restart`.

## [0.22.0] - 2026-10-03

### Added

- WebSocket en `/ws` (puerto 81): difunde las mediciones en tiempo real a los
  clientes conectados (D-0041/§226). Dependencia WebSockets.

## [0.21.0] - 2026-10-03

### Added

- Configuración desde la web (D-0042): `PUT /api/v1/config` aplica la
  configuración de forma transaccional (validar → aplicar → persistir → rollback).
- `ConfigManager::applyJson()`.

## [0.20.0] - 2026-10-03

### Added

- Publicador MQTT (D-0010/§56): `MqttPublisher` que publica el Modelo Canónico
  como JSON en un topic. Dependencia PubSubClient.

## [0.19.0] - 2026-10-03

### Added

- `AlarmLog`: registro acotado de alarmas alimentado desde el Event Bus.
- Endpoint `GET /api/v1/alarms` (D-0041) para consultar las alarmas recientes.
- `Event` ahora es propietario de sus cadenas (String), evitando punteros colgantes.

## [0.18.0] - 2026-10-03

### Added

- Motor de reglas y alarmas (D-0059): `RuleEngine` con operadores `>`, `<`, `>=`, `<=`.
- Las reglas publican eventos `Alarm` en el Event Bus (D-0045); suscriptor de
  ejemplo que registra alarmas en serial.

## [0.17.0] - 2026-10-03

### Added

- Infraestructura de publicadores (D-0010): `Publisher`, `PublisherManager`.
- `HttpPublisher` (webhook genérico, D-0047/§113): POST JSON del Modelo Canónico.
- Los publicadores se ejecutan tras el almacenamiento de cada medición.

## [0.16.0] - 2026-10-03

### Added

- Driver `Ds18b20Sensor` (temperatura) sobre 1-Wire (`README.md` §12).
- Dependencias OneWire y DallasTemperature.

## [0.15.0] - 2026-10-03

### Added

- Calibración y validación de rango (D-0055/§84): `Calibration` + `applyCalibration`.
- `SensorManager::setCalibration()` por canal; las mediciones fuera de rango se
  marcan `OUT_OF_RANGE` (D-0056).

## [0.14.0] - 2026-10-03

### Added

- Cálculos derivados (`README.md` §83): `DerivedEngine` con punto de rocío e
  índice de calor, calculados a partir de temperatura y humedad.

## [0.13.0] - 2026-10-03

### Added

- Detección I²C (D-0058): `I2cScanner` con catálogo de modelos por dirección.
- Dispositivos detectados expuestos en `/api/v1/diagnostics` (`i2c_devices`).

## [0.12.0] - 2026-10-03

### Added

- Driver `Sht40Sensor` (temperatura y humedad) sobre I²C (D-0002/D-0043).
- Dependencia Adafruit SHT4x.

## [0.11.0] - 2026-10-03

### Added

- Endpoint `GET /api/v1/history?limit=N` (`README.md` §110) para consultar el histórico.
- `HistoryStore::readRecent()` y `parseQuality()` (deserialización de Quality Flags).

## [0.10.0] - 2026-10-03

### Added

- Histórico persistente (D-0046/D-0057): `HistoryStore` JSONL sobre LittleFS.
- Tabla de particiones propia (`partitions.csv`) con partición `spiffs` de datos.
- Las mediciones se guardan tras cada lectura; `/api/v1/diagnostics` expone el
  conteo de entradas del histórico.

## [0.9.0] - 2026-10-03

### Added

- Fase 2 — Sensor Engine (primera iteración):
  - `Sensor` (interfaz de driver por magnitud) y `SensorManager` (registro + lectura).
  - Driver `Bme280Sensor` (temperatura, humedad, presión) sobre I²C.
  - Endpoint `GET /api/v1/sensors` y contadores reales en `/api/v1/health`.
- Dependencias Adafruit BME280 (+ Unified Sensor, BusIO).

## [0.8.0] - 2026-10-03

### Added

- `Scheduler` (D-0018): tareas periódicas por intervalo.
- `WiFiManager`: conexión STA o Access Point de emergencia (`README.md` §59-60).
- `HttpServer`: REST local `/api/v1/status·health·system·config·diagnostics` (D-0041).
- `NetworkConfig.password` y `ConfigManager::toJson()`.

## [0.7.0] - 2026-10-03

### Added

- `include/core/Measurement.hpp`: Modelo Canónico de Mediciones (D-0044) con
  Quality Flags (D-0056).
- Event Bus tipado (D-0045): `Event` con `id`, `severity`, `correlation_id` y
  `target`; enum `Severity`.
- `docs/IMPLEMENTACION.md` §13: especificación técnica de D-0041, D-0042, D-0044,
  D-0045 y D-0046.

## [0.6.0] - 2026-10-03

### Added

- Núcleo de la Fase 1:
  - `ConfigManager` (schema=1, NVS transaccional con rollback).
  - Storage API + backend `NvsStore` (Preferences).
  - `CapabilityManager` + enumeración `Capability`.
  - `Task` (abstracción de tarea sobre FreeRTOS, afinidad `AUTO`).
- Dependencia `ArduinoJson@6` para serialización de configuración.

## [0.5.0] - 2026-10-03

### Changed

- `docs/DUDAS-Y-DECISIONES.md`: las 20 dudas (Q-0001…Q-0020) resueltas y
  convertidas en decisiones D-0041…D-0060. La sección 5 pasa a ser
  "Resolución de dudas abiertas".
- Contrato arquitectónico completo: 60 decisiones cerradas (D-0001…D-0060).

## [0.4.0] - 2026-10-03

### Added

- Decisiones de implementación D-0041…D-0045 que cierran las primeras dudas:
  - D-0041: endpoints REST mínimos de Fase 1 (`/api/v1/*`).
  - D-0042: JSON Schema de configuración `schema=1`.
  - D-0043: Modelo Canónico de Mediciones.
  - D-0044: estructura del Event Bus.
  - D-0045: esquema de almacenamiento local (Storage API).

## [0.3.0] - 2026-10-03

### Changed

- `docs/DUDAS-Y-DECISIONES.md` llevado a contrato arquitectónico: 40 decisiones
  (D-0001…D-0040) y 20 dudas (Q-0001…Q-0020).
- `docs/IMPLEMENTACION.md` incorpora la compatibilidad por perfiles
  (Capability / Resource / Runtime Manager + HAL) y el Storage API.
- Corrección D-0003: almacenamiento y protocolos como abstracciones del Core.

## [0.2.0] - 2026-10-03

### Added

- Documentación de planificación y arquitectura:
  - `docs/IMPLEMENTACION.md` (arquitectura e implementación).
  - `docs/MEJORAS.md` (roadmap por fases).
  - `docs/DUDAS-Y-DECISIONES.md` (decisiones de arquitectura).
- Núcleo modular del firmware (inicio de la Fase 1):
  - `include/core/Module.hpp` (contrato de módulo y ciclo de vida).
  - `include/core/ModuleRegistry.hpp` (registro de módulos).
  - `include/core/EventBus.hpp` (bus interno de eventos).
  - `include/core/SemaCore.hpp` (orquestador del Core).
- `src/main.cpp` reducido a arrancar el Core.

## [0.1.0] - 2026-10-03

### Added

- Arranque inicial del proyecto **SEMA** (Sistema de Estación Meteorológica Autónoma).
- Estructura base del firmware con PlatformIO (`esp32doit-devkit-v1`, framework Arduino).
- Constantes de versión del firmware en `include/core/Version.hpp`.
- Convenciones de arranque del proyecto:
  - `docs/REGLAS-DE-TRABAJO.md`
  - `docs/ESTANDAR-DOCUMENTACION.md`
  - `docs/VERSIONADO.md`
  - `DESIGN-SYSTEM.md`
  - `SECURITY.md`

[1.117.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.117.0
[1.116.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.116.0
[1.115.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.115.0
[1.114.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.114.0
[1.113.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.113.0
[1.112.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.112.0
[1.111.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.111.0
[1.110.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.110.0
[1.109.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.109.0
[1.108.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.108.0
[1.107.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.107.0
[1.106.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.106.0
[1.105.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.105.0
[1.104.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.104.0
[1.103.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.103.0
[1.102.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.102.0
[1.101.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.101.0
[1.100.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.100.0
[1.99.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.99.0
[1.98.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.98.0
[1.97.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.97.0
[1.96.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.96.0
[1.95.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.95.0
[1.94.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.94.0
[1.93.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.93.0
[1.92.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.92.0
[1.91.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.91.0
[1.90.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.90.0
[1.89.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.89.0
[1.88.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.88.0
[1.87.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.87.0
[1.86.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.86.0
[1.85.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.85.0
[1.84.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.84.0
[1.83.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.83.0
[1.82.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.82.0
[1.81.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.81.0
[1.80.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.80.0
[1.79.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.79.0
[1.78.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.78.0
[1.77.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.77.0
[1.76.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.76.0
[1.75.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.75.0
[1.74.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.74.0
[1.73.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.73.0
[1.72.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.72.0
[1.71.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.71.0
[1.70.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.70.0
[1.69.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.69.0
[1.68.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.68.0
[1.67.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.67.0
[1.66.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.66.0
[1.65.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.65.0
[1.64.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.64.0
[1.63.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.63.0
[1.62.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.62.0
[1.61.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.61.0
[1.60.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.60.0
[1.59.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.59.0
[1.58.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.58.0
[1.57.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.57.0
[1.56.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.56.0
[1.55.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.55.0
[1.54.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.54.0
[1.53.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.53.0
[1.52.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.52.0
[1.51.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.51.0
[1.50.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.50.0
[1.49.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.49.0
[1.48.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.48.0
[1.47.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.47.0
[1.46.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.46.0
[1.45.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.45.0
[1.44.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.44.0
[1.43.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.43.0
[1.42.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.42.0
[1.41.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.41.0
[1.40.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.40.0
[1.39.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.39.0
[1.38.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.38.0
[1.37.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.37.0
[1.36.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.36.0
[1.35.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.35.0
[1.34.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.34.0
[1.33.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.33.0
[1.32.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.32.0
[1.31.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.31.0
[1.30.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.30.0
[1.29.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.29.0
[1.28.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.28.0
[1.27.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.27.0
[1.26.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.26.0
[1.25.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.25.0
[1.24.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.24.0
[1.23.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.23.0
[1.22.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.22.0
[1.21.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.21.0
[1.20.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.20.0
[1.19.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.19.0
[1.18.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.18.0
[1.17.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.17.0
[1.16.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.16.0
[1.15.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.15.0
[1.14.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.14.0
[1.13.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.13.0
[1.12.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.12.0
[1.11.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.11.0
[1.10.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.10.0
[1.9.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.9.0
[1.8.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.8.0
[1.7.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.7.0
[1.6.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.6.0
[1.5.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.5.0
[1.4.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.4.0
[1.3.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.3.0
[1.2.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.2.0
[1.1.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.1.0
[1.0.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v1.0.0
[0.56.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.56.0
[0.55.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.55.0
[0.54.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.54.0
[0.53.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.53.0
[0.52.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.52.0
[0.51.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.51.0
[0.50.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.50.0
[0.49.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.49.0
[0.48.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.48.0
[0.47.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.47.0
[0.46.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.46.0
[0.45.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.45.0
[0.44.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.44.0
[0.43.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.43.0
[0.42.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.42.0
[0.41.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.41.0
[0.40.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.40.0
[0.39.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.39.0
[0.38.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.38.0
[0.37.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.37.0
[0.36.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.36.0
[0.35.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.35.0
[0.34.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.34.0
[0.33.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.33.0
[0.32.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.32.0
[0.31.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.31.0
[0.30.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.30.0
[0.29.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.29.0
[0.28.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.28.0
[0.27.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.27.0
[0.26.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.26.0
[0.25.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.25.0
[0.24.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.24.0
[0.23.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.23.0
[0.22.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.22.0
[0.21.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.21.0
[0.20.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.20.0
[0.19.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.19.0
[0.18.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.18.0
[0.17.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.17.0
[0.16.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.16.0
[0.15.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.15.0
[0.14.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.14.0
[0.13.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.13.0
[0.12.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.12.0
[0.11.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.11.0
[0.10.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.10.0
[0.9.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.9.0
[0.8.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.8.0
[0.7.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.7.0
[0.6.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.6.0
[0.5.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.5.0
[0.4.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.4.0
[0.3.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.3.0
[0.2.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.2.0
[0.1.0]: https://github.com/AlessandroKlein/SEMA/releases/tag/v0.1.0
