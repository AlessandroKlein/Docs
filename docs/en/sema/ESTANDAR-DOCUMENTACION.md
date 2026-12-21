# Documentation and Wiki Standard

> **Type:** Cross-cutting Convention | **State:** Stable | **Date:** 2026-10-02
>
> Reusable standard for documenting **any project** deeply and uniformly:
> architecture, decisions, electrical/electronic connections, file modification
> registry, and wiki publication. Applicable to new and existing AlessandroKlein
> projects.

---

## 1. Objective

That anyone (technical or not) can understand a complete project without reading
the code: what it does, how it's built, why certain decisions were made, how each
component connects, and what changed in each file and why.

To achieve this, two things are defined:

1. **Wiki structure** (what pages exist and what each contains).
2. **Registry formats** (connections, decisions, file modifications).

---

## 2. Standard Wiki Structure

Every wiki must have, at minimum, these pages (names may be adapted):

| Page | Content | Required |
|------|---------|:--------:|
| `Home` | Executive summary, what it is, features, quick access, index | ✅ |
| `Arquitectura` | Layer/module diagram, principles, folder structure | ✅ |
| `Hardware-y-Conexiones` | Pin map + **detailed connections** (see §4) | ✅ (if applicable) |
| `Decisiones` (ADR) | Architecture decisions with context/consequences | ✅ |
| `Registro-de-cambios` | File modification history (see §5) | ✅ |
| `Configuracion` | Variables, `.env` files, editable parameters | ✅ |
| `API` / `Endpoints` | Routes, methods, payloads, response codes | if applicable |
| `Compilacion` / `Deploy` | How to compile, flash, deploy, run | ✅ |
| `Glosario` | Terms in simple language | recommended |
| `Evolucion` / `Roadmap` | Milestones, current state (✅/❌), plan | ✅ |
| `Mejoras` | Identified improvements and their status | recommended |

> Golden rule: **one page per topic**, not a single giant document. Each page
> starts with a header `> **Tipo:** … | **Estado:** … | **Fecha:** YYYY-MM-DD`.

---

## 3. Page Header and Template

Every page starts with the same header:

```markdown
# [Nombre de la página]

> **Tipo:** Embebidos | API | Web | Móvil | Backend | Referencia | Roadmap
> **Estado:** Estable | En desarrollo | Planificación
> **Fecha:** YYYY-MM-DD
```

Then numbered sections (`## 1.`, `## 2.`, …). Diagrams are written in
`text` blocks (ASCII) or Mermaid (if platform supports it).

---

## 4. Connection Documentation (Hardware / Electronics)

Each connection is documented **explicitly** so it's reproducible without
guessing. "Connect the sensor" is not enough: must specify resistors,
capacitors, voltages, and pull-ups.

### 4.1 Pin Table (Summary)

```markdown
| Función | Pin | Tipo | Tensión | Notas |
|---------|-----|------|---------|-------|
| I²C SDA | 21 | bidireccional | 3,3 V | pull-up 4,7 kΩ |
| 1-Wire (DS18B20) | 4 | datos | 3,3 V | pull-up 4,7 kΩ a 3,3 V |
```

### 4.2 Connection Sheet (Per Component)

For each component (sensor, module, driver) a complete sheet is documented:

```markdown
### SHT31 (temperatura y humedad)

| Elemento | Valor / Detalle |
|----------|-----------------|
| Interfaz | I²C, dirección 0x44 |
| Tensión | 2,4–5,5 V (alimentado a 3,3 V) |
| Resistencia | pull-up de 4,7 kΩ en SDA y SCL (a 3,3 V) |
| Capacitor | 100 nF cerámico entre VDD y GND (desacople) |
| Conexión | VDD→3,3 V · GND→GND · SDA→GPIO21 · SCL→GPIO22 |
| Notas | No requiere calibración; ±0,2 °C / ±2 %RH |
```

### 4.3 Mandatory Checklist

Each sheet must answer:

- [ ] What interface does it use (I²C/SPI/UART/ADC/GPIO/1-Wire/RS485/CAN)?
- [ ] What pins/address does it occupy?
- [ ] What resistors does it need and what value (pull-up, divider, limiting)?
- [ ] What capacitors does it need (decoupling, filter) and what value?
- [ ] What supply voltage and logic levels?
- [ ] What protections (flyback, optocoupler, fuse, isolation)?
- [ ] Any boot/safe-state requirement?

