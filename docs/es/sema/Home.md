---
tags:
  - sema
  - general
---

# SEMA — Sistema de Estación Meteorológica Autónoma

> **Tipo:** Guía (portada) | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0  
> **ESP32-Base:** v0.14.1 · **Hardware:** `rev0` · **Esquema:** 1 · **Protocolo:** 1

## 1. Resumen ejecutivo

SEMA es una plataforma modular para estaciones meteorológicas y ambientales basadas
en ESP32. El firmware adquiere, calibra, deriva, almacena y publica mediciones; la
interfaz web local permite configurar el catálogo sin recompilar.

> **El hardware define las capacidades. La configuración web define cómo se utilizan.**

Desde v1.117.0, la separación de responsabilidades es explícita:

- **SEMA** posee el dominio meteorológico: drivers de sensores, `SemaSensorFactory`,
  `DerivedCalculator`, `ForecastEngine`, publicadores meteorológicos, identidad del
  firmware y perfiles de hardware.
- **[ESP32-Base 0.14.1](../esp32-base/Home.md)** posee la infraestructura reutilizable:
  `base::SemaCore`, configuración, scheduler, eventos, red, web, almacenamiento,
  alarmas, publicadores HTTP/MQTT y gestores de buses/expansores.
- `src/core/SemaGlue.cpp` registra los hooks de dominio en `base::coreHooks()` antes de
  llamar a `base::SemaCore::instance().setup()`.

## 2. Capacidades implementadas

- Sensores por I²C, 1-Wire, ADC, PCNT y UART, con catálogo configurable y validación
  de modelos/grupos mediante `SemaSensorFactory`.
- Magnitudes derivadas y conversión de unidades con `DerivedCalculator`; pronóstico
  con `ForecastEngine` y persistencia horaria mediante el hook `periodicHourly`.
- Configuración JSON versionada, migración de esquema y aplicación transaccional.
- Histórico JSONL con backends **LittleFS, Flash o SD** seleccionados por
  `storage.backend`; retención programada cada hora. La microSD sigue siendo opcional.
- API REST `/api/v1`, dashboard, WebSocket, MQTT y webhook HTTP.
- Autenticación por claves y sesión web, además de **RBAC** con roles `viewer`,
  `operator`, `admin` y `central_server`.
- OTA A/B con SHA-256 y verificación opcional de **firma ECDSA/P-256** cuando se
  configuran `security.otaPubKey` y la cabecera `X-Signature`.
- Deep sleep desde `SemaCore` para perfiles `LowPower`/`UltraLowPower`, con timer RTC
  y wake por GPIO de lluvia; no entra en deep sleep en modo AP.
- Compatibilidad modular (`SEMA_PINS_FROM_FILE=0`) y PCB de pines fijos (`=1`).

### Límites que siguen vigentes

- El Servidor Central multiestación es un proyecto separado.
- El servidor web local es HTTP; no hay TLS nativo.
- No existe Store & Forward persistente para todos los publicadores.
- La verificación de firma OTA no sustituye un canal seguro: el transporte local sigue
  siendo HTTP y la comprobación de versiones usa la configuración indicada en
  [OTA y actualización](OTA-y-Actualizacion.md).

## 3. Diez entornos de PlatformIO

| Entorno | Identidad SEMA | Flash | Rasgo principal |
|---|---|---:|---|
| `esp32doit-devkit-v1` | `esp32-wroom-4mb` | 4 MB | WROOM modular, LAN8720A |
| `esp32-s3-devkitc-1` | `esp32-s3-8mb` | 8 MB | S3 con W5500 SPI |
| `esp32-c6-devkitc-1` | `esp32-c6-8mb` | 8 MB | C6, periféricos remotos reducidos |
| `esp32-c3-devkitm-1` | `esp32-c3-4mb` | 4 MB | Nodo ESP-NOW sin web/Ethernet |
| `esp32-s2-saola-1` | `esp32-s2-4mb` | 4 MB | Nodo ESP-NOW sin web/Ethernet |
| `esp32-wroom-32u` | `esp32-wroom32u-16mb` | 16 MB | Pines desde archivo |
| `demo` | igual que WROOM 4 MB | 4 MB | `SEMA_DEMO=1`; no es target OTA |
| `esp32-wroom-w5500` | `esp32-wroom-w5500` | 4 MB | WROOM modular con W5500 |
| `esp32-wroom-32u-32mb` | `esp32-wroom32u-32mb` | 32 MB | Variante WROOM-32U |
| `esp32-wroom-pcb-w5500` | `esp32-wroom-pcb-w5500` | 4 MB | PCB W5500 de pines fijos |

