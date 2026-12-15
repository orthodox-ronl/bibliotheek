#!/usr/bin/env python3
"""Proefserver voor de oefenspeler (static/oefenspeler/), los van Hugo.

Leest alleen; schrijft niets in de repository, behalve met ``--proefpagina``
(dan precies dat ene bestand). Gebruik::

    python scripts/oefenspeler.py                  # http://127.0.0.1:18733/
    python scripts/oefenspeler.py --port 18740
    python scripts/oefenspeler.py --proefpagina proef.html MAP [MAP ...]

``--proefpagina`` maakt een enkel HTML-bestand met de speler, de piano en de
MusicXML-bestanden uit de opgegeven mappen; dat werkt zonder server.
Plan: docs/plan-oefenspeler.md.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.sax.saxutils import unescape

ROOT = Path(__file__).resolve().parents[1]
SPELER = "static/oefenspeler"
ONDERDEEL_HTML = "layouts/partials/oefenspeler-body.html"  # ook de sitepagina gebruikt dit
POORT = 18733  # niet 1313 (beheerder) en niet 18732 (serve)
ONDERDELEN = [
    "static/js/inzet-kern.js",
    f"{SPELER}/kern.js",
    f"{SPELER}/tekens.js",
    f"{SPELER}/notenbalk.js",
    f"{SPELER}/notenbalk-svg.js",
    f"{SPELER}/klank.js",
    f"{SPELER}/speler.js",
]


def losse_pagina(root: Path = ROOT) -> str:
    """De speler als losse pagina, zonder site eromheen (voor de proefserver).

    Op de site zit dezelfde HTML in de pagina /oefenspeler/ (met de gewone
    navigatiebalk); hier staat er alleen een kopje boven.
    """
    body = (root / ONDERDEEL_HTML).read_text(encoding="utf-8")
    body = re.sub(r"\A\{\{-.*?-\}\}\s*", "", body, flags=re.S)
    scripts = "\n".join(
        f'<script src="{"../js/inzet-kern.js" if o.endswith("inzet-kern.js") else o.rsplit("/", 1)[1]}"></script>'
        for o in ONDERDELEN
    )
    return (
        '<!doctype html>\n<html lang="nl">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="robots" content="noindex">\n<title>Oefenspeler (proef)</title>\n'
        '<link rel="icon" href="data:,">\n<link rel="stylesheet" href="speler.css">\n'
        "<style>body { margin: 0; font: 16px/1.4 system-ui, sans-serif; color: #222; background: #fff; }"
        " #oefenspeler { padding: 10px 12px 40px; }</style>\n</head>\n<body>\n"
        f"<h1 style=\"font-size:16px;margin:10px 12px 0\">Oefenspeler (proefserver)</h1>\n{body}\n{scripts}\n</body>\n</html>\n"
    )


def naam_van(pad: Path, root: Path = ROOT) -> str:
    """``tropaar / x / hemelum (vsa.mvsa)`` uit het pad."""
    rel = pad.relative_to(root)
    delen = [d for d in rel.parts[:-1] if d not in ("content-source", "catalogus")]
    soort = pad.name.split(".", 1)[1] if "." in pad.name else ""
    for eind in (".from-ir.musicxml", ".musicxml", ".mxl"):
        soort = soort.removesuffix(eind)
    soort = soort.removesuffix("mxl").strip(".").replace(".", ", ")
    return " / ".join(delen) + (f" ({soort})" if soort else "")


def _rang(pad: Path) -> int:
    """Welke partituurversie gaat voor: ``.mvsa``, dan ``.mscz``, dan alleen ``.vsa``."""
    naam = pad.name
    if ".mvsa" in naam:
        return 0
    if ".mscz" in naam:
        return 1
    return 2


def kies_bestanden(paden: list[Path]) -> list[Path]:
    """Per map (uitvoeringsvorm) de partituurversie: ``.mvsa`` gaat voor ``.vsa``.

    Zonder partituurversie (eigen bestanden, voorbeelden): alle MusicXML.
    Sectie-bestanden (``@``) zijn voor Inzet en horen niet in de speler.
    """
    per_map: dict[Path, list[Path]] = {}
    for p in sorted(paden):
        if ".translit." not in p.name and "@" not in p.name:
            per_map.setdefault(p.parent, []).append(p)
    uit: list[Path] = []
    for groep in per_map.values():
        van_ir = [p for p in groep if p.name.endswith(".from-ir.musicxml")]
        if van_ir:
            beste = min(_rang(p) for p in van_ir)
            uit.extend(p for p in van_ir if _rang(p) == beste)
        else:
            uit.extend(groep)
    return uit


def vsa_bron(pad: Path) -> Path | None:
    """De ``.vsa`` waar dit MusicXML-bestand bij hoort, als die er is."""
    kandidaten = sorted(pad.parent.glob("*.vsa"))
    return kandidaten[0] if len(kandidaten) == 1 else None


def vsa_gegevens(pad: Path) -> dict[str, object] | None:
    """Lettergrepen met VSA-tekens en omschrijving, gelezen met VSA-tooling."""
    return vsa_gegevens_uit_tekst(pad.read_text(encoding="utf-8-sig"), str(pad))


def vsa_gegevens_uit_tekst(tekst: str, naam: str = "") -> dict[str, object] | None:
    """Zelfde als ``vsa_gegevens``, voor VSA-tekst die niet in een bestand staat."""
    try:
        from vsa.ast import ScopeNode, TextNode
        from vsa.parser import Parser
        from vsa.transliterate import transliterate_document
    except ImportError:
        return None
    tekst = re.sub(r"\A---\r?\n.*?\r?\n---\r?\n", "", tekst, flags=re.S)
    try:
        doc = Parser(tekst).parse()
        omgezet = [transliterate_document(doc, m).nodes for m in ("cyrl", "latn")]
    except Exception as fout:  # een kapotte bron mag de speler niet stoppen
        print(f"{naam}: geen VSA in de speler ({fout})", file=sys.stderr)
        return None
    grepen: list[dict[str, object]] = []
    los = True  # staat er witruimte of een streepje voor de volgende tekst?
    for i, node in enumerate(doc.nodes):
        if not isinstance(node, (TextNode, ScopeNode)):
            continue
        ander = next((n[i].text for n in omgezet if n[i].text != node.text), "")
        delen = re.split(r"(\s+|-)", node.text)
        om = re.split(r"(\s+|-)", ander)
        om = om if len(om) == len(delen) else [""] * len(delen)
        for k, deel in enumerate(delen):
            if k % 2:  # scheiding
                if grepen:
                    grepen[-1]["woordverder"] = deel == "-"
                    if "\n" in deel:
                        grepen[-1]["regeleind"] = True
                los = True
                continue
            if not re.search(r"\w", deel):
                continue  # leestekens, // en dergelijke
            if grepen and not los:
                grepen[-1]["woordverder"] = True
            scope = isinstance(node, ScopeNode)
            grepen.append({
                "t": deel,
                "om": om[k],
                "hoog": "&".join(node.height_modifier) if scope else "",
                "lang": "&".join(node.length_modifier) if scope else "",
                "woordverder": False,
                "regeleind": False,
            })
            los = False
    return {"lettergrepen": grepen} if grepen else None


def stukken(root: Path = ROOT) -> list[dict[str, str]]:
    """Eerst de oefenvoorbeelden, dan elke uitvoeringsvorm uit de catalogus.

    De partituurversie (``.from-ir.musicxml``) is het stuk; transliteratie
    staat daarin als tweede tekstlaag.
    """
    vast = root / SPELER / "stukken.json"
    uit: list[dict[str, str]] = json.loads(vast.read_text(encoding="utf-8")) if vast.is_file() else []
    bron = root / "content-source" / "catalogus"
    gekozen = kies_bestanden(list(bron.rglob("*.from-ir.musicxml")))
    per_map = [p.parent for p in gekozen]
    for p in gekozen:
        naam = naam_van(p, root)
        if per_map.count(p.parent) == 1:
            naam = naam.split(" (")[0]
        stuk = {"naam": naam, "url": "/" + quote(p.relative_to(root).as_posix())}
        vsa = vsa_bron(p)
        if vsa:
            stuk["vsa"] = "/" + quote(vsa.relative_to(root).as_posix()) + ".json"
        uit.append(stuk)
    return uit


def mag(pad: str) -> bool:
    """Alleen de speler, de klanken, inzet-kern.js en MusicXML uit de catalogus."""
    if ".." in pad or "\\" in pad:
        return False
    if pad.startswith((f"/{SPELER}/", "/static/inzet-klanken/")):
        return True
    if pad == "/static/js/inzet-kern.js":
        return True
    return pad.startswith("/content-source/catalogus/") and pad.endswith((".mxl", ".musicxml"))


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - naam uit http.server
        pad = unquote(urlsplit(self.path).path)
        if pad == "/":
            self.send_response(302)
            self.send_header("Location", f"/{SPELER}/index.html")
            self.end_headers()
        elif pad == f"/{SPELER}/index.html":
            data = losse_pagina(Path(self.directory)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif pad == f"/{SPELER}/stukken.json":
            data = json.dumps(stukken(Path(self.directory))).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif pad.startswith("/content-source/catalogus/") and pad.endswith(".vsa.json") and ".." not in pad:
            bron = Path(self.directory) / pad.lstrip("/").removesuffix(".json")
            gegevens = vsa_gegevens(bron) if bron.is_file() else None
            if not gegevens:
                self.send_error(404)
                return
            data = json.dumps(gegevens).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif mag(pad):
            super().do_GET()
        else:
            self.send_error(404)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format: str, *args: object) -> None:
        pass


def lees_mxl(pad: Path) -> str:
    if pad.suffix.lower() != ".mxl":
        return pad.read_text(encoding="utf-8")  # .musicxml
    with zipfile.ZipFile(pad) as zf:
        naam = next(
            n for n in zf.namelist()
            if not n.startswith("META-INF/") and n.lower().endswith((".xml", ".musicxml"))
        )
        return zf.read(naam).decode("utf-8")


def titel_van(xml: str) -> str:
    m = re.search(r"<work-title>([^<]*)</work-title>", xml)
    return unescape(m.group(1)) if m else ""


def _plaatjes_ingebed(item: dict[str, object], p: Path, root: Path) -> None:
    """Zet de plaatjes van de site-renderer (static/scherm) in de proefpagina, als ze er zijn."""
    from oefenspeler_gegevens import _svg_stam

    bron = root / "content-source" / "catalogus"
    try:
        map_rel = p.resolve().parent.relative_to(bron.resolve()).as_posix()
    except ValueError:
        return
    gevonden = _svg_stam(map_rel, root)
    if not gevonden:
        return
    basis, oefen = gevonden
    mapje = root / "static" / "scherm" / "catalogus" / map_rel
    stam = basis.rsplit("/", 1)[1]
    item["svg"] = basis
    item["oefen"] = oefen
    item["svgIngebed"] = {
        f"{basis}{f.name[len(stam):]}": f.read_text(encoding="utf-8") for f in mapje.glob(f"{stam}*.svg")
    }


def proefpagina(mappen: list[Path], root: Path = ROOT) -> str:
    vast = root / SPELER / "stukken.json"
    vaste = {
        Path(x["url"]).name: x["naam"]
        for x in (json.loads(vast.read_text(encoding="utf-8")) if vast.is_file() else [])
    }
    lijst = []
    for m in mappen:
        paden = kies_bestanden([*m.rglob("*.mxl"), *m.rglob("*.musicxml")]) if m.is_dir() else [m]
        for p in paden:
            xml = lees_mxl(p)
            naam = naam_van(p.resolve(), root)
            if [x.parent for x in paden].count(p.parent) == 1:
                naam = naam.split(" (")[0]
            titel = titel_van(xml)
            item = {"naam": vaste.get(p.name) or (f"{titel} - {naam}" if titel else naam), "xml": xml}
            translit = p.with_name(f"{p.stem}.translit{p.suffix}")
            if translit.is_file():
                item["translitXml"] = lees_mxl(translit)
            vsa = vsa_bron(p)
            gegevens = vsa_gegevens(vsa) if vsa else None
            if gegevens:
                item["vsa"] = gegevens
            _plaatjes_ingebed(item, p, root)
            lijst.append(item)
    # De vaste voorbeelden staan bovenaan, in de volgorde van stukken.json.
    volgorde = list(vaste.values())
    lijst.sort(key=lambda x: volgorde.index(x["naam"]) if x["naam"] in volgorde else len(volgorde))
    if not lijst:
        raise SystemExit("Geen .mxl-bestanden gevonden in de opgegeven mappen.")
    klanken = {
        f"{p.parent.name}/{p.name}": base64.b64encode(p.read_bytes()).decode("ascii")
        for p in sorted((root / "static" / "inzet-klanken").glob("*/*.mp3"))
    }
    html = losse_pagina(root)
    css = (root / SPELER / "speler.css").read_text(encoding="utf-8")
    bundel = json.dumps({"stukken": lijst, "klanken": klanken}).replace("</", "<\\/")
    scripts = [f"<script>window.__oefenBundel={bundel};</script>"]
    for onderdeel in ONDERDELEN:
        code = (root / onderdeel).read_text(encoding="utf-8").replace("</script", "<\\/script")
        scripts.append(f"<script>\n{code}</script>")
    html = html.replace('<link rel="stylesheet" href="speler.css">', f"<style>\n{css}</style>")
    html = re.sub(r'(?:<script src="[^"]+"></script>\s*)+', lambda _: "\n".join(scripts) + "\n", html)
    return html


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--port", type=int, default=POORT, help=f"poort (standaard {POORT})")
    ap.add_argument("--proefpagina", type=Path, metavar="UIT.html", help="maak een los HTML-bestand")
    ap.add_argument("mappen", nargs="*", type=Path, help="mappen of .mxl-bestanden (bij --proefpagina)")
    args = ap.parse_args()
    if args.proefpagina:
        html = proefpagina([m.resolve() for m in args.mappen])
        args.proefpagina.write_text(html, encoding="utf-8", newline="\n")
        print(f"Gemaakt: {args.proefpagina} ({len(html) // 1024} kB)")
        return 0
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(ROOT)))
    except OSError:
        print(
            f"Poort {args.port} is al in gebruik.\n"
            "  Oplossing: sluit het andere venster, of kies een andere: --port 18740",
            file=sys.stderr,
        )
        return 1
    print(f"Oefenspeler: http://127.0.0.1:{args.port}/   (stoppen: Ctrl+C)")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="oefenspeler"))
