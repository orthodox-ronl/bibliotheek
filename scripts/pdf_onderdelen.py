"""Colofon en bieb-onderdelen: veldresolutie, MSCZ-colofon (catalogusmap wordt als parameter doorgegeven).

Verplaatst uit ``index_md_pdf`` (migratieplan stap 10); die importeert de namen opnieuw.
"""

from __future__ import annotations

import re
from pathlib import Path

_AT_FIELD = re.compile(
    r'(?m)^@(?P<name>[A-Za-z0-9_-]+)[ \t]+(?:"([^"]*)"|\'([^\']*)\'|([^"\'\s][^\r\n]*))'
)

_YAML_FIELD = re.compile(
    r'(?m)^(?P<name>[A-Za-z0-9_-]+):\s*["\']?([^"\'\r\n]+)'
)

_MSCZ_COPYRIGHT = re.compile(
    r'<metaTag\s+name="copyright">([^<]*)</metaTag>',
    re.IGNORECASE,
)

_MSCZ_COLOPHON_VBOX = re.compile(
    r"<VBox>(?:(?!</VBox>).)*?Colofon(?:(?!</VBox>).)*?</VBox>",
    re.IGNORECASE | re.DOTALL,
)

_LITURGY_COPY = (
    "Voor gebruik in de orthodoxe eredienst is kopiëren toegestaan."
)


def _strip_tags(html: str) -> str:
    text = re.sub(r"<[^>]+>", "", html)
    text = re.sub(r"\{\{[^}]+\}\}", "", text)
    return " ".join(text.split()).strip()


def _uv_base(ref: str) -> str:
    """``z/v/u`` of ``z/v/u@sectie`` → catalogus-pad zonder sectie."""
    from catalogus_sectie import split_catalogus_ref

    base, _sectie = split_catalogus_ref(ref)
    return base


def _ref_sectie(ref: str) -> str | None:
    from catalogus_sectie import split_catalogus_ref

    _base, sectie = split_catalogus_ref(ref)
    return sectie


def _field_from_source_text(text: str, pad: str) -> str:
    """Spiegel Hugo ``bieb-veld-waarde``: YAML-sleutel of ``@``-regel."""
    key = pad.rsplit(".", 1)[-1].strip()
    if not key or not text:
        return ""
    key_l = key.lower()
    for m in _YAML_FIELD.finditer(text):
        if m.group("name").lower() == key_l:
            return m.group(2).strip().strip("\"'")
    at_name = key
    if key_l in {"uitgangspunt", "bron"}:
        at_name = "bron"
    elif key_l == "copyright":
        at_name = "copyright"
    elif key_l in {"titel", "title"}:
        at_name = "title"
    for m in _AT_FIELD.finditer(text):
        if m.group("name").lower() == at_name.lower():
            return (m.group(2) or m.group(3) or m.group(4) or "").strip()
    return ""


def _leaf_source_text(catalogus: Path, uv_id: str) -> str:
    """Tekst voor veldresolutie: ``.mvsa`` / ``.vsa``, anders ``.mscz.mvsa``."""
    leaf = catalogus.joinpath(*uv_id.split("/"))
    if not leaf.is_dir():
        return ""
    from score_filenames import is_canonical_mvsa

    preferred = sorted(p for p in leaf.glob("*.mvsa") if is_canonical_mvsa(p))
    if not preferred:
        preferred = sorted(leaf.glob("*.vsa"))
    if not preferred:
        preferred = sorted(leaf.glob("*.mscz.mvsa"))
    if not preferred:
        return ""
    try:
        return preferred[0].read_text(encoding="utf-8")
    except OSError:
        return ""


def _iter_mscx_texts(catalogus: Path, uv_id: str):
    """Yield MSCX XML-strings uit leaf-``.mscz``-bestanden."""
    import zipfile

    leaf = catalogus.joinpath(*uv_id.split("/"))
    if not leaf.is_dir():
        return
    from score_filenames import is_derived_mscz, is_print_mscz

    for mscz in sorted(leaf.glob("*.mscz")):
        if is_print_mscz(mscz) or is_derived_mscz(mscz):
            continue
        try:
            with zipfile.ZipFile(mscz) as zf:
                for name in zf.namelist():
                    if name.lower().endswith(".mscx"):
                        yield zf.read(name).decode("utf-8", errors="replace")
        except (OSError, zipfile.BadZipFile):
            continue


