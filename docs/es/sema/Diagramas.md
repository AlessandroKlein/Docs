---
tags:
  - sema
  - diagramas
---

# Diagramas

> **Tipo:** Concepto | **Estado:** Estable | **Fecha:** 2026-12-10 | **Firmware:** v1.117.0

Diagramas de la implementación **real** de SEMA. Todos los nodos usan los nombres
de clase, archivo o clave que existen en el código de v1.117.0; no hay nodos
inventados. Donde el diseño aspiracional difiere de lo implementado, se indica.

## 1. Arquitectura de alto nivel (v1.117.0)

```mermaid
flowchart TB
    subgraph HW["Hardware (ESP32)"]
        SENS["Sensores: I2C · 1-Wire · ADC · PCNT · UART"]
        ACT["GPIO / MCP23017 / SD (SPI)"]
        SD["microSD (SPI, CS configurable)"]
    end

    subgraph CORE["SemaCore — src/core/SemaCore.cpp"]
        SC["SemaCore::setup() / SemaCore::loop()"]
        SENSORS["SensorManager + SemaSensorFactory + 21 modelos"]
        DERIV["DerivedCalculator + CoreHooks.computeDerived"]
        STORE["HistoryStore (LittleFS/Flash/SD) · EventLog (LittleFS) · NvsStore"]
        CFG["ConfigManager (schema 1)"]
        BUS["EventBus + RuleEngine"]
        PUB["PublisherManager → HttpPublisher · MqttPublisher\n    WeatherPublishers (7 servicios)"]
        WEB["HttpServer (WebServer :80 + WebSocketsServer :81)"]
        HEALTH["HealthMonitor + Watchdog (TWDT + RWDT 10 s)"]
        SCHED["Scheduler (core.heartbeat 5 s · sensors.read 10 s)"]
        CAPS["CapabilityManager"]
        POWER["PowerManager (ULP + Deep Sleep)"]
    end

    subgraph OPT["Módulos opcionales (compile-time SEMA_USE_*)"]
        ETH["EthernetManager (LAN8720A RMII / W5500 SPI)"]
        WIFI["WiFiManager (STA/AP + mDNS + backoff)"]
        MODBUS["ModbusManager (Serial2 + ModbusMaster)"]
        CAN["CanManager (TWAI)"]
        LORA["LoraManager (SX1262 vía RadioLib)"]
        ZIG["ZigbeeManager (ZNP por Serial1)"]
    end

    subgraph EXT["Externo"]
        DASH["Dashboard web (navegador)"]
        MQTTB["Broker MQTT"]
        HOOK["Webhook HTTP"]
        WEATHER_API["APIs Meteorológicas (7 servicios)"]
        GITHUB["GitHub Releases API"]
    end

    SENS --> SENSORS
    SC --> CAPS
    SC --> CFG
    SC --> SENSORS
    SC --> STORE
    SC --> WEB
    SC --> SCHED
    SC --> HEALTH
    SC --> POWER
    SENSORS --> DERIV
    SCHED --> SENSORS
    SCHED --> STORE
    SCHED --> PUB
    SCHED --> BUS
    SENSORS --> WEB
    DERIV --> STORE
    BUS --> STORE
    BUS --> WEB
    CFG --> SENSORS
    CFG --> OPT
    CFG --> PUB
    WEB --> DASH
    PUB --> MQTTB
    PUB --> HOOK
    PUB --> WEATHER_API
    WEB --> GITHUB
    ACT --> SC
    SD --> STORE
    SC -.->|"composición directa, NO ModuleRegistry"| OPT
```

Lectura del diagrama: la flecha punteada final recuerda que los managers
opcionales son **miembros de `SemaCore`**, no módulos registrados. El
`ModuleRegistry` queda vacío en runtime (ver §6).

### 1.1. Novedades v1.115.0 en la arquitectura

```mermaid
flowchart LR
    subgraph NEW["Nuevos componentes v1.115.0"]
        WX["WeatherAggregatedPublisher<br/>+ 7 publicadores individuales"]
        UV["UvAnalogSensor (S12SD/GUVA-S12SD)"]
        PCNT["PcntSensor Multi-Unidad (0-7)\n  Software Interrupt Fallback"]
        OTA["OTA Avanzado\n  rollback · status · check · download\n  mTLS · Range · binary"]
        MTLS["mTLS Infrastructure\n  client cert · key · CA"]
        FACTORY["Factory Partition (1 MB)\n  Imagen rescate inmutable"]
        RWDT["RWDT (RTC Watchdog)\n  Reloj RTC independiente"]
        POWER["PowerManager Extendido\n  ULP · Wake Sources · WiFi/BT Control\n  Medición Energía (INA219/ADC)"]
        FLAGS["Feature Flags Granulares\n  SEMA_USE_* por componente"]
    end
```

## 2. Pipeline de datos (ciclo de 10 s)

Lectura del diagrama: la flecha punteada final recuerda que los managers
opcionales son **miembros de `SemaCore`**, no módulos registrados. El
`ModuleRegistry` queda vacío en runtime (ver §6).

## 2. Pipeline de datos (ciclo de 10 s)

Nombres reales: `SensorManager::readAll()`, `applyCalibration()`,
`CoreHooks.computeDerived()`, `HistoryStore::append()`,
`HttpServer::broadcastMeasurements()`, `PublisherManager::publishAll()`,
`RuleEngine::evaluate()`.

