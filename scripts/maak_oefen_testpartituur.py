"""Maak de testpartituur met uitvoeringstekens voor de oefenspeler.

Schrijft ``static/oefenspeler/voorbeeld/uitvoeringstekens.musicxml``.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import vangnet_hulp

DOEL = Path(__file__).resolve().parents[1] / "static/oefenspeler/voorbeeld/uitvoeringstekens.musicxml"
STEMMEN = [("Soprano", "C5 B4 C5 D5"), ("Alto", "G4 G4 A4 G4"),
           ("Tenor", "E4 D4 E4 F4"), ("Bass", "C3 G3 A3 G3")]


def woorden(tekst: str) -> str:
    return f'<direction placement="above"><direction-type><words>{escape(tekst)}</words></direction-type></direction>'


def dyn(naam: str) -> str:
    return f'<direction placement="above"><direction-type><dynamics><{naam}/></dynamics></direction-type></direction>'


def vork(soort: str) -> str:
    return f'<direction placement="above"><direction-type><wedge type="{soort}"/></direction-type></direction>'


def klank(attrs: str, teken: str = "", tekst: str = "") -> str:
    soort = f"<{teken}/>" if teken else f"<words>{tekst}</words>"
    return f'<direction placement="above"><direction-type>{soort}</direction-type><sound {attrs}/></direction>'


def herhaal(richting: str, keer: int = 0) -> str:
    plaats = "left" if richting == "forward" else "right"
    extra = f' times="{keer}"' if keer else ""
    return f'<barline location="{plaats}"><repeat direction="{richting}"{extra}/></barline>'


# Per maat: lettergrepen, tekens vooraan, {noot: articulaties}, achteraan.
MATEN: list[tuple[str, str, dict[int, str], str]] = [
    ("mf is ge-woon", dyn("mf"), {}, ""),
    ("p is nu zacht", dyn("p"), {}, ""),
    ("cres-cen-do hier", woorden("cresc.") + vork("crescendo"), {}, ""),
    ("steeds wat har-der", "", {}, vork("stop")),
    ("for-te en hard", dyn("f"), {}, ""),
    ("di-mi-nu-en", dyn("ff") + woorden("dim.") + vork("diminuendo"), {}, ""),
    ("do tot heel zacht", "", {}, vork("stop")),
    ("pp is heel zacht", dyn("pp"), {}, ""),
    ("ppp bij-na stil", dyn("ppp"), {}, ""),
    ("fff zo hard mag", dyn("fff"), {}, ""),
    ("kort lang met klem", dyn("mf"), {0: "<staccato/>", 1: "<tenuto/>", 2: "<accent/>", 3: "<strong-accent/>"}, ""),
    ("or-gel-punt hier", "", {3: "FERMATE"}, ""),
    ("a-dem en stop", "", {1: "<breath-mark/>", 2: "<caesura/>"}, ""),
    ("rit lang-za-mer", woorden("rit."), {}, ""),
    ("a tem-po weer", woorden("a tempo"), {}, ""),
    ("ac-ce-le-ren", woorden("accel."), {}, ""),
    ("weer in de maat", woorden("a tempo"), {}, ""),
    ("drie maal zin-gen", herhaal("forward"), {}, ""),
    ("dit ook drie keer", "", {}, herhaal("backward", 3)),
    ("bij het seg-no", klank('segno="segno"', "segno"), {}, ""),
    ("straks naar co-da", "", {}, klank('tocoda="coda"', tekst="To Coda")),
    ("nu te-rug DS", "", {}, klank('dalsegno="segno"', tekst="D.S. al Coda")),
    ("dit is co-da", klank('coda="coda"', "coda"), {3: "FERMATE"}, ""),
]


def noot(toon: str, lettergreep: str, syllabic: str, tekens: str) -> str:
    stap, octaaf = toon[0], toon[-1]
    notaties = ""
    if tekens == "FERMATE":
        notaties = "<notations><fermata/></notations>"
    elif tekens:
        notaties = f"<notations><articulations>{tekens}</articulations></notations>"
    return (f"<note><pitch><step>{stap}</step><octave>{octaaf}</octave></pitch><duration>1</duration>"
            f"<voice>1</voice><type>quarter</type>{notaties}"
            f"<lyric number=\"1\"><syllabic>{syllabic}</syllabic><text>{escape(lettergreep)}</text></lyric></note>")


def lettergrepen(regel: str) -> list[tuple[str, str]]:
    uit = []
    for woord in regel.split():
        delen = woord.split("-")
        for i, deel in enumerate(delen):
            soort = "single" if len(delen) == 1 else "begin" if i == 0 else "end" if i == len(delen) - 1 else "middle"
            uit.append((deel, soort))
    assert len(uit) == 4, regel
    return uit


def partij(nr: int, tonen: list[str]) -> str:
    maten = []
    for m, (regel, voor, art, na) in enumerate(MATEN, 1):
        # Tekens en woorden staan alleen bij de eerste partij; herhalingen overal.
        if nr > 1:
            voor = voor if "<repeat" in voor else ""
            na = na if "<repeat" in na else ""
        kop = ""
        if m == 1:
            sleutel = ("F", 4) if nr > 2 else ("G", 2)
            kop = ("<attributes><divisions>1</divisions><key><fifths>0</fifths></key>"
                   "<time><beats>4</beats><beat-type>4</beat-type></time>"
                   f"<clef><sign>{sleutel[0]}</sign><line>{sleutel[1]}</line></clef></attributes>"
                   + ('<sound tempo="90"/>' if nr == 1 else ""))
        noten = "".join(
            noot(tonen[i], lg, soort, art.get(i, ""))
            for i, (lg, soort) in enumerate(lettergrepen(regel))
        )
        streep = ""
        if m == len(MATEN):
            streep = '<barline location="right"><bar-style>light-heavy</bar-style></barline>'
        maten.append(f'<measure number="{m}">{kop}{voor}{noten}{na}{streep}</measure>')
    return f'<part id="P{nr}">' + "".join(maten) + "</part>"


def xml() -> str:
    lijst = "".join(
        f'<score-part id="P{i}"><part-name>{naam}</part-name></score-part>'
        for i, (naam, _) in enumerate(STEMMEN, 1)
    )
    partijen = "".join(partij(i, tonen.split()) for i, (_, tonen) in enumerate(STEMMEN, 1))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="4.0">'
            "<work><work-title>Test: uitvoeringstekens</work-title></work>"
            f"<part-list>{lijst}</part-list>{partijen}</score-partwise>\n")


def main() -> int:
    DOEL.write_text(xml(), encoding="utf-8", newline="\n")
    print(f"Geschreven: {DOEL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(vangnet_hulp.run(main, command="python scripts/maak_oefen_testpartituur.py"))
