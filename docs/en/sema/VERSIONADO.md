# Versioning

> **Type:** Convention | **State:** Stable | **Date:** 2026-12-15 | **Firmware:** v1.117.0
> **Infrastructure:** ESP32-Base v0.14.1

SEMA versions the firmware with **Semantic Versioning 2.0.0**. ESP32-Base, the
documentation, and artifacts from other projects have independent cycles: their
numbers are not swapped or inherited.

## 1. SemVer Format

```text
MAJOR.MINOR.PATCH[-preRelease][+buildMeta]

1.117.0
1.118.0-beta.1
1.118.0-beta.1+sha.1a2b3c4
```

| Change | Increment | Example |
|---|---|---|
| Backward-compatible bug fix | **PATCH** | `1.117.0` → `1.117.1` |
| Backward-compatible new functionality | **MINOR** | `1.117.0` → `1.118.0` |
| Incompatible API, protocol, or config change without migration | **MAJOR** | `1.117.0` → `2.0.0` |
| Docs-only, formatting, or refactor with no observable change | None | No firmware release required |

When incrementing a number, those to its right reset to zero. The number of
files or lines changed does not determine the increment.

## 2. Tags, Releases, and Prefixless Values

| Context | Form | Current Example |
|---|---|---|
| GitHub tag and release | lowercase `v` + SemVer | `v1.117.0` |
| `SEMA_FW_VERSION` | SemVer without `v` | `1.117.0` |
| `firmware_manifest.json` | SemVer without `v` | `"version": "1.117.0"` |
| CHANGELOG entry | SemVer in brackets | `## [1.117.0] - 2026-12-15` |
| ESP32-Base dependency | Immutable Base tag | `ESP32-Base.git#v0.14.1` |

`0.14.1` identifies the Base library, never the SEMA firmware. `BASE_FW_VERSION`
receives the consumer's version via `Version.hpp` guards.

## 3. Versions Not to Confuse

| Constant or Datum | Example | Identifies |
|---|---|---|
| `SEMA_FW_VERSION` | `1.117.0` | SEMA Firmware |
| `SEMA_HW_VERSION` | `rev0` | Hardware revision |
| `SEMA_CONFIG_SCHEMA_VERSION` | `1` | Config schema |
| `SEMA_PROTOCOL_VERSION` | `1` | Protocol with external services |
| `library.json` version in Base | `0.14.1` | ESP32-Base package |
| Docs repository version | Independent | Documentation site |

Hardware revision changes when board or wiring changes; doesn't force MAJOR by
itself. Schema and protocol only increment per their own compatibility rules.

## 4. Deciding MAJOR, MINOR, or PATCH

Before publishing, identify who consumes the modified behavior:

| Change | Result |
|---|---|
| New compatible endpoint | MINOR |
| New JSON field with previous behavior intact | MINOR |
| Fix to reading, timeout, or validation | PATCH |
| Endpoint removed or renamed without compatible replacement | MAJOR |
| Existing field with incompatible meaning | MAJOR |
| Incompatible config format without migration | MAJOR |
| Automatic migration preserving config | MINOR, if adds functionality |
| Default pins forcing rewiring of existing installations | MAJOR |
| New optional board or sensor | MINOR |
| Internal rewrite with same API and config | None or PATCH if fixes defect |

A new hardware generation, many accumulated fixes, or a large rewrite don't
justify MAJOR if consumers don't need to adapt.

## 5. Pre-releases and Metadata

| Type | Example | Use |
|---|---|---|
| Alpha | `1.118.0-alpha.1` | Experimental; may change |
| Beta | `1.118.0-beta.1` | Complete functionality under test |
| Release candidate | `1.118.0-rc.1` | Final candidate; fixes only |
| Build | `1.118.0-beta.1+sha.1a2b3c4` | Traceability without altering precedence |

Ordering for same version:

```text
1.118.0-alpha.1 < 1.118.0-beta.1 < 1.118.0-rc.1 < 1.118.0
```

The real binary SHA-256 belongs in `firmware_manifest.json` and release notes;
it does not substitute the SemVer number.

## 6. Update Channels

| Channel | Accepted Versions | Use |
|---|---|---|
| `stable` | Final `X.Y.Z` | Production |
| `beta` | Final and `-beta.N` | Testing |
| `development` | Includes pre-releases | Development |

The channel doesn't change SemVer precedence nor allow installing a binary for
another board. Each artifact must match `SEMA_BOARD_ID`, flash, and partitions.

## 7. ESP32-Base Compatibility

Current table is in [Version Compatibility](Compatibilidad-de-versiones.md).
SEMA pins Base by tag; doesn't use `main` or a local path in production:

```ini
lib_deps =
    https://github.com/AlessandroKlein/ESP32-Base.git#v0.14.1
```

A Base update is adopted via an explicit SEMA change and its verifications. The
content of an already published tag is not changed.

## 8. Release Flow with `gh`

1. Determine increment per observable compatibility.
2. Update `include/core/Version.hpp` and the ten `platformio.ini` environments.
3. Update CHANGELOG without rewriting historical entries.
4. Execute and record actual build and test verifications; distinguish compilation
   from hardware execution.
5. Generate per-board artifacts and compute their real SHA-256.
6. Update OTA manifest only for supported targets; `demo` stays out of OTA.
7. Publish commit via `gh api` with fast-forward and no force.
8. Check with `gh release view vX.Y.Z` that release doesn't exist.
9. Create release with `gh release create`, targeting published commit and
   attaching verified artifacts.
10. Sync SEMA/Base Spanish and English pages in Docs repo.

Detailed operational commands and publishing policies are in
[Work Rules](REGLAS-DE-TRABAJO.md) and
[ADR 0015](adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md).

## 9. Historical Record

Previous versions of [CHANGELOG](CHANGELOG.md) and the
[per-file registry](Registro-de-cambios.md) describe their date's state. A
historical figure like `1.115.0` or Base `0.12.0` is not the current version and
must not be retroactively replaced in those entries.

The operative current version of this page is **SEMA 1.117.0 with ESP32-Base 0.14.1**.