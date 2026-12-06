# Catalogus title/linkTitle — agent-contract

Goedgekeurde beleidsregel. Leesbare vorm:
[Catalogus en koormappen](../content-source/handleiding/start/catalogus-en-koormappen.md)
(§ Titels).

## Doel

De catalogus blijft **schoon**: bronbestanden + wat daaruit volgt. Geen
handmatige paginatitels als “waarheid” in `index.md` / `_index.md`.
Leesbare, liturgische of koor-specifieke namen horen in **koormappen**
(of andere “mappen”), niet in de catalogus.

Gevolg voor later `bieb hernoem`: titels hoeven niet herschreven — de bouw
leidt ze opnieuw af uit het (nieuwe) pad/id of de bron.

## Keuze (vast)

**Afleiden bij de bouw** (niet als redactionele frontmatter):

- **Hugo** (partials `display-title.html` / `display-link-title.html`) en
  **zoekindex** (`scripts/build_zoek_index.py`) gebruiken hetzelfde
  algoritme uit pad/id, en voor leaf-`title` optioneel uit de bron.
- Frontmatter `title` / `linkTitle` horen **niet** op catalogus-id-pagina’s
  (`zangstuk` / `variant` / leaf). Speciale pagina’s (`speciaal/`,
  `zoeken/`, catalogus-root) blijven FM gebruiken.
- Body-`kop` / `#` op een catalogus-leaf is **ondertitel** op de
  pagina-PDF, niet de hoofdtitel.
- Uitvoeringsvorm-labels: Python
  `catalogus.UITVOERINGSVORM_LINK_TITLES` + spiegel
  `data/uitvoeringsvorm-link-titles.yaml` (check houdt die gelijk).
- Tekstblad-dialoog (`dialoog-met-diaken/…`) heeft een eigen titelpad;
  die blijft buiten deze weergave-regel.

## Afleidalgoritme

Ids blijven uit het **pad**: `zangstuk/variant/uitvoeringsvorm`.

| Laag | `linkTitle` (kort, navigatie) | `title` (pagina / zoek) |
| --- | --- | --- |
| Zangstuk (`_index`) | `section_title(mapnaam)` | Zelfde |
| Variant (`_index`) | Idem (`default`: geen eigen pagina, zie hieronder) | Zelfde |
| Uitvoeringsvorm (leaf) | `uitvoeringsvorm_link_title` | **1)** bron (VSA/mvsa `titel:` / `soort:`); **2)** anders `derived_leaf_title_from_id` |

### Intern id `default` (vast)

`default` is alleen een interne mapnaam voor «er is maar één». De lezer
van de site krijgt het woord niet als naam te zien, en ook geen vertaling
zoals «Standaard».

- `default` heeft geen label: `Geloofsbelijdenis (Hemelum)`, ook in
  zoekresultaten, de kop van de blad-PDF en de naam van de download.
- De variant-sectie `default` heeft geen eigen pagina (`hugo.toml`,
  `[[cascade]]`). De uitvoeringsvormen staan direct onder het zangstuk;
  menu's en broodkruimels slaan de laag over
  (`layouts/partials/catalogus-intern-sectie.html`).
- Bronbestanden krijgen geen `titel:` / `@title` met `default` erin.
- Bestandsnamen (publicatiestam) laten `default` weg:
  `onze-vader-hemelum.mvsa` (`catalogus.slash_to_stem`).
- Naar buiten geldt de korte vorm `zangstuk/uitvoeringsvorm`: adres
  (`url:` in de leaf-`index.md`, gezet door `bieb accepteer`, bewaakt door
  `check_catalogus_leaf_titles.py`), getoonde id's, zoekindex, inzet en
  PDF-adres op R2. Oude adressen verwijzen niet door.
- Opslag blijft `zangstuk/default/uitvoeringsvorm`. `bieb id=` en de
  `bieb`-commando's accepteren ook de korte vorm (`catalogus.inwendig_id`).

### Overzichtsbomen (vast)

Shortcode `catalogus-referentie` (Alfabetisch / Per herkomst; `kind=per-soort` blijft in de shortcode maar staat niet meer in het Catalogus-menu):

- **Single-child:** een tak met precies één kind (sub-tak of blad) toont
  meteen de inhoud van dat kind, recursief — geen tussen-
  `<details class="catalogus-boom-branch">`. Uitgezonderd: het
  **topniveau** van het overzicht (herkomst-stam of zangstuk) blijft
  altijd zichtbaar. Daaronder verdwijnen o.a. enige zangstuk-takken
  onder een herkomst en elke enige variant-laag.
- Bladtitel bij (enige) variant-id `default`/`standaard`:
  `ZangstukLabel (uitvoeringsvorm-label)`.
- `default`/`standaard` **naast** een andere variant-id onder hetzelfde
  zangstuk is verboden; de Hugo-build faalt (guard in de shortcode).
- **Per herkomst:** taalsuffix op de uitvoeringsvorm-id (`-ksl`,
  `-nl-ksl`, `-ksl-trlat`) is géén aparte herkomst. NL en Ksl van
  dezelfde stam (bijv. `groningen` + `groningen-ksl`) staan als
  blaadjes onder dezelfde herkomst-tak, Nederlands eerst.
- Leesbare handleiding:
  [Catalogus en koormappen](../content-source/handleiding/start/catalogus-en-koormappen.md)
  (§ Variant-id `default`, § Taalvarianten).


Implementatie: `scripts/catalogus_root.py` (`section_title`, `derived_leaf_*`,
`title_hint_from_source`, `catalogus_weergave_title`).

## Wat wél in catalogus-frontmatter blijft

- `publicatiestatus`, `automatische_inhoud`, `alias_van`,
  build-/productflags, shortcode `bieb` op de leaf.
- Geen `title` / `linkTitle` op id-pagina’s.
- Op een uitvoeringsvorm-leaf: **geen** Markdown-`#` / `<h1>` die de
  template-H1 herhaalt; body bij voorkeur alleen `bieb` (zie
  [plans/catalogus-index-md-pdf.md](plans/catalogus-index-md-pdf.md)).

## Implementatiestatus

| Onderdeel | Status |
| --- | --- |
| Dit contract | van kracht |
| Hugo + zoekindex zelfde algoritme | gedaan |
| `bieb accepteer` / `check_catalogus_leaf_titles` | gedaan (accepteer schrijft geen `title`/`linkTitle`) |
| Handleiding § Titels | synchroon |
| `bieb hernoem` verbreden | gedaan (titels niet aanpassen; bouw leidt af) |

## Hard rules (agents)

1. Geen catalogus-`title`/`linkTitle` als redactionele inhoud toevoegen
   of eisen.
2. Bij nieuwe uitvoeringsvorm-labels: Python-dict én
   `data/uitvoeringsvorm-link-titles.yaml` bijwerken.
3. Geen hernoem-uitbreiding die op frontmatter-titels leunt.
4. Geen nieuwe catalogus-leaf met dubbele hoofdtitel (Markdown-`#` naast
   template-H1); pagina-PDF-titel komt uit afgeleide titel + compositor
   (plan catalogus-index-md-pdf), niet uit een tweede H1 in de body.
