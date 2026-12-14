"""Oefenspeler: proefserver, proefpagina en (met node) de rekenkern."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

import oefenspeler

ROOT = Path(__file__).resolve().parents[1]


def test_server_geeft_alleen_wat_de_speler_nodig_heeft():
    assert oefenspeler.mag("/static/oefenspeler/kern.js")
    assert oefenspeler.mag("/static/inzet-klanken/salamander-grand-piano/60.mp3")
    assert oefenspeler.mag("/content-source/catalogus/a/b.vsa.mxl")
    assert not oefenspeler.mag("/content-source/input/geheim.mxl")
    assert not oefenspeler.mag("/static/oefenspeler/../../.git/config")
    assert not oefenspeler.mag("/scripts/fix.py")


def test_stukken_en_proefpagina():
    lijst = oefenspeler.stukken(ROOT)
    assert lijst and all(s["url"].endswith((".mxl", ".musicxml")) and ".translit.mxl" not in s["url"] for s in lijst)
    eerste = ROOT / "content-source" / "catalogus" / "tropaar"
    map_ = next(p.parent for p in sorted(eerste.rglob("*.mxl")))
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
        [node, "--test", str(ROOT / "tests" / "oefenspeler-kern.test.mjs")],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert klaar.returncode == 0, klaar.stdout + klaar.stderr
