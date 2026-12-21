# 📜 MASTER DEVELOPMENT AND ARCHITECTURE RULES (ESP32)

> **Mandatory reference document** for the entire SEMA, ESP32-Base, and derived projects ecosystem.
> **Version:** 1.1 | **Date:** 2026-12-15 | **State:** Active | **SEMA:** 1.117.0 | **Base:** 0.14.1

---

## INSTRUCTION FOR AI / DEVELOPER

This document contains the **mandatory and unbreakable** guidelines for this project and the entire associated ecosystem. Before generating code, proposing architecture, or modifying files, **you must verify 100% compliance with these rules**.

---

## 1. COMMUNICATION AND DOCUMENTATION

### 1.1 Language and Mirrors
Interactions, explanations, and code comments are kept in Spanish; Conventional Commits are written in English. In Docs, SEMA and ESP32-Base have canonical Spanish content and a faithful English mirror at the same relative path.

### 1.2 Dual Documentation (Code + Repository)

| Scope | Requirement |
|-------|-------------|
| **In Code** | Every file, class, critical function, and config flag must be documented using **Doxygen-compatible format** (`/** @brief ... */`). |
| **In `Docs` Repo** | Every functional change must be reflected in the central documentation repository (`Docs.git`), updating diagrams, user guides, `CHANGELOG.md`, `Mejoras-y-roadmap.md`, navigation `mkdocs.yml`, and ES/EN mirrors. |

