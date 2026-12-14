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
POORT = 18733  # niet 1313 (beheerder) en niet 18732 (serve)
ONDERDELEN = [
    "static/js/inzet-kern.js",
    f"{SPELER}/kern.js",
    f"{SPELER}/tekens.js",
    f"{SPELER}/notenbalk.js",
    f"{SPELER}/klank.js",
    f"{SPELER}/speler.js",
]


def naam_van(pad: Path, root: Path = ROOT) -> str:
    """``tropaar / x / hemelum (vsa.mvsa, translit)`` uit het pad."""
    rel = pad.relative_to(root)
    delen = [d for d in rel.parts[:-1] if d not in ("content-source", "catalogus")]
    soort = pad.name.split(".", 1)[1] if "." in pad.name else ""
    soort = soort.removesuffix(".mxl").removesuffix("mxl").strip(".").replace(".", ", ")
    return " / ".join(delen) + (f" ({soort})" if soort else "")


def stukken(root: Path = ROOT) -> list[dict[str, str]]:
    """Eerst de oefenvoorbeelden, dan elk stuk uit de catalogus.

    Een ``.translit.mxl`` is geen eigen stuk: hij hoort bij het bestand ernaast.
    """
    vast = root / SPELER / "stukken.json"
    uit: list[dict[str, str]] = json.loads(vast.read_text(encoding="utf-8")) if vast.is_file() else []
    bron = root / "content-source" / "catalogus"
    for p in sorted(bron.rglob("*.mxl")):
        if p.name.endswith(".translit.mxl"):
            continue
        stuk = {"naam": naam_van(p, root), "url": "/" + quote(p.relative_to(root).as_posix())}
        translit = p.with_name(p.name.removesuffix(".mxl") + ".translit.mxl")
        if translit.is_file():
            stuk["translit"] = "/" + quote(translit.relative_to(root).as_posix())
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
    return pad.startswith("/content-source/catalogus/") and pad.endswith(".mxl")


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - naam uit http.server
        pad = unquote(urlsplit(self.path).path)
        if pad == "/":
            self.send_response(302)
            self.send_header("Location", f"/{SPELER}/index.html")
            self.end_headers()
        elif pad == f"/{SPELER}/stukken.json":
            data = json.dumps(stukken(Path(self.directory))).encode("utf-8")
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
        return pad.read_text(encoding="utf-8")
    with zipfile.ZipFile(pad) as zf:
        naam = next(
            n for n in zf.namelist()
            if not n.startswith("META-INF/") and n.lower().endswith((".xml", ".musicxml"))
        )
        return zf.read(naam).decode("utf-8")


def titel_van(xml: str) -> str:
    m = re.search(r"<work-title>([^<]*)</work-title>", xml)
    return unescape(m.group(1)) if m else ""


def proefpagina(mappen: list[Path], root: Path = ROOT) -> str:
    vast = root / SPELER / "stukken.json"
    vaste = {
        Path(x["url"]).name: x["naam"]
        for x in (json.loads(vast.read_text(encoding="utf-8")) if vast.is_file() else [])
    }
    lijst = []
    for m in mappen:
        paden = sorted([*m.rglob("*.mxl"), *m.rglob("*.musicxml")]) if m.is_dir() else [m]
        for p in paden:
            if ".translit." in p.name or ".from-ir." in p.name:
                continue
            xml = lees_mxl(p)
            naam = naam_van(p.resolve(), root)
            titel = titel_van(xml)
            item = {"naam": vaste.get(p.name) or (f"{titel} - {naam}" if titel else naam), "xml": xml}
            translit = p.with_name(f"{p.stem}.translit{p.suffix}")
            if translit.is_file():
                item["translitXml"] = lees_mxl(translit)
            lijst.append(item)
    if not lijst:
        raise SystemExit("Geen .mxl-bestanden gevonden in de opgegeven mappen.")
    piano = root / "static" / "inzet-klanken" / "salamander-grand-piano"
    klanken = {
        f"salamander-grand-piano/{p.name}": base64.b64encode(p.read_bytes()).decode("ascii")
        for p in sorted(piano.glob("*.mp3"))
    }
    html = (root / SPELER / "index.html").read_text(encoding="utf-8")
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
