---
tags:
  - sema
  - actuators
  - gpio
---

# Actuators and outputs

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

SEMA controls **digital outputs** (relays, LEDs, valves, sirens, pumps) via the
**standalone GPIO** subsystem (`GpioManager`), which handles native ESP32 pins,
**MCP23017** I²C expander pins, and —with `SEMA_USE_SHIFT`— **74HC595 shift
registers**. Sources: `include/core/GpioManager.hpp`,
`src/core/GpioManager.cpp`, `include/core/ConfigManager.hpp` (`GpioSpec`),
`src/core/ShiftRegisterManager.cpp`, and `src/core/web/HttpServer.cpp`.

## 1. How an output is defined (`gpio[]`)

Each output is a `GpioSpec` object inside the `gpio` array of the configuration:

```json
{
  "gpio": [
    { "id": "relay_riego", "pin": 26, "mode": "output", "initial": 0, "expander_addr": 0 },
    { "id": "led_estado",  "pin": 2,  "mode": "output", "initial": 1, "expander_addr": 0 },
    { "id": "valvula_2",   "pin": 3,  "mode": "output", "initial": 0, "expander_addr": 32 },
    { "id": "puerta",      "pin": 5,  "mode": "input_pullup", "initial": 0, "expander_addr": 32 }
  ]
}
```

| Key | Type | Default | Meaning | Source |
|-----|------|---------|---------|--------|
| `id` | string | `""` | Logical name; returned in `GET /api/v1/gpio` | REPO |
| `pin` | uint8 | `0` | Native GPIO, or MCP23017 pin 0–15 | REPO |
| `mode` | string | `"output"` when parsed (`"input"` in default `GpioSpec`) | `output` · `input` · `input_pullup` · `input_pulldown` | REPO |
| `initial` | uint8 | `0` | State written when applying config (only if `mode == "output"`) | REPO |
| `expander_addr` | uint8 | `0` | `0` = native pin; non-zero = MCP23017 at that I²C address | REPO |

Implementation details (`GpioManager::apply`):

1. Clears `specs_` and expander detection.
2. Finds the **first** entry with `expanderAddr != 0` and attempts `mcp_.begin_I2C(addr)`.
   If multiple distinct addresses appear in `gpio[]`, only **one** is used (the first):
   two simultaneous MCP23017 devices are **not** supported.
3. If the expander does not respond (`mcpReady_ == false`), entries with
   `expander_addr != 0` are **silently ignored**; only native pins are configured.
4. Any `mode` other than `output` / `input_pullup` / `input_pulldown` falls back to
   `INPUT` (explicit `input` and any invalid value).

> ⚠️ `GpioManager::find(pin)` resolves by pin number, not by `id` or expander:
> **do not reuse the same `pin` in two entries** (not even a native pin and an MCP23017 pin
> at the same time).

## 2. Output types

| Type | Status | Detail | Source |
|------|--------|--------|--------|
| Digital (ON/OFF) | ✅ Implemented | `pinMode(pin, OUTPUT)` + `digitalWrite(pin, value ? HIGH : LOW)` | REPO |
| Digital input | ✅ Implemented | `input`, `input_pullup`, `input_pulldown` | REPO |
| Output via MCP23017 | ✅ Implemented | `mcp_.pinMode()` / `mcp_.digitalWrite()` (pins 0–15) | REPO |
| Output via MCP23S17 (SPI) | ✅ Per flag | `Mcp23s17Manager` in Base 0.14.1 reads/writes all 16 pins; requires profile and valid CS | BASE |
| PWM via LEDC | ❌ **Not implemented** | Declared capability `ledc_pwm` exists (`include/core/Capability.hpp`) and README §29 mentions it as a goal, but **no `ledcSetup`/`ledcWrite` in firmware** | REPO |
| Soft-PWM via 74HC595 | ❌ Not implemented | README §29 describes it as future architecture (buffer + DMA/timer) | REPO |
| PID control | ❌ Not implemented | See [PID Control](Control-PID.md) | REPO |

> **Verified:** across the entire firmware repository, `ledc`, `analogWrite`, or any PWM
> API do not appear. The only output path is digital (`HIGH`/`LOW`).
> The available PWM strategy today is **external**: a module that receives the digital
> command and generates PWM, or an actuator with a dry-contact input.

## 3. Output REST API

### 3.1 Read state

```http
GET /api/v1/gpio
```

```json
{
  "gpio": [
    { "id": "relay_riego", "pin": 26, "mode": "output", "value": 1 },
    { "id": "valvula_2",   "pin": 3,  "mode": "output", "value": 0 }
  ]
}
```