```mermaid
flowchart LR
    MEDIR["1. MEDIR<br/>Sensor::measure(out,4)<br/>SensorManager::readAll"] -->
    VALIDAR["2. VALIDAR<br/>Measurement::quality<br/>(8 Quality flags)"] -->
    CAL["3. CALIBRAR<br/>applyCalibration()<br/>gain · offset · rango"] -->
    PROC["4. PROCESAR<br/>DerivedCalculator::compute<br/>dew_point · heat_index<br/>vpd · absolute_humidity"] -->
    ALM["5. ALMACENAR<br/>HistoryStore::append<br/>JSONL en backend configurado"] -->
    PUB["6. PUBLICAR<br/>broadcastMeasurements (WS :81)<br/>HttpPublisher · MqttPublisher"] -->
    RULES["7. EVALUAR<br/>RuleEngine::evaluate<br/>EventBus → EventLog"]
```

Detalles verificados que el diagrama no muestra:

- Los pasos 5, 6 y 7 se ejecutan **por cada medición** en un bucle, salvo el
  broadcast WS, que se hace una vez con el vector completo.
- El paso 2 es informativo: ninguna etapa descarta mediciones por `quality`.
- El paso 3 solo actúa si hay una `Calibration` cuya clave sea exactamente
  `sensorId + ":" + channelId`.
- El paso 7 publica un `Event` con `type = EventType::Alarm`,
  `severity = Severity::Warning`, `value = (int32_t)(valor * 100)` y
  `correlationId = id de la regla`.

## 3. Ciclo de arranque (setup → loop)

```mermaid
sequenceDiagram
    autonumber
    participant BOOT as main.cpp setup()
    participant SC as SemaCore
    participant NVS as NvsStore
    participant FS as LittleFS / EventLog
    participant I2C as Wire + I2cScanner
    participant SEN as SensorManager
    participant NET as WiFiManager / EthernetManager
    participant WEB as HttpServer
    participant PUB as PublisherManager
    participant HEALTH as HealthMonitor + Watchdog

    BOOT->>SC: SemaCore::instance().setup()
    SC->>SC: Serial.begin(115200) + delay(200)
    SC->>NVS: store_.begin("sema")
    SC->>SC: history_.begin() (no monta nada sin SD)
    SC->>FS: eventLog_.begin() → LittleFS.begin(true)
    SC->>NVS: leer/incrementar "boots" → restartCount_
    SC->>SC: CapabilityManager::set(...) × 13
    SC->>FS: config_.load() (Lee /config.json; fallback NVS "config")
    SC->>SC: history_.setRetentionSeconds(retentionDays×86400)
    SC->>I2C: Wire.begin(21,22) + I2cScanner::scan()
    SC->>SEN: applySensors() → registerSensor + beginAll()
    SC->>SC: applyCalibrations() · gpio_.apply() · SPI.begin()
    SC->>NET: modbus/can/lora/zigbee/ethernet apply() + wifi_.begin()
    SC->>SC: configTzTime(TZ POSIX, ntpServer, "time.nist.gov")
    SC->>WEB: http_.begin(*this) → server_.begin() + ws_.begin() :81
    SC->>PUB: registerPublisher(webhook, mqtt) + applyPublishers()
    SC->>SC: applyRules() + subscribe(Alarm)
    SC->>HEALTH: registerTask x2 · watchdog_.begin(10) · health_.begin()
    SC->>SC: scheduler_.add x2 · modules_.enableAll() (vacío)
    SC->>SC: events_.publish(boot) [EventType::System]
    SC->>SC: log final por serial

    loop SemaCore::loop() — siempre en la misma tarea
        SC->>HEALTH: watchdog_.feed()
        SC->>SC: modules_.loopAll() (sin módulos)
        SC->>NET: wifi_.loop() · zigbee_.loop() · ethernet_.loop()
        SC->>WEB: http_.loop() → handleClient() + ws_.loop()
        SC->>SC: cada 3600 s: history_.aggregate()
        SC->>HEALTH: scheduler_.run()
    end
```

## 4. Scheduler y latidos

```mermaid
flowchart TB
    LOOP["SemaCore::loop() cada ~ms"] --> RUN["Scheduler::run()<br/>(millis() - lastRun >= intervalMs)"]
    RUN --> HB["task 'core.heartbeat'<br/>cada 5 000 ms"]
    RUN --> SR["task 'sensors.read'<br/>cada 10 000 ms"]
    HB --> H1["HealthMonitor::tick()"]
    HB --> H2["HealthMonitor::taskHeartbeat('core.heartbeat')<br/>timeout 30 000 ms"]
    SR --> S1["SensorManager::readAll()"]
    SR --> S2["HealthMonitor::setSensorStats(online, total)"]
    SR --> S3["taskHeartbeat('sensors.read')<br/>timeout 60 000 ms"]
    SR --> S4["broadcastMeasurements + append + publishAll + evaluate"]
    H1 --> STATUS["HealthMonitor::status()"]
    H2 --> STATUS
    S3 --> STATUS
    S2 --> STATUS
    STATUS --> API["GET /api/v1/health"]
```

El intervalo del `Scheduler` se compara con `millis()` en cada vuelta del `loop()`,
así que la precisión depende de cuánto tarde el resto del `loop()`. No hay
temporizadores por hardware ni tareas FreeRTOS propias.

## 5. Bus de eventos (estado real)

`EventBus::publish()` recorre sus suscripciones e invoca el handler **en forma
síncrona**, en la misma tarea que publica. No hay cola ni buffer intermedio.

