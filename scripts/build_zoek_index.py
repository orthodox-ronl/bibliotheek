"""Bouw ``static/zoek/index.json`` voor client-side bibliotheekzoeken.

Indexeert elke catalogus-uitvoeringsvorm (leaf ``index.md``) op titel, id en
status — ook mappen met ``manueel: true`` / ``manual: true``. Gezongen tekst komt
uit ``*.lyrics.txt`` / live ``vsa.text_export`` wanneer er een ``.vsa``,
``.mvsa`` of basis-``.mscz`` is.

Daarnaast zijn stukken vindbaar onder hun andere namen (alias-varianten,
``alias_van``) en op gelegenheid (frontmatter ``gelegenheid`` in de bron, met
datum). Beide gelden voor alle uitvoeringsvormen van dezelfde variant.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

from cli_style import atomic_write_text
from sync_lyrics_products import (
    DEFAULT_ROOT,
    lyrics_body,
    product_path_for_source,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogus_root import (  # noqa: E402
    INTERN_ID,
    uiterlijk_id,
    derived_leaf_link_title,
    derived_leaf_title,
    section_title,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOGUS_ROOT = REPO_ROOT / "content-source" / "catalogus"
OUT_PATH = REPO_ROOT / "static" / "zoek" / "index.json"
SYNONYM_PATH = REPO_ROOT / "data" / "zoek-synoniemen.yaml"
_PUNCT_RE = re.compile(r"[^\w\s]+", re.UNICODE)
_SPACE_RE = re.compile(r"\s+")
# Samengesteld woord met harde streepjes: "Drie-eenheid", "God-sprekende".
_COMPOUND_RE = re.compile(r"\w+(?:-\w+)+", re.UNICODE)


def strip_accents(text: str) -> str:
    """Kleine letters zonder accenten of trema's (``mysteriën`` -> ``mysterien``).

    Zelfde regel als ``stripAccents`` in ``static/js/catalogus-zoek-kern.js``.
    """
    decomposed = unicodedata.normalize("NFD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def _expand_compound(match: re.Match[str]) -> str:
    """``drie-eenheid`` -> ``drie eenheid drieeenheid`` (los én aaneen)."""
    parts = match.group(0).split("-")
    return " ".join(parts) + " " + "".join(parts)


def _fm(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[3:end]
    out: dict[str, str] = {}
    for line in block.splitlines():
        if ":" not in line or line.strip().startswith("#"):
            continue
        key, _, val = line.partition(":")
        out[key.strip().lower()] = val.strip().strip("\"'")
    return out


def _load_synonyms() -> dict[str, str]:
    if not SYNONYM_PATH.is_file():
        return {}
    raw = SYNONYM_PATH.read_text(encoding="utf-8")
    data: dict = {}
    if yaml is not None:
        loaded = yaml.safe_load(raw) or {}
        if isinstance(loaded, dict):
            data = loaded
    else:
        for line in raw.splitlines():
            s = line.strip()
            if not s or s.startswith("#") or ":" not in s:
                continue
            k, _, v = s.partition(":")
            data[k.strip()] = v.strip()
    mapping: dict[str, str] = {}
    for key, val in data.items():
        if key is None or val is None:
            continue
        canon = strip_accents(str(val).strip())
        mapping[strip_accents(str(key).strip())] = canon
        mapping[canon] = canon
    return mapping


def normalize_text(text: str, synonyms: dict[str, str]) -> str:
    """Zoekblob-normalisatie; spiegel: ``norm`` in ``catalogus-zoek-kern.js``.

    Kleine letters, zonder accenten; ``_`` weg; harde streepjes binnen een
    woord geven zowel de losse delen als het aaneengeschreven woord;
    leestekens weg; synoniemen per woord.
    """
    # ``_`` (melisma-streepje, bv. ``verhoor_``) hoort niet bij het woord.
    lowered = _COMPOUND_RE.sub(_expand_compound, strip_accents(text).replace("_", ""))
    stripped = _PUNCT_RE.sub(" ", lowered)
    parts: list[str] = []
    for token in _SPACE_RE.split(stripped.strip()):
        if not token:
            continue
        parts.append(synonyms.get(token, token))
    return " ".join(parts)


def _catalogus_id_for_leaf_dir(leaf_dir: Path) -> str | None:
    try:
        rel = leaf_dir.resolve().relative_to(CATALOGUS_ROOT.resolve())
    except ValueError:
        return None
    parts = rel.parts
    if len(parts) != 3:
        return None
    return "/".join(parts)


def collect_leaf_index_mds(root: Path) -> list[Path]:
    """``index.md`` van uitvoeringsvormen onder ``root`` (diepte zangstuk/variant/uv)."""
    out: list[Path] = []
    if not root.is_dir():
        return out
    for path in sorted(root.rglob("index.md")):
        if not path.is_file():
            continue
        if "input" in path.parts:
            continue
        if _catalogus_id_for_leaf_dir(path.parent) is None:
            continue
        # manueel/manual slaat auto-producten over, niet het zoeken:
        # die leaves horen wél in de index (titel/id; lyrics uit .vsa e.d.).
        out.append(path)
    return out


def _lyric_sources_in_dir(leaf_dir: Path) -> list[Path]:
    """``.vsa`` / canonieke ``.mvsa`` / basis-``.mscz`` in de bladermap."""
    from score_filenames import is_print_mscz

    out: list[Path] = []
    if not leaf_dir.is_dir():
        return out
    for path in sorted(leaf_dir.iterdir()):
        if not path.is_file():
            continue
        suf = path.suffix.lower()
        if suf not in {".vsa", ".mvsa", ".mscz"}:
            continue
        name = path.name.lower()
        if name.endswith(".syl.vsa"):
            continue
        # Afgeleide notatie is geen tekstbron: ``{stam}.vsa.mvsa`` (schets uit .vsa)
        # en ``{stam}.mscz.mvsa`` (importvorm). Zie docs/catalogus-notatiebron.md.
        if name.endswith((".vsa.mvsa", ".mscz.mvsa", ".mvsa.vsa")):
            continue
        if suf == ".mscz" and is_print_mscz(path):
            continue
        if " " in path.name:
            raise SystemExit(f"bestandsnaam mag geen spaties hebben: {path.name}")
        out.append(path)
    return out


def _plain_source_rank(path: Path) -> int:
    """Lagere rank = voorkeur voor gezongen tekst (canonieke notatie vóór .mscz).

    Partituur-``.mscz`` heeft vaak foute MusicXML-syllabic; canonieke ``.mvsa`` /
    ``.vsa`` zijn dan betrouwbaarder voor zoeken. Alleen-``.mscz``-bladermappen
    blijven via rank 2 bereikbaar.
    """
    suf = path.suffix.lower()
    if suf == ".mvsa":
        return 0
    if suf == ".vsa":
        return 1
    if suf == ".mscz":
        return 2
    return 99


def _plain_for_leaf(leaf_dir: Path) -> str:
    """Beste gezongen tekst: eerst canonieke .mvsa/.vsa, anders .mscz; daarbinnen de langste."""
    best = ""
    best_rank = 99
    for source in _lyric_sources_in_dir(leaf_dir):
        rank = _plain_source_rank(source)
        if rank > best_rank:
            continue
        plain = _plain_for_source(source)
        if not plain:
            continue
        if rank < best_rank or len(plain) > len(best):
            best = plain
            best_rank = rank
    return best


def _audio_rank(name: str) -> int:
    """Lagere rank = voorkeur (mvsa → mscz/partituur → vsa → overig)."""
    n = name.lower()
    if n.endswith(".mvsa.mp3"):
        return 0
    if n.endswith(".mscz.mp3"):
        return 1
    if n.endswith(".vsa.mp3"):
        return 2
    if n.endswith(".mp3"):
        return 3
    return 99


def preferred_audio_url(leaf_dir: Path, ident: str) -> str:
    """Site-absoluut pad naar voorkeurs-``.mp3`` in de bladermap, of leeg."""
    if not leaf_dir.is_dir():
        return ""
    mp3s = [p for p in leaf_dir.iterdir() if p.is_file() and p.suffix.lower() == ".mp3"]
    if not mp3s:
        return ""
    best = sorted(mp3s, key=lambda p: (_audio_rank(p.name), p.name.lower()))[0]
    return f"/catalogus/{uiterlijk_id(ident)}/{best.name}"


def _plain_for_source(source: Path) -> str:
    lyrics = product_path_for_source(source)
    if lyrics.is_file():
        body = lyrics_body(lyrics)
        if body:
            return body
    try:
        from sync_lyrics_products import _extract_plain
    except ImportError:
        _extract_plain = None  # type: ignore
    if _extract_plain is not None:
        try:
            return _extract_plain(source)
        except Exception:  # noqa: BLE001
            return ""
    try:
        from vsa.text_export import plain_text_from_path
    except ImportError:
        return ""
    try:
        return plain_text_from_path(source)
    except Exception:  # noqa: BLE001
        return ""


MAANDEN = (
    "januari",
    "februari",
    "maart",
    "april",
    "mei",
    "juni",
    "juli",
    "augustus",
    "september",
    "oktober",
    "november",
    "december",
)
_MAAND_KORT = (
    "jan",
    "feb",
    "mrt",
    "apr",
    "mei",
    "jun",
    "jul",
    "aug",
    "sep",
    "okt",
    "nov",
    "dec",
)
_DATUM_RE = re.compile(r"^\s*(\d{1,2})\s+([a-z]+)\.?\s*$")


def datum_delen(datum: str) -> tuple[int, int] | None:
    """``14 sep`` / ``8 sept`` / ``6 december`` -> ``(dag, maand)``, anders ``None``."""
    m = _DATUM_RE.match(strip_accents(datum))
    if not m:
        return None
    dag, woord = int(m.group(1)), m.group(2)
    for nummer, (lang, kort) in enumerate(zip(MAANDEN, _MAAND_KORT), start=1):
        if woord == kort or (len(woord) >= 3 and lang.startswith(woord)):
            return (dag, nummer) if 1 <= dag <= 31 else None
    return None


def datum_zoekwoorden(datum: str) -> str:
    """Zoekwoorden bij een datum.

    ``datumMMDD`` is het merkteken waarnaar ``catalogus-zoek-kern.js`` elke
    schrijfwijze in de zoekterm omzet (``14-9``, ``14 september``).
    """
    delen = datum_delen(datum)
    if not delen:
        return datum
    dag, maand = delen
    return (
        f"datum{maand:02d}{dag:02d} {dag} {MAANDEN[maand - 1]} "
        f"{dag} {_MAAND_KORT[maand - 1]}"
    )


def _yaml_frontmatter(path: Path) -> dict:
    """Volledige YAML-frontmatter (``_fm`` leest alleen enkele regels)."""
    if yaml is None:
        raise SystemExit(
            "de Python-module yaml ontbreekt. Oplossing: draai scripts\\_ensure.cmd --vsa-tool"
        )
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    try:
        data = yaml.safe_load(text[3:end])
    except yaml.YAMLError:
        print(
            f"waarschuwing: frontmatter niet leesbaar, gelegenheid overgeslagen: {path}",
            file=sys.stderr,
        )
        return {}
    return data if isinstance(data, dict) else {}


def _gelegenheden_in_bron(path: Path) -> list[tuple[str, str]]:
    """``(naam, datum)`` uit ``gelegenheid``: tekst, mapping of lijst daarvan."""
    waarde = _yaml_frontmatter(path).get("gelegenheid")
    items = waarde if isinstance(waarde, list) else [waarde]
    out: list[tuple[str, str]] = []
    for item in items:
        if isinstance(item, dict):
            naam = str(item.get("naam") or "").strip()
            datum = str(item.get("datum") or "").strip()
        else:
            naam, datum = str(item or "").strip(), ""
        if naam:
            out.append((naam, datum))
    return out


def gelegenheden_van_variant(variant_dir: Path) -> list[tuple[str, str]]:
    """Alle gelegenheden van alle uitvoeringsvormen van één variant, zonder dubbele."""
    gezien: set[tuple[str, object]] = set()
    out: list[tuple[str, str]] = []
    for leaf_dir in sorted(p for p in variant_dir.iterdir() if p.is_dir()):
        for source in _lyric_sources_in_dir(leaf_dir):
            if source.suffix.lower() == ".mscz":
                continue
            for naam, datum in _gelegenheden_in_bron(source):
                sleutel = (strip_accents(naam), datum_delen(datum) or datum)
                if sleutel not in gezien:
                    gezien.add(sleutel)
                    out.append((naam, datum))
    return out


def aliassen_per_variant(root: Path) -> dict[str, list[str]]:
    """``zangstuk/variant`` -> alias-variant-id's (``alias_van`` op hun ``_index.md``)."""
    out: dict[str, list[str]] = {}
    for index in sorted(root.glob("*/*/_index.md")):
        doel = _fm(index).get("alias_van")
        if doel:
            alias = f"{index.parent.parent.name}/{index.parent.name}"
            out.setdefault(doel, []).append(alias)
    return out


