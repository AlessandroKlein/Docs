#!/usr/bin/env python3
"""Validate the canonical SEMA and ESP32-Base ES/EN documentation trees."""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml
from mkdocs import plugins as mkdocs_plugins
from mkdocs.utils import get_relative_url
from mkdocs_redirects.plugin import get_html_path, get_relative_html_path, write_html


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SECTIONS = ("sema", "esp32-base")
REDIRECT_HOOK = "scripts/validate_docs.py"
REQUIRED_REDIRECTS = {
    "sema/GUIA.md": "sema/Guia-de-inicio.md",
    "sema/CONTINUACION.md": "sema/Evolucion.md",
    "sema/PENDIENTES.md": "sema/Mejoras-y-roadmap.md",
    "sema/MEJORAS.md": "sema/Mejoras-y-roadmap.md",
    "sema/REPO-BASE-PLAN.md": "sema/adr/0015-esp32-base-v0-14-y-publicacion-con-gh.md",
}


_documentation_pages: dict[str, dict] = {}


@mkdocs_plugins.event_priority(-200)
def on_files(files, config, **kwargs):
    """Capture localized page URLs after i18n has processed the file tree."""
    i18n = config.plugins.get("i18n")
    language = i18n.current_language if i18n is not None else ""
    _documentation_pages[language] = {
        page.src_path.replace("\\", "/"): page for page in files.documentation_pages()
    }


@mkdocs_plugins.event_priority(-200)
def on_post_page(output, page, config, **kwargs):
    """Point head alternates at locale roots so Material fetches real sitemaps."""
    i18n = config.plugins.get("i18n")
    if i18n is None:
        return output

    def locale_root(match: re.Match) -> str:
        language = match.group(1)
        root = "./" if language == i18n.default_language else f"{language}/"
        href = get_relative_url(root, page.url)
        return f'<link rel="alternate" href="{href}" hreflang="{language}">'

    return re.sub(
        r'<link rel="alternate" href="[^"]*" hreflang="([^"]+)">',
        locale_root,
        output,
    )


@mkdocs_plugins.event_priority(-200)
def on_post_build(config, **kwargs):
    """Emit default-locale redirects without translated-build overwrites."""
    i18n = config.plugins.get("i18n")
    if i18n is not None and i18n.building:
        return
    language = i18n.default_language if i18n is not None else ""
    pages = _documentation_pages.get(language, {})
    use_directory_urls = config.get("use_directory_urls")
    for source, destination in config.get("extra", {}).get("redirect_maps", {}).items():
        localized_destination = f"{language}/{destination}" if language else destination
        page = pages.get(localized_destination)
        if page is None:
            raise RuntimeError(f"Redirect target does not exist: {localized_destination}")
        target = get_relative_html_path(source, page.url, use_directory_urls)
        write_html(config["site_dir"], get_html_path(source, use_directory_urls), target)
    if i18n is not None:
        sitemap = Path(config["site_dir"]) / "sitemap.xml"
        if sitemap.is_file():
            for language in i18n.build_languages:
                if language != i18n.default_language:
                    localized_sitemap = Path(config["site_dir"]) / language / "sitemap.xml"
                    localized_sitemap.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(sitemap, localized_sitemap)


class MkDocsLoader(yaml.SafeLoader):
    """Safe YAML loader that accepts MkDocs Material's Python name tags."""


def _python_name(loader: MkDocsLoader, _suffix: str, node: yaml.Node) -> str:
    return loader.construct_scalar(node)


MkDocsLoader.add_multi_constructor("tag:yaml.org,2002:python/name", _python_name)


def load_config() -> tuple[dict, dict[str, str]]:
    config = yaml.load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"), MkDocsLoader)
    redirects = config.get("extra", {}).get("redirect_maps", {})
    return config, redirects


def nav_paths(value, found: set[str]) -> None:
    if isinstance(value, str):
        if value.endswith(".md"):
            found.add(value)
    elif isinstance(value, list):
        for item in value:
            nav_paths(item, found)
    elif isinstance(value, dict):
        for item in value.values():
            nav_paths(item, found)


def relative_link_target(link: str) -> str | None:
    link = link.strip()
    if link.startswith("<") and ">" in link:
        link = link[1 : link.index(">")]
    else:
        # Remove an optional Markdown title while retaining paths with escaped spaces.
        link = re.split(r"\s+[\"']", link, maxsplit=1)[0]
    link = link.split("#", 1)[0].split("?", 1)[0]
    if not link or link.startswith(("/", "#")):
        return None
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", link):
        return None
    return unquote(link)


