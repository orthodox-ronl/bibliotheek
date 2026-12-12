---
title: "Tekstblad: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# Tekstblad: als het misgaat

{{< niveau stap >}}
| Wat je ziet | Wat het betekent | Wat je doet |
| --- | --- | --- |
| Hugo waarschuwt dat `.tekstblad.scherm.html` ontbreekt | Er staat notatie in, maar de schermtekening is niet gemaakt | `scripts\products.cmd --kinds tekstblad <map>` |
| Het tekstblad verschijnt als eigen pagina | `build: render: never` ontbreekt | Frontmatter aanvullen |
| De notatie staat als ruwe tekens op het scherm | Schermtekening verouderd | Opnieuw `products --kinds tekstblad --force` |
{{< /niveau >}}

{{< niveau opties >}}
| Situatie | Oplossing |
| --- | --- |
| `products --kinds tekstblad` doet niets | Geen `::: vsa-notatie`-blok, of map staat in `input\` / heeft `manueel: true` |
| Notatieblok geeft een fout | Valideer de VSA-regels apart ([VSA: maken en wijzigen](../../vsa/maken-en-wijzigen/)) |
| PDF ontbreekt lokaal | `scripts\pdf.cmd`; op de site bouwt de Pages-bouw hem |
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/tekstblad/opnemen-en-publiceren/" "Naslag|/handleiding/tekstblad/naslag/" >}}
