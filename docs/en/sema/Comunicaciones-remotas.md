---
tags:
  - sema
  - lora
  - zigbee
  - modbus
  - can
---

# Remote communications

> **Type:** Reference | **Status:** In development
> **Date:** 2026-10-08
> **Firmware:** v1.117.0

SEMA buses and radios beyond WiFi: **Modbus RTU** (RS485), **CAN/TWAI**,
**LoRa** (SX1262) and **Zigbee** (CC2652P2), plus the outbound **publishers**
(HTTP webhook and MQTT, detailed in [MQTT-y-WebSocket](MQTT-y-WebSocket.md)) and
the relationship with the **Central Server**.

Each bus has its manager in `src/core/` with an `apply(config)` that is called at
startup (`SemaCore::setup`) and —only some— on the fly from `PUT /api/v1/config`.

## 1. Buses and build flags

| Module | Flag | Default | Class | HTTP route | Hot-reconfigure |
|--------|------|---------|-------|------------|-----------------|
| Modbus RTU | `SEMA_USE_MODBUS` | `1` | `ModbusManager` | `GET /api/v1/modbus` | `PUT /api/v1/config` |
| CAN 2.0 | `SEMA_USE_CAN` | `1` | `CanManager` | `GET`/`POST /api/v1/can` | `PUT /api/v1/config` |
| LoRa | `SEMA_USE_LORA` | `1` | `LoraManager` | `GET`/`POST /api/v1/lora` | `PUT /api/v1/config` |
| Zigbee | `SEMA_USE_ZIGBEE` | `1` | `ZigbeeManager` | `GET`/`POST /api/v1/zigbee` | `PUT /api/v1/config` |
| Ethernet | `SEMA_USE_ETHERNET` | `1` | `EthernetManager` | `GET /api/v1/network` | `PUT /api/v1/config` |
| Shift registers | `SEMA_USE_SHIFT` | **`0`** | `ShiftRegisterManager` | `GET`/`POST /api/v1/shift` | — |

The flags live in `include/hw/HwProfile.hpp` (default `SEMA_ON = 1`) and the four
boards in `platformio.ini` compile them all as `1`. With a flag at `0` the module
**is not compiled** (and, in the case of RadioLib, the library is not linked) and
its HTTP route disappears → `404 {"error":"not found"}`.

⚠️ **All buses are synchronous and on-demand**: there is no `scheduler` task that
does periodic polling. The only way to provoke traffic is to call the corresponding
HTTP route (or, in Modbus/CAN/LoRa/Zigbee, use the API). That means **nothing is
logged in the history nor published via MQTT** from these buses: they are raw I/O
channels, not measurement sources.

## 2. Modbus RTU (master, RS485)

`ModbusManager` (`include/core/ModbusManager.hpp`, `src/core/ModbusManager.cpp`)
on top of the **ModbusMaster 2.0.1** library (`4-20ma/ModbusMaster@^2.0.1`).

| Parameter (`config.modbus`) | Default | Actual use |
|-----------------------------|---------|------------|
| `enabled` | `false` | Without this, `apply()` does nothing and `ready()` stays `false` |
| `rx` / `tx` | `16` / `17` | `Serial2.begin(baud, SERIAL_8N1, rx, tx)` |
| `de_re` | `0` | GPIO of RS485 transceiver DE/RE. `0` = **no control** (auto-direction assumed) |
| `baud` | `9600` | `Serial2` speed |
| `slave_id` | `1` | Modbus slave |
| `register` | `0` | Address of first holding register |
| `count` | `4` | Number of registers to read |
| `uart` / `uart_port` | `0` / `0` | Native by default; Base includes `Max14830Manager`, but the concrete Modbus manager must consume these fields to use the expander |

- **Fixed UART `Serial2`** and `SERIAL_8N1` interface. No configurable parity or
  stop bits (8N1, as mandated by Modbus RTU).
- **Transceiver**: `SEMA_MODBUS_ISOLATED=1` (default) → `TD501D485H` (galvanically
  isolated); `=0` → `SN65HVD75DR` (non-isolated). DE/RE control is identical in
  both; the firmware only changes the informative macro
  `SEMA_MODBUS_TRANSCEIVER` (`HwProfile.hpp:76–80`).
- **Holding register read only**: `readHoldingRegisters(register, count)`. No
  coil/register write, no discrete/input read, no diagnostics (`readCoils`,
  `writeSingleRegister`, etc. are not used).
- **Single slave**: no ID sweep or multiplexing.
- Values are returned **raw (uint16)**, no scaling or sign/float interpretation.
  Conversion is done by the API consumer.

