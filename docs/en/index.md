# AlessandroKlein · Documentation

Unified documentation for all projects. Select a project from the menu.

> **SEMA and ESP32-Base are complete in English.** Every canonical Spanish page,
> including ADRs and both changelogs, has an English mirror at the same relative path.
> Invernadero, Webs and PicoReflex retain their existing partial coverage.

## Projects

| Project | Description | Coverage |
|---------|-------------|----------|
| [Greenhouse (Invernadero)](invernadero/Home.md) | Modular greenhouse automation platform (ESP32) | Spanish |
| [SEMA](sema/Home.md) | Autonomous Weather Station System **1.117.0** | **Complete Spanish and English** |
| [ESP32-Base](esp32-base/Home.md) | Reusable ESP32 infrastructure **0.14.1** | **Complete Spanish and English** |
| [Webs](webs/index.md) | Modular web platform and Central Server | Spanish |
| [PicoReflex](picoreflex/Home.md) | Reaction-time game (Raspberry Pi Pico W) | Spanish |

The SEMA and ESP32-Base trees use identical relative paths under `docs/es/` and
`docs/en/`. The other projects have not been reorganized or translated by this work.

## Local development

```bash
gh repo clone AlessandroKlein/Docs
cd Docs
python -m pip install mkdocs-material mkdocs-static-i18n mkdocs-redirects PyYAML
python scripts/validate_docs.py
python -m mkdocs serve
```

Successful validation prints exactly:

```text
OK: SEMA and ESP32-Base docs validated
```
