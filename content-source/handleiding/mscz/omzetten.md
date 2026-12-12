---
title: ".mscz omzetten"
linkTitle: "Omzetten"
weight: 25
---

# .mscz omzetten

**Wat je nu doet:** uit een `.mscz` andere vormen laten maken. Het totaaloverzicht van alle bestandsvormen staat op
[Omzetten: van-naar](../../omzetten/#van-mscz).

**Dit gaat ervan uit dat** je MuseScore **4** hebt, in de map `bibliotheek` op je pc werkt
([Wat heb je nodig](../../start/wat-heb-je-nodig/)) en dat je `.mscz` in de catalogus staat
(zie [Maken en wijzigen](../maken-en-wijzigen/) en [Binnenhalen](../binnenhalen/)).

{{< niveau stap >}}
Een nieuwe `.mscz` zet je om naar een `.mvsa` (`mscz mvsa`): daaruit tekent de eigen muziekrenderer het plaatje en
maakt `fix` de rest. Het bestand voor {{< begrip "coria" >}} (`.mscz.mxl`) maakt MuseScore op jouw pc. Wat op jouw pc
nog moet gebeuren, laat `scripts\plan.cmd` zien.

| Je wilt... | Waarom | Wat je doet |
| --- | --- | --- |
| Het plaatje en Coria op de site | Koorleden zien en oefenen het stuk | Omzetten naar `.mvsa` (`mscz mvsa`), daarna `scripts\fix.cmd --strict` en op GitHub zetten |
| Alleen even een PDF voor jezelf | Proefdruk | In MuseScore: Bestand, Exporteren, PDF |
| De tekst bewerken als tekstbestand | Sneller typen of vergelijken | `mscz mvsa` (zie hieronder, *Alle opties*) |
{{< /niveau >}}

{{< niveau opties >}}
| Naar | Commando | Opmerking |
| --- | --- | --- |
| {{< formaat "mscz" >}} (opnieuw) | `mscz normalize` (in de bibliotheek: `scripts\layout.cmd`) | Na elke MuseScore-wijziging |
| {{< formaat "mxl" "MusicXML (.mxl)" >}} | `mscz mxl` | MuseScore op je pc (`fix` doet het) |
| {{< formaat "svg" "SVG" >}} | `mscz svg` | Los gereedschap; geen vast product meer |
| {{< formaat "pdf" "PDF" >}} | `mscz pdf` | Los gereedschap; de blad-PDF van de site bouwt de Pages-bouw |
| {{< formaat "mp3" "Audio" >}} | `mscz mp3` | Voor Beluisteren; standaard via `products --kinds audio` |
| {{< formaat "mvsa" >}} | `mscz mvsa` | **Bewerkvorm**: niet ongewijzigd in de catalogus; sibling `.mscz.mvsa` via `scripts\import-mvsa.cmd` |
| {{< formaat "lyrics" "Platte tekst" >}} | `mscz text` | Zoekindex |
| {{< formaat "score-ir" "Score-IR" >}} | `mscz score-ir` | Tijdelijk tussenbestand van de schermpartituur; staat niet in git |
| Vergelijken | `mscz compare` | Controleren of `.mscz` en `.mvsa` bij elkaar passen |

Verlies: een `.mscz` terug uit `.mxl` of `.mvsa` bewaart de opmaak niet; werk daarom altijd in de `.mscz` zelf
en zie de andere vormen als afgeleiden. Alle producten van een bron samen: `scripts\products.cmd --kinds mscz`.
Zie ook [Afgeleiden bijwerken](../afgeleiden/) en [Naslag](../naslag/#commandos).
{{< /niveau >}}

{{< navbuttons "Binnenhalen|/handleiding/mscz/binnenhalen/" "Opnemen en publiceren|/handleiding/mscz/opnemen-en-publiceren/" >}}
