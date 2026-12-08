"""UI-controle: handmatige ``*.print.*``-bladen blijven altijd zichtbaar.

``….print.mscz.svg`` is handmatig werk (ook translit gebeurt handmatig). Bij elke
schermstand (niets gekozen / svg / noten / vsa-noten), elke translit-knop en elke weergave
(VSA / Partituur) moet het print-plaatje op catalogus én koormap te zien zijn en
mag er geen melding "Geen plaatje" staan.

Gebruik (site eerst bouwen, bv. ``hugo -d public``):

    python scripts/ui_print_check.py public

Vereist Playwright (``pip install playwright && playwright install chromium``).
Exit 1 bij een probleem.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import os
import socketserver
import threading
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CONTENT = REPO / "content-source"
CATALOGUS = CONTENT / "catalogus"
KOORMAPPEN = CONTENT / "koormappen"

STANDEN = ("", "svg", "noten", "vsa-noten")  # "" = standaard (niets gekozen)
TRANSLIT = ("uit", "latn", "cyrl", "beide")
WEERGAVEN = ("vsa", "partituur")


def print_bladen() -> dict[str, str]:
    """Catalogus-pad (``kleine-intocht/zo-wk-mg/hemelum``) → naam van het print-plaatje."""
    uit: dict[str, str] = {}
    for svg in sorted(CATALOGUS.rglob("*.print.*.svg")):
        if not svg.name.lower().endswith(".print.mscz.svg"):
            continue
        uit[svg.parent.relative_to(CATALOGUS).as_posix()] = svg.name
    return uit


def koormap_paginas(bladen: dict[str, str]) -> list[tuple[str, str]]:
    """(url, catalogus-pad) van koormap-pagina's die zo'n print-blad tonen."""
    uit: list[tuple[str, str]] = []
    for md in sorted(KOORMAPPEN.rglob("index.md")):
        tekst = md.read_text(encoding="utf-8")
        for pad in bladen:
            if f'id="{pad}"' in tekst:
                uit.append(("/" + md.parent.relative_to(CONTENT).as_posix() + "/", pad))
    return uit


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("public", type=Path, help="Gebouwde site (hugo -d …).")
    args = ap.parse_args(argv)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright ontbreekt (pip install playwright && playwright install chromium).")
        return 1

    bladen = print_bladen()
    if not bladen:
        print("Geen .print.mscz.svg-bladen gevonden.")
        return 0
    paginas = [(f"/catalogus/{pad}/", pad) for pad in bladen] + koormap_paginas(bladen)

    class Stil(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args: object, **kwargs: object) -> None:  # geen logregels
            pass

    handler = functools.partial(Stil, directory=str(args.public))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        fouten: list[str] = []
        with sync_playwright() as p:
            eigen = os.environ.get("UI_CHROMIUM")
            browser = p.chromium.launch(**({"executable_path": eigen} if eigen else {}))
            page = browser.new_page(viewport={"width": 1300, "height": 900})
            for url, pad in paginas:
                naam = bladen[pad]
                for stand in STANDEN:
                    for tr in TRANSLIT:
                        page.goto(f"http://127.0.0.1:{port}{url}")
                        page.evaluate(
                            "t => {localStorage.setItem('bibliotheek-translit-modus', t);"
                            "localStorage.setItem('bibliotheek-translit', t === 'uit' ? '0' : '1');}",
                            tr,
                        )
                        page.reload()
                        page.wait_for_timeout(250)
                        for weergave in WEERGAVEN:
                            knop = page.locator(f'[data-weergave-kies="{weergave}"]:visible')
                            if knop.count():
                                knop.first.click()
                                page.wait_for_timeout(120)
                            # De schermstand wordt niet onthouden: zet hem hier op de pagina.
                            page.evaluate(
                                "s => window.__bibliotheekApplySchermstandTemporary?.(s)", stand
                            )
                            zichtbaar = page.evaluate(
                                "() => [...document.querySelectorAll('img.vsa-notation')]"
                                ".filter(i => i.offsetParent !== null && i.getBoundingClientRect().height > 50)"
                                ".map(i => i.src.split('/').pop())"
                            )
                            melding = page.locator(".score-scherm-missing:visible").count()
                            if weergave == "partituur" or not knop.count():
                                if naam not in zichtbaar:
                                    fouten.append(f"{url} [{stand}/{tr}/{weergave}]: {naam} niet zichtbaar ({zichtbaar})")
                            if melding:
                                fouten.append(f"{url} [{stand}/{tr}/{weergave}]: melding 'Geen plaatje'")
            browser.close()
        httpd.shutdown()
    for f in fouten:
        print("FOUT:", f)
    print(f"{len(paginas)} pagina's, {len(fouten)} probleem(en).")
    return 1 if fouten else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="ui_print_check"))
