---
tags:
  - sema
  - configuration
---

# Modifiable Variables

> **Type:** Configuration | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

**Real** classification (verified against code) of each JSON config variable group
by what happens when saved: applies hot, requires restart, or has no effect
today. Each key's definition is in [Configuration Reference](Referencia-configuracion.md).

---

## 1. Summary

| Key Group | On Save with `PUT /api/v1/config` | Reason |
|-----------|-----------------------------------|--------|
| `sensors[]` | ✅ Hot | `applySensors()` recreates catalog |
| `rules[]` | ✅ Hot | `applyRules()` |
| `calibrations[]` | ✅ Hot | `applyCalibrations()` |
| `gpio[]` | ✅ Hot | `applyGpio()` |
| `publishers.*` | ✅ Hot | `applyPublishers()` (webhook + MQTT) |
| `modbus.*` | ✅ Hot | `applyModbus()` |
| `can.*` | ⚠️ With caveats | `applyCan()` reinstalls TWAI driver without uninstalling (§5) |
| `lora.*` | ✅ Hot | `applyLora()` releases previous radio before recreating |
| `zigbee.*` | ✅ Hot | `applyZigbee()` |
| `ethernet.*` | ✅ Hot | `applyEthernet()` |
| `system.altitude`, `system.wind_*` | ✅ Hot | Travel inside `derived_.configure(system)` called by `applySensors()` |
| `system.units`, `system.lang` | ✅ Hot | Read on every response/page generation |
| `station.*` | ✅ Hot | Read on every request |
| `security.*` | ✅ Hot | `authorized()`/`webAuthed()` read config on every request |
| `storage.retention_days` | ✅ Hot | Hourly pruning reads config each pass |
| `network.*` | ❌ Restart | `WiFiManager::begin()` only runs in `setup()` |
| `system.timezone`, `system.ntp_server` | ❌ Restart | `configTzTime()` only runs in `setup()` |
| `storage.sd_enabled`, `storage.sd_cs` | ❌ Restart | `history_.enableSd()` only runs in `setup()` |
| `energy.rain_pin` | ❌ Restart | `enableRainWakeup()` (wake `ext0`) only runs in `setup()` |
| `system.log_level` | ⛔ No detailed logging effect | Persisted, but doesn't configure a full logger |
| `storage.backend` | ✅ Selects history | `littlefs`/`flash` use internal LittleFS; `sd` uses card |
| `i2c_sda`, `i2c_scl` | ⛔ No effect | Bus uses `SEMA_PIN_I2C_SDA`/`SEMA_PIN_I2C_SCL` |
| `sensors[].address`, `sensors[].bus`, `sensors[].uart`, `sensors[].uart_port` | ⚙️ Per driver | Only effective when driver/factory applies them; not a universal promise |
| `mcp23s17_cs`, `mcp23s17_pins`, `shift_registers[]`, `spi_expanders[]` | ⚙️ Per flags | Base 0.14.1 includes drivers; env and profile must enable them |

!!! info "Partial endpoints have their own scope"
    `POST /api/v1/config/system` only touches `timezone`, `ntp_server`, `units`,
    `lang`, `sd_enabled`, `sd_cs`; `POST /api/v1/config/buses` does **not** apply
    `baud`, `slave_id`, `register`, `count`, `speed`, or radio params
    (see [Configuration Reference](Referencia-configuracion.md) §13).

## 2. How Change Is Applied

```text
PUT /api/v1/config
   │  applyJson() → parseInto() → validate() → save() (NVS)
   │
   └─ si OK, onConfigPut() re-aplica en caliente:
        applySensors()  → catálogo + derived_.configure(system)
        applyRules()
        applyCalibrations()
        applyGpio()
        applyPublishers()
        applyShift()    (no-op con SEMA_USE_SHIFT=0)
        applyModbus() / applyCan() / applyLora() / applyZigbee() / applyEthernet()
   │
   └─ si el JSON no valida → 400 y NO se aplica nada (rollback en RAM)
```

Partial endpoints do exactly the same but with `next` starting from current
config and modifying only their section; `POST
/api/v1/config/network` additionally restarts the device on response.

## 3. Critical Identity Variables

| Variable | Real Effect | Verification |
|----------|-------------|--------------|
| `station.id` | Published as `station_id` in measurements, MQTT, webhook; **cannot be empty** | `validate()` (`ConfigManager.cpp:107`), `onStatus()` |
| `station.name` | Visible name on web and `/api/v1/status` | `HttpServer.cpp:1346-1347` |
| `network.hostname` | mDNS host (`http://<hostname>.local`); requires restart | `SemaCore.cpp:152`, `SemaCore.cpp:222` |
| `security.username` | Web login user; empty = `admin` | `HttpServer.cpp:1318` |
| `security.password` | If empty, **web and session endpoints stay open** | `webAuthed()` (`HttpServer.cpp:1282-1284`) |

## 4. Security Variables

| Variable | Real Effect |
|----------|-------------|
| `security.api_key` | Enables `X-API-Key` for all authenticated API **and also** web page access (`webAuthed()` accepts session or API key) |
| `security.server_key` | Second key with same semantics; intended for Central Server |
| `security.extra_keys` | Map `{"nombre":"clave"}` (as **JSON string**) with additional revocable keys |
| `security.password` + `security.username` | Web login (cookie `sema_auth`, 1 h sliding) |