La dependencia de producción se fija por tag, nunca por `main` ni por una ruta local:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

## 4. Inicio rápido

```bash
gh repo clone AlessandroKlein/SEMA
cd SEMA
pio run -e esp32doit-devkit-v1
pio run -e esp32doit-devkit-v1 -t upload
pio device monitor -b 115200
```

Después abrí `http://sema-001.local/` o la IP informada por serie. La guía completa
está en [Guía de inicio](Guia-de-inicio.md); los diez entornos y las particiones, en
[Compilación y flasheo](Compilacion-y-flasheo.md).

### Verificación sin hardware

```bash
pio test -e esp32doit-devkit-v1 --without-uploading --without-testing
```

Este comando compila y enlaza los tres suites Arduino. No equivale a ejecutarlos en un
ESP32. Ver [Pruebas y validación](Pruebas-y-validacion.md).

## 5. Mapa de documentación

| Área | Páginas |
|---|---|
| Empezar | [Guía de inicio](Guia-de-inicio.md) · [Instalación](Instalacion-y-mantenimiento.md) · [Compilación](Compilacion-y-flasheo.md) · [Desarrollo](Guia-de-desarrollo.md) |
| Arquitectura | [Arquitectura](Arquitectura.md) · [Módulos](Modulos-y-ciclo-de-vida.md) · [Tareas](Tareas-y-concurrencia.md) · [Diagramas](Diagramas.md) |
| Referencia | [Código](Referencia-de-codigo.md) · [API interna](Referencia-API-interna.md) · [API REST](API-REST.md) · [Tipos](Enumeraciones-y-tipos.md) |
| Hardware | [Compatibilidad](Compatibilidad.md) · [Conexiones](Hardware-y-Conexiones.md) · [Pines](Guia-de-pines.md) · [Sensores](Sensores.md) · [Buses](Buses-y-perifericos.md) |
| Configuración | [Configuración](Configuracion.md) · [JSON](Referencia-configuracion.md) · [`config_master.h`](CONFIG_MASTER.md) · [Factoría](SENSOR_FACTORY.md) |
| Operación | [Histórico](Almacenamiento-e-historico.md) · [Energía](Energia-y-consumo.md) · [OTA](OTA-y-Actualizacion.md) · [Seguridad](Seguridad.md) · [Red](Conectividad-y-red.md) |
| Soporte | [Problemas](Solucion-de-problemas.md) · [FAQ](FAQ.md) · [Limitaciones](Limitaciones-conocidas.md) · [Glosario](Glosario.md) |
| Proyecto | [Decisiones](Decisiones.md) · [Evolución](Evolucion.md) · [Roadmap](Mejoras-y-roadmap.md) · [CHANGELOG](CHANGELOG.md) · [Registro por archivo](Registro-de-cambios.md) |

## 6. Enlaces

- Código: <https://github.com/AlessandroKlein/SEMA>
- Infraestructura: <https://github.com/AlessandroKlein/ESP32-Base>
- Releases SEMA: <https://github.com/AlessandroKlein/SEMA/releases>
- Manifiesto OTA: <https://raw.githubusercontent.com/AlessandroKlein/SEMA/refs/heads/main/firmware_manifest.json>
- [ESP32-Base en esta documentación](../esp32-base/Home.md)
