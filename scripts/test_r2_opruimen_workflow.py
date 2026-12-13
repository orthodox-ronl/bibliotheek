"""De workflow R2 opruimen: wist alleen bij main of met uitdrukkelijk vinkje."""

from __future__ import annotations

from pathlib import Path

import yaml

WF = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "r2-opruimen.yml"


def _wf() -> dict:
    return yaml.safe_load(WF.read_text(encoding="utf-8"))


def test_alleen_na_geslaagde_main_publicatie_of_handmatig() -> None:
    on = _wf()[True]  # yaml leest `on` als True
    assert on["workflow_run"]["branches"] == ["main"]
    assert on["workflow_run"]["types"] == ["completed"]
    assert on["workflow_dispatch"]["inputs"]["echt_wissen"]["default"] is False
    job = _wf()["jobs"]["opruimen"]
    assert "conclusion == 'success'" in job["if"]


def test_handmatig_standaard_droog() -> None:
    tekst = WF.read_text(encoding="utf-8")
    assert "github.event_name == 'workflow_run' || inputs.echt_wissen" in tekst


def test_bouwstaat_blijft_staan() -> None:
    tekst = WF.read_text(encoding="utf-8")
    assert 'k.endswith(".pdf")' in tekst
