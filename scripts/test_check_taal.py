"""``check_taal``: status voor fix en invullen."""

from __future__ import annotations

from pathlib import Path

import check_taal
from check_fixlist import FIX_ORDER, STATUS_SOURCES


def test_ontbrekende_taal_krijgt_fix_cmd_en_invullen_lost_op(tmp_path: Path) -> None:
    bron = tmp_path / "lied.vsa"
    bron.write_text("---\ntitel: Proef\n---\nHeer\n", encoding="utf-8")
    status = check_taal.check_one(bron)
    assert not status.ok
    assert status.fix_cmd.startswith("scripts\\taal.cmd ")
    assert check_taal.main(["--invullen", str(bron), "-y"]) == 0
    assert check_taal.check_one(bron).ok


def test_tegenspraak_is_niet_automatisch_te_herstellen(tmp_path: Path) -> None:
    bron = tmp_path / "lied.vsa"
    bron.write_text("---\ntaal: nl\n---\n@taal nl\nГосподи\n", encoding="utf-8")
    status = check_taal.check_one(bron)
    assert not status.ok
    assert status.fix_cmd == ""


def test_taal_staat_vooraan_in_de_fixlist() -> None:
    assert FIX_ORDER[0] == "taal"
    assert ("taal", "taal-status.json", "files") in STATUS_SOURCES
