---
title: "products — mscz"
linkTitle: "products (mscz)"
weight: 100
---

# NAME

`scripts\products.cmd --kinds mscz` — Coria-`.mxl` en scherm-SVG maken bij een basispartituur-`.mscz`

# SYNOPSIS

```cmd
scripts\products.cmd --kinds mscz [pad] [--force] [--dry-run]
```

# DESCRIPTION

Exporteert naast een **basispartituur-`.mscz`** de sibling-bestanden die
de site gebruikt: een **Coria-`.mxl`** (`{stam}.mscz.mxl`) en een
**scherm-SVG** (`{stam}.mscz.svg`). Het script schrijft ook
herkomstinformatie (`vsa-partituur-sha256`, `vsa-generated-at`) in die
producten.

Het zoekt basispartituur-`.mscz` onder het opgegeven pad (of, zonder pad,
onder `content-source\catalogus`). Bestanden in `input\`, namen die
eindigen op `.print.mscz`, afgeleide `*.vsa.mscz` / `*.mvsa.mscz`, en
mappen met `manueel: true` worden overgeslagen. Een afgeleide
`*.mvsa.mscz` wél behandelen: geef dat bestand expliciet als pad. Geef
je een ander brontype (bijvoorbeeld een `.mvsa`), dan slaat dit spoor
over — dat is geen fout (zelfde gedrag als bij
[products](../products/)).

Onder de motorkap: tooling `mscz products` (Coria-`.mxl` + optioneel
scherm-SVG; `--skip-svg` als alleen MXL nodig is) schrijft ook
`*.products-meta.json` (schema 2) en kan kale lyrics/mp3 meeschrijven.
Versheid van mxl/svg = die meta. Lyrics- en Beluisteren-stempels zet dit
script daarna zelf. Geen fork van
VSA-tooling-exportlogica.

**Volgorde:** eerst [layout](../layout/), daarna eventueel een editslag in
MuseScore 4, daarna dit commando — niet meteen producten maken als je nog gaat
editen. De CI («Producten in CI») maakt deze producten normaal; lokaal slaat dit commando ze over,
tenzij je `--force-musescore` (of `--force`) of `BIEB_MUSESCORE_LOKAAL=1` gebruikt; `check` meldt dan «wacht op CI».
Zie [Pc en GitHub](/handleiding/start/producten-pc-en-github/).

# OPTIONS

| Optie | Betekenis |
| --- | --- |
| `--force` | Bestaande MXL/SVG overschrijven |
| `--dry-run` | Alleen tonen wat er zou gebeuren |

# EXAMPLES

```cmd
scripts\products.cmd --kinds mscz
scripts\products.cmd --kinds mscz content-source\catalogus\trisagion --force
```

# WHEN

Als de basispartituur-`.mscz` inhoudelijk en qua layout klaar is voor
publicatie, of als `check --strict` meldt dat MXL/SVG
verouderd of zonder stamp is.

# SEE ALSO

- [check](../check/)
- [layout](../layout/)
- Workflow: [Coria en SVG](/handleiding/mscz/pdf-en-coria/)
- [Publicatiecontrole](/handleiding/start/publicatiecontrole/)
