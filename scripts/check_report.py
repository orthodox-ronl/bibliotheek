"""Leesbare check-rapportage voor beheerders (korte labels, geen pad-herhaling)."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Sequence

from cli_style import count, is_verbose, note, ok, section, work

# Interne kind → korte label in de log
KIND_LABELS: dict[str, str] = {
    "meta_stale": "meta",
    "meta_missing": "meta-missing",
    "stale_pdf": "stale-pdf",
    "missing_pdf": "missing-pdf",
    "stale_mxl": "stale-mxl",
    "missing_mxl": "missing-mxl",
    "stale_svg": "stale-svg",
    "missing_svg": "missing-svg",
    "stale_mp3": "stale-mp3",
    "missing_mp3": "missing-mp3",
    "stale_lyrics": "stale-lyrics",
    "missing_lyrics": "missing-lyrics",
    "parse_error": "parse",
}

# Korte hint zonder --verbose (leeg = soort-label volstaat)
KIND_HINT: dict[str, str] = {
    "meta_stale": "foute sha256",
    "meta_missing": "meta ontbreekt of incompleet",
}

# Uitleg in gewone taal per soort: (wat is er aan de hand, wat te doen).
# Zichtbaar bij elke soort; zie handleiding "Foutmeldingen".
KIND_UITLEG: dict[str, tuple[str, str]] = {
    "meta_stale": (
        "Het product past niet meer bij zijn bron (de bron is veranderd).",
        "Maak het product opnieuw: voer het fix-commando hieronder uit.",
    ),
    "meta_missing": (
        "Bij het product ontbreekt het bijbehorende metabestand.",
        "Maak het product opnieuw: voer het fix-commando hieronder uit.",
    ),
    "stale_pdf": (
        "De pdf is ouder dan de pagina waaruit hij is gemaakt.",
        "Maak de pdf opnieuw: voer het fix-commando hieronder uit.",
    ),
    "missing_pdf": (
        "De pdf ontbreekt.",
        "Maak de pdf: voer het fix-commando hieronder uit.",
    ),
    "stale_mxl": (
        "Het MusicXML-bestand (.mxl) is ouder dan zijn bron.",
        "Maak het opnieuw: voer het fix-commando hieronder uit.",
    ),
    "missing_mxl": (
        "Het MusicXML-bestand (.mxl) ontbreekt.",
        "Maak het: voer het fix-commando hieronder uit.",
    ),
    "stale_svg": (
        "Het notenplaatje (svg) is ouder dan zijn bron.",
        "Maak het opnieuw: voer het fix-commando hieronder uit, of wacht op de CI.",
    ),
    "missing_svg": (
        "Het notenplaatje (svg) ontbreekt.",
        "Maak het: voer het fix-commando hieronder uit, of wacht op de CI.",
    ),
    "stale_mp3": (
        "De mp3 is ouder dan zijn bron.",
        "Maak hem opnieuw: voer het fix-commando hieronder uit.",
    ),
    "missing_mp3": (
        "De mp3 ontbreekt.",
        "Maak hem: voer het fix-commando hieronder uit.",
    ),
    "stale_lyrics": (
        "Het tekstbestand (lyrics) is ouder dan zijn bron.",
        "Maak het opnieuw: voer het fix-commando hieronder uit.",
    ),
    "missing_lyrics": (
        "Het tekstbestand (lyrics) ontbreekt.",
        "Maak het: voer het fix-commando hieronder uit.",
    ),
    "invalid_mxl": (
        "Het MusicXML-bestand (.mxl) voldoet niet aan het contract voor Coria.",
        "Maak het opnieuw uit zijn bron: voer het fix-commando hieronder uit.",
    ),
    "coria_source_encoding": (
        "Het MusicXML-bestand heeft zowel <source> als <encoding>; Coria kan het dan niet laden.",
        "Maak het opnieuw uit zijn bron: voer het fix-commando hieronder uit.",
    ),
    "coria_notehead": (
        "Het MusicXML-bestand bevat <notehead>; Coria kan het dan niet laden.",
        "Maak het opnieuw uit zijn bron: voer het fix-commando hieronder uit.",
    ),
    "mxl_cli_missing": (
        "Het hulpprogramma `mxl validate` is niet beschikbaar.",
        "Werk de tooling bij: voer scripts\\_ensure.cmd uit en draai check opnieuw.",
    ),
    "orphan_mp3": (
        "Deze mp3 heeft geen bron meer.",
        "Verwijder de mp3 als hij niet meer nodig is, of herstel de bron.",
    ),
    "wrong_kind": (
        "Het product is gemaakt uit een ander soort bron dan nu naast hem staat.",
        "Maak het opnieuw uit de huidige bron: voer het fix-commando hieronder uit.",
    ),
    "wrong_kind_mxl": (
        "Het oefenbestand (Coria) is gemaakt uit een ander soort bron dan nu naast hem staat.",
        "Maak het opnieuw uit de huidige bron: voer het fix-commando hieronder uit.",
    ),
    "wrong_kind_svg": (
        "Het notenplaatje is gemaakt uit een ander soort bron dan nu naast hem staat.",
        "Maak het opnieuw uit de huidige bron: voer het fix-commando hieronder uit.",
    ),
    "grens_weergave": (
        "Er staan te veel wisselbare stukken (vsa/partituur) op één blad.",
        "Verdeel het blad over meerdere bladen; overleg eerst (schermpartituur.md §2.1).",
    ),
    "missing_taal": (
        "Het taalbestand van de bron ontbreekt.",
        "Maak het: voer het fix-commando hieronder uit.",
    ),
    "taal_fout": (
        "Het taalbestand van de bron klopt niet.",
        "Corrigeer het taalbestand volgens de melding, of maak het opnieuw met het fix-commando.",
    ),
    "unused_weergave_vsa": (
        "Er staat nog een VSA-weergave (…mvsa.vsa) waar geen enkele pagina meer om vraagt.",
        "Ruim hem op: voer het fix-commando hieronder uit.",
    ),
    "template_error": (
        "De bron noemt een formule-template die niet bestaat of niet geldig is.",
        "Corrigeer of verwijder de regel `template:` in de bron (zie `vsa validate`).",
    ),
    "parse_error": (
        "Het bronbestand is niet te lezen door het programma.",
        "Open het bestand, herstel de fout (zie `vsa validate`) en draai check opnieuw.",
    ),
}

# Soorten die eerder “echt fout” zijn dan “afwerken met products/pdf”
_HARD_KINDS = frozenset({"parse_error", "parse"})


def short_kind(kind: str) -> str:
    raw = (kind or "").strip()
    if not raw:
        return "probleem"
    if raw in KIND_LABELS:
        return KIND_LABELS[raw]
    return raw.replace("_", "-")


def short_hint(kind: str, detail: str = "", *, verbose: bool = False) -> str:
    if verbose:
        return (detail or "").strip()
    if kind in KIND_HINT:
        return KIND_HINT[kind]
    if kind.startswith("stale") or kind.startswith("missing"):
        return ""
    text = (detail or "").lower()
    if "sha256" in text or "wijkt af" in text:
        return "foute sha256"
    return ""


def template_fix_cmd(fix_cmd: str) -> str:
    """Laatste pad-argument → ``{file}``; ``scripts\\products.cmd`` → ``products``."""
    text = (fix_cmd or "").strip()
    if not text:
        return text
    parts = text.split()
    for i in range(len(parts) - 1, -1, -1):
        part = parts[i].strip('"')
        lower = part.lower()
        if (
            "\\" in part
            or "/" in part
            or lower.endswith(
                (
                    ".mvsa",
                    ".vsa",
                    ".mscz",
                    ".md",
                    ".mxl",
                    ".mp3",
                    ".svg",
                    ".json",
                )
            )
        ):
            parts[i] = "{file}"
            break
    out = " ".join(parts)
    out = out.replace(r"scripts\products.cmd", "products")
    out = out.replace("scripts/products.cmd", "products")
    return out


def status_dir_label(status: Any) -> str:
    for attr in ("dir", "product", "source", "file"):
        value = getattr(status, attr, None)
        if value:
            text = str(value).replace("\\", "/").strip()
            prefix = "content-source/"
            if text.startswith(prefix):
                text = text[len(prefix) :]
            return text
    return "?"


def _primary_kind(status: Any) -> str:
    issues = getattr(status, "issues", None) or []
    if issues:
        first = issues[0]
        kind = getattr(first, "kind", None)
        if kind:
            return str(kind)
        if isinstance(first, dict) and first.get("kind"):
            return str(first["kind"])
    return "probleem"


def _primary_detail(status: Any) -> str:
    issues = getattr(status, "issues", None) or []
    if not issues:
        return ""
    first = issues[0]
    detail = getattr(first, "detail", None)
    if detail is not None:
        return str(detail)
    if isinstance(first, dict):
        return str(first.get("detail") or "")
    return ""


def _is_hard_kind(kind: str) -> bool:
    return short_kind(kind) in _HARD_KINDS or kind in _HARD_KINDS


_OBJECT_NAAM = {
    "from_ir": "Het schermpartituur-bestand (from-ir MusicXML)",
    "mxl": "Het MusicXML-bestand (.mxl)",
    "svg": "Het notenplaatje (svg)",
    "mp3": "De mp3",
    "lyrics": "Het tekstbestand (lyrics)",
    "mscz": "Het MuseScore-bestand (.mscz)",
    "mvsa": "Het afgeleide mvsa-bestand",
    "weergave_vsa": "De VSA-weergave (…mvsa.vsa) die een pagina vraagt",
    "sectie_from_ir": "Het schermpartituur-bestand van een @sectie",
    "sectie_svg": "Het notenplaatje van een @sectie",
    "sectie_translit_svg": "Het transliteratie-notenplaatje van een @sectie",
}


def _uitleg_uit_patroon(kind: str) -> tuple[str, str] | None:
    """stale_/missing_/unstamped_ + product → uitleg in gewone taal."""
    soort, _, rest = (kind or "").partition("_")
    naam = _OBJECT_NAAM.get(rest)
    if not naam:
        return None
    herstel = "voer het fix-commando hieronder uit."
    if soort == "stale":
        return (f"{naam} is ouder dan zijn bron.", f"Maak het opnieuw: {herstel}")
    if soort == "missing":
        return (f"{naam} ontbreekt.", f"Maak het: {herstel}")
    if soort == "unstamped":
        return (
            f"{naam} mist de herkomststempel (waaruit blijkt bij welke bron het hoort).",
            f"Maak het opnieuw: {herstel}",
        )
    return None


def _uitleg(kind: str) -> None:
    """Twee regels gewone taal onder het label van een soort."""
    tekst = KIND_UITLEG.get(kind) or _uitleg_uit_patroon(kind)
    if tekst:
        note(f"  Wat: {tekst[0]}")
        note(f"  Oplossing: {tekst[1]}")


def print_check_findings(
    *,
    headline: str,
    what: str,
    bad: Sequence[Any],
    fix_page: str | None = None,
    verbose: bool | None = None,
    max_dirs: int = 40,
) -> None:
    """Headline + wat er getest wordt + paden per soort + één fix-sjabloon."""
    show = is_verbose() if verbose is None else bool(verbose)
    if bad:
        work(headline)
        section(what)
        count(len(bad), "niet-in-orde", role="work")
    else:
        ok(headline)
        return

    groups: dict[str, list[Any]] = defaultdict(list)
    for status in bad:
        groups[_primary_kind(status)].append(status)

    for kind, items in groups.items():
        label = short_kind(kind)
        hint = short_hint(kind, _primary_detail(items[0]), verbose=False)
        tag = f"{label}  {hint}" if hint else label
        role = "hard" if _is_hard_kind(kind) else "work"
        count(len(items), tag, role=role)
        _uitleg(kind)
        shown = items[:max_dirs]
        for status in shown:
            print(f"  {status_dir_label(status)}", flush=True)
            if show:
                for issue in getattr(status, "issues", None) or []:
                    kind_i = getattr(issue, "kind", "") or ""
                    file_i = getattr(issue, "file", "") or ""
                    detail_i = getattr(issue, "detail", "") or ""
                    print(
                        f"    - [{kind_i}] {file_i}: {detail_i}",
                        flush=True,
                    )
                fix = getattr(status, "fix_cmd", "") or ""
                if fix:
                    note(f"    fix: {fix}")
        if len(items) > max_dirs:
            note(f"  … en {len(items) - max_dirs} meer")
        if not show:
            fix = getattr(items[0], "fix_cmd", "") or ""
            if fix:
                note(f"  fix: `{template_fix_cmd(fix)}`")

    if fix_page:
        page = str(fix_page).lstrip("/").replace("/", "\\")
        if not page.lower().startswith("handleiding"):
            page = str(fix_page).lstrip("/")
        note(f"Zie: {page}")


def print_path_problems(
    *,
    headline: str,
    what: str,
    bad_rows: Sequence[tuple[str, str, str]],
    fix_template: str,
    fix_page: str | None = None,
    max_dirs: int = 40,
) -> None:
    """Voor checks zonder Status-object (pad, soort, detail)."""
    if bad_rows:
        work(headline)
        section(what)
        count(len(bad_rows), "niet-in-orde", role="work")
    else:
        ok(headline)
        return
    groups: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for row in bad_rows:
        groups[row[1]].append(row)
    for kind, rows in groups.items():
        label = short_kind(kind)
        hint = short_hint(kind, rows[0][2], verbose=False)
        tag = f"{label}  {hint}" if hint else label
        role = "hard" if _is_hard_kind(kind) else "work"
        count(len(rows), tag, role=role)
        _uitleg(kind)
        for path, _k, _d in rows[:max_dirs]:
            print(f"  {path}", flush=True)
        if len(rows) > max_dirs:
            note(f"  … en {len(rows) - max_dirs} meer")
        note(f"  fix: `{fix_template}`")
    if fix_page:
        note(f"Zie: {str(fix_page).lstrip('/')}")