```mermaid
flowchart TB
    subgraph EMISORES["Quién publica HOY"]
        B["SemaCore::setup()<br/>EventType::System, correlationId='boot'"]
        R["RuleEngine::evaluate()<br/>EventType::Alarm, Severity::Warning"]
    end
    BUS["EventBus::publish(event)<br/>(síncrono, sin cola)"]
    subgraph SUBS["Quiénes están suscritos"]
        EL["EventLog<br/>suscrito a los 9 EventType<br/>→ deque de 100 + /events.jsonl"]
        AL["Lambda en SemaCore::setup()<br/>suscrita a EventType::Alarm<br/>→ Serial.print '[ALARM]'"]
    end
    B --> BUS
    R --> BUS
    BUS --> EL
    BUS --> AL
    EL --> API1["GET /api/v1/events"]
    EL --> API2["GET /api/v1/alarms"]
```

⚠️ De los 9 tipos de `EventType` (`Sensor, Rain, Lightning, Battery, Network,
Alarm, System, Wake, Sleep`), **solo dos se emiten**: `System` (el boot) y `Alarm`
(reglas). No hay emisores de `Sensor`, `Rain`, `Lightning`, `Battery`, `Network`,
`Wake` ni `Sleep` en el firmware; por eso el diagrama conceptual de versiones
anteriores ("RAIN_START → Storage, Alarm, MQTT, Webhook, Dashboard, Wake Manager")
no se corresponde con el código. El campo `Event::id` se inicializa en 0 y nunca se
incrementa.

## 6. Módulos: lo documentado vs. lo implementado

```mermaid
flowchart LR
    subgraph DIS["Diseño documentado (README §53)"]
        A1["Available"] --> A2["Installed"] --> A3["Configured"] --> A4["Enabled"] --> A5["Running"]
        A5 --> A6["Disabled"] --> A7["Uninstalled"]
        A8["InstallError · ConfigError · RuntimeError · UpdateError"]
    end
    subgraph IMP["Implementado en v1.103.0"]
        B1["ModuleRegistry::enableAll()<br/>recorre modules_ (vector vacío)"]
        B2["cada Module::id() se registra<br/>solo si alguien llama registerModule()"]
        B3["NO HAY LLAMADAS a registerModule()<br/>en todo el árbol de código"]
        B1 --> B2 --> B3
    end
    DIS -.->|"el enum ModuleState existe,<br/>el flujo no se ejecuta"| IMP
```

Los servicios reales no usan ese flujo: se aplican con `apply(cfg)` al arrancar y
con los `SemaCore::applyX()` en caliente. Ver
[Modulos-y-ciclo-de-vida](Modulos-y-ciclo-de-vida.md).

## 7. Almacenamiento

```mermaid
flowchart TB
    subgraph NVS["NVS — namespace 'sema' (Preferences)"]
        K2["clave 'boots'<br/>contador de reinicios (uint32)"]
    end
    subgraph LFS["LittleFS (partición spiffs, 0x70000 = 448 KB)"]
        K1["/config.json<br/>JSON de configuración (schema 1)<br/>DynamicJsonDocument 16 384 B"]
        F1["/events.jsonl<br/>máx. 100 eventos en RAM<br/>rotación al llegar a 200 líneas"]
    end
    subgraph SDC["microSD (SPI, opcional)"]
        G1["/history.jsonl<br/>histórico crudo, máx. 10 000 entradas<br/>rotación: conserva la mitad más reciente"]
        G2["/history.jsonl.agg<br/>promedios por bucket de 3 600 s"]
    end
    HIST["HistoryStore"] -->|"append/readRecent/prune"| G1
    HIST -->|"aggregate() cada 3600 s"| G2
    EL["EventLog"] --> F1
    CFG["ConfigManager"] --> K1
    SC["SemaCore (restartCount_)"] --> K2
    CFG --> K3
    HIST -.->|"backend SD sin tarjeta: no guarda en SD"| X["elegir LittleFS/Flash o revisar SD"]
```

Nota: la configuración declara `storage.backend` con los valores válidos
`"littlefs" | "flash" | "sd"` (`ConfigManager::validate()`), pero el histórico se
escribe **siempre** en SD a través de `HistoryStore`; el campo `backend` no cambia
el destino del histórico.

## 8. Red y servicios expuestos (v1.115.0)

```mermaid
flowchart LR
    subgraph DEV["ESP32"]
        WIFI["WiFiManager<br/>STA (DHCP o IP fija) o AP"]
        MDNS["mDNS: http://&lt;hostname&gt;.local<br/>servicio http/tcp/80"]
        ETH["EthernetManager<br/>LAN8720A RMII (WROOM/WROOM32U)<br/>W5500 SPI (S3 / PCB Custom)"]
        HTTP["HttpServer<br/>WebServer en 80"]
        WS["WebSocketsServer en 81"]
        NTP["configTzTime → pool.ntp.org + time.nist.gov"]
    end
    BROWSER["Navegador"] -->|"HTTP :80"| HTTP
    BROWSER -->|"WebSocket :81"| WS
    MDNS --> BROWSER
    WIFI --> HTTP
    ETH --> HTTP
    NTP --> DEV
    HTTP -->|"POST"| HOOK["Webhook externo<br/>HttpPublisher, timeout 2 000 ms"]
    HTTP -->|"MQTT 1883"| MQTTB["Broker MQTT<br/>MqttPublisher"]
    HTTP -->|"OTA / API"| OTA_API["/api/v1/ota/*<br/>rollback · status · check · download\nmtls · binary"]
    HTTP -->|"Weather Pub"| WEATHER_API["7 Servicios Meteorológicos"]
```

