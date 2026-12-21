---
tags:
  - sema
  - guia
---

# Guía de inicio

> **Tipo:** Guía | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0  
> **Dependencia:** ESP32-Base v0.14.1

## 1. Qué es SEMA

SEMA (Sistema de Estación Meteorológica Autónoma) es un firmware modular para ESP32.
Los sensores conectados se declaran en una configuración JSON y el núcleo se ocupa de
medir, calibrar, derivar, almacenar y publicar.

> **Simple por fuera, modular por dentro.**

SEMA conserva el dominio meteorológico. La infraestructura común vive en ESP32-Base y
se consume mediante un tag inmutable. El punto de entrada registra los hooks de dominio
y después delega en `base::SemaCore`.

```text
Sensores → Measurement → calibración → DerivedCalculator → HistoryStore
                                      └→ ForecastEngine → web/MQTT/HTTP
```

## 2. Qué incluye la versión actual

- Catálogo de sensores configurable y validado por `SemaSensorFactory`.
- Derivadas con `DerivedCalculator` y pronóstico con `ForecastEngine`.
- Configuración persistente en LittleFS `/config.json`, con migración de esquema.
- Histórico JSONL en LittleFS, Flash o microSD según `storage.backend`.
- Dashboard, API `/api/v1`, WebSocket, MQTT y webhook.
- RBAC (`viewer`, `operator`, `admin`, `central_server`) y claves adicionales.
- OTA A/B con SHA-256 y verificación opcional ECDSA/P-256.
- Deep sleep con timer y wake por lluvia en perfiles de bajo consumo.

El Servidor Central sigue siendo otro proyecto. TLS nativo y Store & Forward persistente
para todos los publicadores no forman parte de esta versión.

## 3. Repositorios y dependencia

| Repositorio | URL |
|---|---|
| Firmware | <https://github.com/AlessandroKlein/SEMA> |
| Infraestructura | <https://github.com/AlessandroKlein/ESP32-Base> |
| Documentación | <https://github.com/AlessandroKlein/Docs> |

```bash
gh repo clone AlessandroKlein/SEMA
cd SEMA
```

`platformio.ini` consume producción con:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

## 4. Hardware y entornos

El entorno inicial recomendado es `esp32doit-devkit-v1` (ESP32-WROOM, 4 MB). SEMA define
diez entornos; `demo` genera datos ficticios y no es una variante OTA.

| Grupo | Entornos |
|---|---|
| ESP32 clásico modular | `esp32doit-devkit-v1`, `esp32-wroom-w5500`, `demo` |
| Otros SoC | `esp32-s3-devkitc-1`, `esp32-c6-devkitc-1`, `esp32-c3-devkitm-1`, `esp32-s2-saola-1` |
| WROOM-32U / PCB | `esp32-wroom-32u`, `esp32-wroom-32u-32mb`, `esp32-wroom-pcb-w5500` |

`SEMA_PINS_FROM_FILE=0` conserva la configuración modular; `=1` fija los pines del perfil.
No cambies los pines confirmados de una PCB para resolver un conflicto de compilación.
La referencia eléctrica está en [Hardware y conexiones](Hardware-y-Conexiones.md),
[Guía de pines](Guia-de-pines.md) y [Pines por board](PINES-POR-BOARD.md).

## 5. Compilar, probar y flashear

Requisitos: Python, PlatformIO Core o la extensión de VS Code y, para flashear, un cable
USB con el driver correspondiente.

```bash
# Build del entorno inicial
pio run -e esp32doit-devkit-v1

# Compilar/enlazar tests sin ejecutarlos en una placa
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing

# Flashear y monitorizar (requiere hardware)
pio run -e esp32doit-devkit-v1 -t upload
pio device monitor -b 115200
```

El binario queda en `.pio/build/<entorno>/firmware.bin`. Los tres suites actuales son
`test_derived_calculator`, `test_forecast` y `test_sensor_factory`; su ejecución serial
requiere un ESP32 conectado. No se afirma aquí ninguna ejecución en hardware ni el
resultado de la matriz de diez builds.

## 6. Primer arranque

1. El núcleo monta almacenamiento, carga `/config.json` o aplica defaults.
2. Inicializa el perfil de hardware, sensores, derivadas y pronóstico mediante los hooks.
3. Configura Wi-Fi STA o AP, red opcional y servicios web.
4. Publica el hostname mDNS configurado (por defecto `sema-001`).
5. El scheduler ejecuta lecturas cada 10 segundos y tareas de mantenimiento.

Abrí:

```text
http://sema-001.local/
```

Si mDNS no resuelve, usá la IP del monitor serie o `GET /api/v1/network`. El dashboard
muestra sensores conectados y predicciones; ya no utiliza Gridstack.

## 7. Configuración mínima

La configuración tiene `schema_version: 1`. Este ejemplo omite claves opcionales para
mostrar el flujo, no representa credenciales recomendadas:

