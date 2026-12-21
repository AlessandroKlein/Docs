---
tags:
  - sema
  - modulos
---

# Módulos y ciclo de vida

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

El contrato pertenece a ESP32-Base (`base::Module` y `base::ModuleRegistry`). SEMA registra
módulos reales desde `SemaGlue.cpp`.

## 1. Contrato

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

`id()` y `version()` son obligatorios. Los demás métodos tienen defaults compatibles con un
módulo simple. El enum usa PascalCase para evitar colisiones con macros Arduino.

No existe carga dinámica de binarios ni un método `uninstall()`/`update()` en el contrato.
Los estados de error están disponibles para implementaciones, pero no implican una política
automática de recuperación.

## 2. Registry

| Método | Comportamiento |
|---|---|
| `registerModule(Module&)` | Rechaza IDs duplicados y conserva una referencia |
| `find(const char* id)` | Busca por ID |
| `enableAll()` | Para módulos `Available`: install → configure → enable → start |
| `loopAll()` | Ejecuta módulos `Enabled` o `Running` |
| `count()` | Cantidad registrada |

El consumidor debe mantener vivos los objetos mientras el registry pueda usarlos.

## 3. Módulos SEMA reales

`sema::registerDomainHooks()` crea y registra:

| Módulo | Responsabilidad |
|---|---|
| `SensorModule` | Dominio de adquisición y sensores |
| `PublishersModule` | Publicadores del dominio |

Ambos reciben una referencia a `base::SemaCore` y se registran con
`modules().registerModule(...)`. Por tanto, el registry ya no está vacío por diseño.
La cantidad exacta puede crecer si otro dominio registra módulos adicionales.

## 4. Managers no son necesariamente `Module`

`WiFiManager`, `EthernetManager`, `HistoryStore`, `ConfigManager`, `RuleEngine` y los
gestores de buses pueden ser miembros/servicios de `SemaCore` sin derivar de `Module`.
Se inicializan con `setup()`/`apply*()` y se compilan según `BASE_USE_*`.

```text
ModuleRegistry: SensorModule / PublishersModule / módulos del consumidor
Composición Core: config / storage / red / web / scheduler / managers
Hooks: creación de sensores / derivadas / forecast / JSON de dominio
```

Una clase `Module` de una librería de radio tampoco es automáticamente `base::Module`:
importa el namespace y la interfaz heredada.

## 5. Activación

| Etapa | Mecanismo |
|---|---|
| Compilación | `SEMA_USE_*` del consumidor se traduce a `BASE_USE_*` |
| Registro de dominio | `registerDomainHooks()` antes de `SemaCore::setup()` |
| Configuración | `ConfigManager` aplica JSON y defaults |
| Módulos | `enableAll()` conduce el ciclo |
| Loop | `loopAll()` y `SemaCore::loop()` ejecutan servicios |
| Reconfiguración | Métodos `apply*()` según handler y hardware |

`SEMA_PINS_FROM_FILE=1` fija recursos de PCB, pero no sustituye el ciclo de vida de módulos.

## 6. Expansiones actuales

Base 0.14.1 incluye drivers para MCP23S17 (IRQ/multi-chip), MAX14830, SC18IS602B y
74HC165 en cascada, además de los gestores anteriores. No son “solo configuración”. Su
presencia en un binario depende de flags y su funcionamiento físico requiere hardware.

El histórico tampoco está limitado a SD: `HistoryStore` admite LittleFS/Flash/SD.

## 7. Cómo agregar un módulo

1. Derivar de `base::Module` e implementar `id()`/`version()`.
2. Definir install/configure/enable/start/loop/stop/disable solo si necesita comportamiento
   distinto del default.
3. Mantener el objeto vivo durante todo el uso del registry.
4. Registrarlo antes de `enableAll()`.
5. Evitar bloqueos largos en `loop()` y reportar errores de forma observable.
6. Probar ciclo y reconfiguración sin afirmar carga/descarga dinámica inexistente.

## Ver también

- [Arquitectura](Arquitectura.md) · [Referencia de código](Referencia-de-codigo.md)
- [Tareas y concurrencia](Tareas-y-concurrencia.md)
- [ESP32-Base: API y módulos](../esp32-base/API-y-modulos.md)
