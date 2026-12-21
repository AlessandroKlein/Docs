---
tags:
  - sema
  - hardware
  - buses
---

# Buses and peripherals

> **Type:** Reference | **Status:** Stable | **Date:** 2026-10-08 | **Firmware:** v1.117.0

How each SEMA bus (I²C, SPI, UART, 1-Wire, ADC, PCNT, RS485/Modbus,
CAN/TWAI, Ethernet, LoRa and Zigbee) is implemented, which JSON keys configure it, what ESP32 resources it consumes, what limits it has and what is missing. Verified against `include/hw/HwProfile.hpp`, `include/core/ConfigManager.hpp`, `src/core/ConfigManager.cpp`, `src/core/SemaCore.cpp`, the `*Manager.cpp` for each bus and `src/core/web/HttpServer.cpp`.

> Electrical values marked **(datasheet)** come from the manufacturer's datasheet; the SEMA repository does not declare them. Everything else comes from the code.

## 1. Bus map

```text
ESP32
├── I2C0 "Wire" (compartido) ........ SDA/SCL (default 21/22) → 15 drivers de sensor,
│                                     ADS1115, MCP23017, AS3935
├── SPI (Arduino: VSPI en WROOM / FSPI en S3)
│   ├── CS LoRa .... 10 (SX1262 por RadioLib)
│   ├── CS microSD .. 4  (SD.begin)
│   └── MOSI/SCK .... 74HC595/74HC165 (bit-banged, latch propio)
├── SPI host dedicado (solo S3) ..... W5500: SCK 18, MISO 19, MOSI 21, CS 5
├── UART0 "Serial" .. consola 115200
├── UART1 "Serial1" . Zigbee ZNP (CC2652P2)
├── UART2 "Serial2" . Modbus RTU  **o** PMS5003 (nunca los dos)
├── 1-Wire .......... DS18B20 (un pin, N sondas por ROM)
├── ADC1 ............ veleta, batería, CO, solar (ADC2 no convive con Wi-Fi)
├── PCNT ............ anemómetro, pluviómetro (una sola unidad: PCNT_UNIT_0)
├── TWAI ............ CAN 2.0 (125k/250k/500k/1M)
├── TCP :502 ........ Modbus TCP (servidor, sockets lwIP)
├── UDP :47808 ...... BACnet/IP (servidor, sockets lwIP)
└── EMAC + RMII ..... LAN8720A (solo ESP32 clásico y WROOM-32U)
```

## 2. I²C

| Aspect | Detail |
|--------|--------|
| Pins | `i2c_sda` = 21, `i2c_scl` = 22 (`Config.i2cSda/i2cScl`, `ConfigManager.hpp:235`) |
| Actual initialization | `Wire.begin(SEMA_PIN_I2C_SDA, SEMA_PIN_I2C_SCL)` in `src/core/SemaCore.cpp:112`: uses macros from `BoardProfile.hpp` (21/22), **not** the config |
| Object | A single `Wire` (I2C0); each I²C driver calls `Wire.begin(sda_, scl_)` again with the pins from its `SensorSpec` |
| Scan | `I2cScanner::scan()` scans 1..126 at startup and publishes `address` + `model` in `GET /api/v1/diagnostics → i2c_devices` |
| Web configuration | Page `/config/sensors`, «Bus pins» block → `POST /api/v1/config/buses` with `i2c_sda` / `i2c_scl` (web reboots the device after saving) |
| Clock | Not configurable: uses the `Wire` library default (100 kHz nominal) |
| Pull-ups | SEMA does not enable internal pull-ups: **external 4.7 kΩ to 3.3 V** are required on SDA and SCL (datasheet) |

### 2.1 I²C addresses

