"""Scherm-SVG voor ``::: vsa``-blokken in ``index.md`` (koormappen, catalogus).

Hugo kent zulke blokken niet. Dit script tekent elk blok met ``vsa svg``
(dezelfde omzetting als ``pdf.cmd`` voor de blad-PDF) naar
``static/vsa/blok/<md5 van de blokinhoud>.svg``. De layout
``partials/content-met-vsa.html`` zet het plaatje op de plaats van het blok.

De plaatjes staan niet in git: ``serve``, ``build``, ``check`` en CI maken ze
vlak voor Hugo opnieuw. Een fout in een blok stopt de bouw.

Met ``--oefenen`` (serve, build, CI) komen er per blok in ``koormappen`` en
``catalogus`` ook ``<sleutel>.musicxml`` en ``<sleutel>.mp3`` bij, om te oefenen, en
``<sleutel>.inzet.json`` (beginnoot voor de knop Inzet).
Lukt dat niet, dan volgt een waarschuwing en heeft dat blok geen knoppen.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import oefenspeler
from build_inzet_melodie import beginnoot
from index_md_pdf import _INLINE_VSA_FENCE, blok_als_vsa, export_inline_vsa_svg
from sync_audio_products import KLANKEN_DIR
from sync_vsa_products import playback_vsa_for_export
from pdf_mdparse import _parse_regelbreedte
from vangnet_hulp import meld_fout

REPO = Path(__file__).resolve().parents[1]
CONTENT = REPO / "content-source"
OUT = REPO / "static" / "vsa" / "blok"


def block_key(body: str, opener: str = "") -> str:
    """Zelfde sleutel als in ``content-met-vsa.html``.

    Zonder opties achter ``::: vsa`` is dit de md5 van de blokinhoud (zoals
    altijd); met opties (``regelbreedte=``, ``uitlijning=``) komt de
    optieregel erbij, zodat dezelfde inhoud met een andere breedte een eigen
    plaatje krijgt.
    """
    tekst = body.strip()
    opties = opener.strip(" \t")
    if opties:
        tekst = f"{opties}\n{tekst}"
    return hashlib.md5(tekst.encode("utf-8")).hexdigest()


def collect_blocks(content: Path) -> dict[str, tuple[Path, str, float | None]]:
    blocks: dict[str, tuple[Path, str, float | None]] = {}
    for section in ("koormappen", "catalogus"):
        for index in sorted((content / section).rglob("index.md")):
            text = index.read_text(encoding="utf-8-sig").replace("\r", "")
            for match in _INLINE_VSA_FENCE.finditer(text):
                opener = match.group(1) or ""
                body = match.group(2).strip()
                if body:
                    blocks[block_key(body, opener)] = (
                        index,
                        body,
                        _parse_regelbreedte(opener),
                    )
    return blocks


def export_oefenbestanden(key: str, body: str) -> None:
    """``<sleutel>.musicxml`` en ``<sleutel>.mp3`` naast het plaatje zetten."""
    env = dict(os.environ)
    env["VSA_KLANKEN_DIR"] = str(KLANKEN_DIR)
    with tempfile.TemporaryDirectory() as tmp:
        bron = Path(tmp) / f"{key}.vsa"
        bron.write_text(blok_als_vsa(body), encoding="utf-8")
        playback = playback_vsa_for_export(bron)
        try:
            gemaakt = []
            for soort in ("musicxml", "mp3"):
                doel = Path(tmp) / f"{key}.{soort}"
                # Partituurversie: dezelfde route als bij stukken uit de catalogus.
                opdracht = (
                    [
                        "vsa",
                        "score-ir",
                        str(bron),
                        "-o",
                        str(Path(tmp) / "tussen.score-ir.json"),
                        "--musicxml",
                        str(doel),
                    ]
                    if soort == "musicxml"
                    else ["vsa", soort, str(playback.path), "-o", str(doel)]
                )
                subprocess.run(
                    opdracht,
                    check=True,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                )
                gemaakt.append(doel)
            for doel in gemaakt:
                shutil.copyfile(doel, OUT / doel.name)
            # Beginnoot voor de knop Inzet (eenstemmig).
            noot = beginnoot(bron)
            if noot:
                (OUT / f"{key}.inzet.json").write_text(
                    json.dumps(noot), encoding="utf-8", newline="\n"
                )
            # Streepjes voor de oefenspeler (geen ramp als dat niet lukt).
            gegevens = oefenspeler.vsa_gegevens_uit_tekst(blok_als_vsa(body), key)
            if gegevens:
                (OUT / f"{key}.json").write_text(
                    json.dumps(gegevens, ensure_ascii=False), encoding="utf-8", newline="\n"
                )
        finally:
            playback.cleanup()


def _reden(exc: Exception) -> str:
    uitvoer = getattr(exc, "stderr", "") or ""
    return uitvoer.strip() or str(exc)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Plaatjes (en oefenbestanden) voor ::: vsa-blokken.")
    ap.add_argument("--oefenen", action="store_true", help="Maak ook .musicxml en .mp3 per blok.")
    args = ap.parse_args(argv)
    blocks = collect_blocks(CONTENT)
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    failed = 0
    for key, (index, body, breedte) in blocks.items():
        with tempfile.TemporaryDirectory() as tmp:
            try:
                pages = export_inline_vsa_svg(body, Path(tmp) / f"{key}.svg", breedte)
            except Exception as exc:  # noqa: BLE001 - meld welk bestand
                where = index.relative_to(REPO).as_posix()
                meld_fout(
                    "VSA-TOOL-BESTAND",
                    f"Een ::: vsa-blok is niet te verwerken: {exc}",
                    "Corrigeer het vsa-blok in dit bestand (zie `vsa validate`) en draai het opnieuw.",
                    pad=where,
                )
                failed += 1
                continue
            for page in pages:
                shutil.copyfile(page, OUT / page.name)
        if args.oefenen:
            try:
                export_oefenbestanden(key, body)
            except Exception as exc:  # noqa: BLE001 - de site mag doorbouwen
                print(
                    f"WAARSCHUWING: geen oefenbestanden voor een ::: vsa-blok in "
                    f"{index.relative_to(REPO).as_posix()}: {_reden(exc)}\n"
                    "Oplossing: controleer het blok met `vsa validate` op dit bestand."
                )
    print(f"::: vsa-blokken: {len(blocks) - failed} van {len(blocks)} getekend")
    return 1 if failed else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="sync_inline_vsa"))
