"""Maak siblings bij catalogus-``.mvsa``.

Export per slot: ``mvsa score-ir --translit --musicxml`` (from-ir, de
partituurversie die ook speler en mp3 gebruiken; transliteratie zit erin als
tweede tekstlaag) — geen atomair ``mvsa products`` (dat zou ook mp3/pdf/mscz
meenemen).
Er zijn geen MuseScore-plaatjes (``.mvsa.svg``, translit-svg) meer: het scherm
en de blad-pdf tekenen met de eigen muziekrenderer (``build_scherm_svg.py``,
``pdf_eigen.py``).
Bibliotheek merget die keys in products-meta. Geen in-file
versheidstempels (versheid = meta). A4-``.mvsa.pdf`` is geen verplicht
product (blad = ``index.md.pdf``); PDF-export blijft voor optioneel herstel.

Slaat ``input/``, ``manueel/manual`` en import-siblings ``*.mscz.mvsa``
over. Alleen ``check_mvsa_products`` controleert; vernieuw lokaal met
``scripts\\products.cmd --kinds mvsa``.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from cli_style import check_call, detail

from score_filenames import require_no_spaces
from catalogus_root import uiterlijk_id
from ensure_bibliotheek_id import id_from_catalogus_path
from input_paths import InputPathError
from product_kind import (
    DEFAULT_ROOT,
    REPO_ROOT,
    ProductSlot,
    catalog_eligible,
    main_for_kind,
    resolve_root,
)
from product_meta import (
    FIELD_SOURCE_KIND,
    FIELD_SOURCE_SHA,
    GENERATOR_MVSA,
    SOURCE_KIND_MVSA,
    read_from_ir_musicxml_stamp,
    read_pdf_stamp,
    source_sha256,
    stamp_from_ir_musicxml,
    stamp_pdf,
    utc_now_iso,
)
import oud_afspeelbestand
from product_regen import RegenPolicy, list_source_paths
from street_consumer_stamps import restamp_after_street_products
import vsa_op_verzoek
from street_meta import (
    stamp_ok_or_meta,
    write_products_meta,
)
from sync_import_mvsa import is_import_mvsa
from sync_vsa_products import folder_is_handmatig

_MVSA_META_KEYS = {"from-ir"}


def product_pdf_for_mvsa(mvsa: Path) -> Path:
    """``naam.mvsa`` → ``naam.mvsa.pdf``."""
    return mvsa.with_suffix(".mvsa.pdf")


def product_from_ir_musicxml_for_mvsa(mvsa: Path) -> Path:
    """``naam.mvsa`` → ``naam.mvsa.from-ir.musicxml``."""
    return mvsa.with_suffix(".mvsa.from-ir.musicxml")


def collect_mvsa(root: Path) -> list[Path]:
    """Canonieke bibliotheek-``.mvsa`` (geen import-``.mscz.mvsa``)."""
    out: list[Path] = []
    for path in list_source_paths(root, pattern="*.mvsa"):
        if not path.is_file():
            continue
        if path.suffix.lower() != ".mvsa":
            continue
        if is_import_mvsa(path):
            continue
        if not catalog_eligible(path, folder_is_handmatig=folder_is_handmatig):
            continue
        require_no_spaces(path)
        out.append(path)
    return out


def _stamp_ok_pdf(pdf: Path, source_hash: str) -> bool:
    if not pdf.is_file():
        return False
    stamp = read_pdf_stamp(pdf)
    if stamp.get(FIELD_SOURCE_KIND, SOURCE_KIND_MVSA) not in {
        "",
        SOURCE_KIND_MVSA,
    }:
        return False
    return stamp.get(FIELD_SOURCE_SHA, "") == source_hash


def _stamp_ok_from_ir(path: Path, source_hash: str) -> bool:
    if not path.is_file():
        return False
    stamp = read_from_ir_musicxml_stamp(path)
    if stamp.get(FIELD_SOURCE_KIND, SOURCE_KIND_MVSA) not in {
        "",
        SOURCE_KIND_MVSA,
    }:
        return False
    return stamp.get(FIELD_SOURCE_SHA, "") == source_hash


def is_stale(mvsa: Path) -> bool:
    """True als de partituurversie (from-ir) ontbreekt of verouderd is.

    Product-PDF is geen sync-slot meer; een scherm-svg bestaat niet meer.
    """
    digest = source_sha256(mvsa)
    return not _stamp_ok_from_ir(product_from_ir_musicxml_for_mvsa(mvsa), digest)


def _run_mvsa_score_ir_section(mvsa: Path, section: str) -> None:
    """from-ir voor één ``@sectie`` (Score-IR is een tijdelijk tussenbestand)."""
    from catalogus_sectie import product_from_ir_for_sectie

    from_ir = product_from_ir_for_sectie(mvsa, section)
    with tempfile.TemporaryDirectory(prefix="score-ir-") as tmp:
        cmd = [
            sys.executable,
            "-m",
            "vsa.cli_mvsa",
            "score-ir",
            str(mvsa),
            "--section",
            section,
            "-o",
            str(Path(tmp) / "tussen.score-ir.json"),
            "--musicxml",
            str(from_ir),
        ]
        check_call(cmd, cwd=str(REPO_ROOT))
    if not from_ir.is_file():
        raise RuntimeError(f"from-ir ontbreekt na mvsa score-ir --section: {from_ir}")


def sync_referenced_sectie_products(root: Path, *, dry_run: bool = False) -> int:
    """Exporteer ``.mvsa@sectie.from-ir.musicxml`` alleen bij bieb-refs.

    Alleen uitvoeringsvormen onder *root* (map of bronbestand), net als de
    rest van ``products``.
    """
    from catalogus_sectie import (
        collect_sectie_refs,
        mvsa_in_uv_dir,
        product_from_ir_for_sectie,
    )
    from input_paths import rel_for_log

    content = REPO_ROOT / "content-source"
    catalogus = content / "catalogus"
    scope = root.resolve()
    if scope.is_file():
        scope = scope.parent
    refs = collect_sectie_refs(content)
    n = 0
    for uv_id, secties in sorted(refs.items()):
        leaf = catalogus.joinpath(*uv_id.split("/"))
        leaf_r = leaf.resolve()
        if not (leaf_r.is_relative_to(scope) or scope.is_relative_to(leaf_r)):
            continue
        mvsa = mvsa_in_uv_dir(leaf)
        if mvsa is None:
            detail(f"  SKIP sectie-ref {uv_id}: geen .mvsa")
            continue
        digest = source_sha256(mvsa)
        geexporteerd = False
        for sectie in sorted(secties):
            from_ir = product_from_ir_for_sectie(mvsa, sectie)
            if _stamp_ok_from_ir(from_ir, digest):
                continue
            rel = rel_for_log(mvsa, repo_root=REPO_ROOT)
            detail(f"  EXP  {rel} --section {sectie} -> from-ir")
            n += 1
            if dry_run:
                continue
            geexporteerd = True
            _run_mvsa_score_ir_section(mvsa, sectie)
            # Tooling schrijft geen bibliotheek-stempels; sectie-from-ir zit
            # niet in products-meta -> hier stempelen.
            _ensure_sectie_ir_stamps(digest, from_ir=from_ir)
        # Niet herschrijven als er niets gemaakt is: anders verandert elke
        # run de tijdstippen in products-meta.
        if not dry_run and (geexporteerd or _meta_wijst_naar_sectie(mvsa)):
            # ``score-ir --section`` overschrijft meta-key from-ir
            # met een @sectie-pad; check verwacht de hele-stuk-siblings.
            _restore_whole_piece_ir_meta(mvsa)
    return n


def _meta_wijst_naar_sectie(mvsa: Path) -> bool:
    """True als products-meta (na een afgebroken run) een @sectie-bestand noemt."""
    meta = mvsa.with_name(f"{mvsa.name}.products-meta.json")
    try:
        products = json.loads(meta.read_text(encoding="utf-8"))["products"]
        return any("@" in str(info.get("file", "")) for info in products.values())
    except (OSError, ValueError, KeyError, AttributeError):
        return False


def _ensure_sectie_ir_stamps(digest: str, *, from_ir: Path) -> None:
    """Zet herkomststempel op sectie-from-ir (niet in products-meta)."""
    when = utc_now_iso()
    if from_ir.is_file() and not _stamp_ok_from_ir(from_ir, digest):
        stamp_from_ir_musicxml(
            from_ir,
            source_hash=digest,
            source_kind=SOURCE_KIND_MVSA,
            generated_at=when,
            generator=GENERATOR_MVSA,
        )


def _restore_whole_piece_ir_meta(mvsa: Path) -> None:
    """Zet products-meta ``from-ir`` terug op het hele-stuk-bestand."""
    from_ir = product_from_ir_musicxml_for_mvsa(mvsa)
    if from_ir.is_file():
        write_products_meta(mvsa, {"from-ir": from_ir}, merge=True)


def _run_mvsa_from_ir(mvsa: Path) -> None:
    """Sibling from-ir MusicXML via ``mvsa score-ir --musicxml``.

    De Score-IR is een tijdelijk tussenbestand (niemand leest de inhoud) en
    wordt in een tijdelijke map gezet.
    """
    with tempfile.TemporaryDirectory(prefix="score-ir-") as tmp:
        cmd = [
            sys.executable,
            "-m",
            "vsa.cli_mvsa",
            "score-ir",
            str(mvsa),
            "-o",
            str(Path(tmp) / "tussen.score-ir.json"),
            "--translit",
            "--musicxml",
        ]
        check_call(cmd, cwd=str(REPO_ROOT))
    from_ir = product_from_ir_musicxml_for_mvsa(mvsa)
    if not from_ir.is_file():
        raise RuntimeError(
            f"from-ir MusicXML ontbreekt na mvsa score-ir --musicxml: {from_ir}"
        )


def _run_mvsa_pdf(mvsa: Path, pdf: Path, *, bibliotheek_id: str | None) -> None:
    cmd = [
        "mvsa",
        "pdf",
        str(mvsa),
        "-o",
        str(pdf),
        "--layout",
        "partituur",
    ]
    if bibliotheek_id:
        cmd.extend(["--bibliotheek-id", bibliotheek_id])
    check_call(cmd, cwd=str(REPO_ROOT))


def sync_one(
    mvsa: Path,
    *,
    need_pdf: bool,
    need_from_ir: bool,
    dry_run: bool,
) -> None:
    from input_paths import rel_for_log

    rel = rel_for_log(mvsa, repo_root=REPO_ROOT)
    digest = source_sha256(mvsa)
    generated_at = utc_now_iso()
    pdf = product_pdf_for_mvsa(mvsa)
    from_ir = product_from_ir_musicxml_for_mvsa(mvsa)
    bib = id_from_catalogus_path(mvsa)

    if need_from_ir:
        detail(f"  EXP  {rel} -> mvsa score-ir --translit --musicxml (from-ir)")
    if need_pdf:
        detail(f"  PDF  {rel} -> {pdf.name}")
    if dry_run:
        return

    meta_products: dict[str, Path] = {}
    if need_from_ir:
        _run_mvsa_from_ir(mvsa)
        meta_products["from-ir"] = from_ir
    if meta_products:
        write_products_meta(mvsa, meta_products, merge=True)
        # Bestaande lyrics/mp3 (van eerdere products-run) opnieuw stempelen.
        restamp_after_street_products(mvsa)

    if need_pdf:
        require_no_spaces(pdf)
        _run_mvsa_pdf(mvsa, pdf, bibliotheek_id=uiterlijk_id(bib) if bib else None)
        if not pdf.is_file():
            raise RuntimeError(f"PDF ontbreekt na mvsa pdf: {pdf}")
        stamp_pdf(
            pdf,
            source_hash=digest,
            source_kind=SOURCE_KIND_MVSA,
            generated_at=generated_at,
            generator=GENERATOR_MVSA,
        )


class MvsaKind:
    id = "mvsa"
    label = "MVSA-producten"
    source_noun = " .mvsa"
    fix_cmd = r"scripts\products.cmd --kinds mvsa"

    def collect(self, root: Path) -> list[Path]:
        return collect_mvsa(root)

    def slots_for(self, source: Path, policy: RegenPolicy) -> list[ProductSlot]:
        digest = source_sha256(source)
        from_ir = product_from_ir_musicxml_for_mvsa(source)
        from_ir_ok = stamp_ok_or_meta(
            source,
            required_keys=_MVSA_META_KEYS,
            stamp_ok=_stamp_ok_from_ir(from_ir, digest),
        )
        slots = [
            ProductSlot(
                path=from_ir,
                exists=from_ir.is_file(),
                stamp_ok=from_ir_ok,
                contract_ok=None,
                needs_musescore=False,
            ),
        ]
        gevraagd = vsa_op_verzoek.is_gevraagd(source)
        if gevraagd or vsa_op_verzoek.bestanden(source):
            # Niet (meer) gevraagd maar wel aanwezig: telt als verouderd,
            # sync haalt de bestanden dan weg.
            slots.append(
                ProductSlot(
                    path=vsa_op_verzoek.afgeleid_pad(source),
                    exists=bool(vsa_op_verzoek.bestanden(source)),
                    stamp_ok=gevraagd and vsa_op_verzoek.is_vers(source),
                    contract_ok=None,
                    needs_musescore=False,
                )
            )
        if oud_afspeelbestand.bestanden(source):
            # Laatste slot: het oude afspeelbestand moet weg (nooit "vers").
            slots.append(
                ProductSlot(
                    path=oud_afspeelbestand.bestanden(source)[0],
                    exists=True,
                    stamp_ok=False,
                    contract_ok=None,
                    needs_musescore=False,
                )
            )
        return slots

    def sync(self, source: Path, *, need: Sequence[bool], dry_run: bool) -> None:
        need = list(need)
        if oud_afspeelbestand.bestanden(source):
            # Het laatste slot is het oude afspeelbestand (zie slots_for).
            if need.pop():
                oud_afspeelbestand.verwijder(source, dry_run=dry_run)
        need_from_ir = bool(need[0]) if len(need) > 0 else False
        # Slot 1 = weergave op verzoek.
        need_weergave = bool(need[1]) if len(need) > 1 else False
        if need_from_ir:
            sync_one(
                source,
                need_pdf=False,
                need_from_ir=need_from_ir,
                dry_run=dry_run,
            )
        if need_weergave:
            if vsa_op_verzoek.is_gevraagd(source):
                vsa_op_verzoek.maak(source, dry_run=dry_run)
            else:
                vsa_op_verzoek.verwijder(source, dry_run=dry_run)


KIND = MvsaKind()


def main(argv: list[str] | None = None) -> int:
    state: dict[str, object] = {"dry_run": False, "root": None}

    def _remember(ns: object) -> None:
        state["dry_run"] = bool(getattr(ns, "dry_run", False))
        state["root"] = getattr(ns, "root", None)

    rc = main_for_kind(
        KIND,
        argv,
        description=(
            "Exporteer stale from-ir MusicXML (partituurversie, met "
            "transliteratie) vanuit bibliotheek-.mvsa (via mvsa score-ir; "
            "geen A4-product-PDF; "
            "blad = index.md.pdf). Sectie-from-ir alleen bij bieb …@sectie."
        ),
        default_root=DEFAULT_ROOT,
        after_parse=_remember,
    )
    try:
        root = resolve_root(state["root"], repo_root=REPO_ROOT)
    except InputPathError:
        return rc  # al gemeld door main_for_kind
    sync_referenced_sectie_products(root, dry_run=bool(state["dry_run"]))
    return rc


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="sync_mvsa_products"))