## 9. Publicadores Meteorológicos (7 servicios)

```mermaid
flowchart TB
    subgraph AGG["WeatherAggregatedPublisher"]
        direction TB
        IN["Entrada: mediciones normalizadas<br/>(°C, hPa, %, m/s, mm, W/m², UV Index)"]
        CONV["Conversión de unidades automática<br/>Métrico ↔ Imperial"]
        OUT["Salida: payloads específicos por servicio"]
    end

    subgraph SERVICES["7 Servicios (flags SEMA_USE_WEATHER_*)"]
        WU["Wunderground<br/>PWS protocol<br/>HTTP POST /weatherstation/updateweatherstation.php"]
        WINDY["Windy Stations<br/>API v3 /stations/addMeasurement<br/>JSON + API Key"]
        WC["Weathercloud<br/>HTTP GET /wdata.php<br/>wID + wPASS + params"]
        OWM["OpenWeatherMap<br/>One Call API 3.0<br/>POST /data/3.0/onecall"]
        TS["ThingSpeak<br/>Channel API /update<br/>write API Key + field1..8"]
        BLYNK["Blynk Cloud<br/>HTTP GET /update/<token>\n  V0..Vn virtual pins"]
        INFLUX["InfluxDB v1/v2<br/>Line Protocol /write<br/>bucket + org + token"]
    end

    IN --> CONV
    CONV --> OUT
    OUT --> WU
    OUT --> WINDY
    OUT --> WC
    OUT --> OWM
    OUT --> TS
    OUT --> BLYNK
    OUT --> INFLUX

    classDef service fill:#e1f5fe,stroke:#01579b;
    class WU,WINDY,WC,OWM,TS,BLYNK,INFLUX service;
```

### 9.1. Conversión de unidades por servicio

| Magnitud | Métrico (base) | Wunderground | Windy | Weathercloud | OpenWeatherMap | ThingSpeak | Blynk | InfluxDB |
|----------|----------------|--------------|-------|--------------|----------------|------------|-------|----------|
| Temperatura | °C | °F | °C | °C | K | °C/°F | °C/°F | °C |
| Presión | hPa | inHg | hPa | hPa | hPa | hPa/inHg | hPa | hPa |
| Humedad | % | % | % | % | % | % | % | % |
| Viento | m/s | mph | m/s | km/h | m/s | mph/m/s | m/s | m/s |
| Lluvia | mm | in | mm | mm | mm | in/mm | mm | mm |
| Solar/UV | W/m² / UV Index | W/m² | W/m² | W/m² | W/m² | W/m² | W/m² | W/m² |

## 10. OTA Avanzado (v1.115.0)

```mermaid
sequenceDiagram
    autonumber
    actor USER as Usuario / Dashboard
    participant HTTP as HttpServer :80
    participant GITHUB as GitHub API
    participant OTA as ESP32 OTA
    participant FLASH as Particiones Flash

    Note over USER, FLASH: Flujo OTA Completo

    USER->>HTTP: GET /api/v1/ota/check
    HTTP->>GITHUB: GET /repos/AlessandroKlein/SEMA/releases/latest
    GITHUB-->>HTTP: Release info (tag, assets, sha256)
    HTTP-->>USER: {version, url, sha256, notes}

    USER->>HTTP: GET /api/v1/ota/download?url=...&sha256=...
    Note over HTTP, OTA: Descarga con HTTP Range (reanudación)
    HTTP->>GITHUB: GET asset URL (con Range header)
    GITHUB-->>HTTP: Binary chunks (206 Partial Content)
    HTTP->>OTA: Write to next OTA partition
    OTA->>FLASH: Verify SHA256
    FLASH-->>OTA: OK
    HTTP-->>USER: {ok: true, progress: 100%}

    USER->>HTTP: POST /api/v1/ota (upload manual opcional)
    HTTP->>OTA: Update.begin() + Write + End
    OTA->>FLASH: Mark valid + set boot partition
    FLASH-->>OTA: OK
    HTTP-->>USER: {ok: true}
    USER->>HTTP: POST /api/v1/ota/rollback
    HTTP->>OTA: esp_ota_set_boot_partition(previous)
    FLASH-->>OTA: OK
    HTTP-->>USER: {ok: true, from: "ota_1", to: "factory"}

    Note over USER, FLASH: mTLS para OTA seguro
    USER->>HTTP: POST /api/v1/ota/mtls {client_cert, client_key, ca_cert, verify_server}
    HTTP->>HTTP: Configurar WiFiClientSecure
    HTTP->>GITHUB: Conexión TLS mutua
```