### 1.3 Design and Architecture Seal (Base Files)
The **project base files** must be maintained and respected to guarantee all developments share the same visual identity, web interface structure, color palette, and technical decisions (the author's "seal"):

| File | Location | Purpose |
|------|----------|---------|
| `DESIGN_SYSTEM.md` | `docs/DESIGN_SYSTEM.md` | Palette, typography, UI components, dark/light theme |
| `ARCHITECTURE.md` | `docs/ARCHITECTURE.md` | Layers, modules, data flow, patterns |
| `UI_GUIDELINES.md` | `docs/UI_GUIDELINES.md` | Accessibility, responsive, user flows |
| `REGLAS-DE-TRABAJO.md` | `docs/REGLAS-DE-TRABAJO.md` | Development flow, versioning, DoD |
| `VERSIONADO.md` | `docs/VERSIONADO.md` | SemVer, commit conventions, releases |

> **Rule:** Every derived project must **inherit or reference** these base files, never reinvent them.

---

## 2. VERSION CONTROL AND GITHUB

### 2.1 Delivery Flow (Commit + Release)
**No task or change is considered finished until:**
1. The commit is published and `main` is updated via `gh api`, with fast-forward and no force
2. Its corresponding **GitHub Release** is generated with clear version notes (`gh release create`)
3. Deployment to GitHub Pages (Docs) is verified successful

### 2.2 Version Immutability
| Action | State |
|--------|-------|
| Delete previous versions/releases | **FORBIDDEN** |
| Overwrite existing tags | **FORBIDDEN** |
| Force-push to `main` or tags | **FORBIDDEN** |
| Strictly use **Semantic Versioning** (vMAJOR.MINOR.PATCH) | **MANDATORY** |
| Every change generates new incremental version + `CHANGELOG.md` entry | **MANDATORY** |

### 2.3 Repository Separation (ESP32-Base vs. Specific Project)

| Repository | Content | Consumption |
|------------|---------|-------------|
| **ESP32-Base** (`ESP32-Base.git`) | All universal modules, generic drivers, expanders, WiFi/Ethernet manager, base web server, OTA system, NVS, runtime, alarms, buses, base publishers, `namespace base::` | `lib_deps = https://github.com/AlessandroKlein/ESP32-Base.git#vX.Y.Z` |
| **SEMA** (`SEMA.git`) | Domain logic (weather sensors, `DerivedCalculator`, `ForecastEngine`, domain alarms, `SemaGlue.cpp`) and identity (`HwProfile.hpp`, `Version.hpp`, `config_master.h`) | Consumes ESP32-Base **v0.14.1** by tag; SEMA current **1.117.0** |
| **Docs** (`Docs.git`) | Unified MkDocs documentation → GitHub Pages | Dedicated Documenter subagent |
| **Webs** (`Webs.git`) | Central multi-project server (outside firmware) | SEMA connects via `server_key` |

> **Golden Rule:** If the code serves **another ESP32 project**, it goes in **ESP32-Base**. If it is **SEMA-only**, it goes in **SEMA**.

---

## 3. UNIVERSAL HARDWARE COMPATIBILITY (MULTI-CHIP ESP32)

### 3.1 Mandatory Multi-Architecture Support in ESP32-Base
**All code belonging to ESP32-Base must be 100% compatible** with the majority or totality of ESP32 modules and families on the market:

- **Families:** ESP32 classic/WROOM/WROVER, ESP32-S2, ESP32-S3, ESP32-C3, ESP32-C6, ESP32-H2, ESP32-P4
- **Architectures:** Xtensa (classic, S2, S3) and RISC-V (C3, C6, H2, P4)
- **Cores:** Single-Core (S2, C3, H2) and Dual-Core (classic, S3, C6, P4)
- **Memory:** With/without PSRAM, Flash 4/8/16/32 MB

### 3.2 Abstractions and Conditional Compilation
**Must use** hardware abstractions and conditional compilation directives:

```cpp
// Ejemplos de guards obligatorios
#if CONFIG_IDF_TARGET_ESP32S3
// Código específico S3 (ej. instrucciones vectoriales, PSRAM octal)
#elif CONFIG_IDF_TARGET_ESP32C6
// Código específico C6 (RISC-V, Matter/Thread)
#else
// Fallback genérico
#endif

// Periféricos condicionales
#if SOC_WIFI_SUPPORTED
// WiFi habilitado
#endif

#if SOC_BT_SUPPORTED
// Bluetooth habilitado
#endif

// Pines disponibles
#if GPIO_PIN_COUNT > 30
// Expansores y pines extra
#endif
```

### 3.3 Permitted Exclusion Only in Final Projects
| Layer | Restriction |
|-------|-------------|
| **ESP32-Base** | **FORBIDDEN** to limit compatibility to a single chip model |
| **Derived projects (SEMA, Greenhouse, PicoReflex, etc.)** | **PERMITTED** to restrict/exclude models via master config file (`config_master.h`, `platformio.ini` envs) if final product requires: Mandatory Bluetooth Classic, mandatory PSRAM, specific minimum GPIOs, etc. |

---

## 4. SECURITY AND SENSITIVE DATA PROTECTION

### 4.1 Credential Isolation
| Sensitive Data | Treatment |
|----------------|-----------|
| WiFi passwords | **NEVER** hardcoded |
| API / MQTT tokens | **NEVER** hardcoded |
| Certificates / Private keys | **NEVER** hardcoded |
| Admin users / `api_key` / `server_key` | **NEVER** hardcoded |

**Mandatory implementation:**
```
include/secrets.h           → En .gitignore + .cursorignore + .aiignore
include/secrets.h.example   → Plantilla pública con datos ficticios (SÍ se sube)
.env                        → Para desarrollo local (en .gitignore)
.env.example                → Plantilla pública (SÍ se sube)
```

### 4.2 Conflict and Security Audit (Pre-Delivery)
Before signing off on a code block, **verify**:

- [ ] **Pin collisions** (validation in `config_master.h` with `#error`)
- [ ] **Memory leaks** (heap monitoring, `free_heap` in health endpoint)
- [ ] **Buffer overflows** (bounds checking, `snprintf` vs `sprintf`)
- [ ] **Watchdog blocking** (WDT) - long tasks with `yield()` or `vTaskDelay()`
- [ ] **Web endpoint vulnerabilities:**
  - Input sanitization (JSON, query params, form data)
  - Mandatory authentication on `/api/v1/*` (API key / JWT / session)
  - Rate limiting on write endpoints
  - Content-Type and payload size validation

---

## 5. HARDWARE CONFIGURATION AND FEATURE FLAGS

### 5.1 "Everything Included" Philosophy via Flags
**The firmware must never be trimmed at source.** It must include **all possible functionalities** controlled via preprocessor directives so the end user or integrator decides what to compile:

```cpp
// En platformio.ini o config_master.h
#define SEMA_USE_WEATHER_WUNDERGROUND   1
#define SEMA_USE_WEATHER_WINDY          0
#define SEMA_USE_WEATHER_WEATHERCLOUD   0
#define SEMA_USE_WEATHER_OWM            0
#define SEMA_USE_WEATHER_THINGSPEAK     0
#define SEMA_USE_WEATHER_BLYNK          0
#define SEMA_USE_WEATHER_INFLUXDB       0

#define SEMA_USE_SENSOR_UV_ANALOG       1
#define SEMA_USE_SENSOR_VEML6075        0
#define SEMA_USE_SENSOR_AS3935          1
#define SEMA_USE_SENSOR_PMS5003         1
#define SEMA_USE_SENSOR_SCD30           0
#define SEMA_USE_SENSOR_MQ7             0
#define SEMA_USE_SENSOR_DS18B20         1
#define SEMA_USE_SENSOR_AHT20           1
#define SEMA_USE_SENSOR_BME280          1
#define SEMA_USE_SENSOR_SHT40           0

#define SEMA_USE_EXPANDER_MCP23017      1
#define SEMA_USE_EXPANDER_PCF8574       1
#define SEMA_USE_EXPANDER_ADS1115       1
#define SEMA_USE_EXPANDER_TCA9548A      0
#define SEMA_USE_EXPANDER_SC16IS752     0
#define SEMA_USE_EXPANDER_MAX14830      0

#define SEMA_USE_ETHERNET               1
#define SEMA_USE_WIFI                   1
#define SEMA_USE_LORA                   0
#define SEMA_USE_ZIGBEE                 0
#define SEMA_USE_CAN                    0
#define SEMA_USE_RS485                  1
#define SEMA_USE_MODBUS_TCP             0
#define SEMA_USE_BACNET                 0
#define SEMA_USE_MQTT                   1
#define SEMA_USE_WEB                    1
#define SEMA_USE_MESH_ESPNOW            0
#define SEMA_USE_OTA_SIGNED             1
#define SEMA_USE_RBAC                   1
#define SEMA_USE_DEEP_SLEEP             1
```

### 5.2 Single Configuration Point (`config_master.h` / `HwProfile.hpp` / `platformio.ini`)

**The user must NOT hunt file by file** to change:
- Pins (GPIO, I²C, SPI, UART, 1-Wire)
- I²C addresses
- I/O expanders (PCF8574, MCP23017, ADS1115, TCA9548A, etc.)
- Enable/disable functions

**Everything must be centralized** in a single master configuration file, **heavily commented** and with **compile-time validations**:

```cpp
// config_master.h (ejemplo conceptual)
// ====================================
// PINES - Validación de duplicados
#define PIN_I2C_SDA         21
#define PIN_I2C_SCL         22
#define PIN_DS18B20         27
#define PIN_W5500_CS        15
#define PIN_SD_CS           4
#define PIN_LORA_CS         5

// VALIDACIÓN EN TIEMPO DE COMPILACIÓN
#if PIN_I2C_SDA == PIN_I2C_SCL
#error "PIN_I2C_SDA y PIN_I2C_SCL no pueden ser el mismo pin"
#endif

#if PIN_W5500_CS == PIN_SD_CS || PIN_W5500_CS == PIN_LORA_CS
#error "PIN_W5500_CS colisiona con PIN_SD_CS o PIN_LORA_CS"
#endif

// EXPANSORES I2C - Direcciones únicas
#define MCP23017_ADDR       0x20
#define ADS1115_ADDR        0x48
#define PCF8574_ADDR        0x38

#if MCP23017_ADDR == ADS1115_ADDR || MCP23017_ADDR == PCF8574_ADDR
#error "Direcciones I2C duplicadas en expansores"
#endif
```

### 5.3 Hardware Lockdown in Production (Commercial PCB Mode)

**A master hardware configuration flag must exist:**

```cpp
// En config_master.h o platformio.ini build_flags
#define SEMA_PINS_FROM_FILE   1   // 1 = PCB fijo (producción), 0 = Modular (configurable por web)
```

**Critical Rule:** If `SEMA_PINS_FROM_FILE == 1` (or equivalent `HARDWARE_CONFIG_FROM_CODE` flag), the system **must disable and completely hide**:

| Element | Action |
|---------|--------|
| Web pin configuration pages | **Hide/Disable** (404 or redirect) |
| API endpoints `/api/v1/pins/*`, `/api/v1/config/pins` | **Disable** (403/404) |
| Pin reassignment/configuration menus | **Hide** from dashboard |
| Pin save forms | **Remove** from served HTML |
| Live pin change WebSocket | **Don't register handlers** |

> **Reason:** Prevents end user from accidentally modifying pins on a commercial PCB, causing shorts, malfunctions, or physical damage. The delivered binary is **immutable** in its hardware configuration.

---

## 6. UPDATES (OTA) AND RESILIENCE PROTOCOL

### 6.1 Simplified Update via Button
**All projects must natively integrate** the firmware update protocol via physical button:

| Method | Description |
|--------|-------------|
| **Long press on boot** | Hold BOOT/FLASH > 3s on power-on → enters USB/Serial OTA mode |
| **Specific sequence** | E.g., 3 quick presses (< 500ms) → WebServer AP OTA mode |
| **Dedicated button** | Configurable GPIO as `ota_trigger_pin` |

### 6.2 Mandatory Security Protocol for Updates

| Layer | Implementation |
|-------|----------------|
| **Binary integrity** | SHA-256 mandatory (`firmware_manifest.json` + `X-SHA256` header) |
| **Cryptographic signature** | **ECDSA/P-256** (ASN.1 DER) in `X-Signature` header with public key `security.otaPubKey` (PEM) |
| **Dual OTA partitions** | `ota_0` + `ota_1` + `factory` (1 MB rescue) |
| **Automatic rollback** | `esp_ota_mark_app_valid_cancel_rollback()` on successful boot; if fails 3 times → auto-reverts |
| **Stability confirmation** | Health monitor watches first boot (configurable timeout); if not `HEALTHY` → rollback |
| **Access protection** | Mandatory credentials (`server_key` + RBAC `admin`/`central_server`) |
| **Lock during flashing** | Disable critical endpoints (`/api/v1/config`, `/api/v1/gpio`, `/api/v1/restart`) while `ota_state == DOWNLOADING/WRITING` |
| **Resumable download** | HTTP Range Requests (`/api/v1/ota/download`) for unstable networks |
| **Optional mTLS** | Client cert + CA configurable for enterprise environments |

### 6.3 Standard OTA Endpoints
| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/ota/check` | POST | `server_key` | Check releases on GitHub |
| `/api/v1/ota/download` | POST | `server_key` | Download with Range/Resume |
| `/api/v1/ota/status` | GET | `api_key` | Partition state + progress |
| `/api/v1/ota/rollback` | POST | `server_key` + `admin` | Manual rollback |
| `/api/v1/ota/binary` | GET | `server_key` | Direct binary (for scripts) |
| `/api/v1/ota/mtls` | POST | `server_key` | Configure mTLS certs |
| `/api/v1/ota` | POST (multipart) | `server_key` + `X-SHA256` + `X-Signature` | Direct upload |

---

## 7. CODE ARCHITECTURE AND ORGANIZATION

### 7.1 File Rules
| Rule | Description |
|------|-------------|
| **One class per file** | `.hpp` in `include/core/`, `.cpp` in `src/core/` |
| **Separate domains** | WiFi (`core/network/`), Web (`core/web/`), Sensors (`core/sensors/`), Publishers (`core/publishers/`), Storage (`core/storage/`), Alarms (`core/alarms/`), Modules (`core/modules/`) |
| **Do not mix** | WiFi with Web, Sensors with Publishers, etc. |
| **Comment the "why"** | Not the "what"; `// TODO:` / `// FIXME:` with date and author |

### 7.2 Mandatory Optimization (ESP32 with Limited RAM/Flash)
| Practice | Mandatory |
|----------|-----------|
| Each feature with flag `SEMA_USE_*=0/1` conditional compilation | **YES** |
| No dead code or technical debt | **YES** |
| Web assets in PROGMEM (not heap) | **YES** |
| LittleFS for config > 4 KB (NVS limit) | **YES** |
| Buffer pooling / zero-copy in HTTP | **YES** |
| `const` correctness in getters | **YES** |

### 7.3 Do Not Invent APIs / Libraries / Flags
- Verify against real code or official documentation (PlatformIO, ESP-IDF, arduino-esp32)
- When in doubt: **ask**, do not assume

### 7.4 Do Not Refactor Code Not Being Touched
- Only local cleanup < 10 lines in modified files
- Structural changes → issue + separate plan

---

## 8. MODULE STRUCTURE (SEMA v1.117.0+)

### 8.1 ModuleManager + Standard Interfaces
```cpp
// include/core/ModuleManager.hpp
class IModule {
public:
    virtual ~IModule() = default;
    virtual bool init() = 0;
    virtual bool start() = 0;
    virtual void stop() = 0;
    virtual void deinit() = 0;
    virtual const char* name() const = 0;
    virtual uint8_t priority() const = 0;  // orden de inicio
};

// Módulos registrados automáticamente vía SemaGlue.cpp
// SensorModule, PublishersModule, AlarmModule, ConfigModule, etc.
```

### 8.2 SensorModule (Full Lifecycle)
- `init()` → detect I²C, 1-Wire, register sensors in factory
- `start()` → start periodic readings, timers
- `stop()` → pause readings, cancel timers
- `deinit()` → release drivers, memory

### 8.3 PublishersModule (Full Lifecycle)
- `init()` → load publisher config, create Store&Forward queues
- `start()` → start publish tasks (HTTP/MQTT/Weather)
- `stop()` → flush queues, close connections
- `deinit()` → release buffers, queues

---

## 9. PRE-DELIVERY CHECKLIST (AUTOMATED VERIFICATION)

**Before finalizing any response with code, verify ALL items:**

| # | Verification | Status |
|---|--------------|--------|
| 1 | Is everything in **Spanish** and documented (Doxygen + README/CHANGELOG)? | ☐ |
| 2 | Is it **100% compatible** with all ESP32 variants (Xtensa/RISC-V, Single/Dual Core) in **ESP32-Base**? | ☐ |
| 3 | Are pins and flags **centralized** in `config_master.h` / `HwProfile.hpp` / `platformio.ini`? | ☐ |
| 4 | Was the **pin page lockdown** respected if `SEMA_PINS_FROM_FILE=1`? | ☐ |
| 5 | Are **sensitive data outside** main code (`.env` / `secrets.h` / `.gitignore`)? | ☐ |
| 6 | Was the **new version** (SemVer) indicated and steps for **GitHub Release + Docs**? | ☐ |
| 7 | Does it compile without warnings in **all environments** (`pio run -e esp32doit-devkit-v1`, etc.)? | ☐ |
| 8 | Does `mkdocs build` pass **without errors** (warnings only pre-existing)? | ☐ |
| 9 | Is `CHANGELOG.md` updated with **Keep a Changelog** format? | ☐ |
| 10 | Is `MEJORAS.md` updated reflecting real state of phases/DoD? | ☐ |
| 11 | Is `mkdocs.yml` navigation updated if new `.md` files? | ☐ |
| 12 | Do unit/integration tests pass (`pio test`)? | ☐ |
| 13 | Do critical endpoints have **auth + rate limiting + sanitization**? | ☐ |
| 14 | Does OTA include **SHA-256 + ECDSA signature + automatic rollback**? | ☐ |
| 15 | Does hardware config have **`#error` compile-time validation**? | ☐ |

---

## 10. GENERATION OF BASE FILES FOR OTHER PROJECTS

**From this project (SEMA), base markdown files must be created/extracted** that serve as templates for other projects, guaranteeing **similar appearance and coherent decisions** (the author's "seal"):

| Base File | Origin | Destination (Docs / ESP32-Base) | Description |
|-----------|--------|-------------------------------|-------------|
| `DESIGN_SYSTEM_BASE.md` | `docs/DESIGN_SYSTEM.md` | `ESP32-Base/docs/` / `Docs/inicio/` | OLED dark palette, teal accent, SF Mono/Roboto, components |
| `ARCHITECTURE_BASE.md` | `docs/ARCHITECTURE.md` | `ESP32-Base/docs/` / `Docs/inicio/` | Layers: HAL → Core → Modules → Domain → Web/API |
| `UI_GUIDELINES_BASE.md` | `docs/UI_GUIDELINES.md` | `ESP32-Base/docs/` / `Docs/inicio/` | Modular dashboard, responsive, dark-only, accessibility |
| `CONFIG_MASTER_TEMPLATE.h` | `include/hw/HwProfile.hpp` + `platformio.ini` | `ESP32-Base/include/config_master.h.template` | Single config point with validations |
| `SECRETS_TEMPLATE.h` | `include/secrets.h.example` | `ESP32-Base/include/secrets.h.example` | Credentials template |
| `OTA_PROTOCOL_BASE.md` | `docs/OTA-y-Actualizacion.md` | `ESP32-Base/docs/` / `Docs/inicio/` | Complete protocol: button + web + security |
| `RBAC_SPEC_BASE.md` | `docs/Seguridad.md` | `ESP32-Base/docs/` / `Docs/inicio/` | Roles: viewer/operator/admin/central_server |
| `MODULE_INTERFACE_BASE.hpp` | `include/core/IModule.hpp` | `ESP32-Base/include/core/` | Standard module interface |
| `VERSIONADO_BASE.md` | `docs/VERSIONADO.md` | `ESP32-Base/docs/` / `Docs/inicio/` | SemVer, commit conventions, release flow |
| `REGLAS_BASE.md` | `docs/REGLAS-DE-TRABAJO.md` | `ESP32-Base/docs/` / `Docs/inicio/` | Dev flow, DoD, checklists |

> **Rule:** These base files are **copied/referenced** in new projects, never rewritten from scratch.

---

## 11. STANDARD WORKFLOW (EXECUTABLE SUMMARY)

```bash
# 1. Desarrollar en rama feature/
git checkout -b feat/nueva-funcionalidad

# 2. Implementar con flags, config_master.h, secrets.h.example
#    - Código en include/core/ + src/core/
#    - Tests en test/
#    - Documentación inline (Doxygen)

# 3. Validar localmente
pio run -e esp32doit-devkit-v1      # Compilar
pio test                             # Tests
python -m mkdocs build               # Docs (si aplica)

# 4. Actualizar memoria del proyecto
#    - CHANGELOG.md (nueva entrada)
#    - MEJORAS.md (si cambia estado fases/DoD)
#    - mkdocs.yml (si nuevos .md)
#    - VERSIONADO.md (si cambia política)

# 5. Bump versión en include/core/Version.hpp (SemVer)
#    - MAJOR: breaking API/hardware
#    - MINOR: features nuevas
#    - PATCH: fixes

# 6. Commit convencional (inglés) y actualización de main
#    Publicar mediante gh api con fast-forward y sin force.

# 7. Release sobre el commit publicado
gh release create vX.Y.Z --repo AlessandroKlein/SEMA --target <commit> \
  --notes-file <(cat <<'EOF'
## vX.Y.Z - Fecha
### Added
- ...
### Changed
- ...
### Fixed
- ...
EOF
) firmware.bin

# 8. Deploy Docs (automático via GitHub Actions al push main)
#    Verificar: gh run list --limit 1
```

---

## 12. REFERENCES AND LINKED FILES

| File | Location | Description |
|------|----------|-------------|
| `AGENTS.md` | SEMA Root | Multi-agent bootstrap memory |
| `REGLAS-DE-TRABAJO.md` | `docs/` | Detailed development flow |
| `VERSIONADO.md` | `docs/` | SemVer, commits, releases |
| `CONTINUACION.md` | `docs/` | Current state + next steps |
| `PENDIENTES.md` | `docs/` | Prioritized backlog |
| `DUDAS-Y-DECISIONES.md` | `docs/` | ADR D-0001...D-0060 |
| `GUIA.md` | `docs/` | Quick start guide |
| `PINES-POR-BOARD.md` | `docs/` | Pin mapping per PlatformIO env |
| `MEJORAS.md` | `docs/` | 9-phase roadmap + DoD |
| `CHANGELOG.md` | `docs/` | Version history |
| `DESIGN_SYSTEM.md` | `docs/` | Visual system |
| `ARCHITECTURE.md` | `docs/` | Technical architecture |
| `UI_GUIDELINES.md` | `docs/` | UI/UX guidelines |
| `HwProfile.hpp` | `include/hw/` | Hardware profiles + OTA identities |
| `Version.hpp` | `include/core/` | Firmware version (ONLY source) |
| `platformio.ini` | Root | Envs, build_flags, lib_deps |
| `firmware_manifest.json` | Root | SHA-256 + OTA metadata |

---

## 13. CHANGE HISTORY OF THIS DOCUMENT

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-12-12 | AlessandroKlein | Initial creation based on provided master rules |

---

**END OF DOCUMENT — MANDATORY COMPLIANCE**