| Device | Address used by driver | Source |
|--------|------------------------|--------|
| BME280 | 0x76 or 0x77 | `Bme280Sensor.cpp:19` (`begin(0x76) \|\| begin(0x77)`) |
| BMP280 | 0x76 | `Bmp280Sensor.cpp:19` |
| SHT31 | 0x44 | `Sht31Sensor.cpp:19` |
| SHT40 | library default (0x44) | `Sht40Sensor.cpp:19` |
| AHT20 | library default (0x38) | `Aht20Sensor.cpp:19` |
| BH1750 | 0x23 | `Bh1750Sensor.cpp:7` |
| VEML6075 | library default (0x10) | `Veml6075Sensor.cpp:19` |
| SCD30 | library default (0x61) | `Scd30Sensor.cpp:19` |
| SGP30 | library default (0x58) | `Sgp30Sensor.cpp:19` |
| ADS1115 | 0x48 (`begin()` without address) | `Ads1115Sensor.cpp:22` |
| AS3935 | 0x03 | `As3935Sensor.cpp:8` |
| MCP23017 | `gpio[].expander_addr` (0x20-0x27) | `GpioManager.cpp:26` |

> ⚠️ **JSON `address` is not used.** The web «ID» selector writes `sensors[].address`, but `SensorFactory::create()` only passes `sda`/`scl` to the drivers (`src/core/sensors/SensorFactory.cpp`): the address is hardcoded in the driver. With two identical sensors on the same bus (e.g. two SHT31) there is no way to distinguish them.

### 2.2 Automatic detection

`I2cScanner::modelForAddress()` (`src/core/sensors/I2cScanner.cpp:21-37`) suggests: `0x23 BH1750` · `0x38/0x39 AHT20` · `0x40 SHT31/HTU21D` · `0x44/0x45 SHT40/SHT3x` · `0x5C AM2320` · `0x61 SCD30` · `0x62 SCD40/SCD41` · `0x68 MPU6050/DS3231` · `0x76/0x77 BME280/BMP280` · any other address → empty string («unknown»).

## 3. SPI

SEMA intentionally uses **two distinct SPI hosts** (`HwProfile.hpp:93-137`):

| Host | Environment | SCK | MISO | MOSI | Usage | Driver |
|------|-------------|-----|------|------|-------|--------|
| Arduino SPI (VSPI on WROOM/WROOM-32U, FSPI on S3) | devkit-v1 and wroom-32u | 14 | 12 | 15 | LoRa, microSD, shift registers | RadioLib / `SD` / `shiftOut`-`shiftIn` |
| Arduino SPI (FSPI) | S3 | 12 | 13 | 11 | LoRa, microSD, shift registers | RadioLib / `SD` |
| SPI3 (host 2) | S3 | 18 | 19 | 21 | W5500 | `esp_eth` (ESP-IDF) |
| SPI2 (host 1) | WROOM/WROOM-32U | 14 | 12 | 13 | W5500 | Not used (those boards have native MAC) |

- Initialization: `SPI.begin(SEMA_SPI_SCK, SEMA_SPI_MISO, SEMA_SPI_MOSI)` once in `SemaCore.cpp:128-131`, under `#if SEMA_USE_LORA || SEMA_USE_ETHERNET`.
- **Chip-select** lines are per-device: LoRa `SEMA_CS_LORA` = 10, microSD `SEMA_PIN_SD_CS` = 4, W5500 `SEMA_CS_ETHERNET_W5500` = 5.
- The W5500 runs at **20 MHz**, mode 0, `command_bits=16`, `address_bits=8`, `queue_size=20` (`EthernetManager.cpp:58-64`).
- **No mutex or bus arbitration**: microSD and LoRa share MOSI/MISO/SCK and each library handles its CS. An ongoing history write can interleave with a LoRa reception; the firmware does not serialize it.
- The 74HC595/165 do not use `SPI`: they reuse MOSI/SCK as bit-bang with `shiftOut`/`shiftIn` (see [I/O Expanders](Expansores-de-entrada-salida.md)).

### 3.1 microSD (history)

