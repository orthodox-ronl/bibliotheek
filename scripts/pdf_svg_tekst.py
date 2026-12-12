"""Lettertypen en SVG-naar-PDF met echte notatietekst, voor de pagina-PDF.

Verplaatst uit ``index_md_pdf`` (migratieplan stap 10); die importeert de namen opnieuw.
"""

from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def _title_font_files() -> tuple[Path, Path]:
    """Unicode-lettertypen voor koppen (Cyrillisch e.d.; niet de PDF-standaard helv).

    Terug: (regular, bold). Helvetica mist Cyrillisch → vraagtekens in de PDF.
    """
    # Buiten Windows eerst Liberation Sans: zelfde letterbreedtes als Arial, dus
    # dezelfde regelafbreking en paginering als op de Windows-pc (CI-build).
    windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    candidates_reg = [
        windir / "Fonts" / "arial.ttf",
        windir / "Fonts" / "calibri.ttf",
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/Library/Fonts/Arial.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    ]
    candidates_bold = [
        windir / "Fonts" / "arialbd.ttf",
        windir / "Fonts" / "calibrib.ttf",
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ]
    regular = next((p for p in candidates_reg if p.is_file()), None)
    bold = next((p for p in candidates_bold if p.is_file()), None)
    if regular is None:
        raise RuntimeError(
            "Geen Unicode-font voor pagina-PDF-koppen gevonden "
            "(verwacht o.a. Arial of DejaVu Sans). "
            "Oplossing: installeer Arial (Windows) of fonts-dejavu (Linux)."
        )
    if bold is None:
        bold = regular
    return regular, bold


@lru_cache(maxsize=1)
def _emphasis_font_files() -> tuple[Path, Path, Path, Path]:
    """``(regular, bold, italic, bolditalic)`` voor Markdown-emphasis in PDF."""
    regular, bold = _title_font_files()
    windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    candidates_italic = [
        windir / "Fonts" / "ariali.ttf",
        windir / "Fonts" / "calibrii.ttf",
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
        Path("/Library/Fonts/Arial Italic.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Italic.ttf"),
    ]
    candidates_bi = [
        windir / "Fonts" / "arialbi.ttf",
        windir / "Fonts" / "calibriz.ttf",
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
        Path("/Library/Fonts/Arial Bold Italic.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf"),
    ]
    italic = next((p for p in candidates_italic if p.is_file()), None) or regular
    bolditalic = next((p for p in candidates_bi if p.is_file()), None) or bold
    return regular, bold, italic, bolditalic


def _md_inline_plain_and_style(text: str) -> tuple[str, str]:
    """Haal omhullende Markdown-emphasis weg.

    Terug: ``(platte tekst, style)`` met style
    ``normal`` / ``bold`` / ``italic`` / ``bolditalic``.
    Alleen hele-regel-markers (``***…***``, ``**…**``, ``*…*`` e.d.).
    """
    s = text.strip()
    for marker, style in (
        ("***", "bolditalic"),
        ("___", "bolditalic"),
        ("**", "bold"),
        ("__", "bold"),
        ("*", "italic"),
        ("_", "italic"),
    ):
        n = len(marker)
        if len(s) > 2 * n and s.startswith(marker) and s.endswith(marker):
            inner = s[n:-n]
            # Vermijd ``*a*b*`` e.d.: marker mag niet “open” in de kern zitten.
            if marker not in inner:
                return inner.strip(), style
    return s, "normal"


def _font_for_md_style(style: str) -> tuple[Path, str]:
    """Lettertype + PDF-fontnaam voor ``_md_inline_plain_and_style``."""
    regular, bold, italic, bolditalic = _emphasis_font_files()
    if style == "bold":
        return bold, "koormap-md-bold"
    if style == "italic":
        return italic, "koormap-md-italic"
    if style == "bolditalic":
        return bolditalic, "koormap-md-bolditalic"
    return regular, "koormap-md-regular"


@lru_cache(maxsize=None)
def _renderer_font_file(naam: str) -> Path | None:
    """Letterbestand dat bij VSA-tooling hoort (``assets/fonts``)."""
    try:
        import vsa
    except ImportError:
        return None
    pad = Path(vsa.__file__).resolve().parents[2] / "assets" / "fonts" / naam
    return pad if pad.is_file() else None


