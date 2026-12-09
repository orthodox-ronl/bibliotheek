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
{{< begrip "coria" >}}, de schermpartituur ({{< formaat "from-ir" >}}, via het tussenbestand {{< formaat "score-ir" >}}) maak je lokaal:

```cmd
scripts\products.cmd --kinds mvsa content-source\catalogus\<zangstuk>
```

Daarna leg je het `.mvsa` samen met de nieuwe bestanden vast ({{< begrip "commit" >}}). `scripts\plan.cmd` laat zien wat nog moet.
{{< /niveau >}}

{{< niveau opties >}}
| Naar | Commando | Opmerking |
| --- | --- | --- |
| {{< formaat "mxl" "MusicXML (.mxl, Coria)" >}} | `mvsa mxl [--section S] [--translit]` | `--translit-modus latn\|cyrl`, `--translit-as-parts` |
| {{< formaat "mscz" "MuseScore (.mscz)" >}} | `mvsa mscz [--layout PROFIEL] ...` | Nodig MuseScore 4; opmaakopties voor afstanden en lettertypen |
| {{< formaat "pdf" "PDF" >}} | `mvsa pdf` | Los gereedschap; de blad-PDF van de site bouwt de Pages-bouw |
| {{< formaat "svg" "SVG" >}} | `mvsa svg [--engine musescore\|eigen] [--view notes\|vsa-notes\|vsa] [--transparent]` | `--engine eigen` is de eigen muziekrenderer (zonder MuseScore, met `--view` voor de weergave); `musescore` (standaard) door de CI gemaakt (ook transliteratie en secties), lokaal alleen met `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1` |
| {{< formaat "mp3" "Audio" >}} | `mvsa mp3 \| ogg \| wav` | |
| {{< formaat "score-ir" "Score-IR" >}} | `mvsa score-ir` | Lokaal; tijdelijk tussenbestand van de schermpartituur, staat niet in git |
| {{< formaat "lyrics" "Platte tekst" >}} | `mvsa text` | Zoekindex |
| {{< formaat "mvsa-vsa" "Eenstemmige .vsa" >}} | `mvsa vsa [--voice S\|all]` | Product `{stam}.mvsa.vsa`, geen tweede bron |
| Genormaliseerd / getransponeerd | `mvsa normalize`, `mvsa transpose` | |
| Alle producten van een bron | `scripts\products.cmd --kinds mvsa` | Afgeleiden: `.mvsa.mxl`, `.mvsa.from-ir.musicxml`, `.mvsa.svg` |

Verlies: alleen de eerste lyrics-laag (`L`) gaat naar MusicXML; blokhergebruik wordt niet uitgevoerd. Een `.mscz` dat je hier
uit haalt is een afgeleide; de bron blijft de `.mvsa`. Alle opties: [Naslag](../naslag/#commandos).
{{< /niveau >}}

{{< navbuttons "Binnenhalen|/handleiding/mvsa/binnenhalen/" "Opnemen en publiceren|/handleiding/mvsa/opnemen-en-publiceren/" >}}
