---
tags:
  - sema
  - pruebas
  - validacion
---

# Pruebas y validación

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-17 | **Firmware:** v1.117.0

## 1. Estado real de los tests

SEMA tiene **tres suites Arduino**, no un entorno `native` ni mocks del framework:

| Suite | Archivo | Qué cubre | Mensaje al completar en placa |
|---|---|---|---|
| DerivedCalculator | `test/test_derived_calculator/test_main.cpp` | Fórmulas, unidades, calidad y acumulados | `ALL TESTS PASSED` |
| ForecastEngine | `test/test_forecast/test_main.cpp` | Predicción por magnitud, horizontes y persistencia | `ALL FORECAST TESTS PASSED` |
| SemaSensorFactory | `test/test_sensor_factory/test_main.cpp` | Acepta ADC/PCNT y rechaza UNKNOWN | `ALL SENSOR FACTORY TESTS PASSED` |

`platformio.ini` define `test_build_src = true`. `src/main.cpp` excluye los entry points
con `#ifndef PIO_UNIT_TESTING`, de modo que el código de `src/` puede enlazarse con cada
runner.

El 2026-12-17 se ejecutaron los tres suites en un ESP32 WROOM conectado mediante el
puente Silicon Labs CP210x en `COM4`. Las capturas seriales directas a 115200 observaron:

- DerivedCalculator: **14/14**, con `=== ALL TESTS PASSED ===`.
- ForecastEngine: **13/13**, con `=== ALL FORECAST TESTS PASSED ===`.
- SemaSensorFactory: **3/3**, con `=== ALL SENSOR FACTORY TESTS PASSED ===`.

Estos son resultados de ejecución en hardware, distintos de la compilación/enlazado.
Los comandos de carga finalizaron con `124` después de `Testing...` por el runner no
Unity; los resultados anteriores provienen únicamente de los contadores y banners
seriales, no del estado de salida de PlatformIO.

## 2. Compilación de tests

```bash
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing
```

Este comando responde únicamente “¿compilan y enlazan?”. No carga firmware, no abre el
puerto serial y no prueba sensores físicos. La ejecución final recopiló y construyó los
tres suites, los marcó `SKIPPED` y reportó `0 test cases`. Después se reconstruyó el
firmware WROOM normal y se verificó nuevamente su identidad `1.117.0` /
`esp32-wroom-4mb`.

Para ejecutar con un WROOM conectado:

```bash
pio test -e esp32doit-devkit-v1
```

La ejecución debe confirmar por serial los tres mensajes de la tabla. Cualquier checklist
de hardware debe marcarse solo después de observar esa salida.

## 3. Prueba de regresión ADC/PCNT

`test_sensor_factory` construye `base::SensorSpec` y llama a
`SemaSensorFactory::instance().validateSpec(spec, &error)`:

- `model="ADC"`, habilitado y con pin válido → `true`.
- `model="PCNT"`, habilitado y con pin válido → `true`.
- `model="UNKNOWN"` → `false` y mensaje de error no vacío.

La factoría usa `SEMA_USE_SENSOR_ADC` y `SEMA_USE_SENSOR_PCNT`; ya no depende de
`displayName` para habilitar esos modelos. Esto evita que una etiqueta visual del catálogo
cambie la validación funcional.

## 4. Matriz de compilación

```bash
pio run -j 1 \
  -e esp32doit-devkit-v1 -e esp32-s3-devkitc-1 \
  -e esp32-c6-devkitc-1 -e esp32-c3-devkitm-1 \
  -e esp32-s2-saola-1 -e esp32-wroom-32u -e demo \
  -e esp32-wroom-w5500 -e esp32-wroom-32u-32mb \
  -e esp32-wroom-pcb-w5500
```

La matriz comprueba diez configuraciones, incluidos:

- C3/S2 con `SEMA_USE_WEB=0`, para detectar acoplamientos al servidor web.
- WROOM W5500, S3 W5500 y PCB W5500, para selección única de PHY y pines específicos.
- WROOM-32U 16/32 MB y sus tablas de particiones.
- `demo`, que hereda WROOM y agrega `SEMA_DEMO=1`.

La ejecución final terminó con `10 succeeded`, sin marcadores `[FAILED]`. Las diez
verificaciones V3 confirmaron `1.117.0`, ausencia de `0.14.1` y las identidades de board
exigidas; también confirmaron que `/api/v1/status` está ausente en C3/S2. El firmware
WROOM normal restaurado superó otra vez la identidad `esp32-wroom-4mb`.

## 5. Identidad del binario

Para el entorno PCB:

```bash
strings .pio/build/esp32-wroom-pcb-w5500/firmware.bin | grep -F '1.117.0'
strings .pio/build/esp32-wroom-pcb-w5500/firmware.bin | grep -F 'esp32-wroom-pcb-w5500'
```

