"""Systeemgrenzen in SVG (StaffLines, haken, vsa-line): waar de pagina-PDF mag snijden.

Verplaatst uit ``index_md_pdf`` (migratieplan stap 10); die importeert de namen opnieuw.
"""

from __future__ import annotations

import re
from pathlib import Path
from pdf_svg_tekst import _walk_svg

# Minimale gap (SVG user space) tussen staflijn-clusters = nieuw systeem
_SYSTEM_GAP_MIN = 200.0

_SVG_NUM = r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?"

_BRACKET_OPEN = re.compile(
    r'<path\b([^>]*\bclass="[^"]*\bBracket\b[^"]*"[^>]*)>',
    re.IGNORECASE,
)

_BRACKET_POLY = re.compile(
    r'<polyline\b([^>]*\bclass="[^"]*\bBracket\b[^"]*"[^>]*)>',
    re.IGNORECASE,
)

_MATRIX = re.compile(
    rf"matrix\(\s*({_SVG_NUM})[,\s]+({_SVG_NUM})[,\s]+({_SVG_NUM})"
    rf"[,\s]+({_SVG_NUM})[,\s]+({_SVG_NUM})[,\s]+({_SVG_NUM})\s*\)"
)

_PATH_TOK = re.compile(rf"[MmLlHhVvCcSsQqTtAaZz]|{_SVG_NUM}")


def _staff_line_ys(svg_text: str) -> list[float]:
    """Y-coördinaten van MuseScore ``StaffLines`` (SVG user space)."""
    ys: list[float] = []
    for pat in (
        r'<polyline[^>]*class="StaffLines"[^>]*points="([^"]+)"',
        r'<polyline[^>]*points="([^"]+)"[^>]*class="StaffLines"',
    ):
        for m in re.finditer(pat, svg_text):
            first = m.group(1).split()[0]
            ys.append(float(first.split(",")[1]))
    return sorted({round(y, 2) for y in ys})


def _cluster_systems(
    staff_ys: list[float], *, gap_min: float = _SYSTEM_GAP_MIN
) -> list[tuple[float, float]]:
    """Per notenbalk (top, bottom) in SVG-y op basis van staflijn-clusters.

    Vijf staflijnen horen bij één balk. De afstand tussen sopraan en bas
    van hetzelfde systeem is groter dan ``gap_min``; die groepering doet
    ``_score_systems`` via de accolade (``Bracket``).
    """
    if not staff_ys:
        return []
    clusters: list[list[float]] = [[staff_ys[0]]]
    for y in staff_ys[1:]:
        if y - clusters[-1][-1] > gap_min:
            clusters.append([y])
        else:
            clusters[-1].append(y)
    return [(c[0], c[-1]) for c in clusters]


def _path_local_ys(d: str) -> list[float]:
    """Y-coördinaten uit een SVG-path (lokale ruimte, vóór transform)."""
    tokens = _PATH_TOK.findall(d)
    ys: list[float] = []
    i = 0
    cmd = "M"
    cx = cy = 0.0

    def num() -> float:
        nonlocal i
        value = float(tokens[i])
        i += 1
        return value

    while i < len(tokens):
        token = tokens[i]
        if re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz]", token):
            cmd = token
            i += 1
            if cmd in "Zz":
                continue
        rel = cmd.islower()
        kind = cmd.upper()
        if kind == "M":
            x, y = num(), num()
            if rel:
                x += cx
                y += cy
            cx, cy = x, y
            ys.append(cy)
            cmd = "l" if rel else "L"
        elif kind == "L":
            x, y = num(), num()
            if rel:
                x += cx
                y += cy
            cx, cy = x, y
            ys.append(cy)
        elif kind == "H":
            x = num()
            cx = cx + x if rel else x
        elif kind == "V":
            y = num()
            cy = cy + y if rel else y
            ys.append(cy)
        elif kind == "C":
            x = y = 0.0
            for _ in range(3):
                x, y = num(), num()
                if rel:
                    x += cx
                    y += cy
                ys.append(y)
            cx, cy = x, y
        elif kind in {"S", "Q"}:
            x = y = 0.0
            for _ in range(2):
                x, y = num(), num()
                if rel:
                    x += cx
                    y += cy
                ys.append(y)
            cx, cy = x, y
        elif kind == "T":
            x, y = num(), num()
            if rel:
                x += cx
                y += cy
            cx, cy = x, y
            ys.append(cy)
        elif kind == "A":
            for _ in range(5):
                num()
            x, y = num(), num()
            if rel:
                x += cx
                y += cy
            cx, cy = x, y
            ys.append(cy)
        else:
            break
    return ys


def _polyline_bracket_spans(svg_text: str) -> list[tuple[float, float]]:
    """Verticale balk van de accolade (``polyline class=Bracket``)."""
    spans: list[tuple[float, float]] = []
    for match in _BRACKET_POLY.finditer(svg_text):
        points_m = re.search(r'\bpoints="([^"]+)"', match.group(1))
        if not points_m:
            continue
        ys = [
            float(pair.split(",")[1])
            for pair in points_m.group(1).split()
            if "," in pair
        ]
        if ys:
            spans.append((min(ys), max(ys)))
    return spans


