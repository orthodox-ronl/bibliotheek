"""Tests voor de zoekindex en zoeklogica van de handleiding."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handleiding_zoekindex as hz  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
KERN = REPO / "static" / "js" / "handleiding-zoek-kern.js"


def test_anker_hugo_stijl() -> None:
    assert hz.anker("Tekst en layout") == "tekst-en-layout"
    assert hz.anker("Van mxl -> musicxml") == "van-mxl---musicxml"


def test_syntax_blijft_letterlijk_in_index() -> None:
    payload = hz.bouw_payload()
    alles = " ".join(e["tekst"] + " " + e["code"] for e in payload["entries"])
    for naald in ("@tekst", "{{< bieb", "--strict", "|:"):
        assert naald in alles, naald


def test_ankers_uniek_per_pagina() -> None:
    gezien: set[str] = set()
    for e in hz.bouw_items():
        sleutel = (e["url"], e["niveau"], e["tekst"][:40])
        assert sleutel not in gezien, e["url"]
        gezien.add(sleutel)


def test_niveau_opties_gemarkeerd() -> None:
    assert any(e["niveau"] == "opties" for e in hz.bouw_items())


@pytest.mark.skipif(shutil.which("node") is None, reason="node ontbreekt")
def test_gouden_lijst(tmp_path: Path) -> None:
    index = tmp_path / "i.json"
    index.write_text(json.dumps(hz.bouw_payload()), encoding="utf-8")
    script = tmp_path / "t.js"
    script.write_text(
        f"""
const K=require({json.dumps(str(KERN))});
const z=K.maakZoeker(require({json.dumps(str(index))}));
const out={{}};
for (const q of process.argv.slice(2)) {{
  const r=z.zoek(q);
  out[q]=r.resultaten.slice(0,5).map(x=>x.e.url);
  out["cats:"+q]=r.categorieen.map(c=>c.naam);
}}
out["shortcode:pdf"]=z.zoek("pdf",{{cat:"Shortcode"}}).resultaten.map(x=>x.e.url);
console.log(JSON.stringify(out));
""",
        encoding="utf-8",
    )
    vragen = [
        "@tekst",
        "{{< bieb",
        "{{</* bieb",
        "|:",
        "[adem]",
        "--strict",
        "score-ir",
        "opkuisen",
        "kuis",
        "uv",
        "pull request",
        "speelplan",
        "pdf",
        "coria failed to retrieve file from the url",
    ]
    res = subprocess.run(
        ["node", str(script), *vragen], capture_output=True, text=True, check=True
    )
    uit = json.loads(res.stdout)
    assert any("mvsa/naslag/#dir-tekst" in u for u in uit["@tekst"])
    assert uit["{{< bieb"] and uit["{{< bieb"] == uit["{{</* bieb"]
    assert any("speelplan" in u for u in uit["|:"])
    assert any("uitvoeraanwijzingen" in u for u in uit["[adem]"])
    assert uit["--strict"]
    assert uit["score-ir"]
    assert uit["kuis"] == uit["opkuisen"]
    assert any("begrippen/#uitvoeringsvorm" in u for u in uit["uv"])
    assert any("begrippen/#pull-request" in u for u in uit["pull request"])
    assert any("mvsa/naslag/#speelplan" in u for u in uit["speelplan"])
    for naam in ("Commando", "Bestandsformaat", "Shortcode", "Foutmelding"):
        assert naam in uit["cats:pdf"], naam
    assert uit["shortcode:pdf"]
    assert any(
        "als-het-misgaat" in u
        for u in uit["coria failed to retrieve file from the url"]
    )
    assert uit["cats:@tekst"][0] == "Directive"


@pytest.mark.skipif(shutil.which("node") is None, reason="node ontbreekt")
def test_bijzondere_spaties_en_sluitstuk(tmp_path: Path) -> None:
    index = tmp_path / "i.json"
    index.write_text(json.dumps(hz.bouw_payload()), encoding="utf-8")
    script = tmp_path / "t.js"
    script.write_text(
        f"""
const K=require({json.dumps(str(KERN))});
const z=K.maakZoeker(require({json.dumps(str(index))}));
console.log(JSON.stringify(["{{{{< bieb","{{{{<\\u00a0bieb","{{{{< bieb >}}}}","{{{{< bieb\\u200b"].map(q=>z.zoek(q).totaal)));
""",
        encoding="utf-8",
    )
    res = subprocess.run(
        ["node", str(script)], capture_output=True, text=True, check=True
    )
    aantallen = json.loads(res.stdout)
    assert min(aantallen) > 0
    # Met sluitstuk (>}}) zoek je preciezer; de andere schrijfwijzen geven hetzelfde.
    assert aantallen[0] == aantallen[1] == aantallen[3]


@pytest.mark.skipif(shutil.which("node") is None, reason="node ontbreekt")
def test_gelijkgetrokken_tekens(tmp_path: Path) -> None:
    """Spaties, krullende tekens en streepjes mogen een treffer niet in de weg zitten."""
    index = tmp_path / "i.json"
    index.write_text(json.dumps(hz.bouw_payload()), encoding="utf-8")
    script = tmp_path / "t.js"
    script.write_text(
        f"""
