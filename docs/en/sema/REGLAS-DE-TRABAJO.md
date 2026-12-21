# Work Rules (for AI Agent)

> **Type:** Cross-cutting Convention | **State:** Stable | **Date:** 2026-10-02
>
> Rules the assistant must follow in **all** AlessandroKlein projects.
> Priority: this file overrides any conflicting request.

---

## 1. Mandatory Flow After Every Code Change

In this order, without skipping steps:

1. **Compile and validate** (`pio run` → SUCCESS, `npm run build`, `cargo check`, etc.).
2. **Semver version bump**: `feat` → MINOR, `fix` → PATCH, `BREAKING CHANGE` → MAJOR.
3. **Update `firmware_manifest.json`** with new version and **real SHA-256** of binary (if applicable).
4. **Update `CHANGELOG.md`** (Keep a Changelog: Added / Changed / Fixed / Removed).
5. **Commit** with **Conventional Commits** (`feat(scope): descripción`). One logical change = one commit.
6. **Push commit and update `main`** via `gh api`, with fast-forward and no force.
7. **Create GitHub release** (`gh release create vX.Y.Z --target <commit>`), attaching artifacts (`.bin`, etc.).
8. **Update documentation**: project wiki **and** unified Docs repo.

> Golden rule: **do not consider a code task finished without release + updated wiki**.

---

## 2. Documentation

- Follow [`docs/ESTANDAR-DOCUMENTACION.md`](ESTANDAR-DOCUMENTACION.md).
- Keep updated: `README.md`, `CHANGELOG.md`, `IMPLEMENTACION.md`, `MEJORAS.md`.
- Sync wiki (GitHub wiki or `Docs` repo) with changes from each release.
- **Verify docs build locally** (`mkdocs build` / `python -m mkdocs build`) before pushing to `Docs` repo, to avoid breaking deploy.
- Record blockers/pending decisions in `MEJORAS.md` (what / why / how to resolve).

---

## 2-bis. Mandatory Documentation in Docs Repo

The **`AlessandroKlein/Docs`** repository is the unified documentation for all projects. It is updated in **every** change cycle, not "when there's time".

### Documents Always Maintained

| Document | Location | When |
|----------|----------|------|
| `README.md` | code repo | every release |
| `CHANGELOG.md` | code repo **and** Docs | every release |
| `docs/MEJORAS.md` | code repo **and** Docs | when an item changes state |
| `docs/IMPLEMENTACION.md` | code repo | when architecture changes |
| `docs/DUDAS-Y-DECISIONES.md` | code repo | with each decision |
| `docs/ESTANDAR-DOCUMENTACION.md` | code repo | if standard changes |
| `docs/REGLAS-DE-TRABAJO.md` | code repo | if a rule changes |
| Project Wiki | Wiki of each repo or its equivalent in Docs | every release |
| `Docs` repo | `AlessandroKlein/Docs` | every release |

### Mandatory Map: Code Change → Docs Page to Update

| Code Change | Docs Page |
|-------------|-----------|
| New REST endpoint | `API-REST.md` + `Referencia-de-codigo.md` |
| Endpoint removed/renamed | same + review `Versionado.md` (MAJOR?) |
| Change in MQTT/WebSocket | `MQTT-y-WebSocket.md` |
| New config field | `Referencia-configuracion.md` + `Variables-modificables.md` |
| `schema_version` change | `Referencia-configuracion.md` + `Versionado.md` |
| New sensor | `Sensores.md` + `Compatibilidad.md` + `Referencia-de-codigo.md` |
| New actuator/role | `Actuadores-y-Salidas.md` |
| New or changed pin | `Guia-de-pines.md` + `Hardware-y-Conexiones.md` |
| New class/module | `Referencia-API-interna.md` + `Referencia-de-codigo.md` |
| New enum/value | `Enumeraciones-y-tipos.md` |
| New limitation/blocker | `Mejoras.md` + affected page |
| New release | `CHANGELOG.md` + `Estadisticas-y-metricas.md` + `Mejoras-y-roadmap.md` + `Evolucion.md` |
| Architecture decision | `Decisiones.md` (ADR) |
| UI/frontend change | `Frontend.md` |
| OTA / security change | `OTA-y-Actualizacion.md` / `Seguridad.md` |
| Any behavior change | `Registro-de-cambios.md` (per-file entry) |

### Content Rules

1. Frontmatter with tags, header (Type/State/Date), numbered sections, and closing links (see standard).
2. **Verify every datum against code**; never invent.
3. **Complete tables** (no "etc." hiding entries).
4. **Cite the version** the datum applies to.
5. Document **what's missing** too (in `MEJORAS.md`, with reason and solution path).
6. **Sync**: if a document exists in both code repo and Docs, update **both** in the same cycle.

### Navigation, Language, and Verification

- Every **new page** is added to `nav` `mkdocs.yml` (or it stays orphaned).
- Content in `docs/es/`; translations in `docs/en/` with **same path**.
- **Always verify** before pushing:

```bash
cd <repo Docs> && python -m mkdocs build   # → SUCCESS
```

- After push, workflow publishes to `gh-pages` (GitHub Pages takes a few minutes). If something looks stale, **verify the file in the repo** before assuming the change is missing.

### What NOT To Do

| ❌ | ✅ |
|----|----|
| Document "from memory" | Read source and copy exact datum |
| Put "etc." in a reference table | Complete all entries |
| Update only wiki or only Docs | Both, in same cycle |
| Create page without adding to `nav` | Always add it |
| Push to Docs without building | `mkdocs build` first |
| Duplicate same info in two pages | One page + link from the other |

---

## 3. Code

- **One class per file**: `.hpp` in `include/`, `.cpp` in `src/` (C++); one component per file (web).
- **Verify it compiles** before delivering; do not deliver broken code.
- **Do not invent APIs, libraries, flags, or commands**: verify against real code / official docs. When in doubt, ask.
- **No hardcoded secrets** (tokens, keys, passwords): use `.env` / separate NVS.
- **Do not refactor** code not being touched (except local cleanup < 10 lines).
- Comment the **why**, not the **what**; use `// TODO:` / `// FIXME:` with date and author.

---

## 4. Git and Commits

- Conventional Commits in English: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `style`, `perf`, `ci`.
- One commit per logical change; do not mix independent features.
- No `push --force` to protected branches without confirmation.
- Destructive actions (delete files/branches) → ask for confirmation.

---

## 5. Communication

- Report progress **concisely**: what was done, what was validated, what's missing.
- **Be honest about blockers** (broken dependency, nonexistent API, incompatibility): stop and explain, do not improvise.
- Do not unnecessarily repeat what's already done; a brief summary at the end suffices.

---

## 6. Releases (Summary)

Every release must leave:

- [ ] Semver tag (`vX.Y.Z`).
- [ ] GitHub release with notes + artifacts.
- [ ] `firmware_manifest.json` with real SHA-256.
- [ ] `CHANGELOG.md` updated.
- [ ] Project wiki + `Docs` repo updated.
- [ ] `README.md` updated.