!!! danger "No keys = open API"
    If `api_key`, `server_key`, and `extra_keys` are **all three empty**,
    `authorized()` returns `true` without checking header
    (`HttpServer.cpp:1469-1472`): anyone on the network can write config.
    This is the factory state for first setup.

## 5. Configuration Modification Warnings

1. **Arrays are replaced entirely, not merged.** `PUT /api/v1/config` with
   2-item `sensors` deletes the rest; `POST /api/v1/config/sensors` does
   `next.sensors.clear()` before rebuilding (`HttpServer.cpp:1545`).
2. **Saving "Expanders and Outputs" from web erases `gpio[]`.** The embedded
   page sends `gpio: []` in body (`HttpServer.cpp:1271`) and the endpoint,
   seeing the key, empties the list (`HttpServer.cpp:1621-1633`). If you have
   standalone GPIO, reload them or use `PUT /api/v1/config`.
3. **`POST /api/v1/config/sensors` discards `address`/`rom`/`bus`/`uart`/`uart_port`**
   (leaves them `0`/empty) even if UI sends them.
4. **`POST /api/v1/config/io` uses `latch` and `expander`**, while full JSON
   uses `latch_pin` and `expander_addr` (§13 of reference).
5. **`POST /api/v1/config/network` always restarts** (responds `200` and at
   300 ms calls `ESP.restart()`, `HttpServer.cpp:1524-1527`). Save other
   changes first.
6. **`POST /api/v1/config/system` does NOT restart**: `sd_enabled`, `sd_cs`,
   `timezone`, `ntp_server` persist but stay inactive until next boot or
   `POST /api/v1/restart`.
7. **Changing password doesn't close open web session**: `sema_auth` cookie
   stays valid until 1 h timeout or `/logout` (token depends on boot, not
   password).
8. **`can.*` hot can leave bus inoperable**: `CanManager::apply()` doesn't
   uninstall driver before reinstalling
   (`src/core/CanManager.cpp:21-38`). If changing CAN, restart.
9. **Empty `station.id` invalidates entire document**, not just that field.
10. **`schema_version` ≠ `1` discards whole config** and device boots with
    defaults (no migration).
11. **`sd_enabled` with wrong `sd_cs`** can clash with SPI bus pins
    (`SEMA_SPI_SCK`/`MISO`/`MOSI`, reserved in `GET /api/v1/system`).
12. **JSON keys travel in clear**: `GET /api/v1/config` returns `api_key`,
    `server_key`, `password`, `mqtt_pass` unmasked (only requires auth).
    See [Security](Seguridad.md) §5.

## 6. `sensors[]` Semantics

- Each element is a catalog entry. **`enabled: false` (or missing) = sensor off**:
  `applySensors()` skips it (`SemaCore.cpp:300-303`). Practically required for
  sensor to exist.
- `id` + `channel` form the public key `<sensor_id>:<channel_id>` used by rules
  and calibrations.
- With empty `sensors[]` the **fixed catalog** of six sensors described in
  [Configuration Reference](Referencia-configuracion.md) §11 is used; with
  `sensors[]` empty, the default catalog is always used.
- `model` must belong to the 21-model catalog; unknown model isn't created and
  leaves `Sensor desconocido: <id> (modelo <model>)` in serial log.
- `scale`/`offset` applied to raw value (e.g., 12 V battery with 11:1 divider
  → `3.3·11/4095 = 0.00887`).
- `rom` only applies to DS18B20 (16 hex); empty = autodetect on 1-Wire bus.

## 7. `gpio[]` and Actuator Semantics

| Case | Configuration | How to Operate |
|------|---------------|----------------|
| Native output | `mode: "output"`, `pin: 26`, `initial: 0`, `expander_addr: 0` | `POST /api/v1/gpio` with `{"pin":26,"value":1}` |
| Input with pull-up | `mode: "input_pullup"` | `GET /api/v1/gpio` returns `value` per pin |
| Output via MCP23017 | `expander_addr: 32` (`0x20`), `pin` `0`–`15` | Same as native: `GpioManager` routes to expander if `begin_I2C()` responded |
| Initial state | `initial: 1` | Written in `GpioManager::apply()` on config apply |

- If `expander_addr != 0` but MCP23017 doesn't respond at that address, the pin
  is ignored (⚠️ `mcpReady_ = false`, `src/core/GpioManager.cpp:23-52`).
- `POST /api/v1/gpio` writes **without verifying mode**: an input-configured pin
  still receives `digitalWrite()`.
- `GET /api/v1/gpio` and `POST /api/v1/gpio` always exist, but `POST` requires
  auth; `GET` is **public**.

## 8. What to Restart After Saving

| Change | Recommended Action |
|--------|--------------------|
| `network.*` | Automatic (`POST /api/v1/config/network` restarts) |
| `storage.sd_enabled`, `storage.sd_cs` | `POST /api/v1/restart` for `enableSd()` to run |
| `system.timezone`, `system.ntp_server` | `POST /api/v1/restart` to re-sync NTP |
| `energy.rain_pin` | `POST /api/v1/restart` to arm `ext0` wake |
| `can.*` | `POST /api/v1/restart` |
| Full backup restore | `POST /api/v1/restart` when done |

---

## See Also

- [Configuration](Configuracion.md) · [Configuration Reference](Referencia-configuracion.md)
- [Security](Seguridad.md) · [Identity and States](Identidad-y-estados.md)
- [Storage and History](Almacenamiento-e-historico.md) · [Energy and Consumption](Energia-y-consumo.md)