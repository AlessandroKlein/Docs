---
tags:
  - sema
  - modules
---

# Modules and Lifecycle

> **Type:** Reference | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0

The contract belongs to ESP32-Base (`base::Module` and `base::ModuleRegistry`). SEMA registers real modules from `SemaGlue.cpp`.

## 1. Contract

```cpp
enum class ModuleState : uint8_t {
  Available, Installed, Configured, Enabled, Running,
  Disabled, Uninstalled,
  InstallError, ConfigError, RuntimeError, UpdateError
};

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
```

`id()` and `version()` are mandatory. Other methods have defaults compatible with a simple module. The enum uses PascalCase to avoid collisions with Arduino macros.

There is no dynamic binary loading nor an `uninstall()`/`update()` method in the contract. Error states are available for implementations, but do not imply an automatic recovery policy.

## 2. Registry

| Method | Behavior |
|---|---|
| `registerModule(Module&)` | Rejects duplicate IDs and keeps a reference |
| `find(const char* id)` | Searches by ID |
| `enableAll()` | For `Available` modules: install → configure → enable → start |
| `loopAll()` | Runs `Enabled` or `Running` modules |
| `count()` | Registered count |

Consumer must keep objects alive while registry may use them.

## 3. Real SEMA Modules

`sema::registerDomainHooks()` creates and registers:

| Module | Responsibility |
|---|---|
| `SensorModule` | Acquisition and sensor domain |
| `PublishersModule` | Domain publishers |

Both receive a reference to `base::SemaCore` and are registered with `modules().registerModule(...)`. Therefore, the registry is no longer empty by design. The exact count may grow if another domain registers additional modules.

## 4. Managers Are Not Necessarily `Module`

`WiFiManager`, `EthernetManager`, `HistoryStore`, `ConfigManager`, `RuleEngine`, and bus managers can be members/services of `SemaCore` without deriving from `Module`. They initialize with `setup()`/`apply*()` and compile per `BASE_USE_*`.

```text
ModuleRegistry: SensorModule / PublishersModule / módulos del consumidor
Composición Core: config / storage / red / web / scheduler / managers
Hooks: creación de sensores / derivadas / forecast / JSON de dominio
```

A `Module` class from a radio library is also not automatically `base::Module`: namespace and inherited interface matter.

## 5. Activation

| Stage | Mechanism |
|---|---|
| Compilation | Consumer `SEMA_USE_*` translates to `BASE_USE_*` |
| Domain registration | `registerDomainHooks()` before `SemaCore::setup()` |
| Configuration | `ConfigManager` applies JSON and defaults |
| Modules | `enableAll()` drives the cycle |
| Loop | `loopAll()` and `SemaCore::loop()` run services |
| Reconfiguration | `apply*()` methods per handler and hardware |

`SEMA_PINS_FROM_FILE=1` fixes PCB resources, but does not replace module lifecycle.

## 6. Current Expansions

Base 0.14.1 includes drivers for MCP23S17 (IRQ/multi-chip), MAX14830, SC18IS602B, and cascaded 74HC165, in addition to previous managers. They are not "just configuration". Their presence in a binary depends on flags and their physical operation requires hardware.

History is also not limited to SD: `HistoryStore` supports LittleFS/Flash/SD.

## 7. How to Add a Module

1. Derive from `base::Module` and implement `id()`/`version()`.
2. Define install/configure/enable/start/loop/stop/disable only if it needs behavior different from default.
3. Keep object alive for the entire registry usage.
4. Register it before `enableAll()`.
5. Avoid long blocks in `loop()` and report errors observably.
6. Test cycle and reconfiguration without asserting nonexistent dynamic load/unload.

## See Also

- [Architecture](Arquitectura.md) · [Code Reference](Referencia-de-codigo.md)
- [Tasks and Concurrency](Tareas-y-concurrencia.md)
- [ESP32-Base: API and modules](../esp32-base/API-y-modulos.md)