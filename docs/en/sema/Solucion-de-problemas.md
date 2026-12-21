---
tags:
  - sema
  - support
---

# Troubleshooting

> **Type:** Support | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

Each case follows the same format: **symptom → probable cause → how to confirm →
solution**. All cited commands and endpoints exist in firmware v1.117.0.

## 1. Diagnostic Protocol (Start Here)

1. **Serial monitor** at 115200 baud: the only channel showing full boot and
   pre-network errors.

   ```bash
   pio device monitor -b 115200
   ```

2. **General state**: `GET /api/v1/health` (`status`, online sensors).
3. **System detail**: `GET /api/v1/diagnostics` (heap, `reset_reason`, history,
   tasks, modules, I²C devices).
4. **Identity and versions**: `GET /api/v1/system` (firmware, `hw`, `config_schema`,
   `protocol`).
5. **Network**: `GET /api/v1/network` (mode, IP, RSSI).

If you need help, attach output of `/api/v1/diagnostics` + first 30 lines of
serial monitor.

---

## 2. Network and Connectivity

### 2.1 Doesn't Connect to WiFi

| | |
|---|---|
| **Probable Cause** | Wrong SSID/password, 5 GHz network (ESP32 only uses 2.4 GHz), DHCP no response, or `network.mode` = `AP` |
| **Confirm** | `GET /api/v1/network` (mode and state) and `GET /api/v1/wifi/scan` to see if SSID appears |
| **Solution** | Fix `network.ssid`, `network.password`, `network.mode` with `PUT /api/v1/config`; verify network is 2.4 GHz; check router |

### 2.2 `sema-001.local` Doesn't Appear

| | |
|---|---|
| **Probable Cause** | `network.mdns` = `false`, network without multicast/DNS-SD, or client doesn't support mDNS |
| **Confirm** | `GET /api/v1/network` → `ip` |
| **Solution** | Use direct IP; enable `network.mdns`; on Windows install Bonjour service if needed |

### 2.3 No Ethernet Link

| | |
|---|---|
| **Probable Cause** | `SEMA_USE_ETHERNET` disabled in env, PHY/SPI pins misconfigured, or cable/switch |
| **Confirm** | `GET /api/v1/network` (mode and `connected`); connector LEDs; serial monitor at boot |
| **Solution** | See [Connectivity and Network](Conectividad-y-red.md): LAN8720A via RMII (ESP32-WROOM) or W5500 via SPI (ESP32-S3); check `build_flags` and pin mapping |

### 2.4 Lost Station IP

| | |
|---|---|
| **Probable Cause** | DHCP assigned different IP |
| **Solution** | Check router table, by name `sema-001.local`, or configure static IP (`network.ip`, `gateway`, `subnet`, `dns`) and restart |

---

## 3. Configuration

### 3.1 `PUT /api/v1/config` Returns `400`

| | |
|---|---|
| **Probable Cause** | Malformed JSON or fails validation (`ConfigManager::validate`) |
| **Confirm** | Response body indicates error; compare with [Configuration Reference](Referencia-configuracion.md) |
| **Solution** | Operation is **transactional**: on failure, previous config stays intact. Fix JSON and retry |

### 3.2 Station Booted with Default Config

| | |
|---|---|
| **Probable Cause** | Saved config in LittleFS (`/config.json`) couldn't deserialize or failed validation → `ConfigManager` loads schema 1 defaults |
| **Confirm** | Values in `GET /api/v1/config` differ from configured; error lines in serial monitor |
| **Solution** | Restore from previously saved `GET /api/v1/backup` (`POST /api/v1/backup`) |

### 3.3 Lost Password / Can't Login

| | |
|---|---|
| **Probable Cause** | `security.api_key`, `security.password`, or `security.extra_keys` unknown |
| **Solution** | Keep backup; if no access, recover via USB (flash erase with `pio run -t erase` → **loses all config**) and reconfigure. See [Security](Seguridad.md) |

---

## 4. Authentication

| Code | Cause | Solution |
|:----:|-------|----------|
| `401` | Missing `X-API-Key` or wrong key | Send `X-API-Key: <security.api_key>` (also accepts `server_key`); if both empty, access is open (first setup) |
| `401` on dashboard | No session cookie | `POST /login` with `username`/`password`; `sema_auth` cookie lasts 1 h sliding |
| `429` | Login rate limit (5 attempts / 60 s) | Wait 60 s; fix credential before retrying |
| Session expired | Inactivity > 1 h | Log in again |
| `403` / write rejected | Write endpoints require `X-API-Key`, cookie not enough | Use `X-API-Key` header |

---

## 5. Sensors

### 5.1 No I²C Devices Appear

| | |
|---|---|
| **Probable Cause** | SDA/SCL swapped, no pull-ups, no power, or wrong address |
| **Confirm** | `GET /api/v1/diagnostics` → `i2c_devices[]` |
| **Solution** | 4.7 kΩ pull-ups to 3.3 V on SDA/SCL; verify 3.3 V; check addresses in [Sensors](Sensores.md) |

### 5.2 DS18B20 Doesn't Appear