Para WROOM modular se repite con `.pio/build/esp32doit-devkit-v1/firmware.bin` y
`esp32-wroom-4mb`. `0.14.1` identifica la librería en `library.json`, no el firmware SEMA.

En runtime, `GET /api/v1/system` debe exponer la misma versión y board. Esta comprobación
en dispositivo requiere hardware y se distingue de la búsqueda estática de strings.

## 6. Validaciones de integración estática

- No quedan `Forecast`, `DerivedEngine`, la copia SEMA de `EthernetManager` ni los
  generadores Unity eliminados como clases activas.
- `platformio.ini` no contiene una dependencia local `../ESP32-Base` en la configuración
  de producción ni versiones SEMA 1.115/1.116.
- `include/hw/HwProfile.hpp` exporta `BASE_USE_WEB` y `BASE_USE_ETHERNET` coherentes con
  `SEMA_USE_*` y contiene asserts de preprocesador para impedir divergencias.
- Base no publica `include/core/Version.hpp`, `include/hw/HwProfile.hpp` ni
  `include/config_master.h`: esos tres archivos pertenecen al consumidor.
- El paquete Base contiene `src/core/EthernetManager.cpp`.
- Los cuatro puentes `test_sema_bridge.cpp` (WROOM, C3, S2 y PCB/W5500) compilaron y sus
  ejecutables terminaron con `0`.
- El conflicto C3 intencional con `BASE_USE_WEB=1` falló con el diagnóstico
  `BASE_USE_WEB must match SEMA_USE_WEB`.
- La procedencia instalada es `ESP32-Base @ 0.14.1+sha.cd5854a`, requerida desde
  `git+https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1`.

Inspección del paquete Base desde su clone:

```bash
pio pkg pack . -o dist/ESP32-Base-0.14.1.tar.gz
```

La presencia/ausencia de archivos debe comprobarse dentro del tar generado.

## 7. Validaciones funcionales en runtime

Con hardware y los módulos correspondientes:

| Área | Comprobación |
|---|---|
| Configuración | `PUT /api/v1/config` válido persiste; esquema anterior migra; inválido hace rollback |
| Sensores | Los modelos habilitados aparecen online y los incompatibles informan error |
| Histórico | `storage.backend=littlefs/flash/sd` escribe en el backend elegido; `history.prune` aplica retención |
| RBAC | `viewer` no escribe, `operator` no ejecuta funciones admin, `admin` accede a OTA/restart |
| OTA | SHA-256 incorrecto se rechaza; con `otaPubKey`, una firma ECDSA inválida se rechaza |
| Energía | En `LowPower`/`UltraLowPower`, fuera de AP y con sensores, se observa sleep/wake por timer o lluvia |
| Red | LAN8720A y W5500 se prueban en sus perfiles, sin asumir que una build prueba el enlace físico |

Ninguna fila se considera ejecutada por el solo hecho de compilar.

## 8. Validación manual de humo

1. Arranque serial sin errores y versión `1.117.0`.
2. `GET /api/v1/system` con board, flash y flags esperados.
3. `GET /api/v1/health` coherente con sensores conectados.
4. Lectura y escritura de configuración con una clave del rol apropiado.
5. Exportación de backup y restauración controlada.
6. Histórico reciente y agregado en el backend configurado.
7. Dashboard y WebSocket en un entorno con `SEMA_USE_WEB=1`.
8. OTA con artefacto de la misma board y hash/firma correctos.

## 9. Artefactos finales verificados

La generación final de LittleFS terminó con `9 succeeded`. Se regeneraron 19 binarios
`dist/sema_1.117.0_*.bin`: nueve firmware de producción, nueve filesystems y un firmware
demo. El manifiesto conserva nueve boards y sus 18 hashes OTA fueron verificados contra
los archivos actuales. `demo` queda fuera de `firmwares` y del descubrimiento OTA, pero
su binario sí forma parte del conjunto preparado.

El conjunto preparado para el release contiene 19 binarios más `firmware_manifest.json`
como vigésimo asset; esto no afirma que el release esté publicado. La comprobación final
imprimió `PASS: manifest version, 9 boards, 18 OTA hashes, 19 assets; demo excluded from OTA`.

## 10. Cobertura no implementada

No hay entorno nativo, cobertura de código ni CI de firmware publicada en el repositorio
local auditado. Los buses físicos, la precisión analógica, los transceivers y la duración
real de batería necesitan pruebas instrumentadas. La documentación no sustituye esas
mediciones.

## Ver también

- [Compilación y flasheo](Compilacion-y-flasheo.md)
- [Compatibilidad de versiones](Compatibilidad-de-versiones.md)
- [SENSOR_FACTORY](SENSOR_FACTORY.md) · [DERIVED](DERIVED.md) · [FORECAST](FORECAST.md)
- [ESP32-Base: integración](../esp32-base/Integracion-consumidores.md)
