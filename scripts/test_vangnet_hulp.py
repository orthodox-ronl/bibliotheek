"""Elk startbaar script heeft het vangnet (VSA-tooling error-handling.md, F7)."""

from __future__ import annotations

from pathlib import Path

import pytest

import vangnet_hulp

SCRIPTS = Path(__file__).resolve().parent
# bieb_*.py gebruiken bieb_fs.run_handler (eigen vangnet).
STARTBAAR = sorted(
    p
    for p in SCRIPTS.glob("*.py")
    if not p.name.startswith(("test_", "bieb")) and '__name__ == "__main__"' in p.read_text(encoding="utf-8")
    and p.name != "vangnet_hulp.py"
)


@pytest.mark.parametrize("pad", STARTBAAR, ids=lambda p: p.name)
def test_startpunt_gebruikt_vangnet(pad):
    assert "vangnet_hulp.run(" in pad.read_text(encoding="utf-8")


def test_ctrl_c_zonder_traceback(capsys):
    def main():
        raise KeyboardInterrupt

    assert vangnet_hulp.run(main, command="x") == 130
    uit = capsys.readouterr().err
    assert "Afgebroken" in uit and "Traceback" not in uit


def test_onverwachte_fout_zonder_traceback(capsys):
    def main():
        raise KeyError("a")

    assert vangnet_hulp.run(main, command="x") == 1
    assert "Traceback" not in capsys.readouterr().err


def test_exitcode_en_argv_worden_doorgegeven():
    assert vangnet_hulp.run(lambda argv: len(argv), command="x", argv=["a", "b"]) == 2


def test_fout_heeft_plaats_oplossing_en_uitleg(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    tekst = vangnet_hulp.formatteer_fout(
        "TEMPLATE-GEEN-VSA", "wat", "doe dit", pad="a/b.mvsa", regel=7
    )
    regels = tekst.splitlines()
    assert regels[0].endswith("a/b.mvsa:7: TEMPLATE-GEEN-VSA") or "b.mvsa" in regels[0]
    assert "Oplossing: doe dit" in tekst
    assert "#template-geen-vsa" in tekst
