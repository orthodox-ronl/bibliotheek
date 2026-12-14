"""Muziek op de blad-PDF met de eigen muziekrenderer van VSA-tooling.

Een blad heeft dezelfde standen als het ``{}``-menu op het scherm
(docs/specs/schermpartituur.md §2.2):

* ``vsa``        de VSA-notatie (het ``.vsa``-plaatje);
* ``noten``      eigen muziekrenderer, alleen de noten;
* ``vsanoten``   eigen muziekrenderer, noten met VSA.

Elk stuk heeft een deel van die standen (``noten_bron``: is er iets om te
tekenen; een ``.vsa``-bron: is er VSA-notatie). Een stuk zonder de gekozen
stand blijft in de stand waarin het opent. MuseScore-plaatjes komen niet meer
op het blad, behalve een handmatig print-blad (``*.print.*``), dat altijd zo
blijft.
"""

from __future__ import annotations

import atexit
import shutil
import tempfile
from pathlib import Path

VSA = "vsa"
NOTEN = "noten"
VSANOTEN = "vsanoten"
STANDEN = (VSA, NOTEN, VSANOTEN)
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


def heeft_print(map_: Path) -> bool:
    """Handmatig print-blad in de map: daar tekent de build nooit zelf."""
    return any(map_.glob("*.print.*"))


def noten_bron(source: Path) -> Path | None:
    """Bron voor Noten / Noten + VSA bij dit stuk, of ``None`` (niets te tekenen).

    Zelfde regel als ``scripts/build_scherm_svg.py`` (scherm):

    * een ``.mvsa`` tekent zichzelf (ook een ``@sectie`` en een ``.vsa.mvsa``);
    * een VSA-weergave op verzoek (``.mvsa.vsa``): de ``.mvsa`` waar hij uit komt;
    * bij een ``.vsa``: de ``.vsa.mvsa`` ernaast (meerstemmig, uit een template),
      anders een import-``.mscz.mvsa`` in de map, anders de ``.vsa`` zelf (eenstemmig);
    * bij een ``.mscz``: de import-``.mscz.mvsa`` ernaast;
    * nooit in een map met een handmatig print-blad.
    """
    if not source.is_file() or heeft_print(source.parent):
        return None
    naam = source.name.lower()
    if naam.endswith(".mvsa"):
        return source
    if naam.endswith(".mvsa.vsa"):
        # VSA-weergave op verzoek: de partituur komt uit de .mvsa zelf.
        mvsa = source.with_name(source.name[: -len(".vsa")])
        return mvsa if mvsa.is_file() else None
    if naam.endswith(".vsa") and not naam.endswith(".syl.vsa"):
        schets = source.with_name(source.name + ".mvsa")
        if schets.is_file():
            return schets
        imports = sorted(source.parent.glob("*.mscz.mvsa"))
        return imports[0] if imports else source
    if naam.endswith(".mscz"):
        # Import-bewerkvorm van een MuseScore-bestand.
        ingelezen = source.with_name(source.name + ".mvsa")
        return ingelezen if ingelezen.is_file() else None
    return None


def tekent(source: Path) -> bool:
    """Kan de eigen renderer dit stuk op de blad-PDF tekenen (in enige stand)?"""
    return noten_bron(source) is not None


def renderer_bestanden() -> list[Path]:
    """Code waarvan een eigen tekening afhangt (versheid van de blad-PDF)."""
    from vsa import eigen_svg

    pakket = Path(eigen_svg.__file__).parent
    # De renderer is verdeeld over eigen_svg*.py, eigen_marks.py en de glyphs.
    modules = sorted([*pakket.glob("eigen_*.py"), pakket / "bravura_glyphs.py"])
    return [Path(__file__), *(p for p in modules if p.is_file())]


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
            f"({type(exc).__name__}: {exc}). Op de PDF staat de VSA-notatie, of "
            "anders het bestaande plaatje. "
            "Oplossing: herstel de bron, of meld de fout bij VSA-tooling."
        )
        doel = None
    _cache[sleutel] = doel
    return doel