Actual call from the API (`GET /api/v1/modbus`):

```cpp
const uint8_t result = core_->modbus().read();
// ready, result, values[]
```

| `result` | Meaning |
|----------|---------|
| `0` (`ku8MBSuccess`) | Read OK; `values[]` has `count` elements |
| `0xFF` | Bus not ready (`enabled: false` or `apply()` failure) — port not touched |
| Other codes | ModbusMaster errors (timeout, CRC, slave exception, …) |

⚠️ When the read fails, it does **NOT** clear `values_`: the list keeps the last
successful values, so a `result != 0` may come with stale data. Always check
`result` before using `values`.

`POST /api/v1/config/buses` does **NOT** apply Modbus on the fly: it saves and
you must restart (`POST /api/v1/restart`). The fields `baud`, `slave_id`,
`register` and `count` can **only** be changed with `PUT /api/v1/config`.

## 3. CAN / TWAI

`CanManager` over the ESP-IDF **TWAI** driver (`driver/twai.h`), **CAN 2.0** mode
(normal, not FD).

| Parameter (`config.can`) | Default | Actual use |
|--------------------------|---------|------------|
| `enabled` | `false` | Enables the driver |
| `tx` / `rx` | `5` / `4` | `TWAI_GENERAL_CONFIG_DEFAULT(tx, rx, TWAI_MODE_NORMAL)` |
| `speed` | `500000` | Bits per second |

Actual speed mapping (`timingFor()`):

| Configured `speed` | TWAI configuration |
|--------------------|--------------------|
| `125000` | `TWAI_TIMING_CONFIG_125KBITS()` |
| `250000` | `TWAI_TIMING_CONFIG_250KBITS()` |
| `500000` | `TWAI_TIMING_CONFIG_500KBITS()` |
| `1000000` | `TWAI_TIMING_CONFIG_1MBITS()` |
| **Any other value** | `TWAI_TIMING_CONFIG_500KBITS()` (silent default) |

- Filters: `TWAI_FILTER_CONFIG_ACCEPT_ALL()` → **accepts all frames**. ❌ No
  filters, masks, listen-only mode, or `TWAI_MODE_NO_ACK`.
- Installation: `twai_driver_install() + twai_start()`; `apply()` does **NOT**
  uninstall the previous driver or reset the chip, so reapplying config with a
  different speed in the same session does not cleanly reconfigure the bus
  (requires restart).
- `send()`: accepts `dlc <= 8`, standard or extended identifier (`extd`), timeout
  of **1000 ms**. Returns `false` if not ready or `dlc > 8`.
- `receive()`: **non-blocking** (`pdMS_TO_TICKS(0)`), returns **one** frame per
  call.
- Error counters, bus state (`TWAI_STATE_*`), and `twai_initiate_recovery()` are
  NOT exposed via API: if the bus goes *bus-off*, there is no recovery or
  diagnosis via API.

## 4. LoRa (SX1262)

`LoraManager` over **RadioLib 6.x** (`jgromes/RadioLib@^6.0.0`), module
`Silicontra SX1262PATR8-GC`.

| Parameter (`config.lora`) | Default | Actual use |
|---------------------------|---------|------------|
| `enabled` | `false` | Enables the radio |
| `cs` | `5` (default from `LoraConfig`) | CS of `Module(cs, dio1, rst, busy)` |
| `rst` | `14` | SX1262 reset |
| `dio1` | `26` | DIO1 interrupt |
| `busy` | `27` | BUSY pin |
| `frequency` | `915.0` MHz | Frequency for `begin()` |
| `bandwidth` | `125.0` kHz | Bandwidth |
| `spreading` | `7` | Spreading factor SF7…SF12 |
| `coding_rate` | `5` | Coding rate 5…8 (4/5…4/8) |
| `tx_power` | `14` dBm | Transmit power |

⚠️ Watch the defaults: `LoraConfig` has `csPin = 5`, but `HwProfile.hpp` defines
`SEMA_CS_LORA 10` and the handler `POST /api/v1/config/buses` uses **`cs = 10`**
as default. If the bus is enabled without setting `lora.cs` in the config JSON,
the effective CS is **5** (the one from `LoraConfig`), not 10.

Actual initialization chain (`LoraManager.cpp:26–34`):

```cpp
g_loraModule = new Module(cs, dio1, rst, busy);
g_loraRadio  = new SX1262(g_loraModule);
state = g_loraRadio->begin(frequency, bandwidth, spreading, codingRate,
                           RADIOLIB_SX126X_SYNC_WORD_PRIVATE, txPower);
if (state == RADIOLIB_ERR_NONE) { g_loraRadio->startReceive(); ready_ = true; }
```

