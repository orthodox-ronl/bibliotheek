"""Controleer bibliotheek-bronnen vs sibling preview-``.mp3``.

Elke canonieke ``.mvsa``, basispartituur-``.mscz`` en ``.vsa`` (zelfde
scope als de Coria-MXL-sporen) moet een passende ``.mp3`` hebben met
herkomststempel. Orphan-``.mp3`` zonder bron faalt ook.

Audio is een lokaal product (MuseScore draait alleen op de pc van de beheerder,
niet in de CI). Daarom telt een ontbrekende of verouderde ``.mp3`` op de pc als
probleem, maar in de CI (``CI=true``) alleen als melding. Een ``.mp3`` zonder
bron (orphan) blijft overal een fout.

Schrijft ``data/audio-product-status.json``. Exit 1 bij problemen tenzij
``--warn-only``.
"""

from __future__ import annotations

import argparse
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from fix_cmds import products_fix_cmd
from product_meta import (
    FIELD_GENERATED_AT,
    FIELD_SOURCE_KIND,
    FIELD_SOURCE_SHA,
    SOURCE_KIND_MVSA,
    SOURCE_KIND_PARTITUUR,
    SOURCE_KIND_VSA,
    partituur_sha256,
    read_audio_stamp,
    source_sha256,
    stamp_sha_from_dict,
)
from score_filenames import is_chained_product_name, is_derived_mscz
from street_meta import issues_from_meta_or
from sync_audio_products import (
    DEFAULT_ROOT,
    AudioJob,
    collect_audio_jobs,
)
from sync_import_mvsa import is_import_mvsa
from sync_mscz_products import is_print_mscz
from sync_vsa_products import folder_is_handmatig

REPO_ROOT = Path(__file__).resolve().parents[1]
STATUS_PATH = REPO_ROOT / "data" / "audio-product-status.json"
FIX_PAGE = "/handleiding/scripts/audio-products/"


@dataclass
class Issue:
    kind: str
    file: str
    detail: str


@dataclass
class FolderStatus:
    dir: str
    source: str
    product: str
    ok: bool
    issues: list[Issue]
    fix_cmd: str


def _rel(path: Path) -> str:
    from input_paths import rel_for_log

    return rel_for_log(path, repo_root=REPO_ROOT)


def _bladermap_key(path: Path) -> str:
    from input_paths import rel_for_log

    return rel_for_log(path.parent, repo_root=REPO_ROOT)


def _source_for_mp3(mp3: Path) -> AudioJob | None:
    """Leid bron af uit ``{stam}.{bron-ext}.mp3``."""
    name = mp3.name
    lower = name.lower()
    if lower.endswith(".mvsa.mp3"):
        source = mp3.with_name(name[: -len(".mp3")])
        if source.is_file() and not is_import_mvsa(source):
            return AudioJob(source, SOURCE_KIND_MVSA)
        return None
    if lower.endswith(".mscz.mp3"):
        if is_chained_product_name(name):
            return None
        source = mp3.with_name(name[: -len(".mp3")])
        if (
            source.is_file()
            and not is_print_mscz(source)
            and not is_derived_mscz(source)
        ):
            return AudioJob(source, SOURCE_KIND_PARTITUUR)
        return None
    if lower.endswith(".vsa.mp3"):
        source = mp3.with_name(name[: -len(".mp3")])
        if source.is_file() and not source.name.lower().endswith(".syl.vsa"):
            return AudioJob(source, SOURCE_KIND_VSA)
        return None
    return None


def collect_existing_mp3(root: Path) -> list[Path]:
    out: list[Path] = []
    if not root.is_dir():
        return out
    for path in sorted(root.rglob("*.mp3")):
        if not path.is_file():
            continue
        if "input" in path.parts:
            continue
        if folder_is_handmatig(path.parent):
            continue
        lower = path.name.lower()
        if is_chained_product_name(path.name):
            continue
        if not (
            lower.endswith(".mvsa.mp3")
            or lower.endswith(".mscz.mp3")
            or lower.endswith(".vsa.mp3")
        ):
            continue
        out.append(path)
    return out


