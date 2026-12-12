/* Zoeklogica voor de handleiding (zonder scherm; ook te testen met Node).
 *
 * Twee manieren van zoeken, automatisch gekozen:
 *  - syntaxmodus: de term bevat leestekens als @ { [ \ | & -- (of staat tussen
 *    backticks): de hele term wordt LETTERLIJK gezocht, op tekengrens
 *    (@tekst vindt niet @tekstdichter, tenzij je @tekst* typt);
 *  - woordmodus: gewone woorden. Alle woorden moeten voorkomen, volgorde maakt niet
 *    uit, beginstukken tellen (kuis vindt kuiser), eenvoudige stam, synoniemen en,
 *    als er niets is, een kleine typefout.
 * Extra: "letterlijke zin", -woord om uit te sluiten, soort:naslag, brontype:mvsa.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.HandleidingZoekKern = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  /* Tekens gelijktrekken die er hetzelfde uitzien: NFKC, krullende aanhalingstekens,
     verschillende streepjes en bijzondere/onzichtbare spaties. */
  function prep(s) {
    return String(s)
      .normalize("NFKC")
      .replace(/[\u200b-\u200d\u2060\ufeff\u00ad]/g, "")
      .replace(/[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]/g, " ")
      .replace(/[\u2018\u2019\u201a\u201b\u2032]/g, "'")
      .replace(/[\u201c\u201d\u201e\u201f\u2033]/g, '"')
      .replace(/\u2014/g, "--")
      .replace(/[\u2010-\u2013\u2015\u2212]/g, "-");
  }

  /* Zonder spaties en in kleine letters: voor de laatste, ruimste vergelijking. */
  function kaal(s) {
    return prep(s).replace(/\s+/g, "").toLowerCase();
  }

  function vouw(s) {
    return prep(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }

  // Schrijfwijzen van shortcodes gelijktrekken (escaped en niet-escaped vorm).
  function normaliseerSyntax(q) {
    return q
      .replace(/\{\{<\/\*/g, "{{<")
      .replace(/\{\{%\/\*/g, "{{%")
      .replace(/\{\{([<%])\s*/g, "{{$1 ")
      .replace(/\s*\*\/([>%])\}\}/g, " $1}}");
  }

  var SYNTAX_TEKENS = /[@{}\[\]\\|&~<>*=_]|(^|\s|\w)--|\w\.\w|^\.|\/|-:/;
  var WOORDTEKEN = /[\p{L}\p{N}_]/u;

  function parseQuery(invoer) {
    var q = prep(invoer || "").trim();
    var filters = { soort: "", brontype: "" };
    var frasen = [];
    var uit = [];
    // filters
    q = q.replace(/(?:^|\s)(soort|brontype|type):(\S+)/gi, function (m, k, v) {
      filters[k.toLowerCase() === "type" ? "soort" : k.toLowerCase()] = vouw(v);
      return " ";
    });
    // "frases"
    q = q.replace(/"([^"]+)"/g, function (m, f) {
      frasen.push(vouw(f.trim()));
      return " ";
    });
    // -woord uitsluiten (niet bij -- opties)
    q = q.replace(/(?:^|\s)-(?!-)([^\s-][^\s]*)/g, function (m, w) {
      uit.push(vouw(w));
      return " ";
    });
    q = q.replace(/\s+/g, " ").trim();
    if (!q && !frasen.length && uit.length) {
      // Alleen "-woord": dat was geen uitsluiting maar een optie die met een enkel streepje is getypt.
      q = uit.map(function (w) { return "-" + w; }).join(" ");
      uit = [];
    }
    var backtick = /^`(.*)`$/.exec(q);
    if (backtick) q = backtick[1].trim();
    q = q.replace(/`/g, "");
    var wild = false;
    if (/\*$/.test(q) && q.length > 1) {
      wild = true;
      q = q.slice(0, -1);
    }
    var gen = normaliseerSyntax(q);
    var syntax = !!backtick || SYNTAX_TEKENS.test(gen);
    return {
      raw: String(invoer || ""),
      syntax: syntax && gen.length > 0,
      needle: gen.toLowerCase(),
      wild: wild,
      woorden: vouw(gen).split(/[^\p{L}\p{N}]+/u).filter(Boolean),
      frasen: frasen,
      uit: uit,
      filters: filters,
      leeg: !gen && !frasen.length,
    };
  }

  function stam(w) {
    var s = w;
    var eind = ["ingen", "ing", "en", "er", "ers", "e", "s", "t", "d"];
    for (var i = 0; i < eind.length; i++) {
      var e = eind[i];
      if (s.length - e.length >= 4 && s.slice(-e.length) === e) {
        s = s.slice(0, -e.length);
        break;
      }
    }
    return s;
  }

  function woordPast(woord, alt, typo) {
    if (alt.length <= 2) return woord === alt;
    var s = stam(alt);
    if (woord.indexOf(s) === 0) return true;
    if (typo && alt.length >= 6 && woord.length >= alt.length - 1) {
      return afstand(woord.slice(0, alt.length), alt) <= 1 || afstand(woord, alt) <= 1;
    }
    return false;
  }

  function afstand(a, b) {
    if (a === b) return 0;
    if (Math.abs(a.length - b.length) > 1) return 2;
    var vorige = [];
    var i, j;
    for (j = 0; j <= b.length; j++) vorige[j] = j;
    for (i = 1; i <= a.length; i++) {
      var huidig = [i];
      for (j = 1; j <= b.length; j++) {
        huidig[j] = Math.min(
          vorige[j] + 1,
          huidig[j - 1] + 1,
          vorige[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)
        );
      }
      vorige = huidig;
    }
    return vorige[b.length];
  }

  function maakZoeker(data) {
    var entries = (data.entries || []).map(function (e) {
      var tekst = prep(e.tekst || "");
      var code = prep(e.code || "");
      var kop = prep(e.kop || "");
      return {
        e: e,
        codeK: kaal(code),
        kopK: kaal(kop),
        tekstK: kaal(tekst),
        tekstP: tekst,
        codeP: code,
        kopL: kop.toLowerCase(),
        codeL: code.toLowerCase(),
        tekstL: tekst.toLowerCase(),
        kopV: vouw(kop),
        titelV: vouw(e.titel || ""),
        tekstV: vouw(tekst),
        codeV: vouw(code),
        ookV: vouw(e.ook || ""),
        woorden: null,
        kopWoorden: null,
      };
    });
    var groepen = (data.synoniemen || []).map(function (g) {
      return g.map(function (x) {
        return vouw(x);
      });
    });

    function woordenVan(x) {
      if (!x.woorden) {
        var splits = function (s) {
          return s.split(/[^\p{L}\p{N}]+/u).filter(Boolean);
        };
        x.woorden = new Set(splits(x.kopV + " " + x.titelV + " " + x.tekstV + " " + x.codeV + " " + x.ookV));
        x.kopWoorden = new Set(splits(x.kopV));
        x.titelWoorden = new Set(splits(x.titelV));
      }
      return x;
    }

    function alternatieven(token) {
      var alts = [token];
      groepen.forEach(function (g) {
        var raak = g.some(function (lid) {
          return lid === token || (token.length >= 3 && stam(lid) === stam(token));
        });
        if (raak)
          g.forEach(function (lid) {
            if (alts.indexOf(lid) < 0) alts.push(lid);
          });
      });
      return alts;
    }

    function pastAlt(x, alt, typo, set) {
      if (alt.indexOf(" ") >= 0) return x.tekstV.indexOf(alt) >= 0 || x.kopV.indexOf(alt) >= 0;
      var w = set || x.woorden;
      if (alt.length <= 2) return w.has(alt);
      var gevonden = false;
      w.forEach(function (woord) {
        if (!gevonden && woordPast(woord, alt, typo)) gevonden = true;
      });
      return gevonden;
    }

    function filterOk(x, f) {
      if (f.soort && vouw(x.e.soort || "") !== f.soort) return false;
      if (f.brontype && vouw(x.e.brontype || "") !== f.brontype) return false;
      return true;
    }

    function vindSyntax(hooi, naald, streng, wild) {
      var i = -1;
      var aantal = 0;
      var eerste = -1;
      var linksWoord = WOORDTEKEN.test(naald.charAt(0));
      var rechtsWoord = WOORDTEKEN.test(naald.charAt(naald.length - 1));
      while ((i = hooi.indexOf(naald, i + 1)) >= 0) {
        if (streng) {
          if (linksWoord && i > 0 && WOORDTEKEN.test(hooi.charAt(i - 1))) continue;
          var na = hooi.charAt(i + naald.length);
          if (rechtsWoord && !wild && na && (WOORDTEKEN.test(na) || na === "-")) continue;
        }
        if (eerste < 0) eerste = i;
        aantal++;
      }
      return { aantal: aantal, eerste: eerste };
    }

    function snippet(tekst, tekstL, begin, lengte) {
      if (begin < 0 || !tekst) {
        return { voor: "", treffer: "", na: tekst ? tekst.slice(0, 140) : "" };
      }
      var van = Math.max(0, begin - 60);
      var tot = Math.min(tekst.length, begin + lengte + 100);
      return {
        voor: (van > 0 ? "…" : "") + tekst.slice(van, begin),
        treffer: tekst.slice(begin, begin + lengte),
        na: tekst.slice(begin + lengte, tot) + (tot < tekst.length ? "…" : ""),
      };
    }

    function zoekSyntax(p, streng) {
      var uit = [];
      var naald = p.needle;
      entries.forEach(function (x) {
        if (!filterOk(x, p.filters)) return;
        var c = vindSyntax(x.codeL, naald, streng, p.wild);
        var k = vindSyntax(x.kopL, naald, streng, p.wild);
        var t = vindSyntax(x.tekstL, naald, streng, p.wild);
        if (!c.aantal && !k.aantal && !t.aantal) return;
        var score = 0;
        if (c.aantal) score += 100 + Math.min(c.aantal, 5) * 2;
        if (k.aantal) score += 90;
        if (x.kopL === naald) score += 60;
        if (t.aantal) score += 40;
        if (x.e.soort === "naslag") score += 30;
        else if (x.e.soort === "melding") score += 10;
        if (!streng) score -= 30;
        var sn;
        if (c.aantal) sn = snippet(x.codeP, x.codeL, c.eerste, naald.length);
        else sn = snippet(x.tekstP, x.tekstL, t.eerste >= 0 ? t.eerste : k.eerste, naald.length);
        if (c.aantal && x.tekstP) {
          // toon liever lopende tekst als die ook de term heeft: meer context
          if (t.aantal) sn = snippet(x.tekstP, x.tekstL, t.eerste, naald.length);
        }
        uit.push({ e: x.e, score: score, snippet: sn });
      });
      return uit;
    }

    /* Laatste redmiddel: alle spaties negeren (en alles gelijktrekken). */
    function zoekKaal(p) {
      var naald = kaal(p.needle);
      if (naald.length < 2) return [];
      var uit = [];
      var anker = (p.needle.match(/[\p{L}\p{N}]{2,}/gu) || []).sort(function (a, b) {
        return b.length - a.length;
      })[0];
      entries.forEach(function (x) {
        if (!filterOk(x, p.filters)) return;
        var inCode = x.codeK.indexOf(naald) >= 0;
        var inKop = x.kopK.indexOf(naald) >= 0;
        var inTekst = x.tekstK.indexOf(naald) >= 0;
        if (!inCode && !inKop && !inTekst) return;
        var score = (inCode ? 60 : 0) + (inKop ? 50 : 0) + (inTekst ? 20 : 0) + (x.e.soort === "naslag" ? 20 : 0);
        var bron = inCode ? x.codeP : x.tekstP;
        var bronL = bron.toLowerCase();
        var pos = anker ? bronL.indexOf(anker.toLowerCase()) : -1;
        uit.push({ e: x.e, score: score, snippet: snippet(bron, bronL, pos, anker ? anker.length : 0) });
      });
      return uit;
    }

    function zoekWoorden(p, typo) {
      var uit = [];
      var tokens = p.woorden;
      var alts = tokens.map(alternatieven);
      var heel = tokens.join(" ");
      entries.forEach(function (x) {
        if (!filterOk(x, p.filters)) return;
        woordenVan(x);
        var score = 0;
        var kopAantal = 0;
        for (var i = 0; i < tokens.length; i++) {
          var opties = alts[i];
          var inKop = opties.some(function (a) {
            return pastAlt(x, a, typo, x.kopWoorden);
          });
          var inTitel = !inKop && opties.some(function (a) {
            return pastAlt(x, a, typo, x.titelWoorden);
          });
          var ergens = inKop || inTitel || opties.some(function (a) {
            return pastAlt(x, a, typo);
          });
          if (!ergens) return;
          if (inKop) {
            score += 30;
            kopAantal++;
          } else if (inTitel) score += 10;
          else score += 8;
          if (x.ookV && opties.some(function (a) { return x.ookV.indexOf(a) >= 0; })) score += 20;
        }
        for (var f = 0; f < p.frasen.length; f++) {
          var fr = p.frasen[f];
          if (x.tekstV.indexOf(fr) < 0 && x.kopV.indexOf(fr) < 0 && x.codeV.indexOf(fr) < 0) return;
          score += 40;
        }
        for (var u = 0; u < p.uit.length; u++) {
          var verboden = alternatieven(p.uit[u]);
          if (verboden.some(function (a) { return pastAlt(x, a, false); })) return;
        }
        if (tokens.length > 1 && x.tekstV.indexOf(heel) >= 0) score += 40;
        if (tokens.length && kopAantal === tokens.length) score += 50;
        if (x.e.soort === "begrip") score += 20;
        else if (x.e.soort === "naslag") score += 8;
        var eerste = -1;
        var lengte = 0;
        var bron = p.frasen.length && !tokens.length ? p.frasen[0] : null;
        if (bron) {
          eerste = x.tekstL.indexOf(bron);
          lengte = bron.length;
        } else {
          for (var t = 0; t < tokens.length && eerste < 0; t++) {
            var s = stam(tokens[t]);
            var pos = x.tekstL.indexOf(s);
            if (pos >= 0) {
              eerste = pos;
              lengte = Math.max(s.length, tokens[t].length);
              // hele woord laten zien als het langer is
              var m = /^[\p{L}\p{N}]*/u.exec(x.e.tekst.slice(pos));
              if (m && m[0].length > lengte) lengte = m[0].length;
            }
          }
        }
        uit.push({ e: x.e, score: score, snippet: snippet(x.e.tekst, x.tekstL, eerste, lengte) });
      });
      return uit;
    }

    function esc(t) {
      return t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    }

    /* Categorieen waarin een plek valt voor deze zoekterm (een plek kan er meer hebben). */
    function categorieen(x, p) {
      var e = x.e;
      var cats = [];
      var termen = p.syntax ? [p.needle] : p.woorden;
      if (e.soort === "melding") cats.push("Foutmelding");
      if (e.soort === "begrip") cats.push("Begrip");
      if (e.soort === "frontmatter") cats.push("Frontmatter");
      if (e.soort === "naslag" && /^commando/i.test(e.kop)) cats.push("Commando");
      else if (/\/scripts\//.test(e.url)) cats.push("Commando");
      if (/^directive/i.test(e.kop) || (p.syntax && p.needle.charAt(0) === "@")) cats.push("Directive");
      if (/\/werktrajecten\//.test(e.url)) cats.push("Werktraject");
      var inCode = termen.some(function (t) {
        return t && /\{\{[<%]/.test(x.codeL) && new RegExp("\\{\\{[<%]\\s*/?[^}]*" + esc(t)).test(x.codeL);
      });
      if (inCode || (p.syntax && p.needle.indexOf("{{") === 0)) cats.push("Shortcode");
      var ext = termen.some(function (t) {
        return t && t.length >= 2 && !p.syntax && new RegExp("\\." + esc(t) + "(?![\\p{L}\\p{N}])", "u").test(x.codeL + " " + x.tekstL);
      });
      if (ext) cats.push("Bestandsformaat");
      if (e.soort === "naslag" && cats.indexOf("Commando") < 0 && cats.indexOf("Directive") < 0) cats.push("Naslag");
      if (!cats.length) cats.push("Uitleg");
      return cats;
    }

    /* Veel woorden (bijv. een geplakte foutmelding): minstens 60% moet voorkomen. */
    function zoekRuim(p) {
      var tokens = p.woorden.filter(function (w) {
        return w.length >= 3;
      });
      if (tokens.length < 4) return [];
      var uit = [];
      entries.forEach(function (x) {
        if (!filterOk(x, p.filters)) return;
        woordenVan(x);
        var raak = 0;
        tokens.forEach(function (t) {
          if (x.woorden.has(t) || pastAlt(x, t, false)) raak++;
        });
        if (raak / tokens.length < 0.6) return;
        var score = raak * 10 + (x.e.soort === "melding" ? 40 : 0);
        if (x.tekstV.indexOf(tokens.slice(0, 3).join(" ")) >= 0) score += 30;
        var eerste = -1;
        var lengte = 0;
        for (var i = 0; i < tokens.length && eerste < 0; i++) {
          var pos = x.tekstL.indexOf(tokens[i]);
          if (pos >= 0) {
            eerste = pos;
            lengte = tokens[i].length;
          }
        }
        uit.push({ e: x.e, score: score, snippet: snippet(x.e.tekst, x.tekstL, eerste, lengte), x: x });
      });
      return uit;
    }

    function beperkPerPagina(lijst, max) {
      var teller = {};
      return lijst.filter(function (r) {
        var pagina = r.e.url.split("#")[0];
        teller[pagina] = (teller[pagina] || 0) + 1;
        return teller[pagina] <= max;
      });
    }

    /* "weergave", "weergave:" of "weergave: vsa" -> de sleutel (zonder punt-deel), anders "". */
    function sleutelVan(invoer) {
      var q = prep(invoer || "").replace(/`/g, "").trim();
      var m = /^([\p{L}_][\p{L}\p{N}_-]*)(?:\.[\p{L}\p{N}_]+)*(?:\s*:(?:\s.*)?)?$/u.exec(q);
      if (!m) return "";
      if (q.indexOf(":") < 0 && /\s/.test(q)) return "";
      return vouw(m[1]);
    }

    function zoek(invoer, opties) {
      opties = opties || {};
      var p = parseQuery(invoer);
      if (p.leeg) return { modus: "leeg", p: p, resultaten: [], totaal: 0, categorieen: [] };
      var res;
      var modus;
      if (p.syntax) {
        modus = "syntax";
        res = zoekSyntax(p, true);
        if (!res.length) res = zoekSyntax(p, false);
        if (!res.length && /\s*[>%]\}\}$/.test(p.needle)) {
          // {{< bieb >}} getypt terwijl er argumenten tussen staan: zoek zonder sluitstuk.
          p.needle = p.needle.replace(/\s*[>%]\}\}$/, "");
          res = zoekSyntax(p, true);
        }
        if (!res.length) {
          res = zoekKaal(p);
          if (res.length) modus = "syntax-ruim";
        }
      } else {
        modus = "woorden";
        res = zoekWoorden(p, false);
        if (!res.length && p.woorden.length) {
          res = zoekWoorden(p, true);
          if (res.length) modus = "woorden-typo";
        }
        if (!res.length) {
          res = zoekRuim(p);
          if (res.length) modus = "woorden-ruim";
        }
        if (!res.length) {
          res = zoekKaal(p);
          if (res.length) modus = "syntax-ruim";
        }
      }
      // Een frontmatter-sleutel (weergave, weergave:, weergave: vsa) komt altijd bovenaan.
      var sl = sleutelVan(invoer);
      if (sl) {
        entries.forEach(function (x) {
          if (!x.e.sleutel || vouw(x.e.sleutel) !== sl || !filterOk(x, p.filters)) return;
          var bestaand = res.filter(function (r) { return r.e === x.e; })[0];
          if (bestaand) bestaand.score += 1000;
          else res.push({ e: x.e, score: 1000, snippet: snippet(x.e.tekst, x.tekstL, -1, 0) });
        });
      }
      var byEntry = new Map();
      entries.forEach(function (x) {
        byEntry.set(x.e, x);
      });
      var teller = {};
      res.forEach(function (r) {
        r.cats = categorieen(byEntry.get(r.e), p);
        r.cats.forEach(function (c) {
          teller[c] = (teller[c] || 0) + 1;
        });
      });
      var cats = Object.keys(teller)
        .map(function (c) {
          return { naam: c, aantal: teller[c] };
        })
        .sort(function (a, b) {
          return b.aantal - a.aantal;
        });
      var alle = res.length;
      if (opties.cat) {
        res = res.filter(function (r) {
          return r.cats.indexOf(opties.cat) >= 0;
        });
      }
      res.sort(function (a, b) {
        return b.score - a.score;
      });
      var totaal = res.length;
      return { modus: modus, p: p, resultaten: beperkPerPagina(res, 3), totaal: totaal, alle: alle, categorieen: cats };
    }

    return { zoek: zoek };
  }

  return { vouw: vouw, parseQuery: parseQuery, normaliseerSyntax: normaliseerSyntax, maakZoeker: maakZoeker };
});
