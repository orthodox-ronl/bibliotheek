"""Bouw index.md.pdf voor bladermap-index.md (koormap/catalogus).

A4-compositie uit shortcode ``kop`` (en legacy ``#`` / HTML-titels) + kale
muziek-SVG's (geen catalogus-product-PDF's plakken). Bij voorkeur de
catalogus-sibling tall-SVG (``*.mvsa.svg`` / ``*.mscz.svg`` / ``*.vsa.svg``);
lokaal opnieuw exporteren als die ontbreekt of de herkomststempel niet bij
de bron past. Inline ``::: vsa`` / ``::: vsa-notatie``-blokken in de
Markdown (alias zoals VSA-tooling ``block_parser``) worden naar SVG
gerenderd en in documentvolgorde meegenomen. Versheid van ``index.md.pdf``
hangt ook van die sibling-SVG’s af. Compose snijdt op systeembrenzen
(MuseScore ``StaffLines``, anders VSA ``vsa-line``) zodat rest-ruimte na
titel/proza op A4 wél gevuld wordt.

Naast de basis-PDF: optioneel ``index.md.translit-latn.pdf`` /
``index.md.translit-cyrl.pdf`` (§5a) uit translit-SVG-siblings
(``.translit-latn.svg`` / ``.translit-cyrl.svg``); bij gemengd blad
ook ``index.md.translit-beide.pdf`` (per bron de passende richting).

Catalogus-leaves zonder Markdown-titel: afgeleide leaf-titel injecteren
(zelfde algoritme als Hugo; zie ``ensure_catalogus_derived_titles``).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import vsa_op_verzoek  # noqa: E402
import pdf_eigen  # noqa: E402
import weergave  # noqa: E402
from catalogus_root import inwendig_id, uiterlijk_pad  # noqa: E402
from inzet_regel import inzet_bron, inzet_regel  # noqa: E402
from score_filenames import is_afgeleide_vsa  # noqa: E402
from pdf_mdparse import (  # noqa: E402,F401  (stap 10: namen blijven hier importeerbaar)
    _ID,
    _KOP_ALIGNS,
    _KOP_SIZES,
    _MD_HEADING,
    _ONDERDELEN,
    _PARAM_SC,
    _SC,
    _TEXT_ONDERDELEN,
    _UITLIJNING,
    _UITLIJNINGEN,
    _VELD_PAD,
    _WITRUIMTE_PT,
    _body_without_frontmatter,
    _expand_param_shortcodes,
    _frontmatter_block,
    _hugo_page_params,
    _lookup_param,
    _md_heading_size,
    _parse_kop_style,
    _parse_onderdeel,
    _parse_schrift,
    _parse_regelbreedte,
    _parse_systemen,
    _parse_tussenruimte,
    _parse_uitlijning,
    _parse_weergave,
    _parse_yaml_block,
    _unquote_scalar,
    _witruimte_points,
)
import pdf_onderdelen as _onderdelen  # noqa: E402
import pdf_bronnen as _bronnen  # noqa: E402
from pdf_onderdelen import (  # noqa: E402,F401  (stap 10: namen blijven hier importeerbaar)
    _AT_FIELD,
    _LITURGY_COPY,
    _MSCZ_COLOPHON_VBOX,
    _MSCZ_COPYRIGHT,
    _YAML_FIELD,
    _field_from_source_text,
    _ref_sectie,
    _strip_tags,
    _uv_base,
)
from pdf_systemen import (  # noqa: E402,F401  (stap 10: namen blijven hier importeerbaar)
    _BRACKET_OPEN,
    _BRACKET_POLY,
    _MATRIX,
    _PATH_TOK,
    _SVG_NUM,
    _SYSTEM_GAP_MIN,
    _bracket_spans,
    _cluster_systems,
    _group_staves_by_brackets,
    _path_local_ys,
    _polyline_bracket_spans,
    _score_systems,
    _staff_line_ys,
    _vsa_line_systems,
    inkort_stroken,
    system_cut_points_pdf,
    vsa_regel_posities_pdf,
)
from pdf_svg_tekst import (  # noqa: E402,F401  (stap 10: namen blijven hier importeerbaar)
    _IDENTITY,
    _Matrix,
    _SVG_ATTR_RE,
    _SVG_TEXT_RE,
    _SVG_TRANSFORM_RE,
    _emphasis_font_files,
    _font_for_md_style,
    _matrix_mul,
    _md_inline_plain_and_style,
    _notation_font_file,
    _parse_svg_text_nodes,
    _svg_matrix,
    _title_font_files,
    _walk_svg,
    open_svg_as_pdf,
)
from cli_style import (  # noqa: E402
    add_verbose_argument,
    atomic_replace,
    count,
    detail,
    hard,
    info,
    note,
    ok,
    refuse,
    section,
    set_verbose,
)


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content-source"
CATALOGUS = CONTENT / "catalogus"

# A4 in PDF-punten (1 pt = 1/72 inch)
_A4_W = 595.28
_A4_H = 841.89
_MARGIN = 28.0  # ~10 mm; tooling --compact zet Style-marges al strakker
_INZET_PT = 9.0  # regel "Inzet ..." boven een stuk in VSA-notatie
_INZET_H = _INZET_PT * 1.35 + 2.0
_INZET_FONT = Path(__file__).resolve().parents[1] / "static" / "fonts" / "inzet-dejavu.ttf"

_H1_HTML = re.compile(
    r"<h1\b[^>]*>(.*?)</h1>",
    re.IGNORECASE | re.DOTALL,
)
# CSS ``koormap-kop--*`` (site.css): ~1.75rem / 1.25rem / 1rem bij 12 pt basis
_KOP_FONT_PT = {"groot": 21.0, "middel": 15.0, "klein": 12.0, "tussenregel": 13.5}
# Insteekbladen (map ``Diensten``): vaste maten, schermpartituur/paginataal §9.3.
# De gezongen tekst in VSA-notatie krijgt één grootte; koppen zijn daarop afgestemd.
_INSTEEK_KOP_FONT_PT = {"groot": 21.0, "middel": 18.0, "klein": 13.0, "tussenregel": 17.0}
_INSTEEK_TEKST_PT = 16.0
_INSTEEK_BOVEN_KOP = 16.0  # extra ruimte boven een kop of tussenregel
_SVG_VSA_LETTER = re.compile(r'<text\b[^>]*\bfont-size="([0-9.]+)"')
_SVG_BREEDTE = re.compile(r'<svg\b[^>]*\bwidth="([0-9.]+)')


def is_insteekblad(dest: Path) -> bool:
    """True voor een blad in ``koormappen/<koor>/Diensten/``."""
    delen = [d.lower() for d in Path(dest).parts]
    return "koormappen" in delen and "diensten" in delen[delen.index("koormappen") :]


def _vsa_letter_pt(svg: str, breedte_pt: float) -> float | None:
    """Lettergrootte (punten, schaal 1) in een VSA-notatieplaatje; anders None."""
    if 'class="vsa-svg"' not in svg:
        return None
    letter = _SVG_VSA_LETTER.search(svg)
    breedte = _SVG_BREEDTE.search(svg)
    if not letter or not breedte:
        return None
    return float(letter.group(1)) * breedte_pt / float(breedte.group(1))


# Alias ``::: vsa`` ≡ ``::: vsa-notatie`` (VSA-tooling block_parser).
_INLINE_VSA_FENCE = re.compile(
    r"(?ms)^[ \t]*:::[ \t]*(?:vsa-notatie|vsa)\b([^\n]*)\n"
    r"(.*?)"
    r"^[ \t]*:::[ \t]*\s*$"
)
_INLINE_VSA_OPEN = re.compile(
    r"(?im)^[ \t]*:::[ \t]*(?:vsa-notatie|vsa)\b"
)


@dataclass
class TitleItem:
    """``kop`` (contract §6) of Markdown-``#``-kop (altijd links)."""

    text: str
    size: str = "groot"  # groot | middel | klein
    align: str = "midden"  # links | midden | rechts

    @property
    def prominent(self) -> bool:
        return self.size == "groot"


@dataclass
class TextItem:
    """Markdown-proza of opgelost bieb-onderdeel (links uitgelijnd)."""

    text: str


@dataclass
class MusicItem:
    uv_id: str
    compact: bool
    align: str = "links"  # links | midden | rechts (alleen bij smallere SVG)
    weergave: str | None = None  # weergave= op bieb/muziek
    source: Path | None = None  # vaste bron (tests); anders uit de catalogus
    schrift: str | None = None  # schrift= op bieb/muziek: .vsa vast in dat schrift
    breedte: float | None = None  # regelbreedte= (eigen renderer; standaard 1150)
    systemen: int | None = None  # systemen= : gewenst aantal systemen

    @property
    def key(self) -> str:
        key = str(self.source) if self.source else self.uv_id
        if self.weergave:
            key = f"{key}|{self.weergave}"
        return f"{key}#{self.schrift}" if self.schrift else key

    def bron(self) -> Path:
        if self.source:
            return self.source
        if self.schrift:
            return _vsa_bron(self.uv_id, self.schrift)
        if not _ref_sectie(self.uv_id):
            op_verzoek = _vsa_op_verzoek_bron(self.uv_id, self.weergave)
            if op_verzoek:
                return op_verzoek
        return find_notation_source(self.uv_id)


@dataclass
class InlineVsaItem:
    """Eenstemmig VSA-blok uit ``::: vsa`` / ``::: vsa-notatie`` in de Markdown."""

    key: str
    body: str
    compact: bool
    align: str = "links"
    breedte: float | None = None  # regelbreedte= (vsa-eenheden; standaard 800)


@dataclass
class SpaceItem:
    """Verticale witruimte (shortcode ``witruimte``); hoogte in PDF-punten."""

    points: float


FlowItem = TitleItem | TextItem | MusicItem | InlineVsaItem | SpaceItem

_PROSE_PT = 11.0


@dataclass
class PageFlow:
    """Eén PDF-bladgroep (pdf-pagina of apart pdf-bijelkaar-blok)."""

    items: list[FlowItem] = field(default_factory=list)
    # tussenruimte= op pdf-bijelkaar: deel van de extra witruimte tussen VSA-regels
    tussenruimte: float = 1.0

    @property
    def music_ids(self) -> list[str]:
        return [i.uv_id for i in self.items if isinstance(i, MusicItem)]

    @property
    def has_music(self) -> bool:
        return any(
            isinstance(i, (MusicItem, InlineVsaItem)) for i in self.items
        )

    @property
    def any_compact(self) -> bool:
        return any(
            isinstance(i, (MusicItem, InlineVsaItem)) and i.compact
            for i in self.items
        )


def _vsa_op_verzoek_bron(uv_id: str, gevraagd: str | None) -> Path | None:
    """``{stam}.mvsa.vsa`` als deze plek ``vsa`` vraagt en de map alleen ``.mvsa`` heeft.

    Het bestand hoeft nog niet te bestaan: zo kent het plan de PDF al vóór
    ``fix`` het maakt.
    """
    leaf = _leaf_dir(uv_id)
    if not leaf.is_dir() or (gevraagd or weergave.blad_weergave(leaf)) != weergave.VSA:
        return None
    mvsa = vsa_op_verzoek.mvsa_bron_van_leaf(leaf)
    return vsa_op_verzoek.afgeleid_pad(mvsa) if mvsa else None


def _vsa_bron(uv_id: str, schrift: str) -> Path:
    """Bron van het .vsa-plaatje, voor een stuk met ``schrift=``."""
    if _ref_sectie(uv_id):
        raise ValueError(f'schrift="{schrift}" kan niet bij een @sectie: {uv_id}')
    bron = weergave.bronnen_per_weergave(_leaf_dir(uv_id)).get(
        weergave.VSA
    ) or _vsa_op_verzoek_bron(uv_id, weergave.VSA)
    if bron is None or bron.suffix.lower() != ".vsa":
        raise ValueError(
            f'schrift="{schrift}" gevraagd, maar {uv_id} heeft geen .vsa-plaatje'
        )
    return bron


def _markdown_has_pagina_music(text: str) -> bool:
    """True als de pagina-PDF muziek kan hebben (``bieb``/``muziek``/inline VSA)."""
    if "bieb" in text or "muziek" in text:
        return True
    return _INLINE_VSA_OPEN.search(text) is not None


def _gap_items(
    gap: str, *, compact: bool = False
) -> list[TitleItem | TextItem | InlineVsaItem]:
    """Markdown in gaten: ``#``-koppen, ``::: vsa``-blokken, alinea’s.

    Shortcode ``kop`` hoort niet hier — die komt via ``parse_page_flows``.
    Legacy HTML-``<h1>`` blijft ondersteund (links, groot). Inline VSA
    krijgt ``key=""``; ``parse_page_flows`` vult een unieke sleutel in.
    """
    items: list[tuple[int, TitleItem | TextItem | InlineVsaItem]] = []
    covered: list[tuple[int, int]] = []
    for m in _INLINE_VSA_FENCE.finditer(gap):
        body = (m.group(2) or "").strip()
        if body:
            opener = m.group(1) or ""
            items.append(
                (
                    m.start(),
                    InlineVsaItem(
                        key="",
                        body=body,
                        compact=compact,
                        align=_parse_uitlijning(opener) or "links",
                        breedte=_parse_regelbreedte(opener),
                    ),
                )
            )
        covered.append((m.start(), m.end()))
    for m in _INLINE_VSA_OPEN.finditer(gap):
        if any(a <= m.start() < b for a, b in covered):
            continue
        raise ValueError(
            "::: vsa-blok zonder sluitende ::: "
            f"(rond {gap[m.start() : m.start() + 48]!r})"
        )
    for m in _H1_HTML.finditer(gap):
        t = _strip_tags(m.group(1))
        if t:
            items.append(
                (
                    m.start(),
                    TitleItem(t, size="groot", align="links"),
                )
            )
            covered.append((m.start(), m.end()))
    for m in re.finditer(r"(?m)^.*$", gap):
        line = m.group(0)
        stripped = line.strip()
        if not stripped or stripped.startswith("{{"):
            continue
        start, end = m.start(), m.end()
        if any(a <= start < b or a < end <= b for a, b in covered):
            continue
        if re.match(r"(?i)^<h1\b", stripped):
            continue
        hm = _MD_HEADING.match(stripped)
        if hm:
            level = len(hm.group(1))
            label = hm.group(2).strip()
            if label and "{{" not in label:
                items.append(
                    (
                        start,
                        TitleItem(
                            label,
                            size=_md_heading_size(level),
                            align="links",
                        ),
                    )
                )
            continue
        items.append((start, TextItem(_strip_tags(stripped))))
    items.sort(key=lambda x: x[0])
    return [it for _, it in items]


