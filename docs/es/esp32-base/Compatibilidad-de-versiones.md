---
tags:
  - esp32-base
  - versiones
---

# Compatibilidad de versiones

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-16 | **Versión:** 0.14.1

La release `v0.14.1` está publicada en el commit
`cd5854ac22692bbf6fb082d0597503f9eee8adc3`.

## Versionado de librería y firmware

Son números independientes:

| Número | Dónde vive | Ejemplo |
|---|---|---|
| Librería ESP32-Base | `library.json` y tag de Git | `0.14.1` / `v0.14.1` |
| Firmware consumidor | `core/Version.hpp` del proyecto | SEMA `1.117.0` |
| Hardware | Header del consumidor | `rev0` |
| Esquema de configuración | Header del consumidor | `1` |
| Protocolo | Header del consumidor | `1` |

`BASE_FW_VERSION` nunca debe convertirse en la versión de la librería.

## Matriz conocida

| Consumidor | Base | Integración |
|---|---|---|
| SEMA 1.117.0 | 0.14.1 | Puente SEMA/Base, Ethernet en Base, ADC/PCNT corregidos y tres suites compilados/enlazados |

No se afirma ejecución en hardware ni el resultado de una matriz completa de builds.

## Cambios de 0.14.1 relevantes para consumidores

- Se retiran los headers concretos `include/core/Version.hpp`,
  `include/hw/HwProfile.hpp` e `include/config_master.h` del paquete Base.
- Se añade `src/core/EthernetManager.cpp` con macros `BASE_*`.
- `build.flags = "-I$PROJECT_DIR/include"` permite descubrir los headers del proyecto.
- LAN8720A/W5500 usan selectores numéricos y validación de exactamente una PHY.
- La plantilla `config_master.h.template` mantiene una directiva por línea.

## Compatibilidad de configuración

`ConfigManager::migrate()` gestiona esquemas anteriores soportados. Un consumidor debe
probar backup/restauración y migración con su propio JSON; la presencia de la función no
garantiza una migración para un esquema inventado por otra aplicación.

Los flags `BASE_USE_*` tienen defaults neutros. Un proyecto puede mantener su API
pública, por ejemplo `SEMA_USE_*`, y traducirla en `HwProfile.hpp` antes de los defaults.

## Reglas para elegir un tag nuevo

1. Revisar cambios de headers, configuración y dependencias.
2. Actualizar el tag en `lib_deps` de forma explícita.
3. Compilar perfiles con features opuestas y ambas PHY cuando aplique.
4. Verificar versión/board del firmware consumidor.
5. Compilar tests y ejecutar en hardware solo cuando esté disponible.
6. Actualizar la matriz y el changelog con resultados observados.

Ver [Integración con consumidores](Integracion-consumidores.md) y
[SEMA: compatibilidad](../sema/Compatibilidad-de-versiones.md).
