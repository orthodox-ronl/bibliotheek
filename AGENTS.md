# AGENTS.md — bibliotheek

Richtlijnen voor AI-assistenten in deze repository.

Organisatie-context: [orthodox-ronl/AGENTS.md](https://github.com/orthodox-ronl/bron/blob/main/AGENTS.md)
(of org-root). Terminologie: [bron/docs/specs/terminologie.md](https://github.com/orthodox-ronl/bron/blob/main/docs/specs/terminologie.md).

Tooling-contract: [docs/tooling-koppeling.md](docs/tooling-koppeling.md)
(§Canoniek in de catalogus + links naar formatpagina’s).
**Contracten eerst** (hard): bij elk werk aan bestandsinhoud/export/PDF/SVG/…
eerst VSA-tooling `docs/formats/contract-index.md` (§Contract-skelet,
§Canoniciteit C*, §Dekkingsmatrix, §Nieuwe regel) + bibliotheek-specs
(`docs/specs/koormap-paginataal.md`, `schermpartituur.md`, …) lezen en
naleven — zie `.cursor/rules/contracten-eerst.mdc` en
`.cursor/rules/canonieke-bestanden.mdc` (canonieke bron/doel; bij nieuwe
regels alle toepasselijke contracten + naleving catalogusbestanden).
Publicatiecontrole / sibling-namen: [docs/publicatiecontrole.md](docs/publicatiecontrole.md)
(leesbaar: handleiding *Publicatiecontrole*).
Lifecycle Werkbank/Catalogus: [docs/levenscyclus.md](docs/levenscyclus.md)
(leesbaar: handleiding *Levenscyclus*).
Catalogus-titels (afleiden bij bouw): [docs/catalogus-titels.md](docs/catalogus-titels.md).
Eén canonieke notatiebron per leaf: [docs/catalogus-notatiebron.md](docs/catalogus-notatiebron.md).

---

## Rol

**bibliotheek** is de publicatie-/oefensite voor:

1. de gedeelde **catalogus** (`zangstuk` → `variant` → `uitvoeringsvorm`);
2. **koormappen** per parochie/klooster/… (views via shortcode `bieb`);
3. de **handleiding** om de bieb bij te houden.

Onderscheid: **bibliotheek** = deze repository / de site als geheel;
**catalogus** = de Hugo-sectie met zangstukken → varianten → uitvoeringsvormen.

---

## Tooling-afspraken (hard)

1. **Geen Python in deze repo die VSA-tooling uitbreidt of herschrijft.**
   Dat werk hoort in [VSA-tooling](https://github.com/orthodox-ronl/VSA-tooling).
2. **Bibliotheek-/koormap-beheertools wél hier** (`scripts\*.cmd` + dunne
   helpers). Die **roepen** `vsa` / VSA-tooling aan; ze kopiëren die logica niet.
3. **Float vs pin:** `development` float op tooling `main`; productie (`main`)
   pin’t via [`vsa-tooling.pin`](vsa-tooling.pin). Detail:
   [docs/tooling-koppeling.md](docs/tooling-koppeling.md).
4. **Gedeeld CLI-contract (G1–G8):** padresolutie, `--dry-run`, `-h` met
   defaults — zelfde gevoel als `vsa`/`mvsa`. Norm:
   [VSA-tooling `docs/reference/cli/input-pad.md`](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/reference/cli/input-pad.md).
   Bibliotheek: `scripts\input_paths.py` → `resolve_user_path` /
   `collect_cli_sources` (geen ad-hoc pad-lookup). Handleiding:
   [Invoer: bestand of map](content-source/handleiding/scripts/invoer-bestand-of-map.md).
5. **Foutmeldingen voor de beheerder (F1-F10):** plaats, gewone taal, oplossing,
   nooit een traceback. Norm: VSA-tooling `docs/specification/error-handling.md`.
   Elk startbaar script: `import vangnet_hulp` + `vangnet_hulp.run(main, ...)`; meldingen
   met `vangnet_hulp.formatteer_fout`. Uitleg per foutcode:
   [Foutmeldingen](content-source/handleiding/scripts/foutmeldingen.md).

---

## Taal en schrift

Taal (`nl`, `ksl`, `ro`) en schrift (`latn`, `cyrl`) zijn twee verschillende
dingen. Agentregel: `.cursor/rules/taal-en-schrift.mdc` (verwijst naar de norm in
VSA-tooling).

---

## Terminologie

`zangstuk-id` → `variant-id` → `uitvoeringsvorm-id` → `representatie-id`

Vermijd: `uv-id`, afkorting `uv` als id, **uitvoeringsalternatief**,
impliciet weggelaten variant-id.

---

## Structuur

| Onderdeel | Pad |
| --------- | --- |
| Bewerkbare bron | `content-source/` |
| Hugo-templates | `layouts/` |
| Statische assets | `static/` (SVG’s o.a. in `static/vsa/bladermap/`) |
| Scripts | `scripts/` |
| Gegenereerd | `generated/` (niet committen) |
| Tooling-pin | `vsa-tooling.pin` |

Stichieren: genre-emmer `catalogus/stichier/`; coupletten als aparte
uitvoeringsvormen (`groningen-1`, …) + verzamel-`.vsa` — handleiding
[Stichieren](content-source/handleiding/start/stichieren.md).

---

## Branches

- Een branch (feature, fix, docs, ...) die naar `development` is gemerged, wordt
  meteen opgeruimd: lokaal door de agent, op GitHub door de workflow
  `branch-opruimen.yml`. Nooit: `werkplaats`, `development`, `main`, `gh-pages`.
- `werkplaats` is de branch van de beheerder voor inhoud (catalogus,
  koormappen). Elke push daarop wordt automatisch in `development` gemerged.
  Features, documentatie en tooling gaan via eigen branches naar `development`.
- Detail: `.cursor/rules/branches-en-werkplaats.mdc`.

---

## Worktrees (lokaal)

Alles in **`C:\Git\orthodox-ronl\bibliotheek`** (site, bronnen, producten).
Geen aparte onderhoud-worktree meer. Detail:
`.cursor/rules/worktrees-rollen.mdc`.

---

## Lokaal

```cmd
cd /d C:\Git\orthodox-ronl\bibliotheek
check
serve
```

Preview: **http://127.0.0.1:18732/** — nooit poort **1313**, niet **18731** (VSA-demo).

`check` = validate + publicatiecontrole (VSA inclusief `.vsa.svg`, MSCZ,
tekstblad, mvsa inclusief from-ir MusicXML, audio, lyrics,
import) + bibliotheek-id-colofon (`Bibliotheek-id:`) + Coria-fingerprints
+ legacy bladermap-SVG + Hugo. `check` schrijft geen catalogusproducten.
Vernieuwen: `scripts\products.cmd` (of los `products --kinds vsa` /
`products --kinds mscz` / `products --kinds mvsa` / `products --kinds tekstblad` /
`products --kinds audio` / `products --kinds lyrics`). Koormap-blad `index.md.pdf`:
`scripts\pdf.cmd` (niet in `products` of `check`). Optioneel
tooling klaarzetten:

```cmd
scripts\_ensure.cmd --hugo --vsa-tool
```

(Sibling `..\VSA-tooling` heeft voorrang; anders float/`pin` via git.)

---

## Content-regels (bladermap)

- Partituren alleen onder `content-source/catalogus/…`
- Koormap-slots: markdown + `{{</* bieb id="zangstuk/variant/uitvoeringsvorm" */>}}`
- `publicatiestatus` + `automatische_inhoud` op bladermap-pagina’s
- Optioneel `gebreken` / `gebreken_toelichting` op catalogus-leaf of
  variant-/zangstuk-`_index` (overerving naar leaves; stempel op
  scherm/SVG/`index.md.pdf`) — handleiding *Status en check*
- Ruwe dumps in `content-source/input/` (gitignore `_inbox/` / `_werk/`)
- Taal: geen suffix op uitvoeringsvorm-id = Nederlands; andere talen
 als suffix (`-ksl`, …) — zie handleiding
 [Taalvarianten](content-source/handleiding/start/catalogus-en-koormappen.md)
- Overzichtsbomen: enkelvoudige tussenlagen inklappen (o.a. enige
  variant-tak). `default` is intern: geen label, geen «Standaard», geen
  eigen variantpagina; bladtitel `Zangstuk (uitvoeringsvorm)`.
  Nooit `default` naast andere variant-ids — zie
  [Catalogus en koormappen](content-source/handleiding/start/catalogus-en-koormappen.md)
  en [docs/catalogus-titels.md](docs/catalogus-titels.md)