```json
{
  "schema_version": 1,
  "station": { "id": "SEMA-001", "name": "Estación Norte" },
  "network": {
    "mode": "STA",
    "ssid": "MiRed",
    "password": "cambiar",
    "hostname": "sema-001",
    "mdns": true
  },
  "storage": { "backend": "littlefs", "retention_days": 30 },
  "security": {
    "api_key": "clave-local-larga",
    "username": "admin",
    "password": "cambiar"
  },
  "sensors": [
    { "id": "EXT", "model": "BME280", "enabled": true, "sda": 21, "scl": 22 },
    { "id": "BATT", "model": "ADC", "enabled": true, "pin": 34,
      "channel": "voltage", "unit": "V", "scale": 0.008864, "samples": 16 }
  ]
}
```

- `sensors: []` solicita el catálogo por defecto del dominio.
- `ADC` y `PCNT` se validan con sus flags de sensor reales, no con el texto descriptivo.
- `storage.backend` acepta `littlefs`, `flash` o `sd`; con `sd`, la tarjeta debe estar
  disponible para que haya almacenamiento.
- `security.roles` asigna roles a claves gestionadas; `security.api_key` conserva rol de
  administrador.
- Para OTA firmada se configura `security.otaPubKey` y se envía `X-Signature` en base64.

Consultá [Configuración](Configuracion.md),
[Referencia de configuración](Referencia-configuracion.md) y
[Referencia de `config_master.h`](CONFIG_MASTER.md).

## 8. API y acceso

```bash
curl http://sema-001.local/api/v1/status
curl http://sema-001.local/api/v1/sensors
curl "http://sema-001.local/api/v1/history?limit=100&format=json"
```

Escritura de configuración:

```bash
curl -X PUT http://sema-001.local/api/v1/config \
  -H "Content-Type: application/json" \
  -H "X-API-Key: clave-local-larga" \
  --data-binary @config.json
```

OTA con hash (y firma cuando esté configurada):

```bash
curl -X POST http://sema-001.local/api/v1/ota \
  -H "X-API-Key: clave-local-larga" \
  -H "X-SHA256: <64-hex>" \
  -H "X-Signature: <firma-base64-DER>" \
  -F "firmware=@.pio/build/esp32doit-devkit-v1/firmware.bin"
```

La firma se verifica cuando hay clave pública y cabecera; el servidor no convierte HTTP
en HTTPS. La lista de rutas y roles está en [API REST](API-REST.md) y
[Seguridad](Seguridad.md).

## 9. Estructura del código

```text
SEMA/
├── include/
│   ├── config_master.h              # configuración del consumidor
│   ├── core/Version.hpp             # 1.117.0 + frontera BASE_*
│   ├── core/SemaGlue.hpp            # registro de dominio
│   ├── core/{sensors,derived,prediction,publishers}/
│   └── hw/HwProfile.hpp             # perfiles + puente SEMA_* → BASE_*
├── src/
│   ├── main.cpp                     # hooks + SemaCore; excluido en unit tests
│   └── core/
│       ├── SemaGlue.cpp
│       ├── sensors/                 # drivers y SemaSensorFactory
│       ├── derived/DerivedCalculator.cpp
│       └── prediction/ForecastEngine.cpp
├── test/
│   ├── test_derived_calculator/test_main.cpp
│   ├── test_forecast/test_main.cpp
│   └── test_sensor_factory/test_main.cpp
└── platformio.ini                   # diez entornos + Base por tag
```

Los módulos `Forecast` y `DerivedEngine` legacy, la copia SEMA de
`EthernetManager.cpp` y los workarounds Unity fueron retirados. No deben usarse en
código nuevo.

## 10. Extender el firmware

- **Sensor:** implementar el contrato `base::Sensor`, registrar el modelo en la factoría
  de dominio y añadir sus flags/validaciones.
- **Derivada:** agregar el cálculo en `DerivedCalculator` y propagar `Quality`.
- **Pronóstico:** extender `ForecastEngine` y conservar la interfaz `base::IForecast`.
- **Infraestructura:** modificar ESP32-Base, publicar un tag nuevo y actualizar la
  dependencia inmutable del consumidor.
- **Endpoint de dominio:** usar los hooks JSON existentes o extender el contrato sin
  introducir sensores meteorológicos en Base.

Más detalle en [Guía de desarrollo](Guia-de-desarrollo.md) y
[Referencia de código](Referencia-de-codigo.md).

## 11. Operación y releases

```text
cambio → builds/tests disponibles → versión + CHANGELOG → artefactos por board
       → publicación GitHub con gh → actualización de Docs → validador + MkDocs
```

Las operaciones GitHub se realizan con `gh`; no copies flujos históricos basados en
`git add/commit/tag/push`. Los binarios deben corresponder al `SEMA_BOARD_ID` y al
tamaño de flash. `demo` se distribuye como demostración, no como entrada OTA.

## 12. Siguiente lectura

- [Instalación y mantenimiento](Instalacion-y-mantenimiento.md)
- [Compilación y flasheo](Compilacion-y-flasheo.md)
- [Pruebas y validación](Pruebas-y-validacion.md)
- [Solución de problemas](Solucion-de-problemas.md)
- [ESP32-Base: guía de inicio](../esp32-base/Guia-de-inicio.md)
