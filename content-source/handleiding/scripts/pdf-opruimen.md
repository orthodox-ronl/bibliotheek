---
title: "pdf-opruimen"
linkTitle: "pdf-opruimen"
weight: 54
---

# NAME

`scripts\pdf-opruimen.cmd` — verouderde blad-PDF’s naast de `index.md` tonen of wissen

# SYNOPSIS

```cmd
scripts\pdf-opruimen.cmd [--apply] [pad\naar\index.md|map]
```

# DESCRIPTION

Een blad-PDF blijft liggen als het blad, de weergave of de transliteratie
waar hij bij hoorde is veranderd, bijvoorbeeld `index.md.translit-ksl.pdf`
of `index.md.weergave-p.pdf` of `index.md.weergave-musescore.pdf`. `pdf.cmd` maakt zulke bestanden niet meer en
ruimt ze alleen deels zelf op.

Dit commando vergelijkt per blad wat de bouw nu verwacht (`index.md.pdf`, de
`weergave-`-varianten en de transliteraties latn, cyrl en beide) met wat er
ligt. Wat er niet bij hoort, wordt getoond. Ook een PDF waarvan de `index.md`
niet meer bestaat, wordt getoond.

* Zonder `--apply` gebeurt er niets (dry-run).
* Met `--apply` worden de bestanden verwijderd.
* Een PDF die in git staat blijft altijd staan.
* Een blad waarvan de verwachte PDF’s niet te bepalen zijn (kapotte
  shortcode, ontbrekende bron, geen muziek) wordt niet beoordeeld.

Zonder pad geldt het voor alle koormappen en de catalogus.

# EXAMPLES

```cmd
scripts\pdf-opruimen.cmd
scripts\pdf-opruimen.cmd --apply content-source\koormappen\hemelum\liturgie-weekdagen\10-evangelielezing
```

# SEE ALSO

[pdf](../pdf/) · [r2-pdf-opschonen](../r2-pdf-opschonen/)
