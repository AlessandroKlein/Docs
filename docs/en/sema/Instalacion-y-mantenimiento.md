---
tags:
  - sema
  - installation
  - maintenance
---

# Installation and Maintenance

> **Type:** Guide | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Commissioning a SEMA station **in the field** and maintenance plan: how to power it,
how to protect it, where to place each sensor, how to leave it configured, and what
to review over time.

!!! info "What is recommendation vs. what firmware enforces"
    The firmware **does not validate** physical installation. Values on this page are
    **meteorological instrumentation best practices**; data that SEMA actually enforces
    (default pins, I²C addresses, endpoints, scales) are cited with their code file.

## 1. Before Starting

- [ ] Firmware compiled and bench-tested (see [Getting Started](Guia-de-inicio.md)).
- [ ] Sensor catalog defined: what each measures and with what `id`
      (`EXT`, `INT`, `SOIL`, `RAIN`, `WIND`, `BATT`…).
- [ ] Connection diagram and BOM ([Materials](Materiales.md),
      [Hardware and Connections](Hardware-y-Conexiones.md)).
- [ ] Energy plan: mains, panel + battery, or both?
- [ ] Mounting point chosen (see §5) and access for maintenance.

## 2. Power and Protections

| Element | Recommendation | Why |
|---------|----------------|-----|
| Logic voltage | **3.3 V**. ESP32 GPIOs are **not** 5 V tolerant | 5 V on a GPIO damages the chip |
| Supply | 5 V regulated ≥ 1 A (or direct 3.3 V) with low ripple | Wi-Fi current spikes reset the board if supply is weak |
| Input capacitor | 470–1000 µF electrolytic + 100 nF ceramic next to module | Absorbs Wi-Fi transmit peaks |
| Polarity protection | Series Schottky diode or bridge rectifier | Prevents destroying module on reversed power |
| Surge protection | TVS (e.g., SMBJ5.0A) on input | Transients on long lines and nearby strikes |
| Fuse | Resettable or glass fuse sized to actual current | Prevents fire in enclosure on short |
| 3.3 V converter | Efficient regulator (buck) if powered from 12 V | Linear LDO dissipates lots of heat at 12 V |
| Battery | Measure with ADC behind a **resistive divider**; SEMA default is 11:1 for 12 V | ESP32 ADC accepts 0–3.3 V (12-bit, 0…4095) |
| ADC pins | Use **ADC1** (GPIO 32–39). ADC2 unusable while Wi-Fi active | ESP32 limitation, not SEMA |
| Input-only pins | GPIO 34–39 have no output or internal pull-up | Can't drive sensors |
| Solar panel | Charge controller with MPPT and blocking diode | Prevents night-time battery drain |
| Long-line protection | Fuse + TVS on every cable leaving enclosure | Field cables pick up induced surges |

Firmware references:

- Default battery: `AdcSensor` in `BATT`, GPIO **34**, `scale = 3,3 × 11 / 4095 ≈
  0,008864` V/count (`src/core/SemaCore.cpp` §290-291). Adjust any divider with
  `scale`/`offset`.
- ADC pins and Wi-Fi conflicts listed in [Pin Guide](Guia-de-pines.md).

!!! danger "Never connect 5 V to a GPIO"
    5 V sensors (e.g., some PMS5003 or relays) require **level shifting** or own
    supply with signal adapted to 3.3 V.

## 3. Enclosure, Protection Rating, and IP

- **Enclosure**: ABS or polycarbonate with lid, weatherproof (IP65/IP66). Avoid
  unprotected metal: it's a lightning rod and a cage that degrades Wi-Fi.
- **Cable glands** on every cable entry (never cables through open slot).
- **Venting**: a fully sealed enclosure condenses water inside from day/night cycle.
  Use hydrophobic vent (Gore) or replaceable desiccant.
- **Internal temperature**: ESP32 and regulator heat up; leave air around and don't
  glue module to enclosure wall.
- **Antenna**: if using external antenna module, keep connector accessible and
  pigtail without sharp bends. Don't enclose antenna inside metal box.
- **Static IP or DHCP reservation**: to never lose the station, reserve IP in router
  or configure static IP (`network.ip`, `network.gateway`, `network.subnet`,
  `network.dns`). SEMA only applies static IP if **all four** fields are complete
  (`src/core/network/WiFiManager.cpp` §15-22).
