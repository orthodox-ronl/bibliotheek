"""Ruim blad-PDF's op die de bouw niet meer maakt.

Een blad-PDF (``index.md.pdf``, ``index.md.translit-*.pdf``,
``index.md.weergave-*.pdf``) blijft liggen als het blad, de weergave of de
transliteratie waar hij bij hoorde is veranderd, bijvoorbeeld
``index.md.translit-ksl.pdf``. Dit script toont die bestanden; met ``--apply``
verwijdert het ze.

Wat bewaard blijft: de PDF's die ``index_md_pdf.pagina_pdf_job`` voor dit blad
verwacht, in de transliteraties latn, cyrl en beide. Een blad waarvan de
verwachte PDF's niet te bepalen zijn (kapotte shortcode, ontbrekende bron, geen
muziek) wordt niet beoordeeld: daar blijft alles staan.

Alleen lokaal; de bestanden staan in .gitignore. Een PDF die in git staat
wordt nooit verwijderd.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

import index_md_pdf as pdf
from translit_svg_products import MODUS_BEIDE, MODUS_CYRL, MODUS_LATN

ROOT = Path(__file__).resolve().parent.parent
TOEGESTAAN = {MODUS_LATN, MODUS_CYRL, MODUS_BEIDE}
_NAAM = re.compile(r"^(?P<stam>.+?)(?:\.translit-(?P<modus>[a-z]+))?\.pdf$")


def is_verouderd(naam: str, verwacht: set[str]) -> bool:
    """Hoort deze PDF-naam niet bij de verwachte stammen en transliteraties?"""
    m = _NAAM.match(naam)
    if not m:
        return False
    if m["stam"] not in verwacht:
        return True
    return m["modus"] is not None and m["modus"] not in TOEGESTAAN


def _getrackt(pad: Path) -> bool:
    rel = pad.relative_to(ROOT).as_posix()
    return (
        subprocess.run(
            ["git", "ls-files", "--error-unmatch", rel],
            cwd=ROOT,
            capture_output=True,
            check=False,
        ).returncode
        == 0
    )


def verouderde_pdfs(md: Path) -> list[Path] | None:
    """Verouderde PDF's naast ``md``; ``None`` = niet te beoordelen."""
    try:
        job = pdf.pagina_pdf_job(md)
    except (ValueError, OSError):
        return None
    if job is None:
        return None
    verwacht = {job.out_path.name[: -len(".pdf")]}
    verwacht |= {v.name[: -len(".pdf")] for v in job.variants}
    return [
        p
        for p in sorted(md.parent.glob(f"{md.name}*.pdf"))
        if is_verouderd(p.name, verwacht)
    ]


def zonder_blad(root: Path) -> list[Path]:
    """Blad-PDF's waarvan de ``index.md`` er niet meer is."""
    uit = []
    for p in sorted(root.rglob("index.md*.pdf")):
        if "input" in p.parts or (p.parent / "index.md").is_file():
            continue
        if _NAAM.match(p.name):
            uit.append(p)
    return uit


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pad", nargs="*", type=Path, help="index.md of map (standaard: alle koormappen en catalogus)")
    ap.add_argument("--apply", action="store_true", help="verwijderen (zonder: alleen tonen)")
    args = ap.parse_args(argv)

    if args.pad:
        mds: list[Path] = []
        for p in args.pad:
            p = p.resolve()
            mds += sorted(p.rglob("index.md")) if p.is_dir() else [p]
        wezen: list[Path] = []
    else:
        mds = pdf.iter_bladermap_index_md()
        wezen = [
            p
            for base in (pdf.CONTENT / "koormappen", pdf.CONTENT / "catalogus")
            if base.is_dir()
            for p in zonder_blad(base)
        ]

    te_wissen = [p for md in mds for p in (verouderde_pdfs(md) or [])] + wezen
    overgeslagen = 0
    for p in te_wissen:
        rel = p.relative_to(ROOT).as_posix()
        if _getrackt(p):
            print(f"  BLIJFT (staat in git): {rel}")
            overgeslagen += 1
        elif args.apply:
            p.unlink()
            print(f"  verwijderd: {rel}")
        else:
            print(f"  zou verwijderen: {rel}")
    n = len(te_wissen) - overgeslagen
    if not args.apply and n:
        print(f"\n{n} verouderde PDF('s). Verwijderen: voeg --apply toe.")
    elif args.apply:
        print(f"\n{n} verwijderd.")
    else:
        print("Geen verouderde PDF's.")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="pdf_opruimen"))
