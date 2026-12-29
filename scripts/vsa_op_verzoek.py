"""VSA-weergave op verzoek: ``{stam}.mvsa`` ook als ``.vsa``-plaatje tonen.

De ``.mvsa`` blijft de enige bron. Vraagt een pagina bij zo'n stuk om
``weergave="vsa"`` of ``schrift=``, dan hoort naast de bron een afgeleide
``{stam}.mvsa.vsa`` met ``.svg`` en translit-``.svg``'s. Vraagt geen pagina
er meer om, dan worden die bestanden weer weggehaald. Uit de afgeleide
``.vsa`` komt verder niets (geen mxl, mp3, lyrics of nieuwe ``.mvsa``).

Contract: docs/specs/schermpartituur.md §2.1a. De slots horen bij het
mvsa-spoor (``sync_mvsa_products``), dus ``plan``, ``check`` en ``fix``
volgen vanzelf.

``python scripts/vsa_op_verzoek.py`` maakt alleen wat ontbreekt of verouderd
is (voor ``serve``); weghalen doet ``fix`` / ``products --kinds mvsa``.
"""

from __future__ import annotations

import argparse
import re
import sys
from functools import lru_cache
from pathlib import Path

from cli_style import check_call, detail
from product_meta import source_sha256
from score_filenames import is_afgeleide_vsa, is_canonical_mvsa, is_print_mscz

REPO_ROOT = Path(__file__).resolve().parents[1]
CONTENT = REPO_ROOT / "content-source"
#: Mappen waarvan de pagina's niets kunnen vragen (onaf werk, voorbeeldtekst).
_GEEN_PAGINAS = ("input", "handleiding")
_BRON_SHA = re.compile(r"(?m)^  bron-sha256: ([0-9a-f]{64})$")
_HERKOMST = re.compile(r"(?m)^herkomst:\n")


def afgeleid_pad(mvsa: Path) -> Path:
    """``naam.mvsa`` → ``naam.mvsa.vsa``."""
    return mvsa.with_name(f"{mvsa.name}.vsa")


def mvsa_bron_van_leaf(leaf: Path) -> Path | None:
    """De ``.mvsa`` waaruit een VSA-weergave gemaakt mag worden, anders ``None``.

    Alleen als de map geen eigen ``.vsa`` heeft: die gaat altijd voor.
    """
    from sync_vsa_products import folder_is_handmatig

    if not leaf.is_dir() or folder_is_handmatig(leaf):
        return None
    if any(not is_afgeleide_vsa(p) for p in leaf.glob("*.vsa")):
        return None
    bronnen = sorted(
        p for p in leaf.glob("*.mvsa") if is_canonical_mvsa(p) and not is_print_mscz(p)
    )
    return bronnen[0] if bronnen else None


@lru_cache(maxsize=None)
def gevraagde_leaves(content: Path = CONTENT) -> frozenset[Path]:
    """Catalogusmappen waarvoor een pagina om de VSA-weergave vraagt."""
    import index_md_pdf as pdf
    import weergave

    uit: set[Path] = set()
    for md in sorted(content.rglob("*.md")):
        rel = md.relative_to(content).parts
        if rel[0] in _GEEN_PAGINAS or md.name.endswith(".tekstblad.md"):
            continue
        text = md.read_text(encoding="utf-8")
        if "bieb" not in text and "muziek" not in text:
            continue
        try:
            flows = pdf.parse_page_flows(text)
        except (ValueError, FileNotFoundError):
            continue  # kapotte pagina: check_index_md_pdf en Hugo melden dat
        for flow in flows:
            for item in flow.items:
                if not isinstance(item, pdf.MusicItem) or "@" in item.uv_id:
                    continue
                leaf = pdf._leaf_dir(item.uv_id)
                if not leaf.is_dir():
                    continue
                if item.schrift or (
                    item.weergave or weergave.blad_weergave(leaf)
                ) == weergave.VSA:
                    uit.add(leaf.resolve())
    return frozenset(uit)


def is_gevraagd(mvsa: Path) -> bool:
    leaf = mvsa.parent.resolve()
    return leaf in gevraagde_leaves() and mvsa_bron_van_leaf(mvsa.parent) == mvsa


def _bron_klopt(mvsa: Path) -> bool:
    vsa = afgeleid_pad(mvsa)
    if not vsa.is_file():
        return False
    gevonden = _BRON_SHA.search(vsa.read_text(encoding="utf-8"))
    return bool(gevonden) and gevonden[1] == source_sha256(mvsa)


def is_vers(mvsa: Path) -> bool:
    """``.mvsa.vsa`` past bij de bron en zijn plaatjes passen bij hem."""
    from street_meta import stamp_ok_or_meta
    from sync_vsa_products import _stamp_ok_svg, product_svg_for_vsa
    from translit_svg_products import translit_svgs_fresh

    if not _bron_klopt(mvsa):
        return False
    vsa = afgeleid_pad(mvsa)
    digest = source_sha256(vsa)
    return stamp_ok_or_meta(
        vsa,
        required_keys={"svg"},
        stamp_ok=_stamp_ok_svg(product_svg_for_vsa(vsa), digest),
    ) and translit_svgs_fresh(vsa, digest)


def bestanden(mvsa: Path) -> list[Path]:
    """Alles wat bij de afgeleide VSA-weergave van ``mvsa`` hoort."""
    naam = afgeleid_pad(mvsa).name
    return sorted(
        p
        for p in mvsa.parent.iterdir()
        if p.name == naam or p.name.startswith(f"{naam}.")
    )


def maak(mvsa: Path, *, dry_run: bool = False) -> Path:
    """Schrijf ``.mvsa.vsa`` (``mvsa vsa``) plus kale en translit-SVG's."""
    from sync_vsa_products import sync_one

    vsa = afgeleid_pad(mvsa)
    detail(f"  EXP  {mvsa.name} -> mvsa vsa → {vsa.name} (op verzoek)")
    if dry_run:
        return vsa
    check_call(
        [sys.executable, "-m", "vsa.cli_mvsa", "vsa", str(mvsa), "-o", str(vsa)],
        cwd=str(REPO_ROOT),
    )
    text = vsa.read_text(encoding="utf-8")
    nieuw, n = _HERKOMST.subn(
        f"herkomst:\n  bron-sha256: {source_sha256(mvsa)}\n", text, count=1
    )
    if not n:
        raise RuntimeError(
            f"{vsa.name}: 'mvsa vsa' schreef geen 'herkomst:'-blok. "
            "Oplossing: controleer de versie van VSA-tooling."
        )
    vsa.write_text(nieuw, encoding="utf-8", newline="\n")
    sync_one(vsa, dry_run=False, do_from_ir=False, do_svg=True)
    return vsa


def verwijder(mvsa: Path, *, dry_run: bool = False) -> None:
    for pad in bestanden(mvsa):
        detail(f"  DEL  {pad.name} (geen pagina vraagt er meer om)")
        if not dry_run:
            pad.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Maak de VSA-weergaven die pagina's bij een .mvsa vragen."
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    for leaf in sorted(gevraagde_leaves()):
        mvsa = mvsa_bron_van_leaf(leaf)
        if mvsa and not is_vers(mvsa):
            print(f"VSA-weergave maken bij {mvsa.name}", flush=True)
            maak(mvsa, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="vsa_op_verzoek"))