def alias_naam(alias: str, zangstuk: str) -> str:
    """Leesbare andere naam; met zangstuk erbij als dat een ander zangstuk is."""
    alias_zangstuk, variant = alias.split("/")
    naam = section_title(variant)
    if alias_zangstuk != zangstuk:
        naam = f"{section_title(alias_zangstuk)} {naam}"
    return naam


_TOON_IN_ID_RE = re.compile(r"(?:^|-)toon-([1-8])(?:-|$)")


def _canonical_source_fm(leaf_dir: Path) -> dict[str, str]:
    """Frontmatter van de canonieke ``.mvsa``/``.vsa`` (bron van soort/toon/taal)."""
    best: tuple[int, Path] | None = None
    for source in _lyric_sources_in_dir(leaf_dir):
        rank = _plain_source_rank(source)
        if source.suffix.lower() == ".mscz":
            continue
        if best is None or rank < best[0]:
            best = (rank, source)
    return _fm(best[1]) if best else {}


def talen(waarde: str) -> list[str]:
    """``nl`` of ``[nl, ksl]`` uit de frontmatter als lijst taalcodes."""
    kaal = (waarde or "").strip().strip("[]")
    delen = (d.strip().strip("\"'").lower() for d in kaal.split(","))
    return list(dict.fromkeys(d for d in delen if d))


