"""Publish playback scores as /mxl/c/<md5>.musicxml (uncompressed XML).

De oefenspeler haalt deze bestanden op. Een enkele ASCII-bestandsnaam onder
/mxl/c/ vermijdt spaties en query-strings; de hash verandert als de bytes
veranderen. (De naam van dit script verwijst nog naar Coria; hernoemen volgt
bij het weghalen van het afspeelbestand.)

Bronnen:
- content-source/**/*.mxl (niet input/) — page-bundle .mxl
- static/mxl/** (legacy/extra, niet static/mxl/c/)
- static/vsa/mxl/** (later: vsa musicxml)
- generated/proef/content/** (proefproducten van ``scripts\\bekijk.cmd``; alleen
  namen die niet in content-source staan, anders breekt de lokale site op een
  nieuw stuk zonder officiële ``.mxl``)
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = REPO_ROOT / "data" / "coria-fp.json"
DEST_ROOT = REPO_ROOT / "static" / "mxl" / "c"
CONTENT_SOURCE = REPO_ROOT / "content-source"
PROEF_CONTENT = REPO_ROOT / "generated" / "proef" / "content"
URL_PREFIX = "mxl/c"
SUFFIXES = {".mxl", ".musicxml"}
SOURCE_TREES = (
    (REPO_ROOT / "static" / "mxl", "mxl"),
    (REPO_ROOT / "static" / "vsa" / "mxl", "vsa/mxl"),
)

# Keep in sync with .github/workflows/pages.yml (Determine deploy target).
PAGES_ROOT = "https://orthodox-ronl.github.io/bibliotheek"
RESERVED_SLUGS = frozenset(
    {
        "preview",
        "main",
        "gh-pages",
        "development",
        "bibliotheek",
        "catalogus",
        "overzichten",
        "koormappen",
        "handleiding",
        "coria",
        "css",
        "images",
        "js",
        "mxl",
        "vsa",
        "input",
    }
)


def _pages_subdir(branch: str) -> str:
    """Map onder gh-pages / github.io voor deze git-branch (leeg = site-root)."""
    branch = (branch or "").strip()
    if branch == "main":
        return ""
    if branch == "development":
        return "preview"
    slug = re.sub(r"[^a-z0-9_-]+", "-", branch.lower())
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not slug:
        raise ValueError(f"Branchnaam {branch!r} levert geen URL-slug op.")
    if slug in RESERVED_SLUGS:
        slug = f"b-{slug}"
    return slug


def _join_root(root: str, subdir: str) -> str:
    root = root.rstrip("/")
    if subdir:
        return f"{root}/{subdir}/"
    return f"{root}/"


def github_pages_base_url(branch: str) -> str:
    return _join_root(PAGES_ROOT, _pages_subdir(branch))


def _fingerprint(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()[:12]


def _payload_for_coria(path: Path) -> bytes:
    if path.suffix.lower() != ".mxl":
        return path.read_bytes()
    try:
        with zipfile.ZipFile(path) as z:
            names = [
                n
                for n in z.namelist()
                if n.endswith((".xml", ".musicxml")) and not n.startswith("META")
            ]
            if not names:
                raise ValueError(f"geen MusicXML in {path}")
            return z.read(names[0])
    except zipfile.BadZipFile:
        return path.read_bytes()


def _iter_source_files() -> list[tuple[str, Path]]:
    files: list[tuple[str, Path]] = []
    seen_keys: set[str] = set()

    def add(key: str, path: Path) -> None:
        if key in seen_keys:
            return
        seen_keys.add(key)
        files.append((key, path))

    # content-source eerst: bij dezelfde naam telt het officiële bestand.
    for tree in (CONTENT_SOURCE, PROEF_CONTENT):
        if not tree.is_dir():
            continue
        for path in sorted(tree.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUFFIXES:
                continue
            relative = path.relative_to(tree)
            if "input" in relative.parts:
                continue
            add(content_key(relative.as_posix()), path)

    for root, prefix in SOURCE_TREES:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUFFIXES:
                continue
            relative = path.relative_to(root)
            if relative.parts and relative.parts[0] == "c":
                continue
            key = f"{prefix}/{relative.as_posix()}".replace("/", "__")
            add(key, path)

    return files


def content_key(relative: str) -> str:
    """Sleutel in ``coria-fp.json`` voor een bestand onder content-source."""
    return f"mxl/{relative}".replace("/", "__")


def add_missing(
    files: list[tuple[str, Path]], *, data_file: Path, dest_root: Path
) -> int:
    """Zet ontbrekende sleutels erbij (voor ``bekijk`` terwijl de site draait).

    Bestaande sleutels blijven zoals ze zijn. Zonder ``coria-fp.json`` gebeurt
    niets: ``serve`` maakt dat bestand zelf, inclusief de proefmap.
    """
    try:
        mapping = json.loads(data_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    from cli_style import atomic_write_bytes, atomic_write_json

    added = 0
    for key, path in files:
        if key in mapping or path.suffix.lower() not in SUFFIXES:
            continue
        payload = _payload_for_coria(path)
        fp = _fingerprint(payload)
        dest_root.mkdir(parents=True, exist_ok=True)
        atomic_write_bytes(dest_root / f"{fp}.musicxml", payload)
        mapping[key] = f"{URL_PREFIX}/{fp}.musicxml"
        added += 1
    if added:
        atomic_write_json(data_file, mapping, sort_keys=True)
    return added


def remove_obsolete(dest_root: Path, keep: set[str]) -> None:
    """Verwijder alleen wat niet meer nodig is.

    Niet de hele map wissen en opnieuw vullen: draait ``serve`` ernaast, dan
    krijgt Hugo honderden wijzigingen tegelijk te verwerken.
    """
    for path in dest_root.iterdir():
        if path.name in keep:
            continue
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()


def main() -> int:
    DEST_ROOT.mkdir(parents=True, exist_ok=True)

    mapping: dict[str, str] = {}
    for key, path in _iter_source_files():
        payload = _payload_for_coria(path)
        fp = _fingerprint(payload)
        target = DEST_ROOT / f"{fp}.musicxml"
        if not target.exists():
            from cli_style import atomic_write_bytes

            atomic_write_bytes(target, payload)
        mapping[key] = f"{URL_PREFIX}/{fp}.musicxml"

    remove_obsolete(DEST_ROOT, {Path(url).name for url in mapping.values()})

    from cli_style import atomic_write_json

    atomic_write_json(DATA_FILE, mapping, sort_keys=True)
    import oefenspeler_gegevens

    n_stukken = oefenspeler_gegevens.schrijf(
        mapping, CONTENT_SOURCE.parent, DEST_ROOT.parents[1] / "oefenspeler"
    )
    print(
        f"Oefenspeler: {n_stukken} stuk(ken) in static/oefenspeler/lijst.json",
        flush=True,
    )
    print(
        f"MusicXML fingerprints: {len(mapping)} bestand(en)",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="fingerprint_coria_mxl"))
