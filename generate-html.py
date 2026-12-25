#!/usr/bin/env python3
"""Generate Google Sites-ready HTML snippets from the legal Markdown files."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SITE_BASE_URL = "https://sites.google.com/view/cismypa"
PUBLISHED_STATE = ROOT / ".published.json"

DOCUMENTS = (
    ("datenschutz.md", "datenschutz.html", "de"),
    ("impressum.md", "impressum.html", "de"),
    ("legal-notice-en.md", "legal-notice-en.html", "en"),
    ("privacy-en.md", "privacy-en.html", "en"),
)

# Published Google Sites page for each Markdown source. The English pages
# live on a separate site.
PAGE_URLS = {
    "datenschutz.md": f"{SITE_BASE_URL}/datenschutz",
    "impressum.md": f"{SITE_BASE_URL}/impressum",
    "legal-notice-en.md": f"{SITE_BASE_URL}-en/legal-notice",
    "privacy-en.md": f"{SITE_BASE_URL}-en/privacy-policy",
}

STYLE = """<style>
.legal-doc {
  box-sizing: border-box;
  max-width: 900px;
  margin: 0 auto;
  color: #1f2933;
  font-family: Arial, Helvetica, sans-serif;
  font-size: 16px;
  line-height: 1.65;
}
.legal-doc *,
.legal-doc *::before,
.legal-doc *::after {
  box-sizing: inherit;
}
.legal-doc h1 {
  margin: 0 0 1rem;
  color: #111827;
  font-size: 2rem;
  line-height: 1.2;
}
.legal-doc h2 {
  margin: 1.75rem 0 0.65rem;
  color: #111827;
  font-size: 1.35rem;
  line-height: 1.3;
}
.legal-doc h3 {
  margin: 1.4rem 0 0.55rem;
  color: #111827;
  font-size: 1.1rem;
  line-height: 1.35;
}
.legal-doc p {
  margin: 0.8rem 0;
}
.legal-doc ul,
.legal-doc ol {
  margin: 0.8rem 0 0.8rem 1.35rem;
  padding: 0;
}
.legal-doc li {
  margin: 0.35rem 0;
}
.legal-doc a {
  color: #0b57d0;
  text-decoration: underline;
}
.legal-doc strong {
  color: #111827;
}
@media (max-width: 640px) {
  .legal-doc {
    font-size: 15px;
  }
  .legal-doc h1 {
    font-size: 1.65rem;
  }
  .legal-doc h2 {
    font-size: 1.2rem;
  }
}
</style>"""


def main() -> int:
    args = sys.argv[1:]
    if args not in ([], ["--paste"], ["--paste", "--all"]):
        print("Usage: generate-html.py [--paste [--all]]", file=sys.stderr)
        return 2

    status = generate()
    if status or not args:
        return status
    return paste_changed(include_unchanged="--all" in args)


def generate() -> int:
    pandoc = shutil.which("pandoc")
    for source_name, output_name, language in DOCUMENTS:
        source = ROOT / source_name
        output = ROOT / output_name

        if not source.exists():
            print(f"Missing source file: {source}", file=sys.stderr)
            return 1

        if pandoc:
            body = render_with_pandoc(pandoc, source)
        else:
            body = render_with_fallback(source.read_text(encoding="utf-8"))

        body = rewrite_internal_links(body)
        output.write_text(wrap_html(body, language), encoding="utf-8")
        print(f"Wrote {output.name}")

    return 0


def paste_changed(include_unchanged: bool) -> int:
    """Copy each changed HTML file to the clipboard, one after another."""
    state = (
        json.loads(PUBLISHED_STATE.read_text(encoding="utf-8"))
        if PUBLISHED_STATE.exists()
        else {}
    )
    pending = []
    for source_name, output_name, _ in DOCUMENTS:
        content = (ROOT / output_name).read_text(encoding="utf-8")
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if include_unchanged or state.get(output_name) != digest:
            pending.append((output_name, content, digest, PAGE_URLS[source_name]))

    if not pending:
        print("All pages already published. Use --paste --all to paste anyway.")
        return 0

    print(f"\n{len(pending)} page(s) to update: {', '.join(p[0] for p in pending)}")
    for index, (output_name, content, digest, page_url) in enumerate(pending, 1):
        copy_to_clipboard(content)
        print(
            f"\n[{index}/{len(pending)}] {output_name} is in the clipboard.\n"
            f"  Page: {page_url}\n"
            "  In the Sites editor: click the embed > Edit > select all > paste > Next > Insert."
        )
        answer = input("  Enter = done, s = skip, q = quit: ").strip().lower()
        if answer == "q":
            break
        if answer == "s":
            continue
        state[output_name] = digest
        PUBLISHED_STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    print("\nNow click Publish in Google Sites.")
    return 0


def copy_to_clipboard(text: str) -> None:
    if sys.platform == "darwin":
        command = ["pbcopy"]
    elif sys.platform == "win32":
        command = ["clip"]
    elif shutil.which("wl-copy"):
        command = ["wl-copy"]
    else:
        command = ["xclip", "-selection", "clipboard"]
    encoding = "utf-16" if sys.platform == "win32" else "utf-8"
    subprocess.run(command, input=text.encode(encoding), check=True)


def render_with_pandoc(pandoc: str, source: Path) -> str:
    result = subprocess.run(
        [pandoc, str(source), "--from", "gfm", "--to", "html5", "--wrap=none"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def render_with_fallback(markdown: str) -> str:
    """Render the small Markdown subset used by this repository."""
    lines = markdown.splitlines()
    html_lines: list[str] = []
    paragraph: list[str] = []
    in_list = False

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            html_lines.append(f"<p>{render_inline(' '.join(paragraph))}</p>")
            paragraph = []

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            html_lines.append("</ul>")
            in_list = False

    for line in lines:
        stripped = line.strip()

        if not stripped:
            flush_paragraph()
            close_list()
            continue

        heading = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading:
            flush_paragraph()
            close_list()
            level = len(heading.group(1))
            html_lines.append(
                f"<h{level}>{render_inline(heading.group(2))}</h{level}>"
            )
            continue

        if stripped.startswith("- "):
            flush_paragraph()
            if not in_list:
                html_lines.append("<ul>")
                in_list = True
            html_lines.append(f"<li>{render_inline(stripped[2:])}</li>")
            continue

        close_list()
        paragraph.append(stripped)

    flush_paragraph()
    close_list()
    return "\n".join(html_lines)


def render_inline(text: str) -> str:
    parts: list[str] = []
    cursor = 0

    for match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", text):
        parts.append(render_inline_text(text[cursor : match.start()]))
        label = render_inline_text(match.group(1))
        href = html.escape(match.group(2), quote=True)
        parts.append(f'<a href="{href}">{label}</a>')
        cursor = match.end()

    parts.append(render_inline_text(text[cursor:]))
    return "".join(parts)


def render_inline_text(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = escaped.replace("&lt;br&gt;", "<br>")
    escaped = escaped.replace("&lt;br/&gt;", "<br>")
    escaped = escaped.replace("&lt;br /&gt;", "<br>")
    return escaped


def rewrite_internal_links(body: str) -> str:
    for md_path, site_url in PAGE_URLS.items():
        body = body.replace(f'href="{md_path}"', f'href="{site_url}"')
        body = body.replace(f"href='{md_path}'", f"href='{site_url}'")
    return body


def wrap_html(body: str, language: str) -> str:
    return f'{STYLE}\n<article class="legal-doc" lang="{language}">\n{body}\n</article>\n'


if __name__ == "__main__":
    raise SystemExit(main())