def _veld_pad(params: str) -> str | None:
    m = _VELD_PAD.search(params)
    return m.group(1).strip() if m else None


def _leaf_source_text(uv_id: str) -> str:
    """Tekst voor veldresolutie: ``.mvsa`` / ``.vsa``, anders ``.mscz.mvsa``."""
    return _onderdelen._leaf_source_text(CATALOGUS, uv_id)


def _iter_mscx_texts(uv_id: str):
    """Yield MSCX XML-strings uit leaf-``.mscz``-bestanden."""
    return _onderdelen._iter_mscx_texts(CATALOGUS, uv_id)


def _copyright_from_mscz(uv_id: str) -> str:
    return _onderdelen._copyright_from_mscz(CATALOGUS, uv_id)


def _colofon_from_mscz(uv_id: str) -> str:
    """Volledige colofontekst uit MuseScore-VBox (titel ``Colofon``)."""
    return _onderdelen._colofon_from_mscz(CATALOGUS, uv_id)


def _build_colofon_text(uv_id: str) -> str:
    """Colofon: uit MSCZ-VBox, anders opgebouwd (copyright + bron + id)."""
    return _onderdelen._build_colofon_text(CATALOGUS, uv_id)


def resolve_bieb_onderdeel(uv_id: str, onderdeel: str, *, veld_pad: str = "") -> str:
    """Platte tekst voor bieb-onderdeel (leeg als onbekend/ontbrekend)."""
    return _onderdelen.resolve_bieb_onderdeel(
        CATALOGUS, uv_id, onderdeel, veld_pad=veld_pad
    )


_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)


def _breek_af(text: str, fontfile: Path, fontsize: float, breedte: float) -> list[str]:
    """Regels die op de bladbreedte passen; afbreken alleen bij spaties."""
    import pymupdf

    font = pymupdf.Font(fontfile=str(fontfile))
    uit: list[str] = []
    for regel in text.splitlines() or [text]:
        if font.text_length(regel, fontsize=fontsize) <= breedte:
            uit.append(regel)
            continue
        nu = ""
        for woord in regel.split(" "):
            proef = f"{nu} {woord}" if nu else woord
            if nu and font.text_length(proef, fontsize=fontsize) > breedte:
                uit.append(nu)
                nu = woord
            else:
                nu = proef
        uit.append(nu)
    return uit


def met_inzetregel() -> bool:
    """Komt de inzetregel in de blad-PDF? Voor de site (CI) wel, lokaal niet.

    ``BIEB_PDF_INZET=1`` of ``0`` gaat voor (``pdf.cmd --inzetregel`` zet 1).
    """
    keuze = os.environ.get("BIEB_PDF_INZET")
    if keuze is not None:
        return keuze == "1"
    return os.environ.get("CI") == "true"


def parse_page_flows(text: str) -> list[PageFlow]:
    """Bladgroepen: ``pdf-pagina`` of elk apart ``pdf-bijelkaar``-blok.

    Muziek binnen ``pdf-bijelkaar`` krijgt ``compact=True``.

    Standaard-``kop`` (groot) *vóór* het eerste bijelkaar-blok mag als
    bladkop alleen op het **eerste** bijelkaar-blad (niet herhaald op een
    volgend bijelkaar). Overige ``kop``-regels blijven in
    **documentvolgorde** bij hun muziek (koormap-paginataal §6 / §10.1) —
    nooit alle groot-koppen vooraf bundelen vóór alle ``bieb``-blokken.
    """
    params = _hugo_page_params(text)
    bronregels = text.splitlines()
    text = _expand_param_shortcodes(_body_without_frontmatter(text), params)
    # ``<!-- ... -->`` is uitgezet: niet afdrukken en shortcodes erin negeren.
    text = _HTML_COMMENT.sub("", text)
    finished: list[PageFlow] = []
    current = PageFlow()
    stack: list[str] = []
    open_blokken: list[str] = []  # openingsregel per bieb-blok, voor de foutmelding
    align_stack: list[str | None] = []  # uitlijning van het openstaande bieb-blok
    maat_stack: list[tuple[float | None, int | None]] = []  # regelbreedte, systemen
    weergave_stack: list[str | None] = []  # idem voor weergave=
    schrift_stack: list[str | None] = []  # idem voor schrift=
    bijelkaar = 0
    inline_vsa_n = 0
    # Alleen groot-koppen die nog vóór enige andere inhoud / bijelkaar staan.
    pending_titles: list[TitleItem] = []
    kop_stack: list[tuple[str, int]] = []  # (params, inner_start)
    pos = 0

    def drain_pending() -> None:
        """Zet uitgestelde bladkoppen in documentvolgorde in ``current``."""
        if pending_titles:
            current.items.extend(pending_titles)
            pending_titles.clear()

    def flush_current() -> None:
        nonlocal current
        drain_pending()
        if current.items:
            finished.append(current)
            current = PageFlow()

    def add_title(t: TitleItem) -> None:
        if bijelkaar == 0 and t.size == "groot" and not current.items:
            # Bladkop vóór eerste inhoud/bijelkaar → later injecteren
            # (eenmalig op eerste bijelkaar-blad), of drainen bij eerste
            # muziek/proza/witruimte zodat volgorde kop→muziek klopt.
            pending_titles.append(t)
        else:
            drain_pending()
            current.items.append(t)

    def gap_before(end: int) -> None:
        nonlocal pos, inline_vsa_n
        gap = text[pos:end]
        # Binnen ``kop … /kop``: tekst wordt bij sluiten gelezen, niet hier.
        if not kop_stack:
            for item in _gap_items(gap, compact=bijelkaar > 0):
                if isinstance(item, TitleItem):
                    add_title(item)
                elif isinstance(item, InlineVsaItem):
                    drain_pending()
                    inline_vsa_n += 1
                    current.items.append(
                        InlineVsaItem(
                            key=f"inline-vsa-{inline_vsa_n}",
                            body=item.body,
                            compact=item.compact,
                            align=item.align,
                            breedte=item.breedte,
                        )
                    )
                else:
                    drain_pending()
                    current.items.append(item)
        pos = end

    def _maat(params: str) -> tuple[float | None, int | None]:
        return _parse_regelbreedte(params), _parse_systemen(params)

    def _erfmaat() -> tuple[float | None, int | None]:
        """Maat van het dichtstbijzijnde bieb-blok dat er een heeft."""
        return next((m for m in reversed(maat_stack) if any(m)), (None, None))

    def add_music(
        uv_id: str,
        align: str | None = None,
        keuze: str | None = None,
        schrift: str | None = None,
        maat: tuple[float | None, int | None] = (None, None),
    ) -> None:
        breedte, systemen = maat
        if breedte and systemen:
            raise ValueError(
                f"regelbreedte en systemen kunnen niet allebei op {uv_id}: "
                "kies een vaste regelbreedte, of laat het aantal systemen bepalen"
            )
        if schrift and keuze and keuze != weergave.VSA:
            raise ValueError(
                f'schrift="{schrift}" kan niet samen met weergave="partituur": {uv_id}'
            )
        drain_pending()
        current.items.append(
            MusicItem(
                uv_id,
                compact=bijelkaar > 0,
                align=align or "links",
                weergave=keuze,
                schrift=schrift,
                breedte=breedte,
                systemen=systemen,
            )
        )

    def add_bieb_text(uv_id: str, onderdeel: str, *, veld_pad: str = "") -> None:
        value = resolve_bieb_onderdeel(uv_id, onderdeel, veld_pad=veld_pad)
        if value:
            drain_pending()
            current.items.append(TextItem(value))

    for m in _SC.finditer(text):
        gap_before(m.start())
        closing, name, params = m.group(1), m.group(2).lower(), m.group(3)
        pos = m.end()

        if closing:
            if name in ("kop", "tussenregel") and kop_stack:
                open_params, inner_start = kop_stack.pop()
                raw = text[inner_start : m.start()]
                label = _strip_tags(raw)
                if label:
                    if name == "kop":
                        align, size = _parse_kop_style(open_params)
                    else:
                        align, size = "links", "tussenregel"
                    add_title(TitleItem(label, size=size, align=align))
            elif name == "bieb" and stack:
                stack.pop()
                open_blokken.pop()
                if align_stack:
                    align_stack.pop()
                    weergave_stack.pop()
                    schrift_stack.pop()
                    maat_stack.pop()
            elif name == "pdf-bijelkaar" and bijelkaar:
                bijelkaar -= 1
            continue

        if name in ("kop", "tussenregel"):
            if params.rstrip().endswith("/"):
                continue
            kop_stack.append((params, m.end()))
            continue

        if name == "witruimte":
            drain_pending()
            current.items.append(SpaceItem(_witruimte_points(params)))
            continue

        if name == "pdf-pagina" or name == "pagina":
            flush_current()
            continue

        if name == "pdf-bijelkaar":
            self_closing = params.rstrip().endswith("/")
            if self_closing:
                continue
            # Nieuw bijelkaar-blok = nieuwe bladgroep (na een vorige met muziek)
            if current.has_music:
                flush_current()
            # Bladkop(pen) vóór dit eerste bijelkaar alleen hier injecteren
            drain_pending()
            bijelkaar += 1
            ruimte = _parse_tussenruimte(params)
            if ruimte is not None:
                current.tussenruimte = ruimte
            continue

        if name == "muziek":
            if not stack:
                raise ValueError(
                    "shortcode muziek buiten een bieb-blok (geen id-context)"
                )
            add_music(
                stack[-1],
                _parse_uitlijning(params)
                or (align_stack[-1] if align_stack else None),
                _parse_weergave(params)
                or next((w for w in reversed(weergave_stack) if w), None),
                _parse_schrift(params)
                or next((w for w in reversed(schrift_stack) if w), None),
                _maat(params) if any(_maat(params)) else _erfmaat(),
            )
            continue

        if name != "bieb":
            continue

        id_m = _ID.search(params)
        uv_id = inwendig_id(id_m.group(1).strip()) if id_m else None
        onderdeel = _parse_onderdeel(params)
        self_closing = params.rstrip().endswith("/")

        if not self_closing and uv_id and onderdeel is None:
            stack.append(uv_id)
            open_blokken.append(m.group(0))
            align_stack.append(_parse_uitlijning(params))
            weergave_stack.append(_parse_weergave(params))
            schrift_stack.append(_parse_schrift(params))
            maat_stack.append(_maat(params))
            continue

        if not uv_id:
            if not stack:
                raise ValueError(
                    f"bieb zonder id en zonder ouder-blok: {m.group(0)!r}"
                )
            uv_id = stack[-1]

        if onderdeel is None:
            onderdeel = "muziek"
        if onderdeel == "muziek":
            add_music(
                uv_id,
                _parse_uitlijning(params)
                or (align_stack[-1] if align_stack and not id_m else None),
                _parse_weergave(params)
                or next((w for w in reversed(weergave_stack) if w), None),
                _parse_schrift(params)
                or next((w for w in reversed(schrift_stack) if w), None),
                _maat(params) if any(_maat(params)) else _erfmaat(),
            )
        elif onderdeel in _TEXT_ONDERDELEN:
            add_bieb_text(
                uv_id,
                onderdeel,
                veld_pad=_veld_pad(params) or "",
            )

    if open_blokken:
        tag = open_blokken[-1]
        regel = next((n for n, r in enumerate(bronregels, 1) if tag in r), None)
        plaats = f"regel {regel}: " if regel else ""
        goed = tag[: -len(">}}")].rstrip() + " />}}"
        raise ValueError(
            f"{plaats}{tag} wordt nergens afgesloten, dus het stuk zou "
            "ontbreken in de PDF.\n"
            f"Oplossing: zet een / voor het einde: {goed}"
        )

    gap_before(len(text))
    flush_current()
    return [f for f in finished if f.items]


def music_ids_from_markdown(text: str) -> list[str]:
    """Volgorde van uitvoeringsvorm-ids (compat voor tests/oude callers)."""
    ids: list[str] = []
    for flow in parse_page_flows(text):
        ids.extend(flow.music_ids)
    return ids


def catalogus_leaf_id(md_path: Path) -> str | None:
    """``zangstuk/variant/uv`` als ``md_path`` een catalogus-leaf-``index.md`` is."""
    try:
        rel = md_path.resolve().relative_to(CATALOGUS.resolve())
    except ValueError:
        return None
    if md_path.name != "index.md" or len(rel.parts) != 4:
        return None
    return "/".join(rel.parts[:3])


