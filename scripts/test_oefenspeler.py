"""Oefenspeler: proefserver, proefpagina en (met node) de rekenkern."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

import oefenspeler

ROOT = Path(__file__).resolve().parents[1]


def test_server_geeft_alleen_wat_de_speler_nodig_heeft():
    assert oefenspeler.mag("/static/oefenspeler/kern.js")
    assert oefenspeler.mag("/static/inzet-klanken/salamander-grand-piano/60.mp3")
    assert oefenspeler.mag("/content-source/catalogus/a/b.vsa.from-ir.musicxml")
    assert not oefenspeler.mag("/content-source/input/geheim.mxl")
    assert not oefenspeler.mag("/static/oefenspeler/../../.git/config")
    assert not oefenspeler.mag("/scripts/fix.py")


def test_stukken_en_proefpagina():
    lijst = oefenspeler.stukken(ROOT)
    assert lijst and all(s["url"].endswith((".mxl", ".musicxml")) for s in lijst)
    eerste = ROOT / "content-source" / "catalogus" / "tropaar"
    map_ = next(p.parent for p in sorted(eerste.rglob("*.from-ir.musicxml")))
    html = oefenspeler.proefpagina([map_], ROOT)
    assert "__oefenBundel" in html
    assert "<script src=" not in html and 'href="speler.css"' not in html


def test_vsa_posities_van_een_melisma_blijven_gescheiden(tmp_path):
    pytest.importorskip("vsa")
    bron = tmp_path / "a.vsa"
    bron.write_text("{-&\\red_&_}{/den_}\n", encoding="utf-8")
    grepen = oefenspeler.vsa_gegevens(bron)["lettergrepen"]
    assert [(g["t"], g["hoog"], g["lang"]) for g in grepen] == [("red", "-&\\", "_&_"), ("den", "/", "_")]


def test_kern_in_node():
    node = shutil.which("node")
    if not node:
        pytest.skip("node niet gevonden")
    klaar = subprocess.run(
        [node, "--test", str(ROOT / "tests" / "oefenspeler-kern.test.mjs"), str(ROOT / "tests" / "oefenspeler-gesplitst.test.mjs")],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert klaar.returncode == 0, klaar.stdout + klaar.stderr


def test_losse_pagina_heeft_de_speler_zonder_site_eromheen():
    html = oefenspeler.losse_pagina(ROOT)
    assert 'id="oefenspeler"' in html and 'src="speler.js"' in html and 'src="../js/inzet-kern.js"' in html
    assert "{{" not in html and "Oefenen voor zangers" not in html


def test_gegevens_voor_de_site(tmp_path):
    import oefenspeler_gegevens

    bron = tmp_path / "content-source" / "catalogus" / "tropaar" / "a" / "b"
    bron.mkdir(parents=True)
    (bron / "b.vsa").write_text("Hei-li-ge God *\n", encoding="utf-8")
    (bron / "b.vsa.from-ir.musicxml").write_text("<x/>", encoding="utf-8")
    (bron / "b.vsa.mvsa.from-ir.musicxml").write_text("<x/>", encoding="utf-8")
    (bron / "b.vsa.mvsa@sectie.from-ir.musicxml").write_text("<x/>", encoding="utf-8")
    sleutel = "mxl__catalogus__tropaar__a__b__b.vsa.mvsa.from-ir.musicxml"
    mapping = {
        sleutel: "mxl/c/aaa.musicxml",
        sleutel.replace(".vsa.mvsa.", ".vsa."): "mxl/c/bbb.musicxml",
        sleutel.replace(".mvsa.", ".mvsa@sectie."): "mxl/c/ccc.musicxml",
    }
    uit = tmp_path / "uit"
    assert oefenspeler_gegevens.schrijf(mapping, tmp_path, uit) == 1
    lijst = json.loads((uit / "lijst.json").read_text(encoding="utf-8"))
    # Meerstemmig (.mvsa) gaat voor de melodie; sectie-bestanden doen niet mee.
    assert lijst[0]["url"] == "../mxl/c/aaa.musicxml"
    assert "translit" not in lijst[0] and "partituur" not in lijst[0]


def test_plaatjes_bijwerken_vult_de_lijst_aan_nadat_de_plaatjes_er_zijn(tmp_path):
    import json

    import oefenspeler_gegevens

    uit = tmp_path / "static" / "oefenspeler"
    uit.mkdir(parents=True)
    (uit / "lijst.json").write_text(json.dumps([{"naam": "x", "url": "../u", "map": "a/b"}]), encoding="utf-8")
    assert oefenspeler_gegevens.plaatjes_bijwerken(tmp_path, uit) == 0  # nog geen plaatjes
    mapje = tmp_path / "static" / "scherm" / "catalogus" / "a" / "b"
    mapje.mkdir(parents=True)
    (mapje / "x.mvsa.eigen-notes.svg").write_text("<svg/>", encoding="utf-8")
    (mapje / "x.mvsa.eigen-notes.oefen.svg").write_text("<svg/>", encoding="utf-8")
    assert oefenspeler_gegevens.plaatjes_bijwerken(tmp_path, uit) == 1
    stuk = json.loads((uit / "lijst.json").read_text(encoding="utf-8"))[0]
    assert stuk["svg"] == "../scherm/catalogus/a/b/x.mvsa.eigen-" and stuk["oefen"] is True