const K=require({json.dumps(str(KERN))});
const z=K.maakZoeker(require({json.dumps(str(index))}));
const vragen=["{{{{< b ieb","@ tekst","-- strict","[ adem ]","\\u2014strict","products\\u2014kinds mscz","\\u201cscore-ir\\u201d"];
console.log(JSON.stringify(vragen.map(q=>z.zoek(q).totaal)));
""",
        encoding="utf-8",
    )
    res = subprocess.run(
        ["node", str(script)], capture_output=True, text=True, check=True
    )
    assert min(json.loads(res.stdout)) > 0


def test_koormap_blad_noemt_alle_bieb_opties() -> None:
    """Elke optie op bieb/muziek uit de koormap-spec moet in het spiekbriefje staan."""
    import re

    spec = (REPO / "docs" / "specs" / "koormap-paginataal.md").read_text(
        encoding="utf-8"
    )
    blad = (
        REPO / "content-source" / "handleiding" / "start" / "koormap-blad.md"
    ).read_text(encoding="utf-8")
    opties = re.findall(r"^#### `(\w+)`", spec, re.M)
    opties = [o for o in opties if o in {"weergave", "uitlijning", "schrift"}]
    assert {"weergave", "uitlijning", "schrift"} <= set(opties)
    for optie in opties:
        assert f'{optie}="' in blad, f"koormap-blad mist optie {optie}"


def _frontmatter_sleutels() -> list[dict]:
    import yaml

    d = yaml.safe_load(
        (REPO / "data" / "frontmatter.yaml").read_text(encoding="utf-8")
    )
    return d["sleutels"]


def test_frontmatter_sleutels_uniek_en_in_index() -> None:
    sleutels = _frontmatter_sleutels()
    ids = [k["id"] for k in sleutels]
    assert len(ids) == len(set(ids))
    in_index = {i["sleutel"] for i in hz.bouw_items() if i["soort"] == "frontmatter"}
    assert in_index == {k["sleutel"] for k in sleutels}


def test_frontmatter_dekt_de_spec() -> None:
    """Elke sleutel met een eigen kopje in de VSA-frontmatterspec staat in data/frontmatter.yaml."""
    import re

    spec = (REPO / "docs" / "specs" / "vsa-frontmatter.md").read_text(
        encoding="utf-8"
    )
    in_spec = set(re.findall(r"^### `([\w-]+)`", spec, re.M))
    ontbreekt = in_spec - {k["sleutel"] for k in _frontmatter_sleutels()}
    assert not ontbreekt, f"niet in data/frontmatter.yaml: {sorted(ontbreekt)}"


@pytest.mark.skipif(shutil.which("node") is None, reason="node ontbreekt")
def test_zoeken_op_frontmatter_sleutel(tmp_path: Path) -> None:
    index = tmp_path / "i.json"
    index.write_text(json.dumps(hz.bouw_payload()), encoding="utf-8")
    script = tmp_path / "t.js"
    script.write_text(
        f"""
const K=require({json.dumps(str(KERN))});
const z=K.maakZoeker(require({json.dumps(str(index))}));
const out={{}};
for (const q of process.argv.slice(2)) {{
  const r=z.zoek(q);
  out[q]=[r.resultaten[0]&&r.resultaten[0].e.url, r.resultaten[0]&&r.resultaten[0].cats];
}}
console.log(JSON.stringify(out));
""",
        encoding="utf-8",
    )
    vragen = ["weergave", "weergave:", "Weergave: vsa", "`weergave:`", "publicatiestatus", "partituur.title", "manueel:"]
    uit = subprocess.run(
        ["node", str(script), *vragen], capture_output=True, text=True, check=True
    )
    res = json.loads(uit.stdout)
    pagina = "/handleiding/start/frontmatter-sleutels/"
    for q, anker in [
        ("weergave", "weergave"),
        ("weergave:", "weergave"),
        ("Weergave: vsa", "weergave"),
        ("`weergave:`", "weergave"),
        ("publicatiestatus", "publicatiestatus"),
        ("partituur.title", "partituur"),
        ("manueel:", "manueel"),
    ]:
        url, cats = res[q]
        assert url == f"{pagina}#{anker}", (q, url)
        assert "Frontmatter" in cats
