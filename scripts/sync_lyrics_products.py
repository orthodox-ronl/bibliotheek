"""Maak sibling ``{stam}.vsa.lyrics.txt`` / ``.mvsa.lyrics.txt`` / ``.mscz.lyrics.txt``.

Platte gezongen tekst via ``vsa.text_export`` (``.vsa`` / ``.mvsa`` / MusicXML /
``.mscz``). Stamp-regels bovenaan (``# vsa-source-sha256:`` …). Slaat ``input/``,
``manueel/manual`` en ``*.print.mscz`` over. Bij basispartituur-``.mscz``:
eerst verse sibling-``.mscz.mxl`` (zonodig ``mscz mxl``); anders tijdelijk
via tooling uit de ``.mscz``.
"""

from __future__ import annotations

from cli_style import detail
from pathlib import Path
from typing import Sequence

from product_kind import (
    DEFAULT_ROOT,
    REPO_ROOT,
    ProductSlot,
    catalog_eligible,
    main_for_kind,
    require_no_spaces_name,
)
from product_meta import (
    FIELD_GENERATED_AT,
    FIELD_GENERATOR,
    FIELD_SOURCE_KIND,
    FIELD_SOURCE_SHA,
    GENERATOR_LYRICS,
    SOURCE_KIND_MVSA,
    SOURCE_KIND_PARTITUUR,
    SOURCE_KIND_VSA,
    partituur_sha256,
    read_mxl_stamp,
    read_mvsa_stamp,
    source_sha256,
    stamp_sha_from_dict,
    utc_now_iso,
)
from product_regen import RegenPolicy, list_source_paths
from score_filenames import is_derived_mscz, is_print_mscz
import street_meta
from street_meta import stamp_ok_or_meta
from sync_mscz_products import legacy_mxl_for_mscz, product_mxl_for_mscz
from sync_vsa_products import folder_is_handmatig

_STAMP_PREFIX = "# vsa-"


def product_path_for_source(source: Path) -> Path:
    """``naam.vsa`` → ``naam.vsa.lyrics.txt``; idem ``.mvsa`` / ``.mscz``."""
    return Path(str(source) + ".lyrics.txt")


def collect_lyric_sources(root: Path) -> list[Path]:
    out: list[Path] = []
    explicit = root.is_file()
    for path in list_source_paths(root, pattern="*"):
        if not path.is_file():
            continue
        suf = path.suffix.lower()
        if suf not in {".vsa", ".mvsa", ".mscz"}:
            continue
        name = path.name.lower()
        if name.endswith((".syl.vsa", ".mvsa.vsa")):
            continue
        if name.endswith(".mscz.mvsa"):
            continue
        if suf == ".mscz" and is_print_mscz(path):
            continue
        if suf == ".mscz" and not explicit and is_derived_mscz(path):
            continue
        if not catalog_eligible(path, folder_is_handmatig=folder_is_handmatig):
            continue
        require_no_spaces_name(path)
        out.append(path)
    return out


def source_kind_for(path: Path) -> str:
    suf = path.suffix.lower()
    if suf == ".mvsa":
        return SOURCE_KIND_MVSA
    if suf == ".mscz":
        return SOURCE_KIND_PARTITUUR
    return SOURCE_KIND_VSA


