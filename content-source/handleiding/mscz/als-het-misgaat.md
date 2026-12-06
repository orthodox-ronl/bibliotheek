---
title: ".mscz: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# .mscz: als het misgaat

Algemene uitleg van de opbouw van een melding: [Foutmeldingen](../../scripts/foutmeldingen/). Meer storingen bij
publiceren: [Als het misgaat](../../publiceren/3-als-het-misgaat/).

{{< niveau stap >}}
| Wat je ziet | Wat er aan de hand is | Wat je doet |
| --- | --- | --- |
| `check` meldt "wacht op CI" | Het plaatje en het Coria-bestand maakt de CI, niet jouw pc | Niets; zet je wijziging op GitHub |
| Rode banner "Basispartituur-afgeleiden niet in orde" | `.mscz.mxl` of `.mscz.svg` ontbreekt of is ouder dan het `.mscz` | Eerst normaliseren (`scripts\layout.cmd`), dan op GitHub zetten; de CI maakt ze opnieuw |
| `scripts\layout.cmd` weigert een bestand | De naam eindigt op `.print.mscz` (koormap-vel) | Dat bestand normaliseer je niet; zie [Print-.mscz](../7-print-mscz/) |
| Er komen geen producten bij een bestand | Het staat in `input\`, of de map heeft `manueel: true` | Verplaats het naar de catalogus, of houd de afgeleiden zelf bij |
{{< /niveau >}}

{{< niveau opties >}}
| Situatie | Reden | Oplossing |
| --- | --- | --- |
| `products --kinds mscz` slaat een bestand over | Overgeslagen: `input\`, `*.print.mscz`, afgeleide `*.vsa.mscz` / `*.mvsa.mscz`, mappen met `manueel: true` | Geef een afgeleide `*.mvsa.mscz` expliciet als pad als je die wel wilt |
| Producten lokaal nodig (bijvoorbeeld om te testen) | Lokaal worden ze niet gemaakt | `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1`; MuseScore 4 moet dan geïnstalleerd zijn |
| Afgeleide lijkt nieuwer dan de bron maar wordt als verouderd gezien | De herkomststempel (`vsa-partituur-sha256`) past niet bij de bron | Opnieuw normaliseren en laten maken; `--force` als de datum het niet laat zien |
| Opmaak lijkt "los" na een MusicXML-rondje | `.mscz` naar `.mxl` en terug gooit de opmaak weg | Werk in de `.mscz`; zie [Maken en wijzigen](../maken-en-wijzigen/) |
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/mscz/opnemen-en-publiceren/" "Naslag|/handleiding/mscz/naslag/" >}}
