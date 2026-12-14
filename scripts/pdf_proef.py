"""``pdf.cmd <pad> --proef``: snel zien hoe een ``index.md`` als PDF uitpakt.

Na het bouwen van de blad-PDF's van een ``index.md`` (gewoon, latn, cyrl,
beide) maakt dit:

* een plaatje met alle varianten naast elkaar (``generated\\proef\\<map>.png``);
* een tabel per variant: bladzijden, lettergrootte (eigen renderer) en per
  stuk het aantal systemen en de regelbreedte;
* waarschuwingen: een stuk met een andere indeling in een andere variant,
  letters kleiner dan ``MIN_LETTERS``, en een ``pdf-bijelkaar``-blad dat niet
  op één bladzijde past.

Alleen lezen en tekenen; er wordt niets in de bronnen gewijzigd.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# Letters kleiner dan dit (punten) zijn voor zangers moeilijk te lezen.
MIN_LETTERS = 10.0
_NAAM = re.compile(r"^(?P<stam>.+?)(?:\.translit-(?P<modus>[a-z]+))?\.pdf$")
ACHTERGROND = (0.30, 0.38, 0.50)  # donkerblauwgrijs: de tafel
PAPIER = (1.0, 0.97, 0.88)  # crème: de bladzijde
_RIJ_MAX_BREED = 2400  # pixels van het plaatje (breedte per rij)
_VOLGORDE = {"": 0, "latn": 1, "cyrl": 2, "beide": 3}


@dataclass
class Variant:
    naam: str
    pdf: Path
    paginas: int = 0
    letters: float | None = None
    stukken: list[dict] = field(default_factory=list)


def variantnaam(pad: Path) -> str:
    """``index.md.translit-latn.pdf`` -> ``translit-latn``; gewoon -> ``gewoon``."""
    m = _NAAM.match(pad.name)
    stam = m["stam"].removeprefix("index.md").lstrip(".") if m else pad.stem
    delen = [d for d in (stam, f"translit-{m['modus']}" if m and m["modus"] else "") if d]
    return " ".join(delen) or "gewoon"


def lettergrootte(doc) -> float | None:
    """Meest voorkomende grootte (pt) van de liedtekst (Source Sans 3)."""
    tel: Counter[float] = Counter()
    for pagina in doc:
        for blok in pagina.get_text("dict")["blocks"]:
            for regel in blok.get("lines", []):
                for span in regel["spans"]:
                    if "Source Sans" in span["font"]:
                        tel[round(span["size"], 1)] += len(span["text"].strip())
    return tel.most_common(1)[0][0] if tel else None


def varianten(md: Path, alle: bool = False) -> list[Path]:
    """De PDF's van dit blad: gewoon + translit; met ``alle`` ook weergave-*."""
    uit = []
    for p in sorted(md.parent.glob(f"{md.name}*.pdf")):
        m = _NAAM.match(p.name)
        if not m or m["stam"] != md.name and not alle:
            continue
        if m["modus"] and m["modus"] not in _VOLGORDE:
            continue  # verouderd; zie pdf-opruimen
        uit.append(p)

    def sleutel(p: Path):
        m = _NAAM.match(p.name)
        return (m["stam"] != md.name, m["stam"], _VOLGORDE.get(m["modus"] or "", 9))

    return sorted(uit, key=sleutel)


def meet(md: Path, metingen: list[dict], alle: bool = False) -> list[Variant]:
    import pymupdf

    uit = []
    for pdf in varianten(md, alle):
        v = Variant(variantnaam(pdf), pdf)
        with pymupdf.open(pdf) as doc:
            v.paginas = len(doc)
            v.letters = lettergrootte(doc)
        v.stukken = [m for m in metingen if Path(m["dest"]).resolve() == pdf.resolve()]
        uit.append(v)
    return uit


def _getal(x: float | None) -> str:
    return "-" if x is None else f"{x:.1f}".replace(".", ",")


def tabel(vs: list[Variant]) -> str:
    stukken = list(
        dict.fromkeys(s["stuk"] for v in vs for s in v.stukken)
    )
    kop = ["variant", "blz", "letters"] + [f"{i + 1}" for i in range(len(stukken))]
    rijen = [kop]
    for v in vs:
        rij = [v.naam, str(v.paginas), f"{_getal(v.letters)} pt" if v.letters else "-"]
        for stuk in stukken:
            s = next((x for x in v.stukken if x["stuk"] == stuk), None)
            if not s:
                rij.append("-")
            else:
                breed = f" @{s['breedte']:.0f}" if s["breedte"] else ""
                rij.append(f"{s['systemen']} sys{breed}")
        rijen.append(rij)
    breedtes = [max(len(r[i]) for r in rijen) for i in range(len(kop))]
    regels = ["  ".join(c.ljust(w) for c, w in zip(r, breedtes)).rstrip() for r in rijen]
    legenda = [f"  {i + 1} = {s}" for i, s in enumerate(stukken)]
    return "\n".join([*regels, "", "Stukken:", *legenda])