The value is read via `GpioManager::read(pin)`: if the pin belongs to the expander and
it is ready, reads from MCP23017; otherwise performs `digitalRead()` on the native pin.

### 3.2 Write an output

```http
POST /api/v1/gpio
Content-Type: application/json

{ "pin": 26, "value": 1 }
```

Response: `{"ok":true}`. Keys accepted by the handler: **only** `pin` (uint8) and
`value` (int; `0` = LOW, non-zero = HIGH). Does not accept `id`, `expander`, or
analog values.

| Aspect | Behavior | Source |
|--------|----------|--------|
| Write authentication | `webAuthed()`; if no web password is configured, the endpoint is **open** | REPO |
| Read authentication | `GET /api/v1/gpio` does **not** check authentication | REPO |
| Error if body missing | `400 {"error":"missing body"}` | REPO |
| Error if JSON invalid | `400 {"error":"invalid json"}` | REPO |
| Pin not declared in `gpio[]` | Writes anyway with `digitalWrite()` on the native pin (does not validate declaration) | REPO |

### 3.3 Configure outputs

```http
POST /api/v1/config/io
Content-Type: application/json

{ "gpio": [ { "id": "relay", "pin": 26, "mode": "output", "initial": 0, "expander": 0 } ] }
```

> ⚠️ **Key mismatch:** in `POST /api/v1/config/io` the expander field is called
> **`expander`**, while the JSON returned by `GET /api/v1/config` and the one stored
> (in LittleFS config) call it **`expander_addr`**. If you send `expander_addr` through
> this endpoint, it gets stored as `0` (native pin).
> Also, the web page `/config/sensors` **always sends `gpio: []`** in
> `saveIo()`: saving from that page **deletes all configured outputs**.
> The only supported way to create outputs today is the REST API.

## 4. Expanders

| Expander | Interface | Addresses | Pins | Status | Source |
|----------|-----------|-----------|------|--------|--------|
| **MCP23017** | I²C | 0x20–0x27 (config `expander_addr` decimal: 32 = 0x20) | 16 (0–15) | ✅ Implemented in `GpioManager` | REPO |
| **MCP23S17** | SPI | Configurable CS (`mcp23s17_cs`) | 16 (A0–A7 / B0–B7) | ✅ Base driver with IRQ/multi-chip per flags | BASE |
| **74HC595** | SPI bit-banged (MOSI + SCK + own LATCH) | — | 8 per chip | ✅ Base driver; requires `SEMA_USE_SHIFT=1` | BASE |
| **74HC165** | SPI bit-banged | — | 8 inputs per chip, cascade 1…8 | ✅ Base driver with cascade per flags | BASE |
| **MAX14830 / SC18IS602B** | SPI / I²C | Configurable CS/address | 4 UART / I²C→SPI bridge | ✅ Base managers; usage depends on consumer driver and flags | BASE |

### 4.1 MCP23017 (I²C)

- Initialized automatically if **any** `gpio[]` has `expander_addr != 0`.
- Expander pins are numbered **0–15** inside `pin` (not 100+ like the UI, which uses
  100–115 only as a visual marker in pin selectors).
- Address is written in decimal in config: `32` = `0x20`, `33` = `0x21`, …
- Library is `Adafruit_MCP23X17` (`Adafruit MCP23017 Arduino Library@^2.3.0`).

### 4.2 Shift registers (74HC595 / 74HC165)

With `SEMA_USE_SHIFT=1` (not enabled in `esp32doit-devkit-v1`,
`esp32-s3-devkitc-1`, or `esp32-wroom-32u`), `ShiftRegisterManager` writes/reads **one
byte at a time across all chips of the same type**:

| Aspect | Behavior | Source |
|--------|----------|--------|
| Pins used | DAT = `SEMA_SPI_MOSI`, CLK = `SEMA_SPI_SCK`, own LATCH per chip (`latch_pin`) | REPO |
| Write | `writeByte(value)` iterates **all** 74HC595 and writes the same byte (no per-chip addressing) | REPO |
| Read | `readByte()` reads **the first** 74HC165 in the list | REPO |
| Cascade | README §27 describes cascade (2 chips = 16 outputs, 4 = 32, 8 = 64), but current driver writes the same byte to each chip: real cascade **not implemented** | REPO |
| API | `GET /api/v1/shift` → `{"value":N}` · `POST /api/v1/shift` `{"value":N}` (requires auth) | REPO |
| Chip type | `"74HC595"` (any value other than `"74HC165"` is treated as output) | REPO |

