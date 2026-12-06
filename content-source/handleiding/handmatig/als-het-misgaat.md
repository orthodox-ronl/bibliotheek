---
title: "Handmatig: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# Handmatig: als het misgaat

{{< niveau stap >}}
| Wat je ziet | Wat het betekent | Wat je doet |
| --- | --- | --- |
| `check` eist ineens Coria en plaatjes voor het blad | `manueel: true` ontbreekt, of het bestand is hernoemd naar een gewoon `.mscz` | Zet `manueel: true` terug |
| Gele melding op de pagina | Dat hoort bij `manueel` | Niets |
| Het blad wordt niet bijgewerkt na een wijziging | De scripts slaan het over | Exporteer zelf opnieuw |
{{< /niveau >}}

{{< niveau opties >}}
| Situatie | Oplossing |
| --- | --- |
| `layout` weigert het bestand | `*.print.mscz` wordt niet genormaliseerd; bedoeld gedrag |
| Afgeleide verouderd, maar `manueel: true` staat | Jij houdt die bij; vervang het bestand |
| Hernoemen van `.print.mscz` naar `.mscz` | Kan alleen met `manueel: true`; anders eist `check` basispartituur-producten |
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/handmatig/opnemen-en-publiceren/" "Naslag|/handleiding/handmatig/naslag/" >}}
