# Docs — Documentación unificada de AlessandroKlein

Sitio MkDocs Material con documentación por proyecto y espejos completos ES/EN para
**SEMA 1.117.0** y **ESP32-Base 0.14.1**.

## Estructura

```text
docs/
├── es/
│   ├── index.md
│   ├── sema/                 # guías, referencia, proyecto y adr/ (ES)
│   ├── esp32-base/           # 11 páginas canónicas Base (ES)
│   ├── invernadero/          # sin cambios de organización
│   ├── webs/                 # sin cambios de organización
│   └── picoreflex/           # sin cambios de organización
└── en/
    ├── index.md
    ├── sema/                 # mismas rutas relativas que ES, traducidas
    └── esp32-base/           # mismas 11 rutas, traducidas
```

Toda página canónica SEMA/Base está en `mkdocs.yml` y tiene un archivo real en inglés;
no se depende del fallback de `mkdocs-static-i18n`. Los cinco documentos SEMA
consolidados conservan su URL mediante `mkdocs-redirects`.

## Desarrollo local

```bash
gh repo clone AlessandroKlein/Docs
cd Docs
python -m pip install mkdocs-material mkdocs-static-i18n mkdocs-redirects PyYAML
python scripts/validate_docs.py
python -m mkdocs serve
```

El validador usa PyYAML y comprueba:

- existencia y presencia en navegación de cada página SEMA/Base;
- espejo inglés no vacío y traducido en la misma ruta, sin páginas inglesas obsoletas;
- fenced code, inline code y destinos de enlaces idénticos entre cada par ES/EN;
- las cinco redirecciones exactas, sin fuentes legacy ni destinos ausentes;
- resolución de enlaces Markdown relativos en ES y EN.

Resultado esperado:

```text
OK: SEMA and ESP32-Base docs validated
```

Build de producción:

```bash
python -m mkdocs build
```

## Publicación

`.github/workflows/deploy.yml` instala `mkdocs-material`, `mkdocs-static-i18n`,
`mkdocs-redirects` y PyYAML, ejecuta el validador antes de `mkdocs build` y publica
`site/` en `gh-pages` mediante GitHub Actions. Las operaciones GitHub del mantenedor se
realizan con `gh`; la publicación no forma parte del validador local.

## Convenciones

- Una página canónica por tema, sin mover URLs estables salvo redirect explícito.
- Cabecera con tipo, estado, fecha y versión cuando corresponda.
- SEMA y Base documentan comportamiento verificado contra código, separando build,
  ejecución en hardware y publicación.
- Los ADR históricos conservan su decisión original y reciben seguimiento cuando el
  estado cambia.
- Invernadero, Webs y PicoReflex no participan en esta reorganización.