> ⚠️ In default compiled environments, `/api/v1/shift` returns
> `{"value":0}` and writes do nothing, because `SEMA_USE_SHIFT` is `0`.
> See [I/O Expanders](Expansores-de-entrada-salida.md).

## 5. Electrical considerations

| Topic | Rule | Source |
|-------|------|--------|
| Logic level | ESP32 and all buses are **3.3 V**. A GPIO must not receive 5 V | REPO |
| Current per pin | ESP32 GPIO pin handles small currents (≤ 12 mA as conservative rule). For relays, coils, motors, or LED strips, use transistor/MOSFET or module | REC |
| Relay | Use **relay module with transistor + optocoupler**; never connect coil directly to GPIO | REPO (previous repo Docs page) |
| Flyback diode | `1N4148` (small coil) or `1N4007` (medium coil) across coil, cathode to positive, if driving relay with own transistor | REC |
| Optocoupling | Preferred in relay modules and field inputs: separates load GND from logic GND | REC |
| Galvanic isolation | RS485 bus uses isolated `TD501D485H` (see [Hardware and Connections](Hardware-y-Conexiones.md) §7) | REPO |
| Load power supply | Separate external supply for valves/pumps/sirens; **common GND** with ESP32 (unless module is optocoupled) | REC |
| Inductive loads | RC snubber (100 nF + 100 Ω) across contacts switching inductive AC loads | REC |
| Dry contact | For 220 V AC loads, relay must be properly rated and power section **never** share traces with logic | REC |
| Safe startup | `initial` is applied before the rest of the system starts: use `0` so an irrigation relay stays de-energized after a reboot | REPO |
| Inputs with pull | `input_pullup` / `input_pulldown` use ESP32 internal pulls (~45 kΩ). For long cables, add external 4.7 kΩ–10 kΩ pull and 100 nF capacitor | REC |
| Input-only pins | GPIO 34–39 cannot be used as outputs; default battery GPIO (34) belongs to this group | REPO |

> Diode, snubber, and external pull values are **not** fixed by firmware: they are
> installation recommendations. The only things the repo enforces are voltage (3.3 V),
> mode (`output`/`input*`), and initial state (`initial`).

## 6. Automatic actuation via rules

Today **there is no** output action inside the rule engine: `RuleEngine`
(`src/core/alarms/RuleEngine.cpp`) evaluates thresholds and publishes alarms, but does
not write GPIO. Actuation is built in two layers:

| Layer | What it does | How |
|-------|--------------|-----|
| Threshold & alarm | `gt` / `lt` / `ge` / `le` rules on `sensorId` + `channelId` with `value` | Config `rules[]` or `PUT /api/v1/config`; see [Alarms and Rules](Alarmas-y-reglas.md) |
| Physical action | A client (script, Home Assistant, Central Server, Node-RED) reads `GET /api/v1/alarms`, `GET /api/v1/sensors`, or `GET /api/v1/events` and executes `POST /api/v1/gpio` | REST API |

```mermaid
flowchart LR
    S["Sensores (cada 10 s)"] --> R["RuleEngine (umbrales)"]
    R --> A["Alarmas / eventos"]
    A --> C["Cliente externo (poll o MQTT)"]
    C -->|"POST /api/v1/gpio"| G["GpioManager"]
    G --> P["Pin nativo / MCP23017"]
```

Default rule if `rules[]` is empty: `high_temp` on `EXT`/`temperature` with threshold
`> 40 °C` (does not actuate any output by itself).

> ⚠️ **Not implemented:** MQTT publishing of output commands, automatic hysteresis,
> interlocks, timers, and PID control. If needed, the logic lives in the external
> client. See [PID Control](Control-PID.md) and [Improvements and Roadmap](Mejoras-y-roadmap.md).

## 7. Complete installation example

```text
Config gpio[]            → relay_riego (pin 26, output, initial 0)
                           + sensor de humedad de suelo (ADS1115 A0)
Regla rules[]            → soil_dry: SOIL_MOIST/soil_moisture < 25
Cliente externo          → GET /api/v1/alarms cada 30 s
                           si soil_dry activa → POST /api/v1/gpio {"pin":26,"value":1}
                           al cerrar la válvula → POST /api/v1/gpio {"pin":26,"value":0}
```

---

## See also

- [Alarms and Rules](Alarmas-y-reglas.md) · [I/O Expanders](Expansores-de-entrada-salida.md)
- [Hardware and Connections](Hardware-y-Conexiones.md) · [Pinout Guide](Guia-de-pines.md) ·
  [Sensors](Sensores.md) · [Materials](Materiales.md)
- [REST API](API-REST.md) · [PID Control](Control-PID.md) · [Configuration](Configuracion.md)