@lru_cache(maxsize=None)
def _notation_font_file(
    family: str, weight: str = "400", style: str = "normal"
) -> Path | None:
    """TTF voor SVG-notatietekst (DejaVu / Consolas) â€” MuPDF vindt die niet zelf.

    VSA-``.vsa.svg`` zet ``font-family="DejaVu Sans"``; PyMuPDF's SVGâ†’PDF
    vervangt dat door Times/Nimbus â†’ verkeerde breedtes en losse spaties.
    """
    key = family.strip().lower().replace('"', "")
    windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    tooling_roots = [
        ROOT.parent / "VSA-tooling",
        ROOT / "vendor" / "VSA-tooling",
    ]
    if "source sans" in key:
        if style == "italic":
            naam = "SourceSans3-It.ttf"
        elif weight in {"600", "700", "bold"}:
            naam = "SourceSans3-Semibold.ttf"
        else:
            naam = "SourceSans3-Regular.ttf"
        return _renderer_font_file(f"source-sans-3/{naam}")
    if "edwin" in key:
        return _renderer_font_file("edwin/Edwin-Italic.otf")
    if "dejavu" in key:
        candidates = [
            *(
                root / "assets" / "fonts" / name
                for root in tooling_roots
                for name in ("DejaVuSans.ttf", "dejavu-sans-ttf-2.37/ttf/DejaVuSans.ttf")
            ),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            windir / "Fonts" / "DejaVuSans.ttf",
        ]
        return next((p for p in candidates if p.is_file()), None)
    if "consolas" in key or "mono" in key:
        candidates = [
            windir / "Fonts" / "consola.ttf",
            windir / "Fonts" / "Consolas.ttf",
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
            *(
                root / "assets" / "fonts" / "DejaVuSansMono.ttf"
                for root in tooling_roots
            ),
        ]
        return next((p for p in candidates if p.is_file()), None)
    return None

_SVG_TEXT_RE = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.DOTALL | re.IGNORECASE)

_SVG_ATTR_RE = re.compile(
    r'([a-zA-Z_:][-a-zA-Z0-9_.:]*)="([^"]*)"'
)

_SVG_TRANSFORM_RE = re.compile(r"([a-zA-Z]+)\s*\(([^)]*)\)")

_Matrix = tuple[float, float, float, float, float, float]

_IDENTITY: _Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def _svg_matrix(transform: str) -> _Matrix:
    """SVG-``transform`` (translate / scale / matrix) als (a b c d e f)."""
    out = _IDENTITY
    for name, args in _SVG_TRANSFORM_RE.findall(transform):
        v = [float(x) for x in re.split(r"[\s,]+", args.strip()) if x]
        if name == "translate":
            step = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale":
            step = (v[0], 0.0, 0.0, v[1] if len(v) > 1 else v[0], 0.0, 0.0)
        elif name == "matrix" and len(v) == 6:
            step = (v[0], v[1], v[2], v[3], v[4], v[5])
        else:
            raise RuntimeError(f"SVG-transform niet ondersteund in blad-PDF: {name}")
        out = _matrix_mul(out, step)
    return out


def _matrix_mul(m: _Matrix, n: _Matrix) -> _Matrix:
    a, b, c, d, e, f = m
    g, h, i, j, k, ll = n
    return (
        a * g + c * h,
        b * g + d * h,
        a * i + c * j,
        b * i + d * j,
        a * k + c * ll + e,
        b * k + d * ll + f,
    )


def _walk_svg(svg: str):
    """(element, tag, matrix, vsa-regel) in documentvolgorde.

    *matrix* telt alle ``transform``s van het element en zijn ouders mee,
    net als de browser (schermpartituur.md §2.3).
    """
    root = ET.fromstring(svg.encode("utf-8"))
    stack = [(root, _IDENTITY, None)]
    while stack:
        el, parent, line = stack.pop()
        transform = el.get("transform")
        matrix = _matrix_mul(parent, _svg_matrix(transform)) if transform else parent
        if "vsa-line" in (el.get("class") or "").split():
            line = el
        yield el, el.tag.rsplit("}", 1)[-1], matrix, line
        stack.extend((child, matrix, line) for child in reversed(list(el)))


def _font_size(waarde: str) -> float:
    """``font-size`` in tekeneenheden; ``23pt`` telt zoals in de browser (×96/72)."""
    waarde = waarde.strip().lower()
    if waarde.endswith("pt"):
        return float(waarde[:-2]) * 96.0 / 72.0
    return float(waarde.removesuffix("px"))


