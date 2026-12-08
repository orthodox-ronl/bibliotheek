"""Schermplaatjes van de eigen muziekrenderer voor de site (``{}``-menu: Noten, Noten + VSA).

Per bron (en per ``@sectie`` die een pagina gebruikt) maakt dit script twee
beelden met de eigen muziekrenderer van VSA-tooling (``vsa.eigen_svg``, dezelfde
code als ``mvsa svg --engine eigen``):

* ``{naam}.eigen-notes.svg``      beeld ``notes`` (alleen de noten)
* ``{naam}.eigen-vsa-notes.svg``  beeld ``vsa-notes`` (noten met VSA)

en per beeld de transliteratie-varianten die bij het stuk horen
(``….translit-latn.svg``, ``….translit-cyrl.svg``, ``….translit-beide.svg``;
zelfde regel als de translit-SVG's: ``translit_modi_for_source``).

Bronnen (``{naam}`` = bestandsnaam van de bron, zodat het plaatje bij de kale
``{naam}.svg`` van de pagina past): canonieke ``.mvsa`` en schets-``.vsa.mvsa``;
een import-``.mscz.mvsa`` (plaatje heet naar de ``.mscz``) en een ``.vsa``
zonder ``.vsa.mvsa`` (via een tijdelijke MusicXML-omzetting), telkens alleen als
de map niet al een canonieke ``.mvsa`` heeft.

Ze komen onder ``static/scherm/<pad van de uitvoeringsvorm>/``. Het zijn
bouwresultaten voor Hugo (niet in git; geen product voor check/fix), net als
``static/inzet/``. Een plaatje wordt overgeslagen als bron, tooling en dit
script niet veranderd zijn (herkomststempel in de SVG); de CI bewaart de map
daarom tussen twee runs. Plaatjes zonder bron worden verwijderd. Een mislukt stuk geeft een
waarschuwing; dat stuk krijgt dan geen Noten-keuze in het ``{}``-menu.

Contract: docs/specs/schermpartituur.md §2.2.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

CONTENT = REPO_ROOT / "content-source"
CATALOGUS = CONTENT / "catalogus"
UITVOER = REPO_ROOT / "static" / "scherm"
BEELDEN = ("notes", "vsa-notes")
STEMPEL_RE = re.compile(r"<!-- vsa-scherm bron=([0-9a-f]{64}) tooling=([0-9a-f]{64}) -->")


def tooling_hash() -> str:
    """Hash over alles buiten de bron dat het plaatje bepaalt.

    Alle bestanden van het ``vsa``-pakket (code en gegevens), de lettertypen en
    dit script. Daarmee mag de CI plaatjes van een vorige run hergebruiken.
    """
    import vsa

    pakket = Path(vsa.__file__).resolve().parent
    h = hashlib.sha256()
    for p in sorted(pakket.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        h.update(p.relative_to(pakket).as_posix().encode())
        h.update(p.read_bytes())
    h.update(Path(__file__).read_bytes())
    assets = pakket.parents[1] / "assets" / "fonts"
    if assets.is_dir():
        for p in sorted(assets.rglob("*")):
            if p.is_file() and p.suffix.lower() in {".otf", ".woff2", ".ttf"}:
                h.update(p.name.encode())
                h.update(p.read_bytes())
    return h.hexdigest()


TRANSLIT_MODUS = {"latn": "latn", "cyrl": "cyrl", "both": None, "beide": None}
TRANSLIT_SUFFIX = {"latn": "latn", "cyrl": "cyrl", "both": "beide", "beide": "beide"}


def plaat_naam(bron: Path) -> str:
    """Naam waar het plaatje naar heet: die van de kale ``.svg`` op de pagina."""
    if bron.name.lower().endswith(".mscz.mvsa"):
        return bron.name[: -len(".mvsa")]
    return bron.name


def doel_pad(bron: Path, beeld: str, sectie: str | None, translit: str | None = None) -> Path:
    naam = plaat_naam(bron) if not sectie else f"{bron.name}@{sectie}"
    rel = bron.parent.relative_to(CONTENT)
    extra = f".translit-{TRANSLIT_SUFFIX[translit]}" if translit else ""
    return UITVOER / rel / f"{naam}.eigen-{beeld}{extra}.svg"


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


def extra_bronnen(canoniek: list[Path]) -> list[Path]:
    """Import-``.mscz.mvsa`` en ``.vsa`` (zonder ``.vsa.mvsa``) in mappen zonder ``.mvsa``."""
    met_mvsa = {m.parent for m in canoniek}
    uit: list[Path] = []
    for d in sorted({p.parent for p in CATALOGUS.rglob("*") if p.suffix.lower() in {".vsa", ".mvsa"}}):
        if d in met_mvsa:
            continue
        namen = {p.name for p in d.iterdir() if p.is_file()}
        imports = sorted(n for n in namen if n.lower().endswith(".mscz.mvsa"))
        if imports:
            uit.extend(d / n for n in imports)
            continue
        for n in sorted(namen):
            low = n.lower()
            if low.endswith(".vsa") and not low.endswith(".syl.vsa"):
                uit.append(d / n)
    return uit


def is_print(bron: Path) -> bool:
    """Handmatige print-bron (``….print.mscz`` en afgeleiden): nooit automatisch tekenen."""
    return ".print." in bron.name.lower()


def te_maken(secties: dict[str, set[str]]) -> list[tuple[Path, str | None]]:
    from sync_mvsa_products import collect_mvsa

    from catalogus_sectie import mvsa_in_uv_dir

    canoniek = collect_mvsa(CATALOGUS)
    werk: list[tuple[Path, str | None]] = [(m, None) for m in canoniek]
    werk.extend((b, None) for b in extra_bronnen(canoniek))
    # ``*.print.*`` is handmatig werk (print-partituur met eigen .svg): daar maakt de
    # build nooit een eigen plaatje van; de site toont altijd de handmatige .svg.
    werk = [(b, sec) for b, sec in werk if not is_print(b)]
    for uv_id, ids in sorted(secties.items()):
        mvsa = mvsa_in_uv_dir(CATALOGUS.joinpath(*uv_id.split("/")))
        if mvsa is None:
            continue
        werk.extend((mvsa, s) for s in sorted(ids))
    return werk


def vsa_naar_mvsa(vsa: Path, tmp: Path) -> Path:
    """``.vsa`` → tijdelijke ``.mvsa`` (via MusicXML; geen MuseScore nodig)."""
    from vsa.mvsa_import import import_score_path
    from vsa.vsa_musicxml_export import export_vsa_to_musicxml

    mxl = tmp / f"{vsa.stem}.mxl"
    mvsa = tmp / f"{vsa.stem}.mvsa"
    export_vsa_to_musicxml(vsa, mxl, syllabify=False)
    import_score_path(mxl, mvsa)
    return mvsa


def ruim_wezen_op(verwacht: set[Path]) -> int:
    """Verwijder plaatjes waar geen bron (of sectiegebruik) meer bij hoort.

    Nodig omdat ``static/scherm/`` tussen twee runs bewaard blijft: zonder dit
    zou het plaatje van een verwijderd of hernoemd stuk op de site blijven.
    """
    weg = 0
    if not UITVOER.is_dir():
        return weg
    for p in UITVOER.rglob("*.svg"):
        if p not in verwacht:
            p.unlink()
            weg += 1
    return weg


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--force", action="store_true", help="Alles opnieuw maken.")
    ap.add_argument("--strict", action="store_true", help="Exit 1 bij een mislukt stuk.")
    ap.add_argument("-q", "--quiet", action="store_true")
    args = ap.parse_args(argv)

    from translit_svg_products import translit_modi_for_source
    from vsa.eigen_svg import EigenSvgError, export_mvsa_to_eigen_svg

    from catalogus_sectie import collect_sectie_refs

    tool_sha = tooling_hash()
    werk = te_maken(collect_sectie_refs(CONTENT))
    gemaakt = overgeslagen = mislukt = 0
    verwacht: set[Path] = set()
    with tempfile.TemporaryDirectory(prefix="scherm-svg-") as tmp:
        for bron, sectie in werk:
            bron_sha = hashlib.sha256(bron.read_bytes()).hexdigest()
            modi = [None, *translit_modi_for_source(bron)] if not sectie else [None]
            klaar_mvsa: Path | None = None  # voor .vsa: tijdelijke mvsa (één keer per bron)
            for beeld in BEELDEN:
                for modus in modi:
                    doel = doel_pad(bron, beeld, sectie, modus)
                    verwacht.add(doel)
                    if not args.force and is_actueel(doel, bron_sha, tool_sha):
                        overgeslagen += 1
                        continue
                    try:
                        if bron.suffix.lower() == ".vsa":
                            if klaar_mvsa is None:
                                klaar_mvsa = vsa_naar_mvsa(bron, Path(tmp))
                            invoer = klaar_mvsa
                        else:
                            invoer = bron
                        export_mvsa_to_eigen_svg(
                            invoer,
                            doel,
                            view=beeld,
                            section_id=sectie,
                            translit=modus is not None,
                            translit_modus=TRANSLIT_MODUS[modus] if modus else None,
                        )
                        schrijf_met_stempel(doel, bron_sha, tool_sha)
                    except Exception as exc:  # noqa: BLE001 - één stuk mag de bouw niet stoppen
                        mislukt += 1
                        doel.unlink(missing_ok=True)
                        naam = bron.name if not sectie else f"{bron.name}@{sectie}"
                        extra = f" translit-{TRANSLIT_SUFFIX[modus]}" if modus else ""
                        kind = "fout" if isinstance(exc, EigenSvgError) else type(exc).__name__
                        print(
                            f"WAARSCHUWING: geen {beeld}{extra}-plaatje voor {naam} ({kind}: {exc}). "
                            "Dat stuk toont op de site alleen de gewone SVG.",
                            file=sys.stderr,
                        )
                        continue
                    gemaakt += 1
    verwijderd = ruim_wezen_op(verwacht)
    if not args.quiet:
        print(
            f"Schermplaatjes (eigen muziekrenderer): {gemaakt} gemaakt, "
            f"{overgeslagen} actueel, {mislukt} mislukt, {verwijderd} verouderd verwijderd."
        )
    return 1 if (mislukt and args.strict) else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="build_scherm_svg"))
