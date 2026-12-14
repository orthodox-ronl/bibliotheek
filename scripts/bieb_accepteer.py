"""Neem een partituur op in de Oefenhoek-bibliotheek.

Maakt (indien nodig) zangstuk/variant-_index.md en leaf-index.md met bieb,
kopieert of verplaatst bestanden naar de publicatiestam, en weigert formats
die niet in de bibliotheek horen.

Niet in check. Geen volledige muzikale opkuis; wel poorten (id, formaat,
vsa validate). Zie scripts/h.cmd bieb-accepteer en de handleiding
publiceren/opnemen-in-catalogus.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bieb_fs  # noqa: E402
from catalogus_root import (  # noqa: E402
    leaf_url_regel,
    CATALOGUS_ROOT,
    REPO_ROOT,
    derived_leaf_link_title,
    derived_leaf_title,
    folder,
    id_from_publication_stem,
    parse_id,
    publication_stem_from_filename,
    section_title,
    stem,
    under_alias_variant,
)
from score_filenames import is_print_mscz, is_tekstblad_md  # noqa: E402

ALLOWED_STATUS = frozenset({"voorzien", "concept", "reviewable", "productie"})
SCORE_SUFFIXES = frozenset({".mscz", ".vsa", ".mvsa"})
COMPANION_SUFFIXES = frozenset({".pdf", ".mxl"})

TEKSTBLAD_BUILD_FM = (
    "build:\n"
    "  render: never\n"
    "  list: never\n"
)


def _rel(path: Path) -> str:
    from input_paths import rel_for_log

    return rel_for_log(path, repo_root=REPO_ROOT)


def _write(path: Path, text: str, *, dry_run: bool) -> None:
    if dry_run:
        print(f"  would write {_rel(path)}", flush=True)
        return
    bieb_fs.mkdir(path.parent)
    bieb_fs.write_text(path, text)


def _fm_value(text: str, key: str) -> str | None:
    in_fm = False
    prefix = f"{key.lower()}:"
    for line in text.splitlines():
        if line.strip() == "---":
            if not in_fm:
                in_fm = True
                continue
            break
        if in_fm and line.lower().startswith(prefix):
            return line.split(":", 1)[1].strip().strip("\"'")
    return None


def default_title(ident: str) -> str:
    """Leaf-titel uit id (compat); zie ``catalogus.derived_leaf_title_from_id``."""
    from catalogus_root import derived_leaf_title_from_id

    return derived_leaf_title_from_id(ident)


def default_link_title(ident: str) -> str:
    return derived_leaf_link_title(ident)


def classify_source(path: Path) -> str:
    """Geef soort: partituur_mscz | print_mscz | vsa | mvsa | tekstblad | pdf | mxl | refuse:..."""
    if not path.is_file():
        return f"refuse:bestaat niet ({path})"
    if is_print_mscz(path):
        return "print_mscz"
    if is_tekstblad_md(path):
        return "tekstblad"
    suffix = path.suffix.lower()
    if suffix == ".mscz":
        return "partituur_mscz"
    if suffix == ".vsa":
        return "vsa"
    if suffix == ".mvsa":
        return "mvsa"
    if suffix == ".pdf":
        return "pdf"
    if suffix == ".mxl":
        # Ruwe Capella-MXL hoort via opkuisen; alleen siblings (producten) ok.
        return "mxl"
    if suffix == ".md":
        return (
            "refuse:gewone .md hoort niet als bibliotheek-bron; "
            "gebruik {stam}.tekstblad.md voor het tekstblad-spoor"
        )
    if suffix in {".musicxml", ".xml", ".cap", ".capx"}:
        return (
            "refuse:dit formaat hoort niet rechtstreeks in de bibliotheek "
            "(eerst opkuisen / normaliseren; zie handleiding partituur)"
        )
    return f"refuse:onbekende extensie {path.suffix!r}"


MSCZ_NIET_ALS_BRON = (
    "een kale .mscz is geen catalogusbron meer. "
    "Oplossing: zet hem eerst om met scripts\\import-mvsa.cmd <pad naar de .mscz> "
    "en accepteer de .mvsa; is het een handmatig blad dat bewust een .mscz "
    "blijft, geef dan --manueel mee."
)


def mscz_geweigerd(classified: list[tuple[Path, str]], *, manueel: bool) -> list[str]:
    """Foutregels voor kale .mscz zonder --manueel (print_mscz blijft toegestaan)."""
    if manueel:
        return []
    return [
        f"{_rel(src)}: {MSCZ_NIET_ALS_BRON}"
        for src, kind in classified
        if kind == "partituur_mscz"
    ]


def target_name(
    kind: str,
    ident: str,
    *,
    with_vsa: bool,
    with_mscz: bool = False,
    with_tekstblad: bool = False,
) -> str:
    stam = stem(ident)
    if kind == "partituur_mscz":
        return f"{stam}.mscz"
    if kind == "print_mscz":
        # Legacy; nieuwe bladen: {stam}.mscz + manueel/manual.
        return f"{stam}.print.mscz"
    if kind == "vsa":
        return f"{stam}.vsa"
    if kind == "mvsa":
        return f"{stam}.mvsa"
    if kind == "tekstblad":
        return f"{stam}.tekstblad.md"
    if kind == "pdf":
        if with_tekstblad:
            return f"{stam}.tekstblad.pdf"
        if with_mscz:
            return f"{stam}.mscz.pdf"
        return f"{stam}.pdf"
    if kind == "mxl":
        if with_vsa:
            return f"{stam}.vsa.mxl"
        if with_mscz:
            return f"{stam}.mscz.mxl"
        return f"{stam}.mxl"
    raise ValueError(kind)


def ensure_tekstblad_frontmatter(text: str, *, title: str) -> str:
    """Zorg voor ``build: render/list: never``; behoud bestaande frontmatter/body."""
    import re

    build_block = "build:\n  render: never\n  list: never\n"
    if not text.lstrip().startswith("---"):
        return f'---\ntitle: "{title}"\n{build_block}---\n\n{text.lstrip()}'
    parts = text.split("---", 2)
    if len(parts) < 3:
        return f'---\ntitle: "{title}"\n{build_block}---\n\n{text.lstrip()}'
    fm = parts[1]
    body = parts[2]
    if not re.search(r"(?m)^title\s*:", fm):
        fm = f'\ntitle: "{title}"' + fm
    if "render: never" not in fm:
        fm = fm.rstrip("\n") + "\n" + build_block
    return f"---{fm}---{body}"


def write_tekstblad_source(
    dest: Path,
    src: Path,
    *,
    title: str,
    move: bool,
    force: bool,
    dry_run: bool,
) -> None:
    raw = src.read_text(encoding="utf-8")
    text = ensure_tekstblad_frontmatter(raw, title=title)
    if dry_run:
        print(f"  would write {_rel(dest)} (tekstblad + frontmatter)", flush=True)
        return
    if dest.exists() and not force:
        bieb_fs.print_fail(
            f"bestaat al: {_rel(dest)}",
            oplossing="gebruik --force om te overschrijven, of kies een ander id.",
        )
        raise SystemExit(1)
    bieb_fs.mkdir(dest.parent)
    bieb_fs.write_text(dest, text)
    print(f"  wrote {_rel(dest)}", flush=True)
    if move and src.resolve() != dest.resolve():
        bieb_fs.unlink(src)
        print(f"  removed source {_rel(src)}", flush=True)


def section_index_text(title: str) -> str:
    # Lege titel (variant ``default``): dan geen title/linkTitle schrijven.
    titles = f"title: \"{title}\"\nlinkTitle: \"{title}\"\n" if title else ""
    return (
        f"---\n{titles}"
        "nav_sort: weight\npublicatiestatus: concept\n"
        "automatische_inhoud: true\n---\n"
    )


def leaf_index_text(
    ident: str,
    title: str,
    status: str,
    *,
    manueel: bool,
    link_title: str | None = None,
) -> str:
    # Canonieke schrijfvorm: manueel (lees ook manual).
    handmatig = "manueel: true\n" if manueel else ""
    link = link_title or default_link_title(ident)
    # Geen Markdown-``#``: catalogus toont al template-H1 (catalogus-titels).
    return (
        f"---\n{leaf_url_regel(ident)}"
        f"title: \"{title}\"\nlinkTitle: \"{link}\"\n"
        f"publicatiestatus: {status}\n"
        f"{handmatig}"
        "automatische_inhoud: false\n---\n\n"
        f"{{{{< bieb id=\"{ident}\" />}}}}\n"
    )


def ensure_sections(ident: str, *, dry_run: bool) -> None:
    zangstuk, variant, _uv = parse_id(ident)
    zdir = CATALOGUS_ROOT / zangstuk
    zindex = zdir / "_index.md"
    if not zindex.is_file():
        _write(zindex, section_index_text(section_title(zangstuk)), dry_run=dry_run)
        print(f"  section {_rel(zindex)}", flush=True)
    vdir = zdir / variant
    vindex = vdir / "_index.md"
    if not vindex.is_file():
        _write(vindex, section_index_text(section_title(variant)), dry_run=dry_run)
        print(f"  section {_rel(vindex)}", flush=True)


def validate_vsa(path: Path) -> list[str]:
    """Lege lijst = ok; anders foutregels."""
    try:
        proc = subprocess.run(
            ["vsa", "validate", str(path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except FileNotFoundError:
        return [
            "vsa staat niet op PATH. "
            "Oplossing: installeer vsa-tool of draai scripts\\check.cmd "
            "(bootstrap) en probeer opnieuw."
        ]
    if proc.returncode == 0:
        return []
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    detail = out or err or f"exit {proc.returncode}"
    return [
        f"{_rel(path)}: vsa validate faalde:\n{detail}\n"
        "Oplossing: herstel de VSA-fouten in dit bestand en probeer opnieuw."
    ]


def validate_mvsa(path: Path) -> list[str]:
    """Lege lijst = ok; anders foutregels."""
    try:
        proc = subprocess.run(
            ["mvsa", "validate", str(path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except FileNotFoundError:
        return [
            "mvsa staat niet op PATH. "
            "Oplossing: installeer vsa-tool of draai scripts\\check.cmd "
            "(bootstrap) en probeer opnieuw."
        ]
    if proc.returncode == 0:
        return []
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    detail = out or err or f"exit {proc.returncode}"
    return [
        f"{_rel(path)}: mvsa validate faalde:\n{detail}\n"
        "Oplossing: herstel de MVSA-fouten in dit bestand en probeer opnieuw."
    ]


def place_file(
    src: Path,
    dest: Path,
    *,
    move: bool,
    force: bool,
    dry_run: bool,
) -> None:
    if dest.exists() and not force:
        raise SystemExit(
            f"doel bestaat al: {_rel(dest)}\n"
            "Oplossing: gebruik --force om te overschrijven, of kies een ander id."
        )
    if dry_run:
        action = "move" if move else "copy"
        print(f"  would {action} {_rel(src)} -> {_rel(dest)}", flush=True)
        return
    bieb_fs.mkdir(dest.parent)
    if move:
        if dest.exists():
            bieb_fs.unlink(dest)
        bieb_fs.move(src, dest)
    else:
        bieb_fs.copy2(src, dest)
    print(f"  {'moved' if move else 'copied'} {_rel(dest)}", flush=True)


def accept(
    ident: str,
    sources: list[Path],
    *,
    title: str | None,
    status: str | None,
    stub: bool,
    move: bool,
    force: bool,
    dry_run: bool,
    skip_vsa_validate: bool,
    manueel: bool,
) -> int:
    try:
        parse_id(ident)
    except ValueError as exc:
        bieb_fs.print_fail(
            f"ongeldig catalogus-id ({exc})",
            oplossing=(
                "gebruik zangstuk/variant/uitvoeringsvorm "
                "(alleen a-z, 0-9, -, _). Bestaand id: Zoeken/"
                "catalogus; Hemelum-naslag: Id-register."
            ),
        )
        return 1

    dest_dir = folder(ident)
    if under_alias_variant(dest_dir):
        bieb_fs.print_fail(
            f"{ident} valt onder een alias-variant (daar horen geen partituren)",
            oplossing=(
                "plaats op de canonieke variant, of maak alleen "
                "alias_van op de variant-_index."
            ),
        )
        return 1

    if stub and sources:
        bieb_fs.print_fail(
            "--stub samen met bestanden mag niet",
            oplossing="laat --stub weg, of geef geen bestanden (alleen een lege leaf).",
        )
        return 1
    if not stub and not sources:
        bieb_fs.print_fail(
            "geen bestand en geen --stub",
            oplossing="geef minstens één bronbestand, of --stub voor een lege leaf.",
        )
        return 1

    classified: list[tuple[Path, str]] = []
    errors: list[str] = []
    for raw in sources:
        src = raw.expanduser().resolve()
        kind = classify_source(src)
        if kind.startswith("refuse:"):
            reason = kind.removeprefix("refuse:")
            errors.append(
                f"{_rel(src)}: {reason}. "
                "Oplossing: kies een toegestaan formaat "
                "(.mvsa, .vsa, .tekstblad.md; .mscz alleen met --manueel) of kuis eerst op."
            )
            continue
        classified.append((src, kind))

    kinds = {k for _, k in classified}
    errors.extend(mscz_geweigerd(classified, manueel=manueel))
    if "mxl" in kinds and "partituur_mscz" not in kinds and "vsa" not in kinds and "mvsa" not in kinds:
        errors.append(
            "alleen een .mxl: dat is meestal een Capella- of productbestand. "
            "Oplossing: accepteer eerst een .mscz, .vsa of .mvsa, of leg de "
            ".mxl ernaast als sibling. Ruwe Capella: zie handleiding opkuisen."
        )

    has_score = (
        bool(kinds & {"partituur_mscz", "print_mscz", "vsa", "mvsa", "tekstblad"})
        or stub
    )
    if not has_score and classified:
        errors.append(
            "geen basispartituur-.mscz, .print.mscz, .vsa, .mvsa of .tekstblad.md: "
            "de bibliotheek-leaf heeft dan niets oefenbaars. "
            "Oplossing: geef zo'n bronbestand, of gebruik --stub voor een "
            "lege placeholder."
        )

    if not skip_vsa_validate:
        for src, kind in classified:
            if kind == "vsa":
                errors.extend(validate_vsa(src))
            elif kind == "mvsa":
                errors.extend(validate_mvsa(src))

    # Publicatiestam ↔ bestandsnaam (typo-vangnet).
    expect = stem(ident)
    for src, kind in classified:
        if kind not in {
            "partituur_mscz",
            "print_mscz",
            "vsa",
            "mvsa",
            "tekstblad",
        }:
            continue
        got = publication_stem_from_filename(src.name)
        if got != expect:
            msg = (
                f"{src.name}: bestandsstam {got!r} hoort "
                f"{expect!r} te zijn (id {ident})"
            )
            if force:
                print(f"WARN: {msg} (--force: toch door)", flush=True)
            else:
                errors.append(
                    msg
                    + ". Oplossing: hernoem het bestand, corrigeer het id, "
                    "of gebruik --force."
                )

    if errors:
        for line in errors:
            print(f"FAIL: {line}", flush=True)
        if not any("Oplossing:" in line for line in errors):
            print(
                "Oplossing: herstel de FAIL-regels hierboven en probeer opnieuw.",
                flush=True,
            )
        return 1

    # Afgeleide titel (contract docs/catalogus-titels.md). --title alleen
    # overschrijven bij uitzondering; Hugo/zoek leiden verder zelf af.
    source_paths = [src for src, kind in classified if kind in {"vsa", "mvsa"}]
    if title:
        resolved_title = title
    else:
        resolved_title = derived_leaf_title(ident, source_paths=source_paths)
    resolved_link_title = derived_leaf_link_title(ident)
    if status is None:
        resolved_status = "voorzien" if stub else "reviewable"
    else:
        resolved_status = status
    if resolved_status not in ALLOWED_STATUS:
        bieb_fs.print_fail(
            f"onbekende publicatiestatus {resolved_status!r}",
            oplossing=(
                f"kies een van: {', '.join(sorted(ALLOWED_STATUS))} "
                "(bijv. --status reviewable)."
            ),
        )
        return 1
    if resolved_status == "productie" and not force:
        bieb_fs.print_fail(
            "publicatiestatus productie niet automatisch zetten",
            oplossing=(
                "kies reviewable/concept/voorzien, of --force als "
                "een beheerder productie bewust wil."
            ),
        )
        return 1

    with_vsa = "vsa" in kinds
    with_mscz = "partituur_mscz" in kinds or "print_mscz" in kinds
    with_tekstblad = "tekstblad" in kinds
    handmatig = manueel or ("print_mscz" in kinds)

    print(f"Catalogus-id: {ident}", flush=True)
    print(f"Doelmap: {_rel(dest_dir)}", flush=True)
    if dry_run:
        print("(dry-run: niets geschreven)", flush=True)

    ensure_sections(ident, dry_run=dry_run)

    if not dry_run:
        bieb_fs.mkdir(dest_dir)

    for src, kind in classified:
        name = target_name(
            kind,
            ident,
            with_vsa=with_vsa,
            with_mscz=with_mscz,
            with_tekstblad=with_tekstblad,
        )
        if " " in name:
            bieb_fs.print_fail(
                f"doelnaam mag geen spaties hebben: {name}",
                oplossing=(
                    "hernoem de bron zodat de publicatiestam geen spaties heeft, "
                    "en probeer opnieuw."
                ),
            )
            return 1
        dest = dest_dir / name
        if kind == "tekstblad":
            try:
                write_tekstblad_source(
                    dest,
                    src,
                    title=resolved_title,
                    move=move,
                    force=force,
                    dry_run=dry_run,
                )
            except SystemExit as exc:
                if isinstance(exc.code, str):
                    print(exc.code, file=sys.stderr)
                    return 1
                return int(exc.code) if isinstance(exc.code, int) else 1
            continue
        try:
            place_file(
                src,
                dest,
                move=move,
                force=force,
                dry_run=dry_run,
            )
        except SystemExit as exc:
            if isinstance(exc.code, str):
                print(exc.code, file=sys.stderr)
                return 1
            return int(exc.code) if isinstance(exc.code, int) else 1

    index_path = dest_dir / "index.md"
    if index_path.is_file() and not force and not dry_run:
        existing = index_path.read_text(encoding="utf-8")
        bieb_ok = f'bieb id="{ident}"' in existing or f"bieb id='{ident}'" in existing
        if not bieb_ok:
            bieb_fs.print_fail(
                f"bestaande {_rel(index_path)} heeft geen matching bieb id",
                oplossing=(
                    "corrigeer de shortcode, of --force om index.md "
                    "opnieuw te schrijven."
                ),
            )
            return 1
        print(f"  kept {_rel(index_path)}", flush=True)
    else:
        _write(
            index_path,
            leaf_index_text(
                ident,
                resolved_title,
                resolved_status,
                manueel=handmatig,
                link_title=resolved_link_title,
            ),
            dry_run=dry_run,
        )
        print(f"  index {_rel(index_path)} ({resolved_status})", flush=True)

    if stub and not dry_run:
        import index_md_pdf as pp

        pdf = pp.build_one(index_path, force=True)
        if pdf is None:
            bieb_fs.print_fail(
                "stub-leaf zonder index.md.pdf",
                oplossing="controleer scripts\\index_md_pdf.py (voorzien-placeholder).",
            )
            return 1
        print(f"  pdf {_rel(pdf)} (voorzien)", flush=True)

    print("OK: opgenomen in de catalogus", flush=True)
    if dry_run:
        print("(dry-run: herhaal zonder --dry-run om echt te schrijven)", flush=True)
    if "vsa" in kinds:
        print(
            "Volgende (VSA): scripts\\products.cmd --kinds vsa of check "
            "(Coria-.vsa.mxl)",
            flush=True,
        )
    if "tekstblad" in kinds:
        print(
            "Volgende (tekstblad): scripts\\products.cmd --kinds tekstblad "
            "({stam}.tekstblad.pdf), daarna commit bron + PDF",
            flush=True,
        )
    print(
        "Daarna: koormap-slot met bieb (handleiding publiceren) en "
        "scripts\\check.cmd --strict",
        flush=True,
    )
    return 0


HELP_IDENT = """\
Catalogus-id = drie delen met schuine streep, bijvoorbeeld:
  eniggeboren-zoon/default/hemelum
  zangstuk / variant / uitvoeringsvorm

