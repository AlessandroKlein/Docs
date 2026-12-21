---
tags:
  - esp32-base
  - api
---

# API y módulos

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Versión:** 0.14.1

Firmas de headers públicos; todos los nombres están en namespace `base` salvo indicación.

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

Accesores principales:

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

`wifi()`, `power()`, `watchdog()`, `health()`, `capabilities()` y los gestores condicionales
también están disponibles. RTC, ADC SPI, MCP23S17, buses y Ethernet solo exponen su
accessor cuando el flag correspondiente está activo.

## 2. `CoreHooks`

`base::coreHooks()` devuelve una instancia global mutable de:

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

Todos se inicializan en `nullptr`. El consumidor asigna solo los necesarios antes de
`SemaCore::setup()`. `getForecast()` transfiere una referencia a una instancia cuyo
ciclo de vida controla el dominio; no asignar un objeto temporal.

## 3. Módulos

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

`ModuleState` incluye `Available`, `Installed`, `Configured`, `Enabled`, `Running`,
`Disabled`, `Uninstalled`, `InstallError`, `ConfigError`, `RuntimeError` y `UpdateError`.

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

`Config` agrupa `StationConfig`, `NetworkConfig`, `SystemConfig`, `StorageConfig`,
`SecurityConfig`, `EnergyConfig`, `PublishersConfig`, vectores de sensores/reglas/
calibraciones/GPIO/shift y las configuraciones RTC/ADC/expansores/buses/red.

`ApiRole` define `None`, `Viewer`, `Operator`, `Admin` y `CentralServer`;
`apiRoleName()` devuelve sus cadenas JSON.

## 5. Sensores y pronóstico

El contrato de sensor y manager vive en `core/sensors/`; la factoría concreta es del
consumidor. `SensorSpec` incluye identidad/modelo, `enabled`, bus, pines, canal, unidad,
`scale`, `offset`, `debounceUs`, `samples` y `filterConfig`.

`IForecast` permite que Base solicite predicciones sin conocer el algoritmo. SEMA lo
implementa con `ForecastEngine`.

## 6. Gestores de hardware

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

Los detalles de configuración están en las páginas [RTC](RTC.md), [ADC SPI](ADC-SPI.md),
[Expansión GPIO](Expansion-GPIO.md) y [Ethernet](Ethernet.md).
