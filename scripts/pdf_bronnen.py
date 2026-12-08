"""Bronbestanden in een catalogusleaf zoeken (.mvsa/.vsa/.mscz, tekstblad).

Verplaatst uit ``index_md_pdf`` (migratieplan stap 10); de catalogusmap is een parameter.
"""

from __future__ import annotations

from pathlib import Path

from pdf_onderdelen import _ref_sectie, _uv_base


def find_mvsa(catalogus: Path, uv_id: str) -> Path:
    base = _uv_base(uv_id)
    leaf = catalogus.joinpath(*base.split("/"))
    if not leaf.is_dir():
        raise FileNotFoundError(f"catalogusmap ontbreekt: {leaf}")
    mvsas = sorted(
        p
        for p in leaf.glob("*.mvsa")
        if not p.name.lower().endswith(".mscz.mvsa")
    )
    if not mvsas:
        raise FileNotFoundError(f"geen .mvsa in {leaf}")
    return mvsas[0]


def try_find_notation_source(catalogus: Path, uv_id: str) -> Path | None:
    """``.mvsa`` (bron) / ``.vsa`` / ``.mscz`` in de catalogusmap, of ``None``.

    Ontbrekende map → ``FileNotFoundError``.
    ``uv_id`` mag ``…@sectie`` bevatten (sectie wordt genegeerd voor de map).
    """
    base = _uv_base(uv_id)
    leaf = catalogus.joinpath(*base.split("/"))
    if not leaf.is_dir():
        raise FileNotFoundError(f"catalogusmap ontbreekt: {leaf}")
    from score_filenames import is_canonical_mvsa

    # ``{stam}.vsa.mvsa`` is uit de .vsa afgeleid: de .vsa blijft de bron (en
    # dus ``.vsa.svg`` in de pdf). Alleen bij een ``@sectie``-verwijzing telt
    # die afgeleide schets mee, omdat secties alleen in MVSA bestaan.
    sectie = _ref_sectie(uv_id)
    mvsas = sorted(
        p
        for p in leaf.glob("*.mvsa")
        if is_canonical_mvsa(p)
        or (
            sectie
            and p.name.lower().endswith(".vsa.mvsa")
        )
    )
    if mvsas:
        return mvsas[0]
    vsas = sorted(p for p in leaf.glob("*.vsa") if not p.name.lower().endswith(".mvsa.vsa"))
    if vsas:
        return vsas[0]
    from score_filenames import is_derived_mscz, is_print_mscz

    msczs = sorted(
        p
        for p in leaf.glob("*.mscz")
        if not is_print_mscz(p) and not is_derived_mscz(p)
    )
    if msczs:
        return msczs[0]
    return None


def find_notation_source(catalogus: Path, uv_id: str) -> Path:
    """Bron voor kale SVG: ``.mvsa``, anders ``.vsa``, anders ``.mscz``."""
    found = try_find_notation_source(catalogus, uv_id)
    if found is None:
        base = _uv_base(uv_id)
        leaf = catalogus.joinpath(*base.split("/"))
        raise FileNotFoundError(
            f"geen .mvsa/.vsa/.mscz in {leaf} (pdf.cmd plakt geen catalogus-PDF)"
        )
    return found


def leaf_has_tekstblad(catalogus: Path, uv_id: str) -> bool:
    leaf = catalogus.joinpath(*_uv_base(uv_id).split("/"))
    if not leaf.is_dir():
        return False
    return any(
        p.is_file()
        and "tekstblad" in p.name.lower()
        and p.suffix.lower() == ".md"
        for p in leaf.iterdir()
    )


def find_tekstblad_pdf(catalogus: Path, uv_id: str) -> Path | None:
    leaf = catalogus.joinpath(*_uv_base(uv_id).split("/"))
    if not leaf.is_dir():
        return None
    pdfs = sorted(
        p
        for p in leaf.iterdir()
        if p.is_file()
        and p.suffix.lower() == ".pdf"
        and ".tekstblad." in p.name.lower()
    )
    return pdfs[0] if pdfs else None


def find_tekstblad_md(catalogus: Path, uv_id: str) -> Path | None:
    leaf = catalogus.joinpath(*uv_id.split("/"))
    if not leaf.is_dir():
        return None
    mds = sorted(
        p
        for p in leaf.iterdir()
        if p.is_file()
        and p.suffix.lower() == ".md"
        and ".tekstblad." in p.name.lower()
    )
    return mds[0] if mds else None


def _leaf_dir(catalogus: Path, uv_id: str) -> Path:
    return catalogus.joinpath(*_uv_base(uv_id).split("/"))
