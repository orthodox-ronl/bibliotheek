---
title: "inzet-melodie"
linkTitle: "inzet-melodie"
weight: 109
---

# NAME

`build_inzet_melodie.py` — zet de gegevens klaar voor de knop **Inzet** bij
partituren en bij stukken met alleen een melodie

# SYNOPSIS

```cmd
python scripts\build_inzet_melodie.py
```

Er is geen losse `.cmd`: `check`, `build`, `serve` en de GitHub
Pages-deploy draaien het script zelf. Normaal hoef je niets te doen.

# DESCRIPTION

De knop **Inzet** laat op de site de beginnoten van een zangstuk horen.
Meestal haalt de pagina de noten uit het bestand `….from-ir.musicxml`.
Voor twee soorten stukken zet dit script ze klaar:

- **partituur** (MuseScore) met een `.mscz.mxl`: het script pakt de noten
  uit naar `static\inzet\`; je hoort S, A, T en B;
- alleen een **`.vsa`**: het script zoekt de eerste noot van de melodie
  (VSA-tooling rekent de toonhoogte uit); je hoort één toon.

`data\inzet-melodie.json` en `static\inzet\` staan niet in git en worden
bij elke bouw opnieuw gemaakt. `fix` en de productcontroles kijken er niet
naar.

# MELDINGEN

Het script meldt hoeveel stukken uit een partituur komen en hoeveel alleen
een melodie hebben. Staat er een
`WAARSCHUWING` met de naam van een stuk, dan kon VSA-tooling de noot niet
bepalen. De site bouwt gewoon; dat ene stuk heeft dan geen knop **Inzet**.
Controleer de `.vsa` met `vsa validate`.
