---
title: ".mvsa: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# .mvsa: als het misgaat

Algemeen over meldingen: [Foutmeldingen](../../scripts/foutmeldingen/). Meer over publiceren: [Als het misgaat](../../publiceren/als-het-misgaat/).

{{< niveau stap >}}
| Wat je ziet | Wat het betekent | Wat je doet |
| --- | --- | --- |
| `mvsa validate` meldt een error over aantallen | In een maat hebben de regels niet evenveel posities | Tel per maat de lettergrepen op `L:` en de noten op elke stem; houd de maatstrepen onder elkaar |
| Error over een regel | De regel begint niet met een geldige naam gevolgd door `:` | Controleer `L:`, `S:`, `A:`, `T:`, `B:` |
| Error `MVSA-STEM-LETTER` | Een stemnaam begint niet met `S`, `A`, `T` of `B` | Hernoem de regel, bijvoorbeeld `B2:` voor een tweede bas |
| Error `MVSA-STEM-LEAD` | In een systeem ontbreekt de gewone stem (`S`, `A`, `T` of `B`) | Voeg die regel toe. Alleen een extra stem zoals `B2:` mag je weglaten |
| Error `MVSA-MARKER-DUP` | Twee regels in een systeem hebben dezelfde naam, bijvoorbeeld twee keer `B:` | Noem de tweede `B2:` |
| Error `MVSA-MARKERS` | De stemregels staan niet overal in dezelfde volgorde | Gebruik overal dezelfde volgorde, bijvoorbeeld `S`, `A`, `T`, `B`, `B2` |
| Error: lege regel midden in een systeem | Een lege regel sluit het systeem af | Haal de lege regel tussen `L:` en `S:` weg |
{{< /niveau >}}

{{< niveau opties >}}
| Situatie | Reden | Oplossing |
| --- | --- | --- |
| Error: EHM op een lyrics-regel (`L/:`) | Een lyrics-regel heeft geen hoogtestijl | Haal het teken weg |
| Systemen in één sectie hebben andere regelnamen | Alle systemen van een sectie hebben dezelfde regelidentifiers in dezelfde volgorde | Gelijktrekken |
| Warning: onbekend `@`-keyword | Onbekende directives mogen, maar geven een warning | Spelfout? Zie [Naslag](../naslag/#directives) |
| `@sectie` en `@speelplan` in één bestand | Nog niet toegestaan | Splitsen; zie [Naslag](../naslag/#directives) |
| Een Coria-bestand mist de tweede lyrics-laag | Alleen de primaire `L` gaat mee | Bekende beperking |
| Opmaak lijkt losgelaten na `mvsa mscz` | `.mscz` is afgeleid | Wijzig de `.mvsa` en maak opnieuw |
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/mvsa/opnemen-en-publiceren/" "Naslag|/handleiding/mvsa/naslag/" >}}
