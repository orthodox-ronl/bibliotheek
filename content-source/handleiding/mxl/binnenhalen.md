---
title: "MusicXML binnenhalen"
linkTitle: "Binnenhalen"
weight: 15
---

# MusicXML binnenhalen

**Wat je nu doet:** een MusicXML-bestand (`.mxl`, `.musicxml`, `.xml`) uit een ander programma, van een site of uit een andere repository geschikt maken voor de bibliotheek.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)), MuseScore 4
hebt en het {{< begrip "doel-id" >}} weet.

{{< niveau stap >}}
1. Zet het bestand in `content-source\input\<herkomst>\` (de {{< begrip "werkbank" >}}); laat de naam staan.
2. `scripts\update-werkvoorraad.cmd`, en vul in `input\werkvoorraad.md` het doel-id in.
3. Bekijk eerst wat het script ziet, zonder iets te schrijven:

   ```cmd
   scripts\opkuisen.cmd content-source\input\<herkomst>\<bestand>.mxl --analyze
   ```

4. Schoon op naar een tussenmap:

   ```cmd
   scripts\opkuisen.cmd content-source\input\<herkomst>\<bestand>.mxl -o content-source\input\_werk\<stam>\<stam>.mxl
   ```

5. Maak er een MuseScore-bestand van met de vaste opmaak:

   ```cmd
   scripts\layout.cmd content-source\input\_werk\<stam>\<stam>.mxl -o content-source\input\_werk\<stam>\<stam>.mscz
   ```

6. Verder bij [MuseScore: Maken en wijzigen](../../mscz/maken-en-wijzigen/). Liever als tekst? Zie [Omzetten](../omzetten/).
{{< /niveau >}}

{{< niveau opties >}}
| Wat | Hoe |
| --- | --- |
| Herkomst bepalen | Het script bepaalt de soort (het programma waaruit het komt, of generiek MusicXML) vooral aan de inhoud; forceren met `--assume <soort>` |
| Alleen rapport | `--analyze` of `--dry-run` |
| In één run ook layout | `--layout` (daarna normaliseren) |
| Een map | Recursief; vraagt bevestiging met geschatte duur, `-y` slaat dat over |
| `.cap` / `.capx` | Geweigerd: eerst met het programma zelf naar `.mxl` |
| `*.print.mscz` | Geweigerd: zie [Print-.mscz](../../mscz/7-print-mscz/) |
| Stemmen verkeerd gerangschikt | Doet het script niet voor je; herschik in MuseScore ([Opkuisen](../../mscz/2-opkuisen/)) |

Algemeen: zware opkuis in de werkbank (met `-o` naar `input\_werk\`), gericht herstel in de catalogus. `content-source\input` zelf blijft ongemoeid.
{{< /niveau >}}

**Klaar als:** je een genormaliseerd `.mscz` (of een `.mvsa`) in `input\_werk\<stam>\` hebt en het doel-id in de werkvoorraad staat.

{{< navbuttons "Maken en wijzigen|/handleiding/mxl/maken-en-wijzigen/" "Omzetten|/handleiding/mxl/omzetten/" >}}
