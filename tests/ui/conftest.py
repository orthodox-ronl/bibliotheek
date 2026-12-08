"""Gedeelde onderdelen van de UI-tests (Playwright, echte browser).

De tests openen de *gebouwde* site (Hugo-uitvoer) in een onzichtbare browser,
klikken op de knoppen zoals een bezoeker dat doet en controleren wat er gebeurt.
Zie de handleiding: Wat controleert de CI? > UI-tests (content-source/handleiding/ci/).

Omgevingsvariabelen
-------------------
UI_SITE_DIR      map met de gebouwde site (standaard generated/site-ui)
UI_PORT          poort voor de testserver (standaard 18735; gelijk aan de baseURL van de bouw)
UI_CHROMIUM      pad naar een eigen Chromium/Chrome (anders Playwrights eigen browser)
UI_NO_SANDBOX    "1" = Chromium zonder sandbox starten (nodig in sommige containers)
UI_VERPLICHT     "1" = een ontbrekende site is een fout (CI); anders worden de tests overgeslagen
"""

from __future__ import annotations

import http.server
import os
import re
import socketserver
import threading
from dataclasses import dataclass, field
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SITE_DIR = Path(os.environ.get("UI_SITE_DIR") or REPO / "generated" / "site-ui")
POORT = int(os.environ.get("UI_PORT", "18735"))
BASIS = f"http://localhost:{POORT}"
VERPLICHT = os.environ.get("UI_VERPLICHT") == "1"

# Een minimale, geldige PDF: genoeg om de download-knoppen te laten werken
# zonder dat de tests het internet nodig hebben (blad-PDF's staan op R2).
NEP_PDF = (
    b"%PDF-1.1\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
    b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\n"
    b"trailer<</Root 1 0 R>>\n%%EOF\n"
)


def site_aanwezig() -> bool:
    return (SITE_DIR / "index.html").is_file()


def pytest_collection_modifyitems(config, items):
    """Zonder gebouwde site: overslaan (lokaal) of falen (CI, UI_VERPLICHT=1)."""
    if site_aanwezig():
        return
    reden = (
        f"gebouwde site ontbreekt in {SITE_DIR}. Bouw eerst: "
        "hugo --destination generated/site-ui --baseURL http://localhost:18735/ "
        "(zie handleiding: Wat controleert de CI?)"
    )
    if VERPLICHT:
        raise pytest.UsageError("UI_VERPLICHT=1, maar " + reden)
    for item in items:
        if "tests/ui" in item.nodeid.replace("\\", "/"):
            item.add_marker(pytest.mark.skip(reason=reden))


# --------------------------------------------------------------------------- server


class _Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE_DIR), **kwargs)

    def log_message(self, *args):  # stil
        pass


class _Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _start_server() -> _Server:
    srv = _Server(("127.0.0.1", POORT), _Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# Tests naast elkaar (pytest -n): alle werkprocessen delen een poort, want de site is
# voor dat adres gebouwd. Het hoofdproces serveert daarom zelf, een keer voor iedereen.
def pytest_sessionstart(session):
    config = session.config
    if getattr(config.option, "numprocesses", None) and not hasattr(config, "workerinput"):
        config._ui_server = _start_server()


def pytest_sessionfinish(session):
    srv = getattr(session.config, "_ui_server", None)
    if srv:
        srv.shutdown()


@pytest.fixture(scope="session")
def server():
    if os.environ.get("PYTEST_XDIST_WORKER"):
        yield BASIS
        return
    srv = _start_server()
    yield BASIS
    srv.shutdown()


# --------------------------------------------------------------------------- browser


@pytest.fixture(scope="session")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as p:
        opties: dict = {"headless": True}
        if os.environ.get("UI_CHROMIUM"):
            opties["executable_path"] = os.environ["UI_CHROMIUM"]
        args = []
        if os.environ.get("UI_NO_SANDBOX") == "1":
            args += ["--no-sandbox", "--disable-gpu"]
        if args:
            opties["args"] = args
        b = p.chromium.launch(**opties)
        yield b
        b.close()


@dataclass
class Pagina:
    """Een browserpagina die alles bijhoudt wat er misgaat."""

    page: object
    problemen: list[str] = field(default_factory=list)
    extern: list[str] = field(default_factory=list)
    downloads: list[object] = field(default_factory=list)

    def gaan(self, pad: str):
        """Open een pad van de site en wacht tot alles geladen is."""
        self.page.goto(BASIS + pad)
        self.page.wait_for_load_state("networkidle")
        return self.page

    def lokaal(self, selector: str):
        return self.page.locator(selector)

    def ls(self, sleutel: str):
        return self.page.evaluate("k => localStorage.getItem(k)", sleutel)


_NEGEER_URL = re.compile(r"/favicon\.ico$")


def _maak_pagina(browser, viewport: dict, kleurschema: str | None = None) -> Pagina:
    ctx = browser.new_context(
        viewport=viewport,
        accept_downloads=True,
        color_scheme=kleurschema or "light",
        locale="nl-NL",
    )
    try:
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASIS)
    except Exception:  # niet elke browser kent deze rechten
        pass
    ctx.set_default_timeout(8000)  # een kapotte knop moet snel falen, niet 30 seconden hangen
    page = ctx.new_page()
    pg = Pagina(page=page)

    def route(r):
        url = r.request.url
        if url.startswith(BASIS):
            return r.continue_()
        pg.extern.append(url)
        if url.split("?")[0].lower().endswith(".pdf"):
            return r.fulfill(
                status=200,
                body=NEP_PDF,
                headers={
                    "content-type": "application/pdf",
                    "access-control-allow-origin": "*",
                },
            )
        return r.abort()  # Coria, lettertypen, ...: niet bereikbaar in de test

    ctx.route("**/*", route)

    def console(m):
        if m.type == "error":
            # Mislukte externe verzoeken (bewust afgebroken) zijn geen sitefout.
            if "net::ERR_FAILED" in m.text or "Failed to load resource" in m.text:
                return
            pg.problemen.append(f"console-fout: {m.text}")

    page.on("console", console)
    page.on("pageerror", lambda e: pg.problemen.append(f"JavaScript-fout: {e}"))
    page.on(
        "response",
        lambda r: (
            pg.problemen.append(f"HTTP {r.status}: {r.url}")
            if r.status >= 400 and r.url.startswith(BASIS) and not _NEGEER_URL.search(r.url)
            else None
        ),
    )
    page.on("download", lambda d: pg.downloads.append(d))
    pg._ctx = ctx  # type: ignore[attr-defined]
    return pg


def _controleer(pg: Pagina) -> None:
    ctx = pg._ctx  # type: ignore[attr-defined]
    ctx.close()
    assert not pg.problemen, "Fouten in de browser:\n  " + "\n  ".join(pg.problemen)


@pytest.fixture
def bezoeker(server, browser):
    """Bezoeker op een groot scherm (laptop). Faalt zodra de pagina een fout meldt."""
    pg = _maak_pagina(browser, {"width": 1280, "height": 900})
    yield pg
    _controleer(pg)


@pytest.fixture
def telefoon(server, browser):
    """Bezoeker op een smal scherm (telefoon)."""
    pg = _maak_pagina(browser, {"width": 390, "height": 800})
    yield pg
    _controleer(pg)
