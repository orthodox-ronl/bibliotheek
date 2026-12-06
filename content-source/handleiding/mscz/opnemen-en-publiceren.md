---
title: ".mscz opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# .mscz opnemen en publiceren

**Wat je nu doet:** van {{< begrip "werkbank" >}} naar {{< begrip "catalogus" >}} en koormap. Dit is de korte weg voor een `.mscz`; de
volledige uitleg staat onder [Publiceren](../../publiceren/) en [Levenscyclus](../../start/levenscyclus/).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, dat je `.mscz` in de werkbank staat en
genormaliseerd is, en dat het {{< begrip "doel-id" >}} bekend is (zie [Binnenhalen](../binnenhalen/)). Staat het al in
de catalogus, begin dan bij stap 3.

{{< niveau stap >}}
1. Het bestand is genormaliseerd (`scripts\layout.cmd`) en je hebt het in MuseScore nagekeken.
2. Neem het op in de catalogus: `scripts\bieb.cmd accepteer` (zie [Opnemen](../../werktrajecten/opnemen-in-catalogus/)).
3. Zet in de catalogus-`index.md` de shortcode `bieb` met de catalogus-id, en in de slotpagina van de koormap
   hetzelfde id; zie [Catalogus en koormap](../../publiceren/bladermap/).
4. `scripts\check.cmd --strict`. Meldt die "wacht op CI" voor het plaatje en het Coria-bestand, dan is dat goed.
5. Leg je wijziging vast ({{< begrip "commit" >}}) en zet haar op GitHub. De {{< begrip "ci" >}} maakt dan het plaatje en het Coria-bestand
   en zet ze in een pull request «Producten opnieuw gemaakt in CI». Controleer een plaatje, klik **Merge** en haal binnen met `git pull`
   ([Pc en GitHub](../../start/producten-pc-en-github/)). Draai `scripts\fix.cmd --strict` twee keer; de tweede keer meldt niets.
{{< /niveau >}}

{{< niveau opties >}}
- `publicatiestatus` en `automatische_inhoud` staan op de catalogus-`index.md`; `manueel: true` slaat de
  automatische producten over ([Handmatig](../../handmatig/)).
- `gebreken: true` markeert een bekend gebrek (rode stempel); dat is iets anders dan `manueel`.
- De CI maakt `{stam}.mscz.mxl` en `{stam}.mscz.svg` en levert ze als pull request die je merget; de blad-PDF maakt de Pages-bouw.
- Naar `main` gaat een wijziging alleen met uitdrukkelijk akkoord; `development` mag via auto-merge.
- Producten lokaal afdwingen kan met `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1`; dat is de uitzondering.
{{< /niveau >}}

**Klaar als:** `check --strict` geen fouten meldt (alleen "wacht op CI") en de CI-producten er na het pushen staan.

{{< navbuttons "Omzetten|/handleiding/mscz/omzetten/" "Als het misgaat|/handleiding/mscz/als-het-misgaat/" >}}