| Aspect | Detail |
|--------|--------|
| JSON key | `storage.sd_enabled` (bool), `storage.sd_cs` (default 4) |
| Driver | `SD.begin(csPin)` on the default SPI bus (`HistoryStore.cpp:38-40`) |
| Condition | Only mounted if `storage.sd_enabled` is `true` (`SemaCore.cpp:84-89`) |
| Status | `GET /api/v1/system → sd_enabled`, `history_available` (`history.sdEnabled()`) |
| Without SD | With `storage.backend=littlefs` or `flash`, history is kept in internal memory; only the `sd` backend stops writing if the card is not available |

## 4. UART

| Port | Peripheral | Baud rate | Pins (keys) | Notes |
|------|------------|-----------|-------------|-------|
| UART0 | `Serial` (console) | 115200 (`SemaCore.cpp:47`) | 1 / 3 | Boot log and diagnostic `Serial.printf` |
| UART1 | `Serial1` (Zigbee ZNP) | `zigbee.baud` = 115200 | `zigbee.rx` / `zigbee.tx` | `ZigbeeManager.cpp:20` |
| UART2 | `Serial2` | `modbus.baud` = 9600 (Modbus) or 9600 fixed (PMS5003) | `modbus.rx`/`modbus.tx` or `sensors[].rx`/`tx` | **Shared: Modbus and PMS5003 cannot coexist** |

- The native UART implementation is limited to `Serial1` (Zigbee) and `Serial2` (Modbus / PMS5003). The only other UART sensor in the catalog is the PMS5003.
- **MAX14830**: 4-UART expander over SPI. Base 0.14.1 includes `Max14830Manager`; the consumer selects CS and port, and the corresponding driver must consume `bus`/`uart`/`uart_port` to use it (see [I/O Expanders](Expansores-de-entrada-salida.md)).

## 5. 1-Wire

| Aspect | Detail |
|--------|--------|
| JSON key | `sensors[model=DS18B20].pin` (single pin for the whole bus) |
| Default | 4 (`SEMA_PIN_ONEWIRE`, `BoardProfile.hpp:34`) |
| Driver | `OneWire` + `DallasTemperature` (`Ds18b20Sensor.cpp:43-46`) |
| Multiple sensors | Yes: each catalog entry carries its `rom` (16 hex) or empty for autodetection |
| Resolution/parasitic | Firmware does not change resolution or parasitic mode: uses library defaults |
| Pull-up | **4.7 kΩ to 3.3 V** between DQ and VDD (README §12 requires it; `SemaCore.cpp:286` comments it) |
| Conflict | Pin 4 is also default `sd_cs` and `can.rx` in the fixed profile |

## 6. Internal ADC

| Aspect | Detail |
|--------|--------|
| JSON keys | `sensors[model=ADC\|CO\|SOLAR].pin`, `system.wind_direction_pin`, `system.wind_rpull` |
| Resolution | 12 bits: `analogReadResolution(12)` in `AdcSensor::begin()` |
| Scale | `valor = raw × scale + offset`, with `scale` and `offset` per sensor (JSON) |
| Battery (fixed catalog) | GPIO34, **11:1** divider for 12 V, scale `3,3 × 11 / 4095` (`SemaCore.cpp:290`) |
| Wind vane | `system.wind_direction_pin` (0 = disabled), direct `analogRead` in `DerivedCalculator.cpp:218-219` and `HttpServer.cpp:2214` |
| Wind vane network | 8 resistors (`system.wind_resistors`, N/NE/E/SE/S/SW/W/NW) + pull-up `system.wind_rpull` = 10,000 Ω |
| Real limit | With Wi-Fi active **only ADC1 works (GPIO32-39 on classic ESP32, GPIO1-10 on S3)**; ADC2 is taken by the radio |

## 7. PCNT (pulse counter)

| Aspect | Detail |
|--------|--------|
| JSON key | `sensors[model=PCNT].pin`, plus `channel` (`wind_speed`, `rain`) and `scale` |
| Unit | `PCNT_UNIT_0` / `PCNT_CHANNEL_0` **hardcoded** (`PcntSensor.cpp:27-28`) |
| Mode | Counts on rising edge, `PCNT_COUNT_INC`, no control pin |
| Range | `counter_l_lim = 0`, `counter_h_lim = 32767`; read and cleared each cycle (10 s) |
| Limit | Two simultaneous PCNT sensors (anemometer + rain gauge) reconfigure the same unit: the last `begin()` wins |

