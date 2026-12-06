---
title: ".mvsa opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# .mvsa opnemen en publiceren

**Wat je nu doet:** van {{< begrip "werkbank" >}} naar {{< begrip "catalogus" >}} en koormap. De volledige uitleg staat onder
[Publiceren](../../publiceren/) en [Levenscyclus](../../start/levenscyclus/).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, dat je `.mvsa` in de werkbank staat en
`mvsa validate` slaagt, en dat het {{< begrip "doel-id" >}} bekend is ([Binnenhalen](../binnenhalen/)). Staat het al in de catalogus: begin bij stap 3.

{{< niveau stap >}}
1. `mvsa validate <bestand>` meldt geen errors.
2. Neem het op in de catalogus: `scripts\bieb.cmd accepteer` ([Opnemen](../../werktrajecten/opnemen-in-catalogus/)).
3. Maak de lokale producten: `scripts\products.cmd --kinds mvsa content-source\catalogus\<zangstuk>`.
4. Zet in de catalogus-`index.md` de shortcode `bieb` met het catalogus-id en in de koormap hetzelfde id ([Catalogus en koormap](../../publiceren/bladermap/)).
5. `scripts\check.cmd --strict`. "wacht op CI" voor de SVG is goed.
6. Leg bron en producten samen vast ({{< begrip "commit" >}}) en zet ze op GitHub; de {{< begrip "ci" >}} maakt de SVG's en zet ze in een
   pull request «Producten opnieuw gemaakt in CI». Controleer een plaatje, klik **Merge** en haal binnen met `git pull`
   ([Pc en GitHub](../../start/producten-pc-en-github/)). Draai ook `scripts\fix.cmd --strict` twee keer; de tweede keer meldt niets.
{{< /niveau >}}

{{< niveau opties >}}
- Bron en producten horen in één commit; `{stam}.mvsa.mxl` en `{stam}.mvsa.svg` krijgen `vsa-source-sha256` als herkomststempel.
- In één bladermap mag ook een `.mscz` staan; elk spoor houdt eigen siblings bij. Import-siblings `{stam}.mscz.mvsa` horen bij [import-mvsa](../../scripts/import-mvsa/).
- Een fragment van een `.mvsa` op een pagina: `@sectie id` en de verwijzing `...@sectie-id` in een `bieb`-shortcode (alleen sectie-ids).
- `publicatiestatus`, `manueel: true` (afgeleiden zelf bijhouden: [Handmatig](../../handmatig/)) staan op de catalogus-`index.md`.
- Naar `main` alleen met uitdrukkelijk akkoord; `development` mag via auto-merge.
{{< /niveau >}}

**Klaar als:** `check --strict` geen fouten meldt (behalve "wacht op CI") en bron en producten samen gecommit zijn.

{{< navbuttons "Omzetten|/handleiding/mvsa/omzetten/" "Als het misgaat|/handleiding/mvsa/als-het-misgaat/" >}}
