---
title: "Wat doet je pc, wat doet GitHub"
linkTitle: "Pc en GitHub"
weight: 18
---

# Wat doet je pc, wat doet GitHub

{{< cue >}}
- Na een wijziging in een bron: `scripts\fix.cmd --strict` (twee keer; de tweede keer meldt niets).
- Notenplaatjes (svg) maakt **GitHub**, niet je pc. Ze volgen vanzelf, als pull request.
- Meldt `check` «wacht op CI»? Dat is geen fout: de plaatjes komen nog.
- Je hoeft zelf geen MuseScore-export te draaien.
{{< /cue >}}

**Wat je nu doet:** begrijpen welk werk je pc doet en welk werk GitHub
doet, zodat je weet wanneer je moet wachten en wanneer je iets moet doen.

## Waarom twee plekken

MuseScore tekent een notenplaatje op Windows net iets anders dan op
Linux (afstanden, lettertype). Maakte elke computer zijn eigen plaatjes,
dan veranderden dezelfde plaatjes steeds een beetje en zag je eindeloos
«gewijzigde» bestanden. Daarom is er **één plek** die de plaatjes maakt:
GitHub, in de workflow «Producten in CI», altijd op dezelfde manier en met
het lettertype Source Sans 3.

## Wat doet wie

| Wat | Wie |
| --- | --- |
| MusicXML, score-IR, lyrics, mp3, blad-PDF's, zoekindex | **Je pc**, met `scripts\fix.cmd --strict` |
| Notenplaatjes (`.svg`) van een `.mscz` of `.mvsa`, ook de vertaalde (`translit-latn`, `translit-cyrl`) | **GitHub** (CI) |
| Het stuk zelf (`.vsa`, `.mvsa`, `.mscz`) | **Jij** |

## Een stuk wijzigen of toevoegen: stap voor stap

1. Pas je bron aan (`.vsa`, `.mvsa` of `.mscz`) en sla op.
2. Open PowerShell in `C:\Git\orthodox-ronl\bibliotheek` en draai:

   ```cmd
   scripts\fix.cmd --strict
   ```

   Doe dit **twee keer**. De tweede keer moet melden dat er niets meer te
   doen is. Zo niet: plak de melding aan Claude.
3. Commit en push naar `development` (Cursor: Source Control, of
   `scripts\commit.cmd`).
4. GitHub ziet dat een bron veranderd is en start vanzelf de workflow
   «Producten in CI». Die maakt de ontbrekende of verouderde notenplaatjes
   en zet ze in een **pull request** met de titel «Producten opnieuw gemaakt
   in CI». Dat duurt een paar minuten, bij veel stukken tegelijk langer.
5. Open die pull request op GitHub (tabblad Pull requests), kijk naar een of
   twee plaatjes (open het `.svg`, klik zo nodig op «Display the rendered
   image»: staan noten en tekst op hun plek?) en klik **Merge**.
6. Haal daarna binnen: `git pull`. De nieuwe plaatjes staan nu ook bij jou.

Tussen stap 3 en 5 meldt `check` voor die stukken «wacht op CI». Dat is
**geen fout** en `fix` laat het met rust.

## Moet het toch sneller, of opnieuw?

- Wil je zeker weten dat álle plaatjes opnieuw gemaakt worden (bijvoorbeeld
  na een nieuw lettertype)? GitHub → Actions → «Producten in CI» → Run
  workflow → vink «force» aan. Daarna maakt de CI alles opnieuw en volgt er
  één pull request.
- Wil je het toch op je eigen pc maken (handig bij een snelle proef, maar het
  resultaat wijkt iets af van wat de CI maakt)? Gebruik
  `scripts\products.cmd --kinds mvsa --force-musescore <pad>`. Commit
  zulke lokaal gemaakte plaatjes liever niet.

## Wat als iets misgaat

- **De pull request komt niet:** kijk bij Actions of de run rood is; open hem
  en lees de laatste regel. Vraag het aan Claude met die regel erbij.
- **De pull request blijft «geblokkeerd»:** de vereiste controle «Build and
  deploy» draait nog; wacht even.
- **Je tweede `fix`-run meldt toch iets:** plak de melding aan Claude;
  dit hoort niet voor te komen.

# SEE ALSO

- [fix](../../scripts/fix/)
- [check](../../scripts/check/)
- [products](../../scripts/products/)
- [Publicatiecontrole](../publicatiecontrole/)
