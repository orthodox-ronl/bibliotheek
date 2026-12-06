---
title: "validate"
linkTitle: "validate"
weight: 15
---

# NAME

`scripts\validate.cmd` — controleer of catalogus-`.vsa` (en eventueel
`.mvsa`) geldig is volgens de `vsa`-/`mvsa`-CLI

# SYNOPSIS

```cmd
validate
validate tropaar
validate catalogus\tropaar
validate content-source\catalogus\…\lied.mvsa
validate tropaar --lyrics-lang nl
```

Of: `scripts\validate.cmd` vanuit de repo-root. Zonder argument valideert
het script de map `content-source\catalogus`. Korte paden mogen — zie
[bestand of map](../invoer-bestand-of-map/).

# DESCRIPTION

Zet eerst `vsa-tool` klaar (`scripts\_ensure.cmd --vsa-tool`), lost het
pad op (zelfde zoekvolgorde als products/pdf), en roept daarna het **juiste**
straat-commando aan:

| Doel                | Commando                                                         |
| ------------------- | ---------------------------------------------------------------- |
| Één `.vsa`-bestand  | `vsa validate`                                                   |
| Één `.mvsa`-bestand | `mvsa validate` (niet `vsa validate`)                            |
| Map                 | `vsa validate`; plus `mvsa validate` als er `.mvsa` onder staat  |

Het script kopieert geen validatielogica uit VSA-tooling; het geeft het
(opgeloste) pad door, plus eventuele extra opties na het pad. Ruwe dumps
onder `content-source\input` horen niet bij deze preflight — die map is
geen publicatiebron.

## Alleen één taal (lettergreep-woordenlijst)

Standaard (`--lyrics-lang auto`) controleert validate **per woord** zowel
Nederlandse (Latijnse) als Kerkslavische (Cyrillische) lyrics. Ken je
een van die talen niet en wil je die tijdelijk overslaan, forceer dan
één taal — de andere wordt overgeslagen met een waarschuwing
`VSA-SYLLABLE-LANG-SKIPPED`:

```cmd
validate tropaar --lyrics-lang nl
vsa validate pad\naar\bestand.vsa --lyrics-lang ksl
```

In de YAML-kop van het bestand zet je `taal: nl`, `taal: ksl`, of bij
meertalige lyrics `taal: [nl, ksl]`. Dat is een declaratie van wat erin
hoort te zitten; tijdelijk uitzetten doe je met `--lyrics-lang`, niet
in die YAML. Norm:
[syllabificatie](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/syllabificatie.md).

# EXAMPLES

```cmd
cd /d C:\Git\orthodox-ronl\bibliotheek
validate
validate tweede-antifoon\weekdagen\hemelum
validate content-source\catalogus\trisagion\8a-slav\hemelum\trisagion-8a-slav-hemelum.mvsa
validate tropaar --lyrics-lang nl
```

# WHEN

Los vóór je een `.vsa` commit, of via `check` (die `validate` eerst
aanroept). Op GitHub Actions draait dezelfde `vsa validate`-stap in de
Pages-workflow vóór de Hugo-build.

# SEE ALSO

- [check](../check/)
- [VSA schrijven](/handleiding/vsa/maken-en-wijzigen/)
- CLI: https://orthodox-ronl.github.io/VSA-tooling/reference/cli/