def _flow_has_prominent_title(flow: PageFlow) -> bool:
    return any(
        isinstance(item, TitleItem) and item.prominent for item in flow.items
    )


def ensure_catalogus_derived_titles(
    flows: list[PageFlow], md_path: Path
) -> list[PageFlow]:
    """Op catalogus-leaves: ontbrekende prominente titel → afgeleide leaf-titel.

    Koormap-slots (buiten ``content-source/catalogus``) blijven ongewijzigd:
    daar komen titels uit ``kop`` / ``#``. Zie
    ``docs/plans/catalogus-index-md-pdf.md`` §2.
    """
    leaf_id = catalogus_leaf_id(md_path)
    if not leaf_id:
        return flows

    from catalogus_root import derived_leaf_title

    leaf_dir = CATALOGUS.joinpath(*leaf_id.split("/"))
    title = derived_leaf_title(leaf_id, leaf_dir=leaf_dir)
    for flow in flows:
        if not flow.music_ids or _flow_has_prominent_title(flow):
            continue
        flow.items = [
            TitleItem(title, size="groot", align="midden"),
            *flow.items,
        ]
    return flows


def find_mvsa(uv_id: str) -> Path:
    return _bronnen.find_mvsa(CATALOGUS, uv_id)


def try_find_notation_source(uv_id: str) -> Path | None:
    """``.mvsa`` (bron) / ``.vsa`` / ``.mscz`` in de catalogusmap, of ``None``."""
    return _bronnen.try_find_notation_source(CATALOGUS, uv_id)


def find_notation_source(uv_id: str) -> Path:
    """Bron voor kale SVG: ``.mvsa``, anders ``.vsa``, anders ``.mscz``."""
    return _bronnen.find_notation_source(CATALOGUS, uv_id)


def leaf_has_tekstblad(uv_id: str) -> bool:
    return _bronnen.leaf_has_tekstblad(CATALOGUS, uv_id)


def find_tekstblad_pdf(uv_id: str) -> Path | None:
    return _bronnen.find_tekstblad_pdf(CATALOGUS, uv_id)


def find_tekstblad_md(uv_id: str) -> Path | None:
    return _bronnen.find_tekstblad_md(CATALOGUS, uv_id)


