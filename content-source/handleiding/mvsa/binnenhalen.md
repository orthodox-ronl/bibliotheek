---
title: ".mvsa binnenhalen"
linkTitle: "Binnenhalen"
weight: 15
---

# .mvsa binnenhalen

**Wat je nu doet:** een meerstemmig stuk dat je van elders hebt als `.mvsa` in de bibliotheek krijgen. Het maakt niet uit
waar het vandaan komt: een `.mvsa` van een ander koor of een andere repository, een MuseScore-bestand, een MusicXML-bestand van
welk programma of site dan ook.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster
([Wat heb je nodig](../../start/wat-heb-je-nodig/)), dat `mvsa`, `mscz` en `mxl` beschikbaar zijn (VSA-tooling) en dat je het
{{< begrip "doel-id" >}} van het stuk weet.

{{< niveau stap >}}
1. Zet het bestand in `content-source\input\<herkomst>\` (de {{< begrip "werkbank" >}}), met de originele naam.
2. Draai `scripts\update-werkvoorraad.cmd` en vul in `input\werkvoorraad.md` het doel-id in.
3. Wat je hebt bepaalt wat je doet:
   - Een **`.mvsa`**: controleer met `mvsa validate <bestand>` en ga naar [Maken en wijzigen](../maken-en-wijzigen/).
   - Een **MuseScore-bestand (`.mscz`)**: `mscz mvsa <bestand>` maakt er een `.mvsa` van om verder te bewerken.
   - Een **MusicXML-bestand (`.mxl` of `.musicxml`)**: `mxl mvsa <bestand>` doet hetzelfde.
4. Het resultaat is een **bewerkvorm**: bovenaan staat een waarschuwing. Maak er met de hand een schoon bestand van
   (zie [Maken en wijzigen](../maken-en-wijzigen/)) voordat je het in de catalogus zet.
{{< /niveau >}}

{{< niveau opties >}}
| Herkomst | Commando | Let op |
| --- | --- | --- |
| `.mscz` | `mscz mvsa`; in de bibliotheek `scripts\import-mvsa.cmd` | Sibling `{stam}.mscz.mvsa` is een bewerkvorm, niet ongewijzigd als catalogusbron |
| `.mxl` / `.musicxml` | `mxl mvsa [--pitch doremi\|a-g\|vsa\|ag-vsa] [--do PITCH] [--section S] [--no-align]` | Standaard `ag-vsa`; bij ingewikkelde lyrics soms `--no-align` |
| `.vsa` (eenstemmig) | Via de sjabloon-route: [template-SATB](../../vsa/2-template-satb/) | Meerstemmige schets uit één stem |
| `.mvsa` van elders | `mvsa validate`, daarna `mvsa kuiser` | Controleer `@do`, `@mode` en het stemaantal |

Kijk daarna in [Naslag](../naslag/) of de directives en regelidentifiers kloppen. Pas als de uitvoer van `mvsa validate` schoon is, hoort het
bestand in de catalogus.
{{< /niveau >}}

**Klaar als:** je een `.mvsa` hebt dat `mvsa validate` zonder errors doorstaat en dat een doel-id heeft in de werkvoorraad.

{{< navbuttons "Maken en wijzigen|/handleiding/mvsa/maken-en-wijzigen/" "Omzetten|/handleiding/mvsa/omzetten/" >}}
