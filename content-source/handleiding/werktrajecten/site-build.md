---
title: "Site-build"
linkTitle: "Site-build"
weight: 50
---

# Site-build

Dit werktraject zet `content-source` om naar een browsbare site:
lokaal onder `generated\site`, of op GitHub Pages na een push.

{{< cue >}}
```cmd
check
serve
```
Open http://127.0.0.1:18732/ — **niet** poort 1313, niet 18731.
{{< /cue >}}

## Waartoe

Koorleden en jij zien markdown, SVG’s, PDF’s en knoppen pas nadat de
site is gebouwd. Productpipelines (`products --kinds vsa`, `products --kinds mscz`, …)
draai je lokaal vóór `check`; CI controleert versheid maar schrijft die
producten niet. Lifecycle van een uitvoeringsvorm:
[Levenscyclus](../../start/levenscyclus/).

## Eindresultaat

| Output | Rol |
| --- | --- |
| `static\mxl\c\` | Coria-MusicXML (fingerprint; gegenereerd, niet committen) |
| `generated\site` | Hugo-site |
| GitHub Pages | Productie / preview / branch-URL |

**Klaar** als: `check` groen is; lokaal opent de preview; na push is de
juiste Pages-URL bijgewerkt.

| Branch | URL |
| --- | --- |
| `main` | https://orthodox-ronl.github.io/bibliotheek/ |
| `development` | https://orthodox-ronl.github.io/bibliotheek/preview/ |
| andere | https://orthodox-ronl.github.io/bibliotheek/{slug}/ (alleen op verzoek) |

Een push op `development` of `main` zet de site vanzelf online. Voor een
andere branch controleert GitHub alleen. Wil je die branch toch online
bekijken (een proefsite), doe dan dit op GitHub, in de repository
**bibliotheek**:

1. Klik bovenaan op **Actions**.
2. Klik links op **Deploy site to GitHub Pages**.
3. Klik rechts op **Run workflow**.
4. Kies bij **Use workflow from** jouw branch.
5. Vink het vakje voor de proefsite aan.
6. Klik op de groene knop **Run workflow**.

Na een nieuwe push op die branch verandert de proefsite pas als je deze
stappen opnieuw doet. Is de branch opgenomen in `development`, dan ruimt
GitHub de proefsite op.

## Volgorde

```text
content-source (bronnen + product-siblings)
    |
    +-- fingerprint_coria_mxl  ->  static/mxl/c + data/coria-fp.json
    +-- probe_coria_fetch      ->  data/coria-public-base.json (base = github.io)
    +-- python scripts\sync_oefenhoek_index.py --svg  ->  static/vsa/bladermap (legacy fallback)
    +-- Hugo  ->  generated/site
```

Productpipelines (`products --kinds vsa`, `products --kinds mscz`, `products --kinds mvsa`, …)
draai je lokaal; CI controleert versheid maar schrijft die producten niet.
Het schermplaatje is de sibling `{stam}.vsa.svg`, of voor een `.mvsa` de tekening van de eigen muziekrenderer.
De bladermap-SVG is alleen de fallback zolang `{stam}.vsa.svg` ontbreekt.
Het koormap-blad `index.md.pdf` maak je met `pdf.cmd`, ook lokaal;
de site-build controleert dat bestand niet.

## See also

- [check](/handleiding/scripts/check/)
- [serve](/handleiding/scripts/serve/)
- [Wat heb je nodig](/handleiding/start/wat-heb-je-nodig/)