FENCED_BLOCK_RE = re.compile(
    r"^[ \t]*(`{3,}|~{3,})[^\n]*\n.*?^[ \t]*\1[ \t]*$",
    flags=re.MULTILINE | re.DOTALL,
)
INLINE_CODE_RE = re.compile(r"(`+)(.*?)\1", flags=re.DOTALL)
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def mirror_technical_signature(text: str) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    fenced = [match.group(0) for match in FENCED_BLOCK_RE.finditer(text)]
    prose = FENCED_BLOCK_RE.sub("", text)
    inline = INLINE_CODE_RE.findall(prose)
    links = MARKDOWN_LINK_RE.findall(prose)
    return fenced, inline, links


def validate_links(path: Path, redirects: dict[str, str], errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    for match in MARKDOWN_LINK_RE.finditer(text):
        target = relative_link_target(match.group(1))
        if target is None:
            continue
        resolved = (path.parent / target).resolve()
        if resolved.is_file():
            continue
        try:
            docs_relative = resolved.relative_to(DOCS / "es").as_posix()
        except ValueError:
            docs_relative = ""
        if docs_relative in redirects:
            destination = (DOCS / "es" / redirects[docs_relative]).resolve()
            if destination.is_file():
                continue
        errors.append(f"{path.relative_to(ROOT)}: broken link {match.group(1)}")


def main() -> int:
    errors: list[str] = []
    config, redirects = load_config()
    if REDIRECT_HOOK not in config.get("hooks", []):
        errors.append(f"redirects: missing required hook {REDIRECT_HOOK}")
    listed: set[str] = set()
    nav_paths(config.get("nav", []), listed)

    canonical: set[str] = set()
    for section in SECTIONS:
        for path in sorted((DOCS / "es" / section).rglob("*.md")):
            relative = path.relative_to(DOCS / "es").as_posix()
            canonical.add(relative)
            if relative not in listed:
                errors.append(f"{relative}: missing from nav")
            mirror = DOCS / "en" / relative
            if not mirror.is_file():
                errors.append(f"{relative}: missing English mirror docs/en/{relative}")
                continue
            source_text = path.read_text(encoding="utf-8")
            mirror_text = mirror.read_text(encoding="utf-8")
            if not mirror_text.strip():
                errors.append(f"{mirror.relative_to(ROOT)}: empty English mirror")
            elif mirror_text == source_text:
                errors.append(f"{mirror.relative_to(ROOT)}: mirror is not translated")
            if mirror_text.strip():
                source_signature = mirror_technical_signature(source_text)
                mirror_signature = mirror_technical_signature(mirror_text)
                if source_signature != mirror_signature:
                    errors.append(
                        f"{mirror.relative_to(ROOT)}: code or link targets differ from canonical"
                    )

    for section in SECTIONS:
        for path in sorted((DOCS / "en" / section).rglob("*.md")):
            relative = path.relative_to(DOCS / "en").as_posix()
            if relative not in canonical:
                errors.append(f"{relative}: obsolete English mirror")

    for relative in sorted(listed):
        if relative.startswith(SECTIONS):
            if not (DOCS / "es" / relative).is_file():
                errors.append(f"nav: missing page docs/es/{relative}")
            if relative not in canonical:
                errors.append(f"nav: page was not discovered docs/es/{relative}")

    for source, destination in REQUIRED_REDIRECTS.items():
        if redirects.get(source) != destination:
            errors.append(f"redirect {source}: expected {destination}")

    for source, destination in sorted(redirects.items()):
        if source.startswith(SECTIONS) and (DOCS / "es" / source).is_file():
            errors.append(f"redirect {source}: legacy source still exists")
        target = DOCS / "es" / destination
        if not target.is_file():
            errors.append(f"redirect {source}: missing destination {destination}")
        elif destination not in listed:
            errors.append(f"redirect {source}: destination not in nav {destination}")

    for section in SECTIONS:
        for locale in ("es", "en"):
            for path in sorted((DOCS / locale / section).rglob("*.md")):
                validate_links(path, redirects, errors)

    if errors:
        for error in sorted(errors):
            print(error, file=sys.stderr)
        return 1
    if redirects != REQUIRED_REDIRECTS:
        print("redirects: unexpected additional mappings", file=sys.stderr)
        return 1
    print("OK: SEMA and ESP32-Base docs validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