Alleen kleine letters, cijfers, - en _. Geen spaties.
Bestaand id: Zoeken of de catalogus op de site.
Hemelum-naslag/reserveringen:
  content-source\\overzichten\\id-register.md
  (op de site: Bibliotheek > Id-register)

Geef je bronbestand bij voorkeur al de publicatiestam-naam
  (zangstuk-variant-uitvoeringsvorm.ext); dan leidt accepteer het id af
  en controleert of de stam bij het id past.

Ken je het id niet? Verzin het niet - vraag na bij een beheerder.
Typ daarna het id opnieuw (of Enter om te stoppen).
"""

HELP_BESTAND = """\
Geef eerst het bronbestand (pad). Geef het bij voorkeur al de naam die het
in de catalogus moet krijgen, bijvoorbeeld:

  kondak-johannes-de-theoloog-toon-2-liturgikon.vsa

Daaruit leidt accepteer het catalogus-id af en controleert of de stam klopt.
Het bestand wordt meteen gevalideerd (.vsa / .mvsa), zodat je niet eerst
een id typt voor een ongeldige bron.

Toegestaan:
  - .mscz alleen met --manueel (handmatig blad); een gewone .mscz eerst
    omzetten met scripts\\import-mvsa.cmd en dan de .mvsa accepteren
  - .vsa / .mvsa
  - bestandsnaam eindigend op .print.mscz (legacy; liever --manueel)
  - bestandsnaam eindigend op .tekstblad.md (liturgische tekst / dialoog)
  - optioneel daarna nog .pdf of .mxl in een volgende vraag

