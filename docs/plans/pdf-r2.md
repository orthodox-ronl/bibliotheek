# Plan: blad-PDF’s — lokaal + duale R2

Status: **lokaal bewaren; git negeert blad-PDF’s; `production/` = main;
`development/` = alleen de diff t.o.v. production.**

## Model

1. **Lokaal:** `scripts\pdf.cmd` / `fix --strict` maakt blad-PDF’s; die
   blijven op schijf voor `serve`. Niet in git (`.gitignore`).
2. **Downloadknop:** lokaal bestand in de build wint; anders R2.
   Op preview: als het pad in
   `data/pdf-r2-development.json` (niet in git; de CI en
   `serve --r2 development` maken het per run) staat → `development/…`, anders → `production/…`.
   Op main-build: altijd `production/…`.
3. **R2 `production/`:** volledige stabiele set (main).
4. **R2 `development/`:** alleen PDF’s waarvan de lokale SHA-256 afwijkt
   van (of ontbreekt op) `production/` — geen dubbele volledige set.
5. **Automatisch (branch `development`):** de Pages-workflow bouwt de
   blad-PDF’s van pagina’s waarvan de invoer veranderd is, zet de diff op
   `development/` en schrijft het manifest voor die build; niets te
   committen. Vereist de repository-secrets `R2_ACCOUNT_ID`,
   `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET` en
   `R2_JURISDICTION`; zonder secrets gebeurt er niets. Andere branches
   uploaden niet (er is één `development/`).
6. **Automatisch (branch `main`):** de Pages-workflow bouwt op dezelfde
   manier de veranderde blad-PDF’s uit `main` en zet ze op `production/`.
   Mislukt dat, dan verandert de echte site niet. Na de publicatie haalt
   `scripts/opruim_productie.py` verouderde bestanden van de echte site.
   Handmatig promoveren is daardoor niet meer nodig.
7. **Alleen als noodmiddel na merge naar main:** `r2-pdf-promote` kopieert `development/` →
   `production/`, wist `development/`, leegt het manifest.

Naast `index.md.pdf` en `index.md.translit-*.pdf` horen ook
`index.md.weergave-*.pdf` (keuze VSA / partituur,
[schermpartituur.md §2.1](../specs/schermpartituur.md)) bij de blad-PDF’s.

## Wat de CI overslaat

`scripts/pdf_bouwstaat.py` maakt per `index.md` een vingerafdruk van de
git-inhoud van die map, de aangehaalde catalogusstukken, de `*.md`
daarboven, de scripts van de PDF-bouwer (behalve die in `GEEN_INVLOED`:
meldingen en productversheid), de VSA-tooling-commit en de
versies van `pymupdf` en `pypdf`. De vingerafdrukken staan op R2 in
`<env>/_bouwstaat.json`. Een pagina wordt overgeslagen als de vingerafdruk
gelijk is en haar PDF’s nog onveranderd op R2 staan.

Wijzigt de PDF-bouwer of de tooling, dan bouwt de CI alles opnieuw. Alles
opnieuw afdwingen: GitHub, **Actions**, **Deploy site to GitHub Pages**,
**Run workflow**, vakje voor alle blad-PDF’s aanvinken.

## Commando’s

| Commando | Rol |
| -------- | --- |
| `scripts\pdf.cmd` | Blad-PDF lokaal maken |
| `scripts\r2-pdf-upload.cmd --env production` | Naar R2 `production/` (+ `sha256`) |
| `scripts\r2-pdf-upload.cmd --env development` | Alleen diff → `development/` + manifest |
| `scripts\serve.cmd [--r2 production\|development]` | Lokale site; kiest waar ontbrekende PDF's vandaan komen |
| `scripts\r2-pdf-promote.cmd` | Diff promoveren + `development/` legen |
| `scripts\r2-pdf-opschonen.cmd [--apply]` | Optioneel: lokale PDF wissen als gelijk aan `production/` |

Credentials: `scripts\r2-env.cmd` / `.ps1` (gitignore; zie `*.example`).
EU-bucket: `R2_JURISDICTION=eu`.

## Hugo / CI

| Overlay | Gedrag |
| ------- | ------ |
| `hugo.pdf-assets.local-production.toml` (standaard bij `serve`) | `preferLocal=true`; geen overrides: ontbrekende PDF → `production/` |
| `hugo.toml` (`serve --r2 development`) | `preferLocal=true`; overrides uit het manifest, dat `serve` eerst uit R2 haalt |
| `hugo.pdf-assets.preview.toml` | idem + preview-banier bij niet-lege overrides |
| `hugo.pdf-assets.production.toml` | negeert `*.pdf` in build; alleen `production/` |

Op `main`: CI weigert getrackte blad-PDF’s.

## Preview-waarschuwing

Niet-leeg manifest → banier op preview: er staan N preview-PDF’s op R2
`development/`. Na een merge naar `main` zet de Pages-workflow de PDF’s
zelf op `production/`; er is geen handmatige stap.
