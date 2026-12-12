---
title: "Wat doet je pc, wat doet GitHub"
linkTitle: "Pc en GitHub"
weight: 18
---

# Wat doet je pc, wat doet GitHub

{{< cue >}}
- Na een wijziging in een bron: `scripts\fix.cmd --strict` (twee keer; de tweede keer meldt niets).
- Notenplaatjes maakt niemand als bestand: de site tekent ze zelf bij het bouwen (eigen muziekrenderer).
- Audio (`.mp3`) maak je op je eigen pc en commit je mee. Dat gaat met de eigen audio-generator van VSA-tooling, dus zonder MuseScore.
{{< /cue >}}

**Wat je nu doet:** begrijpen welk werk je pc doet en welk werk GitHub
doet, zodat je weet wanneer je iets moet doen.

## Geen MuseScore-plaatjes meer

Vroeger tekende MuseScore de notenplaatjes (`.svg`), en deed GitHub dat op
één vaste plek zodat ze overal hetzelfde waren. Dat is voorbij: het scherm en
de blad-pdf gebruiken de **eigen muziekrenderer**. Die tekent de noten bij het
bouwen van de site en bij het maken van de blad-pdf, op elke computer
hetzelfde. Er zijn dus geen `{stam}.mvsa.svg`-bestanden meer om te
controleren, te mergen of te wachten op.

De enige uitzondering is een handgemaakt print-blad
(`{stam}.print.mscz` met zijn `.print.mscz.svg`): dat exporteer je zelf in
MuseScore en het blijft zoals jij het maakt.

## Wat doet wie

| Wat | Wie |
| --- | --- |
| MusicXML, score-IR, lyrics, blad-PDF's, zoekindex | **Je pc**, met `scripts\fix.cmd --strict` (blad-pdf's bouwt ook de Pages-bouw) |
| Geluid (`.mp3`) | **Je pc** (eigen generator); daarna commit je de mp3 mee |
| Notenplaatjes op de site en in de blad-pdf | **De eigen muziekrenderer**, bij het bouwen |
| Het stuk zelf (`.vsa`, `.mvsa`) | **Jij** |
| Een `.mscz` van iemand anders omzetten naar `.mvsa` | **Jij**, met `mscz mvsa` (MuseScore op je pc) |

## Een stuk wijzigen of toevoegen: stap voor stap

1. Pas je bron aan (`.vsa` of `.mvsa`) en sla op.
2. Open PowerShell in `C:\Git\orthodox-ronl\bibliotheek` en draai:

   ```cmd
   scripts\fix.cmd --strict
   ```

   Doe dit **twee keer**. De tweede keer moet melden dat er niets meer te
   doen is. Zo niet: plak de melding aan Claude.
3. Commit en push (Cursor: Source Control, of `scripts\commit.cmd`).
4. GitHub bouwt de site. Er komt geen extra pull request meer met plaatjes.

## Audio: de mp3

De mp3 maakt de eigen audio-generator van VSA-tooling, op jouw pc (de piano komt uit de klanken in `static/inzet-klanken`, dezelfde als bij de inzet). `fix` maakt
ontbrekende of verouderde mp3's voor je. Heb je een stuk gewijzigd en heb je
de mp3 nog niet vernieuwd, dan meldt `check` dat op je pc als probleem. In de
CI op GitHub is dat alleen een melding: de bouw blijft doorgaan.

## Wat als iets misgaat

- **Je tweede `fix`-run meldt toch iets:** plak de melding aan Claude;
  dit hoort niet voor te komen.
- **Een stuk toont geen noten:** draai `scripts\fix.cmd --strict`; werkt het
  dan nog niet, plak de melding aan Claude.

# SEE ALSO

- [fix](../../scripts/fix/)
- [check](../../scripts/check/)
- [products](../../scripts/products/)
- [Publicatiecontrole](../publicatiecontrole/)
