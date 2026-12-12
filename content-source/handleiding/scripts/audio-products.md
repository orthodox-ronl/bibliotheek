---
title: "products — audio"
linkTitle: "products (audio)"
weight: 107
---

# NAME

`scripts\products.cmd --kinds audio` — preview-`.mp3` maken bij een bibliotheek-bron
(gewoon product-spoor; ook via `products` / `products --kinds all`)

# SYNOPSIS

```cmd
scripts\products.cmd --kinds audio [pad] [--force] [--dry-run]
```

# DESCRIPTION

Maakt naast een bibliotheek-bron een **afspeelbaar mp3-bestand** zodat
koorleden op de site op **Beluisteren** kunnen klikken. Per brontype een
eigen sibling:

| Bron | Audio-product |
| --- | --- |
| `{stam}.mvsa` | `{stam}.mvsa.mp3` |
| `{stam}.mscz` (basispartituur) | `{stam}.mscz.mp3` |
| `{stam}.vsa` | `{stam}.vsa.mp3` |

Het script schrijft een **herkomststempel** in het mp3-bestand (zelfde
velden als bij PDF/MXL: hash van de bron, wanneer gemaakt). Zo ziet
`check` later of de bron is gewijzigd terwijl het mp3 nog oud is.
`products --kinds mvsa` / `vsa` / `mscz` zet die stempel ook als tooling
eerst een kaal mp3 schreef — anders zou `check` `unstamped_mp3` melden.

Zoekt onder het opgegeven pad (of, zonder pad, onder
`content-source\catalogus`). Korte paden mogen — zie
[bestand of map](../invoer-bestand-of-map/). Overgeslagen: `input\`,
mappen met `manueel: true`, import-siblings `*.mscz.mvsa`,
`.print.mscz`, en afgeleide `*.vsa.mscz` / `*.mvsa.mscz` (die maken
anders `*.mvsa.mscz.mp3`). Zo’n afgeleide wél als bron: geef het
bestand expliciet als pad op de commandoregel.

Onder de motorkap: tooling-CLI `vsa mp3` / `mvsa mp3` / `mscz mp3`
(eigen audio-generator, geen MuseScore; uitvoer met `-o`; alleen een `.mscz`-bron heeft MuseScore nodig voor `.mscz` naar `.mxl`). Bij `.vsa` syllabificeert het script eerst
in een **tijdelijk** bestand (zelfde als `products --kinds vsa` voor Coria),
zodat Beluisteren dezelfde lettergreep-noten heeft als Oefenen; de canonieke
`.vsa` blijft ongewijzigd. CI genereert **geen** audio; jij wel lokaal,
daarna committen.

**Belangrijk:** elke catalogus-`.mvsa` / basis-`.mscz` / `.vsa` (buiten
handmatige mappen) hoort een passende `.mp3` te hebben — dezelfde scope
als de Coria-`.mxl`. Audio is een **lokaal product**: je maakt het
op jouw pc, niet in de CI. Ontbreekt of veroudert een mp3, dan meldt
`check` (en dus `fix`) dat op jouw pc als probleem; maak hem met dit script
(of [products](../products/)) en commit hem mee. In de CI (`CI=true`) is
een ontbrekende of verouderde mp3 alleen een melding, geen fout; een mp3
zonder bron blijft overal een fout.

De mp3 hangt alleen af van de bron: `.mvsa` wordt een afspeel-MusicXML
(playback-`.mxl`, zonder tussenstap) en daarna door de eigen audio-generator tot audio
gemaakt (piano uit `static/inzet-klanken`), met de stilte aan het eind weggeknipt (ffmpeg). Notenplaatjes
(svg) spelen er geen rol in. Andere formaten (`ogg`, `wav`) kan de tooling
ook maken (`mvsa ogg`, `mvsa wav`); die zijn geen vast product en staan niet
in git.

# OPTIONS

| Optie | Betekenis |
| --- | --- |
| `--force` | Bestaande mp3’s overschrijven |
| `--dry-run` | Alleen tonen wat er zou gebeuren |

# EXAMPLES

```cmd
scripts\products.cmd --kinds audio alleluia\toon-1-kiev\groningen
scripts\products.cmd --kinds audio tropaar\maandag-toon-4\hemelum --force
```

# WHEN

Als je Beluisteren wilt tonen op een bladermap, of als `check --strict`
meldt dat een bestaand `.mp3` verouderd is.

# SEE ALSO

- [check](../check/)
- [Publicatiecontrole](/handleiding/start/publicatiecontrole/)
- Werktraject: [audio](/handleiding/werktrajecten/audio/)
