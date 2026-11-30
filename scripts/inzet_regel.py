"""Regel "Inzet ..." boven een stuk in VSA-notatie op de blad-PDF.

De beginnoten komen uit VSA-tooling (``vsa.beginnoten``); hier staat alleen
welke bron telt en hoe de regel luidt. Zelfde bronkeuze als de knop Inzet op
het scherm. Contract: docs/specs/schermpartituur.md §2.5.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from cli_style import info

try:
    from vsa import beginnoten
except ImportError:  # vsa-tooling van vóór vsa.beginnoten (vsa-tooling.pin)
    beginnoten = None


@lru_cache(maxsize=None)
def _meld_te_oude_tooling() -> None:
    info(
        "  WAARSCHUWING: geen inzetregel in de PDF; deze VSA-tooling kent "
        "vsa.beginnoten nog niet (zie vsa-tooling.pin)."
    )


def inzet_bron(source: Path) -> Path | None:
    """Bestand met de beginnoten bij een stuk dat als VSA op het blad staat.

    ``None`` als *source* geen ``.vsa`` is (dan staan er al noten). Anders de
    vierstemmige from-ir van de map (eigen bron vóór de afgeleide
    ``.vsa.mvsa``); zonder from-ir de ``.vsa`` zelf (alleen de melodie).
    """
    if source.suffix.lower() != ".vsa":
        return None
    vierstemmig = sorted(
        (
            p
            for p in source.parent.glob("*.from-ir.musicxml")
            if ".translit" not in p.name and "@" not in p.name
        ),
        key=lambda p: (".vsa.mvsa" in p.name.lower(), p.name.lower()),
    )
    return vierstemmig[0] if vierstemmig else source


def _toonsoort(bron: Path) -> str | None:
    """Van dezelfde bron als de noten; ``None`` bij oudere VSA-tooling."""
    naam = (
        "toonsoort_uit_musicxml"
        if bron.name.endswith(".from-ir.musicxml")
        else "toonsoort_uit_vsa"
    )
    functie = getattr(beginnoten, naam, None)
    if functie is None:
        return None
    try:
        return functie(bron)
    except Exception as fout:  # noqa: BLE001 - de noten zijn nog steeds bruikbaar
        info(f"  WAARSCHUWING: geen toonsoort voor {bron.name}: {fout}")
        return None


def _merk(octaaf: int) -> str:
    return ("+" if octaaf > 0 else "-") * abs(octaaf)


def _naam(naam: str) -> str:
    """Notennaam met muziektekens: ``Bes`` -> ``B\u266d``, ``Fis`` -> ``F\u266f``."""
    stam, rest = naam[:1], naam[1:]
    if rest.startswith("is"):
        return stam + "\u266f" * rest.count("is")
    return stam + "\u266d" * rest.count("s")


def _graad(graad: str) -> str:
    """``bti`` -> ``\u266dti``, ``#fa`` -> ``\u266ffa``."""
    kaal = graad.lstrip("b#")
    voor = graad[: len(graad) - len(kaal)]
    return voor.replace("b", "\u266d").replace("#", "\u266f") + kaal


def inzet_regel(source: Path) -> str | None:
    """Bijv. ``F majeur; SATB: A,F,C-,F- (mi,do,so-,do-)``; ``None`` = geen regel."""
    bron = inzet_bron(source)
    if bron is None:
        return None
    if beginnoten is None:
        _meld_te_oude_tooling()
        return None
    try:
        if bron.name.endswith(".from-ir.musicxml"):
            noten = beginnoten.beginnoten_uit_musicxml(bron)
        else:
            noten = beginnoten.beginnoot_uit_vsa(bron)
    except Exception as fout:  # noqa: BLE001 - blad blijft maakbaar zonder regel
        info(f"  WAARSCHUWING: geen inzetregel voor {bron.name}: {fout}")
        return None
    if not noten:
        return None
    stemmen = "".join(n.stem for n in noten)
    # + of - : boven of onder het do-octaaf (oudere VSA-tooling: geen teken).
    merk = [_merk(getattr(n, "octaaf", 0)) for n in noten]
    graden = ",".join(_graad(n.graad) + m for n, m in zip(noten, merk))
    namen = ",".join(_naam(n.naam) + m for n, m in zip(noten, merk))
    toonsoort = _toonsoort(bron)
    if toonsoort:
        grondtoon, _, geslacht = toonsoort.partition(" ")
        toonsoort = f"{_naam(grondtoon)} {geslacht}"
    voor = f"{toonsoort}; " if toonsoort else ""
    kop = f"{stemmen}: " if stemmen else ""
    return f"{voor}{kop}{namen} ({graden})"