Niet toegestaan hier: ruwe Capella (.capx / alleen .mxl) - eerst opkuisen.
Gewone .md zonder .tekstblad. in de naam: hernoem naar {stam}.tekstblad.md.

Geen partituur, alleen een lege pagina reserveren? Typ: stub
Typ daarna het pad opnieuw (of Enter om te stoppen).
"""

_PUBLICATION_PATH_HINTS = (
    ".tekstblad.md",
    ".print.mscz",
    ".mscz",
    ".mvsa",
    ".vsa",
    ".pdf",
    ".mxl",
)

# Primair scorebestand bij map-scan (bestand-of-map-conventie).
_ACCEPT_PRIMARY_SUFFIXES = (
    ".mscz",
    ".vsa",
    ".mvsa",
    ".tekstblad.md",
)
_ACCEPT_PRIMARY_KINDS = frozenset(
    {"partituur_mscz", "print_mscz", "vsa", "mvsa", "tekstblad"}
)


def _looks_like_catalogus_id(value: str) -> bool:
    try:
        parse_id(value)
    except ValueError:
        return False
    return True


def _looks_like_source_path(value: str) -> bool:
    """True als CLI-token eerder een bestandspad/map is dan een catalogus-id."""
    if not value or value in {"?", "stub"}:
        return False
    if _looks_like_catalogus_id(value):
        return False
    path = Path(value).expanduser()
    if path.is_file() or path.is_dir():
        return True
    name = path.name.lower()
    return any(name.endswith(suf) for suf in _PUBLICATION_PATH_HINTS)


def expand_source_jobs(paths: list[Path]) -> list[list[Path]]:
    """Zet CLI-paden om in accept-jobs (één job = één ``accept``-aanroep).

    Een **map** → recursief primaire bronnen; elke primaire = eigen job.
    Losse **bestanden** blijven één gedeelde job (huidige semantiek: siblings
    bij hetzelfde id).
    """
    from input_paths import InputPathError, collect_cli_sources

    jobs: list[list[Path]] = []
    loose: list[Path] = []
    for raw in paths:
        p = Path(raw).expanduser()
        if p.is_dir():
            try:
                found = collect_cli_sources(p, suffixes=_ACCEPT_PRIMARY_SUFFIXES)
            except InputPathError as exc:
                raise SystemExit(f"FAIL: {exc}") from None
            for src in found:
                kind = classify_source(src)
                if kind in _ACCEPT_PRIMARY_KINDS:
                    jobs.append([src])
                else:
                    print(
                        f"OVERGESLAGEN (geen primaire bron): {_rel(src)} ({kind})",
                        flush=True,
                    )
        else:
            loose.append(p)
    if loose:
        jobs.append(loose)
    return jobs


def early_validate_sources(
    sources: list[Path],
    *,
    skip_vsa_validate: bool,
    manueel: bool = False,
) -> list[str]:
    """Format + VSA-validate vóór id-invoer. Lege lijst = ok."""
    errors: list[str] = []
    classified: list[tuple[Path, str]] = []
    for raw in sources:
        src = raw.expanduser().resolve()
        kind = classify_source(src)
        if kind.startswith("refuse:"):
            reason = kind.removeprefix("refuse:")
            errors.append(
                f"{_rel(src)}: {reason}. "
                "Oplossing: kies een toegestaan formaat "
                "(.mvsa, .vsa, .tekstblad.md; .mscz alleen met --manueel) of kuis eerst op."
            )
            continue
        classified.append((src, kind))
    kinds = {k for _, k in classified}
    errors.extend(mscz_geweigerd(classified, manueel=manueel))
    if "mxl" in kinds and not (kinds & {"partituur_mscz", "vsa", "mvsa"}):
        errors.append(
            "alleen een .mxl: dat is meestal een Capella- of productbestand. "
            "Oplossing: accepteer eerst .mscz / .vsa / .mvsa, "
            "of leg .mxl ernaast als sibling."
        )
    if not skip_vsa_validate:
        for src, kind in classified:
            if kind == "vsa":
                errors.extend(validate_vsa(src))
            elif kind == "mvsa":
                errors.extend(validate_mvsa(src))
    return errors


def primary_score_source(sources: list[Path]) -> Path | None:
    for raw in sources:
        src = raw.expanduser().resolve()
        kind = classify_source(src)
        if kind in {
            "partituur_mscz",
            "print_mscz",
            "vsa",
            "mvsa",
            "tekstblad",
        }:
            return src
    return None


def _print_help_block(text: str) -> None:
    print(flush=True)
    print(text.rstrip(), flush=True)
    print(flush=True)


def prompt_line(message: str) -> str:
    """Lees een regel van de gebruiker; EOF/leeg na strip = ''."""
    try:
        return input(message).strip()
    except EOFError:
        return ""


def prompt_until(
    message: str,
    help_text: str,
    *,
    allow_empty: bool = False,
) -> str | None:
    """Vraag tot er een waarde is. '?' toont help. Leeg + niet allow_empty = stop (None)."""
    while True:
        value = prompt_line(message)
        if value == "?":
            _print_help_block(help_text)
            continue
        if not value:
            if allow_empty:
                return ""
            print(
                "Niets ingevuld. Typ een waarde, of ? voor uitleg, "
                "of Enter opnieuw om te stoppen.",
                flush=True,
            )
            again = prompt_line(message)
            if again == "?":
                _print_help_block(help_text)
                continue
            if not again:
                return None
            return again
        return value


def resolve_ident(
    raw: str | None,
    *,
    suggested: str | None = None,
) -> str | None:
    """CLI-waarde, voorgesteld id uit bestandsstam, of interactieve vraag."""
    if raw is not None and raw.strip() and raw.strip() != "?":
        return raw.strip()
    if raw is not None and raw.strip() == "?":
        _print_help_block(HELP_IDENT)
    if suggested:
        try:
            parse_id(suggested)
        except ValueError:
            suggested = None
    if suggested:
        print(
            f"Afgeleid catalogus-id uit bestandsnaam: {suggested}",
            flush=True,
        )
        print(
            "Enter = bevestigen, of typ een ander id (? voor uitleg).",
            flush=True,
        )
        while True:
            value = prompt_until(
                f"Catalogus-id [{suggested}]: ",
                HELP_IDENT,
                allow_empty=True,
            )
            if value is None:
                return None
            if value == "":
                return suggested
            try:
                parse_id(value)
            except ValueError as exc:
                print(f"Dat id klopt niet ({exc}).", flush=True)
                continue
            return value
    print(
        "Catalogus-id ontbreekt. Typ het id, of ? voor uitleg.",
        flush=True,
    )
    while True:
        value = prompt_until(
            "Catalogus-id (zangstuk/variant/uitvoeringsvorm): ",
            HELP_IDENT,
        )
        if value is None:
            return None
        try:
            parse_id(value)
        except ValueError as exc:
            print(f"Dat id klopt niet ({exc}).", flush=True)
            print("Typ ? voor uitleg, of probeer opnieuw.", flush=True)
            continue
        return value


def _collect_extra_paths(first: Path) -> list[Path]:
    paths = [first]
    extra = prompt_until(
        "Nog een bestand (pad), of Enter om door te gaan: ",
        HELP_BESTAND,
        allow_empty=True,
    )
    while extra:
        if extra.lower() == "stub":
            print("stub kan niet samen met bestanden; genegeerd.", flush=True)
            break
        more = Path(extra).expanduser()
        if not more.is_file():
            print(f"Bestand niet gevonden: {more}", flush=True)
        else:
            paths.append(more)
        extra = prompt_until(
            "Nog een bestand (pad), of Enter om door te gaan: ",
            HELP_BESTAND,
            allow_empty=True,
        )
        if extra is None:
            break
    return paths


def resolve_bestanden_en_stub(
    bestanden: list[Path],
    *,
    stub: bool,
) -> tuple[list[Path], bool] | None:
    """Vul bestanden of stub aan (bestand eerst). None = gebruiker stopt."""
    if stub:
        return [], True
    cleaned: list[Path] = []
    for path in bestanden:
        name = str(path).strip()
        if not name or name == "?":
            continue
        cleaned.append(Path(name))
    if cleaned:
        return cleaned, False

    if any(str(p).strip() == "?" for p in bestanden):
        _print_help_block(HELP_BESTAND)
    print(
        "Bestand eerst. Typ het pad naar .mscz / .vsa / .mvsa / .tekstblad.md,",
        flush=True,
    )
    print(
        "of typ stub voor een lege leaf, of ? voor uitleg.",
        flush=True,
    )
    while True:
        value = prompt_until(
            "Bestand (pad) of stub: ",
            HELP_BESTAND,
        )
        if value is None:
            return None
        if value.lower() == "stub":
            return [], True
        path = Path(value).expanduser()
        if path.is_dir():
            return [path], False
        if not path.is_file():
            print(f"Bestand of map niet gevonden: {path}", flush=True)
            print("Typ ? voor uitleg, of een ander pad.", flush=True)
            continue
        return _collect_extra_paths(path), False


def build_parser() -> argparse.ArgumentParser:
    from cli_help import make_parser

    p = make_parser(
        prog="bieb accepteer",
        description=(
            "Neem .mscz / .vsa / .mvsa / .tekstblad.md (en optioneel PDF/MXL) op in "
            "content-source/catalogus onder een catalogus-id. "
            "Pad: één bestand óf een map (recursief primaire bronnen → batch). "
            "Zonder argumenten: eerst bestand (validatie + id uit stam), daarna id. "
            "Typ ? voor uitleg."
        ),
    )
    p.add_argument(
        "ident",
        nargs="?",
        default=None,
        help="catalogus-id óf bronbestand/map (pad mag als eerste argument)",
    )
    p.add_argument(
        "bestanden",
        nargs="*",
        type=Path,
        help="bronbestanden/mappen (of catalogus-id als tweede als het eerste een pad is)",
    )
    p.add_argument(
        "--title",
        help=(
            "uitzondering: overschrijf afgeleide leaf-titel "
            "(standaard: uit bron of id; zie docs/catalogus-titels.md)"
        ),
    )
    p.add_argument(
        "--status",
        choices=sorted(ALLOWED_STATUS),
        help="publicatiestatus (default: reviewable, of voorzien bij --stub)",
    )
    p.add_argument(
        "--stub",
        action="store_true",
        help="alleen leaf + index.md, zonder partituurbestand",
    )
    p.add_argument(
        "--move",
        action="store_true",
        help="verplaats bronbestanden (default: kopieer)",
    )
    p.add_argument(
        "--force",
        action="store_true",
        help="overschrijf bestaande doelen / herschrijf index.md",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="toon acties zonder te schrijven",
    )
    p.add_argument(
        "--skip-vsa-validate",
        action="store_true",
        help="sla vsa validate over (niet aanbevolen)",
    )
    p.add_argument(
        "--manueel",
        action="store_true",
        help="zet manueel: true (ook --manual; auto bij .print.mscz)",
    )
    p.add_argument(
        "--manual",
        action="store_true",
        dest="manueel",
        help="alias voor --manueel",
    )
    from batch_guard import add_yes_argument

    add_yes_argument(p)
    return p


def _normalize_cli_positionals(
    ident_arg: str | None,
    bestanden: list[Path],
) -> tuple[str | None, list[Path]]:
    """Accepteer ``id bestand`` of ``bestand`` (of ``bestand id``)."""
    files = list(bestanden)
    ident = ident_arg.strip() if ident_arg and ident_arg.strip() else None
    if ident == "?":
        return "?", files
    if ident and _looks_like_source_path(ident):
        files = [Path(ident)] + files
        ident = None
        # Optioneel: tweede positioneel is id i.p.v. extra bestand
        if files and len(files) >= 2:
            second = str(files[1]).strip()
            if _looks_like_catalogus_id(second):
                ident = second
                files = [files[0]] + files[2:]
    elif ident and _looks_like_catalogus_id(ident):
        pass
    elif ident and not files:
        # Ambigu token: noch bestaand pad noch id → laat resolve later falen
        pass
    return ident, files


def _accept_one_job(
    ident: str,
    bestanden: list[Path],
    *,
    title: str | None,
    status: str | None,
    stub: bool,
    move: bool,
    force: bool,
    dry_run: bool,
    skip_vsa_validate: bool,
    manueel: bool,
) -> int:
    return accept(
        ident,
        bestanden,
        title=title,
        status=status,
        stub=stub,
        move=move,
        force=force,
        dry_run=dry_run,
        skip_vsa_validate=skip_vsa_validate,
        manueel=manueel,
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ident_arg, file_args = _normalize_cli_positionals(
        args.ident, list(args.bestanden)
    )

    # 1) Bestand/map (of stub) eerst — dan vroege validatie.
    resolved = resolve_bestanden_en_stub(file_args, stub=args.stub)
    if resolved is None:
        print(
            "Gestopt: geen bestand en geen stub.\n"
            "Oplossing: geef een bronbestand of map, of --stub voor een lege leaf.",
            flush=True,
        )
        return 2
    bestanden, stub = resolved

    if stub:
        jobs: list[list[Path]] = [[]]
    else:
        try:
            jobs = expand_source_jobs(bestanden)
        except SystemExit as exc:
            code = exc.code
            return int(code) if isinstance(code, int) else 1
        if not jobs:
            bieb_fs.print_fail(
                "geen primaire bronbestanden gevonden",
                oplossing=(
                    "geef .mscz / .vsa / .mvsa / .tekstblad.md, "
                    "of een map die die bestanden bevat."
                ),
            )
            return 1

    # Batch (meerdere jobs uit map-scan): geen interactie, id uit bestandsnaam.
    if len(jobs) > 1:
        if ident_arg and _looks_like_catalogus_id(ident_arg):
            bieb_fs.print_fail(
                "catalogus-id mag niet bij een map/batch (meerdere bronnen)",
                oplossing=(
                    "laat het id weg (wordt per bestand uit de publicatiestam "
                    "afgeleid), of accepteer één bestand tegelijk."
                ),
            )
            return 1
        if args.title:
            bieb_fs.print_fail(
                "--title mag niet bij een map/batch",
                oplossing="accepteer één bestand tegelijk als je --title nodig hebt.",
            )
            return 1
        from batch_guard import confirm_batch, run_timed_batch

        kind = "bieb_accepteer"
        actie = "verplaatsen (--move)" if args.move else "kopiëren"
        if args.dry_run:
            actie = f"dry-run (zou {actie})"
        if not confirm_batch(
            kind,
            n=len(jobs),
            headline=f"{len(jobs)} primaire bronnen → catalogus",
            details=[
                f"Actie: per bestand id uit publicatiestam; bronnen {actie}",
                "Geen interactieve vragen; mislukte items komen in de eindlijst",
            ],
            yes=args.yes,
        ):
            return 2

        failed_paths: list[str] = []

        def _one(group: list[Path]) -> int:
            early = early_validate_sources(
                group,
                skip_vsa_validate=args.skip_vsa_validate,
                manueel=args.manueel,
            )
            if early:
                for line in early:
                    print(f"FAIL: {line}", flush=True)
                failed_paths.append(str(group[0]) if group else "?")
                return 1
            primary = primary_score_source(group)
            if primary is None:
                print(f"FAIL: geen primaire bron in job {group!r}", flush=True)
                failed_paths.append("?")
                return 1
            stam = publication_stem_from_filename(primary.name)
            suggested = id_from_publication_stem(stam)
            if suggested is None:
                print(
                    f"FAIL: kon geen catalogus-id afleiden uit {primary.name!r}. "
                    "Oplossing: hernoem naar publicatiestam of accepteer los.",
                    flush=True,
                )
                failed_paths.append(_rel(primary))
                return 1
            print(f"=== {_rel(primary)} → {suggested}", flush=True)
            code = _accept_one_job(
                suggested,
                group,
                title=None,
                status=args.status,
                stub=False,
                move=args.move,
                force=args.force,
                dry_run=args.dry_run,
                skip_vsa_validate=args.skip_vsa_validate,
                manueel=args.manueel,
            )
            if code != 0:
                failed_paths.append(_rel(primary))
            return code

        ok, failed, _skipped = run_timed_batch(
            kind,
            jobs,
            _one,
            label=lambda g: _rel(g[0]) if g else "?",
        )
        if failed_paths:
            print("Mislukt:", flush=True)
            for p in failed_paths:
                print(f"  - {p}", flush=True)
        print(f"Klaar: {ok} ok, {failed} mislukt.", flush=True)
        return 1 if failed else 0

    bestanden = jobs[0]

    if bestanden and not stub:
        early = early_validate_sources(
            bestanden,
            skip_vsa_validate=args.skip_vsa_validate,
            manueel=args.manueel,
        )
        if early:
            for line in early:
                print(f"FAIL: {line}", flush=True)
            if not any("Oplossing:" in line for line in early):
                print(
                    "Oplossing: herstel de bronfouten hierboven; daarna opnieuw "
                    "accepteer (geen catalogus-id nodig tot de bron klopt).",
                    flush=True,
                )
            return 1

    suggested: str | None = None
    primary = primary_score_source(bestanden) if bestanden else None
    if primary is not None:
        stam = publication_stem_from_filename(primary.name)
        suggested = id_from_publication_stem(stam)
        if suggested is None:
            print(
                f"Kon geen catalogus-id afleiden uit bestandsnaam {primary.name!r}.\n"
                "Oplossing: typ het id handmatig als zangstuk/variant/uitvoeringsvorm, "
                "of hernoem het bestand naar de publicatiestam.",
                flush=True,
            )
        elif ident_arg and _looks_like_catalogus_id(ident_arg):
            if stem(ident_arg) != stam:
                bieb_fs.print_fail(
                    f"id {ident_arg} hoort bij stam {stem(ident_arg)!r}, "
                    f"maar bestand heet {stam!r}",
                    oplossing=(
                        "hernoem het bestand, corrigeer het id, "
                        "of laat het id weg zodat accepteer het voorstelt."
                    ),
                )
                return 1

    # 2) Id (bevestigen voorgesteld, of typen bij stub / onbekende stam).
    ident = resolve_ident(
        ident_arg,
        suggested=None if stub else suggested,
    )
    if ident is None:
        print(
            "Gestopt: geen catalogus-id.\n"
            "Oplossing: geef zangstuk/variant/uitvoeringsvorm, of bevestig "
            "het voorgestelde id met Enter.",
            flush=True,
        )
        return 2

    return _accept_one_job(
        ident,
        bestanden,
        title=args.title,
        status=args.status,
        stub=stub,
        move=args.move,
        force=args.force,
        dry_run=args.dry_run,
        skip_vsa_validate=args.skip_vsa_validate,
        manueel=args.manueel,
    )


if __name__ == "__main__":
    raise SystemExit(bieb_fs.run_handler(main, sys.argv[1:], command="accepteer"))
