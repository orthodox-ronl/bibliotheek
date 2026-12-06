---
title: "MusicXML: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# MusicXML: als het misgaat

Algemeen over meldingen: [Foutmeldingen](../../scripts/foutmeldingen/).

{{< niveau stap >}}
| Wat je ziet | Wat het betekent | Wat je doet |
| --- | --- | --- |
| Het script weigert `.cap` of `.capx` | Dat zijn geen MusicXML | Exporteer in het programma zelf naar `.mxl` |
| "Ongeldige zip" of geen MusicXML in het `.mxl` | Het bestand is beschadigd | Vraag een nieuw exemplaar |
| Stemmen staan verkeerd door elkaar | Het script herschikt geen stemmen | Corrigeer in MuseScore ([Opkuisen](../../mscz/2-opkuisen/)) |
{{< /niveau >}}

{{< niveau opties >}}
| Situatie | Oplossing |
| --- | --- |
| Herkomst verkeerd herkend | `--assume <soort>`, eerst met `--analyze` kijken |
| `mxl validate` klaagt over meerstemmige parts | Profiel `satb` of `mono` kiezen; Coria vraagt monofone parts |
| Opmaak weg na rondje via MusicXML | Verwacht; werk in de `.mscz`-bron |
| `mxl kuiser` geeft een foutmelding | Er is nog geen specificatie; gebruik `scripts\opkuisen.cmd` |
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/mxl/opnemen-en-publiceren/" "Naslag|/handleiding/mxl/naslag/" >}}
