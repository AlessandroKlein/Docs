---
tags:
  - sema
  - desarrollo
---

# Compilación y flasheo

> **Tipo:** Guía | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0  
> **ESP32-Base:** v0.14.1

## 1. Requisitos

- PlatformIO con plataforma `espressif32` y framework Arduino.
- Python para las herramientas de PlatformIO.
- USB y driver CP2102/CH340 solo para carga o ejecución en placa.
- GitHub CLI (`gh`) para clonar y realizar operaciones GitHub.

```bash
gh repo clone AlessandroKlein/SEMA
cd SEMA
```

La dependencia de producción debe quedar fijada así:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

No uses `main`, una rama flotante ni `../ESP32-Base` en una configuración publicada.
`test_build_src = true` permite compilar el dominio en los suites; `src/main.cpp`
protege `setup()`/`loop()` con `#ifndef PIO_UNIT_TESTING`.

## 2. Los diez entornos

| Entorno | `SEMA_BOARD_ID` | Flash | Particiones | Configuración destacada |
|---|---|---:|---|---|
| `esp32doit-devkit-v1` | `esp32-wroom-4mb` | 4 MB | `partitions_4mb.csv` | LAN8720A, pines modulares |
| `esp32-s3-devkitc-1` | `esp32-s3-8mb` | 8 MB | `partitions_8mb.csv` | W5500, pines modulares |
| `esp32-c6-devkitc-1` | `esp32-c6-8mb` | 8 MB | `partitions_8mb.csv` | Ethernet/LoRa/Modbus/CAN/Zigbee off |
| `esp32-c3-devkitm-1` | `esp32-c3-4mb` | 4 MB | `partitions_4mb.csv` | Web/Ethernet off, ESP-NOW on, PCNT off |
| `esp32-s2-saola-1` | `esp32-s2-4mb` | 4 MB | `partitions_4mb.csv` | Web/Ethernet off, ESP-NOW on |
| `esp32-wroom-32u` | `esp32-wroom32u-16mb` | 16 MB | `partitions_16mb.csv` | Pines desde archivo |
| `demo` | `esp32-wroom-4mb` | 4 MB | `partitions_4mb.csv` | Hereda WROOM + `SEMA_DEMO=1` |
| `esp32-wroom-w5500` | `esp32-wroom-w5500` | 4 MB | `partitions_4mb.csv` | W5500 modular, CS=15 |
| `esp32-wroom-32u-32mb` | `esp32-wroom32u-32mb` | 32 MB | `partitions_32mb.csv` | Hereda WROOM-32U |
| `esp32-wroom-pcb-w5500` | `esp32-wroom-pcb-w5500` | 4 MB | `partitions_4mb.csv` | PCB fija, W5500 CS=5, IRQ=4, RST=14 |

Todos declaran `SEMA_FW_VERSION="1.117.0"`. `include/core/Version.hpp` exporta esa
identidad a `BASE_FW_VERSION`; Base 0.14.1 no debe aparecer como versión del firmware
SEMA.

## 3. Puente de flags

`include/hw/HwProfile.hpp` incluye `config_master.h`, resuelve los perfiles SEMA y solo
después traduce las macros a `BASE_*`. Entre las reglas:

- `BASE_USE_WEB` y `BASE_USE_ETHERNET` deben coincidir con sus equivalentes SEMA.
- `BASE_NATIVE_ETH=1` solo cuando `SEMA_NATIVE_ETH == 1`.
- `BASE_ETH_PHY_LAN8720A + BASE_ETH_PHY_W5500 == 1`.
- Los flags públicos `SEMA_USE_*` no cambian de nombre para los usuarios.

La selección W5500 se prueba compilando los perfiles correspondientes. No “corrijas”
pines strapping o compartidos de la PCB: sus excepciones están limitadas al perfil
explícito y documentadas en [PCB v1 correcciones](PCB-V1-CORRECCIONES.md).

## 4. Compilar

```bash
# Entorno por defecto
pio run -e esp32doit-devkit-v1

# Ejemplos de perfiles con restricciones diferentes
pio run -e esp32-c3-devkitm-1
pio run -e esp32-wroom-pcb-w5500
```

Matriz completa (el paralelismo se controla en el comando, no con `-j 1` en flags):

```bash
pio run -j 1 \
  -e esp32doit-devkit-v1 \
  -e esp32-s3-devkitc-1 \
  -e esp32-c6-devkitc-1 \
  -e esp32-c3-devkitm-1 \
  -e esp32-s2-saola-1 \
  -e esp32-wroom-32u \
  -e demo \
  -e esp32-wroom-w5500 \
  -e esp32-wroom-32u-32mb \
  -e esp32-wroom-pcb-w5500
```

