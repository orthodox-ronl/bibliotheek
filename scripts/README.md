# Scripts (bibliotheek)

Org-conventie: https://github.com/orthodox-ronl/bron/blob/main/docs/specs/repo-scripts.md  
Tooling-contract: [docs/tooling-koppeling.md](../docs/tooling-koppeling.md)

`.\scripts` op PATH; Python 3.14; Hugo Extended 0.160.1.

Korte hulp in het opdrachtvenster: `h` (lijst) of `h <naam>` (zelfde als
`<naam> -h`). Cmd-wrappers geven bij `-h` / `--help` dezelfde argparse-help
als de Python-entrypoint (inclusief defaults en, bij multi-command CLI’s,
de subcommando’s). Zie `scripts\cli_help.py`.

**Paden:** bij `products` / `pdf.cmd` mag je kort typen (t.o.v.
`content-source`, `catalogus` of `koormappen`). Logs laten paden onder
`content-source` zien zonder die prefix. Detail:
[handleiding/scripts/invoer-bestand-of-map](../content-source/handleiding/scripts/invoer-bestand-of-map.md).

| Commando | Doel |
| -------- | ---- |
| `h` | Overzicht van commando’s; `h <naam>` = `<naam> -h` |
| `validate` | `.vsa` → `vsa validate`; `.mvsa` → `mvsa validate`; map → beide waar nodig |
| `fix` | Auto-fixbare problemen uit `data\check-fixlist.json` afwerken (`--check` = eerst `check --strict`; `--dry-run` = tonen) |
| `taal` | Ontbrekende `taal` in de kop van `.vsa` / `.mvsa` invullen (`--dry-run` = tonen); ook via `check` en `fix` |
| `products` | Afgeleiden bouwen (`--kinds vsa,mvsa,mscz,audio,lyrics,…` of `all`); daarna Coria-fingerprints (niet bij `--dry-run`). Geen `pdf.cmd`. |
| `products-changed` | Alleen producten (+ koormap-`index.md.pdf`) voor git-gewijzigde bronnen onder `content-source` (missing+stale; geen invalid). |
| `commit` | Commit gewijzigde bronnen onder catalogus + koormappen (geen afgeleiden); filters of `--all` (hele repo minus afgeleiden/product-JSON). |
| `stage` | Zelfde selectie als `commit`, maar alleen `git add` (geen `-m`). |
| `import-mvsa` | Maakt/vernieuwt bewerkvorm `{stam}.mscz.mvsa` via `mscz import` + stamp (standaard alleen bestaande siblings) |
| `pdf.cmd` | `index.md.pdf` naast een koormap- of catalogus-`index.md` (plus translit- en `weergave-`-varianten; niet in `products`; GitHub bouwt de blad-PDF’s voor de site zelf) |
| `r2-pdf-upload` | Noodmiddel (GitHub uploadt zelf): blad-PDF’s naar R2 (+ SHA-256); laadt `r2-env`; zie [docs/plans/pdf-r2.md](../docs/plans/pdf-r2.md) |
| `r2-pdf-promote` | Noodmiddel: R2 `development/` → `production/` |
| `r2-pdf-opschonen` | Wis lokale blad-PDF’s die gelijk zijn aan R2 (`--apply`) |
| `layout` | Past layoutprofiel `partituur` toe op `.mscz` / `.mxl` (via tooling) |
| `ensure-bibliotheek-id` | Zet/controleert colofonregel `Bibliotheek-id:` op basispartituur-`.mscz` |
| `bump-vsa-tooling-pin` | Zet `vsa-tooling.pin` op tip van VSA-tooling (`main` of andere ref) |
| `opkuisen` | Herkomstanalyse + inhoudsopkuis (niet in `check`/CI) |
| `cleanup-chained-products` | Ketting-afgeleiden + score-ir/from-ir op `.mscz`/`.vsa` wissen (dry-run zonder `--apply`) |
| `wis-producten` | Alle gegenereerde bestanden uit catalogus + koormappen wissen (niet `formules`, handmatige mappen, bronnen; dry-run zonder `--apply`) |
| `seed-repo` | Kale kopie naar externe map (zonder regenereerbare producten); optioneel configure/git/ensure |
| `bieb accepteer` (`accept`) | Opnemen in `content-source\catalogus` onder catalogus-id (Werkbank → Catalogus) |
| `bieb hernoem` (`rename`) | Catalogus-id hernoemen (zangstuk/variant/uitvoeringsvorm; map, stam, refs, koormap-slots; flexibele id-vormen) |
| `bieb verwijder` (`delete`) | Catalogus-id wissen; dangling refs / koormap-slots rapporteren |
| `bieb kopieer` (`copy`) | Uitvoeringsvorm kopiëren naar nieuw id |
| `update-werkvoorraad` | Tabel `input\werkvoorraad.md` bijwerken (ook in check/build/serve) |
| `werkbank-status` | Open werkbank-cases; `data\werkbank-status.json` (ook via update-werkvoorraad) |
| `lifecycle-grenzen` | Grenzen werkbank ↔ catalogus (spaties / ruwe formats) |
| *(intern)* `sync_oefenhoek_index.py --svg` | Legacy SVG uit catalogus-`.vsa` → `static\vsa\bladermap\` (via check/build/serve/CI; geen stamp). Scherm gebruikt sibling `{stam}.vsa.svg` zodra die er is. |
| `serve [--r2 production\|development]` | Hugo-preview op http://127.0.0.1:18732/ (niet 1313, niet 18731); `--r2` kiest de R2-map voor ontbrekende blad-PDF's |
| `build` | Site in `generated\site` |
| `check` | CI-spiegel / preflight (validate + publicatie-/importcontroles + bibliotheek-id + koormap-slotlinks + gebreken + Coria + Hugo) |

Intern: `_ensure.cmd` (`--hugo`, `--vsa-tool`), `_msg.cmd` + `cli_style.py`
(console-rollen/kleur; zie bron `repo-scripts.md`), `fingerprint_coria_mxl.py`,
`probe_coria_fetch.py` (Coria play_from_url via github.io; geen raw),
`check_koormap_slot_links.py`, `gebreken.py`, `check_gebreken.py`,
`sync_vsa_products.py`,
`check_vsa_products.py`, `sync_mscz_products.py`,
`check_mscz_products.py`, `sync_tekstblad_products.py`,
`check_tekstblad_products.py`, `sync_import_mvsa.py`,
`check_import_mvsa.py`, `sync_mvsa_products.py`,
`check_mvsa_products.py`, `sync_audio_products.py`,
`check_audio_products.py`, `apply_mscz_layout.py`,
`ensure_bibliotheek_id.py`, `opkuisen.py`, `cleanup_capella_mxl.py`,
`mscz_content_cleanup.py`, `bieb.py`, `bieb_accepteer.py`,
`bieb_hernoem.py`, `bieb_verwijder.py`, `bieb_kopieer.py`,
`update_werkvoorraad.py`, `werkbank_status.py`,
`lifecycle_grenzen.py`, `catalogus_root.py`, `product_meta.py`,
`coria_mxl.py`.

### Woordcontrole bij opkuisen

`opkuisen` volgt dezelfde regel als `.vsa`/`.mvsa`: een woord dat niet in
`data/syllable_dictionary.nl.txt` staat wordt nooit stilzwijgend aangepast.

- **Heel woord in één token** dat niet in de lijst staat: het opkuisen stopt met een
  rapport. Voeg het woord toe aan de lijst, of kuis door met `--allow-unknown-words`
  (dat woord blijft dan ongewijzigd).
- **Woord uit losse lettergrepen** (Capella/MuseScore, zonder betrouwbare streepjes):
  het woord wordt herbouwd uit de begin/middle/end-markeringen en vergeleken met de lijst.
  Afwijkingen worden alleen **gemeld** (niet blokkerend), omdat die markeringen in
  de bronbestanden niet altijd kloppen. Jij beslist dan met de hand.
- Bekende beperking: lettergrepen zonder streepje én zonder begin/middle/end-markering
  kunnen niet tot een woord worden samengevoegd en worden dus niet gecontroleerd.

**Geen forks van VSA-tooling.** Bibliotheek-specifieke wrappers mogen; die
roepen `vsa` / `mvsa` aan. Zie tooling-koppeling (float op `development`,
pin op `main` via `vsa-tooling.pin`).

```cmd
scripts\_ensure.cmd --hugo --vsa-tool
scripts\products.cmd --kinds vsa
check --strict
```
