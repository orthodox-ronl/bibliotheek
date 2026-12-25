"""Gegevens voor de oefenspeler op de site: de lijst met stukken en de streepjes.

Wordt aangeroepen door ``fingerprint_musicxml.py`` (dus overal waar de
MusicXML-fingerprints worden gemaakt: serve, build, check en de Pages-build).
Schrijft, in ``static/oefenspeler/`` (staat in .gitignore):

- ``lijst.json``  alle stukken uit de catalogus, voor het zoeken op naam; elk
  stuk is de partituurversie (``.from-ir.musicxml``: bogen, volta's, tekens,
  pauzes en transliteratie als tweede tekstlaag);
- ``vsa/<fingerprint>.json``  lettergrepen met VSA-tekens en omschrijving, per
  stuk waar precies een ``.vsa`` naast staat (nodig voor '+Streepjes').

De adressen in ``lijst.json`` zijn relatief aan /oefenspeler/ (``../mxl/c/..``),
zodat ze op elke tak van de site kloppen.
"""

from __future__ import annotations

import json
from pathlib import Path

import oefenspeler

ROOT = Path(__file__).resolve().parents[1]
UIT = ROOT / "static" / "oefenspeler"


def _sleutel(pad: Path, root: Path) -> str:
    """Sleutel in musicxml-fp.json (zie fingerprint_musicxml.content_key)."""
    rel = pad.relative_to(root / "content-source").as_posix()
    return f"mxl/{rel}".replace("/", "__")


def _svg_stam(map_rel: str, root: Path) -> tuple[str, bool] | None:
    """(adres tot ``.eigen-``, heeft ``.oefen.svg``) van de plaatjes van de site-renderer.

    Zelfde voorkeur als ``layouts/partials/score-noten-bron.html``: .mvsa, dan
    .vsa.mvsa, dan .mscz, dan .vsa. Alleen als ``static/scherm`` al gebouwd is.
    """
    mapje = root / "static" / "scherm" / "catalogus" / map_rel
    if not mapje.is_dir():
        return None
    beste: tuple[int, str] | None = None
    for f in mapje.glob("*.eigen-notes.svg"):
        stam = f.name[: -len(".eigen-notes.svg")]
        s = stam.lower()
        if "@" in s:
            continue
        rang = 0 if s.endswith(".mvsa") and not s.endswith(".vsa.mvsa") else 1 if s.endswith(".vsa.mvsa") else 2 if s.endswith(".mscz") else 3 if s.endswith(".vsa") else 9
        if beste is None or rang < beste[0]:
            beste = (rang, stam)
    if beste is None:
        return None
    stam = beste[1]
    return f"scherm/catalogus/{map_rel}/{stam}.eigen-", (mapje / f"{stam}.eigen-notes.oefen.svg").is_file()


def plaatjes_bijwerken(root: Path = ROOT, uit: Path | None = None) -> int:
    """Zet bij de stukken in ``lijst.json`` waar de schermplaatjes staan (svg, oefen).

    ``lijst.json`` wordt gemaakt voordat ``build_scherm_svg.py`` draait; dit vult
    daarna aan wat toen nog niet bestond. Geeft het aantal stukken met plaatjes terug.
    """
    pad = (uit or root / "static" / "oefenspeler") / "lijst.json"
    if not pad.is_file():
        return 0
    lijst = json.loads(pad.read_text(encoding="utf-8"))
    aantal = 0
    for stuk in lijst:
        stuk.pop("svg", None)
        stuk.pop("oefen", None)
        svg = _svg_stam(stuk["map"], root)
        if svg:
            stuk["svg"] = f"../{svg[0]}"
            if svg[1]:
                stuk["oefen"] = True
            aantal += 1
    pad.write_text(json.dumps(lijst, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return aantal


def schrijf(mapping: dict[str, str], root: Path = ROOT, uit: Path | None = None) -> int:
    """Schrijf lijst.json en vsa/*.json; geef het aantal stukken terug."""
    uit = uit or root / "static" / "oefenspeler"
    bron = root / "content-source" / "catalogus"
    paden = list(bron.rglob("*.from-ir.musicxml"))
    paden = [p for p in paden if "input" not in p.relative_to(root).parts]
    gekozen = [p for p in oefenspeler.kies_bestanden(paden) if _sleutel(p, root) in mapping]
    per_map = [p.parent for p in gekozen]
    vsa_map = uit / "vsa"
    vsa_map.mkdir(parents=True, exist_ok=True)
    lijst: list[dict[str, str | bool]] = []
    houden: set[str] = set()
    for p in gekozen:
        naam = oefenspeler.naam_van(p, root)
        if per_map.count(p.parent) == 1:
            naam = naam.split(" (")[0]
        url = mapping[_sleutel(p, root)]
        stuk = {"naam": naam, "url": f"../{url}", "map": p.parent.relative_to(bron).as_posix()}
        svg = _svg_stam(stuk["map"], root)
        if svg:
            stuk["svg"] = f"../{svg[0]}"
            if svg[1]:
                stuk["oefen"] = True
        vsa = oefenspeler.vsa_bron(p)
        if vsa:
            doel = vsa_map / f"{Path(url).stem}.json"
            if not doel.is_file() or doel.stat().st_mtime < vsa.stat().st_mtime:
                gegevens = oefenspeler.vsa_gegevens(vsa)
                if gegevens:
                    doel.write_text(json.dumps(gegevens, ensure_ascii=False), encoding="utf-8", newline="\n")
            if doel.is_file():
                stuk["vsa"] = f"vsa/{doel.name}"
                houden.add(doel.name)
        lijst.append(stuk)
    for oud in vsa_map.glob("*.json"):
        if oud.name not in houden:
            oud.unlink()
    (uit / "lijst.json").write_text(json.dumps(lijst, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return len(lijst)
