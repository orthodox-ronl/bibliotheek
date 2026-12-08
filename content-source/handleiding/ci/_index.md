---
title: "Wat doet de CI"
linkTitle: "CI"
weight: 17
---

De **CI** (continue integratie) is een reeks controles die GitHub automatisch
uitvoert zodra jij of een ander een wijziging naar GitHub stuurt. Je hoeft er
niets voor te doen. Het doel is dat een fout in de site of in de bestanden
opvalt voordat een bezoeker hem ziet. De CI staat in het bestand
`.github\workflows\pages.yml`.

## Wat de CI doet, in volgorde

1. **Voorbereiden.** De CI haalt de bestanden op en installeert de programma's
   die nodig zijn, waaronder `vsa-tool`.
2. **Scripts testen.** Alle tests in `scripts\test_*.py` draaien, en het
   programma `ruff` controleert de Python-bestanden op fouten.
3. **Inhoud controleren.** De VSA- en mvsa-bestanden worden gevalideerd. De
   `check_*`-controles kijken of afgeleide bestanden niet ouder zijn dan hun
   bron.
4. **Afgeleide bestanden maken.** Onder andere de zoekindex, de schermpartituren
   en de PDF-bladen.
5. **De site bouwen** met Hugo.
6. **De UI-tests draaien.** Zie hieronder.
7. **Publiceren.** Een wijziging op `development` verschijnt op de voorbeeldsite
   (`/preview/`); een wijziging op `main` verschijnt op de echte site. Zonder
   jouw goedkeuring gaat er niets naar `main`.

## Als er intussen weer een wijziging komt

Op `development` en `main` maakt een lopende CI-run zijn werk af. Wijzigingen die
intussen binnenkomen, wachten samen op de volgende run. In de lijst op GitHub kan
daarbij *cancelled* staan: dat is een wachtende run die nog niet begonnen was en
door een nieuwere is vervangen. Er gaat niets verloren, want de nieuwste run bevat
alle wijzigingen. Op een werktak breekt een nieuwere push de lopende run wel af.

## UI-tests

De UI-tests bedienen de gebouwde site in een echte browser en controleren of
alle knoppen doen wat ze horen te doen. Welke knoppen en welke combinaties er
getest worden, staat op de pagina [UI-tests](ui-tests/).

De CI bouwt de site hiervoor een tweede keer, met als webadres
`http://localhost:18735/`, omdat de tests de site op de eigen machine van de CI
tonen. Een mislukte UI-test wordt in de samenvatting van de CI-run getoond.
Standaard houdt een mislukte UI-test het publiceren niet tegen. Wil je dat wel,
zet dan in GitHub onder *Settings, Secrets and variables, Actions, Variables* de
variabele `UI_TESTS_BLOKKEREN` op `ja`.