## 8. RS485 / Modbus RTU

| Aspect | Detail |
|--------|--------|
| JSON keys | `modbus{enabled,rx,tx,de_re,uart,uart_port,baud,slave_id,register,count,transceiver}` |
| Defaults | `rx=16`, `tx=17`, `de_re=0`, `baud=9600`, `slave_id=1`, `register=0`, `count=4`, `transceiver=auto` |
| Role | **Master** of a single slave: `readHoldingRegisters(register, count)` (`ModbusManager.cpp:55`) |
| Library | `4-20ma/ModbusMaster@^2.0.1` |
| Transceiver | Enum `modbus.transceiver`: `MAX3485ED` · `SN65HVD75DR` · `TD501D485H` · `ADM2483BRWZ` (see [Enumerations and types](Enumeraciones-y-tipos.md) §11.8). Informational: same DE/RE control, only galvanic isolation differs |
| DE/RE control | If `de_re != 0` it is set to OUTPUT and toggled LOW→HIGH before transmit and HIGH→LOW after (`preTransmission`/`postTransmission`) |
| Read | `GET /api/v1/modbus` → `{ready, result, values[]}` (no authentication); `result` is the raw ModbusMaster code |
| Web config | Page `/config/sensors`, «Bus pins» block; `POST /api/v1/config/buses` accepts `enabled/rx/tx/de_re/uart/uart_port`; `baud/slave_id/register/count` only via `PUT /api/v1/config` |
| Limits | One slave, holding registers only, `count` per ModbusMaster buffer (max 125 registers per Modbus frame); no write support |

## 9. CAN / TWAI

| Aspect | Detail |
|--------|--------|
| JSON keys | `can{enabled,tx,rx,speed,transceiver,rs}` |
| Defaults | `tx=5`, `rx=4`, `speed=500000`, `transceiver=auto`, `rs=0` |
| Supported speeds | 125,000 · 250,000 · 500,000 · 1,000,000 bps (`CanManager.cpp:12-19`); any other value falls back to 500 kbps |
| Mode | `TWAI_MODE_NORMAL`, `ACCEPT_ALL` filter, no listen-only mode or ID filters |
| RS pin | If `rs != 0` it is set to `OUTPUT` and left `HIGH` (normal mode, standby disabled) in `CanManager::apply()`; `0` = no control |
| Endpoints | `GET /api/v1/can` (receives one frame, timeout 0), `POST /api/v1/can` (`{id,extd,data[]}`, max 8 bytes, timeout 1000 ms) |
| Requires | External 3.3 V transceiver — enum `can.transceiver`: `SN65HVD233DR` / `SN65HVD234DR` (RS = standby) — + 120 Ω termination at bus ends (datasheet) |
| Web config | `POST /api/v1/config/buses` accepts `can{enabled,tx,rx}`; `speed` only via `PUT /api/v1/config` |

## 10. Ethernet

Two mutually exclusive paths at compile time (`EthernetManager.cpp:13-22`):

| Board | Chip | Physical layer | Driver | `SEMA_NATIVE_ETH` |
|-------|------|----------------|--------|-------------------|
| `esp32doit-devkit-v1`, `esp32-wroom-32u` | Native EMAC MAC | LAN8720A over RMII | `ETH.h` (Arduino, lwIP) | 1 |
| `esp32-s3-devkitc-1` | no MAC | W5500 over SPI | `esp_eth` (ESP-IDF, lwIP) | 0 |

### 10.1 LAN8720A (RMII)

