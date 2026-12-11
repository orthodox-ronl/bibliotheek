"""Markdown-hulp voor pagina-PDF's: YAML-kop, Hugo-parameters, shortcode-opties (zonder catalogus).

Verplaatst uit ``index_md_pdf`` (migratieplan stap 10); die importeert de namen opnieuw.
"""

from __future__ import annotations

import re
import weergave

_SC = re.compile(
    r"\{\{<\s*(/?)\s*([a-z0-9_-]+)([^>]*)>\}\}",
    re.IGNORECASE,
)

_ID = re.compile(r'\bid\s*=\s*"([^"]+)"', re.IGNORECASE)

_VELD_PAD = re.compile(r'\bveld\s+"([^"]+)"', re.IGNORECASE)

_UITLIJNING = re.compile(r'\buitlijning\s*=\s*"([^"]*)"', re.IGNORECASE)

_UITLIJNINGEN = ("links", "midden", "rechts")

_ONDERDELEN = frozenset(
    {"titel", "title", "muziek", "bron", "copyright", "colofon", "veld"}
)

_TEXT_ONDERDELEN = frozenset(
    {"titel", "title", "bron", "copyright", "colofon", "veld"}
)

_KOP_ALIGNS = frozenset({"links", "midden", "rechts"})

_KOP_SIZES = frozenset({"groot", "middel", "klein"})

_MD_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")

# klein / middel (default) / groot — zelfde namen als shortcode-knoppen
_WITRUIMTE_PT = {"klein": 10.0, "middel": 20.0, "groot": 40.0}

_PARAM_SC = re.compile(
    r"\{\{\s*[<%]\s*param\s+"
    r'(?:"([^"]*)"|\'([^\']*)\'|([A-Za-z0-9_.-]+))'
    r"\s*/?\s*[>%]\s*\}\}",
    re.IGNORECASE,
)


def _parse_uitlijning(params: str) -> str | None:
    """``uitlijning="links|midden|rechts"`` op ``bieb``/``muziek`` (of ``None``)."""
    m = _UITLIJNING.search(params)
    if not m:
        return None
    value = m.group(1).strip().lower()
    if value not in _UITLIJNINGEN:
        raise ValueError(
            f'uitlijning="{m.group(1)}" onbekend; kies links, midden of rechts'
        )
    return value


_REGELBREEDTE = re.compile(r"""\bregelbreedte\s*=\s*["'`]?([0-9]+(?:[.,][0-9]+)?)["'`]?""", re.IGNORECASE)
_SYSTEMEN = re.compile(r"""\bsystemen\s*=\s*["'`]?([0-9]+)["'`]?""", re.IGNORECASE)
REGELBREEDTE_MIN, REGELBREEDTE_MAX = 200.0, 4000.0
SYSTEMEN_MAX = 12


def _parse_regelbreedte(params: str) -> float | None:
    """``regelbreedte="1300"`` op ``bieb``/``muziek``/``::: vsa`` (of ``None``)."""
    m = _REGELBREEDTE.search(params)
    if not m:
        return None
    waarde = float(m.group(1).replace(",", "."))
    if not REGELBREEDTE_MIN <= waarde <= REGELBREEDTE_MAX:
        raise ValueError(
            f'regelbreedte="{m.group(1)}" valt buiten {REGELBREEDTE_MIN:.0f} tot '
            f"{REGELBREEDTE_MAX:.0f}; kies een getal daartussen"
        )
    return waarde


def _parse_systemen(params: str) -> int | None:
    """``systemen="2"`` op ``bieb``/``muziek``: gewenst aantal systemen."""
    m = _SYSTEMEN.search(params)
    if not m:
        return None
    waarde = int(m.group(1))
    if not 1 <= waarde <= SYSTEMEN_MAX:
        raise ValueError(
            f'systemen="{m.group(1)}" onbekend; kies een heel getal van 1 tot {SYSTEMEN_MAX}'
        )
    return waarde


_TUSSENRUIMTE = re.compile(
    r"""\btussenruimte\s*=\s*["'`]?([0-9]+(?:[.,][0-9]+)?)\s*%?["'`]?""", re.IGNORECASE
)


def _parse_tussenruimte(params: str) -> float | None:
    """``tussenruimte="50%"`` op ``pdf-bijelkaar``: deel (0 tot 1) van de extra witruimte."""
    m = _TUSSENRUIMTE.search(params)
    if not m:
        return None
    pct = float(m.group(1).replace(",", "."))
    if not 0.0 <= pct <= 100.0:
        raise ValueError(
            f'tussenruimte="{m.group(1)}" onbekend; kies een getal van 0 tot 100 (procent)'
        )
    return pct / 100.0


def _parse_weergave(params: str) -> str | None:
    m = re.search(r"""\bweergave\s*=\s*["'`]([^"'`]*)["'`]""", params)
    return weergave.controleer(m.group(1), "bieb/muziek") if m else None


def _parse_schrift(params: str) -> str | None:
    """``schrift="latn|cyrl"`` op ``bieb``/``muziek`` (of ``None``)."""
    m = re.search(r"""\bschrift\s*=\s*["'`]([^"'`]*)["'`]""", params)
    if not m:
        return None
    value = m.group(1).strip().lower()
    if value not in ("latn", "cyrl"):
        raise ValueError(f'schrift="{m.group(1)}" onbekend; kies latn of cyrl')
    return value