def _bracket_spans(svg_text: str) -> list[tuple[float, float]]:
    """Verticale span (SVG-y) van elke MuseScore-accolade (``Bracket``).

    De balk is een ``polyline``. Ontbreekt die (alleen een haak-``path``
    met ``matrix``), dan telt dat path.
    """
    bars = _polyline_bracket_spans(svg_text)
    if bars:
        return bars
    spans: list[tuple[float, float]] = []
    for match in _BRACKET_OPEN.finditer(svg_text):
        attrs = match.group(1)
        transform_m = re.search(r'\btransform="([^"]+)"', attrs)
        path_m = re.search(r'\bd="([^"]*)"', attrs)
        if not transform_m or not path_m:
            continue
        matrix = _MATRIX.search(transform_m.group(1))
        local_ys = _path_local_ys(path_m.group(1))
        if not matrix or not local_ys:
            continue
        # matrix(a b c d e f): y' = b*x + d*y + f. Accolades hebben b ≈ 0.
        b = float(matrix.group(2))
        d_scale = float(matrix.group(4))
        f = float(matrix.group(6))
        if abs(b) > 1e-3:
            continue
        world = [d_scale * y + f for y in local_ys]
        spans.append((min(world), max(world)))
    return spans


def _group_staves_by_brackets(
    staves: list[tuple[float, float]],
    brackets: list[tuple[float, float]],
) -> list[tuple[float, float]]:
    """Voeg notenbalken samen die in dezelfde accolade vallen."""
    if not brackets:
        return staves
    parent = list(range(len(staves)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(left: int, right: int) -> None:
        root_l, root_r = find(left), find(right)
        if root_l != root_r:
            parent[root_r] = root_l

    for top, bottom in brackets:
        lo, hi = (top, bottom) if top <= bottom else (bottom, top)
        members = [
            index
            for index, (staff_top, staff_bottom) in enumerate(staves)
            if lo - 30.0 <= (staff_top + staff_bottom) / 2.0 <= hi + 30.0
        ]
        for other in members[1:]:
            union(members[0], other)
    grouped: dict[int, list[int]] = {}
    for index in range(len(staves)):
        grouped.setdefault(find(index), []).append(index)
    systems = [
        (
            min(staves[index][0] for index in indexes),
            max(staves[index][1] for index in indexes),
        )
        for indexes in grouped.values()
    ]
    systems.sort()
    return systems


def _vsa_line_systems(svg_text: str) -> list[tuple[float, float]]:
    """Per VSA-regel (``vsa-line``) (top, bottom) in SVG-y.

    Pure ``.vsa.svg`` heeft geen MuseScore ``StaffLines``; wel één
    ``<g class="vsa-line">`` per tekstregel. Snede valt tussen die groepen.

    Alleen ``<text y>`` telt (bron + translit-vorm A). Glyph-paden (EHM/ELM)
    overlappen vaak in y met de volgende regel; die meenemen gaf negatieve
    gaps en sneden midden door letters in ``index.md.translit-*.pdf``.
    """
    if "vsa-line" not in svg_text:
        return []
    lines: dict[object, list[float]] = {}
    for el, tag, (_a, _b, _c, d, _e, f), line in _walk_svg(svg_text):
        if line is not None and tag == "text" and el.get("y") is not None:
            lines.setdefault(line, []).append(d * float(el.get("y")) + f)
    return [(min(ys), max(ys)) for ys in lines.values()]


def _eigen_systems(svg_text: str) -> list[tuple[float, float]]:
    """Eigen muziekrenderer: ``<g class="system" data-top data-bottom>`` (O37)."""
    if 'data-top="' not in svg_text:
        return []
    return [
        (float(el.get("data-top")), float(el.get("data-bottom")))
        for el, tag, _matrix, _line in _walk_svg(svg_text)
        if tag == "g" and el.get("data-top") and el.get("data-bottom")
    ]


def _score_systems(svg_text: str) -> list[tuple[float, float]]:
    """Systeembrenzen voor de pagina-PDF (koormap-paginataal §8a).

    MuseScore: accolade (``Bracket``) om de notenbalken van één systeem.
    Zonder accolade blijft elke notenbalk een systeem. Pure ``.vsa.svg``
    (geen ``StaffLines``): elke ``vsa-line`` is een systeem.
    """
    eigen = _eigen_systems(svg_text)
    if eigen:
        return eigen
    staves = _cluster_systems(_staff_line_ys(svg_text))
    if staves:
        return _group_staves_by_brackets(staves, _bracket_spans(svg_text))
    return _vsa_line_systems(svg_text)


# Afstand (t.o.v. de gewone regelafstand) vanaf waar een VSA-snede is toegestaan.
VSA_GROTE_AFSTAND = 1.5


def _is_puur_vsa(svg_text: str) -> bool:
    """``.vsa``-plaatje: VSA-regels, geen eigen systemen en geen notenbalken."""
    return (
        "vsa-line" in svg_text
        and not _eigen_systems(svg_text)
        and not _staff_line_ys(svg_text)
    )


def vsa_regel_posities_pdf(svg_path: Path, pdf_height: float) -> list[float] | None:
    """Y van elke VSA-regel in PDF-coördinaten, of ``None`` als dit geen puur VSA-blad is.

    Alleen voor een ``.vsa``-plaatje (elke regel is een "systeem" zonder hoogte):
    daar kan de witruimte tussen de regels worden ingekort.
    """
    text = svg_path.read_text(encoding="utf-8")
    vb_m = re.search(r'viewBox="([^"]+)"', text)
    if not vb_m:
        return None
    vb = [float(x) for x in vb_m.group(1).split()]
    if vb[3] <= 0 or _eigen_systems(text) or _staff_line_ys(text):
        return None
    regels = _vsa_line_systems(text)
    if len(regels) < 2 or any(abs(b - a) > 1e-6 for a, b in regels):
        return None
    return [(a - vb[1]) / vb[3] * pdf_height for a, _ in regels]


def inkort_stroken(
    posities: list[float], hoogte: float, behoud: float
) -> tuple[list[tuple[float, float]], float]:
    """Stroken van de bron die blijven, en hoeveel hoogte er in totaal vervalt.

    Gewone regelafstand = de kleinste afstand tussen twee regels. Een grotere
    afstand (meer dan 1,5x) is een lege regel tussen twee stichen of rond het
    refrein; daarvan blijft het deel ``behoud`` (0 tot 1) van de extra ruimte
    staan. Er wordt alleen lege ruimte midden tussen twee regels weggehaald.
    """
    afstanden = [b - a for a, b in zip(posities, posities[1:])]
    basis = min(a for a in afstanden if a > 1e-6)
    stroken: list[tuple[float, float]] = []
    start = 0.0
    weg = 0.0
    for a, b in zip(posities, posities[1:]):
        afstand = b - a
        if afstand > 1.5 * basis:
            verwijder = (afstand - basis) * (1.0 - behoud)
            mid = (a + b) / 2.0
            stroken.append((start, mid - verwijder / 2.0))
            start = mid + verwijder / 2.0
            weg += verwijder
    stroken.append((start, hoogte))
    return stroken, weg


def system_cut_points_pdf(svg_path: Path, pdf_height: float) -> list[float]:
    """Y-snijpunten in PDF-coördinaten (na SVG→PDF), tussen systemen.

    Snede ligt midden in de gap tussen systemen (accolade / ``Bracket``,
    of ``vsa-line``), zodat een pagina nooit midden door een systeem,
    tussen sopraan en bas van hetzelfde systeem, of door een VSA-regel
    eindigt. Laatste punt = ``pdf_height``.
    """
    text = svg_path.read_text(encoding="utf-8")
    vb_m = re.search(r'viewBox="([^"]+)"', text)
    if not vb_m:
        return [pdf_height]
    vb = [float(x) for x in vb_m.group(1).split()]
    min_y, vb_h = vb[1], vb[3]
    if vb_h <= 0:
        return [pdf_height]

    def to_pdf(svg_y: float) -> float:
        return (svg_y - min_y) / vb_h * pdf_height

    systems = _score_systems(text)
    if not systems:
        return [pdf_height]

    # Puur VSA: de accenttekens van een regel staan boven die regel, in de
    # ruimte tegen de regel erboven. Een snede tussen twee regels van hetzelfde
    # stichos (gewone regelafstand) scheidt ze van hun tekst; daarom alleen
    # snijden bij een grotere afstand (lege regel tussen stichen / refrein).
    alleen_groot = _is_puur_vsa(text) and len(systems) > 2
    if alleen_groot:
        afstanden = [b[0] - a[0] for a, b in zip(systems, systems[1:])]
        basis = min((x for x in afstanden if x > 1e-6), default=0.0)
        alleen_groot = basis > 0 and any(x > VSA_GROTE_AFSTAND * basis for x in afstanden)

    cuts: list[float] = []
    for i, (_top, bottom) in enumerate(systems):
        if (
            alleen_groot
            and i + 1 < len(systems)
            and systems[i + 1][0] - systems[i][0] <= VSA_GROTE_AFSTAND * basis
        ):
            continue
        if i + 1 < len(systems):
            next_top = systems[i + 1][0]
            if next_top > bottom:
                mid = (bottom + next_top) / 2.0
            else:
                # Overlap (zeldzaam na tekst-only bands): knip vóór volgende regel.
                mid = next_top
        else:
            mid = min_y + vb_h
        cuts.append(to_pdf(mid))
    out = sorted({round(c, 3) for c in cuts if 0 < c <= pdf_height + 1e-6})
    if not out or out[-1] < pdf_height - 0.5:
        out.append(pdf_height)
    else:
        out[-1] = pdf_height
    return out