def _copyright_from_mscz(catalogus: Path, uv_id: str) -> str:
    for raw in _iter_mscx_texts(catalogus, uv_id):
        m = _MSCZ_COPYRIGHT.search(raw)
        if m:
            return _strip_tags(m.group(1))
    return ""


def _colofon_from_mscz(catalogus: Path, uv_id: str) -> str:
    """Volledige colofontekst uit MuseScore-VBox (titel ``Colofon``).

    MSCX: ``<Text>``-wrapper met geneste ``<text>…</text>`` (kleine letters)
    waarin ``<br/>`` de regels scheidt.
    """
    # Alleen het geneste content-element (niet de ``<Text>``-wrapper).
    text_re = re.compile(r"<text>(.*?)</text>", re.DOTALL)
    for raw in _iter_mscx_texts(catalogus, uv_id):
        m = _MSCZ_COLOPHON_VBOX.search(raw)
        if not m:
            continue
        tm = text_re.search(m.group(0))
        if not tm:
            continue
        html = tm.group(1).replace("<br/>", "\n").replace("<br>", "\n")
        # Geen ``_strip_tags`` (die ruimtes/newlines platslaat): alleen tags weg.
        plain = re.sub(r"<[^>]+>", "", html)
        plain = plain.replace("\xad", "").replace("\u00ad", "")
        lines = [ln.strip() for ln in plain.splitlines() if ln.strip()]
        if lines and lines[0].lower() == "colofon":
            lines = lines[1:]
        if lines:
            return "Colofon\n\n" + "\n".join(lines)
    return ""


def _build_colofon_text(catalogus: Path, uv_id: str) -> str:
    """Colofon: uit MSCZ-VBox, anders opgebouwd (copyright + bron + id)."""
    existing = _colofon_from_mscz(catalogus, uv_id)
    if existing:
        return existing
    notice = (
        _field_from_source_text(_leaf_source_text(catalogus, uv_id), "copyright")
        or _copyright_from_mscz(catalogus, uv_id)
        or "Deze partituur: CC BY-SA 4.0 (orthodox-ronl)."
    )
    lines = [notice]
    if _LITURGY_COPY.lower() not in notice.lower():
        lines.append(_LITURGY_COPY)
    bron = resolve_bieb_onderdeel(catalogus, uv_id, "bron")
    if bron:
        lines.append(f"Bron: {bron}")
    lines.append(f"Bibliotheek-id: {uv_id}")
    return "Colofon\n\n" + "\n".join(lines)


def resolve_bieb_onderdeel(catalogus: Path, uv_id: str, onderdeel: str, *, veld_pad: str = "") -> str:
    """Platte tekst voor bieb-onderdeel (leeg als onbekend/ontbrekend)."""
    base = _uv_base(uv_id)
    onderdeel = onderdeel.lower().strip()
    if onderdeel == "veld":
        pad = veld_pad.strip()
        if not pad:
            return ""
        return _field_from_source_text(_leaf_source_text(catalogus, base), pad)
    if onderdeel in {"titel", "title"}:
        text = _leaf_source_text(catalogus, base)
        value = _field_from_source_text(text, "title") or _field_from_source_text(
            text, "titel"
        )
        if value:
            return value
        from catalogus_root import derived_leaf_title

        leaf_dir = catalogus.joinpath(*base.split("/"))
        return derived_leaf_title(base, leaf_dir=leaf_dir)
    if onderdeel == "bron":
        text = _leaf_source_text(catalogus, base)
        return (
            _field_from_source_text(text, "bron")
            or _field_from_source_text(text, "bron.uitgangspunt")
            or _field_from_source_text(text, "uitgangspunt")
        )
    if onderdeel == "copyright":
        text = _leaf_source_text(catalogus, base)
        value = _field_from_source_text(text, "copyright")
        if value:
            return value
        return _copyright_from_mscz(catalogus, base)
    if onderdeel == "colofon":
        return _build_colofon_text(catalogus, base)
    return ""