---

## 5. File Modification Registry

Complements `CHANGELOG` (which summarizes **versions**). The registry documents
**per file** the *why* and *how* of each change, for full traceability.

### 5.1 Location and Name

- File: `docs/REGISTRO-CAMBIOS.md` (or `CHANGELOG-ARCHIVOS.md`).
- Kept up to date in **every commit** that modifies behavior.

### 5.2 Entry Format

```markdown
## YYYY-MM-DD — Resumen breve

### `ruta/al/archivo.ext`
- **Qué:** descripción del cambio (qué se modificó).
- **Por qué:** motivo/contexto (bug, requisito, decisión, refactor).
- **Cómo:** técnica aplicada (algoritmo, patrón, librería, API usada).
- **Impacto:** qué otros módulos/archivos se ven afectados.
- **Referencia:** issue #N / commit `abc1234` / ADR-0007.
```

### 5.3 Real Example

```markdown
## 2026-10-02 — Separar adquisición y control en FreeRTOS

### `src/main.cpp`
- **Qué:** se dividió `automationTask` en `sensorTask` + `controlTask`.
- **Por qué:** el principio de no bloqueo (SEMA §202-203); la comunicación no debe
  bloquear la adquisición y el control debe usar lecturas frescas.
- **Cómo:** dos tareas en el núcleo 0 con semáforo `sensorReady`; prioridad 3 (sensores)
  y 2 (control); ambas suscritas al watchdog.
- **Impacto:** `include/sensors/SensorManager.hpp` (getters protegidos por mutex).
- **Referencia:** ADR-0004, commit `1b197fc`.

### `include/sensors/SensorManager.hpp`
- **Qué:** se añadió `valueAt()` y se protegieron los getters.
- **Por qué:** evitar carrera de datos entre `sensorTask` (escribe) y `controlTask` (lee).
- **Cómo:** `xSemaphoreTake/Give` alrededor de la lectura de `values_[]`.
- **Impacto:** sin cambio de firma en los controladores.
```

---

## 6. Architecture Decisions (ADR)

Important decisions are recorded as **ADR** (Architecture Decision Record)
in `docs/adr/NNNN-titulo-corto.md`, with this format:

```markdown
# NNNN. Título de la decisión

> **Estado:** Propuesta | Aceptada | Reemplazada | Obsoleta
> **Fecha:** YYYY-MM-DD

## Contexto
¿Cuál es el problema o la necesidad?

## Decisión
¿Qué se decidió y por qué?

## Consecuencias
¿Qué gana, qué cuesta, qué queda pendiente?
```

Sequential numbering (`0001`, `0002`, …). Current decisions are summarized on
the wiki `Decisiones` page.

---

## 7. How to Publish the Wiki (and How Companies Do It)

Three models, from smallest to largest scale:

### 7.1 GitHub Native Wiki (Per Repository)

GitHub offers a **wiki per repository**, which internally is another git repo
(`https://github.com/USER/REPO.wiki.git`). Editable from web or by cloning.

- ✅ Fast, integrated, no extra tools.
- ❌ **Not shared across repositories**: each project has its own wiki.
- ❌ Limited search and versioning; hard to reuse templates.

> This is the model **Invernadero** uses today.

### 7.2 Docs-as-Code (What Companies Use)

Large companies don't edit wikis manually: they treat **documentation as code**.
Markdown in a git repo, rendered by a static site generator:

| Tool | For What |
|------|----------|
| **MkDocs** (+ Material) | Technical docs in Markdown, widely used in Python/companies |
| **Docusaurus** | JS/frontend project docs (React), widely used by Meta |
| **mdBook** | Rust books/documentation |
| **GitBook / ReadMe** | Documentation SaaS |
| **Confluence / Notion** | Internal corporate wikis (not git-based) |

Typical flow: `escribir Markdown → commit/pull request → CI compila → publica en
GitHub Pages / ReadTheDocs`. This gives versioning, PR review, and reuse.

### 7.3 Shared Documentation Repo (Folders Per Project) ← Recommended

**Yes, it's possible and is the best option** to share a single wiki with
per-project data via folders. Create **a single documentation repository**, e.g.
`AlessandroKlein/wiki` or `AlessandroKlein/docs`, with this structure:

```text
docs/                       ← repositorio único
├── mkdocs.yml              ← configuración del sitio
├── docs/
│   ├── index.md            ← índice global
│   ├── invernadero/        ← carpeta por proyecto
│   │   ├── Home.md
│   │   ├── Arquitectura.md
│   │   ├── Hardware-y-Conexiones.md
│   │   ├── Registro-de-cambios.md
│   │   └── Decisiones.md
│   ├── sema/
│   │   ├── Home.md
│   │   └── ...
│   └── otro-proyecto/
│       └── ...
└── .github/workflows/      ← CI que publica en GitHub Pages
```

With **MkDocs Material** you get a unified wiki with global search, light/dark
theme, and per-project navigation, all versioned in git. Auto-published to
**GitHub Pages** via a GitHub Actions workflow.

**How to set up (summary):**

```bash
# 1. Repositorio único de documentación
git init wiki
cd wiki
pip install mkdocs-material
mkdocs new .                     # genera mkdocs.yml + docs/
# 2. Configurar navegación por carpeta en mkdocs.yml (nav)
# 3. Escribir cada proyecto en docs/<proyecto>/
# 4. CI (GitHub Actions) → mkdocs build → deploy a GitHub Pages
```

---

## 8. Ready-to-Copy Templates

### 8.1 Home Page

```markdown
# [Proyecto]

> **Tipo:** … | **Estado:** … | **Fecha:** YYYY-MM-DD | **Versión:** x.y.z

## ¿Qué es?
…resumen en una frase…

## Características
- …

## Acceso rápido
| Servicio | Dirección |
|----------|-----------|
| … | … |

## Índice
- [Arquitectura](Arquitectura)
- [Hardware y conexiones](Hardware-y-Conexiones)
- [Registro de cambios](Registro-de-cambios)
```

### 8.2 Connection Sheet (Copy Per Component)

```markdown
### [Componente]

| Elemento | Valor / Detalle |
|----------|-----------------|
| Interfaz | … |
| Tensión | … |
| Resistencia | … |
| Capacitor | … |
| Conexión | … |
| Notas | … |
```

### 8.3 Change Registry Entry


```markdown
### `ruta/al/archivo`
- **Qué:** …
- **Por qué:** …
- **Cómo:** …
- **Impacto:** …
- **Referencia:** …
```

---

## 9. Complete Wiki Final Checklist

- [ ] `Home` with summary and quick access.
- [ ] `Arquitectura` with diagram and folder structure.
- [ ] `Hardware-y-Conexiones` with **every** component and its resistors/capacitors.
- [ ] `Decisiones` (ADRs) with context and consequences.
- [ ] `Registro-de-cambios` per file (what/why/how/impact).
- [ ] `Compilacion`/`Deploy` reproducible.
- [ ] `Glosario` in simple language.
- [ ] `Evolucion` with current state (✅/❌).
- [ ] Published (GitHub wiki or MkDocs/Docusaurus) and updated on every commit.

---

## 10. Principles (Apply to Everything)

1. **Document down to the smallest detail.** If someone can ask "what about
   this?", it must be in the wiki. "It's obvious" doesn't exist.
2. **Verify against code, never invent.** Every default, pin, endpoint, or enum
   is read from the real source before writing it.
3. **Explain the why, not just the what.** A table says *what*; a sentence says
   *why*.
4. **One page = one question.** If it answers two, split it.
5. **Every blocker is documented.** Limitations are as important as what works.
6. **Living documentation.** Updated in the same commit as the code.

---

## 11. Mandatory Page Anatomy

```markdown
---
tags:
  - <proyecto>
  - <temática>
---

# Título

> **Tipo:** Guía | Referencia | Concepto | API | Configuración | Soporte | Roadmap | Convención
> **Estado:** Estable | En desarrollo | Especificación | Obsoleto
> **Fecha:** YYYY-MM-DD

## 1. Sección numerada
…

## 2. …
Ver también: [Página A](A.md) · [Página B](B.md).
```

- **Frontmatter**: first tag = project; subsequent = topics.
- **Numbered sections** (`## 1.`) so they can be cited ("see §10").
- **Closing with links** to related pages.

---

## 12. Page Types

