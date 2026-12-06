---
title: "products — mvsa"
linkTitle: "products (mvsa)"
weight: 106
---

# NAME

`scripts\products.cmd --kinds mvsa` — Coria-`.mxl`, A4-PDF, koormap-SVG en
Score-IR/MusicXML (voor de knop Inzet) maken bij een catalogus-`.mvsa`

# SYNOPSIS

```cmd
scripts\products.cmd --kinds mvsa [pad] [--force] [--dry-run]
```

# DESCRIPTION

Exporteert naast een **canonieke catalogus-`.mvsa`** de siblings die
koorleden en de site gebruiken:

| Product | Bestand | Waartoe |
| --- | --- | --- |
| Coria-MXL | `{stam}.mvsa.mxl` | Afspelen / Coria-contract |
| Koormap-SVG | `{stam}.mvsa.svg` | Standaard scherm-SVG; `check` eist dit niet als from-ir er is |
| Score-IR | `{stam}.mvsa.score-ir.json` | Brug naar scherm/CoriB |
| Inzet-MusicXML | `{stam}.mvsa.from-ir.musicxml` | Bron voor de knop Inzet (beginnoten) |

Het script schrijft herkomstinformatie (`vsa-source-sha256`,
`vsa-source-kind=mvsa`, `vsa-generated-at`) in die producten.

Het zoekt `.mvsa` onder het opgegeven pad (of, zonder pad, onder
`content-source\catalogus`). Import-siblings die eindigen op
`.mscz.mvsa`, bestanden in `input\`, en mappen met
`manueel: true` worden overgeslagen. Geen passende `.mvsa`
op het pad = overslaan (geen fout; zelfde schil als
[products](../products/)).

Onder de motorkap: tooling `mvsa products` (Coria-`.mxl` + Score-IR +
from-ir; SVG alleen als dat slot nodig is, anders `--skip-svg`) schrijft
ook de herkomst-sidecar (`*.products-meta.json`, schema 2) en kan
tegelijk kale `{stam}.mvsa.lyrics.txt` en `{stam}.mvsa.mp3` zetten.
Versheid van mxl/score-ir/from-ir voor check/regen komt uit die meta.
Voor lyrics en Beluisteren-mp3 eist `check` wél bibliotheek-stempels;
daarom zet dit script die stempels meteen na de tooling-export en werkt
de meta-hashes bij. Optionele A4-PDF nog via `mvsa pdf` (layout
`partituur`, catalogus-id uit het bladermap-pad). Geen fork van
VSA-tooling-exportlogica.

De notenplaatjes (SVG, ook transliteratie en secties) maakt de CI; `.mxl` en Score-IR/from-ir maak je lokaal en
commit je met de bron (zie [Pc en GitHub](/handleiding/start/producten-pc-en-github/)). Zonder
MuseScore vernieuwt het script `.mxl` en Score-IR/from-ir (`--skip-svg`)
en meldt het ontbrekende PDF’s en SVG’s.

# OPTIONS

| Optie | Betekenis |
| --- | --- |
| `--force` | Bestaande producten overschrijven |
| `--dry-run` | Alleen tonen wat er zou gebeuren |

# EXAMPLES

```cmd
scripts\products.cmd --kinds mvsa
scripts\products.cmd --kinds mvsa content-source\catalogus\ektinia\vrede\hemelum --force
```

# WHEN

Als een catalogus-`.mvsa` klaar is voor Coria, schermpartituur
(Inzet) en eventueel koormap-SVG, of als `check --strict` meldt dat
`.mvsa.mxl` / `.score-ir.json` / `.from-ir.musicxml`
ontbreekt of verouderd is. Ontbrekende `.mvsa.svg` is geen fout zolang
from-ir geldig is.

# SEE ALSO

- [check](../check/)
- [import-mvsa](../import-mvsa/) (bewerkvorm naast `.mscz`; ander spoor)
- [Publicatiecontrole](/handleiding/start/publicatiecontrole/)
- Werktraject: [mvsa](/handleiding/werktrajecten/mvsa/)
- Spec (repo): `docs/specs/koormap-paginataal.md` — onderdeel `muziek`