def _stamp_issues(job: AudioJob, mp3: Path, digest: str) -> list[Issue]:
    """Controle op de stempel in de .mp3 zelf (partituur-hash of bron-hash)."""
    issues: list[Issue] = []
    stamp = read_audio_stamp(mp3)
    kind = stamp.get(FIELD_SOURCE_KIND, "")
    if job.kind == SOURCE_KIND_PARTITUUR:
        got = stamp_sha_from_dict(stamp)
        if not got:
            issues.append(
                Issue(
                    "unstamped_mp3",
                    _rel(mp3),
                    "MP3 mist vsa-partituur-sha256 (opnieuw products --kinds audio)",
                )
            )
        elif kind and kind != SOURCE_KIND_PARTITUUR:
            issues.append(
                Issue(
                    "wrong_kind",
                    _rel(mp3),
                    f"MP3 source-kind is {kind!r}, verwacht {SOURCE_KIND_PARTITUUR!r}",
                )
            )
        elif got != digest:
            when = stamp.get(FIELD_GENERATED_AT, "?")
            issues.append(
                Issue(
                    "stale_mp3",
                    _rel(mp3),
                    f"MP3-partituur-hash wijkt af (gegenereerd {when}); .mscz is gewijzigd",
                )
            )
    else:
        got = stamp.get(FIELD_SOURCE_SHA, "")
        if not got:
            issues.append(
                Issue(
                    "unstamped_mp3",
                    _rel(mp3),
                    "MP3 mist vsa-source-sha256 (opnieuw products --kinds audio)",
                )
            )
        elif kind and kind != job.kind:
            issues.append(
                Issue(
                    "wrong_kind",
                    _rel(mp3),
                    f"MP3 source-kind is {kind!r}, verwacht {job.kind!r}",
                )
            )
        elif got != digest:
            when = stamp.get(FIELD_GENERATED_AT, "?")
            issues.append(
                Issue(
                    "stale_mp3",
                    _rel(mp3),
                    f"MP3-source-hash wijkt af (gegenereerd {when}); bron is gewijzigd",
                )
            )
    return issues


def check_one(job: AudioJob) -> FolderStatus:
    issues: list[Issue] = []
    mp3 = job.product
    fix = products_fix_cmd("audio", job.source)
    digest = (
        partituur_sha256(job.source)
        if job.kind == SOURCE_KIND_PARTITUUR
        else source_sha256(job.source)
    )

    if not mp3.is_file():
        issues.append(
            Issue(
                "missing_mp3",
                _rel(mp3),
                "Preview-.mp3 ontbreekt naast de bron (Beluisteren)",
            )
        )
        return FolderStatus(
            dir=_bladermap_key(job.source),
            source=_rel(job.source),
            product=_rel(mp3),
            ok=False,
            issues=issues,
            fix_cmd=fix,
        )

    def _stamps() -> list[Issue]:
        return _stamp_issues(job, mp3, digest)

    if job.kind == SOURCE_KIND_PARTITUUR:
        # .mscz: partituur-hash in de stempel (inhoud, niet bestandsbytes).
        issues.extend(_stamps())
    else:
        issues.extend(
            issues_from_meta_or(
                job.source,
                required_keys={"mp3"},
                rel=_rel,
                stamp_issues=_stamps,
                issue_cls=Issue,
            )
        )

    return FolderStatus(
        dir=_bladermap_key(job.source),
        source=_rel(job.source),
        product=_rel(mp3),
        ok=not issues,
        issues=issues,
        fix_cmd=fix,
    )


