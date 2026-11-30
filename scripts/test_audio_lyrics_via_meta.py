"""audio- en lyrics-sporen: versheid uit products-meta (vsa/mvsa), zonder MuseScore."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_audio_products as check_audio
import check_lyrics_products as check_lyrics
import sync_audio_products as sync_audio
import sync_lyrics_products as sync_lyrics
from product_regen import RegenPolicy
from street_meta import write_products_meta

POLICY = RegenPolicy()


def _bron(tmp: str, naam: str = "lied.vsa") -> Path:
    bron = Path(tmp) / naam
    bron.write_text("L: a\n", encoding="utf-8")
    return bron


class AudioMetaTests(unittest.TestCase):
    def test_slot_volgt_meta_en_bron(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bron = _bron(tmp)
            mp3 = Path(tmp) / "lied.vsa.mp3"
            mp3.write_bytes(b"mp3")
            kind = sync_audio.AudioKind()
            # geen meta, geen stempel: niet vers
            self.assertFalse(kind.slots_for(bron, POLICY)[0].stamp_ok)
            write_products_meta(bron, {"mp3": mp3})
            self.assertTrue(kind.slots_for(bron, POLICY)[0].stamp_ok)
            bron.write_text("L: b\n", encoding="utf-8")
            self.assertFalse(kind.slots_for(bron, POLICY)[0].stamp_ok)

    def test_check_geen_problemen_bij_geldige_meta_en_wel_bij_gewijzigde_bron(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bron = _bron(tmp)
            mp3 = Path(tmp) / "lied.vsa.mp3"
            mp3.write_bytes(b"mp3")
            write_products_meta(bron, {"mp3": mp3})
            job = sync_audio.AudioJob(bron, sync_audio.SOURCE_KIND_VSA)
            self.assertEqual(check_audio.check_one(job).issues, [])
            bron.write_text("L: b\n", encoding="utf-8")
            kinds = [i.kind for i in check_audio.check_one(job).issues]
            self.assertEqual(kinds, ["meta_stale"])

    def test_sync_schrijft_meta_voor_mp3(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bron = _bron(tmp, "lied.mvsa")
            job = sync_audio.AudioJob(bron, sync_audio.SOURCE_KIND_MVSA)

            def _maak(_job, mp3: Path) -> None:
                mp3.write_bytes(b"mp3")

            with mock.patch.object(sync_audio, "_run_audio", _maak):
                sync_audio.sync_one(job, dry_run=False)
            self.assertTrue(sync_audio.AudioKind().slots_for(bron, POLICY)[0].stamp_ok)
            self.assertEqual(check_audio.check_one(job).issues, [])


class LyricsMetaTests(unittest.TestCase):
    def test_slot_en_check_volgen_meta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bron = _bron(tmp)
            lyr = sync_lyrics.product_path_for_source(bron)
            lyr.write_text("tekst\n", encoding="utf-8")
            kind = sync_lyrics.LyricsKind()
            self.assertFalse(kind.slots_for(bron, POLICY)[0].stamp_ok)
            write_products_meta(bron, {"lyrics": lyr})
            self.assertTrue(kind.slots_for(bron, POLICY)[0].stamp_ok)
            self.assertEqual(check_lyrics.check_one(bron).issues, [])
            bron.write_text("L: b\n", encoding="utf-8")
            self.assertFalse(kind.slots_for(bron, POLICY)[0].stamp_ok)
            kinds = [i.kind for i in check_lyrics.check_one(bron).issues]
            self.assertEqual(kinds, ["meta_stale"])

    def test_sync_schrijft_meta_voor_lyrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bron = _bron(tmp)
            with mock.patch.object(sync_lyrics, "_extract_plain", return_value="tekst"):
                sync_lyrics.sync_one(bron, dry_run=False)
            self.assertTrue(sync_lyrics.LyricsKind().slots_for(bron, POLICY)[0].stamp_ok)
            self.assertEqual(check_lyrics.check_one(bron).issues, [])


if __name__ == "__main__":
    unittest.main()


class RestampIdempotentTests(unittest.TestCase):
    def test_restamp_raakt_kloppende_stempels_niet_aan(self) -> None:
        import street_consumer_stamps as sc

        with tempfile.TemporaryDirectory() as tmp:
            bron = _bron(tmp, "lied.mvsa")
            lyr = sync_lyrics.product_path_for_source(bron)
            lyr.write_text("tekst\n", encoding="utf-8")
            self.assertTrue(sc.restamp_lyrics_sibling(bron))  # eerst: stempelen
            voor = lyr.read_bytes()
            self.assertFalse(sc.restamp_lyrics_sibling(bron))  # nu: niets doen
            self.assertEqual(lyr.read_bytes(), voor)
