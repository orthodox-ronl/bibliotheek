"""Zoekindex voor de handleiding: ``static/zoek/handleiding.json``.

Per kopje (en per tab) een item, gemaakt van de BRONTEKST van de pagina's
onder ``content-source/handleiding``. Dat is bewust de bron, niet de
gebouwde pagina: zo vind je ook syntax zoals ``{{< bieb``, ``@tekst`` of
``|:`` letterlijk.

Elk item heeft:

- ``titel``: paginatitel; ``kop``: kopje (leeg = begin van de pagina);
- ``url``: adres inclusief ``#anker`` (zelfde anker als Hugo maakt);
- ``pad``: kruimelpad, bijvoorbeeld ``mvsa``;
- ``soort``: naslag, melding, begrip of uitleg;
- ``brontype``: vsa, mscz, mvsa, mxl, handmatig, tekstblad of leeg;
- ``niveau``: ``opties`` als de tekst alleen bij "Alle opties" staat;
- ``tekst``: lopende tekst (zonder Markdown-opmaak);
- ``code``: alle code (codeblokken en `inline code`), voor syntaxzoeken;
- ``ook``: andere namen (oude adressen van de pagina).

Gebruik:  python scripts/handleiding_zoekindex.py
(``build_zoek_index.py`` roept dit ook aan.)
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore[assignment]

REPO_ROOT = Path(__file__).resolve().parents[1]
BRON = REPO_ROOT / "content-source" / "handleiding"
OUT_PATH = REPO_ROOT / "static" / "zoek" / "handleiding.json"
BEGRIPPEN = REPO_ROOT / "data" / "begrippen.yaml"
FRONTMATTER = REPO_ROOT / "data" / "frontmatter.yaml"
FRONTMATTER_URL = "/handleiding/start/frontmatter-sleutels/"
SYNONIEMEN = REPO_ROOT / "data" / "handleiding-zoek-synoniemen.yaml"

BRONTYPEN = {"vsa", "mscz", "mvsa", "mxl", "handmatig", "tekstblad"}

_KOP = re.compile(r"^(#{1,4})\s+(.*?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_TAB = re.compile(r"\{\{<\s*tab\s+([^>]*?)>\}\}")
_NIVEAU_OPEN = re.compile(r"^\s*\{\{[<%]\s*niveau\s+(stap|opties)\s*[>%]\}\}\s*$")
_NIVEAU_DICHT = re.compile(r"^\s*\{\{[<%]\s*/niveau\s*[>%]\}\}\s*$")
_SHORTCODE_LOS = re.compile(
    r"^\s*\{\{[<%]\s*/?(tabs|tab|commandos|commando)\b[^\n]*[>%]\}\}\s*$"
)
_INLINE = re.compile(r"(`+)(.+?)\1")


def _vouw_schrijfwijze(tekst: str) -> str:
    """Escape-vormen van shortcodes terug naar wat een beheerder typt."""
    tekst = tekst.replace("{{</*", "{{<").replace("*/>}}", ">}}")
    tekst = tekst.replace("{{%/*", "{{%").replace("*/%}}", "%}}")
    return tekst


def anker(kop: str) -> str:
    """Hugo/GitHub-stijl: kleine letters, spaties worden streepjes, leestekens weg."""
    kop = re.sub(r"\{\{[<%].*?[>%]\}\}", "", kop)
    kop = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", kop)
    kop = kop.replace("`", "").replace("*", "")
    kop = kop.strip().lower()
    uit = []
    for ch in kop:
        if ch.isalnum() or ch in "_-":
            uit.append(ch)
        elif ch.isspace():
            uit.append("-")
    return "".join(uit)


def _kop_tekst(kop: str) -> str:
    kop = re.sub(r"\{\{[<%].*?[>%]\}\}", "", kop)
    kop = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", kop)
    return kop.replace("`", "").replace("*", "").strip()


def _frontmatter(tekst: str) -> tuple[dict, str]:
    if not tekst.startswith("---"):
        return {}, tekst
    einde = tekst.find("\n---", 3)
    if einde < 0:
        return {}, tekst
    kop = tekst[3:einde]
    rest = tekst[einde + 4 :]
    data: dict = {}
    if yaml is not None:
        try:
            geladen = yaml.safe_load(kop)
            if isinstance(geladen, dict):
                data = geladen
        except Exception:
            data = {}
    return data, rest.lstrip("\n")


def pagina_url(pad: Path) -> str:
    rel = pad.relative_to(BRON.parent).with_suffix("")
    delen = list(rel.parts)
    if delen[-1] == "_index":
        delen = delen[:-1]
    return "/" + "/".join(delen) + "/"


def _soort(pad: Path, kop: str) -> str:
    naam = pad.stem
    if naam == "naslag":
        return "naslag"
    if naam == "als-het-misgaat" or naam == "foutmeldingen":
        return "melding"
    if naam == "begrippen":
        return "begrip"
    return "uitleg"


def _brontype(pad: Path) -> str:
    delen = pad.relative_to(BRON).parts
    return delen[0] if delen and delen[0] in BRONTYPEN and len(delen) > 1 else ""


_SC = re.compile(r"\{\{[<%]\s*(\w+)\s*(.*?)\s*[>%]\}\}")
_data_cache: dict[str, dict] = {}


def _data(naam: str) -> dict:
    if naam not in _data_cache:
        pad = REPO_ROOT / "data" / f"{naam}.yaml"
        _data_cache[naam] = (
            (yaml.safe_load(pad.read_text(encoding="utf-8")) or {})
            if yaml is not None and pad.exists()
            else {}
        )
    return _data_cache[naam]


def _shortcode(m: re.Match) -> str:
    """Shortcode die tekst oplevert -> die tekst; alle andere -> niets."""
    naam = m.group(1)
    args = re.findall(r'"([^"]*)"', m.group(2))
    if naam == "begrip" and args:
        return (
            args[1]
            if len(args) > 1
            else str((_data("begrippen").get(args[0]) or {}).get("term", args[0]))
        )
    if naam == "formaat" and args:
        return (
            args[1]
            if len(args) > 1
            else str((_data("formaten").get(args[0]) or {}).get("naam", args[0]))
        )
    if naam == "vsadoc" and len(args) > 1:
        return args[1]
    return ""


def _opschonen(regels: list[str]) -> tuple[str, str]:
    """Geef (tekst, code) voor de regels van een stuk; regels in codeblokken zijn al apart."""
    tekst_regels: list[str] = []
    code: list[str] = []
    in_vuur = False
    for regel in regels:
        if _FENCE.match(regel):
            in_vuur = not in_vuur
            continue
        if in_vuur:
            code.append(regel.rstrip())
            tekst_regels.append(regel.rstrip())
            continue
        if _SHORTCODE_LOS.match(regel):
            continue
        # tabelrand: | --- | --- |
        if re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", regel):
            continue
        # inline code eerst veiligstellen (met `\|` -> `|`)
        stukken: list[str] = []

        def bewaar(m: re.Match) -> str:
            inhoud = m.group(2).replace("\\|", "|")
            code.append(inhoud)
            stukken.append(inhoud)
            return f"\x00{len(stukken) - 1}\x00"

        regel = _INLINE.sub(bewaar, regel)
        regel = regel.replace("\\|", "\x01")
        regel = re.sub(r"^\s*\|", "", regel)
        regel = re.sub(r"\s\|\s", " ", regel)
        regel = re.sub(r"\|\s*$", "", regel)
        regel = regel.replace("\x01", "|")
        regel = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", lambda m: m.group(1), regel)
        regel = re.sub(r"\*\*|__", "", regel)
        regel = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", regel)
        regel = _SC.sub(_shortcode, regel)
        regel = re.sub(r"<[^>]+>", " ", regel)
        regel = re.sub(r"\x00(\d+)\x00", lambda m: stukken[int(m.group(1))], regel)
        tekst_regels.append(regel)
    tekst = re.sub(r"\s+", " ", " ".join(tekst_regels)).strip()
    return tekst, " ¶ ".join(c for c in code if c.strip())


def _items_van_pagina(pad: Path) -> list[dict]:
    ruw = pad.read_text(encoding="utf-8")
    fm, body = _frontmatter(ruw)
    if fm.get("zoek") is False or (fm.get("build") or {}).get("render") == "never":
        return []
    titel = str(fm.get("title") or pad.stem)
    url = pagina_url(pad)
    soort = _soort(pad, titel)
    brontype = _brontype(pad)
    delen = pad.relative_to(BRON).parts
    kruimel = delen[0] if len(delen) > 1 else ""
    ook_lijst = []
    for alias in fm.get("aliases") or []:
        stuk = str(alias).strip("/").split("/")[-1]
        if stuk:
            ook_lijst.append(stuk)
    body = _vouw_schrijfwijze(body)

    items: list[dict] = []
    gebruikt: dict[str, int] = {}
    huidig = {"kop": "", "id": "", "niveau": "", "vervolg": False, "regels": []}
    niveau = ""
    in_vuur = False

    def sluit() -> None:
        tekst, code = _opschonen(huidig["regels"])
        if not (tekst or code) and huidig["vervolg"]:
            return
        if not (tekst or code or huidig["kop"]):
            return
        a = huidig["id"]
        items.append(
            {
                "titel": titel,
                "kop": huidig["kop"],
                "url": url + (f"#{a}" if a else ""),
                "pad": kruimel,
                "soort": soort,
                "brontype": brontype,
                "niveau": huidig["niveau"],
                "tekst": tekst,
                "code": code,
                "ook": "",
            }
        )

    def nieuw(kop: str, ident: str) -> None:
        sluit()
        huidig["kop"] = kop
        huidig["id"] = ident
        huidig["niveau"] = "opties" if niveau == "opties" else ""
        huidig["vervolg"] = False
        huidig["regels"] = [kop] if kop else []

    for regel in body.split("\n"):
        if _FENCE.match(regel):
            in_vuur = not in_vuur
            huidig["regels"].append(regel)
            continue
        if not in_vuur:
            if _NIVEAU_OPEN.match(regel):
                m = _NIVEAU_OPEN.match(regel)
                assert m
                sluit()
                niveau = m.group(1)
                huidig["niveau"] = "opties" if niveau == "opties" else ""
                huidig["vervolg"] = True
                huidig["regels"] = []
                continue
            if _NIVEAU_DICHT.match(regel):
                sluit()
                niveau = ""
                huidig["niveau"] = ""
                huidig["vervolg"] = True
                huidig["regels"] = []
                continue
            m = _KOP.match(regel)
            if m and len(m.group(1)) <= 4:
                tekst = _kop_tekst(m.group(2))
                basis = anker(m.group(2))
                n = gebruikt.get(basis, 0)
                gebruikt[basis] = n + 1
                ident = basis if n == 0 else f"{basis}-{n}"
                nieuw(tekst, ident)
                continue
            m = _TAB.search(regel)
            if m:
                attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
                if attrs.get("id"):
                    nieuw(attrs.get("titel", attrs["id"]), attrs["id"])
                    continue
        huidig["regels"].append(regel)
    sluit()
    if items and ook_lijst:
        items[0]["ook"] = " ".join(ook_lijst)
    if not items:
        return []
    return items


def _begrippen_items() -> list[dict]:
    if yaml is None or not BEGRIPPEN.exists():
        return []
    data = yaml.safe_load(BEGRIPPEN.read_text(encoding="utf-8")) or {}
    items = []
    for ident, b in data.items():
        uitleg = re.sub(r"\s+", " ", str(b.get("uitleg", ""))).strip()
        code = " ¶ ".join(re.findall(r"`([^`]+)`", uitleg))
        items.append(
            {
                "titel": "Begrippenlijst",
                "kop": str(b.get("term", ident)),
                "url": f"/handleiding/begrippen/#{ident}",
                "pad": "",
                "soort": "begrip",
                "brontype": "",
                "niveau": "",
                "tekst": uitleg.replace("`", ""),
                "code": code,
                "ook": "",
            }
        )
    return items


def _frontmatter_items() -> list[dict]:
    """Een plek per frontmatter-sleutel (data/frontmatter.yaml): zoek je ``weergave`` of
    ``weergave:``, dan kom je bij wat die sleutel doet en welke waarden mogen."""
    if yaml is None or not FRONTMATTER.exists():
        return []
    data = yaml.safe_load(FRONTMATTER.read_text(encoding="utf-8")) or {}
    items = []
    for k in data.get("sleutels", []):
        sleutel = str(k["sleutel"])
        delen = [str(k.get("wat", "")), str(k.get("waarden", "")), str(k.get("type", ""))]
        if k.get("standaard"):
            delen.append(f"Standaard: {k['standaard']}")
        voorbeeld = str(k.get("voorbeeld", ""))
        code = " ¶ ".join(x for x in (f"{sleutel}:", sleutel, voorbeeld) if x)
        items.append(
            {
                "titel": "Frontmatter-sleutels",
                "kop": f"{sleutel}:",
                "url": f"{FRONTMATTER_URL}#{k['id']}",
                "pad": "",
                "soort": "frontmatter",
                "sleutel": sleutel,
                "brontype": "",
                "niveau": "",
                "tekst": " ".join(x for x in delen if x and x != "None"),
                "code": code,
                "ook": "frontmatter sleutel veld",
            }
        )
    return items


def laad_synoniemen() -> list[list[str]]:
    if yaml is None or not SYNONIEMEN.exists():
        return []
    data = yaml.safe_load(SYNONIEMEN.read_text(encoding="utf-8")) or {}
    groepen = data.get("groepen", data) if isinstance(data, dict) else data
    uit = []
    for g in groepen or []:
        if isinstance(g, list):
            leden = [
                unicodedata.normalize("NFC", str(x)).strip()
                for x in g
                if str(x).strip()
            ]
            if len(leden) >= 2:
                uit.append(leden)
    return uit


def bouw_items(bron: Path = BRON) -> list[dict]:
    items: list[dict] = []
    for pad in sorted(bron.rglob("*.md")):
        items.extend(_items_van_pagina(pad))
    items.extend(_begrippen_items())
    items.extend(_frontmatter_items())
    return items


def bouw_payload(bron: Path = BRON) -> dict:
    items = bouw_items(bron)
    return {"count": len(items), "synoniemen": laad_synoniemen(), "entries": items}


def main(argv: list[str] | None = None) -> int:
    payload = bouw_payload()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    tekst = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    try:
        from cli_style import atomic_write_text

        atomic_write_text(OUT_PATH, tekst)
    except ImportError:  # pragma: no cover
        OUT_PATH.write_text(tekst, encoding="utf-8")
    print(
        f"handleiding-zoekindex: {payload['count']} onderdeel/onderdelen -> "
        f"{OUT_PATH.relative_to(REPO_ROOT)}"
    )
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="handleiding_zoekindex"))