### 10.1. Endpoints OTA v1.115.0

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/api/v1/ota` | POST | Upload firmware (multipart) |
| `/api/v1/ota/rollback` | POST | Rollback a partición anterior |
| `/api/v1/ota/check` | GET | Verificar release en GitHub |
| `/api/v1/ota/download` | GET | Descargar firmware (con Range) |
| `/api/v1/ota/status` | GET | Estado particiones (running/next/state) |
| `/api/v1/ota/mtls` | GET/POST | Configurar mTLS (cert/key/CA/verify) |
| `/api/v1/ota/binary` | GET | Descargar binary compilado (con Range) |

## 11. Partición Factory (Rescate) v1.115.0

```mermaid
flowchart TB
    subgraph FLASH["Flash 4 MB (partitions_4mb.csv)"]
        direction TB
        NVS["NVS (0x9000 = 36 KB)"]
        PHY["PHY Init (0x1000 = 4 KB)"]
        FACTORY["Factory (0x10000 = 1 MB)<br/>Imagen rescate INMUTABLE"]
        OTA_0["OTA_0 (0x110000 = ~1.5 MB)"]
        OTA_1["OTA_1 (0x280000 = ~1.5 MB)"]
        OTADATA["OTA Data (0x3F0000 = 8 KB)"]
        SPIFFS["LittleFS (0x3F2000 = 448 KB)"]
    end

    subgraph FLASH8["Flash 8 MB (partitions_8mb.csv)"]
        direction TB
        FACTORY8["Factory (0x10000 = 1 MB)"]
        OTA_0_8["OTA_0 (~3 MB)"]
        OTA_1_8["OTA_1 (~3 MB)"]
    end

    subgraph FLASH16["Flash 16 MB (partitions_16mb.csv)"]
        direction TB
        FACTORY16["Factory (0x10000 = 1 MB)"]
        OTA_0_16["OTA_0 (~7 MB)"]
        OTA_1_16["OTA_1 (~7 MB)"]
    end

    subgraph FLASH32["Flash 32 MB (partitions_32mb.csv)"]
        direction TB
        FACTORY32["Factory (0x10000 = 1 MB)"]
        OTA_0_32["OTA_0 (~15 MB)"]
        OTA_1_32["OTA_1 (~15 MB)"]
    end

    classDef factory fill:#fff3e0,stroke:#e65100;
    class FACTORY,FACTORY8,FACTORY16,FACTORY32 factory;
```

**Nota**: La partición `factory` de 1 MB contiene una imagen de rescate inmutable (compilada con `SEMA_DEMO=1` o configuración mínima). Permite recuperar el dispositivo si ambas particiones OTA fallan.

## 12. Watchdog Dual (TWDT + RWDT) v1.115.0

```mermaid
flowchart TB
    subgraph TWDT["Task Watchdog Timer (TWDT)"]
        direction TB
        TWDT_INIT["esp_task_wdt_init()\ntimeout configurable (default 10 s)"]
        TWDT_ADD["esp_task_wdt_add(NULL)\nvigila task loop + idle cores"]
        TWDT_FEED["esp_task_wdt_reset()\nllamado en SemaCore::loop()"]
        TWDT_PANIC["trigger_panic = true\nreinicio inmediato si timeout"]
    end

    subgraph RWDT["RTC Watchdog Timer (RWDT)"]
        direction TB
        RWDT_INIT["initRwdt()\nreloj RTC (~32.768 kHz)\nindependiente de CPU"]
        RWDT_CFG["REG_WRITE RTC_CNTL_WDTCONFIG*\nstage 0 = system reset\ncycles = timeout × 32768"]
        RWDT_FEED["REG_WRITE RTC_CNTL_WDTFEED\nalimentar en Watchdog::feed()"]
        RWDT_EN["RTC_CNTL_WDT_EN bit\nprotegido por WKEY"]
    end

    subgraph TYPES["WatchdogType (enum)"]
        TWDT_ONLY["TWDT\nsolo task watchdog"]
        RWDT_ONLY["RWDT\nsolo RTC watchdog"]
        BOTH["BOTH (default)\nambos simultáneos"]
    end

    BOTH --> TWDT_INIT
    BOTH --> RWDT_INIT
    TWDT_ONLY --> TWDT_INIT
    RWDT_ONLY --> RWDT_INIT

    classDef twdt fill:#e8f5e9,stroke:#2e7d32;
    classDef rwdt fill:#fff3e0,stroke:#e65100;
    class TWDT_INIT,TWDT_ADD,TWDT_FEED,TWDT_PANIC twdt;
    class RWDT_INIT,RWDT_CFG,RWDT_FEED,RWDT_EN rwdt;