def _kleur(fill: str) -> tuple[float, float, float]:
    """Tekstkleur; onbekend wordt zwart (beter leesbaar dan weglaten)."""
    fill = fill.strip().lower()
    fill = {"red": "#f00", "white": "#fff", "black": "#000"}.get(fill, fill)
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", fill)
    if not m:
        return (0.0, 0.0, 0.0)
    hexa = m.group(1)
    if len(hexa) == 3:
        hexa = "".join(c * 2 for c in hexa)
    r, g, b = (int(hexa[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r, g, b)


def _parse_svg_text_nodes(svg: str) -> list[dict[str, object]]:
    """``<text>``-nodes uit een VSA/MuseScore-SVG, op hun uiteindelijke plaats."""
    nodes: list[dict[str, object]] = []
    if "<text" not in svg:
        return nodes
    for el, tag, (a, b, c, d, e, f), _line in _walk_svg(svg):
        if tag != "text" or el.get("x") is None or el.get("y") is None:
            continue
        family = el.get("font-family", "")
        fontfile = _notation_font_file(
            family, el.get("font-weight", "400"), el.get("font-style", "normal")
        )
        if fontfile is None:
            continue
        if abs(b) > 1e-9 or abs(c) > 1e-9:
            raise RuntimeError("SVG-transform niet ondersteund in blad-PDF: schuine tekst")
        x, y = float(el.get("x")), float(el.get("y"))
        color = _kleur(el.get("fill", "black"))
        nodes.append(
            {
                "x": a * x + e,
                "y": d * y + f,
                "size": _font_size(el.get("font-size", "20")) * d,
                "family": family,
                "fontfile": fontfile,
                "text": "".join(el.itertext()),
                "anchor": el.get("text-anchor", "start"),
                "color": color,
            }
        )
    return nodes


def open_svg_as_pdf(svg_path: Path):
    """SVGâ†’PDF; teken DejaVu/Consolas-tekst opnieuw met echte TTF-bestanden.

    PyMuPDF ``convert_to_pdf`` substitueert ontbrekende families door Times.
    Voor VSA-product-SVG's (en Consolas-glyphtekst) strippen we ``<text>``,
    converteren de grafiek, en zetten de letters terug met ``insert_font``.
    """
    import pymupdf

    raw = svg_path.read_text(encoding="utf-8")
    nodes = _parse_svg_text_nodes(raw)
    if not nodes:
        svg_doc = pymupdf.open(svg_path)
        try:
            return pymupdf.open("pdf", svg_doc.convert_to_pdf())
        finally:
            svg_doc.close()

    # Alleen nodes strippen die we opnieuw tekenen (zelfde regex-pass).
    def _strip_managed(match: re.Match[str]) -> str:
        attrs = {
            m.group(1): m.group(2) for m in _SVG_ATTR_RE.finditer(match.group(1))
        }
        family = attrs.get("font-family", "")
        if _notation_font_file(family) is not None:
            return ""
        return match.group(0)

    stripped = _SVG_TEXT_RE.sub(_strip_managed, raw)
    svg_doc = pymupdf.open(stream=stripped.encode("utf-8"), filetype="svg")
    try:
        pdf = pymupdf.open("pdf", svg_doc.convert_to_pdf())
    finally:
        svg_doc.close()

    page = pdf[0]
    registered: dict[str, str] = {}
    font_objs: dict[str, object] = {}
    for node in nodes:
        fontfile = Path(str(node["fontfile"]))
        key = str(fontfile.resolve())
        if key not in registered:
            fontname = f"vsa-f{len(registered)}"
            page.insert_font(fontname=fontname, fontfile=str(fontfile))
            registered[key] = fontname
            font_objs[key] = pymupdf.Font(fontfile=str(fontfile))
        fontname = registered[key]
        x = float(node["x"])
        y = float(node["y"])
        size = float(node["size"])
        text = str(node["text"])
        anchor = str(node["anchor"])
        if anchor in {"middle", "end"}:
            width = font_objs[key].text_length(text, fontsize=size)  # type: ignore[attr-defined]
            if anchor == "middle":
                x -= width / 2
            else:
                x -= width
        page.insert_text(
            (x, y),
            text,
            fontsize=size,
            fontname=fontname,
            color=node["color"],  # type: ignore[arg-type]
        )
    return pdf
