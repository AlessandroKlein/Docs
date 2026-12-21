---
tags:
  - sema
  - api
  - code
---

# Internal API Reference

> **Type:** API | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Internal C++ interfaces of the firmware (`include/core/**`, `include/hw/HwProfile.hpp`).
Signatures were copied verbatim from the headers; when a method is `inline`
in the header, this is noted. Use this reference to extend SEMA with sensors, publishers,
modules, or endpoints without touching the core.

Code conventions: everything lives in `namespace sema`, with `#pragma once`,
`uint32_t` for milliseconds/epoch, Arduino `String` for text, and raw pointers
for drivers (`ownedSensors_`'s `SemaCore` release them with `delete`).

## 1. `SemaCore` — orchestrator

`include/core/SemaCore.hpp` · implementation `src/core/SemaCore.cpp`.
Singleton with a private constructor; only `main.cpp` calls it.

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `instance` | `static SemaCore& instance()` | Single instance (local `static` function) |
| `setup` | `void setup()` | Initializes all services (§4 of [Code Reference](Referencia-de-codigo.md)) |
| `loop` | `void loop()` | Feeds the watchdog, services WiFi/HTTP/Zigbee/Ethernet, aggregates history hourly, and runs the scheduler |
| `applyRules` | `void applyRules()` | Clears and reloads `rules_`; if `config.rules` is empty, creates the default `high_temp` rule (`EXT`/`temperature` > 40.0) |
| `applyCalibrations` | `void applyCalibrations()` | Clears and reloads calibrations; defaults to `-40…85 °C` for `EXT:temperature` and `INT:temperature` |
| `applyGpio` | `void applyGpio()` | `gpio_.apply(config.get().gpio)` |
| `applyPublishers` | `void applyPublishers()` | Reconfigures webhook and MQTT from `publishers` |
| `applySensors` | `void applySensors()` | Deletes and recreates the catalog (fixed or config-driven) and calls `beginAll()` |
| `applyShift` | `void applyShift()` | `shift_.apply(...)` only under `#if SEMA_USE_SHIFT` |
| `applyModbus` | `void applyModbus()` | Only under `#if SEMA_USE_MODBUS` |
| `applyCan` | `void applyCan()` | Only under `#if SEMA_USE_CAN` |
| `applyLora` | `void applyLora()` | Only under `#if SEMA_USE_LORA` |
| `applyZigbee` | `void applyZigbee()` | Only under `#if SEMA_USE_ZIGBEE` |
| `applyEthernet` | `void applyEthernet()` | Only under `#if SEMA_USE_ETHERNET` |

Accessors (all `inline` in the header):

| Accessor | Actual signature | Returns |
|---------|-----------|----------|
| `modules` | `ModuleRegistry& modules()` | Module registry |
| `events` | `EventBus& events()` | Event bus |
| `config` | `ConfigManager& config()` | Configuration |
| `capabilities` | `CapabilityManager& capabilities()` | `CapabilityManager::instance()` |
| `scheduler` | `Scheduler& scheduler()` | Scheduler |
| `wifi` | `WiFiManager& wifi()` | WiFi manager |
| `power` | `PowerManager& power()` | `PowerManager::instance()` |
| `watchdog` | `Watchdog& watchdog()` | TWDT |
| `health` | `HealthMonitor& health()` | Health |
| `sensors` | `SensorManager& sensors()` | Sensors |
| `history` | `HistoryStore& history()` | History |
| `publishers` | `PublisherManager& publishers()` | Publishers |
| `rules` | `RuleEngine& rules()` | Rules |
| `derived` | `DerivedCalculator& derived()` | Derived values/units |
| `eventLog` | `EventLog& eventLog()` | Event log |
| `gpio` | `GpioManager& gpio()` | GPIO |
| `shift` | `ShiftRegisterManager& shift()` | Shift registers |
| `restartCount` | `uint32_t restartCount() const` | `boots` counter persisted in NVS |
| `modbus` | `ModbusManager& modbus()` | Under `#if SEMA_USE_MODBUS` |
| `can` | `CanManager& can()` | Under `#if SEMA_USE_CAN` |
| `lora` | `LoraManager& lora()` | Under `#if SEMA_USE_LORA` |
| `zigbee` | `ZigbeeManager& zigbee()` | Under `#if SEMA_USE_ZIGBEE` |
| `ethernet` | `EthernetManager& ethernet()` | Under `#if SEMA_USE_ETHERNET` |
| `detectedDevices` | `const std::vector<DetectedDevice>& detectedDevices() const` | Result of the boot-time I²C scan |

## 2. Lifecycle, registration, and runtime

### 2.1 `Module` (abstract) — `include/core/Module.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `id` | `virtual const char* id() const = 0` | Stable identifier (required) |
| `version` | `virtual const char* version() const = 0` | Module version (required) |
| `install` | `virtual bool install()` | Default: `true` |
| `configure` | `virtual bool configure()` | Default: `true` |
| `enable` | `virtual bool enable()` | Default: sets `state_ = ModuleState::Enabled` and returns `true` |
| `start` | `virtual void start()` | Default: `state_ = ModuleState::Running` |
| `loop` | `virtual void loop()` | Default: empty |
| `stop` | `virtual void stop()` | Default: `state_ = ModuleState::Enabled` |
| `disable` | `virtual bool disable()` | Default: `state_ = ModuleState::Disabled` and `true` |
| `state` | `ModuleState state() const` | Current state (protected field `state_`, default `Available`) |

⚠️ **There is no class derived from `Module` in the repo**: the registry always
remains empty (see §7 of [Code Reference](Referencia-de-codigo.md)).

### 2.2 `ModuleRegistry` — `include/core/ModuleRegistry.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `registerModule` | `bool registerModule(Module& module)` | Rejects (`false`) if the `id()` already exists |
| `find` | `Module* find(const char* id) const` | Lookup by `strcmp`; `nullptr` if absent |
| `enableAll` | `void enableAll()` | For each module in `Available`: `install` → `configure` → `enable` → `start` |
| `loopAll` | `void loopAll()` | Calls `loop()` only in `Enabled` or `Running` |
| `count` | `size_t count() const` | Number registered |

### 2.3 `CapabilityManager` (singleton) — `include/core/CapabilityManager.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `instance` | `static CapabilityManager& instance()` | Single instance |
| `set` | `void set(Capability c, bool available)` | Turns the `1u << uint8_t(c)` bit of `mask_` on/off |
| `has` | `bool has(Capability c) const` | Queries the bit |

### 2.4 `Task` — `include/core/runtime/Task.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| ctor | `Task(TaskFunction fn, const char* name, uint32_t stackBytes, uint32_t priority, void* arg = nullptr)` | `TaskFunction` = `void (*)(void*)` |
| dtor | `~Task()` | Calls `stop()` |
| copy | `Task(const Task&) = delete` / `Task& operator=(const Task&) = delete` | Non-copyable |
| `start` | `bool start()` | `xTaskCreate` (AUTO/`tskNO_AFFINITY` affinity); `false` if already started |
| `stop` | `void stop()` | `vTaskDelete` and clears the handle |
| `running` | `bool running() const` | `handle_ != nullptr` |

### 2.5 `Scheduler` — `include/core/Scheduler.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `add` | `void add(const char* name, uint32_t intervalMs, std::function<void()> fn)` | Registers a periodic task |
| `run` | `void run()` | Runs due tasks according to `millis()`; called from `SemaCore::loop()` |
| `count` | `size_t count() const` | Number of tasks |

`Scheduler::Task` (nested struct) exposes `const char* name`, `uint32_t intervalMs`,
`uint32_t lastRun`, `std::function<void()> fn`.

Tasks actually registered in `SemaCore::setup()`: `core.heartbeat` (5 000 ms) and
`sensors.read` (10 000 ms).

### 2.6 `Watchdog` — `include/core/Watchdog.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `begin` | `bool begin(uint32_t timeoutSeconds = 10)` | `esp_task_wdt_init(timeoutSeconds, true)` + `esp_task_wdt_add(NULL)`; accepts `ESP_ERR_INVALID_STATE` if the Arduino core already initialized it |
| `feed` | `void feed()` | `esp_task_wdt_reset()` if started |

### 2.7 `HealthMonitor` — `include/core/HealthMonitor.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `kMaxTasks` | `static constexpr size_t kMaxTasks = 10` | Maximum monitored tasks |
| `begin` | `void begin()` | Sets `startMs_` and `lastTickMs_` |
| `tick` | `void tick()` | Marks the heartbeat |
| `setSensorStats` | `void setSensorStats(size_t online, size_t total)` | Supplies per-sensor status |
| `registerTask` | `void registerTask(const char* name, uint32_t timeoutMs)` | Registers a task; **ignores** it if there are already 10 |
| `taskHeartbeat` | `void taskHeartbeat(const char* name)` | Refreshes that task's `lastMs` |
| `taskHealthy` | `bool taskHealthy(const char* name) const` | `(millis() - lastMs) < timeoutMs`; **`true` if the task is not registered** |
| `allTasksHealthy` | `bool allTasksHealthy() const` | `false` if any task has timed out |
| `taskCount` | `size_t taskCount() const` | Number registered |
| `taskName` | `const char* taskName(size_t i) const` | Name or `nullptr` if `i` is out of range |
| `status` | `const char* status() const` | `"ERROR"` (sensors exist and none respond) → `"DEGRADED"` (one is down, heartbeat > 30 s, or task timed out) → `"HEALTHY"` |
| `uptimeSeconds` | `uint32_t uptimeSeconds() const` | `(millis() - startMs_) / 1000` |

## 3. `EventBus` and enum helpers

`include/core/EventBus.hpp` · `src/core/EventBus.cpp`.

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `Handler` | `using Handler = std::function<void(const Event&)>` | Callback type |
| `publish` | `void publish(const Event& event)` | **Synchronous**: invokes inline the handlers whose `type` matches |
| `subscribe` | `void subscribe(EventType type, Handler handler)` | Adds a subscription (duplicates are allowed) |

Free `inline` functions (same header):

| Function | Actual signature | Description |
|---------|-----------|-------------|
| `severityName` | `inline const char* severityName(Severity s)` | `"DEBUG"`, `"INFO"`, `"NOTICE"`, `"WARNING"`, `"ERROR"`, `"CRITICAL"`, `"UNKNOWN"` |
| `eventTypeName` | `inline const char* eventTypeName(EventType t)` | Lowercase: `"sensor"`, `"rain"`, `"lightning"`, `"battery"`, `"network"`, `"alarm"`, `"system"`, `"wake"`, `"sleep"` |
| `parseEventType` | `inline EventType parseEventType(const char* name)` | Inverse; `nullptr` or unknown → `EventType::System` |
| `parseSeverity` | `inline Severity parseSeverity(const char* name)` | Inverse (expects uppercase); unknown → `Severity::Info` |

## 4. Configuration — `ConfigManager`

`include/core/ConfigManager.hpp` · `src/core/ConfigManager.cpp`.

| Method | Actual signature | Description |
|--------|-----------|-------------|
| ctor | `explicit ConfigManager(KeyValueStore& store)` | Receives the key-value backend |
| `load` | `bool load()` | Reads `/config.json` (LittleFS), falling back to the NVS `config` key; if deserialization or validation fails, applies defaults (schema=1, `SEMA-001`, `Estación Norte`, STA, `sema-001`, mDNS, Buenos Aires, INFO, littlefs, 30 days) |
| `save` | `bool save()` | Serializes and writes `/config.json` to LittleFS |
| `apply` | `bool apply(const Config& next)` | Validates → saves a backup → persists; on failure, rolls back and returns `false` |
| `get` | `const Config& get() const` | Current configuration |
| `valid` | `bool valid() const` | Validity flag |
| `toJson` | `bool toJson(String& out) const` | `inline` alias for `serialize` |
| `applyJson` | `bool applyJson(const String& json)` | `parseInto` on a temporary `Config` + `apply` |
| `validate` | `bool validate(const Config& c) const` (private) | See §4.1 |
| `serialize` | `bool serialize(String& out) const` (private) | `DynamicJsonDocument(16384)` with all keys |
| `parseInto` | `bool parseInto(const String& in, Config& c)` (private) | Deserializes with per-field defaults and then calls `applyHwProfile(c)` |
| `deserialize` | `bool deserialize(const String& in)` (private) | `parseInto(in, config_)` |

### 4.1 Actual validation rules

| # | Condition | Must satisfy |
|--:|-----------|--------------|
| 1 | `c.schemaVersion` | `== 1` (any other value invalidates the **entire** configuration) |
| 2 | `c.station.id.length()` | `> 0` |
| 3 | `c.network.mode` | `"STA"` or `"AP"` |
| 4 | `c.storage.backend` | `"littlefs"`, `"flash"` or `"sd"` |

## 5. Sensors

### 5.1 `Sensor` (abstract) — `include/core/sensors/Sensor.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `id` | `virtual const char* id() const = 0` | Base logical ID (e.g. `"EXT"`) |
| `model` | `virtual const char* model() const = 0` | Physical model (e.g. `"BME280"`) |
| `interface` | `virtual const char* interface() const = 0` | `"I2C"`, `"1-Wire"`, `"ADC"`, `"GPIO"`, `"UART"` |
| `begin` | `virtual bool begin() = 0` | Initializes and detects hardware |
| `measure` | `virtual uint8_t measure(Measurement out[], uint8_t max) = 0` | Fills up to `max` measurements and returns how many it wrote |
| dtor | `virtual ~Sensor() = default` | Polymorphic destruction |

### 5.2 `SensorManager` — `include/core/sensors/SensorManager.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `registerSensor` | `void registerSensor(Sensor* sensor)` | Adds the pointer (does not take ownership) |
| `clear` | `void clear()` | `sensors_.clear()` (does not free memory) |
| `beginAll` | `void beginAll()` | Calls `begin()` on all sensors |
| `readAll` | `void readAll()` | Clears measurements; for each healthy sensor, requests its measurements, applies calibration by `sensorId:channelId`, and then invokes the domain's `computeDerived` hook |
| `setCalibration` | `void setCalibration(const String& key, const Calibration& c)` | Key `"sensorId:channelId"` |
| `clearCalibrations` | `void clearCalibrations()` | Empties the map |
| `count` | `size_t count() const` | Registered sensors |
| `onlineCount` | `size_t onlineCount() const` | Those returning `healthy() == true` |
| `describe` | `void describe(std::vector<SensorInfo>& out) const` | `out.clear()` + one `SensorInfo` per sensor |
| `measurements` | `const std::vector<Measurement>& measurements() const` | Latest batch read |

### 5.3 `SensorFactory` — `include/core/sensors/SensorFactory.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `create` | `static Sensor* create(const SensorSpec& spec)` | `new` for the driver according to `spec.model`; `nullptr` if the model does not exist (the caller must free it) |

### 5.4 `I2cScanner` — `include/core/sensors/I2cScanner.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `scan` | `static size_t scan(std::vector<DetectedDevice>& out)` | Scans 1..126 with `Wire.beginTransmission`; `out.clear()` at the start |
| `modelForAddress` | `static String modelForAddress(uint8_t address)` | `""` if unknown |

Mapped addresses (verified in `I2cScanner.cpp`): `0x23` BH1750 · `0x38`/`0x39`
AHT20 · `0x40` SHT31/HTU21D · `0x44`/`0x45` SHT40/SHT3x · `0x5C` AM2320 · `0x61`
SCD30 · `0x62` SCD40/SCD41 · `0x68` MPU6050/DS3231 · `0x76`/`0x77` BME280/BMP280.

### 5.5 Concrete drivers

All implement the same interface from §5.1. The table shows the actual constructor,
what `model()`/`interface()` return, and the quantities emitted by each `measure()`.

| Class | Constructor | `model()` / `interface()` | Emitted quantities (`channelId` / `measurement` / `unit`) |
|-------|-------------|---------------------------|-----------------------------------------------------------|
| `AdcSensor` | `AdcSensor(const char* id, uint8_t pin, const char* channel, const char* unit, float scale, float offset)` | `"ESP32-ADC"` / `"ADC"` | `<channel>` / `<channel>` / `<unit>` (value = reading × `scale` + `offset`) |
| `Ads1115Sensor` | `Ads1115Sensor(const char* id, uint8_t sda, uint8_t scl, uint8_t channel, const char* name, const char* unit, float scale, float offset)` | `"ADS1115"` / `"I2C"` | `<name>` / `<name>` / `<unit>` (`channel` is 0..3) |
| `Aht20Sensor` | `Aht20Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"AHT20"` / `"I2C"` | `temperature`/`degC`, `humidity`/`percent` |
| `As3935Sensor` | `As3935Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"AS3935"` / `"I2C"` | `distance` / `lightning_distance` / `km` |
| `Bh1750Sensor` | `Bh1750Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"BH1750"` / `"I2C"` | `light` / `light` / `lux` |
| `Bme280Sensor` | `Bme280Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"BME280"` / `"I2C"` | `temperature`/`degC`, `humidity`/`percent`, `pressure`/`hPa` |
| `Bmp280Sensor` | `Bmp280Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"BMP280"` / `"I2C"` | `temperature`/`degC`, `pressure`/`hPa` |
| `CoSensor` | `CoSensor(const char* id, uint8_t pin, float scale, float offset)` | `"CO"` / `"ADC"` | `co` / `co` / `ppm` |
| `Ds18b20Sensor` | `Ds18b20Sensor(const char* id, uint8_t pin, const char* rom)` | `"DS18B20"` / `"1-Wire"` | `temperature`/`degC` (one per device; with empty `rom`, scans the bus) |
| `PcntSensor` | `PcntSensor(const char* id, uint8_t pin, const char* channel, const char* unit, float scale)` | `"PCNT"` / `"GPIO"` | `<channel>` / `<channel>` / `<unit>` (pulses × `scale`) |
| `Pms5003Sensor` | `Pms5003Sensor(const char* id, uint8_t rxPin, uint8_t txPin)` | `"PMS5003"` / `"UART"` | `pm1`/`pm1`, `pm25`/`pm25`, `pm10`/`pm10`, all `ug/m3` |
| `Scd30Sensor` | `Scd30Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"SCD30"` / `"I2C"` | `co2`/`ppm`, `temperature`/`degC`, `humidity`/`percent` |
| `Sgp30Sensor` | `Sgp30Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"SGP30"` / `"I2C"` | `eco2`/`ppm`, `tvoc`/`ppb` |
| `Sht31Sensor` | `Sht31Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"SHT31"` / `"I2C"` | `temperature`/`degC`, `humidity`/`percent` |
| `Sht40Sensor` | `Sht40Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"SHT40"` / `"I2C"` | `temperature`/`degC`, `humidity`/`percent` |
| `SolarSensor` | `SolarSensor(const char* id, uint8_t pin, float scale, float offset)` | `"SOLAR"` / `"ADC"` | `solar_radiation` / `solar_radiation` / `W/m2` |
| `Veml6075Sensor` | `Veml6075Sensor(const char* id, uint8_t sda, uint8_t scl)` | `"VEML6075"` / `"I2C"` | `uva`/`W/m2`, `uvb`/`W/m2`, `uvi`/`index` |

`Ds18b20Sensor` is the only driver with its own destructor
(`~Ds18b20Sensor() override`), because it frees `OneWire` and `DallasTemperature`.

## 6. Derived values and calibration

### 6.1 `DerivedCalculator` — `include/core/derived/DerivedCalculator.hpp`

Invoked from `SemaGlue` through `base::CoreHooks::computeDerived`; configures the domain
with `derivedConfigure` and returns raw plus derived values for history, rules, and publishing.

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `configure` | `void configure(const SystemConfig& sys)` (inline) | Copies the system configuration (altitude, wind vane, resistances) |
| `compute` | `void compute(const std::vector<Measurement>& raw, std::vector<Measurement>& out, const String& units)` | Emits what can be calculated from valid inputs: `dew_point`, `heat_index`, `vpd` (kPa), `wind_chill`, `qnh` (hPa), `barometric_altitude` (m), `aqi` (index), `rain_rate` (mm/h), `rain_accumulated`, and `wind_direction` if `windDirectionPin != 0` (reads the ADC) |
| `convertUnit` | `static float convertUnit(float value, const String& measurement, const String& unit, bool imperial, String& outUnit)` | To imperial: `degF`, `inHg` (÷33.8639), `mph` (×2.23694), `in` (÷25.4), `in/h`, `ft` (×3.28084). With `imperial=false`, returns the value and `outUnit = unit` |
| `windVaneRawAngle` | `static float windVaneRawAngle(uint16_t adc, const SystemConfig& sys)` | Nearest-neighbor over 16 positions: 8 direct resistances + 8 in parallel, angles every 22.5° |
| `windDirection` | `static float windDirection(uint16_t adc, const SystemConfig& sys)` | Raw angle − `windNorthOffset`, normalized to [0, 360) |

AQI table used by `aqiFromPm25()` (private): 0–12→0–50 · 12.1–35.4→51–100 ·
35.5–55.4→101–150 · 55.5–150.4→151–200 · 150.5–250.4→201–300 · 250.5–350.4→301–400 ·
350.5–500.4→401–500; above that, 500.

### 6.2 Calibration — `include/core/Calibration.hpp`

| Element | Actual signature | Description |
|----------|-----------|-------------|
| `Calibration` | struct: `float offset = 0.0f`, `float gain = 1.0f`, `float min = 0.0f`, `float max = 0.0f`, `bool hasRange = false`, `bool enabled = false` | Per-channel parameters |
| `applyCalibration` | `void applyCalibration(Measurement& m, const Calibration& c)` | If `enabled`: `value = value*gain + offset`; if `hasRange` and the result is outside `[min,max]`, marks `Quality::OutOfRange` |

## 7. Alarms — `RuleEngine`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| ctor | `explicit RuleEngine(EventBus& bus)` | Needs the bus to publish |
| `addRule` | `void addRule(const Rule& rule)` | Adds to the vector (does not deduplicate) |
| `clear` | `void clear()` | `rules_.clear()` |
| `evaluate` | `void evaluate(const std::vector<Measurement>& measurements)` | For each matching rule × measurement, publishes an `Event` `Alarm` with `Warning` severity, `source = m.sensorId`, `correlationId = r.id`, and `value = (int32_t)(m.value * 100.0f)` |

`matches()` (private): if `rule.sensorId` is not empty it must match; `m.channelId`
must equal `rule.channelId`; then applies `Gt`/`Lt`/`Ge`/`Le`. There is **no**
hysteresis, minimum duration, or actions: every matching evaluation emits
the event again.

`parseRuleOp(const char* name)` (inline in `alarms/Rule.hpp`): `"lt"`, `"ge"`,
`"le"`; any other value (including `"gt"`) → `RuleOp::Gt`.

## 8. Storage

### 8.1 `KeyValueStore` (abstract) — `include/core/storage/Storage.hpp`

| Method | Actual signature |
|--------|-----------|
| `begin` | `virtual bool begin(const char* name) = 0` |
| `getString` | `virtual bool getString(const char* key, String& out) = 0` |
| `putString` | `virtual bool putString(const char* key, const char* value) = 0` |
| `getUInt` | `virtual bool getUInt(const char* key, uint32_t& out) = 0` |
| `putUInt` | `virtual bool putUInt(const char* key, uint32_t value) = 0` |
| `clear` | `virtual bool clear() = 0` |

### 8.2 `NvsStore` — `include/core/storage/NvsStore.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| ctor / dtor | `NvsStore()` · `~NvsStore() override` | Creates/frees the internal `Preferences` |
| `begin` | `bool begin(const char* name) override` | `prefs_->begin(name, false)` (read-write only, without erasing) |
| `getString` / `getUInt` | `bool getString(const char* key, String& out) override` · `bool getUInt(const char* key, uint32_t& out) override` | Return `false` if the key does not exist (`isKey`) |
| `putString` / `putUInt` | `bool putString(const char* key, const char* value) override` · `bool putUInt(const char* key, uint32_t value) override` | `true` if it wrote > 0 bytes |
| `clear` | `bool clear() override` | Erases the namespace |

### 8.3 `HistoryStore` — `include/core/storage/HistoryStore.hpp`

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `begin` | `bool begin(const char* path = "/history.jsonl")` | Sets `path_` and `aggPath_ = path + ".agg"`; `count_ = 0`; does **not** mount anything |
| `enableSd` | `bool enableSd(uint8_t csPin)` | `SD.begin(csPin)`; if mounted, selects SD and counts existing lines. Without SD, only the SD backend stops writing; LittleFS/Flash remain available |
| `sdEnabled` | `bool sdEnabled() const` | Mount status |
| `append` | `bool append(const Measurement& m)` | `false` if the selected backend is unavailable (SD absent) or writing fails; rotates upon reaching `maxEntries_`; writes JSONL with `ts`, `sensor`, `channel`, `measurement`, `value`, `unit`, `quality`, `seq` |
| `readRecent` | `bool readRecent(std::deque<Measurement>& out, size_t maxCount)` | Reads the entire file and retains the last `maxCount` |
| `aggregate` | `bool aggregate(uint32_t bucketSeconds, uint32_t cutoffEpoch)` | Entries before `cutoffEpoch` are averaged per bucket (key `sensorId｜measurement｜bucket`) and appended to `.agg`; raw data is rewritten with only recent entries |
| `readAggregated` | `bool readAggregated(std::deque<Measurement>& out, size_t maxCount)` | Reads the `.agg` file |
| `count` | `size_t count() const` | Counted entries |
| `maxEntries` | `uint32_t maxEntries() const` | Current limit (default **10 000**) |
| `setMaxEntries` | `void setMaxEntries(uint32_t max)` (inline) | Changes the limit |
| `setRetentionSeconds` | `void setRetentionSeconds(uint32_t s)` (inline) | `0` = no retention |
| `prune` | `bool prune(uint32_t nowEpoch)` | Discards entries older than `nowEpoch - retentionSeconds_`; does nothing without SD or with retention 0 |
| `rotate` | `bool rotate()` (private) | Retains the **most recent half** by rewriting the file |

In `SemaCore::setup()`, retention is set to `storage.retentionDays * 86400`, and
`SemaCore::loop()` calls `aggregate(3600, now - retentionDays*86400)` every hour.
**`prune()` is not invoked by the core** (`aggregate()` performs the effective pruning), and
neither is `setMaxEntries()`: the limit remains at the default 10 000.
`readAggregated()` is used, from `GET /api/v1/history` (`HttpServer.cpp:2329`).

## 9. Persistent events — `EventLog`

`include/core/events/EventLog.hpp`.

| Method | Actual signature | Description |
|--------|-----------|-------------|
| ctor | `explicit EventLog(EventBus& bus, size_t maxEntries = 100)` | Subscribes to **all** `EventType` values by iterating `0..Sleep` (with a `TODO` to use a `Count` sentinel) |
| `begin` | `void begin(const char* path = "/events.jsonl")` | `LittleFS.begin(true)`, reads the existing file, and loads up to `maxEntries_` events |
| `events` | `const std::deque<Event>& events() const` | RAM buffer |
| `onEvent` | `void onEvent(const Event& e)` (private) | Enqueues (discards the oldest when over the limit), serializes to JSON with keys `ts`, `type`, `source`, `rule`, `severity`, `value`, and appends to the file |
| `rotate` | `bool rotate()` (private) | When `fileCount_ >= maxEntries_ * 2`, retains the last `maxEntries_` lines |
| `parseEvent` | `bool parseEvent(const String& line, Event& e)` (private) | Inverse of serialization |

Note: `EventLog` stores `timestampMs` (millis) in the `ts` key, while
`HistoryStore` stores epoch in its own `ts`.

## 10. Publishers

| Class | Method | Actual signature | Description |
|-------|--------|-----------|-------------|
| `Publisher` | `id` | `virtual const char* id() const = 0` | Identifier |
| `Publisher` | `enabled` | `virtual bool enabled() const = 0` | `false` → not published |
| `Publisher` | `publish` | `virtual bool publish(const Measurement& m) = 0` | Publishes a measurement |
| `PublisherManager` | `registerPublisher` | `void registerPublisher(Publisher* publisher)` | Registration (does not take ownership) |
| `PublisherManager` | `publishAll` | `void publishAll(const Measurement& m)` | Iterates and publishes only those `enabled()` |
| `PublisherManager` | `count` | `size_t count() const` | Number registered |
| `MqttPublisher` | ctor | `MqttPublisher(const char* id, const char* host, uint16_t port, const char* topic)` | — |
| `MqttPublisher` | `configure` | `void configure(const char* host, uint16_t port, const char* topic, const char* user, const char* pass)` | Hot reconfiguration |
| `MqttPublisher` | `enabled` | `bool enabled() const override` | `host_.length() > 0` |
| `MqttPublisher` | `publish` | `bool publish(const Measurement& m) override` | Connects if needed (with username/password if present) and publishes the canonical JSON to `topic_` |
| `HttpPublisher` | ctor | `HttpPublisher(const char* id, const char* url)` | — |
| `HttpPublisher` | `setUrl` | `void setUrl(const char* url)` (inline) | Changes the webhook |
| `HttpPublisher` | `enabled` | `bool enabled() const override` | `url_.length() > 0` |
| `HttpPublisher` | `publish` | `bool publish(const Measurement& m) override` | `POST` with `Content-Type: application/json` and **2 000 ms timeout**; `true` if `0 < código < 400` |

Published JSON keys (identical in MQTT and HTTP, `DynamicJsonDocument(256)`):
`station_id`, `sensor_id`, `channel_id`, `measurement`, `value`, `unit`, `quality`,
`sequence`, `timestamp`.

## 11. Network and buses

| Class | Method | Actual signature | Description |
|-------|--------|-----------|-------------|
| `WiFiManager` | `begin` | `void begin(const String& mode, const String& ssid, const String& password, const String& hostname, const String& ip, const String& gateway, const String& subnet, const String& dns, bool mdns)` | `"STA"` with non-empty SSID → `WiFi.begin` (static IP if `ip`, `gateway`, `subnet`, and `dns` parse); otherwise starts an AP with the `hostname` |
| `WiFiManager` | `loop` | `void loop()` | Reconnection with exponential backoff 2 s → … → 60 s; resets it after reconnecting |
| `WiFiManager` | `connected` | `bool connected() const` | Always `true` in AP mode |
| `WiFiManager` | `localIP` | `String localIP() const` | `localIP()` in STA, `softAPIP()` in AP |
| `WiFiManager` | `rssi` | `int32_t rssi() const` | `0` in AP |
| `WiFiManager` | `isAp` | `bool isAp() const` (inline) | `!staMode_` |
| `WiFiManager` | `mdnsStarted` | `bool mdnsStarted() const` (inline) | mDNS started (sanitized name: only alphanumeric characters and hyphens) |
| `EthernetManager` | `apply` | `void apply(const EthernetConfig& cfg)` | LAN8720A RMII (`SEMA_NATIVE_ETH`) or W5500 over SPI + `esp_eth`; sets `ready_` |
| `EthernetManager` | `loop` | `void loop()` | **Intentionally empty**: lwIP manages DHCP |
| `EthernetManager` | `connected` | `bool connected() const` | Native: `ETH.linkUp()`; W5500: IP ≠ 0 |
| `EthernetManager` | `localIP` | `String localIP() const` | Current IP or empty `String()` |
| `EthernetManager` | `enabled` / `config` | `bool enabled() const` (inline) · `const EthernetConfig& config() const` (inline) | Configuration state |
| `ModbusManager` | `apply` | `void apply(const ModbusConfig& cfg)` | `Serial2.begin(baud, SERIAL_8N1, rx, tx)` + `ModbusMaster::begin(slaveId, Serial2)`; DE/RE with `preTransmission`/`postTransmission` |
| `ModbusManager` | `read` | `uint8_t read()` | `readHoldingRegisters(registerAddr, registerCount)`; fills `values_` only on `ku8MBSuccess` (0x00). `0xFF` if not ready |
| `ModbusManager` | `ready` / `config` / `values` | `bool ready() const` · `const ModbusConfig& config() const` · `const std::vector<uint16_t>& values() const` | State, configuration, and latest registers |
| `CanManager` | `apply` | `void apply(const CanConfig& cfg)` | `TWAI_MODE_NORMAL` + timing by speed (`125000`/`250000`/`500000`/`1000000`; default 500 k) and accept-all filter |
| `CanManager` | `send` | `bool send(uint32_t id, const uint8_t* data, uint8_t dlc, bool extd)` | `false` if not ready or `dlc > 8`; waits up to 1 000 ms |
| `CanManager` | `receive` | `bool receive(uint32_t& id, uint8_t* data, uint8_t& dlc, bool& extd)` | Non-blocking (timeout 0) |
| `CanManager` | `ready` / `config` | `bool ready() const` (inline) · `const CanConfig& config() const` (inline) | State and configuration |
| `LoraManager` | `apply` | `void apply(const LoraConfig& cfg)` | Recreates `Module`+`SX1262` (RadioLib), `begin(freq, bw, sf, cr, SYNC_WORD_PRIVATE, txPower)`, and remains in `startReceive()` |
| `LoraManager` | `send` | `bool send(const uint8_t* data, uint8_t len)` | `transmit()` and returns to receive mode |
| `LoraManager` | `receive` | `uint8_t receive(uint8_t* data, uint8_t maxLen)` | Bytes read, `0` if none |
| `LoraManager` | `ready` / `config` | `bool ready() const` (inline) · `const LoraConfig& config() const` (inline) | State and configuration |
| `ZigbeeManager` | `apply` | `void apply(const ZigbeeConfig& cfg)` | `Serial1.begin(baud, SERIAL_8N1, rx, tx)` and sends `SYS_RESET` (`0x4100`) |
| `ZigbeeManager` | `loop` | `void loop()` | Incremental parsing of ZNP frames: `SOF(0xFE) LEN CMD0 CMD1 payload FCS` |
| `ZigbeeManager` | `send` | `bool send(uint16_t destination, const uint8_t* data, uint8_t len)` | `AF_DATA_REQUEST` (`0x2401`); rejects `len == 0` or `len > 110` |
| `ZigbeeManager` | `available` / `lastSrc` | `bool available() const` (inline) · `uint16_t lastSrc() const` (inline) | Is a message pending? / source address |
| `ZigbeeManager` | `takeMessage` | `void takeMessage(uint8_t* out, uint8_t maxLen, uint8_t& len)` | Copies and clears the message flag (128 B internal buffer) |

## 12. GPIO and expanders

| Class | Method | Actual signature | Description |
|-------|--------|-----------|-------------|
| `GpioManager` | `apply` | `void apply(const std::vector<GpioSpec>& specs)` | Resets the MCP23017; if any spec has `expanderAddr != 0`, calls `mcp_.begin_I2C(addr)` with the **first** one found. `"output"`/`"input"`/`"input_pullup"`/`"input_pulldown"` → `OUTPUT`/`INPUT`/`INPUT_PULLUP`/`INPUT_PULLDOWN`; in `"output"`, applies `initial` |
| `GpioManager` | `read` | `int read(uint8_t pin) const` | Through MCP23017 if the spec specifies it and it is ready; otherwise, `digitalRead` |
| `GpioManager` | `write` | `void write(uint8_t pin, int value)` | Likewise with `digitalWrite`/`mcp_.digitalWrite` |
| `GpioManager` | `specs` | `const std::vector<GpioSpec>& specs() const` (inline) | Applied specs |
| `ShiftRegisterManager` | `apply` | `void apply(const std::vector<ShiftRegisterConfig>& cfg)` | Configures `SEMA_SPI_MOSI` (OUTPUT, or INPUT for 74HC165), `SEMA_SPI_SCK`, and each `latchPin`; ignores `latchPin == 0` |
| `ShiftRegisterManager` | `writeByte` | `void writeByte(uint8_t value)` | `shiftOut(MSBFIRST)` to **all** 74HC595s (latch LOW → shift → HIGH) |
| `ShiftRegisterManager` | `readByte` | `uint8_t readByte()` | `shiftIn(MSBFIRST)` from the **first** 74HC165 (5 µs load pulse); `0` if absent |
| `ShiftRegisterManager` | `configured` / `hasOutput` / `hasInput` | `bool configured() const` (inline) · `bool hasOutput() const` · `bool hasInput() const` | Configuration state |

## 13. Power — `PowerManager` (singleton)

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `instance` | `static PowerManager& instance()` | Single instance |
| `profile` | `EnergyProfile profile() const` (inline) | Current profile (default `Normal`) |
| `setProfile` | `void setProfile(EnergyProfile p)` (inline) | **Only changes the variable**: no driver consumes the profile yet |
| `sleep` | `void sleep(uint64_t seconds)` | `esp_sleep_enable_timer_wakeup(seconds * 1000000ULL)` + `esp_deep_sleep_start()` (the parameter is **seconds**) |
| `enableRainWakeup` | `void enableRainWakeup(uint8_t pin)` | `esp_sleep_enable_ext0_wakeup(pin, 1)` (HIGH level; requires an RTC pin) |
| `wakeReason` | `uint32_t wakeReason() const` | `static_cast<uint32_t>(esp_sleep_get_wakeup_cause())` |

⚠️ `sleep()` and `setProfile()` are not invoked from `SemaCore`: currently the firmware does not
enter deep sleep on its own.

## 14. `HttpServer`

`include/core/web/HttpServer.hpp` · `src/core/web/HttpServer.cpp` (2 637 lines).

| Method | Actual signature | Description |
|--------|-----------|-------------|
| `begin` | `void begin(SemaCore& core)` | Generates the session token (16 hex characters from `esp_random`), registers the `X-API-Key` and `Cookie` headers, `server_.begin()` and `ws_.begin()` |
| `loop` | `void loop()` | `server_.handleClient()` + `ws_.loop()` |
| `broadcastMeasurements` | `void broadcastMeasurements(const std::vector<Measurement>& measurements)` | If WS clients exist, emits `{"type":"measurements","data":[…]}` on port 81 (without `station_id` or `timestamp`) |
| `authorized` | `bool authorized()` (private) | Accepts `X-API-Key` against `apiKey`, `serverKey`, or the values in the `extraKeys` JSON; **returns `true` if no key is configured** |
| `webAuthed` | `bool webAuthed()` (private) | No login configured, or valid session, or API key |
| `sessionAuthorized` | `bool sessionAuthorized()` (private) | Cookie session `sema_auth` with a sliding 1 h timeout (`kSessionTimeoutMs = 3600000`) |

Registered private handlers (`HttpServer.cpp` calls `server_.on(...)` **53 times**
between lines 52 and 121; the two `onNotFound`/assets are counted separately):

| Group | Handlers |
|-------|----------|
| Pages | `onRoot`, `onNetworkPage`, `onSecurityPage`, `onSystemPage`, `onWindPage`, `onSensorsPage`, `onSensorsViewPage`, `onEventsPage`, `onLoginPage`, `onLogout`, `onNotFound` |
| Status API | `onStatus`, `onHealth`, `onSystem`, `onCapabilities`, `onNetwork`, `onEnergy`, `onDiagnostics`, `onSensors` |
| Configuration | `onConfig`, `onConfigPut`, `onConfigNetwork`, `onConfigSystem`, `onConfigSensors`, `onConfigIo`, `onConfigBuses`, `onApiKeys`, `onWindNorth`, `onWindResistors`, `onDashboardLayout`, `onDashboardLayoutGet` |
| Data | `onHistory`, `onEvents`, `onAlarms`, `onWifiScan` |
| Storage/OTA | `onBackup`, `onRestart`, `onOta`, `onOtaUpload`, `onUpdateCheck` |
| Security | `onLoginPost` |
| GPIO/expanders | `onGpio`, `onGpioWrite`, `onShift`, `onShiftWrite` |
| Buses (conditional) | `onModbus` (`SEMA_USE_MODBUS`), `onCan`/`onCanWrite` (`SEMA_USE_CAN`), `onLora`/`onLoraWrite` (`SEMA_USE_LORA`), `onZigbee`/`onZigbeeWrite` (`SEMA_USE_ZIGBEE`) |

Relevant internal state for extending it: `bool otaAuthorized_`,
`String otaExpectedSha_`, `bool otaShaOk_`, `String sessionToken_`,
`uint32_t failedLogins_` (60 s lockout after 5 failures), `uint32_t lockoutUntilMs_`,
and `uint32_t sessionStartMs_` (`0` = no session).

---

## See also

- [Code Reference](Referencia-de-codigo.md) · [Enumerations and types](Enumeraciones-y-tipos.md) · [Architecture](Arquitectura.md) · [Modules and lifecycle](Modulos-y-ciclo-de-vida.md) · [Tasks and concurrency](Tareas-y-concurrencia.md) · [Diagnostics and health](Diagnostico-y-salud.md) · [REST API](API-REST.md) · [Configuration reference](Referencia-configuracion.md) · [Testing and validation](Pruebas-y-validacion.md) · [Version compatibility](Compatibilidad-de-versiones.md)
