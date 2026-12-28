"""Valida el sitio antes de publicarlo: enlaces internos, anclas y JSON embebido.

Uso: python tools/check-site.py   (sale con código 1 si algo está roto)
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SRC = Path(__file__).resolve().parent.parent / "src"
PENDIENTES = {"favicon.ico"}  # aún no existe (ver TODO.md)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.add(value)
            elif name in ("href", "src", "data-src") and value:
                self.links.append(value)


def main():
    # los builds de juegos se copian tal cual desde Godot: no se validan
    files = [f for f in SRC.rglob("*.html") if "games" not in f.relative_to(SRC).parts]
    pages, errors = {}, []

    for f in files:
        text = f.read_text(encoding="utf-8")
        pages[f] = Page()
        pages[f].feed(text)
        for block in re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', text, re.S):
            try:
                json.loads(block)
            except ValueError as e:
                errors.append(f"{f.relative_to(SRC)}: JSON inválido: {e}")

    for f, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (f.parent / unquote(url.path)).resolve() if url.path else f
            if target.name in PENDIENTES:
                continue
            if not target.exists():
                errors.append(f"{f.relative_to(SRC)}: no existe {link}")
            elif url.fragment and target in pages and url.fragment not in pages[target].ids:
                errors.append(f"{f.relative_to(SRC)}: ancla inexistente {link}")

    print("\n".join(errors) if errors else f"OK: {len(files)} páginas sin enlaces rotos")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