| | |
|---|---|
| **Probable Cause** | Missing 4.7 kΩ pull-up, or bus on wrong GPIO |
| **Solution** | Pull-up DATA→3.3 V, GPIO configured in `sensors[].pin`; DS18B20s list with ROM (`28-…`) |

### 5.3 Measurements in Error or `SENSOR_DISCONNECTED`

| | |
|---|---|
| **Probable Cause** | Sensor disconnected, wrong address, or saturated bus |
| **Confirm** | `GET /api/v1/health` → compare `sensors.total` vs `sensors.online`; `GET /api/v1/sensors` for per-channel `quality` |
| **Solution** | Check wiring and power; retry by re-detecting I²C bus |

### 5.4 Wind Vane Shows Erratic Directions

| | |
|---|---|
| **Probable Cause** | `wind_direction_pin` or `wind_rpull` misconfigured, resistor table differs from manufacturer, or missing north calibration |
| **Solution** | Adjust `system.wind_resistors[]` (8 values N→NW), `system.wind_rpull`, `system.wind_north_offset`; use `POST /api/v1/wind/north` and `POST /api/v1/wind/resistors` from `/config/wind` page |

### 5.5 Rain Gauge Doesn't Count

| | |
|---|---|
| **Probable Cause** | `energy.rain_pin` = 0 (disabled) or PCNT misconfigured |
| **Solution** | Configure `energy.rain_pin` (and `sensors[]` with `PCNT` model to publish magnitude) |

---

## 6. Industrial Buses

| Symptom | Probable Cause | Confirm | Solution |
|---------|----------------|---------|----------|
| No Modbus data | Wrong baud/parity/slave ID, A/B swapped, no termination | `GET /api/v1/modbus` | Adjust `modbus.*`; 120 Ω at RS485 ends; power isolated transceiver |
| No CAN traffic | Wrong baud, unpowered transceiver, no termination | `GET /api/v1/can` | Match baud, 120 Ω at ends, check TX/RX |
| No LoRa link | Different freq/SF/BW between nodes, no antenna | `GET /api/v1/lora` | Match params; **never** operate without antenna |
| Zigbee unresponsive | ZNP without firmware, crossed UART or wrong port | `GET /api/v1/zigbee` | Verify RX/TX, power, and co-processor mode (or MAX14830 if used) |

---

## 7. Storage

| Symptom | Probable Cause | Confirm | Solution |
|---------|----------------|---------|----------|
| Empty history | `storage.backend` not mounted, missing/unformatted microSD | `GET /api/v1/diagnostics` → `history.entries` | Check `storage.backend`, `sd_enabled`, `sd_cs_pin`; format SD as FAT |
| Charts empty | Retention by time reached | `storage.retention_days` | Increase retention or export CSV before |
| Events lost on reboot | `EventLog` keeps last 100 entries | `GET /api/v1/events` | Bounded buffer by design; export periodically |

---

## 8. Energy and Resets

| Symptom | Probable Cause | Confirm | Solution |
|---------|----------------|---------|----------|
| Doesn't wake from deep sleep | Wake misconfigured (timer/rain) | Serial monitor with `W (` and `reset_reason` = 8 | Review energy profile and `energy.rain_pin`; wake GPIO must have correct level |
| Periodic resets | Insufficient power (WiFi/LoRa peaks) or watchdog | `GET /api/v1/diagnostics` → `reset_reason` (5/6/7) | Adequate supply; decoupling capacitor; review watchdog |
| Battery always low | `scale`/`offset` of divider miscalibrated | `GET /api/v1/sensors` (`BATT`) | Calibrate with multimeter: `scale = V_max · (R1+R2)/R2 / 4095` |
| `reset_reason = 4` (panic) | Firmware exception or sensor misinit | Serial monitor (backtrace) | Report case with full backtrace |

---

## 9. OTA and Update

| Symptom | Probable Cause | Solution |
|---------|----------------|----------|
| `401` on upload | Missing `X-API-Key` | Add header |
| Upload cut / timeout | Unstable network or huge binary | Retry via USB; check app partition for env |
| Binary doesn't boot, reverts to previous | SHA-256 check failed or invalid partition | Use correct `firmware.bin` for board; A/B rollback is automatic |
| No updates detected | `GET /api/v1/update/check` no connectivity | Verify Internet access; check queries manifest |

See [OTA and Update](OTA-y-Actualizacion.md).

---

## 10. Dashboard and Web

| Symptom | Probable Cause | Solution |
|---------|----------------|----------|
| Login screen loops | Browser blocking cookies | Allow cookies for IP; cookie is `HttpOnly; SameSite=Strict` |
| Data doesn't update | WebSocket blocked by proxy/VPN | Try on local net; dashboard also refreshes via `fetch` |
| Config page doesn't save | Missing `X-API-Key` or expired session | Log in again |

---

## 11. Serial Monitor

```bash
pio device monitor -b 115200
```

On boot it prints: version, `hw`, config schema, config load result, LittleFS/SD
mount, bus and sensor init, and network connection result.

---

## See Also

- [FAQ](FAQ.md) · [Diagnostics and Health](Diagnostico-y-salud.md) · [Identity and States](Identidad-y-estados.md)
- [Connectivity and Network](Conectividad-y-red.md) · [Sensors](Sensores.md) · [Compilation and Flashing](Compilacion-y-flasheo.md)