/*
 * Oefenspeler, rekenkern: MusicXML inlezen en omrekenen naar een speelplan.
 * Geen DOM en geen geluid, zodat tests/oefenspeler-kern.test.mjs hem kan draaien.
 *
 * Tijdmaten:
 *   q = kwartnoten in geschreven volgorde (plaats op de notenbalk)
 *   t = seconden bij tempo 100%, herhalingen uitgeschreven (plaats in de tijd)
 */
(function (globaal) {
  "use strict";

  var ENTITEITEN = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'" };

  function ontcijfer(s) {
    return s.replace(/&(#x[0-9a-fA-F]+|#[0-9]+|[a-z]+);/g, function (m, e) {
      if (e[0] !== "#") return ENTITEITEN[e] !== undefined ? ENTITEITEN[e] : m;
      return String.fromCodePoint(
        e[1] === "x" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)
      );
    });
  }

  /* Kleine XML-lezer: genoeg voor MusicXML (geen DTD-interne definities). */
  function leesXml(tekst) {
    var wortel = { naam: "#", attr: {}, kinderen: [], tekst: "" };
    var stapel = [wortel];
    var re = /<!--[\s\S]*?-->|<\?[\s\S]*?\?>|<!\[CDATA\[([\s\S]*?)\]\]>|<!DOCTYPE[^>]*>|<\/([^\s>]+)\s*>|<([^\s/>!?]+)((?:\s+[^\s=/>]+\s*=\s*(?:"[^"]*"|'[^']*'))*)\s*(\/?)>|([^<]+)/g;
    var m;
    while ((m = re.exec(tekst))) {
      var boven = stapel[stapel.length - 1];
      if (m[1] !== undefined) boven.tekst += m[1];
      else if (m[2]) {
        if (boven.naam !== m[2]) throw new Error("Geen geldige XML bij </" + m[2] + ">");
        stapel.pop();
      } else if (m[3]) {
        var el = { naam: m[3], attr: {}, kinderen: [], tekst: "" };
        var a;
        var are = /([^\s=]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
        while ((a = are.exec(m[4] || "")))
          el.attr[a[1]] = ontcijfer(a[2] !== undefined ? a[2] : a[3]);
        boven.kinderen.push(el);
        if (!m[5]) stapel.push(el);
      } else if (m[6]) boven.tekst += ontcijfer(m[6]);
    }
    if (stapel.length !== 1) throw new Error("Geen geldige XML: het bestand is niet af");
    return wortel;
  }

  function kind(el, naam) {
    if (!el) return null;
    for (var i = 0; i < el.kinderen.length; i++)
      if (el.kinderen[i].naam === naam) return el.kinderen[i];
    return null;
  }
  function alle(el, naam) {
    return el ? el.kinderen.filter(function (k) { return k.naam === naam; }) : [];
  }
  function waarde(el, naam) {
    var k = kind(el, naam);
    return k ? k.tekst.trim() : "";
  }

  var HALVE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };

  function midi(noot) {
    return 12 * (noot.octave + 1) + HALVE[noot.step] + noot.alter;
  }

  /* "Alto (nl, cyrl)" -> stem "Alto", groep "nl, cyrl" */
  function splitsNaam(naam) {
    var m = /^(.*?)\s*\(([^)]*)\)\s*$/.exec(naam);
    return m ? { stem: m[1], groep: m[2] } : { stem: naam, groep: "" };
  }

  function leesMaat(maatEl, toestand) {
    var maat = {
      nr: maatEl.attr.number || "",
      noten: [],
      woorden: [],
      links: "",
      rechts: "",
      herhaalBegin: false,
      herhaalEind: 0,
      sleutel: null,
      toonsoort: null,
      tempos: [],
      q: 0,
    };
    var plek = 0; /* kwarten sinds het begin van de maat */
    var langst = 0;
    var vorigeStart = 0;
    maatEl.kinderen.forEach(function (el) {
      if (el.naam === "attributes") {
        var d = waarde(el, "divisions");
        if (d) toestand.divisies = Number(d) || 1;
        var key = kind(el, "key");
        if (key) maat.toonsoort = Number(waarde(key, "fifths")) || 0;
        var clef = kind(el, "clef");
        if (clef)
          maat.sleutel = {
            teken: waarde(clef, "sign") || "G",
            lijn: Number(waarde(clef, "line")) || 2,
            octaaf: Number(waarde(clef, "clef-octave-change")) || 0,
          };
      } else if (el.naam === "direction") {
        alle(el, "direction-type").forEach(function (dt) {
          var w = waarde(dt, "words");
          if (w) maat.woorden.push({ q: plek, tekst: w });
        });
        var s = kind(el, "sound");
        if (s && s.attr.tempo) maat.tempos.push({ q: plek, bpm: Number(s.attr.tempo) });
      } else if (el.naam === "sound" && el.attr.tempo) {
        maat.tempos.push({ q: plek, bpm: Number(el.attr.tempo) });
      } else if (el.naam === "barline") {
        var kant = el.attr.location === "left" ? "links" : "rechts";
        maat[kant] = waarde(el, "bar-style") || "regular";
        var rep = kind(el, "repeat");
        if (rep && rep.attr.direction === "forward") maat.herhaalBegin = true;
        if (rep && rep.attr.direction === "backward")
          maat.herhaalEind = Number(rep.attr.times) || 2;
      } else if (el.naam === "backup") {
        plek -= Number(waarde(el, "duration")) / toestand.divisies;
      } else if (el.naam === "forward") {
        plek += Number(waarde(el, "duration")) / toestand.divisies;
      } else if (el.naam === "note") {
        if (kind(el, "grace")) return;
        var duur = Number(waarde(el, "duration")) / toestand.divisies;
        var akkoord = !!kind(el, "chord");
        var start = akkoord ? vorigeStart : plek;
        var pitch = kind(el, "pitch");
        var lyric = kind(el, "lyric");
        var noot = {
          q: start,
          duur: duur,
          type: waarde(el, "type"),
          stippen: alle(el, "dot").length,
          rust: !pitch,
          step: pitch ? waarde(pitch, "step") : "",
          alter: pitch ? Number(waarde(pitch, "alter")) || 0 : 0,
          octave: pitch ? Number(waarde(pitch, "octave")) : 0,
          voorteken: waarde(el, "accidental"),
          tekst: waarde(lyric, "text"),
          lettergreep: waarde(lyric, "syllabic"),
          bindBegin: alle(el, "tie").some(function (t) { return t.attr.type === "start"; }),
          bindEind: alle(el, "tie").some(function (t) { return t.attr.type === "stop"; }),
          akkoord: akkoord,
        };
        maat.noten.push(noot);
        vorigeStart = start;
        if (!akkoord) plek += duur;
      }
      if (plek > langst) langst = plek;
    });
    maat.duur = langst;
    return maat;
  }

  function leesStuk(xml) {
    var wortel = leesXml(xml);
    var score = kind(wortel, "score-partwise");
    if (!score) throw new Error("Dit is geen MusicXML-partituur (score-partwise ontbreekt).");
    var namen = {};
    alle(kind(score, "part-list"), "score-part").forEach(function (p) {
      namen[p.attr.id] = waarde(p, "part-name") || p.attr.id;
    });
    var partijen = alle(score, "part").map(function (part) {
      var toestand = { divisies: 1 };
      var naam = namen[part.attr.id] || part.attr.id;
      var delen = splitsNaam(naam);
      var q = 0;
      var maten = alle(part, "measure").map(function (m) {
        var maat = leesMaat(m, toestand);
        maat.q = q;
        q += maat.duur;
        return maat;
      });
      return { id: part.attr.id, naam: naam, stem: delen.stem, groep: delen.groep, maten: maten };
    });
    if (!partijen.length) throw new Error("In dit bestand staat geen enkele partij.");
    var id = kind(score, "identification");
    return {
      titel:
        waarde(kind(score, "work"), "work-title") ||
        waarde(score, "movement-title") ||
        "Zonder titel",
      bron: id ? waarde(id, "rights") : "",
      partijen: partijen,
    };
  }

  /* Volgorde waarin de maten klinken (herhalingstekens uitgeschreven). */
  function volgorde(maten) {
    var uit = [];
    var begin = 0;
    var gedaan = {};
    var i = 0;
    while (i < maten.length && uit.length < 5000) {
      if (maten[i].herhaalBegin) begin = i;
      uit.push(i);
      var keer = maten[i].herhaalEind;
      if (keer) {
        gedaan[i] = (gedaan[i] || 0) + 1;
        if (gedaan[i] < keer) {
          i = begin;
          continue;
        }
        gedaan[i] = 0;
        begin = i + 1;
      }
      i++;
    }
    return uit;
  }

  /* Partijen die samen klinken: dezelfde taalgroep als de gekozen partij. */
  function samen(stuk, gekozen) {
    var groep = stuk.partijen[gekozen].groep;
    var uit = [];
    stuk.partijen.forEach(function (p, i) {
      if (p.groep === groep) uit.push(i);
    });
    return uit;
  }

  function speelplan(stuk, gekozen) {
    var leidend = stuk.partijen[gekozen];
    var bpm = 120;
    /* Tempo per geschreven maat: het laatste dat daarvoor is aangegeven. */
    var tempoBij = leidend.maten.map(function (m) {
      var begin = m.tempos.length && m.tempos[0].q === 0 ? m.tempos[0].bpm : bpm;
      if (m.tempos.length) bpm = m.tempos[m.tempos.length - 1].bpm;
      return [{ q: 0, bpm: begin }].concat(m.tempos);
    });
    function seconden(i, q) {
      var lijst = tempoBij[i];
      var s = 0;
      for (var k = 0; k < lijst.length; k++) {
        var tot = k + 1 < lijst.length ? Math.min(lijst[k + 1].q, q) : q;
        if (tot > lijst[k].q) s += ((tot - lijst[k].q) * 60) / lijst[k].bpm;
      }
      return s;
    }
    var t = 0;
    var segmenten = volgorde(leidend.maten).map(function (i) {
      var seg = { maat: i, t: t, duur: seconden(i, leidend.maten[i].duur) };
      t += seg.duur;
      return seg;
    });
    var stemmen = samen(stuk, gekozen).map(function (pi) {
      var noten = [];
      var open = {}; /* overgebonden noten, per toonhoogte */
      segmenten.forEach(function (seg) {
        var maat = stuk.partijen[pi].maten[seg.maat];
        if (!maat) return;
        maat.noten.forEach(function (n) {
          if (n.rust) return;
          var begin = seg.t + seconden(seg.maat, n.q);
          var duur = seconden(seg.maat, n.q + n.duur) - seconden(seg.maat, n.q);
          var hoogte = midi(n);
          var vorige = n.bindEind ? open[hoogte] : null;
          if (vorige) vorige.duur += duur;
          else {
            vorige = { t: begin, duur: duur, midi: hoogte };
            noten.push(vorige);
          }
          if (n.bindBegin) open[hoogte] = vorige;
          else delete open[hoogte];
        });
      });
      return { partij: pi, noten: noten };
    });
    return {
      segmenten: segmenten,
      stemmen: stemmen,
      duur: t,
      /* geschreven plaats (q) die op tijd tijd klinkt */
      plaats: function (tijd) {
        var seg = segmenten[segmentOp(segmenten, tijd)];
        if (!seg) return { maat: 0, q: 0 };
        var maat = leidend.maten[seg.maat];
        var binnen = Math.max(0, Math.min(tijd - seg.t, seg.duur));
        var laag = 0;
        var hoog = maat.duur;
        for (var k = 0; k < 30; k++) {
          var mid = (laag + hoog) / 2;
          if (seconden(seg.maat, mid) < binnen) laag = mid;
          else hoog = mid;
        }
        return { maat: seg.maat, q: maat.q + hoog };
      },
    };
  }

  function segmentOp(segmenten, tijd) {
    var i = 0;
    while (i + 1 < segmenten.length && segmenten[i + 1].t <= tijd + 1e-6) i++;
    return i;
  }

  /* Vorige/volgende maat (knoppen < en >). */
  function maatStap(plan, tijd, richting) {
    var seg = plan.segmenten;
    var i = segmentOp(seg, tijd);
    if (richting > 0) return i + 1 < seg.length ? seg[i + 1].t : plan.duur;
    /* net voorbij het begin van een maat: eerst naar dat begin */
    if (tijd - seg[i].t > 0.4) return seg[i].t;
    return i > 0 ? seg[i - 1].t : 0;
  }

  var kern = {
    leesXml: leesXml,
    leesStuk: leesStuk,
    volgorde: volgorde,
    samen: samen,
    speelplan: speelplan,
    maatStap: maatStap,
    midi: midi,
  };
  globaal.__oefenKern = kern;
  if (typeof module !== "undefined" && module.exports) module.exports = kern;
})(typeof window !== "undefined" ? window : globalThis);
