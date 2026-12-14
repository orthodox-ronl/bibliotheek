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
        if (boven.naam !== m[2]) throw new Error("Het bestand is beschadigd.");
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
    if (stapel.length !== 1) throw new Error("Het bestand is niet compleet.");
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
      slotStart: "", /* 1e/2e slot (volta) */
      slotEind: false,
      segno: false,
      coda: false,
      fine: false,
      naarCoda: false,
      ds: false,
      dc: false,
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
        if (s) leesKlankaanwijzing(maat, s, plek);
      } else if (el.naam === "sound") {
        leesKlankaanwijzing(maat, el, plek);
      } else if (el.naam === "barline") {
        var kant = el.attr.location === "left" ? "links" : "rechts";
        maat[kant] = waarde(el, "bar-style") || "regular";
        var rep = kind(el, "repeat");
        if (rep && rep.attr.direction === "forward") maat.herhaalBegin = true;
        if (rep && rep.attr.direction === "backward")
          maat.herhaalEind = Number(rep.attr.times) || 2;
        var slot = kind(el, "ending");
        if (slot) {
          if (slot.attr.type === "start") maat.slotStart = slot.attr.number || "1";
          else maat.slotEind = true;
        }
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
        var tekens = kind(el, "notations");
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
          /* sommige bestanden hebben het koppelstreepje ook in de tekst zelf */
          tekst: waarde(lyric, "text").replace(/(.)-+$/, "$1"),
          lettergreep: /.-$/.test(waarde(lyric, "text")) ? "begin" : waarde(lyric, "syllabic"),
          bindBegin: alle(el, "tie").some(function (t) { return t.attr.type === "start"; }),
          bindEind: alle(el, "tie").some(function (t) { return t.attr.type === "stop"; }),
          akkoord: akkoord,
          stemnr: waarde(el, "voice") || "1",
          boogBegin: alle(tekens, "slur").some(function (t) { return t.attr.type === "start"; }),
          boogEind: alle(tekens, "slur").some(function (t) { return t.attr.type === "stop"; }),
          fermate: !!kind(tekens, "fermata"),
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

  function leesKlankaanwijzing(maat, s, plek) {
    var a = s.attr;
    if (a.tempo) maat.tempos.push({ q: plek, bpm: Number(a.tempo) });
    if (a.segno) maat.segno = true;
    if (a.coda) maat.coda = true;
    if (a.fine) maat.fine = true;
    if (a.tocoda) maat.naarCoda = true;
    if (a.dalsegno) maat.ds = true;
    if (a.dacapo) maat.dc = true;
  }

  var STEMNAMEN = [
    ["S", "Sopraan", /^(soprano|sopraan|s)$/i],
    ["A", "Alt", /^(alto|alt|a)$/i],
    ["T", "Tenor", /^(tenor|t)$/i],
    ["B", "Bas", /^(bass|bas|b)$/i],
  ];

  function metStem(partij, letter) {
    for (var i = 0; i < STEMNAMEN.length; i++) {
      var s = STEMNAMEN[i];
      if (letter ? s[0] !== letter : !s[2].test(partij.stem)) continue;
      partij.letter = s[0];
      partij.stem = s[1];
      partij.naam = partij.groep ? s[1] + " (" + partij.groep + ")" : s[1];
      return partij;
    }
    partij.letter = "";
    return partij;
  }

  /* Meer stemmen op een balk: splits ze. Twee naamloze stemmen (partituurvorm)
   * zijn S+A of T+B; anders krijgen ze de naam van de balk met een nummer. */
  function splitsStemmen(partij, nummer) {
    var nrs = [];
    partij.maten.forEach(function (m) {
      m.noten.forEach(function (n) {
        if (nrs.indexOf(n.stemnr) < 0) nrs.push(n.stemnr);
      });
    });
    if (nrs.length < 2) {
      if (!partij.stem.trim()) partij.stem = partij.naam = "Stem " + (nummer + 1);
      return [metStem(partij)];
    }
    nrs.sort();
    var sleutel = partij.maten[0] && partij.maten[0].sleutel;
    var laag = sleutel ? sleutel.teken === "F" : nummer > 0;
    var satb = nrs.length === 2 && !partij.stem.trim();
    return nrs.map(function (nr, i) {
      var deel = {
        id: partij.id + "-" + nr, naam: partij.naam, stem: partij.stem, groep: partij.groep,
        maten: partij.maten.map(function (m) {
          var kopie = Object.assign({}, m);
          kopie.noten = m.noten.filter(function (n) { return n.stemnr === nr; });
          return kopie;
        }),
      };
      if (satb) return metStem(deel, (laag ? ["T", "B"] : ["S", "A"])[i]);
      deel.stem = (partij.stem.trim() || "Stem") + " " + (i + 1);
      deel.naam = deel.groep ? deel.stem + " (" + deel.groep + ")" : deel.stem;
      return metStem(deel);
    });
  }

  /* Twee keer "Sopraan" (S1 en S2 bij VSA-tooling) wordt "Sopraan 1" en "Sopraan 2". */
  function nummerDubbele(partijen) {
    var aantal = {};
    function sleutel(p) { return p.groep + "|" + p.stem; }
    partijen.forEach(function (p) { aantal[sleutel(p)] = (aantal[sleutel(p)] || 0) + 1; });
    var teller = {};
    partijen.forEach(function (p) {
      var k = sleutel(p);
      if (aantal[k] < 2) return;
      var nr = (teller[k] = (teller[k] || 0) + 1);
      p.stem += " " + nr;
      if (p.letter) p.letter += nr;
      p.naam = p.groep ? p.stem + " (" + p.groep + ")" : p.stem;
    });
  }

  /* [duur in kwarten, notensoort, aantal punten] */
  var VORMEN = [];
  [[8, "breve"], [4, "whole"], [2, "half"], [1, "quarter"], [0.5, "eighth"], [0.25, "16th"]].forEach(function (v) {
    [0, 1, 2].forEach(function (p) { VORMEN.push([v[0] * (2 - Math.pow(0.5, p)), v[1], p]); });
  });

  /*
   * Verbonden noten op dezelfde lettergreep worden in de partituur als een noot
   * geschreven (halve + kwart + halve + kwart = hele met punt).
   */
  function voegSamen(noten) {
    var uit = [];
    var i = 0;
    while (i < noten.length) {
      /* hoe ver loopt de keten verbonden noten, en welk begin ervan is een noot? */
      var eerste = noten[i];
      var duur = eerste.duur;
      var tot = i;
      var vorm = null;
      for (var j = i + 1; j < noten.length; j++) {
        var v = noten[j - 1];
        var n = noten[j];
        if (!(v.bindBegin && n.bindEind && !n.tekst && !n.rust && !v.rust &&
              midi(v) === midi(n) && Math.abs(v.q + v.duur - n.q) < 1e-6)) break;
        duur += n.duur;
        var som = duur;
        var past = VORMEN.filter(function (x) { return Math.abs(x[0] - som) < 1e-6; })[0];
        if (past) {
          vorm = past;
          tot = j;
        }
      }
      if (vorm) {
        var deel = noten.slice(i, tot + 1);
        uit.push(Object.assign({}, eerste, {
          duur: vorm[0], type: vorm[1], stippen: vorm[2], bindBegin: noten[tot].bindBegin,
          boogBegin: deel.some(function (x) { return x.boogBegin; }),
          boogEind: deel.some(function (x) { return x.boogEind; }),
          fermate: deel.some(function (x) { return x.fermate; }),
        }));
      } else uit.push(eerste);
      i = tot + 1;
    }
    return uit;
  }

  function letters(s) {
    return s.toLowerCase().replace(/[^0-9a-z\u00c0-\u024f\u0400-\u04ff]/g, "");
  }

  /*
   * Zoek bij de lettergrepen van een maat die van de .vsa-bron (vsa.lettergrepen:
   * {t, hoog, lang, om, woordverder, regeleind}). Geeft per lettergreep van de
   * maat een object of null. Vergelijkt alleen de letters.
   */
  function vsaBij(vsa, teksten) {
    var uit = teksten.map(function () { return null; });
    if (!vsa || !teksten.length) return uit;
    var alles = "";
    var van = vsa.lettergrepen.map(function (l) {
      var begin = alles.length;
      alles += letters(l.t);
      return begin;
    });
    var zoek = teksten.map(letters).join("");
    var plek = zoek ? alles.indexOf(zoek) : -1;
    if (plek < 0) return uit;
    var gehad = -1;
    teksten.forEach(function (t, i) {
      var eind = plek + letters(t).length;
      var k = -1;
      for (var j = 0; j < van.length && van[j] < eind; j++) k = j;
      if (k >= 0 && k !== gehad) {
        var l = vsa.lettergrepen[k];
        var vol = van[k] + letters(l.t).length <= eind; /* de laatste van deze lettergreep */
        uit[i] = {
          hoog: van[k] >= plek ? l.hoog : "", lang: van[k] >= plek ? l.lang : "", om: l.om,
          woordverder: vol ? l.woordverder : true, regeleind: vol && l.regeleind,
        };
        gehad = k;
      }
      plek = eind;
    });
    return uit;
  }

  function leesStuk(xml) {
    var wortel = leesXml(xml);
    var score = kind(wortel, "score-partwise");
    if (!score) throw new Error("Dit is geen muziekbestand dat de speler kan lezen.");
    var namen = {};
    alle(kind(score, "part-list"), "score-part").forEach(function (p) {
      namen[p.attr.id] = waarde(p, "part-name"); /* kan leeg zijn */
    });
    var partijen = [];
    alle(score, "part").forEach(function (part, nummer) {
      var toestand = { divisies: 1 };
      var naam = namen[part.attr.id] || "";
      var delen = splitsNaam(naam);
      var q = 0;
      var maten = alle(part, "measure").map(function (m) {
        var maat = leesMaat(m, toestand);
        maat.q = q;
        q += maat.duur;
        return maat;
      });
      var partij = { id: part.attr.id, naam: naam, stem: delen.stem, groep: delen.groep, maten: maten };
      partijen.push.apply(partijen, splitsStemmen(partij, nummer));
    });
    if (!partijen.length) throw new Error("In dit bestand staat geen muziek.");
    nummerDubbele(partijen);
    /* Tempo, woorden en sprongtekens staan alleen bij de eerste partij: geef ze door. */
    partijen.slice(1).forEach(function (p) {
      p.maten.forEach(function (m, i) {
        var eerste = partijen[0].maten[i];
        if (!eerste) return;
        if (!m.tempos.length) m.tempos = eerste.tempos;
        if (!m.woorden.length) m.woorden = eerste.woorden;
        ["segno", "coda", "fine", "naarCoda", "ds", "dc", "slotStart", "slotEind",
          "herhaalBegin", "herhaalEind"].forEach(function (k) {
          m[k] = m[k] || eerste[k];
        });
      });
    });
    partijen.forEach(function (p) {
      p.maten.forEach(function (m) { m.noten = voegSamen(m.noten); });
    });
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

  /*
   * De weg door het stuk: welke geschreven maten klinken er na elkaar, met bij
   * elke sprong de reden. Herhalingstekens, 1e/2e slot, D.S./D.C., Fine, coda.
   * Na een D.S. of D.C. wordt niet meer herhaald.
   */
  function route(maten) {
    var uit = [];
    var begin = 0;
    var ronde = 1;
    var gedaan = {};
    var gesprongen = false;
    var reden = "";
    var i = 0;
    var segno = 0;
    var coda = -1;
    maten.forEach(function (m, k) {
      if (m.segno) segno = k;
      if (m.coda) coda = k;
    });
    while (i < maten.length && uit.length < 5000) {
      var m = maten[i];
      if (m.herhaalBegin && i !== begin) {
        begin = i;
        ronde = 1;
      }
      if (m.slotStart) {
        var j = i;
        var metFine = false;
        for (;; j++) {
          metFine = metFine || maten[j].fine;
          if (maten[j].slotEind || j === maten.length - 1) break;
        }
        var nummers = m.slotStart.split(/[^0-9]+/).map(Number);
        var speel = gesprongen ? metFine || !maten[j].herhaalEind : nummers.indexOf(ronde) >= 0;
        if (!speel) {
          i = j + 1;
          continue;
        }
        if (nummers[0] > 1) reden = nummers[0] + "e slot";
      }
      uit.push({ maat: i, reden: reden });
      reden = "";
      if (gesprongen && m.fine) break;
      if (gesprongen && m.naarCoda && coda > i) {
        i = coda;
        reden = "coda";
        continue;
      }
      if (m.herhaalEind && !gesprongen) {
        gedaan[i] = (gedaan[i] || 0) + 1;
        if (gedaan[i] < m.herhaalEind) {
          ronde = gedaan[i] + 1;
          i = begin;
          reden = "herhaling";
          continue;
        }
        gedaan[i] = 0;
        if (!maten[i + 1] || !maten[i + 1].slotStart) {
          begin = i + 1;
          ronde = 1;
        }
      }
      if (!gesprongen && (m.ds || m.dc)) {
        gesprongen = true;
        reden = m.dc ? "D.C." : "D.S.";
        i = m.dc ? 0 : segno;
        continue;
      }
      i++;
    }
    return uit;
  }

  function volgorde(maten) {
    return route(maten).map(function (r) { return r.maat; });
  }

  /*
   * Transliteratie: per omschrijving een tabel "tekst van een maat" ->
   * omgeschreven lettergrepen. Zo past hij ook op de partituurvorm van het stuk.
   */
  function lettergrepen(maat) {
    return maat.noten.filter(function (n) { return n.tekst && !n.akkoord; })
      .map(function (n) { return n.tekst; });
  }

  /* bestand: het stuk komt uit een .translit.mxl; dan is elke partijgroep na de
   * eerste een omschrijving, hoe VSA-tooling haar ook noemt ("nl, cyrl", "ksl"). */
  function translitKaart(stuk, bestand) {
    var uit = {};
    var eerste = stuk.partijen.length ? stuk.partijen[0].groep : "";
    stuk.partijen.forEach(function (p) {
      if (bestand ? p.groep === eerste : !/,\s*(cyrl|latn)\b/i.test(p.groep)) return;
      var taal = bestand ? eerste : p.groep.split(",")[0];
      /* de richting volgt per maat uit de tekst: Cyrillisch gaat naar Latijns en andersom */
      var bron = stuk.partijen.filter(function (q) {
        return q.groep === taal && q.stem === p.stem;
      })[0];
      if (!bron) return;
      bron.maten.forEach(function (m, i) {
        var was = lettergrepen(m);
        var wordt = p.maten[i] ? lettergrepen(p.maten[i]) : [];
        if (!was.length || was.join("|") === wordt.join("|") || was.length !== wordt.length) return;
        var schrift = /[\u0400-\u04FF]/.test(was.join("")) ? "latn" : "cyrl";
        (uit[schrift] = uit[schrift] || {})[was.join("|")] = wordt;
      });
    });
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
    var segmenten = route(leidend.maten).map(function (stap) {
      var i = stap.maat;
      var seg = { maat: i, t: t, duur: seconden(i, leidend.maten[i].duur), reden: stap.reden };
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
        if (!seg) return { maat: 0, q: 0, binnen: 0, stap: 0 };
        var maat = leidend.maten[seg.maat];
        var binnen = Math.max(0, Math.min(tijd - seg.t, seg.duur));
        var laag = 0;
        var hoog = maat.duur;
        for (var k = 0; k < 30; k++) {
          var mid = (laag + hoog) / 2;
          if (seconden(seg.maat, mid) < binnen) laag = mid;
          else hoog = mid;
        }
        return { maat: seg.maat, q: maat.q + hoog, binnen: hoog, stap: segmentOp(segmenten, tijd) };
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
    route: route,
    volgorde: volgorde,
    translitKaart: translitKaart,
    vsaBij: vsaBij,
    lettergrepen: lettergrepen,
    samen: samen,
    speelplan: speelplan,
    maatStap: maatStap,
    midi: midi,
  };
  globaal.__oefenKern = kern;
  if (typeof module !== "undefined" && module.exports) module.exports = kern;
})(typeof window !== "undefined" ? window : globalThis);