```

**Diferencias clave**:
- **TWDT**: Vigila la tarea de Arduino loop + tareas idle; usa reloj CPU; configurable 10s default.
- **RWDT**: Vigila a nivel hardware; usa reloj RTC (~32 kHz); sobrevive a fallos de FreeRTOS/CPU; stage 0 = system reset.

## 13. PowerManager Extendido (Deep Sleep + ULP + Wake Sources) v1.115.0

```mermaid
flowchart TB
    subgraph PROFILES["Perfiles Energéticos (EnergyProfile)"]
        PERF["Performance\nCPU max · WiFi/BT ON · No sleep"]
        NORM["Normal\nWiFi/BT OFF en deep sleep\nLight sleep auto 100 ms"]
        LOW["Low Power\nDeep sleep 600 s\nLight sleep 500 ms"]
        ULTRA["Ultra Low Power\nDeep sleep 3600 s\nSolo ULP wake"]
    end

    subgraph WAKE["Wake Sources (WakeupSource enum)"]
        TIMER["Timer RTC\nconfig.sleepDurationSec"]
        GPIO["GPIO EXT0/EXT1\nPin RTC + level"]
        ULP_W["ULP Coprocessor\nPin ULP + programa"]
        TOUCH["Touch Sensor\nGPIO4 (TOUCH_PAD_NUM0)"]
        WIFI_W["WiFi (light sleep)\nModem sleep min"]
        BT_W["Bluetooth (light sleep)\nSolo light sleep"]
        RAIN["Rain Gauge (EXT0)\nPin pluviómetro"]
    end

    subgraph CONTROL["Control WiFi/BT"]
        WIFI_OFF["wifiOff()\nesp_wifi_stop + deinit"]
        WIFI_ON["wifiOn()\nReinit via WiFiManager"]
        BT_OFF["btOff()\nesp_bt_controller_disable"]
        BT_ON["btOn()\nReinit BT stack"]
        PS["wifiPowerSave()\nWIFI_PS_MIN_MODEM / NONE"]
    end

    subgraph ULP["ULP Coprocessor"]
        LOAD["ulpLoadProgram()\nRISC-V (S2/S3/C3) / FSM (ESP32)"]
        START["ulpStart()\n+ esp_sleep_enable_ulp_wakeup"]
        STOP["ulpStop()\nhalt + disable wake"]
        TIMER_U["ulpSetWakeupInterval()\nperiodUs"]
        DATA["ulpGet/SetData()\nRTC_SLOW_MEM"]
    end

    subgraph MEASURE["Medición Energía (Stubs)"]
        VOLT["getBatteryVoltage()\nADC / INA219"]
        CURR["getBatteryCurrent()\nINA219 shunt"]
        POW["getBatteryPower()\nV × I"]
        PCT["getBatteryPercentage()\n3.0V=0% · 4.2V=100%"]
        CHG["isCharging()\nTP4056 STAT pin"]
    end

    PROFILES -->|configura| WAKE
    PROFILES -->|configura| CONTROL
    WAKE -->|habilita| ULP
    ULP -->|usa| MEASURE

    classDef wake fill:#e3f2fd,stroke:#1565c0;
    class TIMER,GPIO,ULP_W,TOUCH,WIFI_W,BT_W,RAIN wake;
```

### 13.1. Flujo Deep Sleep con Wake Sources

```mermaid
sequenceDiagram
    autonumber
    participant APP as Aplicación
    participant PM as PowerManager
    participant ESP as ESP32 Hardware

    APP->>PM: sleep(wakeSources, seconds)
    PM->>PM: prepareSleep(sources, seconds)
    PM->>ESP: esp_sleep_disable_wakeup_source(ALL)
    PM->>ESP: esp_sleep_enable_timer_wakeup(seconds)
    
    alt Timer en sources
        PM->>ESP: enableTimerWakeup(seconds)
    end
    alt GPIO en sources
        PM->>ESP: esp_sleep_enable_ext0/ext1_wakeup()
    end
    alt ULP en sources
        PM->>PM: ulpLoadProgram() + ulpStart()
        PM->>ESP: esp_sleep_enable_ulp_wakeup()
    end
    alt Touch en sources
        PM->>ESP: touch_pad_init + esp_sleep_enable_touchpad_wakeup()
    end
    
    PM->>PM: wifiOff() si config.wifiOffDuringSleep
    PM->>PM: btOff() si config.btOffDuringSleep
    
    PM->>APP: wakeupCallback() si configurado
    PM->>ESP: esp_deep_sleep_start()
    
    Note over ESP, APP: Dispositivo dormido...
    
    ESP->>APP: Wake up (reinicio)
    APP->>PM: restoreAfterWake()
    PM->>PM: wifiOn() / btOn() si estaban off
    PM->>PM: wakeReason() → log razón
```

## 14. PCB Custom W5500 SPI Ethernet - Pin Mapping

```mermaid
flowchart LR
    subgraph ESP32["ESP32 DevKit V1 (WROOM-32, 4 MB)"]
        direction TB
        I2C["I²C Bus<br/>SDA=21 · SCL=22"]
        ONEW["OneWire<br/>DS18B20=27"]
        ADC["ADC<br/>MQ-7 CO=34<br/>S12SD UV=35<br/>Batería=36"]
        UART["UART2<br/>PMS5003 TX=15 · RX=2"]
        PCNT["PCNT/ADC<br/>Wind Speed=36 (PCNT)<br/>Wind Dir=26 (ADC)"]
        EXT0["EXT0 Wake<br/>Rain Gauge=25"]
        SPI_ETH["VSPI (SPI2_HOST)<br/>W5500 Ethernet"]
        SPI_SD["SPI Compartido<br/>microSD"]
        SPI_LORA["SPI Compartido<br/>LoRa SX1262"]
    end

    subgraph W5500["W5500 Ethernet (SPI)"]
        CS["CS=15"]
        SCK["SCK=18"]
        MISO["MISO=19"]
        MOSI["MOSI=23"]
        IRQ["IRQ=4"]
        RST["RST=5"]
    end

    subgraph SD["microSD Card"]
        SD_CS["CS=4"]
    end

    subgraph LORA["LoRa SX1262"]
        LORA_CS["CS=5"]
    end

    I2C -->|Sensors: BME280, SHT40,<br/>BH1750, AHT20| SENSORS
    ONEW -->|Soil Temp| DS18B20
    ADC -->|Gas / UV / Battery| GAS_UV_BATT
    UART -->|PM2.5/PM10| PMS5003
    PCNT -->|Anemómetro / Veleta| WIND
    EXT0 -->|Pluviómetro| RAIN
    SPI_ETH -->|ETH.begin()| W5500
    W5500 -->|CS/SCK/MISO/MOSI/IRQ/RST| ETH_PHY
    SD -->|SPI shared| SD_CS
    LORA -->|SPI shared| LORA_CS
