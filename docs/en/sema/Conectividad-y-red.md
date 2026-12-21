---
tags:
  - sema
  - network
  - connectivity
---

# Connectivity and network

> **Type:** Concept | **Status:** Stable
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

How SEMA connects: **WiFi** (STA/AP), **mDNS**, **Ethernet** (LAN8720A via RMII
or W5500 via SPI) and **time/NTP**. All logic lives in
`src/core/network/WiFiManager.cpp`, `src/core/EthernetManager.cpp`,
`include/core/Time.hpp` and `include/hw/HwProfile.hpp`; configuration in
`include/core/ConfigManager.hpp`.

## 1. WiFi modes

`WiFiManager::begin(mode, ssid, password, hostname, ip, gateway, subnet, dns, mdns)`
is called **exactly once** in `SemaCore::setup()` with values from
`config.network`. The decision is literal (`WiFiManager.cpp:12–30`):

```text
if (mode == "STA" && ssid.length() > 0)  → WiFi.mode(WIFI_STA) + WiFi.begin(ssid[,password])
else                                     → startAp(hostname)   (punto de acceso de emergencia)
```

| Situation | Resulting mode | Local IP |
|-----------|----------------|----------|
| `mode = "STA"` and non-empty `ssid` | **STA** (`WIFI_STA`) | `WiFi.localIP()` (DHCP or static) |
| `mode = "AP"` | **AP** (`WIFI_AP`) | `WiFi.softAPIP()` — SEMA does not fix the AP IP: it is the Arduino core's |
| `mode = "STA"` with empty `ssid` | **AP** (falls back to emergency AP) | `WiFi.softAPIP()` |
| Any other `mode` | Rejected by `ConfigManager::validate()` (only `STA`/`AP`) | — |

Verified details of the emergency AP (`startAp`):

- AP SSID = `network.hostname` or `"SEMA"` if hostname is empty.
- `WiFi.softAP(ap.c_str())` **without password → open AP**. No configurable AP
  key.