def soort_toon_taal(ident: str, fm: dict[str, str]) -> tuple[str, str, list[str]]:
    """``(soort, toon, taal)`` voor de zoekindex.

    ``soort`` = frontmatter ``soort`` (anders het zangstuk-id: tropaar, ektinia, ...).
    ``toon`` is een eigenschap, geen soort: frontmatter ``toon``, anders ``toon-N``
    in het variant-id; leeg als het stuk geen toon heeft (bv. cherubijnenhymne).
    """
    zangstuk, variant, _uv = ident.split("/")
    soort = (fm.get("soort") or fm.get("genre") or zangstuk).strip().lower()
    toon = (fm.get("toon") or fm.get("tone") or "").strip()
    if not re.fullmatch(r"[1-8]", toon):
        m = _TOON_IN_ID_RE.search(variant)
        toon = m.group(1) if m else ""
    taal = talen(fm.get("taal") or "")
    return soort, toon, taal


_OEFEN: dict[str, dict[str, str]] = {}


def _oefen_per_map() -> dict[str, dict[str, str]]:
    """Per uitvoeringsvorm de adressen voor de oefenspeler (uit static/oefenspeler/lijst.json).

    Adressen zijn relatief aan de site-root (``/mxl/c/..``); het zoekvenster zet het
    voorvoegsel van de tak erbij. Zonder lijst (nog niet gebouwd): geen oefenknop.
    """
    pad = REPO_ROOT / "static" / "oefenspeler" / "lijst.json"
    try:
        lijst = json.loads(pad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    uit: dict[str, dict[str, str]] = {}
    for stuk in lijst:
        if not stuk.get("map"):
            continue
        d = {"url": "/" + stuk["url"].removeprefix("../")}
        if stuk.get("translit"):
            d["translit"] = "/" + stuk["translit"].removeprefix("../")
        if stuk.get("partituur"):
            d["partituur"] = "/" + stuk["partituur"].removeprefix("../")
        if stuk.get("vsa"):
            d["vsa"] = "/oefenspeler/" + stuk["vsa"]
        uit[stuk["map"]] = d
    return uit


def _entry_for_leaf(
    leaf: Path, synonyms: dict[str, str], aliassen: dict[str, list[str]]
) -> dict | None:
    leaf_dir = leaf.parent
    ident = _catalogus_id_for_leaf_dir(leaf_dir)
    if not ident:
        return None
    zangstuk, variant, _uitvoeringsvorm = ident.split("/")
    leaf_fm = _fm(leaf)
    plain = _plain_for_leaf(leaf_dir)
    title = derived_leaf_title(ident, leaf_dir=leaf_dir)
    link = derived_leaf_link_title(ident)
    zs_title = section_title(zangstuk)
    var_title = section_title(variant)
    norm = normalize_text(
        " ".join(
            [
                title,
                link,
                zs_title,
                var_title,
                " ".join(p for p in ident.split("/") if p != INTERN_ID).replace(
                    "-", " "
                ),
                plain,
            ]
        ),
        synonyms,
    )
    soort, toon, taal = soort_toon_taal(ident, _canonical_source_fm(leaf_dir))
    andere_namen = aliassen.get(f"{zangstuk}/{variant}", [])
    gelegenheden = gelegenheden_van_variant(leaf_dir.parent)
    namen = normalize_text(
        " ".join(
            [alias.replace("/", " ").replace("-", " ") for alias in andere_namen]
            + [naam for naam, _datum in gelegenheden]
        ),
        synonyms,
    )
    datums = " ".join(datum_zoekwoorden(d) for _naam, d in gelegenheden if d)
    return {
        "id": uiterlijk_id(ident),
        "variant": zangstuk if variant == INTERN_ID else f"{zangstuk}/{variant}",
        "soort": soort,
        "toon": toon,
        "taal": taal,
        "url": f"/catalogus/{uiterlijk_id(ident)}/",
        "title": title,
        "linkTitle": link,
        "zangstukTitle": zs_title,
        "variantTitle": var_title,
        "status": leaf_fm.get("publicatiestatus") or "",
        "text": norm,
        # Andere namen, gelegenheden en datums: tellen bij het zoeken als titel.
        "namen": f"{namen} {datums}".strip(),
        "ookBekendAls": [alias_naam(a, zangstuk) for a in andere_namen],
        "gelegenheid": [
            f"{naam} ({datum})" if datum else naam for naam, datum in gelegenheden
        ],
        "incipit": " ".join(plain.split()[:12]),
        # Volledige gezongen tekst (regels zoals in .lyrics.txt) voor "Toon tekst".
        "tekst": plain,
        "audio": preferred_audio_url(leaf_dir, ident),
        **({"oefen": _OEFEN[ident]} if ident in _OEFEN else {}),
    }


def build_entries(root: Path) -> list[dict]:
    synonyms = _load_synonyms()
    by_id: dict[str, dict] = {}
    aliassen = aliassen_per_variant(CATALOGUS_ROOT)
    for leaf in collect_leaf_index_mds(root):
        entry = _entry_for_leaf(leaf, synonyms, aliassen)
        if not entry:
            continue
        by_id[entry["id"]] = entry
    return [by_id[k] for k in sorted(by_id)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bouw static/zoek/index.json")
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=DEFAULT_ROOT,
    )
    args = parser.parse_args(argv)
    root = args.root if args.root.is_absolute() else REPO_ROOT / args.root
    # Zoeken in de handleiding heeft een eigen index (brontekst, per kopje).
    import handleiding_zoekindex

    handleiding_zoekindex.main([])
    synonyms = _load_synonyms()
    _OEFEN.clear()
    _OEFEN.update(_oefen_per_map())
    entries = build_entries(root)
    payload = {
        "generated_at": datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(),
        "count": len(entries),
        # Client-side zoeken past dezelfde map toe op de zoekterm (en titel/id).
        "synonyms": synonyms,
        "entries": entries,
    }
    # atomic_write_text: Windows Errno 22 als index.json even vastzit (browser/AV).
    atomic_write_text(
        OUT_PATH,
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
    )
    print(
        f"zoek-index: {len(entries)} uitvoeringsvorm(en) -> "
        f"{OUT_PATH.relative_to(REPO_ROOT)}"
    )
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="build_zoek_index"))