| Aspect | Detail |
|--------|--------|
| Fixed EMAC pins | TXD0=19 · TXD1=22 · TX_EN=21 · RXD0=25 · RXD1=26 · CRS_DV=27 · RX_ER=13 |
| Configurable pins | `ethernet.mdc` (23), `ethernet.mdio` (18), `ethernet.phy_addr` (1), `ethernet.power` (-1) |
| Clock | 50 MHz entering via **GPIO0** (`ETH_CLOCK_GPIO0_IN`, `EthernetManager.cpp:39-40`) |
| Reservation | With `ethernet.enabled=true` the firmware reserves the 10 RMII pins (`HttpServer.cpp:1434-1443`) |
| Status | `GET /api/v1/network → ethernet{enabled,connected,ip}` |

### 10.2 W5500 (SPI)

| Aspect | Detail |
|--------|--------|
| JSON keys | `ethernet{enabled,mdc,mdio,phy_addr,power,cs,rst,irq,sck,miso,mosi}` (via web only `enabled` and `cs`) |
| Defaults | `cs=5`, `rst=-1`, `irq=4`, `phy_addr=1` |
| Sequence | `spi_bus_initialize(SPI3_HOST)` → `spi_bus_add_device` (20 MHz, mode 0) → `esp_eth_mac_new_w5500` → `esp_eth_phy_new_w5500` → `esp_eth_driver_install` → `esp_netif_new` + `esp_eth_set_default_handlers` + `esp_netif_attach` → `esp_eth_start` (DHCP) |
| DHCP | Managed by lwIP, no maintenance in `loop()` |

## 11. LoRa (SX1262)

| Aspect | Detail |
|--------|--------|
| JSON keys | `lora{enabled,cs,rst,dio1,busy,frequency,bandwidth,spreading,coding_rate,tx_power}` |
| Module | Silicontra **SX1262PATR8-GC** (`ConfigManager.hpp:172`) |
| Defaults | `cs=10`, `rst=14` (web) / `32` (parsing), `dio1=26`, `busy=27`, `frequency=915 MHz`, `bandwidth=125 kHz`, `spreading=7`, `codingRate=5` (4/5), `txPower=14 dBm` |
| Driver | RadioLib 6.x: `Module(cs, dio1, rst, busy)` + `SX1262::begin(...)` with private sync word, and `startReceive()` at the end |
| Bus | Arduino SPI (14/12/15 on WROOM; 12/13/11 on S3); CS 10 |
| Endpoints | `GET /api/v1/lora` (attempts to receive up to 64 bytes), `POST /api/v1/lora` (`{data:[...]}`, max 64 bytes) |
| Limits | No CRC, sync word, preamble or mode configuration; single blocking `transmit` call per send; no CAD |
| Reservations | In the fixed profile `esp32-wroom-32u`, `dio1=26` and `busy=27` clash with RMII RXD1/CRS_DV |

## 12. Zigbee (CC2652P2 / ZNP)

| Aspect | Detail |
|--------|--------|
| JSON keys | `zigbee{enabled,rx,tx,uart,uart_port,baud}` |
| Module | **RF-BM-2652P2** (CC2652P2) with ZNP firmware (`ConfigManager.hpp:186`) |
| Defaults | `rx=16` (header) / `18` (parsing+web), `tx=17` (header) / `19` (parsing+web), `baud=115200` |
| Port | `Serial1`, 8N1 |
| Frame | ZNP: `SOF(0xFE) LEN CMD0 CMD1 payload FCS` with FCS = XOR of LEN, CMD0, CMD1 and payload |
| Commands | `SYS_RESET` (0x4100) at startup; `AF_DATA_REQUEST` (0x2401) to send; `AF_INCOMING_MSG` (0x4481) to receive |
| Endpoints | `GET /api/v1/zigbee` → `{ready,received,src,data[]}` (max 128 bytes), `POST /api/v1/zigbee` (`{destination,data[]}`, max 110 bytes) |
| Limits | Send to a single fixed endpoint/cluster (src/dst endpoint 1, cluster 0x0001), no own coordinator: the module must already be in a network |
| Reservations | 18/19 are RMII MDIO/TXD0 on WROOM and the W5500 SPI host on S3: Zigbee and Ethernet are mutually exclusive with defaults |

