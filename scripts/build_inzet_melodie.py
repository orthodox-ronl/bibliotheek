"""Gegevens voor de knop Inzet bij stukken met alleen een ``.vsa``.

Stukken met een meerstemmige ``.from-ir.musicxml`` hebben dit script niet nodig.
Bij alleen een ``.vsa`` schrijft het de eerste noot van de melodie; de toonhoogte komt uit
VSA-tooling. Hier staat geen eigen VSA-logica. Alles komt in
``data/inzet-melodie.json``: een bouwresultaat voor Hugo (niet in git; geen
product voor check/fix).
Contract: docs/specs/schermpartituur.md §2.4.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from vsa.pitch_resolver import parse_pitch_string
from vsa.template_instance import midi_of
from vsa.vsa_stanzas import extract_stanza_notes
from vsa.yaml_frontmatter import parse_vsa_frontmatter_with_body_offset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogus_root import uiterlijk_pad  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
CONTENT = REPO_ROOT / "content-source"
UITVOER = REPO_ROOT / "data" / "inzet-melodie.json"
STATIC = REPO_ROOT / "static"


def melodie_bron(map_: Path) -> Path | None:
    """De ``.vsa`` als de map geen andere notatiebron heeft.

    De partituurversie van de ``.vsa`` zelf (``.vsa.from-ir.musicxml``) is
    eenstemmig en telt niet: Hugo geeft daar geen vier beginnoten uit.
    """
    if any(
        not p.name.lower().endswith(".vsa.from-ir.musicxml")
        or p.name.lower().endswith(".mvsa.from-ir.musicxml")
        for p in map_.glob("*.from-ir.musicxml")
    ):
        return None
    bronnen = [
        p
        for p in map_.iterdir()
        if p.suffix.lower() in {".vsa", ".mvsa", ".mscz"} and p.name.count(".") == 1
    ]
    if not bronnen or any(p.suffix.lower() != ".vsa" for p in bronnen):
        return None
    return sorted(bronnen)[0]


def _toon(pitch: object) -> str:
    """``stam,voorteken,octaaf``, bijv. ``B,-1,3``."""
    return f"{pitch.step},{int(pitch.alter)},{int(pitch.octave)}"


def beginnoot(bron: Path) -> dict[str, object] | None:
    tekst = bron.read_text(encoding="utf-8-sig")
    meta, _body, _offset = parse_vsa_frontmatter_with_body_offset(tekst)
    noot = next((n for regel in extract_stanza_notes(tekst) for n in regel), None)
    if noot is None:
        return None
    # Zelfde standaard-do als VSA-tooling (PitchResolver.from_metadata).
    do = parse_pitch_string(str(meta.get("do", "F4")))
    return {
        "midi": midi_of(noot.pitch),
        "noot": _toon(noot.pitch),
        "do": _toon(do),
        "mode": {"major": "majeur", "minor": "mineur"}.get(
            str(meta.get("mode", "major")), ""
        ),
    }


def main() -> int:
    uit: dict[str, dict[str, object]] = {}
    mislukt: list[str] = []
    shutil.rmtree(STATIC / "inzet", ignore_errors=True)
    for map_ in sorted(p for p in (CONTENT / "catalogus").rglob("*") if p.is_dir()):
        sleutel = uiterlijk_pad(map_.relative_to(CONTENT).as_posix())
        bron = melodie_bron(map_)
        if bron is None:
            continue
        try:
            noot = beginnoot(bron)
        except Exception as fout:  # noqa: BLE001 - een stuk zonder knop is geen bouwfout
            mislukt.append(f"{sleutel}: {fout}")
            continue
        if noot:
            uit[sleutel] = noot
    UITVOER.parent.mkdir(parents=True, exist_ok=True)
    UITVOER.write_text(json.dumps(uit, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"Inzet: {len(uit)} alleen melodie, {len(mislukt)} zonder beginnoot"
    )
    for regel in mislukt:
        print(f"  WAARSCHUWING {regel}")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="build_inzet_melodie"))