- No captive portal or custom DNS: you must manually browse to the IP reported by
  `GET /api/v1/network` (the Arduino core's AP IP).

❌ **There is no "WiFi off" mode.** The mode enum is `STA` | `AP` and
`validate()` rejects any other value; there is also no way to turn off the radio
from the API or web UI. Disabling WiFi would require a third `network.mode`
value plus a branch in `WiFiManager::begin`.

### 1.1 Static IP (STA only)

```cpp
if (ip.length() > 0 && gateway.length() > 0 && subnet.length() > 0) {
  if (aip.fromString(ip) && agw.fromString(gateway) &&
      asub.fromString(subnet) && adns.fromString(dns)) {
    WiFi.config(aip, agw, asub, adns);
  }
}
```

⚠️ **All four** values must parse: if `dns` is empty or malformed,
`fromString(dns)` fails and **no static IP is applied** — DHCP continues
silently. No web validation or HTTP error for this.

## 2. Reconnection with backoff

`WiFiManager::loop()` runs on every `SemaCore::loop()` iteration
(and therefore with the watchdog fed). Its logic (`WiFiManager.cpp:70–86`):

| State | Action |
|-------|--------|
| STA and `WiFi.status() != WL_CONNECTED` | If `reconnectInterval_` ms elapsed: `WiFi.reconnect()`, increment counter and **double** the interval |
| STA and connected (with previous attempts) | Reset `reconnectAttempts_ = 0` and `reconnectInterval_ = 2000` |
| AP | Does nothing: the AP does not "reconnect" |

Actual backoff progression (cap **60,000 ms**):

```text
2 s → 4 s → 8 s → 16 s → 32 s → 60 s → 60 s → 60 s …
```

`connected()` in AP mode returns **always `true`** (the AP is always up) and
`rssi()` returns **0**: in AP there is no signal to measure.

## 3. mDNS (`hostname.local`)

Activated only if `mdns == true` **and** `hostname` is not empty
(`WiFiManager.cpp:34–48`):

1. The name is **sanitized**: every character that is not alphanumeric or `-` is
   replaced by `-`; if the result is empty, `"sema"` is used.
2. `MDNS.begin(safe)` — if it fails, `mdnsStarted_` stays `false`.
3. If started: `MDNS.addService("http", "tcp", 80)`.

Thus, with `hostname = "sema-001"` the station responds at `http://sema-001.local/`.

| Item | Value |
|------|-------|
| Default `network.hostname` | `"sema-001"` (`ConfigManager.cpp:60`) |
| Default `network.mdns` | `true` |
| Advertised service | `_http._tcp` on port **80** (the only one) |
| Custom service (`_sema._tcp`) | ❌ Does not exist |
| Visibility | **LAN only**: mDNS does not cross routers or work without a local network |
| Queryable state | `wifi_mdns` and `wifi_host` in `GET /api/v1/system` |

⚠️ **The hostname is not published via DHCP**: nowhere in the repo is there a call
to `WiFi.setHostname()` or `esp_netif_set_hostname()`. The router will see the
core's default name (`espressif` / `ESP-XXXXXX`), not `sema-001`. The `hostname`
is used **only** for mDNS and as the emergency AP SSID.

## 4. Ethernet

There are **two paths** chosen at compile time with `SEMA_NATIVE_ETH`
(`include/hw/HwProfile.hpp:32–45`); both end up integrated into **lwIP**, the same
stack used by WiFi, so the `WebServer` serves over Ethernet without changes
(`src/core/EthernetManager.cpp`).

> **Note (v1.106.0, optional Ethernet/W5500):** the Ethernet element is
> **user-enableable/disableable from the web UI (persisted in NVS)**, like the
> other buses. The W5500 via SPI remains **optional/planned**: the firmware
> profile for WROOM still defines `SEMA_NATIVE_ETH 1` (LAN8720A RMII) while the
> PCB v2 physical board uses W5500 on VSPI (18/19/23, CS=GPIO5); consolidating
> W5500 onto the shared SPI bus is still pending (see §8–§9 of
> `docs/PCB-V1-CORRECCIONES.md` in the SEMA repo).

| Board (`build_flags`) | `SEMA_BOARD_ID` | Flash | Ethernet chip | Physical layer | Driver |
|-----------------------|-----------------|-------|---------------|----------------|--------|
| `BOARD_ESP32_WROOM` | `esp32-wroom-4mb` | 4 MB | Native MAC EMAC | **LAN8720A** RMII | `ETH.h` (Arduino core) |
| `BOARD_ESP32_WROOM32U` | `esp32-wroom32u-16mb` | 16 MB | Native MAC EMAC | LAN8720A RMII | `ETH.h` |
| `BOARD_ESP32_S3` | `esp32-s3-8mb` | 8 MB | No native MAC | **W5500** SPI | `esp_eth` (ESP-IDF) + lwIP |

> **Note (v1.112.0, PHY selector by flag):** `-D SEMA_ETH_PHY_LAN8720A=1` forces
> the native PHY (RMII, `ETH.h`) and `-D SEMA_ETH_PHY_W5500=1` forces W5500 via SPI
> (`esp_eth`, pins `SEMA_ETH_SPI_*`), **independent of the board default** in the
> table above; the flag wins over the default. With W5500, the custom SPI driver
> honors `SEMA_ETH_SPI_*` (configurable) instead of the host's fixed pins — fixes
> `ConfigManager` taking pins from the Arduino/LoRa bus (see §4.2).

### 4.1 LAN8720A (RMII, native MAC)

```cpp
ETH.begin(cfg_.phyAddr, cfg_.powerPin, cfg_.mdcPin, cfg_.mdioPin,
          ETH_PHY_LAN8720, ETH_CLOCK_GPIO0_IN);
```

| Pin | GPIO | Configurable |
|-----|------|--------------|
| `MDC` | 23 | Yes (`ethernet.mdc`) |
| `MDIO` | 18 | Yes (`ethernet.mdio`) |
| `PHY_ADDR` | 1 | Yes (`ethernet.phy_addr`, only via `PUT /api/v1/config`) |
| PHY power | `-1` (no control) | Yes (`ethernet.power`) |
| `TXD0` | 19 | ❌ Fixed by EMAC |
| `TXD1` | 22 | ❌ Fixed |
| `TX_EN` | 21 | ❌ Fixed |
| `RXD0` | 25 | ❌ Fixed |
| `RXD1` | 26 | ❌ Fixed |
| `CRS_DV` | 27 | ❌ Fixed |
| `RX_ER` | 13 | ❌ Fixed |
| `REF_CLK` | 0 | ❌ Fixed (50 MHz clock, `ETH_CLOCK_GPIO0_IN`) |

The 10 RMII pins are reserved and reported in `reserved_pins` of
`GET /api/v1/system` **only** if `SEMA_NATIVE_ETH && SEMA_USE_ETHERNET` and
`ethernet.enabled` is true. Reclaiming the clock on GPIO0 means the ESP32 cannot
boot in flash/boot mode with the PHY powered (board design detail).

### 4.2 W5500 (SPI, no native MAC)

Actual driver sequence (`EthernetManager.cpp:44–107`):

| Step | Detail |
|------|--------|
| 1. SPI bus | `spi_bus_initialize(SEMA_ETH_SPI_HOST, …, SPI_DMA_CH_AUTO)`, `max_transfer_sz = 4000` |
| 2. Device | `command_bits = 16` (address), `address_bits = 8` (control), `mode = 0`, **20 MHz**, `queue_size = 20`, `spics = ethernet.cs` |
| 3. MAC | `esp_eth_mac_new_w5500()`, `smi_mdc/mdio = -1`, `int_gpio_num = ethernet.irq` |
| 4. PHY | `esp_eth_phy_new_w5500()`, `phy_addr`, `reset_gpio_num = ethernet.rst` |
| 5. Driver | `esp_eth_driver_install()` |
| 6. lwIP | `esp_netif_new(ESP_NETIF_DEFAULT_ETH)` + `esp_eth_set_default_handlers` + `esp_netif_attach` |
| 7. Start | `esp_eth_start()` → **DHCP** |

`SEMA_ETH_SPI_HOST` is **2 (`SPI3_HOST`)** on the S3 — dedicated peripheral,
separate from the Arduino SPI (SPI2/FSPI) used by LoRa/RadioLib. That is why
Ethernet and LoRa coexist: each has its own CS.

| Pin | Default | Configurable via `POST /config/buses` |
|-----|---------|----------------------------------------|
| `ethernet.cs` | 5 | Yes |
| `ethernet.irq` | 4 | ❌ (only `PUT /config`) |
| `ethernet.rst` | -1 | ❌ |
| `ethernet.sck` | 18 | ❌ |
| `ethernet.miso` | 19 | ❌ |
| `ethernet.mosi` | 21 | ❌ |

### 4.3 WiFi / Ethernet priority

There is no priority, routing, or *failover* logic in the code:

- `WiFiManager::begin()` and `EthernetManager::apply()` run **independently**
  in `SemaCore::setup()`; Ethernet only if `ethernet.enabled`.
- The `WebServer` listens on all lwIP interfaces: the web responds equally via
  the WiFi IP and the Ethernet IP (if both are up).
- `GET /api/v1/network` reports both separately (`ip`/`rssi` for WiFi and the
  `ethernet` sub-object with `enabled`, `connected`, `ip`). The firmware **does not declare**
  a primary interface or expose the chosen egress route to the Internet.
- mDNS is registered only on the WiFi interface (`MDNS.begin` in
  `WiFiManager::begin`): **`hostname.local` does not resolve if only Ethernet is present**.
- Ethernet **does not support static IP**: `EthernetConfig` has no IP fields and
  configuration reaches lwIP only via DHCP.

⚠️ **Not verifiable:** which of the two interfaces lwIP uses as default egress
when both have a route (depends on the order of `netif` registration in lwIP,
which the firmware does not explicitly set).

### 4.4 `SEMA_USE_ETHERNET` and state

- `SEMA_USE_ETHERNET = 0` removes the entire `EthernetManager` from the build: the `#if`
  wraps the complete `.cpp` and the `ethernet_` member + the `ethernet()` accessor
  in `SemaCore.hpp`. ⚠️ **Until v1.107.0, `HttpServer::onNetwork()` used `core_->ethernet()` without
  guarding by the flag**: with `SEMA_USE_ETHERNET=0` the build failed. In
  v1.108.0 the `#if SEMA_USE_ETHERNET` guard was added (ESP32-Base v0.3.1), so the
  env C6 compiles with `SEMA_USE_ETHERNET=0` without Ethernet.
- `connected()`: native → `ready_ && ETH.linkUp()`; W5500 → non-zero IP from
  `esp_netif`.
- Ethernet `loop()` is empty: **lwIP handles DHCP on its own**.

## 5. Time and NTP

Synchronization happens **once**, in `SemaCore::setup()` (`SemaCore.cpp:161–162`):

```cpp
configTzTime(posixTz(config_.get().system.timezone),
             config_.get().system.ntpServer.c_str(), "time.nist.gov");
```

- **Two servers**: the configured one (`system.ntp_server`, default `pool.ntp.org`) and
  `time.nist.gov` as a fixed fallback.
- The IANA timezone from config is translated to a **POSIX TZ** string by
  `posixTz()` (`SemaCore.cpp:21–31`). The ones the firmware understands:

| `system.timezone` | POSIX TZ | Offset |
|-------------------|----------|--------|
| `America/Argentina/Buenos_Aires` | `<-03>3` | -3 fixed |
| `America/Sao_Paulo` | `<-03>3` | -3 fixed |
| `America/Santiago` | `<-04>4<-03>,M9.1.0/24,M4.1.0/24` | -4 / -3 (DST) |
| `America/Bogota` | `<-05>5` | -5 fixed |
| `America/Mexico_City` | `<-06>6` | -6 fixed |
| `America/New_York` | `EST5EDT,M3.2.0,M11.1.0` | -5 / -4 |
| `America/Los_Angeles` | `PST8PDT,M3.2.0,M11.1.0` | -8 / -7 |
| `Europe/Madrid` · `Europe/Berlin` | `CET-1CEST,M3.5.0,M10.5.0/3` | +1 / +2 |
| `Europe/London` | `GMT0BST,M3.5.0/1,M10.5.0` | 0 / +1 |
| Any other (e.g., `UTC`, `Asia/Tokyo`, `Australia/Sydney`) | `UTC0` | **0** |

⚠️ `Asia/Tokyo` and `Australia/Sydney` appear in the `<select>` of
`/config/system` (labeled +9 and +10/+11) but **`posixTz()` does not map them**: they
fall to `return "UTC0"` and time stays in UTC. They are UI options without real
support.

### 5.1 `nowEpoch()`: **UTC** epoch

`include/core/Time.hpp` defines the clock used by the whole firmware:

| Function | Behavior |
|----------|----------|
| `nowEpoch()` | If `time(nullptr) <= 1000000000` (before 2001-09-09 = no NTP) → returns **`millis()/1000`** (uptime). If clock exists → returns `time()` (epoch **UTC**, no offset) |

Since v1.114.0 `nowEpoch()` returns the **UTC epoch** (previously it returned
local time with the offset added, which shifted time −3 h in Buenos Aires). The
web JS does `new Date(ts*1000)` and converts UTC to the browser's local time.

This same clock feeds: history (`ts` in `/api/v1/history`), the MQTT/webhook
payload `timestamp`, the `clock` entry in `/api/v1/sensors`, and time-based
retention (`retentionDays * 86400`).

⚠️ **Events and alarms** are the exception: `ts` in `/api/v1/events` and
`/api/v1/alarms` is `millis()` (uptime in ms), not epoch. See [API-REST](API-REST.md) §6.

## 6. What happens without Internet

SEMA is designed to work **without cloud**: the entire core is local.

| Function | Without Internet (but with local network) | Without local network (AP mode) |
|----------|-------------------------------------------|----------------------------------|
| Local web (`/`, `/api/v1/*`) | ✅ Works | ✅ Works at `192.168.4.1` |
| mDNS `hostname.local` | ✅ Works (it is LAN, not Internet) | ❌ N/A (AP without mDNS) |
| NTP | ❌ Fails → `nowEpoch()` = uptime (`millis()/1000`) and offset 0 | ❌ Same |
| History / storage | ✅ Works (microSD/LittleFS) | ✅ Works |
| `/api/v1/update/check` | ❌ Hangs for **8 s** then responds `latest: ""`, `update: false` | ❌ Same |
| MQTT publisher | ❌ `connect()` fails on every measurement (every 10 s) | ❌ Same |
| Webhook publisher | ❌ `POST` fails (timeout **2 s** per measurement) | ❌ Same |
| OTA (local upload) | ✅ Works: the `.bin` travels over LAN, not Internet | ✅ Same |
| Reference station (cloud) | ❌ Unreachable | ❌ Same |

Observable consequence of failed NTP: history `ts` values start small (uptime
seconds) and grow until next reboot; with NTP they jump to UTC epoch. The web UI
does not flag this scale change.

## 7. Exposed services and ports

| Port | Protocol | Service |
|------|----------|---------|
| 80/tcp | HTTP | `WebServer` (dashboard, pages, and API `/api/v1`) |
| 81/tcp | WebSocket | `WebSocketsServer` (`ws://<ip>:81/`) |
| 5353/udp | mDNS | `ESPmDNS` (only with WiFi and `mdns = true`) |
| 1883/tcp | MQTT | **Outbound** to broker (client, not server) |

No MQTT server, FTP, Telnet, SNMP, or HTTPS.

## 8. Related configuration

| Key (JSON) | Default | Effect |
|------------|---------|--------|
| `network.mode` | `"STA"` | `STA` or `AP` (validated) |
| `network.ssid` / `password` | `""` / `""` | STA credentials; no SSID falls back to AP |
| `network.hostname` | `"sema-001"` | mDNS and emergency AP SSID |
| `network.mdns` | `true` | Enables mDNS |
| `network.ip` / `gateway` / `subnet` / `dns` | `""` | STA static IP (requires all four) |
| `system.timezone` | `"America/Argentina/Buenos_Aires"` | Mapped to POSIX TZ |
| `system.ntp_server` | `"pool.ntp.org"` | First NTP server |
| `ethernet.enabled` | `false` | Enables Ethernet of the build |
| `ethernet.mdc` / `mdio` / `cs` | 23 / 18 / 5 | Management pins (LAN8720A) or CS (W5500) |

Endpoints to change them are `POST /api/v1/config/network`,
`POST /api/v1/config/system`, `POST /api/v1/config/buses` and `PUT /api/v1/config`
(see [API-REST](API-REST.md) §7). Remember that
**`POST /api/v1/config/network` reboots the device** and that
**`POST /api/v1/config/buses` does not apply buses live**.

## 9. Pending and limitations

| Topic | Status |
|-------|--------|
| WiFi off mode (radio off) | ❌ Not implemented |
| Emergency AP password / security | ❌ Open AP |
| Captive portal in AP mode | ❌ Not implemented |
| Hostname via DHCP (`WiFi.setHostname`) | ❌ Not implemented |
| Static IP on Ethernet | ❌ Not implemented (DHCP only) |
| Failover / priority WiFi ↔ Ethernet | ❌ Not implemented |
| mDNS over Ethernet | ❌ Not implemented (WiFi only) |
| Custom mDNS service (`_sema._tcp`) | ❌ Not implemented |
| Local HTTPS / certificate | ❌ Not implemented |
| IPv6 | ❌ Not configured |
| Timezones outside `posixTz()` table | ⚠️ Fall back to `UTC0` (includes `<select>` options) |

---

## See also

- [API-REST](API-REST.md) · [Remote Communications](Comunicaciones-remotas.md) · [MQTT and WebSocket](MQTT-y-WebSocket.md)
- [Configuration](Configuracion.md) · [Configuration Reference](Referencia-configuracion.md) · [Modifiable Variables](Variables-modificables.md)
- [Hardware and Connections](Hardware-y-Conexiones.md) · [Pin Guide](Guia-de-pines.md) · [Buses and Peripherals](Buses-y-perifericos.md)
- [Security](Seguridad.md) · [Troubleshooting](Solucion-de-problemas.md) · [Identity and States](Identidad-y-estados.md)
