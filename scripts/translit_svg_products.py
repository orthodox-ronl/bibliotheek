"""Translit-siblings naast ``.vsa`` / ``.mvsa`` (§5a).

SVG (vorm A), namen gelijk aan VSA-tooling ``derived_svg_output_path``:

- ``{bron}.translit-latn.svg`` — regel in Latijns schrift (bij Kerkslavisch)
- ``{bron}.translit-cyrl.svg`` — regel in Cyrillisch schrift (bij Nederlands)
- ``{bron}.translit.svg`` — beide richtingen in één partituur (alleen hybride)

Coria-MXL (alleen ``.mvsa``): ``{bron}.translit.mxl`` via
``mvsa mxl --translit-as-parts`` (extra parts per schrift; één bestand).
Kale ``{bron}.mxl`` blijft zonder hulp-parts.

Welke SVG’s: puur Cyrillisch → latn; puur Latijns → cyrl; hybride → latn +
cyrl + both.
Geen Latin/Cyrillisch → geen translit-producten. Geen both voor niet-hybride.
``.mscz`` als notatiebron: geen translit-SVG via bibliotheek-products
(bewust; zie publicatiecontrole). Translit-MXL volgt «er is iets te
translitereren».

Aanroep: na kale SVG-export vanuit sync (``vsa svg`` / ``mvsa``-straat);
niet in de Noten-keuzes van de eigen muziekrenderer.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from cli_style import check_call, detail
from product_kind import REPO_ROOT
from product_meta import (
    GENERATOR_MVSA,
    GENERATOR_VSA_PDF,
    SOURCE_KIND_MVSA,
    SOURCE_KIND_VSA,
    source_sha256,
    stamp_svg,
    utc_now_iso,
)
from street_meta import write_products_meta

MODUS_LATN = "latn"
MODUS_CYRL = "cyrl"
MODUS_BOTH = "both"
MODUS_BEIDE = "beide"  # pagina-PDF / UI-stand (niet export-CLI)
META_KEY_LATN = "svg-translit-latn"
META_KEY_CYRL = "svg-translit-cyrl"
META_KEY_BOTH = "svg-translit-beide"
META_KEY_MXL = "mxl-translit"

_META_KEYS = {
    MODUS_LATN: META_KEY_LATN,
    MODUS_CYRL: META_KEY_CYRL,
    MODUS_BOTH: META_KEY_BOTH,
}

_EXPORT_MODI = {MODUS_LATN, MODUS_CYRL, MODUS_BOTH}


def product_translit_svg(
    source: Path, modus: str, sectie: str | None = None
) -> Path:
    """``lied.vsa`` + ``latn`` → ``lied.vsa.translit-latn.svg``; ``both`` → ``.translit.svg``.

    Met *sectie* (alleen ``.mvsa``): ``lied.mvsa@sectie.translit-latn.svg``.
    """
    stam = f"{source.name}@{sectie}" if sectie else source.name
    m = (modus or "").casefold()
    if m in {MODUS_BOTH, MODUS_BEIDE}:
        return source.with_name(f"{stam}.translit.svg")
    if m not in {MODUS_LATN, MODUS_CYRL}:
        raise ValueError(f"onbekende translit-modus {modus!r} (latn|cyrl|both)")
    return source.with_name(f"{stam}.translit-{m}.svg")


def product_translit_mxl(source: Path) -> Path:
    """``lied.mvsa`` → ``lied.mvsa.translit.mxl`` (Coria + hulp-parts)."""
    return source.with_name(f"{source.name}.translit.mxl")


def expects_translit_mxl(source: Path) -> bool:
    """True als deze bron een Coria-translit-``.mxl`` hoort te krijgen.

    Alleen ``.mvsa`` (tooling ``--translit-as-parts``); en alleen als er
    Latin/Cyrillisch in de bron zit.
    """
    if source.suffix.lower() != ".mvsa":
        return False
    return bool(translit_modi_for_source(source))


def meta_key_for_modus(modus: str) -> str:
    m = (modus or "").casefold()
    if m not in _META_KEYS:
        raise ValueError(f"onbekende translit-modus {modus!r}")
    return _META_KEYS[m]


def translit_modi_for_text(text: str) -> tuple[str, ...]:
    """Welke translit-SVG-modi bij deze brontekst horen (§5a).

    Puur Cyrillisch → ``latn``; puur Latijns → ``cyrl``; hybride →
    ``latn``, ``cyrl`` én ``both`` (``.translit.svg``). Nooit both zonder hybride.
    """
    from vsa.transliterate import has_cyrillic, has_latin_letter

    cyr = has_cyrillic(text)
    lat = has_latin_letter(text)
    if cyr and lat:
        return (MODUS_LATN, MODUS_CYRL, MODUS_BOTH)
    if cyr:
        return (MODUS_LATN,)
    if lat:
        return (MODUS_CYRL,)
    return ()


def translit_modi_for_source(source: Path) -> tuple[str, ...]:
    """Modi uit de gezongen tekst van een ``.vsa``/``.mvsa``.

    Welke tekst telt (geen stemregels, frontmatter, commentaar of andere talen)
    bepaalt VSA-tooling; hier komt alleen ``both`` erbij voor hybride stukken.
    """
    if source.suffix.lower() not in {".vsa", ".mvsa"}:
        return ()
    from vsa.transliterate import translit_schriften_for_source as sung_modi

    try:
        modi = sung_modi(source)
    except OSError:
        return ()
    if MODUS_LATN in modi and MODUS_CYRL in modi:
        return (MODUS_LATN, MODUS_CYRL, MODUS_BOTH)
    return modi


def page_translit_modi(sources: list[Path] | tuple[Path, ...]) -> tuple[str, ...]:
    """Unie van enkelvoudige modi (latn/cyrl) over notatiebronnen op één blad."""
    needed: set[str] = set()
    for source in sources:
        for m in translit_modi_for_source(source):
            if m in {MODUS_LATN, MODUS_CYRL}:
                needed.add(m)
    return tuple(m for m in (MODUS_LATN, MODUS_CYRL) if m in needed)


def page_needs_beide_pdf(sources: list[Path] | tuple[Path, ...]) -> bool:
    """True als het blad zowel latn- als cyrl-translit nodig heeft (gemengd/hybride)."""
    modi = page_translit_modi(sources)
    return MODUS_LATN in modi and MODUS_CYRL in modi


def beide_modus_for_source(source: Path) -> str | None:
    """Welke translit-SVG past bij «beide knoppen» voor deze bron.

    Hybride → ``both`` (``.translit.svg``); puur Kerkslavisch → latn; puur Nederlands → cyrl.
    ``None`` = kale SVG.
    """
    modi = translit_modi_for_source(source)
    if MODUS_BOTH in modi:
        return MODUS_BOTH
    if MODUS_LATN in modi:
        return MODUS_LATN
    if MODUS_CYRL in modi:
        return MODUS_CYRL
    return None


def pagina_translit_pdf_path(md_path: Path, modus: str) -> Path:
    """``index.md`` + ``latn`` → ``index.md.translit-latn.pdf``."""
    m = (modus or "").casefold()
    if m not in {MODUS_LATN, MODUS_CYRL, MODUS_BEIDE}:
        raise ValueError(f"onbekende translit-modus {modus!r}")
    return md_path.with_name(f"{md_path.name}.translit-{m}.pdf")


def _cli_for_source(source: Path) -> list[str]:
    suf = source.suffix.lower()
    if suf == ".vsa":
        return [sys.executable, "-m", "vsa.cli", "svg"]
    if suf == ".mvsa":
        return [sys.executable, "-m", "vsa.cli_mvsa", "svg"]
    raise ValueError(
        f"translit-SVG alleen voor .vsa/.mvsa, niet {source.suffix!r}"
    )


def _source_kind_and_generator(source: Path) -> tuple[str, str]:
    if source.suffix.lower() == ".mvsa":
        return SOURCE_KIND_MVSA, GENERATOR_MVSA
    return SOURCE_KIND_VSA, GENERATOR_VSA_PDF


def export_one_translit_svg(
    source: Path, modus: str, sectie: str | None = None
) -> Path:
    """Roep tooling ``svg --translit`` / ``--translit-modus`` aan; retourneer pad."""
    m = (modus or "").casefold()
    if m == MODUS_BEIDE:
        m = MODUS_BOTH
    if m not in _EXPORT_MODI:
        raise ValueError(f"onbekende translit-modus {modus!r} (latn|cyrl|both)")
    dest = product_translit_svg(source, m, sectie)
    cmd = [*_cli_for_source(source), str(source), "-o", str(dest)]
    if sectie:
        cmd.extend(["--section", sectie])
    if m == MODUS_BOTH:
        # Zonder --translit-modus = beide hulprichtingen (.translit.svg).
        cmd.append("--translit")
    else:
        cmd.extend(["--translit-modus", m])
        if source.suffix.lower() == ".vsa":
            # Bij .vsa vervangt de transliteratie de brontekst: twee regels
            # zetten hoogte- en lengtetekens te ver uit elkaar.
            cmd.append("--translit-alleen")
    check_call(cmd, cwd=str(REPO_ROOT))
    if not dest.is_file():
        raise RuntimeError(f"translit-SVG ontbreekt na export: {dest}")
    return dest


def translit_svgs_fresh(source: Path, digest: str | None = None) -> bool:
    """True als alle verwachte translit-SVG’s bestaan en stamp/meta klopt."""
    from street_meta import stamp_ok_or_meta

    modi = translit_modi_for_source(source)
    if not modi:
        return True
    digest = digest or source_sha256(source)
    kind, _gen = _source_kind_and_generator(source)
    for modus in modi:
        path = product_translit_svg(source, modus)
        meta_key = meta_key_for_modus(modus)
        stamp_ok = _stamp_ok_translit_svg(path, digest, source_kind=kind)
        if not stamp_ok_or_meta(
            source,
            required_keys={meta_key},
            stamp_ok=stamp_ok,
        ):
            return False
    return True


def _stamp_ok_translit_svg(
    svg: Path, source_hash: str, *, source_kind: str
) -> bool:
    from product_meta import FIELD_SOURCE_KIND, FIELD_SOURCE_SHA, read_svg_stamp

    if not svg.is_file():
        return False
    stamp = read_svg_stamp(svg)
    kind = stamp.get(FIELD_SOURCE_KIND, source_kind)
    if kind not in {"", source_kind}:
        return False
    return stamp.get(FIELD_SOURCE_SHA, "") == source_hash


def remove_obsolete_translit(source: Path) -> list[Path]:
    """Wis translit-siblings (ook ``@sectie``) die niet meer bij de bron horen.

    Bijv. na een taalcorrectie van hybride naar puur Kerkslavisch.
    """
    modi = translit_modi_for_source(source)
    pattern = re.compile(
        re.escape(source.name) + r"(@[^/]*?)?\.translit(-latn|-cyrl|-nls|-ksl)?\.(svg|mxl)"
    )
    removed: list[Path] = []
    drop_keys: set[str] = set()
    for path in sorted(source.parent.iterdir()):
        match = pattern.fullmatch(path.name)
        if not match:
            continue
        modus = (match[2] or f"-{MODUS_BOTH}")[1:]
        if match[3] == "mxl":
            if modi:
                continue
            key = META_KEY_MXL
        else:
            if modus in modi:
                continue
            # Ook oude namen (nls/ksl) horen niet meer bij de bron.
            key = _META_KEYS.get(modus, f"svg-translit-{modus}")
        detail(f"  DEL  {path.name} (hoort niet meer bij de bron)")
        path.unlink()
        removed.append(path)
        if not match[1]:
            drop_keys.add(key)
    if drop_keys:
        from vsa.products_meta import drop_product_keys

        drop_product_keys(source, drop_keys)
    return removed


def sync_translit_svgs(
    source: Path,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> dict[str, Path]:
    """Bouw ontbrekende/stale translit-SVG’s; merge products-meta.

    ``force``: altijd opnieuw exporteren (bijv. na kale bron-SVG-export).
    Retourneert meta-key → pad voor geschreven (of al verse) bestanden.
    """
    if not dry_run:
        remove_obsolete_translit(source)
    modi = translit_modi_for_source(source)
    if not modi:
        return {}

    digest = source_sha256(source)
    generated_at = utc_now_iso()
    kind, generator = _source_kind_and_generator(source)
    written: dict[str, Path] = {}

    from input_paths import rel_for_log

    rel = rel_for_log(source, repo_root=REPO_ROOT)

    for modus in modi:
        dest = product_translit_svg(source, modus)
        meta_key = meta_key_for_modus(modus)
        fresh = _stamp_ok_translit_svg(dest, digest, source_kind=kind)
        if fresh and not force:
            written[meta_key] = dest
            continue
        flag = "--translit" if modus == MODUS_BOTH else f"--translit-modus {modus}"
        detail(f"  EXP  {rel} -> {dest.name} ({flag})")
        if dry_run:
            written[meta_key] = dest
            continue
        export_one_translit_svg(source, modus)
        stamp_svg(
            dest,
            source_hash=digest,
            source_kind=kind,
            generated_at=generated_at,
            generator=generator,
        )
        written[meta_key] = dest

    if written and not dry_run:
        # Tooling ``mvsa/vsa svg --translit-modus`` schrijft meta-key ``svg``
        # naar het translit-bestand; herstel de kale scherm-SVG.
        main_svg = source.with_name(f"{source.name}.svg")
        if main_svg.is_file():
            written["svg"] = main_svg
        write_products_meta(source, written, merge=True)
    return written


def restore_whole_piece_svg_meta(source: Path) -> None:
    """Zet products-meta ``svg``/``svg-translit-*`` terug op hele-stuk-bestanden.

    Een ``--section``-export laat tooling die keys naar het sectiebestand wijzen.
    """
    products: dict[str, Path] = {}
    main_svg = source.with_name(f"{source.name}.svg")
    if main_svg.is_file():
        products["svg"] = main_svg
    for modus in translit_modi_for_source(source):
        path = product_translit_svg(source, modus)
        if path.is_file():
            products[meta_key_for_modus(modus)] = path
    if products:
        write_products_meta(source, products, merge=True)


def _stamp_ok_translit_mxl(mxl: Path, source_hash: str) -> bool:
    from product_meta import FIELD_SOURCE_KIND, FIELD_SOURCE_SHA, read_mxl_stamp

    if not mxl.is_file():
        return False
    stamp = read_mxl_stamp(mxl)
    kind = stamp.get(FIELD_SOURCE_KIND, SOURCE_KIND_MVSA)
    if kind not in {"", SOURCE_KIND_MVSA}:
        return False
    return stamp.get(FIELD_SOURCE_SHA, "") == source_hash


def translit_mxl_fresh(source: Path, digest: str | None = None) -> bool:
    """True als verwachte translit-``.mxl`` vers is (of niet verwacht)."""
    from street_meta import stamp_ok_or_meta

    if not expects_translit_mxl(source):
        return True
    digest = digest or source_sha256(source)
    path = product_translit_mxl(source)
    return stamp_ok_or_meta(
        source,
        required_keys={META_KEY_MXL},
        stamp_ok=_stamp_ok_translit_mxl(path, digest),
    )


def export_one_translit_mxl(source: Path) -> Path:
    """``mvsa mxl --translit-as-parts`` → ``{bron}.translit.mxl``."""
    if source.suffix.lower() != ".mvsa":
        raise ValueError(
            f"translit-MXL (--translit-as-parts) alleen voor .mvsa, niet {source.suffix!r}"
        )
    dest = product_translit_mxl(source)
    cmd = [
        sys.executable,
        "-m",
        "vsa.cli_mvsa",
        "mxl",
        str(source),
        "--translit-as-parts",
        "-o",
        str(dest),
    ]
    check_call(cmd, cwd=str(REPO_ROOT))
    if not dest.is_file():
        raise RuntimeError(f"translit-MXL ontbreekt na export: {dest}")
    return dest


def _stamp_translit_mxl_file(
    mxl: Path,
    *,
    source_hash: str,
    generated_at: str,
) -> None:
    from coria_mxl import load_score_xml, require_no_spaces, write_mxl
    from product_meta import stamp_mxl_source

    require_no_spaces(mxl)
    root = load_score_xml(mxl)
    stamp_mxl_source(
        root,
        source_hash=source_hash,
        source_kind=SOURCE_KIND_MVSA,
        generated_at=generated_at,
        generator=GENERATOR_MVSA,
    )
    write_mxl(mxl, root)


def sync_translit_mxl(
    source: Path,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> dict[str, Path]:
    """Bouw ontbrekende/stale ``{bron}.translit.mxl``; merge products-meta."""
    if not expects_translit_mxl(source):
        return {}

    digest = source_sha256(source)
    generated_at = utc_now_iso()
    dest = product_translit_mxl(source)
    fresh = _stamp_ok_translit_mxl(dest, digest)
    if fresh and not force:
        # Bestand is vers maar de meta kent het nog niet: alleen de meta bijwerken.
        # Zonder dit blijft de slot eeuwig "verouderd" terwijl fix niets doet.
        from street_meta import meta_status

        if not dry_run and meta_status(source, required_keys={META_KEY_MXL})[0] != "ok":
            write_products_meta(source, {META_KEY_MXL: dest}, merge=True)
        return {META_KEY_MXL: dest}

    from input_paths import rel_for_log

    rel = rel_for_log(source, repo_root=REPO_ROOT)
    detail(f"  EXP  {rel} -> {dest.name} (--translit-as-parts)")
    if dry_run:
        return {META_KEY_MXL: dest}

    export_one_translit_mxl(source)
    _stamp_translit_mxl_file(
        dest, source_hash=digest, generated_at=generated_at
    )
    # Tooling ``mvsa mxl --translit-as-parts`` schrijft meta-key ``mxl`` naar
    # het translit-bestand. Zet canonieke Coria-``.mxl`` terug + translit-key.
    products: dict[str, Path] = {META_KEY_MXL: dest}
    main_mxl = source.with_name(f"{source.name}.mxl")
    if main_mxl.is_file():
        products["mxl"] = main_mxl
    write_products_meta(source, products, merge=True)
    return {META_KEY_MXL: dest}
