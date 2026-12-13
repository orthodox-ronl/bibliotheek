/**
 * Zoekkern voor de bibliotheek: normaliseren, zoekterm lezen en scoren.
 *
 * Geen DOM-code, zodat dezelfde logica in de browser (catalogus-zoek.js)
 * en in Node-tests (scripts/zoek-kern.test.mjs) draait.
 *
 * Regels (zie handleiding "Zoeken"):
 * - Hoofdletters, accenten/trema's, leestekens en _ tellen niet mee.
 * - Streepjes binnen een woord ("eeu-wi-ge", "Drie-eenheid") tellen niet
 *   mee: de zoekterm wordt ook zonder streepjes gezocht. In de index staat
 *   een samengesteld woord zowel los als aaneen (zie build_zoek_index.py).
 * - Een zoekwoord matcht vanaf het begin van een woord ("eeuw" vindt "eeuwige").
 * - Andere namen (alias), gelegenheden en datums staan in entry.namen en tellen
 *   als titel. Een datum ("14 september", "14-9") wordt het merkteken
 *   datumMMDD (zie datum_zoekwoorden in build_zoek_index.py).
 * - Eerst komen de uitvoeringsvormen waarin alle woorden voorkomen; daarna
 *   die met zoveel mogelijk woorden. Binnen gelijke aantallen wint wie alle
 *   gevonden woorden in titel, id of namen heeft, daarna wie de
 *   woorden in de gezochte volgorde (en aaneen) bevat, daarna wie ze in de
 *   titel of het id heeft.
 */
