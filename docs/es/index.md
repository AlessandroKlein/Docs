# AlessandroKlein · Documentación

Documentación unificada de los proyectos. Seleccioná un proyecto en el menú.

## Proyectos

| Proyecto | Descripción | Cobertura |
|----------|-------------|-----------|
| [Invernadero](invernadero/Home.md) | Automatización modular de invernadero (ESP32) | Español |
| [SEMA](sema/Home.md) | Sistema de Estación Meteorológica Autónoma **1.117.0** | **Español e inglés completos** |
| [ESP32-Base](esp32-base/Home.md) | Infraestructura reutilizable ESP32 **0.14.1** | **Español e inglés completos** |
| [Webs](webs/index.md) | Plataforma web modular y Servidor Central | Español |
| [PicoReflex](picoreflex/Home.md) | Juego de reacción rápida (Raspberry Pi Pico W) | Español |

SEMA y ESP32-Base tienen las mismas rutas relativas en `docs/es/` y `docs/en/`,
incluidos ADR y changelogs. Los otros proyectos conservan su organización actual.

## Convenciones de arranque

| Archivo | Ruta en cada proyecto | Para qué |
|---------|-----------------------|----------|
| [Reglas de trabajo](inicio/Reglas-de-trabajo.md) | `docs/REGLAS-DE-TRABAJO.md` | Flujo de cambios y publicación |
| [Estándar de documentación](inicio/Estandar-de-documentacion.md) | `docs/ESTANDAR-DOCUMENTACION.md` | Estructura de las páginas |
| [Versionado](inicio/Versionado.md) | `docs/VERSIONADO.md` | SemVer y releases |
| [Design System](inicio/Design-system.md) | `DESIGN-SYSTEM.md` | Identidad visual y arquitectura |
| [Seguridad](inicio/Security.md) | `SECURITY.md` | Reporte de vulnerabilidades |

### Obtener el repositorio y trabajar localmente

```bash
gh repo clone AlessandroKlein/Docs
cd Docs
python -m pip install mkdocs-material mkdocs-static-i18n mkdocs-redirects PyYAML
python scripts/validate_docs.py
python -m mkdocs serve
```

El validador comprueba navegación, espejos ES/EN, redirects y enlaces relativos de
SEMA/Base. La salida correcta es:

```text
OK: SEMA and ESP32-Base docs validated
```