- **Label**: stick on enclosure `station.id`, hostname (`sema-001`), IP, and install
  date. Saves half the time on next visit.

## 4. Grounding and Shielding

| Practice | Detail |
|----------|--------|
| Common reference | Single ground point for entire system (avoids ground loops). |
| Cable shield | Connect shield **at one end only** (enclosure side) to ground. Both ends creates a loop and injects noise. |
| Cable separation | Signal cables don't run parallel to power cables; cross at 90° if must cross. |
| Twisted pair | Use twisted pair for 1-Wire, RS485, and pulse signals (rain, wind). |
| I²C length | Keep I²C bus **short** (tens of cm; at 100 kHz, ~1 m practical limit). For longer runs, use an expander or lower frequency. |
| 1-Wire length | Can reach tens of meters with **4.7 kΩ** pull-up and bus topology (not star). SEMA uses `SEMA_PIN_ONEWIRE = 4`. |
| RS485 | Up to ~1200 m with twisted pair and **120 Ω** termination at bus ends. SEMA controls DE/RE with `modbus.de_re` (0 = no control). |
| Pulses (rain/wind) | Shielded cable and pull-up; ESP32 PCNT counts rising edge. Long cable without filter picks up noise and counts false pulses. |
| Surge | If site is elevated or frequent storms, add gas discharge/TVS on field lines. |
| Ferrites | Clip-on ferrite near enclosure on each sensor cable reduces common-mode noise. |

!!! warning "Noise looks like data, not errors"
    A false pulse enters as real rain and a noisy ADC reading as a battery
    variation. Check series in dashboard before accepting an installation with long
    cables.

## 5. Sensor Placement

As a general rule, each sensor measures **the air or soil around it**, not the
enclosure. Separate sensors from enclosure and ground as appropriate.

| Sensor / magnitude | Where | Typical height | Care |
|--------------------|-------|----------------|------|
| Temp & humidity (BME280, SHT40, SHT31, AHT20, SCD30) | **Stevenson screen** ventilated and shaded, away from walls, roofs, heat sources | 1.5–2 m above ground | Screen must ventilate; without it reading is sun-heated air |
| Pressure (BME280, BMP280) | Inside screen; altitude compensated in config | — | Configure `system.altitude` for QNH and barometric altitude |
| Anemometer (wind speed, PCNT) | Clear mast, no obstacles around | 10 m is meteorological standard; if not possible, highest and clearest site allows | Log actual height: wind at 2 m not comparable to 10 m |
| Wind vane (direction, ADC) | Same mast as anemometer, above obstacles | Same as anemometer | Orient to north and adjust with `system.wind_north_offset` (or auto-calibrate endpoint) |
| Tipping bucket rain gauge (PCNT) | Firm post, **leveled**, orifice free of vertical obstacles | ~1 m above ground, on rigid base | Level with bubble; tilted gauge underestimates rain. Avoid ground splash |
| Pyranometer (`SOLAR` driver, ADC) | **Horizontal** surface, no shadows from masts or enclosure | Highest possible | Clean dome: dust and bird droppings change reading |
| PM (PMS5003) | Shaded, free air intake, protected from rain | 1.5–3 m | Away from engine exhaust, cooking smoke, road dust |
| CO₂ (SCD30) | In measured environment, ventilated | Per use case | SCD30 is NDIR: don't put in sealed box |
| UV (VEML6075) | Horizontal, no shadows | — | Same as pyranometer: horizontality and cleanliness |
| Lightning (AS3935) | Away from electrical noise sources (motors, switching, network cables) | — | Has own antenna calibration routine, which SEMA doesn't run |
| Soil / DS18B20 | Buried at depth of interest (roots, 20/40/60 cm) | — | Moisture-resistant cable; seal tip and splice |
| Battery / ADC | Near battery, short cable | — | Divider consumes; use high resistances or disable measurement if unused |

!!! warning "Wind vane doesn't self-orient"
    SEMA converts WH-SP-WD wind vane resistance to a **relative** angle and applies
    `system.wind_north_offset` (`DerivedCalculator::windDirection()`). If you don't
    orient the rain gauge/vane to north and adjust offset, direction will be wrong.

## 6. First Configuration

1. **Power up and watch boot** on serial (115200). Confirm banner:
   `SEMA v1.117.0 (hw rev0, schema 1, protocol 1)` and list of detected I²C devices.
