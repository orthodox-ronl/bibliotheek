"""Gegevens voor de knop Inzet bij stukken zonder ``.from-ir.musicxml``.

Twee gevallen. Een partituur met alleen ``.mscz.mxl``: het script pakt de
MusicXML uit naar ``static/inzet/``, zodat de pagina daar S, A, T en B uit
leest. Alleen een ``.vsa``: het schrijft de eerste noot van de melodie; de
toonhoogte komt uit VSA-tooling. Hier staat geen eigen VSA-logica. Alles
komt in ``data/inzet-melodie.json``. Beide zijn bouwresultaten voor Hugo
(niet in git; geen product voor check/fix).
Contract: docs/specs/schermpartituur.md §2.4.
"""

from __future__ import annotations

import json
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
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
    """De ``.vsa`` als de map geen andere notatiebron en geen from-ir heeft."""
    if any(map_.glob("*.from-ir.musicxml")):
        return None
    bronnen = [
        p
        for p in map_.iterdir()
        if p.suffix.lower() in {".vsa", ".mvsa", ".mscz"} and p.name.count(".") == 1
    ]
    if not bronnen or any(p.suffix.lower() != ".vsa" for p in bronnen):
        return None
    return sorted(bronnen)[0]


def partituur_bron(map_: Path) -> Path | None:
    """De ``{stam}.mscz.mxl`` als de map geen from-ir heeft."""
    if any(map_.glob("*.from-ir.musicxml")):
        return None
    return next(iter(sorted(map_.glob("*.mscz.mxl"))), None)


def pak_musicxml(mxl: Path) -> bytes:
    """De partituur-XML uit een gecomprimeerde ``.mxl``."""
    with zipfile.ZipFile(mxl) as zf:
        container = ET.fromstring(zf.read("META-INF/container.xml"))
        pad = next(
            el.get("full-path")
            for el in container.iter()
            if el.tag.endswith("rootfile")
        )
        return zf.read(pad)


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
    partituren = 0
    shutil.rmtree(STATIC / "inzet", ignore_errors=True)
    for map_ in sorted(p for p in (CONTENT / "catalogus").rglob("*") if p.is_dir()):
        sleutel = uiterlijk_pad(map_.relative_to(CONTENT).as_posix())
        mxl = partituur_bron(map_)
        if mxl is not None:
            try:
                xml = pak_musicxml(mxl)
            except Exception as fout:  # noqa: BLE001
                mislukt.append(f"{sleutel}: {fout}")
                continue
            doel = STATIC / "inzet" / f"{sleutel}.musicxml"
            doel.parent.mkdir(parents=True, exist_ok=True)
            doel.write_bytes(xml)
            uit[sleutel] = {"xml": f"inzet/{sleutel}.musicxml"}
            partituren += 1
            continue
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
        f"Inzet: {partituren} uit partituur, {len(uit) - partituren} alleen melodie, "
        f"{len(mislukt)} zonder beginnoot"
    )
    for regel in mislukt:
        print(f"  WAARSCHUWING {regel}")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="build_inzet_melodie"))