La documentación no declara el resultado de esa matriz: debe registrarse solo después
de que el proceso termine. El binario de cada entorno queda en
`.pio/build/<entorno>/firmware.bin` y el filesystem, cuando se genera, en
`.pio/build/<entorno>/littlefs.bin`.

## 5. Compilar los tests sin ejecutarlos

```bash
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing
```

Los tres suites Arduino se encuentran en directorios aislados. En la migración se
verificó su compilación y enlazado. Sin un ESP32 conectado no se ejecutaron y no debe
interpretarse el comando anterior como una ejecución en hardware.

Con un WROOM conectado:

```bash
pio test -e esp32doit-devkit-v1
```

Los mensajes esperados en serial se detallan en [Pruebas y validación](Pruebas-y-validacion.md).

## 6. Flashear por USB

```bash
pio run -e esp32doit-devkit-v1 -t upload
pio run -e esp32doit-devkit-v1 -t upload --upload-port COM3
pio device monitor -b 115200
```

!!! danger "Borrado de flash"
    `pio run -e <entorno> -t erase` elimina configuración, eventos e histórico que estén
    en la memoria interna. Hacé backup antes y no lo uses como paso rutinario.

Después del arranque, verificá `GET /api/v1/system`: `firmware` debe ser `1.117.0` y
`board`, el identificador del entorno. La presencia de sensores y su estado real solo se
comprueba con el hardware correspondiente.

## 7. OTA

```bash
curl -X POST http://<ip>/api/v1/ota \
  -H "X-API-Key: <security.api_key>" \
  -H "X-SHA256: <sha256>" \
  -F "firmware=@.pio/build/esp32doit-devkit-v1/firmware.bin"
```

Si se usa firma, agregá `X-Signature: <base64-DER>` y configurá la clave pública PEM en
`security.otaPubKey`. El algoritmo implementado es ECDSA/P-256 sobre el hash del firmware.
Las particiones `app0`/`app1` y `otadata` proporcionan rollback del bootloader.

El artefacto debe coincidir con board, flash y tabla de particiones. `demo` no es un
target OTA. Los detalles de autenticación y verificación están en
[OTA y actualización](OTA-y-Actualizacion.md).

## 8. Particiones

| CSV | Flash | Uso |
|---|---:|---|
| `partitions_4mb.csv` | 4 MB | WROOM, C3, S2, W5500 y PCB |
| `partitions_8mb.csv` | 8 MB | S3 y C6 |
| `partitions_16mb.csv` | 16 MB | WROOM-32U |
| `partitions_32mb.csv` | 32 MB | WROOM-32U 32 MB |

Todas conservan NVS, `otadata`, dos aplicaciones y una partición de datos para LittleFS.
No reutilices valores de offsets de otra versión sin leer el CSV del entorno elegido.

## 9. Artefactos de release

Convención para los nueve entornos no demo:

```text
sema_1.117.0_<SEMA_BOARD_ID>.bin
sema_1.117.0_<SEMA_BOARD_ID>_littlefs.bin
```

El demo genera `sema_1.117.0_demo.bin`, pero no entra en `firmware_manifest.json` para
OTA. El manifiesto debe contener SHA-256 calculados de los archivos efectivamente
publicados. La generación y publicación de esos artefactos es una etapa de release; su
existencia no se presupone en esta página.

## 10. Problemas frecuentes

| Síntoma | Revisión |
|---|---|
| Base no encuentra `HwProfile.hpp` o `Version.hpp` | Confirmar `library.json` 0.14.1 con `build.flags = "-I$PROJECT_DIR/include"` y los headers en el `include/` del consumidor |
| El binario informa otra versión | Revisar `SEMA_FW_VERSION` en los diez entornos y el puente `BASE_FW_VERSION` |
| Web ausente en C3/S2 | Es intencional: `SEMA_USE_WEB=0` |
| PHY incorrecta o doble | Debe haber exactamente un selector `BASE_ETH_PHY_*` activo |
| Tests con entry points duplicados | Confirmar `#ifndef PIO_UNIT_TESTING` en `src/main.cpp` |
| `pio` no encontrado | Instalar PlatformIO Core y reabrir el terminal |

## Ver también

- [Guía de inicio](Guia-de-inicio.md) · [Pruebas y validación](Pruebas-y-validacion.md)
- [Compatibilidad de versiones](Compatibilidad-de-versiones.md)
- [Ethernet y build flags](ETHERNET-Y-BUILDFLAGS.md)
- [ESP32-Base: integración](../esp32-base/Integracion-consumidores.md)
