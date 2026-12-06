---
title: ".mvsa omzetten"
linkTitle: "Omzetten"
weight: 25
---

# .mvsa omzetten

**Wat je nu doet:** uit een `.mvsa` andere vormen laten maken. Totaaloverzicht: [Omzetten: van-naar](../../omzetten/#van-mvsa).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt ([Wat heb je nodig](../../start/wat-heb-je-nodig/)) en dat je
`.mvsa` in de catalogus staat (zie [Maken en wijzigen](../maken-en-wijzigen/) en [Binnenhalen](../binnenhalen/)).

{{< niveau stap >}}
Meestal hoef je niets om te zetten. Het plaatje (SVG) maakt de {{< begrip "ci" >}} na het pushen; het afspeelbestand voor
{{< begrip "coria" >}}, de tussenvorm (Score-IR) en de schermpartituur maak je lokaal:

```cmd
scripts\products.cmd --kinds mvsa content-source\catalogus\<zangstuk>
```

Daarna leg je het `.mvsa` samen met de nieuwe bestanden vast ({{< begrip "commit" >}}). `scripts\plan.cmd` laat zien wat nog moet.
{{< /niveau >}}

{{< niveau opties >}}
| Naar | Commando | Opmerking |
| --- | --- | --- |
| MusicXML (`.mxl`, Coria) | `mvsa mxl [--section S] [--translit]` | `--translit-modus latn\|cyrl`, `--translit-as-parts` |
| MuseScore (`.mscz`) | `mvsa mscz [--layout PROFIEL] ...` | Nodig MuseScore 4; opmaakopties voor afstanden en lettertypen |
| PDF | `mvsa pdf` | Los gereedschap; de blad-PDF van de site bouwt de Pages-bouw |
| SVG | `mvsa svg [--engine musescore\|osmd] [--transparent]` | Door de CI gemaakt (ook transliteratie en secties); lokaal alleen met `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1` |
| Audio | `mvsa mp3 \| ogg \| wav` | |
| Score-IR | `mvsa score-ir` | Lokaal; tussenvorm voor weergave |
| Platte tekst | `mvsa text` | Zoekindex |
| Eenstemmige `.vsa` | `mvsa vsa [--voice S\|all]` | Product `{stam}.mvsa.vsa`, geen tweede bron |
| Genormaliseerd / getransponeerd | `mvsa normalize`, `mvsa transpose` | |
| Alle producten van een bron | `scripts\products.cmd --kinds mvsa` | Afgeleiden: `.mvsa.mxl`, `.mvsa.score-ir.json`, `.mvsa.from-ir.musicxml`, `.mvsa.svg` |

Verlies: alleen de eerste lyrics-laag (`L`) gaat naar MusicXML; blokhergebruik wordt niet uitgevoerd. Een `.mscz` dat je hier
uit haalt is een afgeleide; de bron blijft de `.mvsa`. Alle opties: [Naslag](../naslag/#commandos).
{{< /niveau >}}

{{< navbuttons "Binnenhalen|/handleiding/mvsa/binnenhalen/" "Opnemen en publiceren|/handleiding/mvsa/opnemen-en-publiceren/" >}}
