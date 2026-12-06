"""Entry: stage gewijzigde bronnen (zelfde selectie als commit, zonder -m)."""

from __future__ import annotations

import sys

from commit_sources import main

if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="stage_sources", mode="stage"))