## 13. Modbus TCP (server)

| Aspect | Detail |
|--------|--------|
| Flag | `SEMA_USE_MODBUS_TCP` (default **OFF**, `board_config.h`) |
| JSON keys | `modbus_tcp{enabled,port,unit_id}` |
| Defaults | `enabled=false`, `port=502`, `unit_id=1` |
| Role | **Server** Modbus TCP (slave), unlike `modbus` which is RTU master |
| Transport | Raw lwIP sockets on `INADDR_ANY:502`, non-blocking; transport-agnostic (Ethernet and WiFi, not coupled to `WiFiServer`/`EthernetServer`) |
| Registers | **64 holding registers** (`kHoldingCount`) mapped to measurements: `uint16` big-endian ×100, clamped to `[-32768, 32767]`; **64 coils** (`kCoilCount`) from GPIOs in input mode |
| Functions | `0x01` Read Coils · `0x03` Read Holding · `0x05` Write Single Coil · `0x06` Write Single Register |
| Read | `GET /api/v1/modbus_tcp` → `{ready,enabled,port,unit_id,holding_count,coil_count}` |
| Web config | `POST /api/v1/config/buses` accepts `modbus_tcp{enabled,port,unit_id}` |

## 14. BACnet/IP (server)

| Aspect | Detail |
|--------|--------|
| Flag | `SEMA_USE_BACNET` (default **OFF**, `board_config.h`) |
| JSON keys | `bacnet{enabled,device_instance,network_number,udp_port}` |
| Defaults | `enabled=false`, `device_instance=1000`, `network_number=0`, `udp_port=47808` |
| Role | BACnet **server** device, minimal and self-contained |
| Transport | Raw UDP lwIP, port **47808** (BAC0) |
| Objects | **Device** (configurable instance), **Analog Input** (measurements → standard BACnet units), **Binary Input** (input GPIO, `GPIO%u`) |
| Limits | Up to 32 analog inputs and 32 binary inputs (`kMaxAnalog`/`kMaxBinary`); APDU ≤ 1476 bytes (`kMaxApdu`) |
| Services | Who-Is → I-Am and ReadProperty → ComplexAck |
| Units | Mapping to BACnet units: °C=62, °F=64, hPa=57, W/m²=50, lux=36, mm=32, m/s=66, °=60, V=5, km=35, ppm=96, ppb=97, %=29 (humidity) / 98; no obvious unit → 95 (No Units) |
| Read | `GET /api/v1/bacnet` → `{ready,enabled,device_instance,network_number,udp_port,analog_count,binary_count}` |
| Web config | `POST /api/v1/config/buses` accepts `bacnet{enabled,device_instance,network_number,udp_port}` |
| Note | **No GPL dependency**: the `vitaly.ruhl/ESP32 BACnet Stack` library is client-only (no server); the server was implemented self-contained over UDP lwIP |

## 15. ESP-NOW Mesh (Phase 2a)
| Aspect | Detail |
|--------|--------|
| Flag | `SEMA_USE_MESH_ESPNOW` (default **OFF**, `board_config.h`; enabled in `esp32doit-devkit-v1`) |
| JSON keys | `mesh{enabled,role,channel,send_interval,peer_macs[]}` (up to 16 MACs) |
| Defaults | `enabled=false`, `role=0` (off), channel 1–14 configurable |
| Roles | `0`=off · `1`=master · `2`=slave |
| Transport | ESP-NOW over 2.4 GHz WiFi, connectionless; peers by MAC + broadcast `FF:FF:FF:FF:FF:FF` |
| Frame | 250 B (`ESP_NOW_MAX_DATA_LEN`) |
| Header | 12 B: magic `0x53 0x4D` ("SM") · version 1 · type · source MAC 6 B · seq 1 B · payloadLen 1 B |
| Payload | max 238 B |
| Types | `0x01` ANNOUNCE (slave announces) · `0x02` SENSOR_DATA · `0x03` COMMAND · `0x04` ACK · `0x05` HEARTBEAT |
| Read | `GET /api/v1/mesh` → state (`enabled`, `role`, channel, peers, packets sent/received, errors) |
| Web config | `POST /api/v1/config/buses` accepts `mesh{enabled,role,channel,send_interval,peer_macs[]}` |
| Delta | +26.8 KB flash / +2.6 KB RAM |