def waarschuwingen(vs: list[Variant], bijelkaar: bool) -> list[str]:
    w = []
    stukken = list(dict.fromkeys(s["stuk"] for v in vs for s in v.stukken))
    for stuk in stukken:
        per = {
            v.naam: next(s["systemen"] for s in v.stukken if s["stuk"] == stuk)
            for v in vs
            if any(s["stuk"] == stuk for s in v.stukken)
        }
        if len(set(per.values())) > 1:
            delen = ", ".join(f"{n}: {a}" for n, a in per.items())
            w.append(
                f"{stuk}: het aantal systemen verschilt per variant ({delen}). "
                "Oplossing: kies de indeling zelf (zie handleiding pdf)."
            )
    paginas = {v.naam: v.paginas for v in vs if not v.naam.startswith("weergave")}
    if len(set(paginas.values())) > 1:
        delen = ", ".join(f"{n}: {a}" for n, a in paginas.items())
        w.append(
            f"het aantal bladzijden verschilt per variant ({delen}). "
            "Oplossing: zet de muziek van dit blad binnen pdf-bijelkaar."
        )
    for v in vs:
        if v.letters and v.letters < MIN_LETTERS:
            w.append(
                f"{v.naam}: letters {_getal(v.letters)} pt, kleiner dan "
                f"{_getal(MIN_LETTERS)} pt. Oplossing: minder op één blad, "
                "of haal pdf-bijelkaar weg."
            )
        if bijelkaar and v.paginas > 1:
            w.append(
                f"{v.naam}: {v.paginas} bladzijden, terwijl pdf-bijelkaar er "
                "één verwacht. Oplossing: minder inhoud binnen pdf-bijelkaar."
            )
    return w


def plaatje(vs: list[Variant], doel: Path, titel: str) -> Path:
    """Alle bladzijden van alle varianten naast elkaar, met de naam erboven."""
    import pymupdf

    breed, hoog = 595.0, 842.0
    marge, kop, per_rij = 12.0, 22.0, 4
    cellen = [(v.naam, p) for v in vs for p in range(v.paginas)]
    rijen = (len(cellen) + per_rij - 1) // per_rij
    kolommen = min(per_rij, len(cellen))
    uit = pymupdf.open()
    blad = uit.new_page(
        width=kolommen * (breed + marge) + marge,
        height=rijen * (hoog + kop + marge) + marge + kop,
    )
    blad.draw_rect(blad.rect, color=None, fill=ACHTERGROND)
    blad.insert_text((marge, kop - 6), titel, fontsize=14, color=(1, 1, 1))
    bron = {v.naam: pymupdf.open(v.pdf) for v in vs}
    for i, (naam, p) in enumerate(cellen):
        x = marge + (i % per_rij) * (breed + marge)
        y = kop + marge + (i // per_rij) * (hoog + kop + marge)
        blad.insert_text(
            (x, y + 14),
            naam + (f"  (blz {p + 1})" if len(bron[naam]) > 1 else ""),
            fontsize=12,
            color=(1, 1, 1),
        )
        pagina = pymupdf.Rect(x, y + kop, x + breed, y + kop + hoog)
        # Papierkleur en rand: zo zie je waar de bladzijde ophoudt.
        blad.draw_rect(pagina, color=(0.1, 0.1, 0.1), fill=PAPIER, width=1.5)
        blad.show_pdf_page(pagina, bron[naam], p)
        blad.draw_rect(pagina, color=(0.1, 0.1, 0.1), fill=None, width=1.5)
    scale = min(1.0, _RIJ_MAX_BREED / blad.rect.width) * 1.2
    doel.parent.mkdir(parents=True, exist_ok=True)
    uit[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(doel)
    for d in bron.values():
        d.close()
    uit.close()
    return doel


def openen(pad: Path) -> None:
    """Toon het plaatje: in VS Code als tabblad, anders met het standaardprogramma."""
    code = shutil.which("code") if os.environ.get("TERM_PROGRAM") == "vscode" else None
    if code and subprocess.run([code, "-r", str(pad)], check=False).returncode == 0:
        return
    if sys.platform == "win32":
        os.startfile(pad)  # noqa: S606 - eigen bestand


def proef(md: Path, metingen: list[dict], doelmap: Path, alle: bool = False) -> Path | None:
    """Toon de tabel en waarschuwingen, schrijf het plaatje; geef het pad."""
    vs = meet(md, metingen, alle)
    if not vs:
        print(f"Geen PDF's gevonden voor {md}. Is dit een blad met muziek?")
        return None
    bijelkaar = any(s["compact"] for v in vs for s in v.stukken)
    print(f"\nProef: {md.parent.name}\n")
    print(tabel(vs))
    ws = waarschuwingen(vs, bijelkaar)
    print()
    for w in ws:
        print(f"  LET OP: {w}")
    if not ws:
        print("  Geen opvallende dingen.")
    return plaatje(vs, doelmap / f"{md.parent.name}.png", md.parent.name)
