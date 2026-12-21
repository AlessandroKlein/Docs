# Versionado

> **Tipo:** Convención | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0
> **Infraestructura:** ESP32-Base v0.14.1

SEMA versiona el firmware con **Semantic Versioning 2.0.0**. ESP32-Base, la documentación
y los artefactos de otros proyectos tienen ciclos independientes: sus números no se
intercambian ni se heredan.

## 1. Formato SemVer

```text
MAJOR.MINOR.PATCH[-preRelease][+buildMeta]

1.117.0
1.118.0-beta.1
1.118.0-beta.1+sha.1a2b3c4
```

| Cambio | Incremento | Ejemplo |
|---|---|---|
| Corrección compatible de un defecto | **PATCH** | `1.117.0` → `1.117.1` |
| Funcionalidad nueva compatible | **MINOR** | `1.117.0` → `1.118.0` |
| Cambio incompatible de API, protocolo o configuración sin migración | **MAJOR** | `1.117.0` → `2.0.0` |
| Solo documentación, formato o refactor sin cambio observable | Ninguno | No requiere release de firmware |

Al incrementar un número, los situados a su derecha vuelven a cero. La cantidad de
archivos o de líneas modificadas no determina el incremento.

## 2. Tags, releases y valores sin prefijo

| Contexto | Forma | Ejemplo actual |
|---|---|---|
| Tag y release de GitHub | `v` minúscula + SemVer | `v1.117.0` |
| `SEMA_FW_VERSION` | SemVer sin `v` | `1.117.0` |
| `firmware_manifest.json` | SemVer sin `v` | `"version": "1.117.0"` |
| Entrada de CHANGELOG | SemVer entre corchetes | `## [1.117.0] - 2026-12-15` |
| Dependencia ESP32-Base | Tag inmutable de Base | `ESP32-Base.git#v0.14.1` |

`0.14.1` identifica la biblioteca Base, nunca el firmware SEMA. `BASE_FW_VERSION` recibe
la versión del consumidor mediante los guards de `Version.hpp`.

## 3. Versiones que no deben confundirse

| Constante o dato | Ejemplo | Qué identifica |
|---|---|---|
| `SEMA_FW_VERSION` | `1.117.0` | Firmware SEMA |
| `SEMA_HW_VERSION` | `rev0` | Revisión del hardware |
| `SEMA_CONFIG_SCHEMA_VERSION` | `1` | Esquema de configuración |
| `SEMA_PROTOCOL_VERSION` | `1` | Protocolo con servicios externos |
| Versión de `library.json` en Base | `0.14.1` | Paquete ESP32-Base |
| Versión del repositorio Docs | Independiente | Sitio de documentación |

La revisión de hardware cambia cuando cambia la placa o su cableado; no obliga por sí
sola a subir MAJOR. El esquema y el protocolo solo se incrementan según sus propias
reglas de compatibilidad.

## 4. Decidir MAJOR, MINOR o PATCH

Antes de publicar, identificar quién consume el comportamiento modificado:

| Cambio | Resultado |
|---|---|
| Endpoint nuevo compatible | MINOR |
| Campo JSON nuevo con comportamiento previo intacto | MINOR |
| Corrección de lectura, timeout o validación | PATCH |
| Endpoint eliminado o renombrado sin sustituto compatible | MAJOR |
| Campo existente con significado incompatible | MAJOR |
| Formato de configuración incompatible y sin migración | MAJOR |
| Migración automática que conserva la configuración | MINOR, si añade funcionalidad |
| Pines por defecto que obligan a recablear instalaciones existentes | MAJOR |
| Nueva board o sensor opcional | MINOR |
| Reescritura interna con la misma API y configuración | Ninguno o PATCH si corrige un defecto |

Una generación nueva de hardware, muchas correcciones acumuladas o una reescritura grande
no justifican MAJOR si los consumidores no deben adaptarse.

## 5. Pre-releases y metadatos

| Tipo | Ejemplo | Uso |
|---|---|---|
| Alfa | `1.118.0-alpha.1` | Experimental; puede cambiar |
| Beta | `1.118.0-beta.1` | Funcionalidad completa en pruebas |
| Release candidate | `1.118.0-rc.1` | Candidata final; solo correcciones |
| Build | `1.118.0-beta.1+sha.1a2b3c4` | Trazabilidad sin alterar precedencia |

Orden de una misma versión:

```text
1.118.0-alpha.1 < 1.118.0-beta.1 < 1.118.0-rc.1 < 1.118.0
```

El SHA-256 real del binario pertenece a `firmware_manifest.json` y a las notas del
release; no sustituye al número SemVer.

## 6. Canales de actualización

| Canal | Versiones aceptadas | Uso |
|---|---|---|
| `stable` | Finales `X.Y.Z` | Producción |
| `beta` | Finales y `-beta.N` | Pruebas |
| `development` | Incluye pre-releases | Desarrollo |

El canal no cambia la precedencia SemVer ni permite instalar un binario de otra board.
Cada artefacto debe coincidir con `SEMA_BOARD_ID`, flash y particiones.

## 7. Compatibilidad con ESP32-Base

La tabla vigente está en [Compatibilidad de versiones](Compatibilidad-de-versiones.md).
SEMA fija Base por tag; no usa `main` ni una ruta local en producción:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

Una actualización de Base se adopta mediante un cambio explícito de SEMA y sus
verificaciones. No se cambia el contenido de un tag ya publicado.

## 8. Flujo de release con `gh`

1. Determinar el incremento según la compatibilidad observable.
2. Actualizar `include/core/Version.hpp` y los diez entornos de `platformio.ini`.
3. Actualizar CHANGELOG sin reescribir entradas históricas.
4. Ejecutar y registrar las verificaciones reales de build y tests; distinguir compilación
   de ejecución en hardware.
5. Generar los artefactos por board y calcular sus SHA-256 reales.
6. Actualizar el manifiesto OTA solo para los targets admitidos; `demo` queda fuera de OTA.
7. Publicar el commit mediante `gh api` con fast-forward y sin force.
8. Comprobar con `gh release view vX.Y.Z` que el release no exista.
9. Crear el release con `gh release create`, apuntando al commit publicado y adjuntando
   los artefactos verificados.
10. Sincronizar las páginas SEMA/Base en español e inglés del repositorio Docs.

Los comandos operativos detallados y las políticas de publicación están en
[Reglas de trabajo](REGLAS-DE-TRABAJO.md) y
[ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).

## 9. Registro histórico

Las versiones anteriores del [CHANGELOG](CHANGELOG.md) y del
[registro por archivo](Registro-de-cambios.md) describen el estado de su fecha. Una cifra
histórica como `1.115.0` o Base `0.12.0` no es la versión actual ni debe reemplazarse
retroactivamente en esas entradas.

La versión operativa vigente de esta página es **SEMA 1.117.0 con ESP32-Base 0.14.1**.
