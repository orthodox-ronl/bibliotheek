"""Schermplaatjes van de eigen muziekrenderer voor de site (``{}``-menu: Noten, Noten + VSA).

Per catalogus-``.mvsa`` (en per ``@sectie`` die een pagina gebruikt) maakt dit
script twee SVG's met de eigen muziekrenderer van VSA-tooling
(``vsa.eigen_svg``, dezelfde code als ``mvsa svg --engine eigen``):

* ``{stam}.mvsa.eigen-notes.svg``      beeld ``notes`` (alleen de noten)
* ``{stam}.mvsa.eigen-vsa-notes.svg``  beeld ``vsa-notes`` (noten met VSA)

Ze komen onder ``static/scherm/<pad van de uitvoeringsvorm>/``. Het zijn
bouwresultaten voor Hugo (niet in git; geen product voor check/fix), net als
``static/inzet/``. Een plaatje wordt overgeslagen als bron en tooling niet
veranderd zijn (herkomststempel in de SVG). Een mislukt stuk geeft een
waarschuwing; dat stuk krijgt dan geen Noten-keuze in het ``{}``-menu.

Contract: docs/specs/schermpartituur.md §2.2.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

CONTENT = REPO_ROOT / "content-source"
CATALOGUS = CONTENT / "catalogus"
UITVOER = REPO_ROOT / "static" / "scherm"
BEELDEN = ("notes", "vsa-notes")
STEMPEL_RE = re.compile(r"<!-- vsa-scherm bron=([0-9a-f]{64}) tooling=([0-9a-f]{64}) -->")


def tooling_hash() -> str:
    """Hash over alle ``vsa``-bronbestanden en lettertypen die het plaatje bepalen."""
    import vsa

    pakket = Path(vsa.__file__).resolve().parent
    h = hashlib.sha256()
    for p in sorted(pakket.rglob("*.py")):
        h.update(p.relative_to(pakket).as_posix().encode())
        h.update(p.read_bytes())
    assets = pakket.parents[1] / "assets" / "fonts"
    if assets.is_dir():
        for p in sorted(assets.rglob("*")):
            if p.is_file() and p.suffix.lower() in {".otf", ".woff2", ".ttf"}:
                h.update(p.name.encode())
                h.update(p.read_bytes())
    return h.hexdigest()


def doel_pad(mvsa: Path, beeld: str, sectie: str | None) -> Path:
    naam = mvsa.name if not sectie else f"{mvsa.name}@{sectie}"
    rel = mvsa.parent.relative_to(CONTENT)
    return UITVOER / rel / f"{naam}.eigen-{beeld}.svg"


def is_actueel(doel: Path, bron_sha: str, tool_sha: str) -> bool:
    if not doel.is_file():
        return False
    try:
        kop = doel.read_text(encoding="utf-8")[:600]
    except OSError:
        return False
    m = STEMPEL_RE.search(kop)
    return bool(m and m.group(1) == bron_sha and m.group(2) == tool_sha)


def schrijf_met_stempel(doel: Path, bron_sha: str, tool_sha: str) -> None:
    tekst = doel.read_text(encoding="utf-8")
    stempel = f"<!-- vsa-scherm bron={bron_sha} tooling={tool_sha} -->\n"
    i = tekst.find("<svg")
    if i < 0:
        raise ValueError("geen <svg>-element")
    doel.write_text(tekst[:i] + stempel + tekst[i:], encoding="utf-8", newline="\n")


def te_maken(secties: dict[str, set[str]]) -> list[tuple[Path, str | None]]:
    from sync_mvsa_products import collect_mvsa

    from catalogus_sectie import mvsa_in_uv_dir

    werk: list[tuple[Path, str | None]] = [(m, None) for m in collect_mvsa(CATALOGUS)]
    for uv_id, ids in sorted(secties.items()):
        mvsa = mvsa_in_uv_dir(CATALOGUS.joinpath(*uv_id.split("/")))
        if mvsa is None:
            continue
        werk.extend((mvsa, s) for s in sorted(ids))
    return werk


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--force", action="store_true", help="Alles opnieuw maken.")
    ap.add_argument("--strict", action="store_true", help="Exit 1 bij een mislukt stuk.")
    ap.add_argument("-q", "--quiet", action="store_true")
    args = ap.parse_args(argv)

    from vsa.eigen_svg import EigenSvgError, export_mvsa_to_eigen_svg

    from catalogus_sectie import collect_sectie_refs

    tool_sha = tooling_hash()
    werk = te_maken(collect_sectie_refs(CONTENT))
    gemaakt = overgeslagen = mislukt = 0
    for mvsa, sectie in werk:
        bron_sha = hashlib.sha256(mvsa.read_bytes()).hexdigest()
        for beeld in BEELDEN:
            doel = doel_pad(mvsa, beeld, sectie)
            if not args.force and is_actueel(doel, bron_sha, tool_sha):
                overgeslagen += 1
                continue
            try:
                export_mvsa_to_eigen_svg(mvsa, doel, view=beeld, section_id=sectie)
                schrijf_met_stempel(doel, bron_sha, tool_sha)
            except Exception as exc:  # noqa: BLE001 - één stuk mag de bouw niet stoppen
                mislukt += 1
                doel.unlink(missing_ok=True)
                naam = mvsa.name if not sectie else f"{mvsa.name}@{sectie}"
                kind = "fout" if isinstance(exc, EigenSvgError) else type(exc).__name__
                print(
                    f"WAARSCHUWING: geen {beeld}-plaatje voor {naam} ({kind}: {exc}). "
                    "Dat stuk toont op de site alleen de gewone SVG.",
                    file=sys.stderr,
                )
                continue
            gemaakt += 1
    if not args.quiet:
        print(
            f"Schermplaatjes (eigen muziekrenderer): {gemaakt} gemaakt, "
            f"{overgeslagen} actueel, {mislukt} mislukt."
        )
    return 1 if (mislukt and args.strict) else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="build_scherm_svg"))