```

### 14.1. Tabla de Pines PCB Custom

| Función | Pin | Tipo | Notas |
|---------|-----|------|-------|
| I²C SDA | 21 | GPIO | BME280, SHT40, BH1750, AHT20 |
| I²C SCL | 22 | GPIO | BME280, SHT40, BH1750, AHT20 |
| OneWire | 27 | GPIO | DS18B20 (suelo) |
| MQ-7 CO | 34 | ADC1_CH6 | Solo entrada |
| S12SD UV | 35 | ADC1_CH7 | Solo entrada |
| Batería | 36 | ADC1_CH0 | Solo entrada + divisor |
| PMS5003 TX | 15 | GPIO | UART2 TX |
| PMS5003 RX | 2 | GPIO | UART2 RX |
| Wind Speed | 36 | PCNT / ADC | Compartido con batería (configurar uno) |
| Wind Dir | 26 | ADC2_CH9 | ADC2 (cuidado con WiFi) |
| Rain Gauge | 25 | PCNT / EXT0 | Wake source |
| W5500 CS | 15 | GPIO | VSPI CS |
| W5500 SCK | 18 | GPIO | VSPI CLK |
| W5500 MISO | 19 | GPIO | VSPI Q |
| W5500 MOSI | 23 | GPIO | VSPI D |
| W5500 IRQ | 4 | GPIO | Interrupt |
| W5500 RST | 5 | GPIO | Reset |
| SD CS | 4 | GPIO | Compartido con W5500 IRQ |
| LoRa CS | 5 | GPIO | Compartido con W5500 RST |

⚠️ **Conflictos conocidos**: Pin 4 (SD CS = W5500 IRQ), Pin 5 (LoRa CS = W5500 RST). En PCB física usar pines separados o multiplexar.

## 15. Sensores Nuevos v1.115.0

### 15.1. Sensor UV Analógico (S12SD / GUVA-S12SD)

```mermaid
flowchart LR
    ADC["ADC Raw (0-4095)<br/>Pin 35 (ADC1_CH7)"]
    SCALE["Escala configurable<br/>default: 3.3/4095 × factor"]
    OFFSET["Offset configurable<br/>default: 0"]
    CALC["W/m² = (raw × scale) + offset"]
    UV_IDX["UV Index = W/m² / 250<br/>(aprox: 250 W/m² = UV 1)"]

    ADC --> SCALE
    SCALE --> CALC
    OFFSET --> CALC
    CALC --> UV_IDX
```

**Configuración vía web**:
- `scale`: Factor de conversión ADC → W/m² (ej. 0.0022 para S12SD)
- `offset`: Corrección cero (ej. -0.1 para ruido base)
- Unidades: `W/m²` y `UV Index` (derivado)

### 15.2. PCNT Multi-Unidad (0-7) con Software Interrupt Fallback

```mermaid
flowchart TB
    subgraph HW["Hardware PCNT (si disponible)"]
        PCNT_HW["PCNT Unit 0-7<br/>GPIO matrix · 16-bit counter\n  Filter · Threshold · H/L limits"]
    end

    subgraph SW["Software Interrupt Fallback (default)"]
        ISR["attachInterruptArg()\nFALLING edge + debounce 1ms"]
        COUNTER["volatile uint32_t pulseCount_\nvolatile uint32_t lastPulseTime_"]
        ATOMIC["noInterrupts() / interrupts()\nlectura + reset atómico"]
    end

    CONFIG["pcntUnit (0-7) configurable\n0 = auto / legacy"]

    CONFIG --> HW
    CONFIG -.->|si HW no disponible| SW