def check_orphan(mp3: Path) -> FolderStatus:
    return FolderStatus(
        dir=_bladermap_key(mp3),
        source="",
        product=_rel(mp3),
        ok=False,
        issues=[
            Issue(
                "orphan_mp3",
                _rel(mp3),
                "MP3 zonder passende bron (.mvsa / .mscz / .vsa); verwijder of herstel bron",
            )
        ],
        fix_cmd=r"scripts\products.cmd --kinds audio",
    )


def collect_statuses(root: Path) -> list[FolderStatus]:
    statuses: list[FolderStatus] = []
    seen_products: set[Path] = set()
    for job in collect_audio_jobs(root):
        statuses.append(check_one(job))
        seen_products.add(job.product.resolve())
    for mp3 in collect_existing_mp3(root):
        if mp3.resolve() in seen_products:
            continue
        job = _source_for_mp3(mp3)
        if job is None:
            statuses.append(check_orphan(mp3))
    return statuses


def scheid_lokaal(
    bad: list[FolderStatus], *, ci: bool
) -> tuple[list[FolderStatus], list[FolderStatus]]:
    """(fouten, melding-only). In de CI zijn ontbrekende/verouderde mp3's geen fout."""
    if not ci:
        return bad, []
    fouten = [s for s in bad if not s.source]  # orphan-mp3: altijd een fout
    lokaal = [s for s in bad if s.source]
    return fouten, lokaal


def write_status_json(statuses: list[FolderStatus], path: Path = STATUS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "fix_page": FIX_PAGE,
        "policy": "require_all_sources",
        "folders": {
            f"{s.dir}|{Path(s.product).name if s.product else 'missing'}": {
                "source": s.source,
                "product": s.product,
                "ok": s.ok,
                "fix_cmd": s.fix_cmd,
                "issues": [asdict(i) for i in s.issues],
            }
            for s in statuses
        },
    }
    from cli_style import atomic_write_json

    atomic_write_json(path, payload, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=DEFAULT_ROOT,
        help="Zoekroot (default: content-source/catalogus)",
    )
    parser.add_argument(
        "--warn-only",
        action="store_true",
        help="Schrijf status-JSON maar exit altijd 0",
    )
    parser.add_argument(
        "--fail",
        action="store_true",
        help="Non-zero bij problemen (CI / --strict)",
    )
    args = parser.parse_args()
    root = args.root if args.root.is_absolute() else REPO_ROOT / args.root
    statuses = collect_statuses(root)
    write_status_json(statuses)
    bad = [s for s in statuses if not s.ok]
    from check_report import print_check_findings
    from ci_producten import in_ci

    bad, lokaal = scheid_lokaal(bad, ci=in_ci())
    if lokaal:
        print(
            f"Audio-producten: {len(lokaal)} bron(nen) zonder verse mp3 "
            "(geen fout in de CI: MuseScore draait alleen op de pc van de beheerder). "
            r"Maak ze lokaal met scripts\products.cmd --kinds audio en commit ze mee."
        )

    print_check_findings(
        headline=(
            f"Audio-producten: {len(statuses) - len(bad) - len(lokaal)} ok, "
            f"{len(bad)} probleem "
            f"({_rel(STATUS_PATH)})"
        ),
        what="Controle: of preview-.mp3 bij de notatiebron past",
        bad=bad,
        fix_page=FIX_PAGE,
    )

    if not bad:
        return 0
    if args.warn_only:
        return 0
    if args.fail:
        return 1
    ref = (
        os.environ.get("GITHUB_REF", "")
        or os.environ.get("GITHUB_REF_NAME", "")
        or ""
    )
    if ref in {"main", "refs/heads/main"}:
        return 1
    if os.environ.get("BIBLIOTHEEK_PRODUCTS_STRICT", "").strip().lower() in {
        "1",
        "true",
        "yes",
    }:
        return 1
    if os.environ.get("GITHUB_ACTIONS", "").strip().lower() == "true":
        return 1
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="check_audio_products"))