def _parse_onderdeel(params: str) -> str | None:
    params = params.replace("/", " ")
    stripped = _ID.sub(" ", params)
    stripped = re.sub(r'"[^"]*"', " ", stripped)
    for tok in stripped.split():
        t = tok.strip().lower()
        if t in _ONDERDELEN:
            return t
    return None


def _parse_kop_style(params: str) -> tuple[str, str]:
    """``(align, size)`` volgens koormap-paginataal §6 / shortcode ``kop``.

    Defaults: midden + groot (zelfde als ``layouts/shortcodes/kop.html``).
    """
    align = "midden"
    size = "groot"
    has_align = False
    has_size = False
    for raw in params.replace("/", " ").split():
        tok = raw.strip().lower()
        if not tok:
            continue
        if tok in _KOP_ALIGNS:
            if has_align:
                raise ValueError(
                    "shortcode kop: hoogstens één uitlijning "
                    "(links, midden of rechts)"
                )
            align = tok
            has_align = True
        elif tok in _KOP_SIZES:
            if has_size:
                raise ValueError(
                    "shortcode kop: hoogstens één grootte "
                    "(groot, middel of klein)"
                )
            size = tok
            has_size = True
        else:
            raise ValueError(
                f"shortcode kop: onbekende knop {tok!r}. "
                "Toegestaan: links, midden, rechts, groot, middel, klein."
            )
    return align, size


def _witruimte_points(params: str) -> float:
    tokens = [t.strip().lower() for t in params.replace("/", " ").split() if t.strip()]
    if not tokens:
        return _WITRUIMTE_PT["middel"]
    if len(tokens) > 1:
        raise ValueError(
            f"shortcode witruimte: hoogstens één grootte, kreeg {tokens!r}"
        )
    key = tokens[0]
    if key not in _WITRUIMTE_PT:
        raise ValueError(
            f"shortcode witruimte: onbekende knop {key!r} "
            "(klein, middel of groot)"
        )
    return _WITRUIMTE_PT[key]


def _md_heading_size(level: int) -> str:
    if level <= 1:
        return "groot"
    if level == 2:
        return "middel"
    return "klein"


def _body_without_frontmatter(text: str) -> str:
    """Strip optionele ``---``-YAML-kop; body begint daarna."""
    if not text.lstrip().startswith("---"):
        return text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return text
    return parts[2]


def _frontmatter_block(text: str) -> str:
    if not text.lstrip().startswith("---"):
        return ""
    parts = text.split("---", 2)
    if len(parts) < 3:
        return ""
    return parts[1]


def _unquote_scalar(raw: str) -> str:
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _parse_yaml_block(block: str) -> dict:
    """Kleine YAML-subset: scalars en geneste maps (geen lijsten)."""
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    for raw in block.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if line.startswith("-") or ":" not in line:
            continue
        key, _, rest = line.partition(":")
        key = key.strip()
        if not key:
            continue
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1] if stack else root
        rest = rest.strip()
        if rest == "" or rest in {"|", ">"}:
            child: dict = {}
            parent[key] = child
            stack.append((indent, child))
        else:
            parent[key] = _unquote_scalar(rest)
    return root


def _hugo_page_params(text: str) -> dict:
    """Velden die Hugo-shortcode ``param`` op deze pagina ziet.

    Wortel-scalars (``title``, ``linkTitle``, …) plus de map ``params:``.
    Een wortelveld wint van dezelfde naam onder ``params:``.
    """
    fm = _parse_yaml_block(_frontmatter_block(text))
    out: dict = {}
    nested = fm.get("params")
    if isinstance(nested, dict):
        out.update(nested)
    for key, value in fm.items():
        if key == "params":
            continue
        out[key] = value
    return out


def _lookup_param(params: dict, key: str) -> str | None:
    cur: object = params
    for part in key.split("."):
        if not isinstance(cur, dict):
            return None
        if part in cur:
            cur = cur[part]
            continue
        match = next((k for k in cur if k.lower() == part.lower()), None)
        if match is None:
            return None
        cur = cur[match]
    if not isinstance(cur, str):
        return None
    return cur


def _expand_param_shortcodes(body: str, params: dict) -> str:
    """Vervang ``{{< param veld >}}`` door de frontmatter-waarde.

    Zelfde korte vorm als Hugo (``{{% param veld %}}`` en aanhalingstekens
    mogen). Onbekend veld: fout, net als de sitebouw. Koormap-paginataal §6.
    """

    def repl(match: re.Match[str]) -> str:
        key = match.group(1) or match.group(2) or match.group(3) or ""
        key = key.strip()
        if not key:
            raise ValueError(
                "shortcode param mist de veldnaam. "
                'Oplossing: {{< param title >}}.'
            )
        value = _lookup_param(params, key)
        if value is None:
            raise ValueError(
                f"shortcode param: veld {key!r} niet gevonden in de "
                "frontmatter van deze pagina."
            )
        return value

    return _PARAM_SC.sub(repl, body)