```

**Ventajas del fallback SW**:
- Funciona en **todos los ESP32** (incl. C3/C6 sin PCNT hardware)
- Hasta ~1 kHz confiable (debounce 1 ms)
- Configurable por `pcntUnit` en JSON de sensores

## 16. Feature Flags Granulares v1.115.0

```mermaid
flowchart TB
    ROOT["SEMA_USE_* Flags\n(compile-time, default ON)"]

    ROOT --> SENSORS["Sensores"]
    ROOT --> PUBS["Publicadores"]
    ROOT --> PERIPH["Periféricos"]
    ROOT --> CORE["Core"]

    SENSORS --> USE_BME["SEMA_USE_SENSOR_BME280"]
    SENSORS --> USE_SHT["SEMA_USE_SENSOR_SHT40"]
    SENSORS --> USE_DS18["SEMA_USE_SENSOR_DS18B20"]
    SENSORS --> USE_BH1750["SEMA_USE_SENSOR_BH1750"]
    SENSORS --> USE_AHT["SEMA_USE_SENSOR_AHT20"]
    SENSORS --> USE_UV["SEMA_USE_SENSOR_UV_ANALOG"]
    SENSORS --> USE_PCNT["SEMA_USE_SENSOR_PCNT"]
    SENSORS --> USE_PMS["SEMA_USE_SENSOR_PMS5003"]
    SENSORS --> USE_MQ["SEMA_USE_SENSOR_MQ7"]
    SENSORS --> USE_WIND["SEMA_USE_SENSOR_WIND"]
    SENSORS --> USE_RAIN["SEMA_USE_SENSOR_RAIN"]

    PUBS --> USE_WEBHOOK["SEMA_USE_WEBHOOK"]
    PUBS --> USE_MQTT["SEMA_USE_MQTT"]
    PUBS --> USE_WU["SEMA_USE_WEATHER_WUNDERGROUND"]
    PUBS --> USE_WINDY["SEMA_USE_WEATHER_WINDY"]
    PUBS --> USE_WC["SEMA_USE_WEATHER_WEATHERCLOUD"]
    PUBS --> USE_OWM["SEMA_USE_WEATHER_OPENWEATHERMAP"]
    PUBS --> USE_TS["SEMA_USE_WEATHER_THINGSPEAK"]
    PUBS --> USE_BLYNK["SEMA_USE_WEATHER_BLYNK"]
    PUBS --> USE_INFLUX["SEMA_USE_WEATHER_INFLUXDB"]

    PERIPH --> USE_ETH["SEMA_USE_ETHERNET"]
    PERIPH --> USE_LORA["SEMA_USE_LORA"]
    PERIPH --> USE_MODBUS["SEMA_USE_MODBUS"]
    PERIPH --> USE_CAN["SEMA_USE_CAN"]
    PERIPH --> USE_ZIGBEE["SEMA_USE_ZIGBEE"]
    PERIPH --> USE_MESH["SEMA_USE_MESH_ESPNOW"]
    PERIPH --> USE_SHIFT["SEMA_USE_SHIFT"]
    PERIPH --> USE_MCP["SEMA_USE_MCP23S17"]
    PERIPH --> USE_PCA["SEMA_USE_PCA9685"]
    PERIPH --> USE_PCF["SEMA_USE_PCF8574"]
    PERIPH --> USE_SC16["SEMA_USE_SC16IS752"]
    PERIPH --> USE_SC18["SEMA_USE_SC18IS602B"]
    PERIPH --> USE_TCA["SEMA_USE_TCA9548A"]
    PERIPH --> USE_ADS["SEMA_USE_ADS1115"]
    PERIPH --> USE_MODTCP["SEMA_USE_MODBUS_TCP"]
    PERIPH --> USE_BACNET["SEMA_USE_BACNET"]

    CORE --> USE_WEB["SEMA_USE_WEB"]
    CORE --> USE_OTA["SEMA_USE_OTA"]
    CORE --> USE_MTLS["SEMA_USE_MTLS"]
    CORE --> USE_RANGE["SEMA_USE_RANGE_REQUESTS"]
    CORE --> USE_FACTORY["SEMA_USE_FACTORY_PARTITION"]
    CORE --> USE_POWER["SEMA_USE_POWER_MANAGER"]
    CORE --> USE_WATCHDOG["SEMA_USE_WATCHDOG"]

    classDef flag fill:#f3e5f5,stroke:#7b1fa2;
    class USE_BME,USE_SHT,USE_DS18,USE_BH1750,USE_AHT,USE_UV,USE_PCNT,USE_PMS,USE_MQ,USE_WIND,USE_RAIN,USE_WEBHOOK,USE_MQTT,USE_WU,USE_WINDY,USE_WC,USE_OWM,USE_TS,USE_BLYNK,USE_INFLUX,USE_ETH,USE_LORA,USE_MODBUS,USE_CAN,USE_ZIGBEE,USE_MESH,USE_SHIFT,USE_MCP,USE_PCA,USE_PCF,USE_SC16,USE_SC18,USE_TCA,USE_ADS,USE_MODTCP,USE_BACNET,USE_WEB,USE_OTA,USE_MTLS,USE_RANGE,USE_FACTORY,USE_POWER,USE_WATCHDOG flag;
```

**Uso en `platformio.ini`**:
```ini
build_flags =
    -D SEMA_USE_WEATHER_WUNDERGROUND=1
    -D SEMA_USE_WEATHER_INFLUXDB=0
    -D SEMA_USE_SENSOR_PCNT=1
    -D SEMA_USE_SENSOR_UV_ANALOG=1
    -D SEMA_USE_ETHERNET=1
    -D SEMA_ETH_PHY_W5500=1
```

---

## Ver también

- [Arquitectura](Arquitectura.md) · [Modulos-y-ciclo-de-vida](Modulos-y-ciclo-de-vida.md)
- [Tareas-y-concurrencia](Tareas-y-concurrencia.md) · [Rendimiento-y-memoria](Rendimiento-y-memoria.md)
- [Diagnostico-y-salud](Diagnostico-y-salud.md) · [Almacenamiento-e-historico](Almacenamiento-e-historico.md)
- [MQTT-y-WebSocket](MQTT-y-WebSocket.md) · [API-REST](API-REST.md)
- [Hardware-y-Conexiones](Hardware-y-Conexiones.md) · [Sensores](Sensores.md)
- [OTA-y-Actualizacion](OTA-y-Actualizacion.md) · [Energia-y-consumo](Energia-y-consumo.md)
- [Referencia-configuracion](Referencia-configuracion.md) · [Referencia-API-interna](Referencia-API-interna.md)

- [Arquitectura](Arquitectura.md) · [Modulos-y-ciclo-de-vida](Modulos-y-ciclo-de-vida.md)
- [Tareas-y-concurrencia](Tareas-y-concurrencia.md) · [Rendimiento-y-memoria](Rendimiento-y-memoria.md)
- [Diagnostico-y-salud](Diagnostico-y-salud.md) · [Almacenamiento-e-historico](Almacenamiento-e-historico.md)
- [MQTT-y-WebSocket](MQTT-y-WebSocket.md) · [API-REST](API-REST.md)