## 16. Shared resources and limits

| Resource | Used by | Practical consequence |
|----------|---------|----------------------|
| `Wire` (I2C0) | 12 I²C drivers + ADS1115 + MCP23017 | Effective pins = those of the last `begin()`; no per-device `address` |
| `Serial2` | Modbus and PMS5003 | Mutually exclusive |
| `PCNT_UNIT_0` | Anemometer and rain gauge | Mutually exclusive (or mixed reading) |
| Arduino SPI bus | LoRa, microSD, shift registers | No mutex: order depends on tasks |
| SPI3 (S3) | W5500 | Separated from Arduino SPI on purpose (`HwProfile.hpp:126-137`) |
| GPIO0 | RMII REF_CLK / BOOT button / `modbus.de_re` fixed on 32U | Triple use depending on board |
| GPIO4 | 1-Wire default, `sd_cs`, `can.rx`, `ethernet.irq` (S3) | Quadruple use: must choose |
| GPIO5 | `can.tx`, `SEMA_CS_ETHERNET_W5500`, `mcp23s17_cs` in demo | Choose according to active bus |

## 17. Connection sheets

RS-485 transceivers (`MAX3485ED`, `SN65HVD75DR`, `TD501D485H`, `ADM2483BRWZ`) and CAN
(`SN65HVD233DR`, `SN65HVD234DR`) are selected with the `modbus.transceiver` / `can.transceiver`
enums ([Enumerations and types](Enumeraciones-y-tipos.md) §11.8). Here the two most common RS-485 are documented.

### 17.1 LAN8720A (Ethernet RMII PHY)

| Element | Value / Detail |
|---------|----------------|
| Interface | RMII to ESP32 EMAC (MDC/MDIO for management; PHY addr 1) |
| Voltage | 3.3 V (datasheet); RMII levels 3.3 V |
| Termination | 49.9 Ω on TX pair and RX pair toward RJ45 with transformer (datasheet); PHYAD0 strap for address 1 |
| Capacitor | 100 nF per power pin + 10 µF bulk (datasheet) |
| Connection | MDC→GPIO23 · MDIO→GPIO18 · TXD0→GPIO19 · TXD1→GPIO22 · TX_EN→GPIO21 · RXD0→GPIO25 · RXD1→GPIO26 · CRS_DV→GPIO27 · RX_ER→GPIO13 · REF_CLK 50 MHz→GPIO0 · `ethernet.power` = -1 (no power control) |
| Notes | 50 MHz clock must come from PHY or external oscillator; SEMA does not control PHY reset |

### 17.2 W5500 (Ethernet SPI)

| Element | Value / Detail |
|---------|----------------|
| Interface | SPI, mode 0, 20 MHz, dedicated CS |
| Voltage | 3.3 V (datasheet) |
| Termination | 49.9 Ω on TX±/RX± toward RJ45 with magnetics; 10 kΩ pull-up on `/RST` if external reset used (datasheet) |
| Capacitor | 100 nF per supply + 10 µF bulk; 25 MHz crystal with 2 × 22 pF (datasheet) |
| Connection | SCK→GPIO18 · MISO→GPIO19 · MOSI→GPIO21 · CS→GPIO5 · IRQ→GPIO4 · RST = -1 |
| Notes | Only boards without native MAC (S3). Host SPI3 must be distinct from RadioLib SPI |

### 17.3 SX1262 (LoRa, SX1262PATR8-GC module)

