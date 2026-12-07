"""Links en knoppen die naar een bestand of pagina wijzen: het doel moet bestaan.

Controleert (zonder browser-klik) op een steekproef van pagina's de interne links,
plaatjes, scripts en stylesheets. Externe adressen worden niet opgehaald."""

from __future__ import annotations

import posixpath
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

import pytest
from conftest import BASIS, SITE_DIR
from paginas import KENMERKEN, alle_paginas, paginas_met

ATTR = {"a": "href", "img": "src", "script": "src", "link": "href", "source": "src", "audio": "src", "iframe": "src"}
NEGEER_SCHEMA = ("mailto:", "tel:", "javascript:", "data:", "blob:", "#")


class _Verzamel(HTMLParser):
    def __init__(self):
        super().__init__()
        self.doelen: list[tuple[str, str, bool]] = []  # (tag, url, is_knop)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        sleutel = ATTR.get(tag)
        if sleutel and a.get(sleutel):
            knop = "btn" in (a.get("class") or "").split() or "data-pagina-pdf-download" in a
            self.doelen.append((tag, a[sleutel], knop))


def _bestaat(url: str, vanaf: str) -> bool:
    p = urlparse(url)
    if p.scheme in ("http", "https"):
        if not url.startswith(BASIS):
            return True  # extern: niet controleren
        pad = p.path
    elif url.startswith("//"):
        return True
    else:
        pad = p.path if p.path.startswith("/") else posixpath.normpath(vanaf.rstrip("/") + "/" + p.path)
        if not p.path:  # alleen '?x' of '#x': dezelfde pagina
            return True
    pad = unquote(pad)
    rel = pad.lstrip("/")
    doel = SITE_DIR / rel
    # Hugo: /a/b/ -> /a/b/index.html; ook /a/b (zonder slash) werkt op de meeste servers.
    return doel.is_file() or (doel / "index.html").is_file()


def _steekproef() -> list[str]:
    paginas = list(alle_paginas())
    keuze = set(paginas[::6])
    for k in KENMERKEN:
        keuze.update(paginas_met(k, 3))
    return sorted(keuze)


# Bekende gebreken die al bestonden toen deze test werd toegevoegd. Staat er een regel
# die niet meer voorkomt, dan meldt de test dat (verwijder hem dan hier).
BEKEND = {
    ("/handleiding/vsa/maken-en-wijzigen/", "../../../demo/"): "oude, al bestaande gebroken link (WERKVERDELING, handleiding brontypen)",
}


def test_interne_links_en_bestanden_bestaan():
    kapot: dict[str, list[str]] = {}
    gezien: set[tuple[str, str]] = set()
    steekproef = _steekproef()
    for adres in steekproef:
        rel = adres.strip("/")
        f = SITE_DIR / rel / "index.html" if rel else SITE_DIR / "index.html"
        v = _Verzamel()
        v.feed(f.read_text(encoding="utf-8", errors="replace"))
        for tag, url, knop in v.doelen:
            if url.startswith(NEGEER_SCHEMA):
                continue
            if not _bestaat(url, adres):
                if (adres, url) in BEKEND:
                    gezien.add((adres, url))
                    continue
                kapot.setdefault(adres, []).append(f"<{tag}> {url}" + ("  [knop]" if knop else ""))
    import warnings

    for sleutel in set(BEKEND) - gezien:
        if sleutel[0] in steekproef:
            warnings.warn(f"bekend gebrek {sleutel} komt niet meer voor: haal het uit BEKEND", stacklevel=1)
    if kapot:
        regels = [f"{a}\n      " + "\n      ".join(sorted(set(lijst))[:6]) for a, lijst in list(kapot.items())[:25]]
        pytest.fail(f"{len(kapot)} pagina('s) met links naar iets dat niet bestaat:\n  " + "\n  ".join(regels))
