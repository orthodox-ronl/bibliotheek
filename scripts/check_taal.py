#!/usr/bin/env python3
"""Controleer of elke catalogusbron ``taal`` in de frontmatter heeft.

De regels staan in VSA-tooling (``docs/formats/taal-en-schrift.md``); dit
script roept alleen ``vsa.taal`` aan en schrijft ``data/taal-status.json``
voor ``fix``. Met ``--invullen`` vult het de ontbrekende ``taal`` in.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from vangnet_hulp import meld_fout

sys.path.insert(0, str(Path(__file__).resolve().parent))

from vsa.taal import verwerk_taal  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = REPO_ROOT / "content-source" / "catalogus"
STATUS_PATH = REPO_ROOT / "data" / "taal-status.json"
FIX_PAGE = "/handleiding/scripts/taal/"


@dataclass
class Issue:
    kind: str  # missing_taal | taal_fout
    file: str
    detail: str


@dataclass
class TaalStatus:
    dir: str
    source: str
    ok: bool
    issues: list[Issue]
    fix_cmd: str  # leeg bij een fout die met de hand moet


def _rel(path: Path) -> str:
    from input_paths import rel_for_log

    return rel_for_log(path, repo_root=REPO_ROOT)


def collect_sources(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    return sorted(
        p
        for p in root.rglob("*")
        if p.suffix in {".vsa", ".mvsa"} and not p.name.lower().endswith(".mvsa.vsa")
    )


def check_one(source: Path) -> TaalStatus:
    from fix_cmds import taal_fix_cmd

    result = verwerk_taal(source, check=True)
    issues: list[Issue] = []
    fix_cmd = ""
    if result.status == "ontbreekt":
        issues.append(Issue("missing_taal", _rel(source), result.melding))
        fix_cmd = taal_fix_cmd(source, repo_root=REPO_ROOT)
    elif result.status == "fout":
        issues.append(Issue("taal_fout", _rel(source), result.melding))
    return TaalStatus(
        dir=_rel(source.parent),
        source=_rel(source),
        ok=not issues,
        issues=issues,
        fix_cmd=fix_cmd,
    )


def write_status_json(statuses: list[TaalStatus], path: Path = STATUS_PATH) -> None:
    from cli_style import atomic_write_json

    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "fix_page": FIX_PAGE,
        "files": {s.source: asdict(s) for s in statuses},
    }
    atomic_write_json(path, payload, ensure_ascii=False)


def vul_in(root: Path, *, dry_run: bool) -> int:
    fouten = 0
    ingevuld = 0
    for source in collect_sources(root):
        result = verwerk_taal(source, dry_run=dry_run)
        if result.status == "ingevuld":
            ingevuld += 1
            would = "zou invullen" if dry_run else "ingevuld"
            print(f"{_rel(source)}: {would} {result.melding}")
        elif result.status == "fout":
            fouten += 1
            print(f"FOUT {_rel(source)}: {result.melding}")
    kop = "zou invullen" if dry_run else "ingevuld"
    print(f"taal: {ingevuld} {kop}, {fouten} fout(en)")
    return 1 if fouten else 0


def main(argv: list[str] | None = None) -> int:
    from input_paths import InputPathError, resolve_user_path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=DEFAULT_ROOT,
        help="Map of bronbestand (default: content-source/catalogus)",
    )
    parser.add_argument("--fail", action="store_true", help="Exit 1 bij problemen")
    parser.add_argument(
        "--invullen", action="store_true", help="Vul ontbrekende taal in (schrijft bronnen)"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Met --invullen: niets schrijven"
    )
    parser.add_argument(
        "-y", "--yes", action="store_true", help="Door fix meegegeven; geen effect"
    )
    args = parser.parse_args(argv)
    try:
        root = resolve_user_path(args.root, repo_root=REPO_ROOT)
    except InputPathError as exc:
        meld_fout(
            "VSA-TOOL-NIET-GEVONDEN",
            str(exc),
            "Geef een bestaande map of laat het standaardpad staan.",
        )
        return 1
    if args.invullen:
        return vul_in(root, dry_run=args.dry_run)

    statuses = [check_one(p) for p in collect_sources(root)]
    write_status_json(statuses)
    bad = [s for s in statuses if not s.ok]
    from check_report import print_check_findings

    print_check_findings(
        headline=(
            f"Taal: {len(statuses) - len(bad)} ok, {len(bad)} probleem "
            f"({_rel(STATUS_PATH)})"
        ),
        what="Controle: of elke bron een kloppende taal in de kop heeft",
        bad=bad,
        fix_page=FIX_PAGE,
    )
    return 1 if bad and args.fail else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="check_taal"))