| Element | Value / Detail |
|---------|----------------|
| Interface | SPI (Arduino bus) + CS/RST/DIO1/BUSY |
| Voltage | 3.3 V (datasheet); module does not tolerate 5 V on control lines |
| Resistor | None required on board; antenna must present 50 Ω (datasheet) |
| Capacitor | 100 nF + 10 µF near power pin (datasheet); TX peaks up to ~120 mA |
| Connection | SCK→14 · MISO→12 · MOSI→15 · CS→10 · RST→14 (web) / 32 · DIO1→26 · BUSY→27 (WROOM). On S3: SCK→12, MISO→13, MOSI→11 |
| Notes | `dio1=26` and `busy=27` **are not valid on ESP32-S3** (internal flash SPI) |

### 17.4 RF-BM-2652P2 (Zigbee / ZNP)

| Element | Value / Detail |
|---------|----------------|
| Interface | UART 115200 8N1 (`Serial1`) |
| Voltage | 3.3 V (datasheet) |
| Resistor | No mandatory resistors; module includes its antenna/balun |
| Capacitor | 100 nF + 10 µF decoupling (datasheet); considerable TX peaks |
| Connection | Module RX←ESP32 TX (GPIO19 default) · Module TX→ESP32 RX (GPIO18 default) · Common GND |
| Notes | 802.15.4 **is not** provided by the ESP32: it is provided by this external module. `Capability::Ieee802154` is never declared in firmware |

### 17.5 TD501D485H (isolated RS485 transceiver)

| Element | Value / Detail |
|---------|----------------|
| Interface | UART (`Serial2`) + DE/RE control |
| Voltage | Isolated 5 V module on logic side (verify module datasheet): ESP32 logic is 3.3 V |
| Resistor | 120 Ω termination at RS485 bus ends (datasheet); fail-safe biasing (pull-up/pull-down) if bus left without master |
| Capacitor | 100 nF + 10 µF on module supply (datasheet) |
| Connection | Module RXD←GPIO17 (ESP32 TX) · Module TXD→GPIO16 (ESP32 RX) · DE/RE→`modbus.de_re` (0 = no control) |
| Notes | Galvanic isolation ≥ 2.5 kV (datasheet); with `de_re = 0` module must self-direct or stay always in TX |

### 17.6 SN65HVD75DR (non-isolated RS485 transceiver)

| Element | Value / Detail |
|---------|----------------|
| Interface | UART (`Serial2`) + active-high DE/RE |
| Voltage | 3.0-3.6 V; 3.3 V logic compatible (datasheet) |
| Resistor | 120 Ω termination at ends; pull-up/pull-down biasing (datasheet) |
| Capacitor | 100 nF decoupling (datasheet) |
| Connection | RO→GPIO16 · DI→GPIO17 · DE and /RE tied to `modbus.de_re` (or to VCC if not controlled) |
| Notes | Selectable with `modbus.transceiver` enum; shares same DE/RE switching code as isolated one |

### 17.7 microSD (SPI)

| Element | Value / Detail |
|---------|----------------|
| Interface | SPI (Arduino bus) + CS |
| Voltage | 3.3 V; modules with regulator and level-shifter accept 5 V, direct socket **does not** |
| Resistor | 10 kΩ pull-up on CS and bus lines if module lacks them (datasheet) |
| Capacitor | 100 nF + 10 µF near socket (datasheet) |
| Connection | CS→GPIO4 · SCK→GPIO14 · MISO→GPIO12 · MOSI→GPIO15 (WROOM/WROOM-32U); on S3 CS→4, SCK→12, MISO→13, MOSI→11 |
| Notes | Default CS (4) shares pin with default 1-Wire and with `can.rx` |

---

## See also

- [Pin Guide](Guia-de-pines.md) · [I/O Expanders](Expansores-de-entrada-salida.md) · [Compatibility](Compatibilidad.md)
- [Hardware and Connections](Hardware-y-Conexiones.md) · [Sensors](Sensores.md) · [Actuators and Outputs](Actuadores-y-Salidas.md)
- [Connectivity and Network](Conectividad-y-red.md) · [Remote Communications](Comunicaciones-remotas.md) · [Configuration Reference](Referencia-configuracion.md)
