---
title: "Foutmeldingen"
linkTitle: "Foutmeldingen"
weight: 5
---

# Foutmeldingen lezen en oplossen

Een foutmelding van de scripts en commando's (`check`, `fix`, `products`,
`vsa`, `mvsa`, `mxl`, `mscz`, ...) heeft altijd dezelfde opbouw:

```text
content-source\input\_werk\voorbeeld.mvsa:7: FOUTCODE
  Wat er mis is, in gewone taal.
  Oplossing: wat je kunt doen.
  Meer uitleg: link naar deze pagina
```

- **Eerste regel:** het bestand en de regel waar het misgaat. In de terminal
  van VS Code houd je `Ctrl` ingedrukt en klik je op het pad om het bestand op
  die regel te openen. Het korte deel van het pad (bijvoorbeeld
  `input\_werk\voorbeeld.mvsa`) heeft een opvallende kleur; het voorste deel is
  gedimd.
- **Foutcode:** zoek die hieronder op voor meer uitleg.
- **`--verbose`:** achter het commando gezet geeft meer details, bijvoorbeeld
  de technische oorzaak.
- **Ctrl+C:** stopt het commando met "Afgebroken". Wat nog niet klaar was, is
  niet af: draai het commando opnieuw.

Een Python-melding met `Traceback` hoort een beheerder niet te zien. Ziet je
die toch, meld het dan; met `VSA_TRACE=1` (cmd: `set VSA_TRACE=1`) krijgt een
ontwikkelaar de volledige technische uitvoer.

## TEMPLATE-GEEN-VSA

**Wat.** Een `.mvsa`-bestand heeft bovenin een regel `template: ...` (het
sjabloon waarmee het gemaakt is), maar de oorspronkelijke VSA-tekst ontbreekt:
die staat niet als commentaarblok in het bestand en er staat geen `.vsa` met
dezelfde naam naast. De controle `template-provenance` kan dan niet nagaan of
bestand en sjabloon nog bij elkaar passen.

**Oplossing.** Kies een van twee:

1. Verwijder de regel `template: ...` uit het bestand (VS Code: regel
   selecteren, `Ctrl+Shift+K`, opslaan met `Ctrl+S`). Dat is goed als het
   bestand verder met de hand is bijgewerkt.
2. Zet de oorspronkelijke `.vsa` naast het bestand, met dezelfde naam.

## VSA-TOOL-CODERING

**Wat.** Het bestand is niet opgeslagen als UTF-8-tekst (bijvoorbeeld door een
ander programma) en kan niet gelezen worden. De regel in de melding is de plek
waar het programma vastliep.

**Oplossing.** Open het bestand in VS Code. Klik rechtsonder op de naam van de
tekencodering, kies **Save with Encoding** en daarna **UTF-8**.

## VSA-TOOL-ARCHIEF

**Wat.** Een `.mxl`- of `.mscz`-bestand is beschadigd of is geen echt
MuseScore- of MusicXML-bestand (het zijn ingepakte bestanden).

**Oplossing.** Open het bestand in MuseScore. Lukt dat niet, haal dan een
eerdere versie terug (bijvoorbeeld uit git) of maak het bestand opnieuw.

## VSA-TOOL-NIET-GEVONDEN

**Wat.** Een bestand, map of programma dat nodig is, is niet gevonden.

**Oplossing.** Controleer de naam en of je in de juiste map staat
(`C:\Git\orthodox-ronl\bibliotheek`). Staat het in een andere map, plak dan het
hele pad.

## VSA-TOOL-GEEN-TOEGANG

**Wat.** Het bestand kan niet gelezen of geschreven worden.

**Oplossing.** Sluit het bestand in andere programma's (MuseScore, een
pdf-lezer, de verkenner met voorbeeldvenster) en probeer het opnieuw.

## VSA-TOOL-BESTAND

**Wat.** Lezen of schrijven van een bestand is mislukt om een andere reden.

**Oplossing.** Controleer of de schijf niet vol is en of het bestand niet open
staat. Probeer het daarna opnieuw.

## VSA-TOOL-COMMANDO

**Wat.** Het commando of een optie klopt niet (typefout, ontbrekend bestand,
een optie die dit commando niet kent).

**Oplossing.** Typ het commando met `-h` erachter, bijvoorbeeld `fix -h`, voor
de mogelijkheden.

## VSA-TOOL-OMGEVING

**Wat.** Er is iets mis met de installatie: Python, de map `scripts` in je
`PATH`, Hugo of het commando `vsa`.

**Oplossing.** Volg de regel `Oplossing:` in de melding. Bij ontbrekende
programma's helpt vaak: `scripts\_ensure.cmd --hugo --vsa-tool`.

## VSA-TOOL-ONVERWACHT

**Wat.** Het programma is gestopt door een fout die niemand had voorzien.

**Oplossing.** Controleer het bestand uit het commando en probeer het opnieuw.
Blijft de fout, draai het commando dan met `--verbose` of met `VSA_TRACE=1` en
stuur de uitvoer naar een ontwikkelaar.

## Soorten problemen in check (`meta`, `stale-pdf`, `missing-svg`, ...)

`check` en `fix` groeperen problemen per soort. Onder elke soort staan een
regel **Wat** en een regel **Oplossing**. In het kort:

| Soort in de melding | Betekenis                              | Meestal te doen                          |
| ------------------- | -------------------------------------- | ---------------------------------------- |
| `stale-...`         | het product is ouder dan zijn bron     | `fix` (maakt het opnieuw)                |
| `missing-...`       | het product ontbreekt                  | `fix` (of wachten op de CI bij svg/mxl)  |
| `meta`              | product past niet bij het metabestand  | `fix`                                    |
| `parse`             | het bronbestand is niet te lezen       | bron herstellen, dan check opnieuw       |

Zie ook [fix](../fix/) en [check](../check/).