2. **Enter web**. If station has no SSID configured, it boots in AP mode: SSID is
   hostname (`sema-001`). Find IP with `GET http://<ip>/api/v1/network`.
3. **Network**: load SSID, password, hostname, and mDNS in `/config/network`. If
   using static IP, complete **IP, gateway, netmask, and DNS**.
4. **Security**: in `/config/security` define web login `username` and `password`
   (default user: `admin`), and `api_key` and `server_key` if integrating with
   other systems. Without keys, **everything stays open**.
5. **System**: IANA timezone (default `America/Argentina/Buenos_Aires`), NTP
   server, units (`metric`/`imperial`), actual site altitude, and wind vane
   parameters (`wind_direction_pin`, `wind_rpull`, `wind_resistors`).
6. **Sensors**: in `/config/sensors` declare each sensor with its `id`, `model`, and
   pins, and **enable it** (`enabled: true`). Compare against I²C detection:
   `GET /api/v1/diagnostics` → `i2c_devices`.
7. **Calibrate wind vane**: orient to north and use `POST /api/v1/wind/north`
   (takes current angle as north) and, if you change pull-up resistance or table
   values, `POST /api/v1/wind/resistors`.
8. **Per-channel calibration**: in `calibrations[]`, adjust `gain`, `offset`, and
   range of channels that need it (see [Calibration](Calibracion.md)).
9. **Storage and history**: if microSD present, enable `storage.sd_enabled` and
   `storage.sd_cs` (default GPIO 4), and set `storage.retention_days`. **Without
   microSD there is no history**.
10. **Publishers**: webhook (`publishers.webhook_url`) and/or MQTT
    (`mqtt_host`, `mqtt_port`, `mqtt_topic`, `mqtt_user`, `mqtt_pass`).
11. **Rules**: define in `rules[]` thresholds that should generate alarms
    (operators `gt`, `lt`, `ge`, `le`).
12. **Backup**: download `GET /api/v1/backup` and save JSON with date. It's the
    reference to restore the station in minutes.

## 7. Verification with Diagnostic Endpoints

With station on network, this routine confirms it's well installed:

| Step | Command | Must Show |
|------|---------|-----------|
| 1 | `GET /api/v1/status` | `firmware` correct (`1.117.0`) and `uptime_s` growing |
| 2 | `GET /api/v1/health` | `status` in `HEALTHY` (or `DEGRADED` with clear reason) and reasonable free heap |
| 3 | `GET /api/v1/sensors` | Complete catalog with `healthy: true` and physically sensible values |
| 4 | `GET /api/v1/diagnostics` | `i2c_devices` matches connected; `history.entries` grows with microSD |
| 5 | `GET /api/v1/network` | `connected: true`, expected IP, acceptable `rssi` |
| 6 | `GET /api/v1/system` | Correct board, `pins_from_file`/`demo` `false`, reserved pins coherent |
| 7 | `GET /api/v1/energy` | `profile` and `wake_reason` reported |
| 8 | `GET /api/v1/events` | `system`/`boot` event and expected alarms |
| 9 | `GET /api/v1/update/check` | `current: "1.117.0"` and if new release, `update: true` |
| 10 | Dashboard `/` | Live measurements updating every 5 s |
| 11 | `ws://<host>:81` | `{"type":"measurements","data":[…]}` messages every 10 s |
| 12 | `GET /api/v1/history?limit=50` | With LittleFS/Flash/SD backend available, returns records |

!!! tip "Save the `/api/v1/system` response"
    It's the installation radiography (board, flash, reserved pins) and avoids
    arguments when something fails months later.

## 8. Periodic Maintenance

| Task | Suggested Frequency | How |
|------|--------------------|-----|
| Rain gauge cleaning | Monthly and after heavy events | Remove leaves/insects from funnel and buckets; verify free tipping |
| Pyranometer & UV cleaning | Monthly | Soft cloth and water; **no** solvents |
| Stevenson screen review | Quarterly | Clean filter/grilles, verify sun doesn't hit sensor directly |
| Wind vane & anemometer review | Quarterly | Spin freely; retighten mast; verify north |
| Battery status | Monthly (per `BATT`) | If resting voltage drops below bank threshold, replace; check sulfated terminals |
| Connector & cable gland review | Quarterly | No water ingress, terminals tight (station powered off) |
| Desiccant / venting | Every visit | Replace desiccant; verify vent not clogged |
| Config backup | After every change | `GET /api/v1/backup` → dated file |
| History export | Monthly or per campaign | `GET /api/v1/history?limit=3000&format=csv` |
| OTA update | When release available, with judgment | See §9; never during a storm |
| Version & manifest check | Every visit | `GET /api/v1/update/check` and compare with CHANGELOG |
| Events & alarms review | Every visit | `GET /api/v1/alarms` and dashboard: false alarm patterns or drops |
| Enclosure cleaning | Semi-annual | Check spider webs, nests, corrosion; verify drains |

