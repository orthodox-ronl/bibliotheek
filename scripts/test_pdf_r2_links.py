"""Templates voor de blad-PDF-links (docs/plans/pdf-r2.md).

Hugo maakt sleutels onder ``params`` klein (``isset`` is hoofdlettergevoelig)
en houdt de koppeltekens van een databestand. Beide fouten stuurden elke
download op de preview naar R2 ``production/`` (404).
"""

from __future__ import annotations

import re
from pathlib import Path

PARTIALS = Path(__file__).resolve().parents[1] / "layouts" / "partials"
NAMEN = ("pdf-asset-url.html", "pdf-r2-development-banner.html", "pagina-acties.html")


def test_isset_met_kleine_letters() -> None:
    for naam in NAMEN:
        tekst = (PARTIALS / naam).read_text(encoding="utf-8")
        for sleutel in re.findall(r'isset \$\w*[Cc]fg "(\w+)"', tekst):
            assert sleutel == sleutel.lower(), f"{naam}: isset {sleutel}"


def test_manifest_met_bestandsnaam() -> None:
    for naam in NAMEN[:2]:
        tekst = (PARTIALS / naam).read_text(encoding="utf-8")
        assert '"pdf-r2-development"' in tekst, naam
        assert "Data.pdf_r2_development" not in tekst, naam


ROOT = Path(__file__).resolve().parents[1]


def test_manifest_niet_in_git() -> None:
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/pdf-r2-development.json" in gi.splitlines()


def test_serve_kiest_r2_map() -> None:
    serve = (ROOT / "scripts" / "serve.cmd").read_text(encoding="utf-8")
    assert "--r2" in serve
    assert "--write-manifest-from-r2" in serve
    assert "hugo.pdf-assets.local-production.toml" in serve
    overlay = (ROOT / "hugo.pdf-assets.local-production.toml").read_text(encoding="utf-8")
    assert "allowDevelopmentOverrides = false" in overlay
    assert "preferLocal = true" in overlay