| Item | Value |
|------|-------|
| Sync word | `RADIOLIB_SX126X_SYNC_WORD_PRIVATE` (0x1424), fixed |
| Receive mode | `startReceive()` **single-packet**: after each `send()` it is called again (radio does not stay in continuous RX) |
| `send(data, len)` | Rejects `len == 0` or invalid `len`; on successful transmit returns to `startReceive()` |
| `receive(data, maxLen)` | **Non-blocking**: returns `0` if `available() <= 0`; truncates to `maxLen` |
| Max packet size in API | **64 bytes** (handler buffer) |
| CRC / preamble / address filtering | ❌ Not configurable (RadioLib defaults) |
| RSSI / SNR / radio state | ❌ Not exposed via API |
| Retries / ACK | ❌ Not implemented |

`apply()` **deletes and recreates** the radio object on each call (frees the
previous `Module` and `SX1262`), so reapplying config truly restarts the radio.

## 5. Zigbee (CC2652P2 co-processor over UART)

`ZigbeeManager` talks to the **RF-BM-2652P2 / CC2652P2** module as a *Zigbee
Network Processor* (ZNP) using TI's **MT (Monitor & Test)** protocol over UART.

| Parameter (`config.zigbee`) | Default | Actual use |
|-----------------------------|---------|------------|
| `enabled` | `false` | Enables the co-processor |
| `rx` / `tx` | `16` / `17` (default from `ZigbeeConfig`) | `Serial1.begin(baud, SERIAL_8N1, rx, tx)` |
| `baud` | `115200` | `Serial1` speed |
| `uart` / `uart_port` | `0` / `0` | ⚠️ **Ignored**: code always uses `Serial1` (no MAX14830 driver) |

⚠️ Another default clash: `POST /api/v1/config/buses` uses `rx = 18`, `tx = 19`
for Zigbee, while `ZigbeeConfig` (config JSON) has `16`/`17`. The effective
value depends on which endpoint was used to save.

### 5.1 Frame format (MT/ZNP)

```text
SOF(0xFE) | LEN(1) | CMD0(1) | CMD1(1) | payload(LEN-2) | FCS(1)
FCS = LEN ^ CMD0 ^ CMD1 ^ payload[0] ^ … ^ payload[n]      (XOR, sin SOF)
```

### 5.2 Frames used by the firmware

| Frame | Direction | Actual payload |
|-------|-----------|----------------|
| `SYS_RESET` | ESP32 → CC2652P2 | `0x41 0x00`, payload `{0x01}` (soft reset), sent on every `apply()` |
| `AF_DATA_REQUEST` | ESP32 → CC2652P2 | `0x24 0x01`; see fields below |
| `AF_INCOMING_MSG` | CC2652P2 → ESP32 | `0x44 0x81` (AREQ), parsed in `handleFrame()` |

`AF_DATA_REQUEST` payload (`ZigbeeManager.cpp:56–71`): `destination` (uint16 LE),
destination endpoint **0x01**, source endpoint **0x01**, cluster **0x0001** (uint16 LE),
`transId` (counter incremented per frame), `options = 0x00`, `radius = 10`,
`len`, `data[len]`. Data length is capped at **110 bytes** by `send()`.

`AF_INCOMING_MSG` parsing (exact offsets of payload, which starts after
`CMD0`/`CMD1`):

| Offset | Field |
|--------|-------|
| 0–1 | `groupId` |
| 2–3 | `clusterId` |
| 4–5 | `srcAddr` (uint16 LE) → `lastSrc()` |
| 6 | `srcEndpoint` |
| 7 | `dstEndpoint` |
| 8 | `wasBroadcast` |
| 9 | `linkQuality` |
| 10 | `securityUse` |
| 11–14 | `timestamp` |
| 15 | `transSeq` |
| 16 | `len` |
| 17… | `data` |

Only the **last message** is kept (`hasMessage_`): if two arrive before the API
reads, the first is lost. Buffers: `rxBuf_[256]` for the stream, `lastMsg_[128]`
for the message.

### 5.3 Standalone mode

The *standalone* mode mentioned in the spec (README §"Zigbee Network") **is not
implemented**: the firmware only does `SYS_RESET` and
`AF_DATA_REQUEST`/`AF_INCOMING_MSG`. No network commands (network formation,
*permit join*, *network steering*, `ZDO_STARTUP_FROM_APP`,
`ZB_WRITE_CONFIGURATION` of channel/PAN ID), no own coordinator, no device
enrollment. In practice the CC2652P2 must already be **flashed and joined to an
existing network** before connecting the ESP32.

