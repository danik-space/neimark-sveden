#!/usr/bin/env python3
"""Build a static GitHub Pages site from the Tilda /sveden export.

Source files under pages/ and css/custom.css are read-only inputs.
The generated site is written to dist/.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
MANIFEST_PATH = ROOT / "manifest.json"
CUSTOM_CSS_PATH = ROOT / "css" / "custom.css"

NOMINIFY_RE = re.compile(
    r"<!-- nominify begin -->(.*?)<!-- nominify end -->",
    re.DOTALL,
)
HREF_RE = re.compile(
    r"""(?P<attr>\bhref\s*=\s*)(?P<quote>["'])(?P<url>.*?)(?P=quote)""",
    re.IGNORECASE | re.DOTALL,
)
SVEDEN_PATH_RE = re.compile(
    r"^/sveden(?:/(?P<slug>[^/?#]+))?/?(?P<suffix>[?#].*)?$"
)

LOGO_URL = (
    "https://static.tildacdn.com/tild3636-3365-4162-b031-343130636131/"
    "__2023-03-20__144614.png"
)
BRAND_TEXT = "Университет НЕЙМАРК · Сведения об образовательной организации"

EXPERTS_CSS = [
    "https://static.tildacdn.com/css/tilda-grid-3.0.min.css",
    "https://static.tildacdn.com/ws/project69121409/tilda-blocks-page483945909.min.css",
    "https://static.tildacdn.com/css/tilda-animation-2.0.min.css",
    "https://static.tildacdn.com/css/tilda-popup-1.1.min.css",
    "https://static.tildacdn.com/css/tilda-forms-1.0.min.css",
    "https://static.tildacdn.com/css/tilda-menu-widgeticons-1.0.min.css",
    "https://static.tildacdn.com/css/fonts-tildasans.css",
]
EXPERTS_JS = [
    "https://static.tildacdn.com/js/tilda-scripts-3.0.min.js",
    "https://static.tildacdn.com/ws/project69121409/tilda-blocks-page483945909.min.js",
    "https://static.tildacdn.com/js/tilda-lazyload-1.0.min.js",
    "https://static.tildacdn.com/js/tilda-animation-2.0.min.js",
    "https://static.tildacdn.com/js/tilda-zero-1.2.min.js",
    "https://static.tildacdn.com/js/tilda-popup-1.0.min.js",
    "https://static.tildacdn.com/js/tilda-forms-1.0.min.js",
    "https://static.tildacdn.com/js/tilda-menu-1.0.min.js",
    "https://static.tildacdn.com/js/tilda-menu-widgeticons-1.0.min.js",
    "https://static.tildacdn.com/js/tilda-animation-sbs-1.0.min.js",
    "https://static.tildacdn.com/js/tilda-zero-scale-1.0.min.js",
]
# Tilda block HTML calls t_onReady/t_onFuncLoad while parsing, so the stub
# must be in <head> before the experts records.
EXPERTS_READY_STUB = """
function t_onReady(func) {
  if (document.readyState !== "loading") { func(); }
  else { document.addEventListener("DOMContentLoaded", func); }
}
function t_onFuncLoad(funcName, okFunc, time) {
  if (typeof window[funcName] === "function") { okFunc(); }
  else { setTimeout(function () { t_onFuncLoad(funcName, okFunc, time); }, time || 100); }
}
""".strip()

SHELL_CSS = """
:root {
  --nm-bg: #151c22;
  --nm-accent: #fd9968;
  --nm-text: #ffffff;
  --nm-muted: #b9cbdf;
  --nm-bar: #10161b;
  --nm-line: rgba(253, 153, 104, 0.35);
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  background: var(--nm-bg);
  color: var(--nm-text);
  font-family: 'Paratype-Biform-Regularwoff', Arial, sans-serif;
}
html:has(body.blind-mode),
body.blind-mode,
body.blind-mode:has(.nm-sv-wrap) {
  background: #000000 !important;
  background-color: #000000 !important;
  color: #ffffff !important;
}
.nm-shell-header {
  position: sticky;
  top: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 52px;
  padding: 8px 16px;
  background: var(--nm-bar);
  border-bottom: 1px solid var(--nm-line);
}
.nm-shell-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  color: var(--nm-text);
  text-decoration: none;
}
.nm-shell-brand img {
  width: 28px;
  height: 28px;
  object-fit: contain;
  flex: 0 0 auto;
}
.nm-shell-brand span {
  font-size: 13.5px;
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.nm-shell-blind {
  flex: 0 0 auto;
  appearance: none;
  border: 1px solid var(--nm-accent);
  background: transparent;
  color: var(--nm-accent);
  border-radius: 6px;
  padding: 6px 10px;
  font: inherit;
  font-size: 12.5px;
  cursor: pointer;
}
.nm-shell-blind:hover,
.nm-shell-blind[aria-pressed="true"] {
  background: var(--nm-accent);
  color: var(--nm-bg);
}
.nm-shell-main { min-height: calc(100vh - 104px); }
.nm-shell-footer {
  padding: 12px 16px 16px;
  border-top: 1px solid var(--nm-line);
  color: var(--nm-muted);
  font-size: 12.5px;
  text-align: center;
}
.nm-shell-footer a { color: var(--nm-accent); text-decoration: none; }
.nm-experts-note {
  max-width: 1180px;
  margin: 0 auto;
  padding: 16px 20px 0;
  color: var(--nm-muted);
  font-size: 14px;
}
.nm-experts-note a { color: var(--nm-accent); }
#allrecords .record[off="y"],
#allrecords .tmod { display: none !important; }
#allrecords { background: #ffffff; color: #111111; }
body.blind-mode,
body.blind-mode .nm-shell-header,
body.blind-mode .nm-shell-footer,
body.blind-mode #allrecords {
  background: #000000 !important;
  color: #ffffff !important;
}
body.blind-mode .nm-shell-header,
body.blind-mode .nm-shell-footer {
  border-color: #ffffff;
}
body.blind-mode a,
body.blind-mode .nm-shell-brand,
body.blind-mode .nm-shell-footer a {
  color: #00ffff !important;
}
body.blind-mode .nm-shell-blind {
  border-color: #ffffff;
  color: #ffffff;
}
body.blind-mode .nm-shell-blind[aria-pressed="true"] {
  background: #ffffff;
  color: #000000;
}
body.blind-mode #allrecords,
body.blind-mode #allrecords .t-rec,
body.blind-mode #allrecords .t396__artboard,
body.blind-mode #allrecords .t396__carrier,
body.blind-mode #allrecords .t396__filter {
  background: #000000 !important;
  background-color: #000000 !important;
}
body.blind-mode #allrecords .t-section__title,
body.blind-mode #allrecords .t527__persname,
body.blind-mode #allrecords .t527__persdescr,
body.blind-mode #allrecords .t527__perstext,
body.blind-mode #allrecords .t-name,
body.blind-mode #allrecords .t-descr,
body.blind-mode #allrecords .t-text,
body.blind-mode #allrecords .t-title,
body.blind-mode #allrecords .tn-atom,
body.blind-mode #allrecords .t758__link-item,
body.blind-mode #allrecords .t-menu__link-item {
  color: #ffffff !important;
}
body.blind-mode #allrecords a,
body.blind-mode #allrecords .tn-atom a {
  color: #00ffff !important;
}
@media (max-width: 720px) {
  .nm-shell-header { align-items: flex-start; flex-direction: column; }
  .nm-shell-brand span { white-space: normal; }
}
""".strip()

# T123 pages inject their own <style> into <body>, which can override head CSS.
# These rules are emitted after page content so blind-mode stays fully black.
BLIND_MODE_LATE_CSS = """
html:has(body.blind-mode),
body.blind-mode,
body.blind-mode:has(.nm-sv-wrap),
body.blind-mode .nm-sv-wrap {
  background: #000000 !important;
  background-color: #000000 !important;
  color: #ffffff !important;
}
""".strip()

SHELL_JS = """
(function () {
  var KEY = "nm-sveden-blind-mode";
  var btn = document.getElementById("nm-blind-toggle");
  if (!btn) return;
  function apply(on) {
    document.body.classList.toggle("blind-mode", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
    btn.textContent = on ? "Обычная версия" : "Версия для слабовидящих";
  }
  apply(window.localStorage.getItem(KEY) === "1");
  btn.addEventListener("click", function () {
    var on = !document.body.classList.contains("blind-mode");
    window.localStorage.setItem(KEY, on ? "1" : "0");
    apply(on);
  });
})();
""".strip()


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


# Tilda exported this page as /sveden/edustandarts. The published address
# keeps the capital letter used by the section links: /sveden/eduStandarts.
PUBLIC_OUTPUT_SLUGS = {
    "edustandarts": "eduStandarts",
}


def output_slug(slug: str) -> str:
    return PUBLIC_OUTPUT_SLUGS.get(slug, slug)


def page_output_path(slug: str, root_copy: bool = False) -> Path:
    if root_copy:
        return Path("index.html")
    if slug == "index":
        return Path("sveden") / "index.html"
    return Path("sveden") / output_slug(slug) / "index.html"


def relative_href(from_file: Path, to_file: Path) -> str:
    rel = os.path.relpath(to_file, start=from_file.parent)
    return rel.replace(os.sep, "/")


def extract_page_html(slug: str, source_html: str) -> str:
    blocks = NOMINIFY_RE.findall(source_html)
    if blocks:
        return "\n".join(html.unescape(block).strip() for block in blocks)
    if slug == "experts":
        return source_html
    raise RuntimeError(
        f"Page {slug!r} has no T123 nominify block and is not the experts page"
    )


def rewrite_internal_links(
    content: str,
    current_file: Path,
    slug_targets: dict[str, Path],
) -> str:
    def replace(match: re.Match[str]) -> str:
        url = match.group("url")
        rewritten = rewrite_url(url, current_file, slug_targets)
        return f"{match.group('attr')}{match.group('quote')}{rewritten}{match.group('quote')}"

    return HREF_RE.sub(replace, content)


def rewrite_url(url: str, current_file: Path, slug_targets: dict[str, Path]) -> str:
    stripped = url.strip()
    lower = stripped.lower()
    if (
        not stripped
        or lower.startswith(("http://", "https://", "mailto:", "tel:", "javascript:"))
        or stripped.startswith("#")
        or stripped.startswith("//")
    ):
        return url

    if stripped == "/" or stripped.startswith("/#") or stripped.startswith("/?"):
        suffix = stripped[1:]
        return relative_href(current_file, Path("index.html")) + suffix

    matched = SVEDEN_PATH_RE.match(stripped)
    if not matched:
        return url

    slug = matched.group("slug") or "index"
    suffix = matched.group("suffix") or ""
    target = slug_targets.get(slug)
    if target is None:
        raise RuntimeError(f"Unknown internal /sveden link: {url}")
    return relative_href(current_file, target) + suffix


def experts_assets_head() -> str:
    links = "\n".join(
        f'  <link rel="stylesheet" href="{html.escape(href, quote=True)}">'
        for href in EXPERTS_CSS
    )
    scripts = "\n".join(
        f'  <script src="{html.escape(src, quote=True)}" charset="utf-8" defer></script>'
        for src in EXPERTS_JS
    )
    return (
        f"{links}\n"
        f"  <script>\n{EXPERTS_READY_STUB}\n  </script>\n"
        f"{scripts}"
    )


def wrap_document(
    *,
    title: str,
    css_href: str,
    home_href: str,
    sveden_href: str,
    body_html: str,
    slug: str,
    pageid: str,
) -> str:
    extra_head = experts_assets_head() + "\n" if slug == "experts" else ""
    extra_body = (
        "  <script>window.allrecords=document.getElementById('allrecords');</script>\n"
        if slug == "experts"
        else ""
    )
    if slug == "experts":
        content = (
            f'<p class="nm-experts-note"><a href="{html.escape(sveden_href, quote=True)}">'
            "← К оглавлению раздела</a></p>\n"
            '<div id="allrecords" class="t-records t-records_visible" '
            'data-hook="blocks-collection-content-node" data-tilda-project-id="69121409" '
            f'data-tilda-page-id="{html.escape(str(pageid), quote=True)}" '
            'data-tilda-page-alias="sveden/experts" data-tilda-lazy="yes">\n'
            f"{body_html}\n"
            "</div>"
        )
    else:
        content = body_html

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
{extra_head}  <link rel="stylesheet" href="{html.escape(css_href, quote=True)}">
  <style>
{SHELL_CSS}
  </style>
</head>
<body>
  <header class="nm-shell-header">
    <a class="nm-shell-brand" href="{html.escape(home_href, quote=True)}">
      <img src="{html.escape(LOGO_URL, quote=True)}" alt="">
      <span>{html.escape(BRAND_TEXT)}</span>
    </a>
    <button type="button" class="nm-shell-blind" id="nm-blind-toggle" aria-pressed="false">
      Версия для слабовидящих
    </button>
  </header>
  <main class="nm-shell-main">
{content}
  </main>
  <footer class="nm-shell-footer">
    АНО ВО «Университет НЕЙМАРК» ·
    <a href="{html.escape(sveden_href, quote=True)}">Сведения об образовательной организации</a>
  </footer>
  <script>
{SHELL_JS}
  </script>
  <style>
{BLIND_MODE_LATE_CSS}
  </style>
{extra_body}</body>
</html>
"""


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_edustandarts_redirect() -> None:
    """Keep the Tilda export path working after the published slug gained a capital S."""
    target = Path("sveden") / "edustandarts" / "index.html"
    canonical = "../eduStandarts/"
    document = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="refresh" content="0; url={canonical}">
  <link rel="canonical" href="{canonical}">
  <title>Образовательные стандарты и требования</title>
</head>
<body>
  <p><a href="{canonical}">Образовательные стандарты и требования</a></p>
</body>
</html>
"""
    write_text(DIST / target, document)
    print("built edustandarts redirect")


def build() -> None:
    manifest = load_json(MANIFEST_PATH)
    pages = manifest.get("pages") or []
    if len(pages) != 18:
        raise RuntimeError(f"Expected 18 pages in manifest.json, got {len(pages)}")

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    assets_dir = DIST / "assets"
    assets_dir.mkdir()
    shutil.copy2(CUSTOM_CSS_PATH, assets_dir / "custom.css")

    slug_targets = {
        page["slug"]: page_output_path(page["slug"]) for page in pages
    }
    slug_targets["eduStandarts"] = page_output_path("edustandarts")
    slug_targets["edustandarts"] = page_output_path("edustandarts")

    built = 0
    for page in pages:
        slug = page["slug"]
        meta = load_json(ROOT / page["meta_file"])
        source_html = (ROOT / page["html_file"]).read_text(encoding="utf-8")
        body_html = extract_page_html(slug, source_html)
        title = meta.get("meta_title") or meta.get("title") or page.get("title") or slug
        pageid = str(meta.get("pageid") or page.get("pageid") or "")

        outputs = [page_output_path(slug)]
        if slug == "index":
            outputs.append(page_output_path(slug, root_copy=True))

        for output_rel in outputs:
            css_href = relative_href(output_rel, Path("assets") / "custom.css")
            home_href = relative_href(output_rel, Path("index.html"))
            sveden_href = relative_href(output_rel, Path("sveden") / "index.html")
            rewritten = rewrite_internal_links(body_html, output_rel, slug_targets)
            document = wrap_document(
                title=title,
                css_href=css_href,
                home_href=home_href,
                sveden_href=sveden_href,
                body_html=rewritten,
                slug=slug,
                pageid=pageid,
            )
            write_text(DIST / output_rel, document)
        built += 1
        print(f"built {slug}")

    write_edustandarts_redirect()
    print(f"OK: built {built} pages into {DIST}")


if __name__ == "__main__":
    build()