## 9. Field OTA Update

```bash
# 1) Ver qué versión publica el repositorio
curl http://<ip>/api/v1/update/check

# 2) Descargar el binario del release y su hash, y enviarlo
curl -X POST http://<ip>/api/v1/ota \
  -H "X-API-Key: <api_key>" \
  -H "X-SHA256: <sha256 de 64 hex del binario>" \
  -F "firmware=@sema_1.117.0_esp32-wroom-4mb.bin"

# 3) La estación responde {"ok":true} y reinicia
```

- Binary must be for the **correct board** (`firmware_manifest.json` lists
  `board`, `chip`, and `flash_mb`).
- With `X-SHA256` the station verifies the written partition and **does not
  restart** if hash doesn't match (`400 {"error":"sha256 mismatch"}`).
- If OTA fails, previous partition keeps booting (see [OTA and Update](OTA-y-Actualizacion.md)).

!!! danger "Don't update without backup"
    Before each OTA: `GET /api/v1/backup` and, if microSD, copy
    `/history.jsonl` and `/history.jsonl.agg`. An update doesn't erase config
    (lives in LittleFS), but backup costs a minute and saves a visit.

## 10. Checklists

### 10.1 Commissioning

- [ ] Stable, protected power supply with input capacitor.
- [ ] Enclosure closed, with cable glands and venting/desiccant.
- [ ] Single ground and shields connected at one end.
- [ ] Sensors at correct location (§5) and away from enclosure.
- [ ] Rain gauge leveled; wind vane oriented to north.
- [ ] Firmware v1.117.0 flashed and boot verified on serial.
- [ ] Network configured (STA or AP), hostname and mDNS; stable IP.
- [ ] Web login and keys defined (don't leave station open).
- [ ] Complete `sensors[]` catalog and **enabled**.
- [ ] Timezone, altitude, and units correct.
- [ ] Channel calibration and wind vane offset applied.
- [ ] microSD enabled if history desired; retention set.
- [ ] Publishers and rules configured.
- [ ] Backup downloaded and archived.
- [ ] All 12 steps of §7 verified.
- [ ] Label with `station.id`, hostname, IP, and date.

### 10.2 Maintenance Visit

- [ ] Visual inspection: water, corrosion, nests, stripped cables.
- [ ] Clean rain gauge, pyranometer, and screen.
- [ ] Verify anemometer and wind vane spin.
- [ ] Battery voltage and terminal condition.
- [ ] `GET /api/v1/health` and `GET /api/v1/diagnostics` clean.
- [ ] `GET /api/v1/alarms` reviewed.
- [ ] History export and config backup.
- [ ] Version compared with `update/check`.
- [ ] Desiccant replaced.
- [ ] Visit logged (date, tasks, findings).

### 10.3 Firmware Update

- [ ] Config and history backup.
- [ ] Release identified and correct board binary.
- [ ] Binary SHA-256 at hand.
- [ ] Low-activity window and calm weather.
- [ ] OTA sent and `{"ok":true}` received.
- [ ] Post-update: `status`, `health`, `sensors`, `diagnostics` verified.
- [ ] [CHANGELOG](CHANGELOG.md) page reviewed to know what changed.

## See Also

- [Getting Started](Guia-de-inicio.md) · [Compilation and Flashing](Compilacion-y-flasheo.md) ·
  [Hardware and Connections](Hardware-y-Conexiones.md) · [Pin Guide](Guia-de-pines.md)
- [Materials](Materiales.md) · [Energy and Consumption](Energia-y-consumo.md) ·
  [OTA and Update](OTA-y-Actualizacion.md) · [Backup and Restore](Backup-y-restauracion.md)
- [Configuration](Configuracion.md) · [Calibration](Calibracion.md) ·
  [Troubleshooting](Solucion-de-problemas.md)