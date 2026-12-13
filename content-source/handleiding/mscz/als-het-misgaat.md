---
title: ".mscz: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# .mscz: als het misgaat

Algemene uitleg van de opbouw van een melding: [Foutmeldingen](../../scripts/foutmeldingen/). Meer storingen bij
publiceren: [Als het misgaat](../../publiceren/als-het-misgaat/).

{{< niveau stap >}}
| Wat je ziet | Wat er aan de hand is | Wat je doet |
| --- | --- | --- |
| `scripts\layout.cmd` weigert een bestand | De naam eindigt op `.print.mscz` (koormap-vel) | Dat bestand normaliseer je niet; zie [Print-.mscz](../print-mscz/) |
| Er komen geen producten bij een bestand | Het staat in `input\`, of de map heeft `manueel: true` | Verplaats het naar de catalogus, of houd de afgeleiden zelf bij |
{{< /niveau >}}

{{< niveau opties >}}
| Situatie | Reden | Oplossing |
| --- | --- | --- |
| Afgeleide lijkt nieuwer dan de bron maar wordt als verouderd gezien | De herkomststempel (`vsa-partituur-sha256`) past niet bij de bron | Opnieuw normaliseren en laten maken; `--force` als de datum het niet laat zien |
| Opmaak lijkt "los" na een MusicXML-rondje | `.mscz` naar `.mxl` en terug gooit de opmaak weg | Werk in de `.mscz`; zie [Maken en wijzigen](../maken-en-wijzigen/) |
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/mscz/opnemen-en-publiceren/" "Naslag|/handleiding/mscz/naslag/" >}}
