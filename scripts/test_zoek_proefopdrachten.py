"""Zoeken vindt stukken onder andere namen, op gelegenheid en op datum.

Draait ``data/zoek-proefopdrachten.yaml`` en alle alias-varianten op de echte
catalogus, met dezelfde zoekkern als de site (Node).
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from build_zoek_index import (
    CATALOGUS_ROOT,
    DEFAULT_ROOT,
    _load_synonyms,
    aliassen_per_variant,
    build_entries,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
KERN = REPO_ROOT / "static" / "js" / "catalogus-zoek-kern.js"
OPDRACHTEN = REPO_ROOT / "data" / "zoek-proefopdrachten.yaml"

pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node niet geïnstalleerd"
)

_JS = """
const data = JSON.parse(require("fs").readFileSync(0, "utf8"));
const zoek = require(process.argv[1]).createSearcher(data.entries, data.synonyms);
console.log(JSON.stringify(data.vragen.map((q) =>
  zoek.search(q).rows.filter((r) => r.complete).map((r) => r.entry.id))));
"""


@pytest.fixture(scope="module")
def entries() -> list[dict]:
    return build_entries(DEFAULT_ROOT)


def _zoek(entries: list[dict], vragen: list[str]) -> list[list[str]]:
    proc = subprocess.run(
        ["node", "-e", _JS, str(KERN)],
        input=json.dumps(
            {"entries": entries, "synonyms": _load_synonyms(), "vragen": vragen}
        ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_proefopdrachten(entries: list[dict]) -> None:
    opdrachten = yaml.safe_load(OPDRACHTEN.read_text(encoding="utf-8"))
    uitkomsten = _zoek(entries, [str(o["zoek"]) for o in opdrachten])
    fouten = []
    for opdracht, gevonden in zip(opdrachten, uitkomsten):
        for ident in opdracht["vindt"]:
            if ident not in gevonden:
                fouten.append(f"'{opdracht['zoek']}' vindt {ident} niet")
        eerste = opdracht.get("bovenaan")
        if eerste and gevonden[:1] != [eerste]:
            fouten.append(f"'{opdracht['zoek']}' zet {eerste} niet bovenaan")
    assert not fouten, "\n".join(fouten)


def test_elke_alias_naam_vindt_het_stuk(entries: list[dict]) -> None:
    aliassen = aliassen_per_variant(CATALOGUS_ROOT)
    assert aliassen
    vragen, verwacht = [], []
    for doel, namen in aliassen.items():
        ids = {e["id"] for e in entries if e["id"].startswith(f"{doel}/")}
        for alias in namen:
            vragen.append(alias.replace("/", " ").replace("-", " "))
            verwacht.append(ids)
    for vraag, ids, gevonden in zip(vragen, verwacht, _zoek(entries, vragen)):
        assert ids and ids <= set(gevonden), f"'{vraag}' vindt niet alles van {ids}"
