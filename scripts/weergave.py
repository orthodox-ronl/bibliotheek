"""Weergave van een muziekstuk: in welke stand een stuk opent.

Een stuk heeft hooguit drie standen: ``vsa`` (VSA-notatie), ``noten`` en
``vsanoten`` (eigen muziekrenderer). ``weergave=`` op bieb/muziek, of
``weergave:`` in de blad-``index.md``, zegt waarmee het opent
(docs/specs/schermpartituur.md §2.1). Zelfde regels als
``layouts/partials/bieb-score.html``.
"""

from __future__ import annotations

import re
from pathlib import Path

from score_filenames import is_afgeleide_vsa

VSA = "vsa"
PARTITUUR = "partituur"
# Waarden die ``weergave:`` / ``weergave=`` ook mag hebben: een partituur die
# opent in de stand Noten + VSA. ``musescore`` is een oude waarde: die opent
# nu in de stand Noten (er staan geen MuseScore-plaatjes meer op de site).
NOTEN_VSA = "noten-vsa"
MUSESCORE = "musescore"
WAARDEN = (VSA, PARTITUUR, NOTEN_VSA, MUSESCORE)
# Waarde -> stand (zelfde namen als pdf_eigen: vsa, noten, vsanoten).
_STAND = {VSA: "vsa", PARTITUUR: "noten", NOTEN_VSA: "vsanoten", MUSESCORE: "noten"}

VARIANT_GLOB = "index.md.weergave-*.pdf"
_FRONT = re.compile(r"\A﻿?---\r?\n(.*?)\r?\n---", re.S)
_VELD = re.compile(r"(?m)^weergave:[ \t]*[\"']?([A-Za-z]+)[\"']?[ \t]*(?:#.*)?$")


def soort_van_svg(name: str) -> str | None:
    """``vsa`` / ``partituur`` voor een schermplaatje, anders ``None``."""
    n = name.lower()
    if "@" in n or ".translit" in n:
        return None
    if n.endswith(".vsa.svg") and ".vsa.mvsa." not in n:
        return VSA
    if n.endswith((".mvsa.svg", ".mscz.svg")):
        return PARTITUUR
    return None


def _rang(source: Path) -> tuple[int, str]:
    n = source.name.lower()
    if n.endswith(".mvsa") and not n.endswith((".vsa.mvsa", ".mscz.mvsa")):
        return (0, n)
    if n.endswith(".mvsa"):
        return (1, n)
    return (2, n)


def bronnen_per_weergave(leaf: Path) -> dict[str, Path]:
    """Per aanwezige weergave de bron waarvan het schermplaatje komt."""
    found: dict[str, list[Path]] = {}
    for svg in leaf.glob("*.svg"):
        soort = soort_van_svg(svg.name)
        source = svg.with_name(svg.name[: -len(".svg")])
        # Een VSA-weergave op verzoek telt alleen waar de plek erom vraagt.
        if soort and source.is_file() and not is_afgeleide_vsa(source):
            found.setdefault(soort, []).append(source)
    return {soort: min(paths, key=_rang) for soort, paths in found.items()}


def blad_weergave(leaf: Path) -> str | None:
    """``weergave:`` uit de frontmatter van de blad-``index.md``."""
    index = leaf / "index.md"
    if not index.is_file():
        return None
    front = _FRONT.match(index.read_text(encoding="utf-8"))
    if not front:
        return None
    m = _VELD.search(front.group(1))
    return controleer(m.group(1), str(index)) if m else None


def controleer(value: str, waar: str) -> str:
    v = value.strip().lower()
    if v not in WAARDEN:
        raise ValueError(
            f"{waar}: weergave={value!r} onbekend. "
            f"Oplossing: kies {', '.join(WAARDEN[:-1])} of {WAARDEN[-1]}."
        )
    return v


def soort(waarde: str) -> str:
    """``vsa`` of ``partituur``: welk plaatje bij een gevraagde waarde hoort."""
    return VSA if waarde == VSA else PARTITUUR


def stand(waarde: str | None) -> str | None:
    """Stand waarmee een stuk opent bij deze waarde; ``None`` = niets gevraagd."""
    return _STAND.get(waarde or "")


def variant_pad(md_path: Path, stand: str = "") -> Path:
    """Blad-PDF voor een schermstand; ``""`` is de standaard (elk stuk zoals het opent)."""
    if not stand:
        return md_path.with_name(f"{md_path.name}.pdf")
    return md_path.with_name(f"{md_path.name}.weergave-{stand}.pdf")
