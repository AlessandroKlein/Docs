---
tags:
  - esp32-base
  - api
---

# API and Modules

> **Type:** Reference | **Status:** Stable | **Date:** 2026-12-15 | **Version:** 0.14.1

Public header signatures; all names are in namespace `base` unless otherwise indicated.

## 1. `SemaCore`

```cpp
static SemaCore& instance();
void setup();
void loop();
void applyRules();
void applyCalibrations();
void applyGpio();
void applyPublishers();
void applySensors();
void applyShift();
```

Main accessors:

```cpp
ModuleRegistry& modules();
EventBus& events();
ConfigManager& config();
Scheduler& scheduler();
SensorManager& sensors();
HistoryStore& history();
PublisherManager& publishers();
RuleEngine& rules();
EventLog& eventLog();
GpioManager& gpio();
ShiftRegisterManager& shift();
NvsStore& storage();
uint32_t restartCount() const;
```

`wifi()`, `power()`, `watchdog()`, `health()`, `capabilities()`, and the conditional managers
are also available. RTC, SPI ADC, MCP23S17, buses, and Ethernet expose their accessor only
when the corresponding flag is active.

## 2. `CoreHooks`

`base::coreHooks()` returns a mutable global instance of:

```cpp
struct CoreHooks {
  Sensor* (*createSensor)(const SensorSpec& spec);
  void (*registerDefaultSensors)(SensorManager& sensors);
  void (*registerDefaultRules)(RuleEngine& rules);
  void (*registerDefaultCalibrations)(SensorManager& sensors);

  void (*derivedConfigure)(const SystemConfig& sys);
  void (*computeDerived)(std::vector<Measurement>& measurements);

  void (*forecastAddSample)(const char* measurement,
                            uint32_t timestamp, float value);
  IForecast* (*getForecast)();
  void (*domainInit)();

  String (*sensorCatalogJson)();
  String (*measurementLabelsJson)();
  String (*sensorsJson)(const SemaCore& core, bool imperial);
  String (*forecastJson)();
  String (*windNorthJson)(SemaCore& core, int& status);
  String (*windResistorsJson)(SemaCore& core,
                              const String& body, int& status);
  void (*periodicHourly)();
};
```

All hooks are initialized to `nullptr`. The consumer assigns only those needed before
`SemaCore::setup()`. `getForecast()` transfers a reference to an instance whose lifetime is
controlled by the domain; do not assign a temporary object.

## 3. Modules

```cpp
class Module {
public:
  virtual const char* id() const = 0;
  virtual const char* version() const = 0;
  virtual bool install();
  virtual bool configure();
  virtual bool enable();
  virtual void start();
  virtual void loop();
  virtual void stop();
  virtual bool disable();
  ModuleState state() const;
};

class ModuleRegistry {
public:
  bool registerModule(Module& module);
  Module* find(const char* id) const;
  void enableAll();
  void loopAll();
  size_t count() const;
};
```

`ModuleState` includes `Available`, `Installed`, `Configured`, `Enabled`, `Running`,
`Disabled`, `Uninstalled`, `InstallError`, `ConfigError`, `RuntimeError`, and `UpdateError`.

## 4. `ConfigManager`

```cpp
explicit ConfigManager(KeyValueStore& store);
bool load();
bool save();
bool apply(const Config& next);
const Config& get() const;
bool valid() const;
bool toJson(String& out) const;
bool applyJson(const String& json);
bool applyJson(const String& json, String* errorOut);
bool migrate();
```

`Config` groups `StationConfig`, `NetworkConfig`, `SystemConfig`, `StorageConfig`,
`SecurityConfig`, `EnergyConfig`, `PublishersConfig`, sensor/rule/calibration/GPIO/shift
vectors, and RTC/ADC/expander/bus/network configurations.

`ApiRole` defines `None`, `Viewer`, `Operator`, `Admin`, and `CentralServer`;
`apiRoleName()` returns their JSON strings.

## 5. Sensors and Forecasting

The sensor and manager contract lives in `core/sensors/`; the concrete factory belongs to
the consumer. `SensorSpec` includes identity/model, `enabled`, bus, pins, channel, unit,
`scale`, `offset`, `debounceUs`, `samples`, and `filterConfig`.

`IForecast` allows Base to request predictions without knowing the algorithm. SEMA
implements it with `ForecastEngine`.

## 6. Hardware Managers

```cpp
// RTC
void RtcManager::apply(const RtcConfig& cfg);
bool RtcManager::begin();
bool RtcManager::setTime(time_t epoch);
time_t RtcManager::getTime();
float RtcManager::getTemperature();
bool RtcManager::setAlarm(time_t epoch, uint8_t match);
void RtcManager::disableAlarm();
bool RtcManager::isRunning() const;

// ADC SPI
void AdcSpiManager::apply(const AdcSpiConfig& cfg);
int16_t AdcSpiManager::readChannel(uint8_t channel);
float AdcSpiManager::readVoltage(uint8_t channel);

// MCP23S17
void Mcp23s17Manager::apply(const Mcp23s17Config& cfg);
void Mcp23s17Manager::pinMode(uint8_t pin, uint8_t mode);
void Mcp23s17Manager::digitalWrite(uint8_t pin, uint8_t value);
int Mcp23s17Manager::digitalRead(uint8_t pin) const;
void Mcp23s17Manager::enableInterrupts(uint8_t port, uint16_t mask, uint8_t mode);
void Mcp23s17Manager::disableInterrupts(uint8_t port);
uint16_t Mcp23s17Manager::getInterruptFlags(uint8_t port);
void Mcp23s17Manager::clearInterrupts(uint8_t port);
void Mcp23s17Manager::selectChip(uint8_t chipIndex);

// Shift registers
void ShiftRegisterManager::apply(const std::vector<ShiftRegisterConfig>& cfg);
void ShiftRegisterManager::writeByte(uint8_t value);
uint8_t ShiftRegisterManager::readByte();
uint16_t ShiftRegisterManager::readWord();
uint32_t ShiftRegisterManager::readDword();
std::vector<uint8_t> ShiftRegisterManager::readCascade();

// Ethernet
void EthernetManager::apply(const EthernetConfig& cfg);
void EthernetManager::loop();
bool EthernetManager::enabled() const;
bool EthernetManager::connected() const;
String EthernetManager::localIP() const;
```

Configuration details are in the [RTC](RTC.md), [SPI ADC](ADC-SPI.md),
[GPIO Expansion](Expansion-GPIO.md), and [Ethernet](Ethernet.md) pages.
