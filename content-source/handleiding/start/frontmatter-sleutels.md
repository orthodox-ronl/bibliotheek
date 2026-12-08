---
title: "Frontmatter-sleutels"
linkTitle: "Frontmatter-sleutels"
weight: 88
nav_sort: weight
---

# Frontmatter-sleutels

**Frontmatter** is het blokje bovenin een bestand, tussen twee regels met
`---`. Daar staan sleutels als `weergave:` of `publicatiestatus:` met een
waarde erachter. Deze pagina zegt per sleutel wat hij doet en welke waarden
mogen.

Zoek je in de [handleiding](../zoeken-in-de-handleiding/) op een sleutel
(met of zonder dubbele punt, bijvoorbeeld `weergave` of `weergave:`), dan
komt het kopje van die sleutel bovenaan.

Er zijn drie plekken waar frontmatter staat:

- in een **`.vsa` of `.mvsa`**: wat het stuk *is* (soort, toon, taal, bron);
- in de **`index.md` van een uitvoeringsvorm**: hoe de pagina zich gedraagt
  (weergave, publicatiestatus, gebreken);
- op **elke pagina**: titel en volgorde in menu's.

Welke sleutels in een `.vsa` mogen staan, bepaalt
`docs/specs/vsa-frontmatter.md`; sleutels die daar niet staan worden door
[frontmatter-canoniek](../../scripts/frontmatter-canoniek/) weggehaald.

{{< frontmatter-sleutels >}}
