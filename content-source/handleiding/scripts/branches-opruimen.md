---
title: "branches-opruimen"
linkTitle: "branches-opruimen"
weight: 128
---

# NAME

`scripts\branches-opruimen.cmd` - afgewerkte git-branches opruimen

# SYNOPSIS

```cmd
scripts\branches-opruimen.cmd
scripts\branches-opruimen.cmd ja
```

# DESCRIPTION

Na elke afgeronde wijziging blijft er een branch achter, lokaal en op GitHub.
Dit script ruimt de branches op **waarvan alle commits al in
`origin/development` of `origin/main` zitten**. Het werkt in elke git-map, dus
zowel in `bibliotheek` als in VSA-tooling.

| Aanroep | Wat er gebeurt |
| --- | --- |
| `scripts\branches-opruimen.cmd` | **Proefrun**: toont alleen wat weg zou gaan en wat blijft staan |
| `scripts\branches-opruimen.cmd ja` | Verwijdert echt, lokaal en op GitHub |

Eerst haalt het script de laatste stand van GitHub op (`git fetch --prune`),
zodat verwijzingen naar al verwijderde branches ook verdwijnen.

## Wat nooit wordt verwijderd

- `main`, `development`, `gh-pages` en `werkplaats` (de vaste branches);
- de branch waar je nu op staat;
- branches zonder eigen commits (net aangemaakt, nog geen werk);
- branches met commits die **nergens** in `main` of `development` zitten. Die
  staan onderaan in de lijst, zodat je zelf kunt beslissen.

Let op: een branch die met "squash" is samengevoegd telt als **niet** gemerged
en blijft dus staan. Verwijder zo'n branch zelf als je zeker weet dat het werk
binnen is.

# SEE ALSO

[Producten: pc en GitHub](/handleiding/start/producten-pc-en-github/)
