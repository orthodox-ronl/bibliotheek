---
title: "bekijk"
linkTitle: "bekijk"
weight: 41
---

# NAME

`scripts\bekijk.cmd` — je eigen wijzigingen zien in de lokale site

# SYNOPSIS

```cmd
bekijk [pad ...] [--eenmalig] [--opnieuw] [--dry-run]
```

# DESCRIPTION

De notenplaatjes tekent de eigen muziekrenderer, ook voor een gewijzigde `.mvsa`.
De producten naast een `.mvsa` (`.mxl`, `from-ir.musicxml`) maak je zelf met
`fix`. Tot dat gebeurd is, laat `serve` het oude product zien.

`bekijk` lost dat op. Het start de lokale site en maakt van elke gewijzigde
`.mvsa` zelf een **proefproduct**. Proefproducten staan in
`generated\proef\`. Die map komt niet in git. `bekijk` verandert niets in
`content-source`.

Laat het venster open staan. Sla je een `.mvsa` op, dan maakt `bekijk` na een
paar seconden een nieuw proefproduct. Ververs daarna de pagina in de browser.
Stoppen doe je met Ctrl+C.

De regel is: **de officiële versie wint zodra die bij je bron past.** Na de CI
en een `git pull` gooit `bekijk` het proefproduct weg en zie je de gepullde
versie. Dat gaat vanzelf, ook terwijl `bekijk` draait.

Wat de site toont:

| Toestand | De site toont |
| --- | --- |
| Je hebt een bron gewijzigd en de CI is nog niet geweest | je proefproduct |
| De CI is geweest en je hebt gepulld | de gepullde versie |
| Je wijzigt daarna weer iets | een nieuw proefproduct |
| Er zit een fout in je bron | de oude officiële versie; het venster noemt de fout |

Commit alleen je bron (zie [commit](../commit/)); de officiële producten maak je daarna met `fix`.

`bekijk` maakt proefproducten voor `.mxl` en `from-ir.musicxml` (ook voor een
`@sectie`). MuseScore is er niet voor nodig.

Niet via `bekijk`:

- `.vsa`- en `.mscz`-bronnen;
- de preview-audio (`.mp3`) en de songtekst (`.lyrics.txt`), zie
  [products](../products/);
- de PDF van een koormapblad.

De knop **Oefenen** gebruikt een bestand van de gepubliceerde site. Die knop
speelt dus niet je proefversie.

Zonder `bekijk` (gewoon `serve`) zie je alleen de officiële producten.

# OPTIONS

- `pad` — alleen proefproducten voor deze map of dit bestand.
- `--eenmalig` — proefproducten bijwerken en stoppen, zonder site.
- `--opnieuw` — eerst alle proefproducten weggooien.
- `--dry-run` — alleen tonen wat gemaakt zou worden.

# EXAMPLES

```cmd
cd /d C:\Git\orthodox-ronl\bibliotheek
bekijk
bekijk content-source\catalogus\trisagion
```

# WHEN

Als je een `.mvsa` wijzigt en het resultaat in de site wilt zien.

# SEE ALSO

- [serve](../serve/)
- [products](../products/)
