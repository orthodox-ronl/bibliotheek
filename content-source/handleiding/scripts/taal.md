---
title: "taal"
linkTitle: "taal"
weight: 23
---

# NAME

`scripts\taal.cmd` — een ontbrekende `taal` in de kop van een bron invullen

# SYNOPSIS

```cmd
scripts\taal.cmd [pad] [--dry-run]
```

# DESCRIPTION

Elke `.vsa` en `.mvsa` in de catalogus noemt in de kop welke taal gezongen
wordt, bijvoorbeeld `taal: nl` of `taal: [nl, ksl]`. Ontbreekt dat, dan vult dit
commando het in. Er komt alleen die regel bij. Een bestaande `taal` blijft
staan.

De regels voor welke taal het is, staan in
[Taal en schrift](https://github.com/orthodox-ronl/VSA-tooling/blob/development/docs/formats/taal-en-schrift.md).

`check` meldt een ontbrekende `taal`, en `fix` vult haar in. Daarna zijn de
afgeleide bestanden van die bron verouderd; `fix --strict` maakt die in dezelfde
run opnieuw.

Een aanduiding die niet bij de letters past, bijvoorbeeld `@taal nl` boven
Cyrillisch schrift, herstel je zelf in de bron.

Zonder `pad` wordt `content-source\catalogus` verwerkt. Met `--dry-run` wordt
niets geschreven.

# EXAMPLES

```cmd
scripts\taal.cmd --dry-run
scripts\taal.cmd catalogus\onze-vader
```

# SEE ALSO

- [check](../check/)
- [fix](../fix/)
