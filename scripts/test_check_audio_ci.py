"""Audio is een lokaal product: ontbrekende/verouderde mp3 is in de CI geen fout."""

from __future__ import annotations

import unittest

import check_audio_products as chk


def _status(source: str, kind: str) -> chk.FolderStatus:
    return chk.FolderStatus(
        dir="d",
        source=source,
        product="d/x.mp3",
        ok=False,
        issues=[chk.Issue(kind, "d/x.mp3", "detail")],
        fix_cmd="fix",
    )


class ScheidLokaalTests(unittest.TestCase):
    def test_lokaal_blijven_alle_problemen_een_fout(self) -> None:
        bad = [_status("d/x.mvsa", "missing_mp3"), _status("", "orphan_mp3")]
        fouten, lokaal = chk.scheid_lokaal(bad, ci=False)
        self.assertEqual(fouten, bad)
        self.assertEqual(lokaal, [])

    def test_in_ci_ontbrekende_en_verouderde_mp3_is_melding(self) -> None:
        ontbreekt = _status("d/x.mvsa", "missing_mp3")
        verouderd = _status("d/y.mvsa", "stale_mp3")
        fouten, lokaal = chk.scheid_lokaal([ontbreekt, verouderd], ci=True)
        self.assertEqual(fouten, [])
        self.assertEqual(lokaal, [ontbreekt, verouderd])

    def test_in_ci_orphan_mp3_blijft_een_fout(self) -> None:
        orphan = _status("", "orphan_mp3")
        fouten, lokaal = chk.scheid_lokaal([orphan], ci=True)
        self.assertEqual(fouten, [orphan])
        self.assertEqual(lokaal, [])


if __name__ == "__main__":
    unittest.main()