| Type | For What | Key Element |
|------|----------|-------------|
| **Guide** | How to do X step by step | Numbered steps, one action each |
| **Reference** | All X | Exhaustive table (no "etc.") |
| **Concept** | How X works | Diagram + formula + when **not** to use |
| **Support** | Solve problems | The command/endpoint that confirms |
| **Roadmap** | Project state | ✅ / ⚠️ / ❌ + version |
| **Convention** | Work rules | Actionable rules |

---

## 13. Mandatory Content by Area

### 13.1 Pin Reference

Columns: **JSON key · default · function · direction · notes**. Also:
MCU constraints (input-only, *strapping*, ADC conflicts) and **conflicts between
default values**.

### 13.2 Internal API Reference

Table **`método` → description** per class, with real signature:

```markdown
| `void begin(cfg, pins, SensorRegistry*)` | Inicializa buses y drivers |
```

### 13.3 Enumerations and Types

Table **value → numeric code → meaning**, including `NONE`/`UNKNOWN`.

### 13.4 Code Reference

Map **module → files → responsibility → lines**. Include repo tree, boot flow,
tasks, and extension points.

### 13.5 Endpoints / API

Grouped by area, with method, route, description, and **whether auth is
required**. Add examples of important cases.

### 13.6 Configuration

Every key with: **key · type · default · description**, grouped by section.

### 13.7 Metrics

LOC per module, flash/RAM usage, endpoint count, system limits.

---

## 14. Diagrams (Mermaid)

| Type | When to Use |
|------|-------------|
| `flowchart` | Architecture, data flow, control loop |
| `sequenceDiagram` | Dialog between components |
| `stateDiagram-v2` | State machines |

Rules: nodes with **real code names**; one diagram = one idea.

---

## 15. File Naming

| Rule | Example |
|------|---------|
| PascalCase with hyphens | `Referencia-API-interna.md` |
| No spaces or accents | `Guia-de-pines.md` |
| Name = page topic | `Versionado.md` |

---

## 16. Multi-Language and Publication

- Content in `docs/es/` (default) and `docs/en/`; when translating, **same path
  and name**.
- `fallback_to_default: true` (untranslated shows Spanish).
- **Do not** use `navigation.instant` (breaks language selector).
- **Always** verify with local build: `python -m mkdocs build` → SUCCESS.

```text
push a main → workflow deploy.yml → mkdocs build → rama gh-pages → GitHub Pages
```

---

## 17. Errors to Avoid

| Error | Why |
|-------|-----|
| Inventing APIs, pins, or defaults | Causes real failures when followed |
| Writing "etc." in a reference table | Hides exactly what's being looked for |
| Rounding numbers without exact datum | Doesn't allow verification |
| Documenting only what works | Blockers are equally important |
| Not citing the version | In 3 releases the datum no longer applies |
| Duplicating content | Gets out of sync; better to link |
| Orphan pages (outside `nav`) | Nobody finds them |

---

## 18. What to Always Document (Minimum List)

1. **Identity** · 2. **Quick Start** · 3. **Architecture** + diagrams ·
4. **Hardware** (compatibility, pins, sheets, BOM) · 5. **Configuration** ·
6. **API** · 7. **Concepts** (algorithms) · 8. **Operation** (OTA, security,
states) · 9. **Support** (problems + FAQ) · 10. **Project** (ADR, evolution,
improvements, CHANGELOG, per-file registry, glossary, metrics) ·
11. **Conventions** (rules, versioning, this standard).

---

## 19. Recommended Wiki Structure

```text
Inicio (índice del proyecto)
├── Empezar     → Inicio rápido · Arquitectura · Diagramas · Compilación
├── Referencia  → Código · API interna · Enumeraciones · Configuración (JSON)
├── Hardware    → Compatibilidad · Pines · Conexiones · Materiales
├── Uso         → Sensores · Actuadores · Conceptos · Configuración
├── Operación   → API REST · MQTT · OTA · Seguridad · Estados
├── Soporte     → Solución de problemas · FAQ · Glosario
└── Proyecto    → Decisiones · Evolución · Mejoras · CHANGELOG · Registro
```

---

## 20. Publication Checklist

- [ ] Frontmatter with tags.
- [ ] Header (Type / State / Date).
- [ ] Numbered sections.
- [ ] Data verified against code.
- [ ] Complete tables.
- [ ] Internal links resolve.
- [ ] `mkdocs build` SUCCESS.
- [ ] `nav` updated if new page.
- [ ] Cross-reference at end.
- [ ] Project wiki + Docs repo synchronized.