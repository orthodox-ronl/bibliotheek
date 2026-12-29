"""Dunne wrapper: basispartituur-layout via VSA-tooling (geen fork).

Roept ``vsa.mscz_layout.apply_mscz_layout_profile`` (profiel ``partituur``)
aan met een expliciete bibliotheek-id. Bij ``.mxl``-invoer eerst
``mxl mscz`` (MuseScore), daarna het layoutprofiel met id.

Invoer: één ``.mscz``/``.mxl`` **of** een map (recursief die extensies).
``-o`` alleen bij precies één bronbestand. Weigert ``*.print.mscz``.
Geen PDF/Coria; daarvoor is er geen aparte straat meer (zie ``import-mvsa``).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from batch_guard import add_yes_argument, confirm_batch, run_timed_batch
from score_filenames import require_no_spaces
from input_paths import (
    InputPathError,
    collect_cli_sources,
    reject_multi_with_output,
    resolve_user_path,
)
from score_filenames import is_print_mscz
from vangnet_hulp import meld_fout

REPO_ROOT = Path(__file__).resolve().parents[1]
_LAYOUT_SUFFIXES = (".mscz", ".mxl")
_BATCH_KIND = "layout"


def _resolve_id(explicit: str | None, path: Path) -> str | None:
    """Expliciete ``--id`` wint; anders pad onder ``content-source/catalogus``."""
    from vsa.bibliotheek_id import normalize_bibliotheek_id

    from ensure_bibliotheek_id import id_from_catalogus_path

    if explicit is not None:
        return normalize_bibliotheek_id(explicit)
    ident = id_from_catalogus_path(path)
    from catalogus_root import uiterlijk_id

    return uiterlijk_id(ident) if ident else None


def _mxl_to_mscz(src: Path, out: Path) -> None:
    cmd = ["mxl", "mscz", str(src), "-o", str(out)]
    proc = subprocess.run(cmd, cwd=REPO_ROOT)
    if proc.returncode != 0:
        raise SystemExit(proc.returncode or 1)


def _apply_layout(
    mscz: Path,
    bibliotheek_id: str | None,
    *,
    bron: str | None = None,
) -> None:
    from vsa.mscz_layout import MsczPartituurError, apply_mscz_layout_profile

    if bron is None:
        from vsa_bron import bron_uitgangspunt_near

        bron = bron_uitgangspunt_near(mscz)

    try:
        apply_mscz_layout_profile(
            mscz,
            layout="partituur",
            bibliotheek_id=bibliotheek_id,
            bron=bron,
        )
    except MsczPartituurError as exc:
        meld_fout(
            "VSA-TOOL-BESTAND",
            str(exc),
            "Open het bestand in MuseScore en controleer het, of maak het opnieuw.",
            pad=str(mscz),
        )
        raise SystemExit(1) from exc


def _layout_one(
    src: Path,
    *,
    output: Path | None,
    explicit_id: str | None,
    bron: str | None,
) -> int:
    require_no_spaces(src)
    if is_print_mscz(src):
        meld_fout(
            "VSA-TOOL-COMMANDO",
            f"{src.name} is een print-vel; daar zet je geen layout op.",
            "Geef het basisbestand (zonder .print) op.",
            pad=str(src),
        )
        return 1

    suffix = src.suffix.lower()
    if suffix == ".mxl":
        if output is None:
            meld_fout(
                "VSA-TOOL-COMMANDO",
                "Bij een .mxl-bestand is -o/--output naar een .mscz verplicht.",
                "Voeg -o en een doelnaam toe, bijvoorbeeld: -o lied.mscz",
                pad=str(src),
            )
            return 2
        out = output if output.is_absolute() else REPO_ROOT / output
        if out.suffix.lower() != ".mscz":
            out = out.with_suffix(".mscz")
        require_no_spaces(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        _mxl_to_mscz(src, out)
        bib = _resolve_id(explicit_id, out)
        _apply_layout(out, bib, bron=bron)
        id_note = f" bibliotheek-id={bib}" if bib else ""
        bron_note = f" bron={bron!r}" if bron else ""
        print(f"ok {out.as_posix()}{id_note}{bron_note}")
        return 0

    if suffix != ".mscz":
        meld_fout(
            "VSA-TOOL-COMMANDO",
            f"Dit programma verwacht een .mscz of .mxl; het bestand is {suffix!r}.",
            "Geef een .mscz- of .mxl-bestand op.",
            pad=str(src),
        )
        return 2

    if output is not None:
        out = output if output.is_absolute() else REPO_ROOT / output
        if out.suffix.lower() != ".mscz":
            out = out.with_suffix(".mscz")
        require_no_spaces(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out)
        target = out
    else:
        target = src

    bib = _resolve_id(explicit_id, target)
    _apply_layout(target, bib, bron=bron)
    id_note = f" bibliotheek-id={bib}" if bib else ""
    bron_note = f" bron={bron!r}" if bron else ""
    print(f"ok {target.as_posix()}{id_note}{bron_note}")
    return 0


def main(argv: list[str] | None = None) -> int:
    from cli_help import make_parser

    argv = list(sys.argv[1:] if argv is None else argv)
    p = make_parser(
        prog="layout",
        description=(
            "Basispartituur-standaard (layoutprofiel partituur) op .mscz of .mxl. "
            "Handleiding: content-source\\handleiding\\scripts\\layout.md"
        ),
    )
    p.add_argument(
        "path",
        type=Path,
        help=".mscz/.mxl-bestand of map (recursief .mscz/.mxl)",
    )
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Doel-.mscz (alleen bij precies één bron; verplicht bij .mxl)",
    )
    p.add_argument(
        "--id",
        default=None,
        help="Bibliotheek-id zangstuk/variant/uitvoeringsvorm",
    )
    p.add_argument(
        "--bron",
        default=None,
        help=(
            "Bronvermelding → MuseScore meta source + colofon "
            "(standaard: bron.uitgangspunt uit sibling .vsa/.mvsa indien aanwezig)"
        ),
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Toon welke bestanden layout zouden krijgen; schrijf niets",
    )
    add_yes_argument(p)
    if not argv or argv[0] in {"-h", "--help"}:
        p.print_help()
        return 0 if argv else 2
    args = p.parse_args(argv)

    try:
        root = resolve_user_path(args.path, repo_root=REPO_ROOT)
        sources = collect_cli_sources(root, suffixes=_LAYOUT_SUFFIXES)
        reject_multi_with_output(sources, args.output)
    except InputPathError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    # Map-scan: sla print-velden over (expliciet één *.print.mscz blijft weigering).
    if root.is_dir():
        filtered = [s for s in sources if not is_print_mscz(s)]
        if not filtered:
            print(
                f"Geen passende .mscz/.mxl (na filter *.print.mscz): {root}",
                file=sys.stderr,
            )
            return 2
        sources = filtered

    if len(sources) > 1 and args.id is not None:
        print(
            "--id is alleen zinvol bij precies één bronbestand.",
            file=sys.stderr,
        )
        return 2

    n_mxl = sum(1 for s in sources if s.suffix.lower() == ".mxl")
    n_mscz = len(sources) - n_mxl
    details = [
        f"{len(sources)} bestand(en): {n_mscz}× .mscz, {n_mxl}× .mxl",
        (
            "Actie: layout in-place (.mscz) / via -o (.mxl bij één bron)"
            if len(sources) == 1
            else "Actie: layout in-place per .mscz; .mxl in batch vereist apart -o (skip/fout)"
        ),
    ]
    if n_mxl and len(sources) > 1:
        details.append(
            "Let op: .mxl in een map-batch faalt zonder per-bestand -o; "
            "layout die eerst los of converteer naar .mscz."
        )
    if args.dry_run:
        print(f"(dry-run) layout zou {len(sources)} bestand(en) raken:", flush=True)
        for src in sources:
            print(f"  {src.as_posix()}", flush=True)
        return 0

    if not confirm_batch(
        _BATCH_KIND,
        n=len(sources),
        headline=str(root),
        details=details,
        yes=args.yes,
    ):
        return 2

    single = len(sources) == 1

    def _one(src: Path) -> int:
        return _layout_one(
            src,
            output=args.output if single else None,
            explicit_id=args.id if single else None,
            bron=args.bron,
        )

    ok, failed, _skipped = run_timed_batch(
        _BATCH_KIND,
        sources,
        _one,
        label=lambda p: p.as_posix(),
    )
    if len(sources) > 1:
        print(f"Klaar: {ok} ok, {failed} mislukt.")
    return 1 if failed else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="apply_mscz_layout"))