(function (global, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  } else {
    global.CatalogusZoekKern = api;
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  /** Vanaf zoveel letters wordt een zoekwoord ook als begin van een synoniem gezocht. */
  const SYNONYM_PREFIX_MIN = 3;
  /** Woorden van hoogstens zoveel letters ("de", "u") tellen niet als enige reden voor een deeltreffer. */
  const KORT_WOORD = 2;
  /** Bovengrens aan combinaties van synoniemvarianten die als frase worden geprobeerd. */
  const MAX_FRASEN = 24;
  const GEWICHT = { titel: 3, namen: 3, id: 2, tekst: 1 };
  const MAANDEN = [
    "januari", "februari", "maart", "april", "mei", "juni",
    "juli", "augustus", "september", "oktober", "november", "december",
  ];
  const MAAND_KORT = [
    "jan", "feb", "mrt", "apr", "mei", "jun",
    "jul", "aug", "sep", "okt", "nov", "dec",
  ];
  /** "14-9", "14/09" of "14 september" (ook "sep", "sept"). */
  const DATUM = /(^|\s)(\d{1,2})(?:[-/](\d{1,2})|\s+([a-z]{3,})\.?)(?=\s|$)/g;

  const COMPOUND = /[\p{L}\p{N}_]+(?:-[\p{L}\p{N}_]+)+/gu;
  const NIET_WOORD = /[^\p{L}\p{N}_\s]+/gu;

  /** Kleine letters, zonder accenten of trema's (mysteriën -> mysterien). */
  function stripAccents(s) {
    return String(s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[̀-ͯ]/g, "");
  }

  /** "drie-eenheid" -> "drie eenheid drieeenheid" (los én aaneen). */
  function expandCompounds(s) {
    return s.replace(COMPOUND, function (m) {
      const parts = m.split("-");
      return parts.join(" ") + " " + parts.join("");
    });
  }

  /** Zelfde normalisatie als scripts/build_zoek_index.py (normalize_text). */
  function norm(s, synonyms) {
    const map = synonyms || {};
    return expandCompounds(stripAccents(s).replace(/_/g, ""))
      .replace(NIET_WOORD, " ")
      .split(/\s+/)
      .filter(Boolean)
      .map(function (token) {
        return map[token] || token;
      })
      .join(" ");
  }

  function maandNummer(woord) {
    for (let i = 0; i < MAANDEN.length; i++) {
      if (woord === MAAND_KORT[i] || MAANDEN[i].startsWith(woord)) return i + 1;
    }
    return 0;
  }

  function tweeCijfers(n) {
    return (n < 10 ? "0" : "") + n;
  }

  /** Vervangt datums in de (al accentloze) zoekterm door datumMMDD. */
  function vervangDatums(s) {
    return s.replace(DATUM, function (alles, voor, dag, nummer, woord) {
      const d = Number(dag);
      const m = woord ? maandNummer(woord) : Number(nummer);
      if (d < 1 || d > 31 || m < 1 || m > 12) return alles;
      return voor + "datum" + tweeCijfers(m) + tweeCijfers(d);
    });
  }

  function createSearcher(entries, synonymsIn) {
    const synonyms = synonymsIn && typeof synonymsIn === "object" ? synonymsIn : {};

    /** Exacte synoniemen; vanaf 3 letters ook begin van een synoniemsleutel of -waarde. */
    function expandToken(token) {
      if (!token) return [];
      const exact = synonyms[token];
      if (exact) return [exact];
      const alts = [token];
      if (token.length < SYNONYM_PREFIX_MIN) return alts;
      const seen = Object.create(null);
      seen[token] = true;
      Object.keys(synonyms).forEach(function (key) {
        const canon = synonyms[key];
        if (!canon) return;
        if (key.startsWith(token) || canon.startsWith(token)) {
          if (!seen[canon]) {
            seen[canon] = true;
            alts.push(canon);
          }
        }
      });
      return alts;
    }

    /**
     * Zoekterm -> lijst zoekwoorden. Elk zoekwoord heeft alternatieven:
     * "eeu-wi-ge" -> ["eeuwige", "eeu wi ge"]; "alleluja" -> ["alleluia"].
     */
    function queryTokens(raw) {
      const cleaned = vervangDatums(stripAccents(raw))
        .replace(/_/g, "")
        .replace(/[^\p{L}\p{N}_\s-]+/gu, " ")
        .replace(/(^|\s)-+/g, "$1")
        .replace(/-+(?=\s|$)/g, "");
      const tokens = [];
      cleaned
        .split(/\s+/)
        .filter(Boolean)
        .forEach(function (t) {
          const parts = t.split("-").filter(Boolean);
          if (!parts.length) return;
          const joined = parts.join("");
          const forms = [joined];
          if (parts.length > 1) forms.push(parts.join(" "));
          const alts = [];
          const seen = Object.create(null);
          forms.forEach(function (f) {
            expandToken(f).forEach(function (a) {
              if (!seen[a]) {
                seen[a] = true;
                alts.push(a);
              }
            });
          });
          tokens.push({ alts: alts, kort: joined.length <= KORT_WOORD });
        });
      return tokens;
    }

    function phrases(tokens) {
      let result = [[]];
      for (let i = 0; i < tokens.length; i++) {
        const next = [];
        for (let p = 0; p < result.length; p++) {
          for (let a = 0; a < tokens[i].alts.length; a++) {
            next.push(result[p].concat([tokens[i].alts[a]]));
          }
        }
        result = next;
        if (result.length > MAX_FRASEN) {
          result = result.slice(0, MAX_FRASEN);
        }
      }
      return result.map(function (words) {
        return words.join(" ");
      });
    }

    const prepared = (entries || []).map(function (entry) {
      return {
        entry: entry,
        titel: " " + norm((entry.title || "") + " " + (entry.linkTitle || ""), synonyms) + " ",
        id: " " + norm(String(entry.id || "").replace(/[/-]+/g, " "), synonyms) + " ",
        tekst: " " + norm(entry.text || "", synonyms) + " ",
        namen: " " + norm(entry.namen || "", synonyms) + " ",
      };
    });

    /** Een veld is één waarde of een lijst (taal van een gemengd stuk). */
    function waarden(v) {
      return (Array.isArray(v) ? v : [v]).map(function (x) {
        return String(x || "");
      });
    }

    /** Past een filter {soort, toon, taal} toe; lege waarde = alles. */
    function passes(entry, filter) {
      if (!filter) return true;
      return ["soort", "toon", "taal"].every(function (k) {
        return !filter[k] || waarden(entry[k]).indexOf(String(filter[k])) !== -1;
      });
    }

    function search(rawQ, filter) {
      const tokens = queryTokens(rawQ);
      const n = tokens.length;
      if (!n) {
        // Zonder zoekwoorden maar mét filter: alles binnen het filter, op id.
        const actief = filter && (filter.soort || filter.toon || filter.taal);
        if (!actief) return { rows: [], tokenCount: 0, completeCount: 0 };
        const alle = prepared
          .filter(function (p) {
            return passes(p.entry, filter);
          })
          .map(function (p) {
            return { entry: p.entry, complete: true, hits: 0, naam: 0, frase: 0, volgorde: 0, gewicht: 0 };
          })
          .sort(function (a, b) {
            return String(a.entry.id).localeCompare(String(b.entry.id));
          });
        return { rows: alle, tokenCount: 0, completeCount: alle.length };
      }
      const frasen = phrases(tokens);
      const heeftLang = tokens.some(function (t) {
        return !t.kort;
      });
      const minimum = n === 1 ? 1 : Math.max(1, Math.ceil(n / 2));
      const rows = [];

      prepared.forEach(function (p) {
        if (!passes(p.entry, filter)) return;
        let hits = 0;
        let langeHits = 0;
        let gewicht = 0;
        let naamHits = 0;
        const posities = [];
        tokens.forEach(function (tok) {
          let best = 0;
          let pos = -1;
          let inNaam = false;
          tok.alts.forEach(function (alt) {
            const needle = " " + alt;
            if (p.titel.includes(needle)) best = Math.max(best, GEWICHT.titel);
            if (p.namen.includes(needle)) best = Math.max(best, GEWICHT.namen);
            if (p.id.includes(needle)) best = Math.max(best, GEWICHT.id);
            if (p.titel.includes(needle) || p.namen.includes(needle) || p.id.includes(needle)) {
              inNaam = true;
            }
            const at = p.tekst.indexOf(needle);
            if (at >= 0) {
              best = Math.max(best, GEWICHT.tekst);
              if (pos < 0 || at < pos) pos = at;
            }
          });
          if (best) {
            hits += 1;
            if (!tok.kort) langeHits += 1;
            gewicht += best;
          }
          if (inNaam) naamHits += 1;
          posities.push(pos);
        });
        const complete = hits === n;
        if (!complete) {
          if (hits < minimum) return;
          if (heeftLang && langeHits < 1) return;
        }
        let volgorde = 0;
        for (let k = 0; k + 1 < posities.length; k++) {
          if (posities[k] >= 0 && posities[k + 1] > posities[k]) volgorde += 1;
        }
        const frase = frasen.some(function (ph) {
          const needle = " " + ph;
          return (
            p.tekst.includes(needle) ||
            p.titel.includes(needle) ||
            p.namen.includes(needle) ||
            p.id.includes(needle)
          );
        })
          ? 1
          : 0;
        rows.push({
          entry: p.entry,
          complete: complete,
          hits: hits,
          naam: hits && naamHits === hits ? 1 : 0,
          frase: frase,
          volgorde: volgorde,
          gewicht: gewicht,
        });
      });

      rows.sort(function (a, b) {
        return (
          b.hits - a.hits ||
          b.naam - a.naam ||
          b.frase - a.frase ||
          b.volgorde - a.volgorde ||
          b.gewicht - a.gewicht ||
          String(a.entry.id).localeCompare(String(b.entry.id))
        );
      });
      const completeCount = rows.filter(function (r) {
        return r.complete;
      }).length;
      return { rows: rows, tokenCount: n, completeCount: completeCount };
    }

    /**
     * Keuzes voor de dropdowns: {soort:[{waarde,aantal}], toon:[...], taal:[...]}.
     * Toon numeriek gesorteerd, de rest alfabetisch; lege waarden tellen niet mee.
     */
    function facets() {
      const out = { soort: {}, toon: {}, taal: {} };
      entries.forEach(function (e) {
        Object.keys(out).forEach(function (k) {
          waarden(e[k]).forEach(function (v) {
            if (v) out[k][v] = (out[k][v] || 0) + 1;
          });
        });
      });
      const res = {};
      Object.keys(out).forEach(function (k) {
        res[k] = Object.keys(out[k])
          .sort(function (a, b) {
            return k === "toon" ? Number(a) - Number(b) : a.localeCompare(b, "nl");
          })
          .map(function (v) {
            return { waarde: v, aantal: out[k][v] };
          });
      });
      return res;
    }

    return { search: search, facets: facets };
  }

  return { createSearcher: createSearcher, norm: norm, stripAccents: stripAccents };
});
