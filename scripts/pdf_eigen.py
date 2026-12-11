"""Muziek op de blad-PDF met de eigen muziekrenderer van VSA-tooling.

Een blad-PDF bestaat in drie standen, dezelfde als het ``{}``-menu op het scherm
(docs/specs/schermpartituur.md §2.2):

* ``noten``      eigen muziekrenderer, alleen de noten (zo opent een stuk,
  tenzij ``weergave:`` iets anders zegt);
* ``vsanoten``   eigen muziekrenderer, noten met VSA;
* ``musescore``  de MuseScore-SVG naast de bron.

Een ``.mvsa`` opent in de stand Noten (``is_eigen``). Een ``.vsa`` zonder
``.mvsa`` ernaast opent in VSA-notatie, maar krijgt in de standen Noten en
Noten + VSA een eenstemmige partituur van de eigen renderer (``tekent_vsa``,
dezelfde regel als ``build_scherm_svg.extra_bronnen``). Een ``.mscz``,
handmatig print-blad of stuk met ``schrift=`` ziet er in elke stand hetzelfde
uit.
"""

from __future__ import annotations

import atexit
import shutil
import tempfile
from pathlib import Path

NOTEN = "noten"
VSANOTEN = "vsanoten"
MUSESCORE = "musescore"
STANDEN = (NOTEN, VSANOTEN, MUSESCORE)
# De blad-PDF zonder keuze van de lezer: elk stuk in de stand waarin het opent.
STANDAARD = ""
_BEELD = {NOTEN: "notes", VSANOTEN: "vsa-notes"}

# Breedte van een notenregel in tekeneenheden van de renderer. Smaller = grotere
# letters op A4 en meer regels. Op het scherm is dat 1270; op papier iets
# smaller, zodat de letters groter zijn dan in de MuseScore-versie.
BREEDTE = 1150.0
# Binnen pdf-bijelkaar: de breedte waarbij de letters op één blad het grootst zijn.
BREEDTES_BIJELKAAR = (1270.0, 1350.0, 1450.0, 1550.0, 1650.0, 1750.0, 1900.0, 2100.0)
# systemen=N zoekt de regelbreedte in dit bereik (stap 25).
BREEDTE_ZOEK_MIN, BREEDTE_ZOEK_MAX, BREEDTE_ZOEK_STAP = 700, 2400, 25
# Het plaatje is zoveel breder dan de notenregel (marges van de renderer).
RAND = 50.0

_cache: dict[tuple, Path | None] = {}
_map: Path | None = None


def is_eigen(source: Path) -> bool:
    """Tekent de eigen renderer dit stuk op de blad-PDF (en standaard op het scherm)?"""
    naam = source.name.lower()
    if not naam.endswith(".mvsa") or naam.endswith(".mscz.mvsa"):
        return False
    if not source.is_file():
        return False
    # Een map met een handmatig print-blad toont dat blad; niet zelf tekenen.
    return not any(source.parent.glob("*.print.*"))


def tekent_vsa(source: Path) -> bool:
    """Tekent de eigen renderer deze ``.vsa`` in de standen Noten en Noten + VSA?

    Zoals op het scherm (``build_scherm_svg.extra_bronnen``): een ``.vsa``
    (geen ``.syl.vsa``) in een map zonder ``.mvsa`` en zonder print-blad.
    """
    naam = source.name.lower()
    if not naam.endswith(".vsa") or naam.endswith(".syl.vsa"):
        return False
    if not source.is_file():
        return False
    map_ = source.parent
    if any(map_.glob("*.print.*")):
        return False
    return not any(p.name.lower().endswith(".mvsa") for p in map_.iterdir())


def tekent(source: Path) -> bool:
    """Kan de eigen renderer dit stuk op de blad-PDF tekenen (in enige stand)?"""
    return is_eigen(source) or tekent_vsa(source)


def renderer_bestanden() -> list[Path]:
    """Code waarvan een eigen tekening afhangt (versheid van de blad-PDF)."""
    from vsa import eigen_svg

    return [Path(__file__), Path(eigen_svg.__file__)]


def _werkmap() -> Path:
    global _map
    if _map is None:
        _map = Path(tempfile.mkdtemp(prefix="pdf-eigen-"))
        atexit.register(shutil.rmtree, _map, True)
    return _map


def _translit_keuze(source: Path, modus: str | None) -> str | None:
    """Zelfde keuze als bij de MuseScore-SVG: ``latn`` / ``cyrl`` / ``both`` / niets."""
    if not modus:
        return None
    from translit_svg_products import (
        MODUS_BEIDE,
        beide_modus_for_source,
        translit_modi_for_source,
    )

    keuze = modus.casefold()
    if keuze == MODUS_BEIDE:
        keuze = beide_modus_for_source(source) or ""
    return keuze if keuze in translit_modi_for_source(source) else None


def plaatje(
    source: Path,
    sectie: str | None,
    stand: str,
    modus: str | None,
    breedte: float,
    meld,
) -> Path | None:
    """SVG van de eigen renderer, of ``None`` als dit stuk niet te tekenen is."""
    keuze = _translit_keuze(source, modus)
    sleutel = (source.resolve(), sectie, stand, keuze, breedte, source.stat().st_mtime_ns)
    if sleutel in _cache:
        return _cache[sleutel]
    from vsa.eigen_svg import export_mvsa_to_eigen_svg, export_vsa_to_eigen_svg

    doel = _werkmap() / f"{len(_cache)}.svg"
    opties = dict(
        view=_BEELD[stand],
        translit=keuze is not None,
        translit_modus=None if keuze in (None, "both") else keuze,
        system_width=breedte,
    )
    try:
        if source.suffix.lower() == ".vsa":
            export_vsa_to_eigen_svg(source, doel, **opties)
        else:
            export_mvsa_to_eigen_svg(source, doel, section_id=sectie, **opties)
    except Exception as exc:  # noqa: BLE001 - één stuk mag de bouw niet stoppen
        meld(
            f"  WAARSCHUWING: de eigen muziekrenderer kan {source.name} niet tekenen "
            f"({type(exc).__name__}: {exc}). Op de PDF staat de MuseScore-versie. "
            "Oplossing: herstel de bron, of meld de fout bij VSA-tooling."
        )
        doel = None
    _cache[sleutel] = doel
    return doel
