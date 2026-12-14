"""Tests voor lyrics-sync (zonder MuseScore / text_export-heavy pad)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import sync_lyrics_products as sync


class CollectLyricSourcesTests(unittest.TestCase):
    def test_mscz_is_geen_bron(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.mvsa").write_text("L: a\n", encoding="utf-8")
            (root / "b.mscz").write_bytes(b"PK")
            names = {p.name for p in sync.collect_lyric_sources(root)}
            self.assertEqual(names, {"a.mvsa"})


if __name__ == "__main__":
    unittest.main()
