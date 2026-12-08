"""Eigen wijzigingen lokaal bekijken: ``scripts\\bekijk.cmd``.

De officiële producten (plaatjes, ``.mxl``) staan naast de bron in
``content-source`` en komen van de CI, via ``git pull``. Wie een ``.mvsa``
wijzigt, ziet die wijziging dus pas na de CI. Dit script maakt daarom
**proefproducten**: dezelfde producten, maar in ``generated/proef/content/``
(niet in git). De lokale site legt die map over ``content-source`` heen
(``hugo.proef.toml``). Aan ``content-source`` verandert dit script niets.

Eén regel bepaalt wat de site toont: **het officiële product wint zodra het bij
de huidige bron past.** Of dat zo is, zegt dezelfde code als ``plan``, ``fix``
en ``check`` (``sync_mvsa_products.KIND.slots_for``). Alleen zolang het niet zo
is, bestaat er een proefproduct; daarna verwijdert dit script het weer.

Het script start de site (``serve.cmd``) en blijft meekijken: na opslaan van een
bron en na ``git pull`` werkt het de proefproducten zelf bij. Zonder dit script
(gewoon ``serve``) toont de site alleen de officiële producten.

Alleen ``.mvsa``. Preview-audio (``.mp3``) en blad-PDF's maakt dit script niet.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable

from catalogus_sectie import (
    collect_sectie_refs,
    product_from_ir_for_sectie,
    product_svg_for_sectie,
)
from cli_help import make_parser
from cli_style import atomic_write_json, configure_stdio, error, info, note, ok, work
import fingerprint_coria_mxl
from input_paths import InputPathError, rel_for_log, resolve_user_path
from product_kind import REPO_ROOT
from product_meta import GENERATOR_MVSA, SOURCE_KIND_MVSA, stamp_svg, utc_now_iso
from product_regen import RegenPolicy
import sync_mvsa_products as mvsa_producten
from translit_svg_products import (
    export_one_translit_svg,
    product_translit_svg,
    translit_modi_for_source,
)

POORT = 18732
PAUZE_SECONDEN = 2.0
PROEF_CONFIG = "hugo.proef.toml"


def _met_echt_pad(melding: str, bron: Path) -> str:
    """Noem in een foutmelding de echte bron, niet de tijdelijke kopie."""
    patroon = r"\S*bekijk-[^\\/\s]+[\\/]" + re.escape(bron.name)
    return re.sub(patroon, lambda _m: str(bron), melding)


class Proef:
    """De proefproducten van één repo-map en wat daarover is onthouden.

    ``generated/proef/staat.json`` onthoudt per bron: de vingerafdruk (sha256)
    van de bron waarvoor de proefproducten gemaakt zijn, welke producten dat
    zijn, en de laatst geziene bestanden van de map (zodat een ongewijzigde map
    niet opnieuw nagekeken hoeft te worden).
    """

    def __init__(self, repo: Path = REPO_ROOT) -> None:
        self.repo = repo
        self.content = repo / "content-source"
        self.catalogus = self.content / "catalogus"
        self.wortel = repo / "generated" / "proef"
        self.doel = self.wortel / "content"
        self.staat_pad = self.wortel / "staat.json"
        self.staat: dict[str, dict] = self._lees_staat()
        self._zonder_musescore_gemeld = False

    # --- staat -----------------------------------------------------------

    def _lees_staat(self) -> dict[str, dict]:
        try:
            data = json.loads(self.staat_pad.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def bewaar(self) -> None:
        self.wortel.mkdir(parents=True, exist_ok=True)
        atomic_write_json(self.staat_pad, self.staat)

    def wis_alles(self) -> None:
        for rel in list(self.staat):
            self._vergeet(rel)
        self.ruim_zwerfbestanden_op()

    def begin_opnieuw_kijken(self) -> None:
        """Bij de start: alles weer nakijken (andere branch, andere tooling).

        Een eerder mislukte proef wordt opnieuw geprobeerd.
        """
        for rel, item in list(self.staat.items()):
            if item.get("mislukt"):
                del self.staat[rel]
            else:
                item.pop("kenmerk", None)

    def ruim_zwerfbestanden_op(self) -> None:
        """Verwijder bestanden in de proefmap die nergens genoteerd staan."""
        if not self.doel.is_dir():
            return
        bekend = {
            (self.doel / bestand).resolve()
            for item in self.staat.values()
            for bestanden in item.get("bestanden", {}).values()
            for bestand in bestanden
        }
        for pad in self.doel.rglob("*"):
            if pad.is_file() and pad.resolve() not in bekend:
                pad.unlink()

    def _verwijder(self, bestanden: list[str]) -> None:
        for bestand in bestanden:
            pad = (self.doel / bestand).resolve()
            if pad.is_relative_to(self.doel.resolve()):
                pad.unlink(missing_ok=True)

    def _vergeet(self, rel: str) -> None:
        item = self.staat.get(rel)
        if item is None:
            return
        # Eerst de bestanden, dan pas vergeten: lukt verwijderen niet (bestand
        # even in gebruik), dan probeert de volgende ronde het opnieuw.
        for bestanden in item.get("bestanden", {}).values():
            self._verwijder(bestanden)
        del self.staat[rel]

    # --- bronnen ---------------------------------------------------------

    def bronnen(self, paden: list[Path] | None = None) -> list[Path]:
        if not self.catalogus.is_dir():
            return []
        alle = mvsa_producten.collect_mvsa(self.catalogus)
        if not paden:
            return alle
        grenzen = [p.resolve() for p in paden]
        return [
            b for b in alle if any(b.resolve().is_relative_to(g) for g in grenzen)
        ]

    def sleutel(self, bron: Path) -> str:
        return bron.relative_to(self.content).as_posix()

    def maak_mappen(self, bronnen: list[Path]) -> None:
        """Maak de proefmappen vooraf: Hugo ziet een later gemaakte map niet meteen."""
        self.doel.mkdir(parents=True, exist_ok=True)
        for bron in bronnen:
            (self.doel / bron.parent.relative_to(self.content)).mkdir(
                parents=True, exist_ok=True
            )

    @staticmethod
    def _kenmerk(bron: Path, secties: set[str]) -> str:
        """Verandert zodra er iets in de map van de bron verandert."""
        delen = sorted(secties)
        with os.scandir(bron.parent) as inhoud:
            for item in inhoud:
                if item.is_file():
                    st = item.stat()
                    delen.append(f"{item.name}:{st.st_size}:{st.st_mtime_ns}")
        return hashlib.sha256("|".join(sorted(delen)).encode("utf-8")).hexdigest()

    # --- wat is niet actueel --------------------------------------------

    def niet_actueel(self, bron: Path, secties: set[str]) -> dict[str, tuple]:
        """Officiële producten die niet bij de bron passen.

        Sleutel = bestandsnaam van het product, waarde = wat ervoor nodig is.
        """
        digest = mvsa_producten.source_sha256(bron)
        slots = mvsa_producten.KIND.slots_for(bron, RegenPolicy(invalid=False))
        modi = translit_modi_for_source(bron)
        uit: dict[str, tuple] = {}
        for index, slot in enumerate(slots):
            if slot.exists and slot.stamp_ok:
                continue
            if modi and index == 3:
                for modus in modi:
                    naam = product_translit_svg(bron, modus).name
                    uit[naam] = ("slot", index, slot.needs_musescore)
            else:
                uit[slot.path.name] = ("slot", index, slot.needs_musescore)
        for sectie in sorted(secties):
            svg = product_svg_for_sectie(bron, sectie)
            if not mvsa_producten._stamp_ok_svg(svg, digest):
                uit[svg.name] = ("sectie-svg", sectie, True)
            from_ir = product_from_ir_for_sectie(bron, sectie)
            if not mvsa_producten._stamp_ok_from_ir(from_ir, digest):
                uit[from_ir.name] = ("sectie-ir", sectie, False)
            for modus in modi:
                pad = product_translit_svg(bron, modus, sectie)
                if not mvsa_producten._stamp_ok_svg(pad, digest):
                    uit[pad.name] = ("sectie-translit", (sectie, modus), True)
        return uit

    # --- maken -----------------------------------------------------------

    def maak(
        self, bron: Path, data: bytes, gevraagd: dict[str, tuple]
    ) -> dict[str, list[str]]:
        """Maak de gevraagde producten in een tijdelijke map en kopieer ze.

        De bron wordt eerst gekopieerd, zodat de export niets naast de echte
        bron schrijft. Retour: productnaam → bestanden onder de proefmap.
        """
        digest = hashlib.sha256(data).hexdigest()
        relmap = bron.parent.relative_to(self.content)
        doelmap = self.doel / relmap
        with tempfile.TemporaryDirectory(prefix="bekijk-") as tmp:
            kopie = Path(tmp) / bron.name
            kopie.write_bytes(data)

            slot_nodig = {w[1] for w in gevraagd.values() if w[0] == "slot"}
            if slot_nodig:
                need = [i in slot_nodig for i in range(max(slot_nodig) + 1)]
                mvsa_producten.KIND.sync(kopie, need=need, dry_run=False)
            for naam, (soort, wat, _ms) in gevraagd.items():
                if soort == "sectie-svg":
                    mvsa_producten._run_mvsa_svg(kopie, section=wat)
                elif soort == "sectie-ir":
                    mvsa_producten._run_mvsa_score_ir_section(kopie, wat)
                elif soort == "sectie-translit":
                    export_one_translit_svg(kopie, wat[1], wat[0])

            gemaakt: dict[str, list[str]] = {}
            doelmap.mkdir(parents=True, exist_ok=True)
            for naam, (soort, wat, _ms) in gevraagd.items():
                uitvoer = [kopie.parent / naam]
                if naam == mvsa_producten.product_svg_for_mvsa(kopie).name:
                    uitvoer = mvsa_producten.mvsa_svg_outputs(kopie)
                bestanden: list[str] = []
                for pad in uitvoer:
                    if not pad.is_file():
                        raise RuntimeError(f"product ontbreekt na export: {pad.name}")
                    if pad.suffix.lower() == ".svg":
                        stamp_svg(
                            pad,
                            source_hash=digest,
                            source_kind=SOURCE_KIND_MVSA,
                            generated_at=utc_now_iso(),
                            generator=GENERATOR_MVSA,
                        )
                    # Eerst de Coria-sleutel: anders meldt Hugo een fout op
                    # een nieuw .mxl-bestand.
                    self.coria_sleutels([((relmap / pad.name).as_posix(), pad)])
                    shutil.copyfile(pad, doelmap / pad.name)
                    bestanden.append((relmap / pad.name).as_posix())
                gemaakt[naam] = bestanden
        return gemaakt

    def coria_sleutels(self, files: list[tuple[str, Path]]) -> None:
        fingerprint_coria_mxl.add_missing(
            [(fingerprint_coria_mxl.content_key(rel), pad) for rel, pad in files],
            data_file=self.repo / "data" / "coria-fp.json",
            dest_root=self.repo / "static" / "mxl" / "c",
        )

    def herstel_coria_sleutels(self) -> None:
        """``serve`` schrijft ``coria-fp.json`` opnieuw; vul daarna weer aan."""
        self.coria_sleutels(
            [
                (bestand, self.doel / bestand)
                for item in self.staat.values()
                for bestanden in item.get("bestanden", {}).values()
                for bestand in bestanden
                if (self.doel / bestand).is_file()
            ]
        )

    # --- bijwerken --------------------------------------------------------

    def werk_bij(
        self,
        paden: list[Path] | None = None,
        *,
        dry_run: bool = False,
        musescore: bool = True,
        maak: Callable[[Path, bytes, dict], dict] | None = None,
    ) -> int:
        """Eén ronde. Retour: aantal bronnen waarvan de proefmap veranderde."""
        maak = maak or self.maak
        refs = collect_sectie_refs(self.content)
        bronnen = self.bronnen(paden)
        veranderd = 0

        if not paden and not dry_run:
            bestaand = {self.sleutel(b) for b in bronnen}
            for rel in [r for r in self.staat if r not in bestaand]:
                self._vergeet(rel)
                veranderd += 1

        for bron in bronnen:
            rel = self.sleutel(bron)
            secties = refs.get(
                "/".join(bron.parent.relative_to(self.catalogus).parts), set()
            )
            item = self.staat.get(rel)
            try:
                kenmerk = self._kenmerk(bron, secties)
                if item and item.get("kenmerk") == kenmerk:
                    continue
                data = bron.read_bytes()
                digest = hashlib.sha256(data).hexdigest()
                nodig = self.niet_actueel(bron, secties)
            except OSError:
                continue  # bestand wordt net geschreven: volgende ronde
            overslaan = [n for n, w in nodig.items() if w[2] and not musescore]
            for naam in overslaan:
                del nodig[naam]
            if overslaan and not self._zonder_musescore_gemeld:
                self._zonder_musescore_gemeld = True
                note(
                    "MuseScore niet gevonden: plaatjes van gewijzigde bronnen "
                    "kunnen niet gemaakt worden."
                )

            zelfde_bron = bool(item) and item.get("sha") == digest
            if zelfde_bron:
                oud = item.get("bestanden", {})
                officieel = [n for n in oud if n not in nodig]
                if officieel and not dry_run:
                    for naam in officieel:
                        self._verwijder(oud[naam])
                        del oud[naam]
                    veranderd += 1
                    info(f"{rel_for_log(bron, repo_root=self.repo)}: officiële versie")
                if not [n for n in nodig if n not in item.get("gevraagd", [])]:
                    item["kenmerk"] = kenmerk
                    continue

            if dry_run:
                if nodig:
                    veranderd += 1
                    work(
                        f"{rel_for_log(bron, repo_root=self.repo)}: zou proef maken "
                        f"({', '.join(sorted(nodig))})"
                    )
                continue

            if item and item.get("bestanden"):
                veranderd += 1
                if not nodig:
                    info(f"{rel_for_log(bron, repo_root=self.repo)}: officiële versie")
            self._vergeet(rel)
            nieuw = {
                "sha": digest,
                "kenmerk": kenmerk,
                "gevraagd": sorted(nodig),
                "bestanden": {},
            }
            if nodig:
                work(f"{rel_for_log(bron, repo_root=self.repo)}: proef maken ...")
                try:
                    nieuw["bestanden"] = maak(bron, data, nodig)
                except PermissionError:
                    note("Bestand even in gebruik; zo meteen opnieuw.")
                    continue
                except Exception as exc:  # noqa: BLE001 - één foute bron stopt niet
                    nieuw["mislukt"] = True
                    error(
                        f"{rel_for_log(bron, repo_root=self.repo)}: geen proef "
                        "gemaakt. De site toont hier de oude officiële versie. "
                        "Los de fout hieronder op en sla de bron opnieuw op.\n"
                        + _met_echt_pad(str(exc), bron)
                    )
                else:
                    ok(f"{rel_for_log(bron, repo_root=self.repo)}: proef klaar")
                    if not item or not item.get("bestanden"):
                        veranderd += 1
            self.staat[rel] = nieuw
            self.bewaar()

        if not dry_run:
            self.herstel_coria_sleutels()
            self.bewaar()
        return veranderd


def poort_bezet(poort: int = POORT) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", poort)) == 0


def start_site(repo: Path) -> subprocess.Popen:
    """Start ``serve.cmd`` met de proefmap erbij (``BIEB_PROEF=1``)."""
    env = dict(os.environ, BIEB_PROEF="1")
    if os.name == "nt":
        cmd = ["cmd", "/c", str(repo / "scripts" / "serve.cmd")]
    else:
        cmd = [
            "hugo",
            "server",
            "--disableFastRender",
            "--bind",
            "127.0.0.1",
            "--port",
            str(POORT),
            "--config",
            f"hugo.toml,{PROEF_CONFIG}",
        ]
    return subprocess.Popen(cmd, cwd=str(repo), env=env)


def stop_site(server: subprocess.Popen) -> None:
    """Stop de site, op Windows inclusief het Hugo-proces onder ``serve.cmd``."""
    if server.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/T", "/F", "/PID", str(server.pid)],
            capture_output=True,
            check=False,
        )
    else:
        server.terminate()


def _ronde(proef: Proef, paden: list[Path] | None, musescore: bool, vorige: str) -> str:
    """Eén ronde meekijken; een fout stopt het meekijken niet.

    Retour: de laatst gemelde fout, zodat dezelfde melding niet elke paar
    seconden terugkomt.
    """
    try:
        proef.werk_bij(paden, musescore=musescore)
    except Exception as exc:  # noqa: BLE001 - blijven meekijken
        melding = str(exc)
        if melding != vorige:
            error(f"Bijwerken lukt niet; ik probeer het steeds opnieuw.\n{melding}")
        return melding
    return ""


def _musescore_aanwezig() -> bool:
    from vsa.musescore_cli import find_musescore

    return find_musescore() is not None


def _start_schermplaatjes(repo: Path) -> subprocess.Popen:
    """Noten / Noten + VSA (eigen muziekrenderer) na een gewijzigde bron.

    Loopt ernaast, zodat het meekijken niet stilstaat.
    """
    return subprocess.Popen(
        [sys.executable, str(repo / "scripts" / "build_scherm_svg.py"), "-q"],
        cwd=str(repo),
    )


def _bron_shas(proef: Proef) -> set[tuple[str, str]]:
    return {(rel, item.get("sha", "")) for rel, item in proef.staat.items()}


def main(argv: list[str] | None = None) -> int:
    parser = make_parser(
        prog="scripts\\bekijk.cmd",
        description=(
            "Bekijk je eigen wijzigingen in de lokale site: start de site en "
            "maak proefproducten van gewijzigde .mvsa-bronnen in "
            "generated/proef/ (niet in git). Zodra het officiële product bij de "
            "bron past (CI + git pull), toont de site weer het officiële."
        ),
        epilog="Handleiding: content-source\\handleiding\\scripts\\bekijk.md",
    )
    parser.add_argument(
        "paden",
        nargs="*",
        help="Alleen proefproducten voor bronnen in deze map of dit bestand.",
    )
    parser.add_argument(
        "--eenmalig",
        action="store_true",
        help="Proefproducten bijwerken en stoppen (geen site, niet meekijken).",
    )
    parser.add_argument(
        "--opnieuw",
        action="store_true",
        help="Alle proefproducten eerst weggooien.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Alleen tonen wat gemaakt zou worden; niets schrijven.",
    )
    args = parser.parse_args(argv)
    configure_stdio()

    try:
        paden = [resolve_user_path(p, repo_root=REPO_ROOT) for p in args.paden]
    except InputPathError as exc:
        error(str(exc))
        return 2

    proef = Proef(REPO_ROOT)
    musescore = _musescore_aanwezig()

    if args.dry_run:
        n = proef.werk_bij(paden or None, dry_run=True, musescore=musescore)
        info(f"{n} bron(nen) zouden een proefproduct krijgen.")
        return 0

    server: subprocess.Popen | None = None
    if not args.eenmalig and poort_bezet():
        error(
            f"Er draait al een site op poort {POORT}. Sluit dat venster (of druk "
            "daar op Ctrl+C) en draai bekijk opnieuw."
        )
        return 1

    if args.opnieuw:
        proef.wis_alles()
    proef.ruim_zwerfbestanden_op()
    try:
        proef.maak_mappen(proef.bronnen())
    except ValueError as exc:  # bv. een spatie in een bestandsnaam
        error(str(exc))
        return 1
    proef.begin_opnieuw_kijken()

    if not args.eenmalig:
        server = start_site(REPO_ROOT)

    try:
        info("Gewijzigde bronnen zoeken (de eerste keer duurt dit even) ...")
        if args.eenmalig:
            proef.werk_bij(paden or None, musescore=musescore)
            return 0
        fout = _ronde(proef, paden or None, musescore, "")
        info(
            f"Meekijken staat aan. Site: http://localhost:{POORT}/ "
            "(zodra Hugo 'Web Server is available' meldt). Stoppen: Ctrl+C."
        )
        vorige = _bron_shas(proef)
        noten: subprocess.Popen | None = None
        noten_nodig = False
        while server is not None and server.poll() is None:
            time.sleep(PAUZE_SECONDEN)
            fout = _ronde(proef, paden or None, musescore, fout)
            nu = _bron_shas(proef)
            if nu != vorige:
                vorige = nu
                noten_nodig = True
            # Pas als de site draait: daarvoor maakt serve de plaatjes zelf.
            vrij = noten is None or noten.poll() is not None
            if noten_nodig and vrij and poort_bezet():
                noten_nodig = False
                noten = _start_schermplaatjes(REPO_ROOT)
        return server.returncode if server is not None else 0
    except KeyboardInterrupt:
        info("Gestopt. De proefproducten blijven staan voor de volgende keer.")
        return 0
    finally:
        if server is not None:
            stop_site(server)


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="bekijk"))
