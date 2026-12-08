---
title: "serve"
linkTitle: "serve"
weight: 40
---

# NAME

`scripts\serve.cmd` — lokale website-preview in de browser

# SYNOPSIS

```cmd
serve [--r2 production|development]
```

# DESCRIPTION

Maakt Coria-fingerprints, doet een Coria-fetch-probe (waarschuwing als beide
hosts falen), ververst het legacy bladermap-plaatje uit
`.vsa`, schrijft de bouwtijd naar `data\build.yaml` (footer
«Gegenereerd» op de homepage), en start de Hugo-development server.
Open daarna **http://127.0.0.1:18732/**. Niet poort **1313** (lokaal
gereserveerd), niet **18731** (VSA-demo). `serve` maakt geen
catalogus-siblings en geen `index.md.pdf`, en controleert die
bestanden niet. Wil je een gewijzigde `.mvsa` zien voordat de CI geweest is,
gebruik dan [bekijk](../bekijk/).

Blad-PDF's: een PDF die lokaal is gemaakt wint altijd. Ontbreekt hij lokaal,
dan komt hij van R2. `--r2 production` (standaard) neemt `production/`, de
stabiele set van `main`. `--r2 development` neemt de PDF's die op
`development/` staan (de testsite) van daar en de rest van `production/`;
daarvoor haalt `serve` eerst de lijst uit R2 en heeft het de
R2-gegevens in `scripts\r2-env.cmd` nodig (zie
[r2-pdf-upload](../r2-pdf-upload/)). Die lijst (`data\pdf-r2-development.json`)
staat niet in git.

Crasht Hugo zelf (een lange foutmelding die met `panic:` begint), dan start
`serve` de site vanzelf opnieuw, hoogstens drie keer.

# EXAMPLES

```cmd
cd /d C:\Git\orthodox-ronl\bibliotheek
serve
serve --r2 development
```

# WHEN

Als je in de browser wilt zien hoe bibliotheek, koormappen en handleiding
eruitzien tijdens beheerwerk.

# SEE ALSO

- [bekijk](../bekijk/)
- [check](../check/)
- [build](../build/)