def lyrics_body(path: Path) -> str:
    """Platte tekst zonder stamp-header."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    lines = text.splitlines()
    i = 0
    while i < len(lines) and lines[i].startswith(_STAMP_PREFIX):
        i += 1
    if i < len(lines) and lines[i].strip() == "":
        i += 1
    return "\n".join(lines[i:]).strip()


def digest_for_source(source: Path) -> str:
    if source.suffix.lower() == ".mscz":
        return partituur_sha256(source)
    return source_sha256(source)


def is_stale(source: Path, lyrics: Path) -> bool:
    if not lyrics.is_file():
        return True
    stamp = read_mvsa_stamp(lyrics)
    if stamp.get(FIELD_SOURCE_KIND) != source_kind_for(source):
        return True
    if stamp.get(FIELD_SOURCE_SHA) != digest_for_source(source):
        return True
    return False


def _fresh_mscz_mxl(source: Path) -> Path | None:
    """Sibling-``.mscz.mxl`` (of legacy ``.mxl``) met passende partituur-stamp."""
    digest = partituur_sha256(source)
    for mxl in (product_mxl_for_mscz(source), legacy_mxl_for_mscz(source)):
        if not mxl.is_file():
            continue
        if stamp_sha_from_dict(read_mxl_stamp(mxl)) == digest:
            return mxl
    return None


def _ensure_mscz_mxl_for_lyrics(source: Path) -> Path | None:
    """Verse ``.mscz.mxl``; ontbreekt/stale → ``mscz mxl`` (zelfde straat als products)."""
    fresh = _fresh_mscz_mxl(source)
    if fresh is not None:
        return fresh
    from street_meta import write_products_meta
    from sync_mscz_products import _run_mscz_mxl

    detail(f"  MXL  {source.name} -> mscz mxl (voor lyrics)")
    _run_mscz_mxl(source)
    mxl = product_mxl_for_mscz(source)
    if not mxl.is_file():
        return None
    write_products_meta(source, {"mxl": mxl}, merge=True)
    return _fresh_mscz_mxl(source) or mxl


def _extract_plain(source: Path) -> str:
    try:
        from vsa.text_export import plain_text_from_path
    except ImportError as exc:
        raise SystemExit(
            "vsa.text_export ontbreekt — update VSA-tooling (vsa text / mscz text) "
            "via scripts\\_ensure.cmd --vsa-tool (tooling ≥ lyrics-uit-mscz)"
        ) from exc
    if source.suffix.lower() == ".mscz":
        mxl = _ensure_mscz_mxl_for_lyrics(source)
        if mxl is not None:
            return plain_text_from_path(mxl)
    return plain_text_from_path(source)


def sync_one(source: Path, *, dry_run: bool) -> None:
    from input_paths import rel_for_log

    lyrics = product_path_for_source(source)
    rel = rel_for_log(source, repo_root=REPO_ROOT)
    detail(f"  TXT  {rel} -> {lyrics.name}")
    if dry_run:
        return
    plain = _extract_plain(source)
    src_hash = digest_for_source(source)
    generated_at = utc_now_iso()
    kind = source_kind_for(source)
    header = "\n".join(
        [
            f"# {FIELD_SOURCE_SHA}: {src_hash}",
            f"# {FIELD_SOURCE_KIND}: {kind}",
            f"# {FIELD_GENERATED_AT}: {generated_at}",
            f"# {FIELD_GENERATOR}: {GENERATOR_LYRICS}",
            "",
            "",
        ]
    )
    body = plain.strip() + ("\n" if plain.strip() else "")
    from cli_style import atomic_write_text

    atomic_write_text(lyrics, header + body, newline="\n")
    if source.suffix.lower() != ".mscz":
        street_meta.write_products_meta(source, {"lyrics": lyrics}, merge=True)


class LyricsKind:
    id = "lyrics"
    label = "Lyrics-producten"
    source_noun = " bronnen"
    fix_cmd = r"scripts\products.cmd --kinds lyrics"

    def collect(self, root: Path) -> list[Path]:
        return collect_lyric_sources(root)

    def slots_for(self, source: Path, policy: RegenPolicy) -> list[ProductSlot]:
        del policy
        lyrics = product_path_for_source(source)
        exists = lyrics.is_file()
        stamp_ok = (not is_stale(source, lyrics)) if exists else False
        if exists and source.suffix.lower() != ".mscz":
            # vsa/mvsa: versheid uit products-meta (zoals de andere sporen).
            stamp_ok = stamp_ok_or_meta(
                source, required_keys={"lyrics"}, stamp_ok=stamp_ok
            )
        return [
            ProductSlot(
                path=lyrics,
                exists=exists,
                stamp_ok=stamp_ok,
                contract_ok=None,
                needs_musescore=False,
            )
        ]

    def sync(self, source: Path, *, need: Sequence[bool], dry_run: bool) -> None:
        if need and need[0]:
            sync_one(source, dry_run=dry_run)


KIND = LyricsKind()


def main(argv: list[str] | None = None) -> int:
    return main_for_kind(
        KIND,
        argv,
        description="Genereer stale .lyrics.txt naast bibliotheek-.vsa/.mvsa/.mscz.",
        default_root=DEFAULT_ROOT,
    )


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="sync_lyrics_products"))