⚠️ Neither does the **IPC monitoring of the co-processor** requested by the spec
exist (README §427: `IPC_TIMEOUT`, `COPROCESSOR_OFFLINE`, `COPROCESSOR_RESET`):
no heartbeat, no ACK, no missing-module detection. `ready_` only reflects that
`Serial1.begin()` was called.

## 6. Outbound publishers

| Publisher | Id | Configuration | Destination |
|-----------|----|---------------|-------------|
| HTTP webhook | `"webhook"` | `publishers.webhook_url` | `POST` JSON to a URL |
| MQTT | `"mqtt"` | `publishers.mqtt_host/port/topic/user/pass` | MQTT broker (QoS 0, retain false) |

Both consume the **Canonical Measurement Model** every **10 s** (task
`sensors.read`) and this is the only **outbound** path to external services.
Payload details, timeout, and limitations are in
[MQTT-y-WebSocket](MQTT-y-WebSocket.md).

❌ **No cloud publishers implemented** (ThingSpeak, Windy, etc.): the
`Publisher` interface (`include/core/publishers/Publisher.hpp`) is designed to
add them; the Base runtime registers `webhook` and `mqtt`, while SEMA's weather
publishers require explicit registration.

## 7. Relationship with the "Central Server"

The Central Server is **outside the scope of this firmware**: there is no HTTP/MQTT
client that connects to it, no message queue, no retries, no *store-and-forward*
storage. The only things in the code are:

| Element | Where | What it actually does |
|---------|-------|----------------------|
| `security.server_key` | `ConfigManager.hpp:60` | Key the Central Server would use to authenticate **against** SEMA. In `authorized()` it is a valid credential like `X-API-Key` |
| `SEMA_PROTOCOL_VERSION = 1` | `include/core/Version.hpp` | Protocol version constant; reported in `GET /api/v1/system` (`protocol`) and at boot over serial |
| `security.api_key` | idem | Local web key |
| `security.extra_keys` | idem | JSON `{"nombre":"clave"}` of additional revocable keys |

⚠️ **`server_key` is NOT restricted**: since `webAuthed()` = `sessionAuthorized() ||
authorized()`, presenting `server_key` in `X-API-Key` enables **all** write routes
(`PUT /api/v1/config`, `POST /api/v1/security/keys`, `POST
/api/v1/restart`, …).
The code comment says "risky config, via API": today the Central Server key has
the same permissions as the web key.

❌ **Not implemented:** registration/enrollment against the Central Server,
*provisioning*, aggregated telemetry, remote commands, remote config update, message
ACK, runtime-negotiated `SEMA_PROTOCOL_VERSION` (it is a compile-time constant),
and any form of mutual authentication. It is a future integration point, not a
current feature.

## 8. Pending items and limitations

| Topic | Status |
|-------|--------|
| Periodic polling of Modbus/CAN/LoRa/Zigbee | ❌ Only on-demand via HTTP |
| Modbus write (coils/registers) · multiple slaves | ❌ Not implemented |
| CAN filters and masks · listen-only · bus-off recovery | ❌ Not implemented (`ACCEPT_ALL`) |
| CAN error counters/state | ❌ Not exposed |
| LoRa: CRC, preamble, addressing, RSSI/SNR, ACK, continuous RX | ❌ Not implemented |
| Zigbee: network formation, *permit join*, standalone coordinator | ❌ Not implemented |
| Co-processor IPC monitoring (heartbeat/timeout) | ❌ Not implemented |
| MAX14830 / SC18IS602B driver | ❌ Only type and CS are configured: `uart`/`uart_port`/`bus` are saved but **no driver uses them** |
| Shift registers (74HC595/74HC165) | ⚠️ Beta: `SEMA_USE_SHIFT=0` on all boards |
| Central Server client | ❌ Not implemented (only `server_key` + `SEMA_PROTOCOL_VERSION`) |
| Hot apply of buses from `/config/buses` | ⚠️ Requires manual restart |

---

## See also

- [API-REST](API-REST.md) · [MQTT and WebSocket](MQTT-y-WebSocket.md) · [Connectivity and Network](Conectividad-y-red.md)
- [Buses and Peripherals](Buses-y-perifericos.md) · [I/O Expanders](Expansores-de-entrada-salida.md) · [Hardware and Connections](Hardware-y-Conexiones.md)
- [Configuration](Configuracion.md) · [Configuration Reference](Referencia-configuracion.md) · [Security](Seguridad.md)
- [Identity and States](Identidad-y-estados.md) · [Future](Futuro.md) · [Improvements and Roadmap](Mejoras-y-roadmap.md)
