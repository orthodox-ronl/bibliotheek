---
title: ".mvsa: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# .mvsa: als het misgaat

Algemeen over meldingen: [Foutmeldingen](../../scripts/foutmeldingen/). Meer over publiceren: [Als het misgaat](../../publiceren/3-als-het-misgaat/).

{{< niveau stap >}}
| Wat je ziet | Wat het betekent | Wat je doet |
| --- | --- | --- |
| `mvsa validate` meldt een error over aantallen | In een maat hebben de regels niet evenveel posities | Tel per maat de lettergrepen op `L:` en de noten op elke stem; houd de maatstrepen onder elkaar |
| Error over een regel | De regel begint niet met een geldige naam gevolgd door `:` | Controleer `L:`, `S:`, `A:`, `T:`, `B:` |
| Error: lege regel midden in een systeem | Een lege regel sluit het systeem af | Haal de lege regel tussen `L:` en `S:` weg |
| `check` meldt "wacht op CI" voor een SVG | De CI maakt die | Niets; zet je wijziging op GitHub |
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
