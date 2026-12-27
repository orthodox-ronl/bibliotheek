"""Contract AP3 (VSA-tooling docs/formats/afspeelpartituur.md): "mijn stem" = precies een notenbalk.

Deze test heeft de gebouwde site niet nodig: hij laadt alleen static/oefenspeler/notenbalk-svg.js
in een echte browser, met een klein plaatje dat dezelfde opbouw heeft als dat van de muziekrenderer
(twee balken, alles in g.headroom met een eigen verschuiving, tekst ertussen).
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "static" / "oefenspeler" / "notenbalk-svg.js"


def _staf(naam: str, y0: float) -> str:
    lijnen = "".join(
        f'<line class="staff" data-staff="{naam}" x1="36" y1="{y0 + 12 * i}" x2="500" y2="{y0 + 12 * i}" stroke="black"/>'
        for i in range(5)
    )
    return lijnen + f'<path class="clef" data-staff="{naam}" d="M0 0h10v10z"/>'


def _noot(stem: str, cy: float, maat: int, q: int) -> str:
    return (
        f'<g class="note voice-{stem} note" data-voice="{stem}" data-measure="{maat}" data-q="{q}" data-dq="1" '
        f'data-cx="{100 + q * 40}" data-cy="{cy}"><path class="notehead" d="M0 0h8v6z"/></g>'
    )


def _systeem(y: float) -> str:
    return (
        f'<g class="system" transform="translate(0,{y})" data-top="{y + 4}" data-bottom="{y + 280}">'
        '<g class="headroom" transform="translate(0,33.8)">'
        '<rect class="bracket" x="25" y="1" width="5" height="230" fill="#000"/>'
        + _staf("treble", 8)
        + _staf("bass", 177)
        + _noot("S", 44, 1, 0)
        + _noot("A", 56, 1, 0)
        + _noot("T", 189, 1, 0)
        + _noot("B", 213, 1, 0)
        + '<text class="lyric" x="104" y="121.8" text-anchor="middle" font-size="22">Al</text>'
        + '<line class="barline" x1="500" y1="8" x2="500" y2="225" stroke="black"/>'
        + "</g></g>"
    )


SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 640" width="600" height="640">'
    '<rect class="page" x="0" y="0" width="600" height="640" fill="white"/>'
    + _systeem(0)
    + _systeem(320)
    + "</svg>"
)

JS = """async ([svg, eigen]) => {
  await window.__oefenBalkSvg.maak(document.getElementById("balk"), {
    basis: "x.eigen-", ingebed: { "x.eigen-notes.svg": svg }, vsa: false, translit: "",
    letters: "SATB", eigen: eigen, mijn: true,
  });
  const s = document.querySelector("svg.obs");
  const zichtbaar = (el) => getComputedStyle(el).display !== "none";
  const systemen = [...s.querySelectorAll("g.system")].map((g) => ({
    balken: [...new Set([...g.querySelectorAll("line.staff")].filter(zichtbaar).map((l) => l.getAttribute("data-staff")))],
    sleutels: [...g.querySelectorAll("path.clef")].filter(zichtbaar).map((p) => p.getAttribute("data-staff")),
    stemmen: [...new Set([...g.querySelectorAll("g.note")].filter(zichtbaar).map((n) => n.getAttribute("data-voice")))],
    haak: [...g.querySelectorAll("rect.bracket")].filter(zichtbaar).length,
    y: parseFloat((/translate\\(\\s*[-\\d.]+[ ,]+([-\\d.]+)/.exec(g.getAttribute("transform")) || [0, 0])[1]),
    bar: g.querySelector("line.barline") && [g.querySelector("line.barline").getAttribute("y1"), g.querySelector("line.barline").getAttribute("y2")],
    schuif: g.querySelectorAll("g.een-balk-schuif").length,
  }));
  return { vbHoogte: parseFloat(s.getAttribute("viewBox").split(/\\s+/)[3]), systemen };
}"""


@pytest.fixture()
def pagina(browser):
    ctx = browser.new_context(viewport={"width": 900, "height": 700})
    page = ctx.new_page()
    page.set_content('<html><body style="margin:0"><div id="balk" style="width:900px"></div></body></html>')
    page.add_script_tag(path=str(SCRIPT))
    yield page
    ctx.close()


@pytest.mark.parametrize("eigen,blijft", [("S", "treble"), ("A", "treble"), ("T", "bass"), ("B", "bass")])
def test_ap3_mijn_stem_toont_precies_een_notenbalk(pagina, eigen, blijft):
    r = pagina.evaluate(JS, [SVG, eigen])
    assert len(r["systemen"]) == 2
    for s in r["systemen"]:
        assert s["balken"] == [blijft], s
        assert s["sleutels"] == [blijft], s
        assert s["stemmen"] == [eigen], s
        assert s["haak"] == 0, "de accolade hoort bij twee balken"
    assert r["vbHoogte"] < 640, "de lege ruimte moet dicht"
    assert r["systemen"][1]["y"] < 320, "het tweede systeem schuift omhoog"


def test_ap3_balk_onderaan_valt_weg_zonder_te_verschuiven(pagina):
    r = pagina.evaluate(JS, [SVG, "S"])
    assert all(s["schuif"] == 0 for s in r["systemen"])
    assert r["systemen"][0]["bar"] == ["8", "56"], "maatstreep alleen over de overgebleven balk"


def test_ap3_balk_bovenaan_valt_weg_en_de_rest_schuift_omhoog(pagina):
    r = pagina.evaluate(JS, [SVG, "B"])
    assert all(s["schuif"] == 1 for s in r["systemen"])
    y1, y2 = (float(v) for v in r["systemen"][0]["bar"])
    assert y2 - y1 == pytest.approx(48), "maatstreep even hoog als een balk"
    assert y1 < 177, "en omhoog geschoven mee met de balk"


def test_ap3_zonder_eigen_stem_op_een_van_de_balken_gebeurt_niets(pagina):
    """Een plaatje met een balk (eenstemmig of een stuk zonder de gekozen stem) blijft zoals het is."""
    een_balk = SVG.replace(_staf("bass", 177), "").replace(_noot("T", 189, 1, 0), "").replace(_noot("B", 213, 1, 0), "")
    r = pagina.evaluate(JS, [een_balk, "S"])
    assert r["vbHoogte"] == 640
    assert [s["balken"] for s in r["systemen"]] == [["treble"], ["treble"]]
