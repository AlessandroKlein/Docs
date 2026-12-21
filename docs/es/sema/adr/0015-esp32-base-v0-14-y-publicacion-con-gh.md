---
tags:
  - sema
  - adr
  - esp32-base
---

# ADR 0015 — ESP32-Base 0.14 y publicación con GitHub CLI

> **Estado:** Aceptada | **Fecha:** 2026-12-15 | **Decisión:** D-0061  
> **Aplica a:** SEMA 1.117.0 · ESP32-Base 0.14.1 · Docs

## Contexto

El plan de extracción original identificó dos tipos de código:

- **Genérico:** runtime, módulos, eventos, scheduler, configuración, almacenamiento,
  red, buses, alarmas, publicadores HTTP/MQTT, web, GPIO e infraestructura.
- **Meteorológico:** drivers de sensores, factoría de dominio, derivadas, pronóstico,
  catálogo/etiquetas y calibración de veleta.

La primera extracción movió infraestructura a ESP32-Base, pero quedaban riesgos:

1. Headers concretos de Base podían colisionar con la identidad y los pines del
   consumidor.
2. Los flags históricos `SEMA_USE_*` debían seguir funcionando mientras Base consumía
   `BASE_*`.
3. LAN8720A y W5500 necesitaban selección numérica mutuamente excluyente.
4. SEMA conservaba una copia de `EthernetManager.cpp` y motores legacy sin consumidores.
5. La dependencia por rama o ruta local no proporcionaba un artefacto inmutable.
6. Los flujos históricos mezclaban comandos Git operativos con el requisito de usar solo
   GitHub CLI para publicación.

## Decisión

### 1. Propiedad de capas

**Base posee infraestructura; SEMA posee dominio e identidad de configuración.**

Base incluye `SemaCore`, ConfigManager, red, web, storage, alarmas, publicadores y
`src/core/EthernetManager.cpp`. SEMA conserva sensores, `SemaSensorFactory`,
`DerivedCalculator`, `ForecastEngine`, publicadores meteorológicos y sus perfiles.

El contrato de extensión es `base::CoreHooks`, registrado por
`sema::registerDomainHooks()` antes de iniciar el Core.

### 2. Headers del consumidor

El consumidor es la única fuente de:

```text
include/hw/HwProfile.hpp
include/core/Version.hpp
include/config_master.h
```

Base distribuye `include/base/board_config.h` e
`include/config_master.h.template`, pero no copias concretas de los tres headers.
`library.json` declara `-I$PROJECT_DIR/include` para hacerlos visibles al compilar Base.

La versión de la librería vive en `library.json` (`0.14.1`). `BASE_FW_VERSION` sigue
siendo la versión del firmware consumidor; SEMA la exporta desde `1.117.0`.

### 3. Compatibilidad de flags y PHY

SEMA conserva `SEMA_USE_*` como API pública. `HwProfile.hpp` define los `BASE_*` desde
los valores SEMA antes de que `board_config.h` aplique defaults.

Los selectores PHY son valores `0/1`; sin `BASE_NATIVE_ETH` explícito, su suma debe ser
exactamente uno. W5500 no activa también LAN8720A. Los pines PCB confirmados y sus
excepciones no se cambian para simplificar la abstracción.

### 4. Dependencia inmutable

La forma de consumo publicada es:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

No se usa `main`, un submodule, vendorización ni `../ESP32-Base` para producción.
Subir de Base exige elegir otro tag, actualizar el consumidor y repetir las
verificaciones.

### 5. Limpieza y pruebas

Se eliminan los motores `Forecast`/`DerivedEngine` legacy, la copia SEMA de Ethernet y
los workarounds Unity sin consumidores. `ForecastEngine` y `DerivedCalculator` son las
clases activas.

Los tres suites Arduino se compilan en directorios aislados. Compilación/enlazado,
ejecución en hardware y matriz completa de entornos se reportan por separado.

### 6. Operaciones GitHub

Las operaciones GitHub de este flujo usan `gh`. Los documentos operativos no indican
`git add`, `git commit`, `git tag` ni `git push` como pasos del release. La release
Base `v0.14.1` está publicada en el commit `cd5854ac22692bbf6fb082d0597503f9eee8adc3`;
la publicación de SEMA y la verificación remota de los diez builds son procesos
independientes que este ADR no da por ejecutados.

## Consecuencias

### Positivas

- No hay colisión entre versión/board de Base y del consumidor.
- SEMA mantiene compatibilidad para configuraciones existentes.
- W5500 puede seleccionarse con una sola macro activa.
- La infraestructura Ethernet tiene una única implementación mantenida.
- Los releases son reproducibles por tag.
- La documentación ES/EN comparte las mismas rutas canónicas.

### Costes y límites

- Cada cambio de Base requiere publicar un tag y actualizar consumidores.
- El puente de macros debe mantenerse cuando se agregue una capacidad compartida.
- Compilar todos los entornos no sustituye pruebas eléctricas o en placa.
- Los ADR anteriores conservan decisiones históricas aunque su implementación haya
  evolucionado; la página operativa vigente indica el estado actual.

## Alternativas consideradas

- **Vendorizar Base:** rechazada porque duplica código y se desincroniza.
- **Submodule:** rechazada para este flujo porque añade otra operación de sincronización
  y no mejora la inmutabilidad respecto de un tag en `lib_deps`.
- **Seguir una rama:** rechazada porque el contenido cambia sin modificar el consumidor.
- **Renombrar todos los flags SEMA:** rechazada por romper configuraciones y documentación
  pública sin beneficio funcional.
- **Mantener aliases Ethernet y motores legacy:** rechazada porque oculta la propiedad real
  y prolonga código sin consumidores.

## Referencias

- [Arquitectura SEMA](../Arquitectura.md)
- [Referencia de código](../Referencia-de-codigo.md)
- [Compatibilidad de versiones](../Compatibilidad-de-versiones.md)
- [ESP32-Base: integración](../../esp32-base/Integracion-consumidores.md)
- [Dudas y decisiones](../DUDAS-Y-DECISIONES.md)
