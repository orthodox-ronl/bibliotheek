"""Tests voor ``bekijk`` (proefproducten). Zonder MuseScore: de export is nagebootst.

De kern: het officiële product wint zodra het bij de bron past, ook na
``git pull``.
"""

from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bekijk  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SVG = "lied.mvsa.svg"
MXL = "lied.mvsa.mxl"


class ProefRegel(unittest.TestCase):
    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.map = self.repo / "content-source/catalogus/stuk/variant/koor"
        self.map.mkdir(parents=True)
        self.bron = self.map / "lied.mvsa"
        self.bron.write_text("versie 1\n", encoding="utf-8")
        self.proef = bekijk.Proef(self.repo)
        # Welke officiële producten niet bij de bron passen (zoals de graaf).
        self.nodig: set[str] = set()
        self.gemaakt: list[str] = []
        patches = [
            mock.patch.object(
                bekijk.mvsa_producten, "collect_mvsa", self._collect
            ),
            mock.patch.object(self.proef, "niet_actueel", self._niet_actueel),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def _collect(self, root: Path) -> list[Path]:
        return sorted(root.rglob("*.mvsa"))

    def _niet_actueel(self, bron: Path, secties: set[str]) -> dict:
        return {naam: ("slot", 0, naam == SVG) for naam in self.nodig}

    def _maak(self, bron: Path, data: bytes, gevraagd: dict) -> dict:
        relmap = bron.parent.relative_to(self.proef.content)
        uit = {}
        for naam in gevraagd:
            doel = self.proef.doel / relmap / naam
            doel.parent.mkdir(parents=True, exist_ok=True)
            doel.write_bytes(data)
            self.gemaakt.append(naam)
            uit[naam] = [(relmap / naam).as_posix()]
        return uit

    def _ronde(self, **kwargs) -> int:
        return self.proef.werk_bij(maak=self._maak, **kwargs)

    def _proefbestanden(self) -> set[str]:
        return {p.name for p in self.proef.doel.rglob("*") if p.is_file()}

    def _wijzig_bron(self, tekst: str) -> None:
        self.bron.write_text(tekst, encoding="utf-8")

    def _pull(self, naam: str = SVG) -> None:
        """De CI-versie komt binnen: het officiële product past weer."""
        (self.map / naam).write_text("officieel\n", encoding="utf-8")
        self.nodig.discard(naam)

    def test_ongewijzigde_bron_geeft_geen_proef(self) -> None:
        self._ronde()
        self.assertEqual(self._proefbestanden(), set())

    def test_gewijzigde_bron_geeft_proef_en_raakt_content_source_niet(self) -> None:
        self.nodig = {SVG, MXL}
        self._ronde()
        self.assertEqual(self._proefbestanden(), {SVG, MXL})
        self.assertEqual([p.name for p in self.map.iterdir()], ["lied.mvsa"])

    def test_na_ci_en_pull_verdwijnt_de_proef(self) -> None:
        self.nodig = {SVG, MXL}
        self._ronde()
        self._pull(SVG)
        self._pull(MXL)
        self._ronde()
        self.assertEqual(self._proefbestanden(), set())

    def test_deels_binnen_alleen_die_proef_weg_zonder_opnieuw_maken(self) -> None:
        self.nodig = {SVG, MXL}
        self._ronde()
        self.gemaakt.clear()
        self._pull(MXL)
        self._ronde()
        self.assertEqual(self._proefbestanden(), {SVG})
        self.assertEqual(self.gemaakt, [])

    def test_pull_met_andere_bron_vervangt_de_oude_proef(self) -> None:
        self.nodig = {SVG}
        self._ronde()
        self._wijzig_bron("versie van een ander\n")
        self.nodig = set()
        self._pull()
        self._ronde()
        self.assertEqual(self._proefbestanden(), set())

    def test_ongewijzigd_niet_opnieuw_maken(self) -> None:
        self.nodig = {SVG}
        self._ronde()
        self.gemaakt.clear()
        self._ronde()
        self.assertEqual(self.gemaakt, [])

    def test_nieuwe_wijziging_maakt_nieuwe_proef(self) -> None:
        self.nodig = {SVG}
        self._ronde()
        self._wijzig_bron("versie 2, langer\n")
        self._ronde()
        self.assertEqual(self.gemaakt, [SVG, SVG])
        proef = next(self.proef.doel.rglob(SVG))
        self.assertEqual(proef.read_bytes(), self.bron.read_bytes())

    def test_mislukt_toont_geen_oude_proef_en_probeert_bij_herstart(self) -> None:
        self.nodig = {SVG}
        self._ronde()
        self._wijzig_bron("kapot, en langer\n")
        pogingen = []

        def stuk(*_args):
            pogingen.append(1)
            raise RuntimeError("fout in de bron")

        self.proef.werk_bij(maak=stuk)
        self.proef.werk_bij(maak=stuk)
        self.assertEqual(self._proefbestanden(), set())
        self.assertEqual(len(pogingen), 1)
        self.proef.begin_opnieuw_kijken()
        self._ronde()
        self.assertEqual(self._proefbestanden(), {SVG})

    def test_verwijderde_bron_neemt_proef_mee(self) -> None:
        self.nodig = {SVG}
        self._ronde()
        self.bron.unlink()
        self._ronde()
        self.assertEqual(self._proefbestanden(), set())

    def test_zonder_musescore_wel_de_rest(self) -> None:
        self.nodig = {SVG, MXL}
        self._ronde(musescore=False)
        self.assertEqual(self._proefbestanden(), {MXL})

    def test_dry_run_schrijft_niets(self) -> None:
        self.nodig = {SVG}
        self.assertEqual(self.proef.werk_bij(dry_run=True), 1)
        self.assertFalse(self.proef.wortel.exists())

    def test_zwerfbestand_wordt_opgeruimd(self) -> None:
        zwerf = self.proef.doel / "catalogus/oud.mvsa.svg"
        zwerf.parent.mkdir(parents=True)
        zwerf.write_text("oud", encoding="utf-8")
        self.proef.ruim_zwerfbestanden_op()
        self.assertFalse(zwerf.exists())


class Melding(unittest.TestCase):
    def test_foutmelding_noemt_de_echte_bron(self) -> None:
        bron = Path("content-source/catalogus/a/b/c/lied.mvsa")
        for kopie in (
            "/tmp/bekijk-ab_1/lied.mvsa",
            r"C:\Users\x\AppData\Local\Temp\bekijk-ab_1\lied.mvsa",
        ):
            uit = bekijk._met_echt_pad(f"{kopie}:49:1: fout", bron)
            self.assertEqual(uit, f"{bron}:49:1: fout")


class Config(unittest.TestCase):
    def test_proefconfig_heeft_alle_mounts_met_proefmap_voorop(self) -> None:
        gewoon = tomllib.loads((REPO / "hugo.toml").read_text(encoding="utf-8"))
        proef = tomllib.loads(
            (REPO / "hugo.proef.toml").read_text(encoding="utf-8")
        )
        eerste, *rest = proef["module"]["mounts"]
        self.assertEqual(
            eerste, {"source": "generated/proef/content", "target": "content"}
        )
        self.assertEqual(rest, gewoon["module"]["mounts"])


if __name__ == "__main__":
    unittest.main()
