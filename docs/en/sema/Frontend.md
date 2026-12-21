---
tags:
  - sema
  - frontend
---

# Frontend (web dashboard)

> **Type:** Reference | **State:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

The SEMA dashboard is HTML+CSS+JavaScript **embedded in firmware** (`PROGMEM` constants in `src/core/web/HttpServer.cpp`), with no external runtime dependencies: no `data/`, no LittleFS for web, no CDN (v1.102.0).

## 1. How It's Built

| Component | Location | Detail |
|-----------|----------|--------|
| Dashboard HTML | `HttpServer.cpp:215` (`kIndexHtml`) | Homepage: connected sensor cards + forecasts |
| Login HTML | `HttpServer.cpp:23` (`kLoginHtml`) | Single-password form |
| Base CSS | `HttpServer.cpp:385` (`kBaseCss`) | Dark/light theme and components |
| Navigation | `HttpServer.cpp:449` (`kNav`) | Common navigation bar across pages |
| Theme JS | `HttpServer.cpp:469` (`kThemeJs`) | `toggleTheme()` + persistence |
| i18n JS | `HttpServer.cpp:476` (`kI18nJs`) | `applyLang()` / `toggleLang()` |
| Config page bodies | `HttpServer.cpp` (`const String body = R"html(…)`) | One body per page |

## 2. Pages

| Route | Handler | Content |
|-------|---------|---------|
| `/` | `onRoot()` | Dashboard (or login if no session) |
| `/sensors` | `onSensorsViewPage()` | Live measurements view |
| `/events` | `onEventsPage()` | Events and alarms from `EventLog` |
| `/config/network` | `onNetworkPage()` | WiFi/Ethernet, IP, network scan |
| `/config/security` | `onSecurityPage()` | API keys and login credentials |
| `/config/system` | `onSystemPage()` | Identity, time/NTP, units, language |
| `/config/wind` | `onWindPage()` | Wind vane: resistors, pull-up, north |
| `/config/sensors` | `onSensorsPage()` | Add/edit sensors and calibration |
| `/login` (GET/POST) | `onLoginPage()` / `onLoginPost()` | Authentication |
| `/logout` | `onLogout()` | Session logout |

## 3. Dashboard

Since v1.114.0 the homepage (`/`) is a **clean, non-editable board** page:

- **Connected sensors**: cards with name, value + unit, and state; only sensors from catalog with `healthy` state and derived measures (`sensor_id = "DERIVED"`) are shown. Full catalog remains at `/config/sensors`.
- **Status**: station name, firmware, `hw`, uptime.
- **Forecast** (v1.104.0): section with short-term forecast (`GET /api/v1/forecast`) for temperature, humidity, and rain, with rows per horizon (+3h / +6h / +12h / +24h) showing value and confidence %.
- **Configuration**: forms per section (network, security, system, wind, sensors) instead of raw JSON.

> Until v1.113.0 the dashboard used a **Gridstack** board (draggable/resizable cards) with layout persisted in `system.dashboard_layout` and `GET/POST /api/v1/dashboard/layout`. All that was removed: the `GridstackAssets.h` library (~1463 lines) and its routes `/gridstack.min.css` / `/gridstack-all.min.js` no longer exist, and layout is not saved. Saves ~40 KB flash.

### 3.1 Element toggles and pin locking (v1.105.0–v1.106.0)

- **User-enableable elements**: sensors and buses (Ethernet, Modbus, CAN, LoRa, Zigbee) are enabled/disabled from the web, persisted in config (LittleFS), also in PCB variant (`SEMA_PINS_FROM_FILE=1`). The `enabled` field always applies.
- **Pin editing only in AP mode**: `pinsLocked()` = `(SEMA_PINS_FROM_FILE != 0)
  || !isAp()`. In STA pin selects are read-only with i18n note (es/en); in PCB variant pins are always locked.

## 4. Theme and Language

| Aspect | Implementation |
|--------|----------------|
| Dark theme (default) | No class on `<body>`; dark OLED palette (v1.109.0): `--bg:#0F172A`, `--card:#1B2336`, `--bd:#334155`, `--fg:#F8FAFC`, `--muted:#94A3B8`, accent teal/cyan `#22d3ee`, `--ok` green, `--err` red, `--warn` amber |
| Light theme | `.light` class on `<body>` (`toggleTheme()`); light palette (`--bg:#F1F5F9`, `--card:#FFFFFF`, accent `#0e7490`) |
| Numeric values | `ui-monospace,"SF Mono","Cascadia Mono",Consolas,monospace` |
| Visual details | Subtle cyan glow on titles, focus ring `rgba(34,211,238,.25)`, smooth theme transition |
| Theme persistence | `localStorage["sema_theme"]` |
| Languages | Spanish (default) and English, defined in `I18N` object |
| Translation | `data-i18n="clave"` attributes in HTML; `applyLang()` replaces them |
| Language persistence | `localStorage["sema_lang"]` + `document.documentElement.lang` |
| Associated config | `system.lang` (`"es"`/`"en"`) and `system.units` (`"metric"`/`"imperial"`) |

## 5. Web Authentication

1. No valid cookie → `/` shows login form.
2. `POST /login` (form-encoded) validates `username` (defaults to `admin` if `security.username` empty) against `security.password`. If `security.password` empty **no login**: access stays open (first config).
3. Success → `302` to `/` with `Set-Cookie: sema_auth=<token>; Path=/; HttpOnly; SameSite=Strict`.
4. Session is **sliding and lasts 1 h** (`kSessionTimeoutMs = 3600000`).
5. `/logout` invalidates token. Login rate limit is **5 attempts / 60 s** (`429` response).

## 6. Firmware Communication

- **`fetch()`** to same origin for state, measurements, history, events, and config save; writes that need it carry `X-API-Key`.
- **Periodic dashboard refresh** (readings every few seconds): does not depend on WebSocket.
- **WebSocket** on **port 81** (`WebSocketsServer ws_{81}`) for external clients: firmware emits `{"type":"measurements","data":[…]}` (`HttpServer::broadcastMeasurements`) only if clients connected. See [MQTT and WebSocket](MQTT-y-WebSocket.md).

## 7. How to Modify

1. Edit `PROGMEM` constants in `src/core/web/HttpServer.cpp` (HTML, CSS, JS).
2. Compile and flash (`pio run -e esp32doit-devkit-v1 -t upload`).
3. When testing CSS/JS changes, force reload (Ctrl+F5).

> **Project rule**: the UI must not require firmware changes to configure the station. If something is configurable, it goes to a form and the API, not a constant.

---

## See Also

- [Configuration](Configuracion.md) · [REST API](API-REST.md) · [MQTT and WebSocket](MQTT-y-WebSocket.md)
- [Security](Seguridad.md) · [Development Guide](Guia-de-desarrollo.md)