"""Oefenbestanden (.mxl en .mp3) bij ``::: vsa``-blokken."""

import subprocess
from pathlib import Path

import sync_inline_vsa as m


def test_beide_bestanden_via_vsa_met_klanken(tmp_path, monkeypatch):
    aanroepen = []

    def nep(cmd, **kwargs):
        aanroepen.append((cmd[:2], kwargs["env"]["VSA_KLANKEN_DIR"]))
        Path(cmd[-1]).write_bytes(b"x")

    monkeypatch.setattr(m, "OUT", tmp_path)
    monkeypatch.setattr(m.subprocess, "run", nep)

    m.export_oefenbestanden("abc", "Hei-li-ge God *")

    assert [a[0] for a in aanroepen] == [["vsa", "mxl"], ["vsa", "mp3"]]
    assert aanroepen[0][1] == str(m.KLANKEN_DIR)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["abc.mp3", "abc.mxl"]


def test_mislukte_mp3_laat_niets_half_achter(tmp_path, monkeypatch):
    def nep(cmd, **kwargs):
        if cmd[1] == "mp3":
            raise subprocess.CalledProcessError(1, cmd, stderr="ffmpeg niet gevonden")
        Path(cmd[-1]).write_bytes(b"x")

    monkeypatch.setattr(m, "OUT", tmp_path)
    monkeypatch.setattr(m.subprocess, "run", nep)

    try:
        m.export_oefenbestanden("abc", "Hei-li-ge God *")
    except subprocess.CalledProcessError as exc:
        assert m._reden(exc) == "ffmpeg niet gevonden"
    else:
        raise AssertionError("fout verwacht")
    assert not list(tmp_path.iterdir())


def test_blokregels_worden_yaml_kop():
    assert m.blok_als_vsa("do: G4\n# tempo: 100\n\nHei-li-ge God *") == (
        '---\ndo: "G4"\ntempo: "100"\n---\n\nHei-li-ge God *\n'
    )


def test_gewone_tekst_blijft_tekst():
    body = "refrein: @include-vsa id=abc\nHei-li-ge God *"
    assert m.blok_als_vsa(body) == body + "\n"