def _frontmatter_title(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    if not text.lstrip().startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    for line in parts[1].splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("title:"):
            return stripped.split(":", 1)[1].strip().strip("\"'")
    return None


def prose_notes_from_catalogus_md(text: str) -> list[str]:
    """Gewone alinea’s in de leaf-body (geen shortcodes, geen ``#``-titels)."""
    body = text
    if body.lstrip().startswith("---"):
        parts = body.split("---", 2)
        if len(parts) >= 3:
            body = parts[2]
    notes: list[str] = []
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith("{{") or line.startswith("#"):
            continue
        notes.append(line)
    return notes


def _leaf_dir(uv_id: str) -> Path:
    return _bronnen._leaf_dir(CATALOGUS, uv_id)


def _flow_sources(flows: list[PageFlow]) -> list[Path]:
    return [
        item.bron()
        for flow in flows
        for item in flow.items
        if isinstance(item, MusicItem)
    ]


def _muziek_deps(flows: list[PageFlow]) -> list[Path]:
    """Bronnen en plaatjes waarvan de muziek op het blad afhangt (versheid)."""
    deps: list[Path] = []
    for src in _flow_sources(flows):
        deps += [src, product_svg_path(src)]
        noten = inzet_bron(src)
        if noten and noten != src:
            deps.append(noten)
        teken = pdf_eigen.noten_bron(src)
        if teken and teken != src:
            deps.append(teken)
    return deps


def _knoppen_bronnen(flows: list[PageFlow]) -> list[Path]:
    """Bronnen die meedoen met de translit-knoppen (dus zonder ``schrift=``)."""
    return [
        item.bron()
        for flow in flows
        for item in flow.items
        if isinstance(item, MusicItem) and not item.schrift
    ]


def _vaste_schrift_svgs(flows: list[PageFlow]) -> list[Path]:
    """Translit-SVG's die een stuk met ``schrift=`` gebruikt."""
    from translit_svg_products import product_translit_svg, translit_modi_for_source

    out: list[Path] = []
    for flow in flows:
        for item in flow.items:
            if isinstance(item, MusicItem) and item.schrift:
                src = item.bron()
                if item.schrift in translit_modi_for_source(src):
                    out.append(product_translit_svg(src, item.schrift))
    return out


def _flow_muziek(flows: list[PageFlow]) -> list[tuple[Path, str | None]]:
    """(notatiebron, ``@sectie`` of None) per muziekstuk, documentvolgorde."""
    return [
        (item.bron(), _ref_sectie(item.uv_id))
        for flow in flows
        for item in flow.items
        if isinstance(item, MusicItem)
    ]


def _sectie_translit_svgs(flows: list[PageFlow]) -> list[tuple[Path, str, Path]]:
    """(bron, modus, SVG) voor elke translit-SVG van een ``@sectie`` op het blad."""
    from translit_svg_products import product_translit_svg, translit_modi_for_source

    out: list[tuple[Path, str, Path]] = []
    for src, sectie in _flow_muziek(flows):
        if not sectie:
            continue
        for modus in translit_modi_for_source(src):
            entry = (src, modus, product_translit_svg(src, modus, sectie))
            if entry not in out:
                out.append(entry)
    return out


def standen(item: MusicItem) -> tuple[str, tuple[str, ...]]:
    """(stand waarin het stuk opent, standen die het stuk heeft).

    Zelfde regel als het scherm (``bieb-score.html``, schermpartituur §2.1/§2.2):

    * ``vsa`` als de bron een ``.vsa`` is (ook ``schrift=`` en de VSA-weergave
      op verzoek) of een handmatig print-blad;
    * ``noten`` en ``vsanoten`` als de eigen renderer iets kan tekenen
      (``pdf_eigen.noten_bron``);
    * openen: ``weergave=`` (of de blad-``index.md``), anders ``vsa`` als dat
      kan, anders ``noten``.
    """
    if item.schrift:
        return pdf_eigen.VSA, (pdf_eigen.VSA,)
    bron = item.bron()
    heeft: list[str] = []
    if not _ref_sectie(item.uv_id) and (
        bron.suffix.lower() == ".vsa" or ".print." in bron.name.lower()
    ):
        heeft.append(pdf_eigen.VSA)
    if pdf_eigen.noten_bron(bron) is not None:
        heeft += [pdf_eigen.NOTEN, pdf_eigen.VSANOTEN]
    if not heeft:
        # Niets te tekenen en geen VSA: het bestaande plaatje (zoals het was).
        return pdf_eigen.VSA, (pdf_eigen.VSA,)
    gevraagd = weergave.stand(item.weergave or weergave.blad_weergave(_leaf_dir(item.uv_id)))
    if gevraagd not in heeft:
        gevraagd = heeft[0]
    return gevraagd, tuple(heeft)


def tekenstand(item: MusicItem, stand: str) -> str:
    """Stand waarin dit stuk op een blad in *stand* staat (``""`` = zoals het opent)."""
    open_, heeft = standen(item)
    return stand if stand in heeft else open_


def _heeft_eigen(flows: list[PageFlow]) -> bool:
    """Staat er op dit blad een stuk dat de eigen muziekrenderer kan tekenen?"""
    return any(
        isinstance(item, MusicItem)
        and pdf_eigen.NOTEN in standen(item)[1]
        for flow in flows
        for item in flow.items
    )


def blad_varianten(
    md_path: Path, flows: list[PageFlow]
) -> list[tuple[Path, list[PageFlow], str]]:
    """Alle blad-PDF's (zonder translit): (bestand, flows, stand); standaard eerst.

    Een stand krijgt een eigen PDF als er een stuk is dat die stand heeft en
    anders opent. Zelfde regel als ``layouts/partials/pagina-acties.html``.
    """
    items = [i for f in flows for i in f.items if isinstance(i, MusicItem)]
    uit = [(weergave.variant_pad(md_path), flows, pdf_eigen.STANDAARD)]
    for stand in pdf_eigen.STANDEN:
        if any(
            stand in heeft and open_ != stand
            for open_, heeft in (standen(i) for i in items)
        ):
            uit.append((weergave.variant_pad(md_path, stand), flows, stand))
    return uit


def _pagina_pdf_out_path(md_path: Path) -> Path:
    """Sibling PDF: ``index.md`` → ``index.md.pdf`` (zelfde conventie als tooling)."""
    return md_path.with_name(md_path.name + ".pdf")


def _apply_gebreken_watermark_if_needed(md_path: Path, pdf_path: Path) -> None:
    """Watermark op pagina-PDF als leaf (of bieb-doel) ``gebreken: true`` heeft."""
    from gebreken import (
        apply_pdf_gebreken_watermark,
        pdf_has_gebreken_stempel,
        resolve_gebreken_for_md,
    )

    if not pdf_path.is_file():
        return
    actief, toelichting = resolve_gebreken_for_md(md_path)
    if not actief:
        return
    if pdf_has_gebreken_stempel(pdf_path):
        return
    apply_pdf_gebreken_watermark(pdf_path, toelichting=toelichting)


def _pagina_translit_pdf_out_path(md_path: Path, modus: str) -> Path:
    """``index.md`` + ``latn`` → ``index.md.translit-latn.pdf``."""
    from translit_svg_products import pagina_translit_pdf_path

    return pagina_translit_pdf_path(md_path, modus)


@dataclass(frozen=True)
class PaginaPdfJob:
    """Wat ``pdf.cmd`` zou moeten bouwen (zonder te exporteren)."""

    md_path: Path
    out_path: Path
    deps: tuple[Path, ...]
    variants: tuple[Path, ...] = ()  # andere standen van hetzelfde blad


class OntbrekendeBronFout(ValueError):
    """Een blad noemt een ``bieb``-id waarvan de catalogusmap niet bestaat."""


_BIEB_ID_REGEL = re.compile(r"""\{\{<\s*(?:bieb|muziek)\s[^>}]*?id=["']([^"']+)["']""")


def ontbrekende_bieb_ids(text: str) -> list[tuple[int, str]]:
    """``(regelnummer, id)`` voor elke verwijzing naar een map die er niet is."""
    uit: list[tuple[int, str]] = []
    for nummer, regel in enumerate(text.splitlines(), 1):
        for m in _BIEB_ID_REGEL.finditer(regel):
            basis = m.group(1).split("@")[0].strip("/")
            if not CATALOGUS.joinpath(*basis.split("/")).is_dir():
                uit.append((nummer, m.group(1)))
    return uit


def _pagina_pdf_job(md_path: Path) -> PaginaPdfJob | None:
    md_path = md_path.resolve()
    out = _pagina_pdf_out_path(md_path)
    text = md_path.read_text(encoding="utf-8")

    if catalogus_needs_voorzien_pdf(md_path) is not None:
        return PaginaPdfJob(md_path, out, (md_path,))

    tekstblad_job = resolve_tekstblad_pagina_job(md_path)
    if tekstblad_job is not None:
        _leaf_id, tb_md = tekstblad_job
        return PaginaPdfJob(md_path, out, (md_path, tb_md))

    if not _markdown_has_pagina_music(text):
        return None
    flows = parse_page_flows(text)
    flows = ensure_catalogus_derived_titles(flows, md_path)
    if not flows:
        return None

    deps: list[Path] = [md_path]
    try:
        deps += _muziek_deps(flows)
        deps += [svg for _src, _modus, svg in _sectie_translit_svgs(flows)]
        deps += _vaste_schrift_svgs(flows)
        varianten = blad_varianten(md_path, flows)
    except FileNotFoundError:
        return None
    if _heeft_eigen(flows):
        deps += pdf_eigen.renderer_bestanden()
    variants = tuple(dest for dest, _blad, _stand in varianten if dest != out)
    return PaginaPdfJob(md_path, out, tuple(deps), variants)


def pagina_pdf_job(md_path: Path) -> PaginaPdfJob | None:
    """Zelfde selectie als ``build_one`` / batch-OVERGESLAGEN, zonder schrijven.

    ``None`` = geen pagina-PDF verwacht (geen ``bieb``/``muziek``, lege flow,
    of notatiebron ontbreekt zoals bij SKIP in de batch).
    ``ValueError`` = kapotte shortcodes (zelfde als ``parse_page_flows``);
    ``OntbrekendeBronFout`` = een ``bieb``-id zonder catalogusmap.
    """
    try:
        return _pagina_pdf_job(md_path)
    except FileNotFoundError:
        ontbreekt = ontbrekende_bieb_ids(md_path.read_text(encoding="utf-8"))
        if not ontbreekt:
            raise
        raise OntbrekendeBronFout(
            "; ".join(
                f'index.md regel {nummer}: bieb id="{uv_id}" wijst naar een map '
                "die niet bestaat in content-source/catalogus"
                for nummer, uv_id in ontbreekt
            )
        ) from None


def iter_bladermap_index_md() -> list[Path]:
    """``index.md`` onder koormappen + catalogus (geen ``_dirvolgorde``)."""
    out: list[Path] = []
    for base in (CONTENT / "koormappen", CONTENT / "catalogus"):
        if not base.is_dir():
            continue
        for md in sorted(base.rglob("index.md")):
            if "_dirvolgorde" in md.as_posix():
                continue
            out.append(md.resolve())
    return out


def _pdf_page_content_clip(page: object, *, pad: float = 6.0) -> object:
    """Inhoudsrechthoek van een PDF-pagina (zonder onderste witruimte)."""
    import pymupdf

    bbox: object | None = None
    for block in page.get_text("blocks"):
        if len(block) < 5:
            continue
        if isinstance(block[4], str) and not block[4].strip():
            continue
        rect = pymupdf.Rect(block[:4])
        bbox = rect if bbox is None else (bbox | rect)
    for drawing in page.get_drawings():
        rect = drawing.get("rect")
        if rect is None:
            continue
        r = pymupdf.Rect(rect)
        if r.is_empty or r.is_infinite:
            continue
        bbox = r if bbox is None else (bbox | r)
    if bbox is None:
        return page.rect
    clip = pymupdf.Rect(bbox)
    clip.x0 = max(0.0, clip.x0 - pad)
    clip.y0 = max(0.0, clip.y0 - pad)
    clip.x1 = min(page.rect.width, clip.x1 + pad)
    clip.y1 = min(page.rect.height, clip.y1 + pad)
    return clip


def export_tekstblad_md_pdf(md: Path, dest: Path) -> None:
    """Render ``.tekstblad.md`` naar PDF via ``markdown pdf`` (``::: vsa-notatie``)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "vsa.cli_md",
        "pdf",
        str(md),
        "-o",
        str(dest),
        "--content-root",
        str(CONTENT),
    ]
    detail(f"  tekstblad-body {md.name}")
    subprocess.check_call(cmd, cwd=str(ROOT))
    if not dest.is_file():
        raise RuntimeError(
            f"tekstblad-body-PDF ontbreekt na markdown pdf: {dest}"
        )


def compose_tekstblad_pagina_pdf(
    dest: Path,
    *,
    title: str,
    notes: list[str],
    tekstblad_md: Path,
) -> None:
    """A4: titel + toelichting + body uit ``.tekstblad.md`` (geen product-PDF)."""
    if not tekstblad_md.is_file():
        raise FileNotFoundError(f"tekstblad-md ontbreekt: {tekstblad_md}")
    with tempfile.TemporaryDirectory(prefix="pagina-tekstblad-") as tmp:
        body = Path(tmp) / "body.pdf"
        export_tekstblad_md_pdf(tekstblad_md, body)
        compose_tekstblad_pagina_pdf_from_body(
            dest, title=title, notes=notes, body_pdf=body
        )


def compose_tekstblad_pagina_pdf_from_body(
    dest: Path,
    *,
    title: str,
    notes: list[str],
    body_pdf: Path,
) -> None:
    """A4: H1-titel + Markdown-toelichting + getrimde body-PDF-inhoud.

    Titel = zelfde grootte als shortcode ``kop`` groot (pagina-H1).
    Toelichting uit de koormap/catalogus-Markdown: ``***…***`` → vet+cursief,
    ``**…**`` → vet, ``*…*`` → cursief (hele regel).
    """
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError(
            "pymupdf ontbreekt; installeer met: python -m pip install pymupdf"
        ) from exc

    if not body_pdf.is_file():
        raise FileNotFoundError(f"tekstblad-body-PDF ontbreekt: {body_pdf}")

    font_reg, font_bold = _title_font_files()
    src = pymupdf.open(body_pdf)
    try:
        doc = pymupdf.open()
        page = doc.new_page(width=_A4_W, height=_A4_H)
        y = _MARGIN
        content_w = _A4_W - 2 * _MARGIN

        # H1 / ``kop`` groot — zelfde pt als muziek-pagina-PDF’s.
        title_pt = _KOP_FONT_PT["groot"]
        title_h = max(36.0, title_pt * 1.85)
        title_rect = pymupdf.Rect(_MARGIN, y, _A4_W - _MARGIN, y + title_h)
        rc = page.insert_textbox(
            title_rect,
            title,
            fontsize=title_pt,
            fontname="koormap-h1",
            fontfile=str(font_bold),
            align=pymupdf.TEXT_ALIGN_CENTER,
        )
        if rc < 0:
            raise RuntimeError(f"pagina-titel past niet: {title!r}")
        y += title_h + 10.0

        for note_tekst in notes:
            plain, style = _md_inline_plain_and_style(note_tekst)
            if not plain:
                continue
            note_font, note_fname = _font_for_md_style(style)
            note_h = max(36.0, _PROSE_PT * 2.4)
            note_rect = pymupdf.Rect(_MARGIN, y, _A4_W - _MARGIN, y + note_h)
            rc = page.insert_textbox(
                note_rect,
                plain,
                fontsize=_PROSE_PT,
                fontname=note_fname,
                fontfile=str(note_font),
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
            if rc < 0:
                # Meer regels: hoger vak
                note_h = 72.0
                note_rect = pymupdf.Rect(_MARGIN, y, _A4_W - _MARGIN, y + note_h)
                rc = page.insert_textbox(
                    note_rect,
                    plain,
                    fontsize=_PROSE_PT,
                    fontname=note_fname,
                    fontfile=str(note_font),
                    align=pymupdf.TEXT_ALIGN_CENTER,
                )
                if rc < 0:
                    raise RuntimeError(f"toelichting past niet: {plain!r}")
            y += note_h + 8.0

        y += 4.0
        avail_h = _A4_H - _MARGIN - y
        if avail_h < 40.0:
            raise RuntimeError("geen ruimte meer voor tekstblad-inhoud op A4")

        # Eén blad: inhoud van alle bronpagina’s onder elkaar, getrimd.
        clips: list[tuple[object, object]] = []
        total_h = 0.0
        max_w = 0.0
        for i in range(len(src)):
            sp = src[i]
            clip = _pdf_page_content_clip(sp)
            clips.append((sp, clip))
            total_h += float(clip.height)
            max_w = max(max_w, float(clip.width))
        if total_h <= 0 or max_w <= 0:
            raise RuntimeError(f"lege tekstblad-body-PDF: {body_pdf}")

        gap = 6.0
        gaps = gap * max(0, len(clips) - 1)
        scale = min(content_w / max_w, (avail_h - gaps) / total_h, 1.0)
        scale = max(0.15, scale)

        for i, (sp, clip) in enumerate(clips):
            draw_w = float(clip.width) * scale
            draw_h = float(clip.height) * scale
            if y + draw_h > _A4_H - _MARGIN + 0.5:
                raise RuntimeError(
                    f"tekstblad-inhoud past niet op één A4 na trim "
                    f"(schaal={scale:.3f}, nodig={draw_h:.1f}pt)"
                )
            x0 = _MARGIN + max(0.0, (content_w - draw_w) / 2)
            dest_rect = pymupdf.Rect(x0, y, x0 + draw_w, y + draw_h)
            page.show_pdf_page(dest_rect, src, sp.number, clip=clip)
            y += draw_h
            if i < len(clips) - 1:
                y += gap

        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        doc.save(tmp, no_new_id=True)
        doc.close()
        atomic_replace(tmp, dest)
    finally:
        src.close()


def compose_voorzien_pdf(dest: Path, *, title: str) -> None:
    """A4-placeholder: afgeleide titel + korte «voorzien»-tekst (geen notatie)."""
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError(
            "pymupdf ontbreekt; installeer met: python -m pip install pymupdf"
        ) from exc

    font_reg, _font_bold = _title_font_files()
    doc = pymupdf.open()
    page = doc.new_page(width=_A4_W, height=_A4_H)
    y = _MARGIN
    title_h = max(28.0, 13.0 * 1.85)
    rect = pymupdf.Rect(_MARGIN, y, _A4_W - _MARGIN, y + title_h)
    page.insert_textbox(
        rect,
        title,
        fontsize=13.0,
        fontname="koormap-kop",
        fontfile=str(font_reg),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    y += title_h + 24.0
    body = (
        "Voorzien\n\n"
        "Er is nog geen partituur voor dit blad. "
        "Het catalogus-id is gereserveerd."
    )
    body_rect = pymupdf.Rect(_MARGIN, y, _A4_W - _MARGIN, _A4_H - _MARGIN)
    page.insert_textbox(
        body_rect,
        body,
        fontsize=12.0,
        fontname="koormap-voorzien",
        fontfile=str(font_reg),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    doc.save(tmp, no_new_id=True)
    doc.close()
    atomic_replace(tmp, dest)


def _catalogus_voorzien_title(md_path: Path, leaf_id: str) -> str:
    from catalogus_root import derived_leaf_title

    leaf_dir = CATALOGUS.joinpath(*leaf_id.split("/"))
    return derived_leaf_title(leaf_id, leaf_dir=leaf_dir)


def catalogus_needs_voorzien_pdf(md_path: Path) -> str | None:
    """Als deze catalogus-leaf een voorzien-placeholder mag: leaf-id, anders None.

    Geen notatie (``.vsa``/``.mvsa``/``.mscz``) en geen tekstblad-bron.
    """
    leaf_id = catalogus_leaf_id(md_path)
    if not leaf_id:
        return None
    if leaf_has_tekstblad(leaf_id) or find_tekstblad_md(leaf_id):
        return None
    if try_find_notation_source(leaf_id) is not None:
        return None
    return leaf_id


def catalogus_tekstblad_pagina_job(
    md_path: Path,
) -> tuple[str, Path] | None:
    """Leaf-id + ``*.tekstblad.md`` als deze catalogus-leaf een tekstblad-PDF krijgt."""
    leaf_id = catalogus_leaf_id(md_path)
    if not leaf_id:
        return None
    if try_find_notation_source(leaf_id) is not None:
        return None
    tb_md = find_tekstblad_md(leaf_id)
    if tb_md is None:
        return None
    return leaf_id, tb_md


def _tekstblad_only_from_bieb_flows(
    flows: list[PageFlow],
) -> tuple[str, Path] | None:
    """Eerste ``bieb``-id die alleen ``.tekstblad.md`` heeft (geen notatiebron).

    Gemengde bladen (notatie + tekstblad, of inline ``::: vsa``) → ``None``
    zodat het gewone SVG-compose-pad (of skip) geldt.
    """
    if any(
        isinstance(item, InlineVsaItem)
        for flow in flows
        for item in flow.items
    ):
        return None
    ordered: list[str] = []
    seen: set[str] = set()
    for flow in flows:
        for mid in flow.music_ids:
            if mid in seen:
                continue
            seen.add(mid)
            ordered.append(mid)
    if not ordered:
        return None
    first: tuple[str, Path] | None = None
    for mid in ordered:
        if try_find_notation_source(mid) is not None:
            return None
        tb_md = find_tekstblad_md(mid)
        if tb_md is None:
            return None
        if first is None:
            first = (mid, tb_md)
    return first


def resolve_tekstblad_pagina_job(
    md_path: Path,
) -> tuple[str, Path] | None:
    """Tekstblad-pagina-PDF: catalogus-leaf of koormap-slot via ``bieb``.

    Zo kan ``pdf.cmd`` ook naast
    ``koormappen/…/07d-dialoog-met-diaken/index.md`` een ``index.md.pdf``
    zetten (download/print vanaf de koormap).
    """
    cat = catalogus_tekstblad_pagina_job(md_path)
    if cat is not None:
        return cat
    try:
        text = md_path.read_text(encoding="utf-8")
    except OSError:
        return None
    if "bieb" not in text:
        return None
    try:
        flows = parse_page_flows(text)
    except ValueError:
        return None
    return _tekstblad_only_from_bieb_flows(flows)


def _catalogus_tekstblad_pagina_title(leaf_id: str) -> str:
    md = find_tekstblad_md(leaf_id)
    if md is not None:
        hint = _frontmatter_title(md)
        if hint:
            return hint
    from catalogus_root import derived_leaf_title

    return derived_leaf_title(
        leaf_id, leaf_dir=CATALOGUS.joinpath(*leaf_id.split("/"))
    )


def _tekstblad_pagina_title(md_path: Path, text: str, leaf_id: str) -> str:
    """Titel voor tekstblad-``index.md.pdf``: kop op de pagina, anders catalogus."""
    try:
        flows = parse_page_flows(text)
    except ValueError:
        flows = []
    for flow in flows:
        for item in flow.items:
            if isinstance(item, TitleItem) and item.prominent:
                return item.text
    fm = _frontmatter_title(md_path)
    if fm:
        return fm
    return _catalogus_tekstblad_pagina_title(leaf_id)


def _svg_page_index(path: Path) -> int:
    match = re.search(r"-(\d+)\.svg$", path.name, re.IGNORECASE)
    return int(match.group(1)) if match else 0


def _install_pdf(src: Path, dest: Path) -> None:
    """Zet een klaar PDF-bestand op de definitieve plek (Windows-lock-retry)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    if src.resolve() != tmp.resolve():
        shutil.copy2(src, tmp)
    atomic_replace(tmp, dest)


def _inzet_id(source: Path) -> str | None:
    """Zelfde id als ``data-inzet-id`` op het scherm (map t.o.v. content-source)."""
    try:
        return uiterlijk_pad(
            source.resolve().parent.relative_to(CONTENT.resolve()).as_posix()
        )
    except ValueError:
        return None


def _merk_inzetregel(
    page: object, stuk_id: str, regel: str, fontfile: Path, onder: float
) -> None:
    """Verborgen annotatie bij de inzetregel, voor ``static/js/inzet-pdf.js``.

    ``x``/``y`` = begin van de basislijn en ``b`` = breedte, in PDF-coördinaten
    (oorsprong linksonder). *onder* = onderkant van de regel in PyMuPDF-y.
    """
    import pymupdf

    boven = onder - _INZET_PT * 1.35
    breed = pymupdf.Font(fontfile=str(fontfile)).text_length(
        regel, fontsize=_INZET_PT
    )
    annot = page.add_rect_annot(
        pymupdf.Rect(_MARGIN, boven, _MARGIN + breed, onder)
    )
    plek = {
        "id": stuk_id,
        "x": round(_MARGIN, 2),
        "y": round(page.rect.height - (boven + _INZET_PT), 2),
        "b": round(breed, 2),
    }
    annot.set_info(content="bibinzet " + json.dumps(plek, sort_keys=True))
    annot.set_flags(pymupdf.PDF_ANNOT_IS_HIDDEN)
    annot.update()


def stitch_pdfs(sources: list[Path], dest: Path) -> None:
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError as exc:
        raise RuntimeError(
            "pypdf ontbreekt; installeer met: python -m pip install pypdf"
        ) from exc

    writer = PdfWriter()
    for src in sources:
        writer.append(PdfReader(str(src)))
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    with tmp.open("wb") as fh:
        writer.write(fh)
    atomic_replace(tmp, dest)


def _vsa_exe() -> str:
    sibling_vsa = (
        ROOT.parent / "VSA-tooling" / ".venv" / "Scripts" / "vsa.exe"
    )
    if sibling_vsa.is_file():
        return str(sibling_vsa)
    which = shutil.which("vsa")
    if which:
        return which
    raise RuntimeError(
        "vsa niet op PATH. Oplossing: scripts\\_ensure.cmd --vsa-tool "
        "(sibling ..\\VSA-tooling of pin)."
    )


def product_svg_path(source: Path, *, sectie: str | None = None) -> Path:
    """Canonieke sibling-SVG: ``lied.mvsa`` → ``lied.mvsa.svg`` (tall product).

    Met *sectie*: ``lied.mvsa@sectie.svg``.
    """
    source = Path(source)
    if sectie:
        from catalogus_sectie import product_svg_for_sectie

        return product_svg_for_sectie(source, sectie)
    return source.with_name(source.name + ".svg")


def notation_digest(source: Path) -> str:
    """Herkomst-hash van de notatiebron (zelfde als product-stempels)."""
    from product_meta import partituur_sha256, source_sha256

    if source.suffix.lower() == ".mscz":
        return partituur_sha256(source)
    return source_sha256(source)


def product_svg_stamp_ok(source: Path, svg: Path) -> bool:
    """True als sibling-SVG bestaat en ``vsa-source-sha256`` bij de bron past."""
    from product_meta import FIELD_SOURCE_SHA, read_svg_stamp, stamp_sha_from_dict

    if not svg.is_file():
        return False
    stamp = read_svg_stamp(svg)
    got = stamp.get(FIELD_SOURCE_SHA) or stamp_sha_from_dict(stamp)
    if got:
        return got == notation_digest(source)
    # Geen stempel in het bestand (bv. een door CI gemaakte MuseScore-SVG):
    # products-meta is leidend voor versheid. Zonder deze terugval zou de
    # PDF-stap MuseScore willen starten, en dat bestaat niet op de runner.
    return _svg_fresh_in_meta(source, svg)


def _svg_fresh_in_meta(source: Path, svg: Path) -> bool:
    """True als *svg* het hele-stuk-product ``svg`` is en meta het vers noemt."""
    try:
        if svg.resolve() != product_svg_path(source).resolve():
            return False
        from street_meta import meta_ok

        return meta_ok(source, required_keys={"svg"})
    except Exception:  # noqa: BLE001
        return False


def stamp_sibling_svg(source: Path, svg: Path) -> None:
    """Zet bibliotheek-herkomststempel op een zojuist geëxporteerde sibling-SVG."""
    from product_meta import (
        GENERATOR_MSCZ,
        GENERATOR_MVSA,
        GENERATOR_VSA_PDF,
        SOURCE_KIND_MVSA,
        SOURCE_KIND_PARTITUUR,
        SOURCE_KIND_VSA,
        stamp_svg,
        utc_now_iso,
    )

    suf = source.suffix.lower()
    if suf == ".mscz":
        kind, generator = SOURCE_KIND_PARTITUUR, GENERATOR_MSCZ
    elif suf == ".vsa":
        kind, generator = SOURCE_KIND_VSA, GENERATOR_VSA_PDF
    else:
        kind, generator = SOURCE_KIND_MVSA, GENERATOR_MVSA
    stamp_svg(
        svg,
        source_hash=notation_digest(source),
        source_kind=kind,
        generated_at=utc_now_iso(),
        generator=generator,
    )


def refresh_svg_products_meta(source: Path, svg_paths: list[Path]) -> None:
    """Werk products-meta bij na SVG-export/stempel (voorkomt meta_stale-lus)."""
    if not svg_paths:
        return
    from street_meta import assign_svg_keys, write_products_meta

    products: dict[str, Path] = {}
    assign_svg_keys(products, list(svg_paths))
    if not products:
        return
    drop_keys = {"pdf"}
    if source.suffix.lower() == ".mscz":
        drop_keys.add("mscz")
    write_products_meta(source, products, merge=True, drop_keys=drop_keys)


def legacy_bladreeks_svgs(source: Path) -> list[Path]:
    """Oude A4-bladreeks ``{bronnaam}-N.svg`` naast de bron (tot products regen)."""
    source = Path(source)
    return sorted(
        source.parent.glob(f"{source.name}-*.svg"),
        key=_svg_page_index,
    )


def export_blad_svgs(
    source: Path,
    dest: Path,
    *,
    compact: bool = False,
    section: str | None = None,
    regelbreedte: float | None = None,
) -> list[Path]:
    """Lokaal tall-SVG exporteren via street-CLI (ontbrekend of verouderd product).

    ``mvsa``/``mscz`` ``svg`` schrijft één compacte tall-SVG. ``compact`` is
    optioneel (tooling-default is al compact); blijft voor CLI-compatibiliteit.
    *section*: alleen ``mvsa`` — ``--section`` naar ``dest`` (``.mvsa@id.svg``).
    """
    if source.suffix.lower() in (".mvsa", ".mscz"):
        raise RuntimeError(
            f"Geen SVG-export voor {source.name} in de pdf-bouw: partituren tekent "
            "de eigen muziekrenderer, en MuseScore-plaatjes maken we niet meer. "
            "Een handmatig print-blad (.print.mscz.svg) exporteer je zelf in MuseScore."
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Oude bestanden pas kwijt als de export slaagt (zonder MuseScore mislukt hij;
    # dan mag het bestaande product niet verdwenen zijn).
    oud: dict[Path, bytes] = {}
    for stale in [dest, *dest.parent.glob(f"{dest.stem}-*.svg")]:
        if stale.is_file():
            oud[stale] = stale.read_bytes()
            stale.unlink()

    suffix = source.suffix.lower()
    if suffix == ".vsa":
        if section:
            raise RuntimeError(
                f"SVG-export: --section alleen voor .mvsa, niet {source.name}"
            )
        cmd = [_vsa_exe(), "svg", str(source), "-o", str(dest)]
        if regelbreedte:
            cmd += ["--max-line-width", f"{regelbreedte:g}"]
        label = "SVG (vsa, lokaal)"
    else:
        raise RuntimeError(f"SVG-export: onverwacht brontype {source.name}")

    detail(f"  {label} {source.name}")
    try:
        subprocess.check_call(cmd, cwd=str(ROOT))
        if dest.is_file():
            return [dest]
        pages = sorted(
            dest.parent.glob(f"{dest.stem}-*.svg"),
            key=_svg_page_index,
        )
        if pages:
            return pages
        raise RuntimeError(f"SVG ontbreekt na export: {dest}")
    except BaseException:
        for pad, inhoud in oud.items():
            if not pad.exists():
                pad.write_bytes(inhoud)
        raise


def blok_als_vsa(body: str) -> str:
    """Inhoud van een ``::: vsa``-blok als ``.vsa``-bestand.

    De regels ``do: …``, ``tempo: …`` enz. bovenaan het blok worden YAML-kop;
    anders zouden ze als gezongen tekst meedoen.
    """
    from vsa.block_parser import DEFAULT_METADATA

    regels = body.strip().split("\n")
    kop: list[str] = []
    while regels:
        sleutel, scheiding, waarde = regels[0].lstrip("# ").partition(":")
        if not regels[0].strip():
            regels.pop(0)
        elif scheiding and sleutel.strip() in DEFAULT_METADATA:
            kop.append(f"{sleutel.strip()}: {json.dumps(waarde.strip())}")
            regels.pop(0)
        else:
            break
    tekst = "\n".join(regels) + "\n"
    if not kop:
        return tekst
    return "---\n" + "\n".join(kop) + "\n---\n\n" + tekst


def export_inline_vsa_svg(
    body: str, dest: Path, breedte: float | None = None
) -> list[Path]:
    """Schrijf tijdelijke ``.vsa`` uit een fence-body en exporteer kale SVG."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    vsa_path = dest.with_suffix(".vsa")
    vsa_path.write_text(blok_als_vsa(body), encoding="utf-8")
    detail(f"  SVG (inline ::: vsa) → {dest.name}")
    return export_blad_svgs(vsa_path, dest, compact=False, regelbreedte=breedte)


def _export_product_svg_for_pdf(
    source: Path,
    dest: Path,
    *,
    compact: bool = False,
    section: str | None = None,
) -> list[Path]:
    """Exporteer sibling-SVG, zet herkomststempel, vernieuw products-meta."""
    paths = export_blad_svgs(
        source, dest, compact=compact, section=section
    )
    for path in paths:
        stamp_sibling_svg(source, path)
    refresh_svg_products_meta(source, paths)
    _gebreken_stempel_na_export(source)
    return paths


def _gebreken_stempel_na_export(source: Path) -> None:
    """Gebreken-stempel meteen na een SVG-export, vóór de PDF.

    Stempelt de nabewerking pas daarna, dan is de SVG nieuwer dan de PDF en
    meldt de volgende controle die PDF weer als verouderd.
    """
    from gebreken import sync_leaf_svg_stempels

    sync_leaf_svg_stempels(source.parent)


def resolve_svgs_for_pdf(
    source: Path,
    work: Path | None = None,
    *,
    uv_id: str = "",
    compact: bool = False,
    translit_modus: str | None = None,
) -> list[Path]:
    """Kies SVG voor compose: verse product → legacy bladreeks → lokaal exporteren.

    Met ``translit_modus`` (``latn``/``cyrl``/``beide``): translit-sibling als
    die modus bij de bron hoort (``beide`` = per bron: hybride →
    ``.translit.svg`` / both; puur Kerkslavisch → latn; puur Nederlands → cyrl); anders de
    kale bron-SVG. Ontbrekende of verouderde translit-SVG wordt lokaal
    geëxporteerd (``vsa``/``mvsa svg --translit`` / ``--translit-modus``).

    *work* / *uv_id* blijven voor aanroepers; export schrijft de canonieke
    sibling naast *source* (niet naar een temp-map).
    """
    if translit_modus:
        from translit_svg_products import (
            MODUS_BEIDE,
            beide_modus_for_source,
            export_one_translit_svg,
            product_translit_svg,
            translit_modi_for_source,
        )

        pick = (translit_modus or "").casefold()
        if pick == MODUS_BEIDE:
            pick = beide_modus_for_source(source) or ""
            if not pick:
                return resolve_svgs_for_pdf(
                    source, work, uv_id=uv_id, compact=compact, translit_modus=None
                )
        modi = translit_modi_for_source(source)
        if pick not in modi:
            return resolve_svgs_for_pdf(
                source, work, uv_id=uv_id, compact=compact, translit_modus=None
            )
        sectie = _ref_sectie(uv_id) if uv_id else None
        tpath = product_translit_svg(source, pick, sectie)
        translit_modus = pick
        if tpath.is_file() and product_svg_stamp_ok(source, tpath):
            from input_paths import rel_for_log

            detail(
                f"  SVG translit-{translit_modus} "
                f"{rel_for_log(tpath, repo_root=ROOT)}"
            )
            return [tpath]
        reason = "verouderd" if tpath.is_file() else "ontbreekt"
        flag = (
            "--translit"
            if (translit_modus or "").casefold() == "both"
            else f"--translit-modus {translit_modus}"
        )
        detail(
            f"  translit-SVG {reason} ({tpath.name}); exporteren ({flag})…"
        )
        export_one_translit_svg(source, translit_modus, sectie)
        if not tpath.is_file():
            raise RuntimeError(f"translit-SVG ontbreekt na export: {tpath}")
        stamp_sibling_svg(source, tpath)
        if sectie:
            # Sectie-producten staan niet in products-meta.
            from translit_svg_products import restore_whole_piece_svg_meta

            restore_whole_piece_svg_meta(source)
        else:
            refresh_svg_products_meta(source, [tpath])
        _gebreken_stempel_na_export(source)
        return [tpath]

    sectie = _ref_sectie(uv_id) if uv_id else None
    product = product_svg_path(source, sectie=sectie)
    if product.is_file() and product_svg_stamp_ok(source, product):
        from input_paths import rel_for_log

        detail(f"  SVG product {rel_for_log(product, repo_root=ROOT)}")
        return [product]

    if product.is_file() and source.suffix.lower() in (".mvsa", ".mscz"):
        # Handmatig print-blad: het bestaande plaatje blijft staan; we maken er
        # geen nieuwe van (geen MuseScore in de bouw), we waarschuwen alleen.
        note(
            f"{product.name}: plaatje hoort niet meer bij de bron (stempel wijkt af). "
            "Exporteer het handmatig opnieuw in MuseScore als de bron veranderd is."
        )
        return [product]

    if product.is_file():
        detail(
            f"  SVG-product verouderd ({product.name}); "
            "lokaal opnieuw exporteren…"
        )
        return _export_product_svg_for_pdf(
            source, product, compact=compact, section=sectie
        )

    if not sectie:
        legacy = legacy_bladreeks_svgs(source)
        if legacy:
            detail(
                f"  SVG legacy-bladreeks ({len(legacy)}×) naast {source.name}"
            )
            return legacy

    detail(
        f"  SVG-product ontbreekt ({product.name}); "
        "lokaal exporteren naar sibling (MuseScore)…"
    )
    return _export_product_svg_for_pdf(
        source, product, compact=compact, section=sectie
    )


def export_compact_svg(mvsa: Path, dest: Path) -> None:
    """Compat: schrijf compacte SVG (of bladreeks) voor ``dest``."""
    export_blad_svgs(mvsa, dest, compact=True)


# Wat de bouw per stuk heeft gekozen; ``--proef`` (pdf_proef.py) leest dit.
METINGEN: list[dict] = []


def _compose_flow_svg(
    flow: PageFlow,
    dest: Path,
    *,
    work: Path,
    translit_modus: str | None = None,
    stand: str = pdf_eigen.STANDAARD,
    insteek: bool = False,
) -> None:
    """Zet titel(s) + kale muziek-SVG's op A4.

    SVG bij voorkeur uit catalogus-product (tall); anders legacy bladreeks
    of lokale street-CLI-export. Met ``translit_modus``: translit-SVG’s
    (§5a). Zonder ``pdf-bijelkaar``: snijden op systeembrenzen
    (``StaffLines`` of ``vsa-line``) zodat rest-ruimte na titel/proza
    gevuld wordt.
    """
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError(
            "pymupdf ontbreekt; installeer met: python -m pip install pymupdf"
        ) from exc

    svg_series: dict[str, list[Path]] = {}
    # Stukken van de eigen muziekrenderer: key → (bron, sectie, modus, stand)
    eigen: dict[str, tuple[Path, str | None, str | None, str]] = {}
    inzetten: dict[str, str] = {}  # stuk-key → regel "Inzet ..."
    # Documentvolgorde (inclusief herhaalde ids) voor schaal/hoogte-som.
    music_keys: list[str] = []
    for item in flow.items:
        if isinstance(item, MusicItem):
            key = item.key
            music_keys.append(key)
            if key in svg_series:
                continue
            source = item.bron()
            from input_paths import rel_for_log

            detail(f"  bron {rel_for_log(source, repo_root=ROOT)}")
            teken = tekenstand(item, stand)
            if teken in (pdf_eigen.NOTEN, pdf_eigen.VSANOTEN):
                sectie = _ref_sectie(item.uv_id)
                noten = pdf_eigen.noten_bron(source)
                proef = noten and pdf_eigen.plaatje(
                    noten, sectie, teken, translit_modus, pdf_eigen.BREEDTE, info
                )
                if proef:
                    eigen[key] = (noten, sectie, translit_modus, teken)
                    svg_series[key] = [proef]
                    continue
            # Inzetregel alleen boven VSA-notatie (§2.5), niet boven een partituur
            # van de eigen renderer.
            regel = (
                inzet_regel(source)
                if met_inzetregel() and not _ref_sectie(item.uv_id)
                else None
            )
            if regel:
                inzetten[key] = regel
            svg_series[key] = resolve_svgs_for_pdf(
                source,
                work,
                uv_id=item.uv_id,
                compact=item.compact,
                translit_modus=item.schrift or translit_modus,
            )
        elif isinstance(item, InlineVsaItem):
            music_keys.append(item.key)
            if item.key in svg_series:
                continue
            inline_svg = work / f"{item.key}.svg"
            svg_series[item.key] = export_inline_vsa_svg(
                item.body, inline_svg, item.breedte
            )

    # Per blad-SVG een PDF-pagina (afmetingen + systeemsnee)
    svg_pdfs: dict[str, list[object]] = {}
    sizes: dict[str, list[tuple[float, float]]] = {}
    cuts_map: dict[str, list[list[float]]] = {}
    systemen_van: dict[str, int] = {}
    kop_pt = _INSTEEK_KOP_FONT_PT if insteek else _KOP_FONT_PT
    letter_pt: dict[str, float] = {}  # stuk in VSA-notatie → letter bij schaal 1
    # tussenruimte=: per SVG de stroken die blijven (None = niets inkorten)
    stroken_map: dict[str, list[list[tuple[float, float]] | None]] = {}
    weg_map: dict[str, list[float]] = {}

    def _open(key: str, paths: list[Path]) -> None:
        for src in svg_pdfs.get(key, []):
            src.close()
        docs: list[object] = []
        dims: list[tuple[float, float]] = []
        cuts_list: list[list[float]] = []
        stroken_lijst: list[list[tuple[float, float]] | None] = []
        weg_lijst: list[float] = []
        systemen_van[key] = 0
        for svg_path in paths:
            systemen_van[key] += len(
                _score_systems(svg_path.read_text(encoding="utf-8"))
            )
            src = open_svg_as_pdf(svg_path)
            sw, sh = src[0].rect.width, src[0].rect.height
            if sw <= 0 or sh <= 0:
                src.close()
                raise RuntimeError(f"ongeldige SVG-afmeting: {svg_path}")
            docs.append(src)
            dims.append((sw, sh))
            if insteek:
                letter = _vsa_letter_pt(svg_path.read_text(encoding="utf-8"), sw)
                if letter:
                    letter_pt[key] = letter
            cuts_list.append(system_cut_points_pdf(svg_path, sh))
            posities = (
                vsa_regel_posities_pdf(svg_path, sh)
                if flow.tussenruimte < 1.0 and flow.any_compact
                else None
            )
            if posities:
                stroken, weg = inkort_stroken(posities, sh, flow.tussenruimte)
                stroken_lijst.append(stroken)
                weg_lijst.append(weg)
            else:
                stroken_lijst.append(None)
                weg_lijst.append(0.0)
        svg_pdfs[key] = docs
        sizes[key] = dims
        cuts_map[key] = cuts_list
        stroken_map[key] = stroken_lijst
        weg_map[key] = weg_lijst
        n_cuts = sum(len(c) for c in cuts_list)
        detail(
            f"  systeemsnee {key}: {n_cuts} snijpunt(en) "
            f"over {len(paths)} SVG('s)"
        )

    for key, paths in svg_series.items():
        _open(key, paths)

    try:
        content_w = _A4_W - 2 * _MARGIN
        avail = _A4_H - 2 * _MARGIN
        gap = 4.0  # strak, vergelijkbaar met scan-koormap

        # Lange kop- en tekstregels breken af; tel die extra hoogte mee.
        font_reg, font_bold = _title_font_files()
        text_h = sum(
            max(
                36.0,
                len(_breek_af(i.text, font_reg, _PROSE_PT, content_w))
                * _PROSE_PT * 1.35 + 6.0,
            )
            for i in flow.items
            if isinstance(i, TextItem)
        )
        space_pts = sum(
            i.points for i in flow.items if isinstance(i, SpaceItem)
        )
        title_h = sum(
            kop_pt.get(i.size, 15.0) * 1.85 + 4.0
            + kop_pt.get(i.size, 15.0) * 1.35 * (
                len(_breek_af(
                    i.text,
                    font_reg if i.size == "groot" else font_bold,
                    kop_pt.get(i.size, 15.0),
                    content_w,
                )) - 1
            )
            for i in flow.items
            if isinstance(i, TitleItem)
        )
        if insteek:
            # Precies zoals er getekend wordt: een ruime schatting zou de
            # muziek onnodig klein maken.
            title_h = sum(
                len(_breek_af(
                    i.text,
                    font_reg if i.size == "groot" else font_bold,
                    kop_pt.get(i.size, 15.0),
                    content_w,
                )) * kop_pt.get(i.size, 15.0) * 1.35
                + (6.0 if i.size == "groot" else 3.0)
                + (_INSTEEK_BOVEN_KOP if n and i.size != "groot" else 0.0)
                for n, i in enumerate(flow.items)
                if isinstance(i, TitleItem)
            ) + 4.0
        n_items = len(flow.items)
        n_gaps = max(0, n_items - 1)
        # Extra gaps tussen bladreeks-pagina's van hetzelfde stuk
        n_page_gaps = sum(max(0, len(sizes[mid]) - 1) for mid in music_keys)
        # Schaal: binnen pdf-bijelkaar (--compact) streven naar één A4
        # (min breedte/hoogte). Zonder bijelkaar: leesbare breedte-schaal;
        # tall-SVG mag over meerdere A4 (snede op systeembrenzen).
        fixed = (
            title_h
            + text_h
            + (n_gaps + n_page_gaps) * gap
            + space_pts
            + sum(_INZET_H for key in music_keys if key in inzetten)
        )

        # regelbreedte= / systemen= per stuk (alleen eigen renderer).
        maten: dict[str, tuple[float | None, int | None]] = {}
        for i in flow.items:
            if isinstance(i, MusicItem) and (i.breedte or i.systemen):
                nieuw = (i.breedte, i.systemen)
                if maten.setdefault(i.key, nieuw) != nieuw:
                    raise ValueError(
                        f"{i.uv_id} staat meer dan eens op deze pagina met een "
                        "andere regelbreedte/systemen. Oplossing: geef beide "
                        "dezelfde waarde, of laat de optie weg."
                    )
        # In de MuseScore-weergave bepaalt MuseScore de regels: daar geldt
        # regelbreedte/systemen niet.
        maten = {k: v for k, v in maten.items() if k in eigen}

        def _schalen(
            breedte: float, vast: dict[str, float] | None = None
        ) -> tuple[dict[str, float], float]:
            """Schaal per stuk; plus de schaal van de eigen letters (voor de keuze).

            MuseScore- en VSA-plaatjes delen één schaal (breedste vult het blad);
            een stuk van de eigen renderer vult de breedte met zijn eigen plaatje,
            zodat de letters overal even groot zijn.
            """
            andere = [
                w for k in music_keys if k not in eigen for w, _ in sizes[k]
            ]
            s_w = content_w / max(andere) if andere else 1.0
            natuurlijk: dict[str, float] = {}
            for k in music_keys:
                if k in eigen:
                    eigen_b = (vast or {}).get(k, breedte)
                    breed = max([eigen_b + pdf_eigen.RAND, *(w for w, _ in sizes[k])])
                    natuurlijk[k] = content_w / breed
                else:
                    natuurlijk[k] = s_w if flow.any_compact else min(s_w, 1.0)
                    if k in letter_pt:
                        # Vaste lettergrootte; alleen een te breed stuk krimpt.
                        natuurlijk[k] = min(
                            _INSTEEK_TEKST_PT / letter_pt[k],
                            content_w / max(w for w, _ in sizes[k]),
                        )
            krimp = 1.0
            if flow.any_compact:
                hoogte = sum(
                    natuurlijk[k] * (h - w)
                    for k in music_keys
                    for (_, h), w in zip(sizes[k], weg_map[k])
                )
                if hoogte > 1e-6:
                    krimp = min(1.0, (avail - fixed) / hoogte)
            schaal = {k: max(0.12, v * krimp) for k, v in natuurlijk.items()}
            vrij = [k for k in eigen if k not in (vast or {})]
            letters = min((schaal[k] for k in vrij), default=0.0)
            return schaal, letters

        vast: dict[str, float] = {
            k: b for k, (b, _) in maten.items() if b
        }

        def _zet_breedte(breedte: float) -> None:
            for k, (source, sectie, modus, tekenstand) in eigen.items():
                pad = pdf_eigen.plaatje(
                    source, sectie, tekenstand, modus, vast.get(k, breedte), info
                )
                if pad:
                    _open(k, [pad])

        def _aantal(k: str, breedte: float) -> int:
            source, sectie, modus, tekenstand = eigen[k]
            pad = pdf_eigen.plaatje(source, sectie, tekenstand, modus, breedte, info)
            if not pad:
                return 0
            return len(_score_systems(pad.read_text(encoding="utf-8")))

        # systemen=N: smalste regelbreedte die precies N systemen geeft
        # (smal = grote letters). Het aantal systemen daalt met de breedte.
        for k, (_, n) in maten.items():
            if not n:
                continue
            kandidaten = [
                float(w)
                for w in range(
                    int(pdf_eigen.BREEDTE_ZOEK_MIN),
                    int(pdf_eigen.BREEDTE_ZOEK_MAX) + 1,
                    int(pdf_eigen.BREEDTE_ZOEK_STAP),
                )
            ]
            lo, hi = 0, len(kandidaten) - 1
            if _aantal(k, kandidaten[hi]) > n:
                raise ValueError(
                    f"{k} krijgt ook bij regelbreedte {kandidaten[hi]:.0f} nog "
                    f"meer dan {n} systemen. Oplossing: kies een groter aantal "
                    "systemen."
                )
            while lo < hi:
                mid = (lo + hi) // 2
                if _aantal(k, kandidaten[mid]) <= n:
                    hi = mid
                else:
                    lo = mid + 1
            if _aantal(k, kandidaten[lo]) != n:
                raise ValueError(
                    f"{k} kan niet op precies {n} systemen: bij regelbreedte "
                    f"{kandidaten[lo]:.0f} zijn het er {_aantal(k, kandidaten[lo])}. "
                    "Oplossing: kies een ander aantal systemen, of een vaste "
                    "regelbreedte."
                )
            vast[k] = kandidaten[lo]
            info(f"  systemen={n} voor {k}: regelbreedte {kandidaten[lo]:.0f}")

        breedte = pdf_eigen.BREEDTE
        _zet_breedte(breedte)
        schaal_van, letters = _schalen(breedte, vast)
        if flow.any_compact and eigen and len(vast) < len(eigen):
            for proef in pdf_eigen.BREEDTES_BIJELKAAR:
                _zet_breedte(proef)
                _, groot = _schalen(proef, vast)
                # Even grote letters (de hoogte beslist): dan de breedste regel,
                # zodat het blad ook in de breedte gevuld is.
                if groot > letters + 1e-4 or (
                    groot > letters - 1e-4 and proef > breedte
                ):
                    breedte, letters = proef, max(groot, letters)
            _zet_breedte(breedte)
            schaal_van, letters = _schalen(breedte, vast)
        for k, v in schaal_van.items():
            detail(
                f"  compose-schaal {k}: {v:.3f}"
                f"{f' (eigen renderer, regelbreedte {vast.get(k, breedte):.0f})' if k in eigen else ''}"
                f"{', bijelkaar' if flow.any_compact else ''}"
            )

        namen = {
            i.key: i.uv_id + (f" ({i.schrift})" if getattr(i, "schrift", None) else "")
            for i in flow.items
            if isinstance(i, MusicItem)
        }
        for k in dict.fromkeys(music_keys):
            METINGEN.append(
                {
                    "dest": dest,
                    "stuk": namen.get(k, k),
                    "systemen": systemen_van.get(k, 0),
                    "breedte": vast.get(k, breedte) if k in eigen else None,
                    "schaal": schaal_van[k],
                    "compact": flow.any_compact,
                }
            )

        doc = pymupdf.open()
        page = doc.new_page(width=_A4_W, height=_A4_H)
        y = _MARGIN

        def new_page() -> None:
            nonlocal page, y
            page = doc.new_page(width=_A4_W, height=_A4_H)
            y = _MARGIN

        font_reg, font_bold = _title_font_files()

        def _draw_lines(
            text: str,
            *,
            fontsize: float,
            fontfile: Path,
            fontname: str,
            align: str,
            pad: float,
            bold: bool = False,
            koppelteken: bool = False,
        ) -> None:
            """Regel-voor-regel ``insert_text`` — geen soft-hyphens van textbox.

            *koppelteken*: laat ``-`` staan (alleen met een font dat dat kan).
            """
            nonlocal y
            # PyMuPDF ``insert_text`` + TrueType mag ASCII-``-`` omzetten naar
            # soft hyphen (U+00AD → raar teken). En-dash (U+2013) blijft intact
            # en oogt als een normaal streepje in BY–SA / bibliotheek-id.
            text = (
                text.replace("\xad", "")
                .replace("\u00ad", "")
                .replace("\u2011", "\u2013")
            )
            if not koppelteken:
                text = text.replace("-", "\u2013")
            lines = _breek_af(text, fontfile, fontsize, content_w)
            line_h = fontsize * 1.35
            need = line_h * len(lines) + pad
            if y + need > _A4_H - _MARGIN and y > _MARGIN + 1:
                new_page()
            font = pymupdf.Font(fontfile=str(fontfile))
            for line in lines:
                if y + line_h > _A4_H - _MARGIN and y > _MARGIN + 1:
                    new_page()
                tw = font.text_length(line, fontsize=fontsize)
                if align == "rechts":
                    x = _A4_W - _MARGIN - tw
                elif align == "midden":
                    x = max(_MARGIN, (_A4_W - tw) / 2)
                else:
                    x = _MARGIN
                # Baseline iets onder de top van de regel
                page.insert_text(
                    (x, y + fontsize),
                    line,
                    fontsize=fontsize,
                    fontname=fontname,
                    fontfile=str(fontfile),
                )
                y += line_h
            y += pad

        def _place_music_strip(
            src: object,
            sw: float,
            sh: float,
            cuts: list[float],
            *,
            use_cuts: bool,
            scale: float,
            align: str = "links",
            stroken: list[tuple[float, float]] | None = None,
        ) -> None:
            """Plaats één SVG-strip; bij ``use_cuts`` pack op systeembrenzen."""
            nonlocal y
            draw_w = sw * scale
            spare = max(0.0, content_w - draw_w)
            x_off = 0.0 if align == "links" else spare if align == "rechts" else spare / 2
            if stroken and not use_cuts:
                draw_h = sum(b - a for a, b in stroken) * scale
                if y + draw_h > _A4_H - _MARGIN and y > _MARGIN + 1:
                    new_page()
                x0 = _MARGIN + x_off
                for a, b in stroken:
                    hoogte_strook = (b - a) * scale
                    if hoogte_strook <= 1e-6:
                        continue
                    page.show_pdf_page(
                        pymupdf.Rect(x0, y, x0 + draw_w, y + hoogte_strook),
                        src,
                        0,
                        clip=pymupdf.Rect(0, a, sw, b),
                    )
                    y += hoogte_strook
                return
            if not use_cuts or len(cuts) <= 1:
                draw_h = sh * scale
                if y + draw_h > _A4_H - _MARGIN and y > _MARGIN + 1:
                    new_page()
                x0 = _MARGIN + x_off
                dest_rect = pymupdf.Rect(x0, y, x0 + draw_w, y + draw_h)
                page.show_pdf_page(dest_rect, src, 0)
                y += draw_h
                return

            src_y = 0.0
            cut_i = 0
            while src_y < sh - 1e-3 and cut_i < len(cuts):
                page_avail = _A4_H - _MARGIN - y
                if page_avail < 36.0 and y > _MARGIN + 1:
                    new_page()
                    page_avail = _A4_H - _MARGIN - y
                max_src = src_y + page_avail / scale
                chosen: float | None = None
                j = cut_i
                while j < len(cuts) and cuts[j] <= max_src + 1e-3:
                    chosen = cuts[j]
                    j += 1
                if chosen is None:
                    if y > _MARGIN + 1:
                        new_page()
                        continue
                    chosen = cuts[cut_i]
                    info(
                        "  WAARSCHUWING: systeem hoger dan rest-A4; "
                        "alsnog één systeem geplaatst"
                    )
                band_h = (chosen - src_y) * scale
                if band_h > 1e-6:
                    clip = pymupdf.Rect(0, src_y, sw, chosen)
                    x0 = _MARGIN + x_off
                    dest_rect = pymupdf.Rect(
                        x0, y, x0 + draw_w, y + band_h
                    )
                    page.show_pdf_page(dest_rect, src, 0, clip=clip)
                    y += band_h
                while cut_i < len(cuts) and cuts[cut_i] <= chosen + 1e-6:
                    cut_i += 1
                src_y = chosen
                if src_y < sh - 1e-3 and cut_i < len(cuts):
                    if (_A4_H - _MARGIN - y) < 36.0:
                        new_page()

        def _hoogte_tot_en_met_muziek(vanaf: int) -> float:
            """Hoogte van de kop(pen) vanaf *vanaf* plus het stuk eronder."""
            totaal = 0.0
            for it in flow.items[vanaf:]:
                if isinstance(it, TitleItem):
                    pt = kop_pt.get(it.size, 15.0)
                    regels = _breek_af(it.text, font_bold, pt, content_w)
                    totaal += _INSTEEK_BOVEN_KOP + pt * 1.35 * len(regels) + 3.0 + gap
                    continue
                if isinstance(it, (MusicItem, InlineVsaItem)):
                    totaal += sum(h for _, h in sizes[it.key]) * schaal_van[it.key]
                    totaal += _INZET_H if it.key in inzetten else 0.0
                break
            return totaal

        for idx, item in enumerate(flow.items):
            if insteek and isinstance(item, TitleItem) and y > _MARGIN + 1:
                nodig = _hoogte_tot_en_met_muziek(idx)
                if y + nodig > _A4_H - _MARGIN and nodig <= avail:
                    new_page()
            if isinstance(item, TitleItem):
                fontsize = kop_pt.get(item.size, 15.0)
                if insteek and item.size != "groot" and y > _MARGIN + 1:
                    y += _INSTEEK_BOVEN_KOP
                pad = 6.0 if item.size == "groot" else 3.0
                fontfile = font_bold if item.size != "groot" else font_reg
                fontname = (
                    "koormap-tussenkop"
                    if item.size != "groot"
                    else "koormap-kop"
                )
                if item.size == "tussenregel":
                    fontfile = _emphasis_font_files()[3]  # vet en schuin
                    fontname = "koormap-tussenregel"
                _draw_lines(
                    item.text,
                    fontsize=fontsize,
                    fontfile=fontfile,
                    fontname=fontname,
                    align=item.align,
                    pad=pad,
                )
            elif isinstance(item, TextItem):
                _draw_lines(
                    item.text,
                    fontsize=_PROSE_PT,
                    fontfile=font_reg,
                    fontname="koormap-prose",
                    align="links",
                    pad=6.0,
                )
            elif isinstance(item, SpaceItem):
                if y + item.points > _A4_H - _MARGIN and y > _MARGIN + 1:
                    new_page()
                y += item.points
            elif isinstance(item, (MusicItem, InlineVsaItem)):
                key = (
                    item.key
                    if isinstance(item, MusicItem)
                    else item.key
                )
                docs = svg_pdfs[key]
                dims = sizes[key]
                cut_lists = cuts_map[key]
                use_cuts = not item.compact
                regel = inzetten.get(key)
                scale = schaal_van[key]
                if insteek and sum(h for _, h in dims) * scale <= avail:
                    use_cuts = False  # een stuk niet over twee bladzijden
                if regel:
                    # Samen met het eerste systeem op dezelfde bladzijde.
                    sh0 = dims[0][1]
                    eerste = cut_lists[0][0] if use_cuts and len(cut_lists[0]) > 1 else sh0
                    nodig = _INZET_H + eerste * scale
                    if y + nodig > _A4_H - _MARGIN and y > _MARGIN + 1:
                        new_page()
                    stuk_id = _inzet_id(item.bron())
                    # Eigen lettertype (zoals inzet-pdf.js): daarin blijft het
                    # gewone koppelteken goed, op Windows en Linux gelijk.
                    letter = _INZET_FONT
                    _draw_lines(
                        regel,
                        fontsize=_INZET_PT,
                        fontfile=letter,
                        fontname="inzet-regel",
                        align="links",
                        pad=2.0,
                        koppelteken=True,
                    )
                    if stuk_id:
                        _merk_inzetregel(page, stuk_id, regel, letter, y - 2.0)
                for page_i, (src, (sw, sh), cuts) in enumerate(
                    zip(docs, dims, cut_lists)
                ):
                    _place_music_strip(
                        src,
                        sw,
                        sh,
                        cuts,
                        use_cuts=use_cuts,
                        scale=scale,
                        align=getattr(item, "align", "links"),
                        stroken=stroken_map[key][page_i],
                    )
                    if page_i < len(docs) - 1:
                        y += gap
            if idx < n_items - 1:
                y += gap

        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        # Alleen de gebruikte letters meenemen en comprimeren (kleinere download):
        # ook bij MuseScore-plaatjes, die anders het hele Arial meenemen.
        doc.subset_fonts()
        doc.save(tmp, no_new_id=True, garbage=3, deflate=True)
        doc.close()
        atomic_replace(tmp, dest)
    finally:
        for docs in svg_pdfs.values():
            for src in docs:
                src.close()


def _maak_vsa_op_verzoek(flows: list[PageFlow]) -> None:
    """Ontbrekende of verouderde ``.mvsa.vsa`` van dit blad eerst maken."""
    for src in _flow_sources(flows):
        if not is_afgeleide_vsa(src):
            continue
        mvsa = src.with_name(src.name[: -len(".vsa")])
        if not vsa_op_verzoek.is_vers(mvsa):
            vsa_op_verzoek.maak(mvsa)


def build_one(md_path: Path, *, force: bool = False) -> Path | None:
    md_path = md_path.resolve()
    out = _pagina_pdf_out_path(md_path)
    text = md_path.read_text(encoding="utf-8")

    voorzien_id = catalogus_needs_voorzien_pdf(md_path)
    if voorzien_id is not None:
        if out.is_file() and not force:
            if out.stat().st_mtime >= md_path.stat().st_mtime:
                _apply_gebreken_watermark_if_needed(md_path, out)
                return out
        title = _catalogus_voorzien_title(md_path, voorzien_id)
        detail(f"  voorzien-placeholder {voorzien_id}")
        compose_voorzien_pdf(out, title=title)
        _apply_gebreken_watermark_if_needed(md_path, out)
        return out

    tekstblad_job = resolve_tekstblad_pagina_job(md_path)
    if tekstblad_job is not None:
        leaf_id, tb_md = tekstblad_job
        deps = [md_path, tb_md]
        if out.is_file() and not force:
            newest = max(p.stat().st_mtime for p in deps if p.is_file())
            if out.stat().st_mtime >= newest:
                _apply_gebreken_watermark_if_needed(md_path, out)
                return out
        title = _tekstblad_pagina_title(md_path, text, leaf_id)
        notes = prose_notes_from_catalogus_md(text)
        detail(f"  tekstblad-pagina {leaf_id}")
        compose_tekstblad_pagina_pdf(
            out, title=title, notes=notes, tekstblad_md=tb_md
        )
        _apply_gebreken_watermark_if_needed(md_path, out)
        return out

    if not _markdown_has_pagina_music(text):
        return None
    try:
        flows = parse_page_flows(text)
    except ValueError as exc:
        raise ValueError(f"{md_path}: {exc}") from exc
    flows = ensure_catalogus_derived_titles(flows, md_path)
    if not flows:
        return None

    # Bronnen + product-SVG’s voor versheid (geen catalogus-PDF).
    # Inline ::: vsa zit in de Markdown: mtime van index.md dekt die al.
    _maak_vsa_op_verzoek(flows)
    alle_bronnen = _knoppen_bronnen(flows)

    deps = [md_path, *_muziek_deps(flows)]
    deps += [svg for _src, _modus, svg in _sectie_translit_svgs(flows)]
    deps += _vaste_schrift_svgs(flows)

    bladen = blad_varianten(md_path, flows)
    if _heeft_eigen(flows):
        deps += pdf_eigen.renderer_bestanden()

    # Verouderde combinaties (andere standaard of andere stukken) opruimen.
    stems = {dest.name[: -len(".pdf")] for dest, _blad, _stand in bladen}
    for oud in md_path.parent.glob(weergave.VARIANT_GLOB):
        if oud.name[: -len(".pdf")].split(".translit-")[0] not in stems:
            oud.unlink()

    # Eerst de VSA-plaatjes op orde (ook die met schrift=), dan pas PDF's
    # schrijven: anders maakt een latere variant een eerdere PDF weer verouderd.
    # Partituren tekent de eigen renderer zelf; MuseScore-plaatjes zijn niet nodig.
    _ververs_svgs(
        [
            i.bron()
            for f in flows
            for i in f.items
            if isinstance(i, MusicItem) and i.bron().suffix.lower() == ".vsa"
        ]
    )

    for dest, blad, stand in bladen:
        if not _build_pagina_pdf(dest, blad, deps=deps, force=force, stand=stand):
            return None
        _apply_gebreken_watermark_if_needed(md_path, dest)
        _build_translit_pagina_pdfs(
            md_path,
            blad,
            _knoppen_bronnen(blad),
            force=force,
            base=dest,
            modus_sources=alle_bronnen,
            deps=deps,
            stand=stand,
        )
    return out if out.is_file() else None


def _ververs_svgs(sources: list[Path]) -> None:
    """Exporteer ontbrekende of verouderde (translit-)SVG's van *sources*."""
    from translit_svg_products import translit_modi_for_source

    with tempfile.TemporaryDirectory(prefix="pagina-svg-") as tmp:
        for src in sources:
            resolve_svgs_for_pdf(src, Path(tmp))
            for modus in translit_modi_for_source(src):
                resolve_svgs_for_pdf(src, Path(tmp), translit_modus=modus)


def _build_pagina_pdf(
    out: Path,
    flows: list[PageFlow],
    *,
    deps: list[Path],
    force: bool,
    stand: str = pdf_eigen.STANDAARD,
) -> bool:
    """Eén blad-PDF (zonder translit); sla over als nieuwer dan alle *deps*."""
    if out.is_file() and not force:
        # Een .mvsa heeft geen plaatje-bestand meer (de renderer tekent hem);
        # .vsa en het handmatige print-blad wel.
        svgs_fresh = all(
            product_svg_stamp_ok(src, product_svg_path(src))
            for src in _flow_sources(flows)
            if src.suffix.lower() != ".mvsa"
        )
        if svgs_fresh:
            newest = max(p.stat().st_mtime for p in deps if p.is_file())
            if out.stat().st_mtime >= newest:
                return True

    with tempfile.TemporaryDirectory(prefix="pagina-pdf-") as tmp:
        work = Path(tmp)
        parts: list[Path] = []
        eerste_meting = len(METINGEN)
        for i, flow in enumerate(flows):
            if not flow.items:
                continue
            part = work / f"flow-{i}.pdf"
            _compose_flow_svg(
                flow,
                part,
                work=work / f"svg-{i}",
                stand=stand,
                insteek=is_insteekblad(out),
            )
            parts.append(part)
        for meting in METINGEN[eerste_meting:]:
            meting["dest"] = out
        if not parts:
            return False
        if len(parts) == 1:
            _install_pdf(parts[0], out)
        else:
            stitch_pdfs(parts, out)
    return True


def _build_translit_pagina_pdfs(
    md_path: Path,
    flows: list,
    sources: list[Path],
    *,
    force: bool,
    base: Path | None = None,
    modus_sources: list[Path] | None = None,
    deps: list[Path] | None = None,
    stand: str = pdf_eigen.STANDAARD,
) -> list[Path]:
    """Schrijf ``index.md.translit-*.pdf`` waar §5a dat vraagt.

    Bij gemengd/hybride blad (latn én cyrl nodig): ook
    ``index.md.translit-beide.pdf``, per bron de passende SVG (hybride:
    ``.translit.svg``; puur: enkelvoudige latn- of cyrl-sibling) — zoals
    beide knoppen op het scherm.
    """
    from translit_svg_products import (
        MODUS_BEIDE,
        beide_modus_for_source,
        page_needs_beide_pdf,
        page_translit_modi,
        product_translit_svg,
        translit_modi_for_source,
    )

    if modus_sources is None:
        modus_sources = sources
    modi = list(page_translit_modi(modus_sources))
    if page_needs_beide_pdf(modus_sources):
        modi.append(MODUS_BEIDE)
    written: list[Path] = []
    for modus in modi:
        dest = _pagina_translit_pdf_out_path(md_path, modus)
        if base is not None and base != _pagina_pdf_out_path(md_path):
            dest = base.with_name(f"{base.name[: -len('.pdf')]}.translit-{modus}.pdf")
        tdeps: list[Path] = [md_path, *sources, *(deps or [])]
        tsvgs: list[tuple[Path, Path]] = []
        for src, sectie in _flow_muziek(flows):
            if modus == MODUS_BEIDE:
                pick = beide_modus_for_source(src)
                if not pick:
                    continue
                tsvg = product_translit_svg(src, pick, sectie)
            elif modus in translit_modi_for_source(src):
                tsvg = product_translit_svg(src, modus, sectie)
            else:
                continue
            if src.suffix.lower() == ".mvsa":
                continue  # de renderer tekent de translit zelf; geen plaatje-bestand
            tdeps.append(tsvg)
            tsvgs.append((src, tsvg))
        if dest.is_file() and not force:
            tsvgs_fresh = all(
                product_svg_stamp_ok(src, tsvg) for src, tsvg in tsvgs
            )
            if tsvgs_fresh:
                newest = max(
                    (p.stat().st_mtime for p in tdeps if p.is_file()),
                    default=0.0,
                )
                if newest and dest.stat().st_mtime >= newest:
                    _apply_gebreken_watermark_if_needed(md_path, dest)
                    written.append(dest)
                    continue
        detail(f"  pagina translit-{modus} → {dest.name}")
        with tempfile.TemporaryDirectory(prefix=f"pagina-pdf-{modus}-") as tmp:
            work = Path(tmp)
            parts: list[Path] = []
            eerste_meting = len(METINGEN)
            for i, flow in enumerate(flows):
                if not flow.items:
                    continue
                part = work / f"flow-{i}.pdf"
                _compose_flow_svg(
                    flow,
                    part,
                    work=work / f"svg-{i}",
                    translit_modus=modus,
                    stand=stand,
                    insteek=is_insteekblad(md_path),
                )
                parts.append(part)
            for meting in METINGEN[eerste_meting:]:
                meting["dest"] = dest
            if not parts:
                continue
            if len(parts) == 1:
                _install_pdf(parts[0], dest)
            else:
                stitch_pdfs(parts, dest)
        _apply_gebreken_watermark_if_needed(md_path, dest)
        written.append(dest)
        from input_paths import rel_for_log

        info(f"  OK translit {rel_for_log(dest, repo_root=ROOT)}")
    return written


def expand_pagina_md_path(path: Path) -> list[Path]:
    """Eén ``index.md`` of een map → recursief alle ``index.md``."""
    from input_paths import InputPathError, collect_cli_sources, resolve_user_path

    try:
        p = resolve_user_path(path, repo_root=ROOT)
    except InputPathError as exc:
        raise SystemExit(str(exc)) from exc
    if p.is_file():
        if p.suffix.lower() != ".md":
            raise SystemExit(f"Verwacht .md-bestand of map; kreeg: {p.name}")
        return [p.resolve()]
    try:
        return [
            f.resolve()
            for f in collect_cli_sources(p, suffixes=[".md"], names=["index.md"])
        ]
    except InputPathError as exc:
        raise SystemExit(str(exc)) from exc


def iter_targets(explicit: list[Path], all_koormappen: bool) -> list[Path]:
    """Paden (bestand of map) en/of suiker ``--all-koormappen``."""
    paths = list(explicit)
    if all_koormappen:
        paths.append(CONTENT / "koormappen")
    if not paths:
        raise SystemExit(
            "Geef een .md-pad of map, of gebruik --all-koormappen "
            "(suiker voor content-source\\koormappen)."
        )
    out: list[Path] = []
    seen: set[Path] = set()
    for raw in paths:
        for md in expand_pagina_md_path(raw):
            if md in seen:
                continue
            seen.add(md)
            out.append(md)
    return out


def main(argv: list[str] | None = None) -> int:
    from cli_help import CliHelpFormatter

    ap = argparse.ArgumentParser(
        description=(
            "Bouw index.md.pdf (+ optioneel index.md.translit-latn.pdf / "
            "index.md.translit-cyrl.pdf) uit kale blad-SVG's + Markdown-koppen "
            "(pdf-bijelkaar → --compact). Pad = één .md of een map "
            "(recursief index.md)."
        ),
        formatter_class=CliHelpFormatter,
    )
    ap.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help=(
            "Pad(en) naar index.md of map(pen) met index.md eronder. "
            "Korte paden: t.o.v. content-source, catalogus of koormappen."
        ),
    )
    ap.add_argument(
        "--all-koormappen",
        action="store_true",
        help="Suiker: zelfde als pad content-source\\koormappen",
    )
    ap.add_argument(
        "--force",
        action="store_true",
        help="Overschrijf ook als de PDF nieuwer lijkt dan de bronnen",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Toon welke index.md-PDF’s gebouwd zouden worden; schrijf niets",
    )
    ap.add_argument(
        "--inzetregel",
        action="store_true",
        help=(
            "Zet de inzetregel in de PDF (lokaal staat hij er niet in; de site "
            "krijgt hem vanzelf). Bouwt opnieuw."
        ),
    )
    ap.add_argument(
        "--proef",
        action="store_true",
        help=(
            "Bouw opnieuw en toon per variant bladzijden, letters en systemen, "
            "plus een plaatje met alle varianten (generated\\proef)."
        ),
    )
    ap.add_argument(
        "--alle-weergaven",
        action="store_true",
        help="Met --proef: ook de varianten per schermstand (VSA, Noten, Noten + VSA)",
    )
    ap.add_argument(
        "--niet-openen",
        action="store_true",
        help="Met --proef: het plaatje niet automatisch openen",
    )
    from batch_guard import SKIP, add_yes_argument, run_timed_batch

    add_verbose_argument(ap)
    # Geaccepteerd voor fix/products (-y doorgeven); pdf vraagt zelf geen bevestiging.
    add_yes_argument(ap)
    args = ap.parse_args(argv)
    set_verbose(bool(args.verbose))

    targets = iter_targets(args.paths, args.all_koormappen)
    if args.inzetregel:
        os.environ["BIEB_PDF_INZET"] = "1"
    if args.proef or args.inzetregel:
        args.force = True
    kind = "pagina_pdf"
    section(f"=== pdf: {len(targets)}x index.md ===")
    count(len(targets), "pagina's", role="info")
    note(
        f"--force={'ja' if args.force else 'nee (sla over als PDF nieuwer lijkt)'}"
    )
    if args.dry_run:
        note("(dry-run — geen PDF schrijven)")
        for md in targets:
            from input_paths import rel_for_log

            print(f"  zou bouwen: {rel_for_log(md, repo_root=ROOT)}", flush=True)
        return 0

    failed_paths: list[str] = []

    def _one(md: Path) -> int:
        if not md.is_file():
            refuse(f"SKIP  bestaat niet: {md}")
            return SKIP
        try:
            out = build_one(md, force=args.force)
        except FileNotFoundError as exc:
            msg = str(exc)
            # Leaf zonder notatiebron (voorzien / tekstblad): geen harde fout
            if "geen .mvsa/.vsa/.mscz" in msg or "plakt geen catalogus-PDF" in msg:
                refuse(f"SKIP  {exc}")
                return SKIP
            hard(f"FOUT  {exc}")
            from input_paths import rel_for_log

            failed_paths.append(rel_for_log(md, repo_root=ROOT))
            return 1
        except (
            ValueError,
            RuntimeError,
            subprocess.CalledProcessError,
        ) as exc:
            hard(f"FOUT  {exc}")
            from input_paths import rel_for_log

            failed_paths.append(rel_for_log(md, repo_root=ROOT))
            return 1
        if out is None:
            return SKIP
        from input_paths import rel_for_log

        detail(
            f"OK {rel_for_log(out, repo_root=ROOT)} "
            f"({rel_for_log(md, repo_root=ROOT)})"
        )
        return 0

    from input_paths import rel_for_log as _rel_log

    written, failed, skipped = run_timed_batch(
        kind,
        targets,
        _one,
        label=lambda p: _rel_log(p, repo_root=ROOT),
    )
    if failed_paths:
        hard("Mislukt:")
        for p in failed_paths:
            hard(f"  {p}")
    if args.proef and not failed:
        import pdf_proef

        for md in targets:
            if not md.is_file():
                continue
            plaatje = pdf_proef.proef(
                md, METINGEN, ROOT / "generated" / "proef", args.alle_weergaven
            )
            if plaatje:
                print(f"\nPlaatje: {plaatje}")
                if not args.niet_openen:
                    pdf_proef.openen(plaatje)
    count(written, "pdf-geschreven", role="ok")
    count(skipped, "overgeslagen", role="refuse" if skipped else "info")
    count(failed, "mislukt", role="hard" if failed else "info")
    if failed:
        hard("pdf klaar met fouten")
    else:
        ok("OK  pdf")
    return 1 if failed else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="index_md_pdf"))
