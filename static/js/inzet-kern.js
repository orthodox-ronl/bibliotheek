/**
 * Inzet: beginnoten van S, A, T en B uit een from-ir MusicXML, als frequenties,
 * de inzetregel, en de keuzes van de koorleider (algemeen of per stuk).
 * Zonder DOM, zodat Node de functies kan testen (tests/inzet-kern.test.mjs).
 * Opbouw van from-ir: deel 1 = S (voice 1) en A (voice 2), deel 2 = T en B.
 * Opbouw van een partituur-export (.mscz.mxl): vier delen S, A, T, B.
 * Contract: docs/specs/schermpartituur.md §2.4.
 */
(function (root) {
  var STEMMEN = ["S", "A", "T", "B"];
  var HALVE_TONEN = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  var TOON_SECONDEN = 0.5; /* standaard */
  var LENGTES = [0.3, 0.5, 0.8, 1.2, 2];
  /*
   * Opgenomen instrumenten (static/inzet-klanken/<map>/<midi>.mp3). Per
   * opname: [afwijking in cent, piek], gemeten aan het bestand; daarmee klinkt
   * elke toon op A4 = 440 Hz en even sterk.
   */
  var OPNAMEN = {
    piano: {
      map: "salamander-grand-piano",
      noten: {
        21: [-24, 0.44], 30: [-11, 0.35], 39: [-11, 0.44], 48: [-4, 0.49], 57: [1, 0.73],
        66: [-3, 0.52], 75: [3, 0.53], 84: [9, 0.85], 93: [11, 0.85], 102: [24, 0.84],
      },
    },
    fmpiano: {
      map: "vcsl-fm-piano",
      noten: {
        24: [-2, 0.41], 36: [-2, 0.36], 40: [-1, 0.35], 48: [-1, 0.33], 52: [-1, 0.34],
        60: [-1, 0.33], 64: [-1, 0.35], 72: [-1, 0.36], 84: [-1, 0.41],
      },
    },
    klavecimbel: {
      map: "vcsl-harpsichord",
      noten: {
        42: [-8, 0.42], 49: [-1, 0.4], 56: [-5, 0.5], 64: [-6, 0.49], 73: [-4, 0.75],
        80: [-2, 0.7], 88: [-3, 0.63], 96: [-5, 0.66],
      },
    },
    vibrafoon: {
      map: "vcsl-vibraphone",
      noten: {
        53: [0, 0.6], 60: [0, 0.29], 67: [0, 0.23], 74: [0, 0.28], 81: [0, 0.24],
        88: [0, 0.3],
      },
    },
  };
  /* de eerste is standaard */
  /* Octaafkeuze: zoals in het zangstuk, tenor en bas, of alleen de bas hoger. */
  var OCTAVEN = ["geen", "tb", "b"];
  var KLANKEN = ["orgel", "fluit", "stemfluit", "piano", "fmpiano", "klavecimbel", "vibrafoon"];
  /* [factor op de sterkte, naam]; de derde is standaard. */
  var VOLUMES = [
    [0.2, "Zeer zacht"],
    [0.5, "Zacht"],
    [1, "Normaal"],
    [1.5, "Hard"],
    [2, "Zeer hard"],
  ];
  var VOLUME_STANDAARD = 3;
  var PAUZE_SECONDEN = 0.1;
  var MAX_HALVE_TONEN = 12;
  var NOOTNAMEN = ["C", "Des", "D", "Es", "E", "F", "Fis", "G", "As", "A", "Bes", "B"];
  /* Zoals vsa.beginnoten (VSA-tooling from-ir.md §Beginnoten). */
  var LETTERS = "CDEFGAB";
  var STAMTONEN = [0, 2, 4, 5, 7, 9, 11];
  var GRADEN = ["do", "re", "mi", "fa", "so", "la", "ti"];

  function tagText(xml, tag) {
    var m = xml.match(new RegExp("<" + tag + ">\\s*([^<]*?)\\s*</" + tag + ">"));
    return m ? m[1] : "";
  }

  /** Eerste klinkende noot van een stem: {midi, step, alter, octave}, of null. */
  function eersteNoot(part, voice) {
    var notes = part.match(/<note[\s>][\s\S]*?<\/note>/g) || [];
    for (var i = 0; i < notes.length; i++) {
      var note = notes[i];
      if ((tagText(note, "voice") || "1") !== voice) continue;
      if (note.indexOf("<pitch>") < 0) continue; /* rust */
      var step = tagText(note, "step");
      var octave = parseInt(tagText(note, "octave"), 10);
      var alter = parseInt(tagText(note, "alter") || "0", 10);
      if (!(step in HALVE_TONEN) || isNaN(octave)) return null;
      return {
        midi: 12 * (octave + 1) + HALVE_TONEN[step] + alter,
        step: step,
        alter: alter,
        octave: octave,
      };
    }
    return null;
  }

  /* [[deel, voice, stem]] bij gesplitste stemmen (veld vsa-stemmen), op de
     volgorde S, A, T, B met B2 direct na B; anders null. */
  function gesplitsteStemmen(xml, parts) {
    var m = String(xml || "").match(/<miscellaneous-field name="vsa-stemmen">([^<]*)</);
    if (!m) return null;
    var ids = parts.map(function (part) {
      var id = part.match(/^<part\s+id=["']([^"']*)/);
      return id && id[1];
    });
    var uit = [];
    m[1].trim().split(";").forEach(function (deel) {
      var d = deel.split(":");
      var nr = ids.indexOf(d[0]);
      if (nr < 0 || !d[1]) return;
      d[1].split(",").forEach(function (paar) {
        var p = paar.split("=");
        uit.push([nr, p[0], p[1]]);
      });
    });
    return uit.sort(function (a, b) {
      return STEMMEN.indexOf(a[2].charAt(0)) - STEMMEN.indexOf(b[2].charAt(0));
    });
  }

  /** [{stem, midi, step, alter, octave}] voor S, A, T, B (en bv. B2); null bij andere opbouw. */
  function beginnoten(xml) {
    var parts = String(xml || "").match(/<part\s+id=[\s\S]*?<\/part>/g) || [];
    var plek = gesplitsteStemmen(xml, parts);
    if (plek) {
      /* de namen komen uit het bestand */
    } else if (parts.length === 2) plek = [[0, "1"], [0, "2"], [1, "1"], [1, "2"]];
    else if (parts.length === 4) plek = [[0, "1"], [1, "1"], [2, "1"], [3, "1"]];
    else return null;
    var noten = plek.map(function (p) {
      return eersteNoot(parts[p[0]], p[1]);
    });
    if (noten.indexOf(null) >= 0) return null;
    return noten.map(function (noot, i) {
      noot.stem = plek[i][2] || STEMMEN[i];
      return noot;
    });
  }

  /** Gelijkzwevende stemming, A4 (MIDI 69) = 440 Hz. */
  function frequentie(midi) {
    return 440 * Math.pow(2, (midi - 69) / 12);
  }

  /** Wanneer elke toon klinkt, in seconden vanaf de start. */
  function speelschema(noten, seconden) {
    var duur = seconden || TOON_SECONDEN;
    return noten.map(function (noot, i) {
      return {
        stem: noot.stem,
        midi: noot.midi,
        frequentie: frequentie(noot.midi),
        start: i * (duur + PAUZE_SECONDEN),
        duur: duur,
      };
    });
  }

  function mod(a, b) {
    return ((a % b) + b) % b;
  }

  function nootnaam(midi) {
    return NOOTNAMEN[mod(midi, 12)];
  }

  /** Nederlandse notennaam bij stam en voorteken: Fis, Es, As, Bes. */
  function notennaam(step, alter) {
    if (alter >= 0) return step + new Array(alter + 1).join("is");
    var eerste = step + (step === "A" || step === "E" ? "s" : "es");
    return eerste + new Array(-alter).join(step === "A" ? "as" : "es");
  }

  /* Voor in de inzetregel: Bes -> Bb, Fis -> F#, Es -> Eb. */
  function metTekens(naam) {
    var stam = naam.charAt(0);
    var rest = naam.slice(1);
    var kruisen = (rest.match(/is/g) || []).length;
    if (rest.indexOf("is") === 0) return stam + new Array(kruisen + 1).join("#");
    return stam + new Array((rest.match(/s/g) || []).length + 1).join("b");
  }

  function laddergraad(noot, dootje) {
    var trap = mod(LETTERS.indexOf(noot.step) - LETTERS.indexOf(dootje.step), 7);
    var verschil =
      mod(
        HALVE_TONEN[noot.step] + noot.alter - HALVE_TONEN[dootje.step] - dootje.alter -
          STAMTONEN[trap] + 6,
        12
      ) - 6;
    var voor = new Array(Math.abs(verschil) + 1).join(verschil > 0 ? "#" : "b");
    return voor + GRADEN[trap];
  }

  /*
   * Do uit de voortekens (majeur), in het octaaf vanaf de centrale C; null
   * zonder voortekens.
   */
  function doUitKruizen(xml) {
    var kruizen = parseInt(tagText(String(xml || ""), "fifths"), 10);
    if (isNaN(kruizen) || Math.abs(kruizen) > 7) return null;
    var plek = 1 + kruizen; /* in de kwintenrij F C G D A E B */
    return {
      step: "FCGDAEB".charAt(mod(plek, 7)),
      alter: Math.floor(plek / 7),
      octave: 4,
    };
  }

  /* Hoeveel octaven boven (+) of onder (-) het do-octaaf een noot staat. */
  function octaafTeken(noot, dootje, extra) {
    var trap = function (n) {
      return n.octave * 7 + LETTERS.indexOf(n.step);
    };
    var k = Math.floor((trap(noot) - trap(dootje)) / 7) + extra;
    return new Array(Math.abs(k) + 1).join(k > 0 ? "+" : "-");
  }

  /*
   * Bijv. "F Dur:  A,F,C-,F-  (mi,do,so-,do-)": toonsoort (Dur, of moll met
   * kleine letter), notennamen zoals ze klinken, tussen haakjes de
   * laddergraden. Zelfde vorm als de regel op de blad-PDF.
   * uit = {noten, dootje, mode}.
   */
  function inzetRegel(uit, keuze) {
    var n = keuze.verschuiving;
    var d = uit.dootje;
    var nieuw = d;
    if (d && n) {
      var naam = NOOTNAMEN[mod(HALVE_TONEN[d.step] + d.alter + n, 12)];
      var stam = naam.charAt(0);
      nieuw = { step: stam, alter: naam === stam ? 0 : /is$/.test(naam) ? 1 : -1 };
    }
    var namen = [];
    var graden = [];
    uit.noten.forEach(function (noot) {
      var tb = octaafHoger(keuze, noot.stem) ? 1 : 0;
      if (!d) {
        namen.push(metTekens(nootnaam(noot.midi + n + 12 * tb)));
        return;
      }
      var trap = mod(LETTERS.indexOf(noot.step) - LETTERS.indexOf(d.step), 7);
      var stam = LETTERS.charAt(mod(LETTERS.indexOf(nieuw.step) + trap, 7));
      var alter = mod(noot.midi + n - HALVE_TONEN[stam] + 6, 12) - 6;
      var teken = octaafTeken(noot, d, tb);
      namen.push(metTekens(notennaam(stam, alter)) + teken);
      graden.push(laddergraad(noot, d) + teken);
    });
    var delen = [];
    if (d && uit.mode) {
      var toon = metTekens(notennaam(nieuw.step, nieuw.alter));
      delen.push((uit.mode === "mineur" ? toon.toLowerCase() + " moll" : toon + " Dur") + ":");
    }
    delen.push(namen.join(","));
    if (graden.length) delen.push("(" + graden.join(",") + ")");
    return delen.join("  ");
  }

  /*
   * De regel met de octaven zoals genoteerd, op de gekozen toonhoogte: voor op
   * het scherm en in de gedownloade PDF.
   */
  function bladRegel(uit, keuze) {
    return inzetRegel(uit, { verschuiving: keuze.verschuiving, octaaf: "geen" });
  }

  /* Nieuwe regel voor de gedownloade PDF; null = niets te wijzigen. */
  function downloadRegel(uit, keuze) {
    return keuze.verschuiving ? bladRegel(uit, keuze) : null;
  }

  function grens(n) {
    n = Math.round(Number(n) || 0);
    return Math.max(-MAX_HALVE_TONEN, Math.min(MAX_HALVE_TONEN, n));
  }

  /*
   * De octaafkeuze van een instelling: "geen" (zoals genoteerd), "tb" (tenor
   * en bas een octaaf hoger) of "b" (alleen de bas). Een oude keuze met
   * alleen tbHoger (waar/onwaar) telt als "tb" of "geen".
   */
  function octaafModus(keuze) {
    if (typeof keuze === "boolean") return keuze ? "tb" : "geen";
    if (typeof keuze === "string") return OCTAVEN.indexOf(keuze) >= 0 ? keuze : "geen";
    if (keuze && OCTAVEN.indexOf(keuze.octaaf) >= 0) return keuze.octaaf;
    return keuze && keuze.tbHoger ? "tb" : "geen";
  }

  /** Moet deze stem (S, A, T of B) een octaaf hoger klinken? */
  function octaafHoger(keuze, stem) {
    var modus = octaafModus(keuze);
    stem = String(stem).charAt(0); /* B2 is ook een bas */
    return (modus === "tb" && (stem === "T" || stem === "B")) || (modus === "b" && stem === "B");
  }

  /** Verschuif alle noten; optioneel tenor en bas (of alleen de bas) een octaaf omhoog. */
  function verschuif(noten, halveTonen, octaafKeuze) {
    return noten.map(function (noot) {
      var octaaf = octaafHoger(octaafKeuze, noot.stem) ? 12 : 0;
      return { stem: noot.stem, midi: noot.midi + halveTonen + octaaf };
    });
  }

  function grootte(n) {
    var a = Math.abs(n);
    return (Math.floor(a / 2) || "") + (a % 2 ? "\u00bd" : "");
  }

  /** Voor in het paneel: "1\u00bd toon lager". */
  function verschuivingTekst(n) {
    if (!n) return "zoals genoteerd";
    var a = Math.abs(n);
    var hoeveel =
      a === 1 ? "een halve toon" : grootte(n) + (a % 2 === 0 && a > 2 ? " tonen" : " toon");
    return hoeveel + (n > 0 ? " hoger" : " lager");
  }

  /** Voor op de knop, in hele tonen: "+\u00bd", "\u22121". */
  function kortTeken(n) {
    if (!n) return "0";
    return (n > 0 ? "+" : "\u2212") + grootte(n);
  }

  /* Wat per regime (algemeen of alleen dit stuk) te kiezen is. */
  function keuzes(ruw, basis) {
    var uit = {
      verschuiving: 0,
      octaaf: "tb",
      klank: KLANKEN[0],
      lengte: TOON_SECONDEN,
      volume: VOLUME_STANDAARD,
    };
    Object.keys(uit).forEach(function (veld) {
      if (basis) uit[veld] = basis[veld];
    });
    if (!ruw || typeof ruw !== "object") return uit;
    if (ruw.verschuiving !== undefined) uit.verschuiving = grens(ruw.verschuiving);
    if (OCTAVEN.indexOf(ruw.octaaf) >= 0) uit.octaaf = ruw.octaaf;
    else if (typeof ruw.tbHoger === "boolean") uit.octaaf = ruw.tbHoger ? "tb" : "geen";
    if (KLANKEN.indexOf(ruw.klank) >= 0) uit.klank = ruw.klank;
    if (LENGTES.indexOf(Number(ruw.lengte)) >= 0) uit.lengte = Number(ruw.lengte);
    if (VOLUMES[Number(ruw.volume) - 1]) uit.volume = Number(ruw.volume);
    return uit;
  }

  /*
   * Instellingen uit opslag opschonen: {versie: 2, algemeen, eigen: {id}}.
   * Zonder versie is het de oude vorm (alleen de hoogte per stuk): hoogte,
   * klank, lengte en volume blijven, de octaafkeuze krijgt de standaard (TB hoger).
   */
  function instellingen(ruw) {
    var uit = { versie: 2, algemeen: keuzes(null), eigen: {} };
    if (!ruw || typeof ruw !== "object") return uit;
    var oud = ruw.versie !== 2;
    uit.algemeen = oud
      ? keuzes({
          verschuiving: ruw.algemeen,
          klank: ruw.klank,
          lengte: ruw.lengte,
          volume: ruw.volume,
        })
      : keuzes(ruw.algemeen);
    Object.keys(ruw.eigen || {}).forEach(function (id) {
      uit.eigen[id] = keuzes(
        oud ? { verschuiving: ruw.eigen[id] } : ruw.eigen[id],
        uit.algemeen
      );
    });
    return uit;
  }

  /* Sterkte van een klank bij de gekozen stand; boven 1 zou vervormen. */
  function sterkte(basis, volume) {
    return Math.min(1, basis * VOLUMES[volume - 1][0]);
  }

  /* Dichtstbijzijnde opname voor een toon, en hoe snel die moet afspelen. */
  function opname(klank, midi) {
    var set = OPNAMEN[klank];
    if (!set) return null;
    var dichtst = Object.keys(set.noten)
      .map(Number)
      .sort(function (a, b) {
        return Math.abs(a - midi) - Math.abs(b - midi) || a - b;
      })[0];
    var gemeten = set.noten[dichtst];
    return {
      bestand: set.map + "/" + dichtst + ".mp3",
      snelheid: Math.pow(2, (midi - dichtst - gemeten[0] / 100) / 12),
      piek: gemeten[1],
    };
  }

  function heeftEigen(stand, id) {
    return Object.prototype.hasOwnProperty.call(stand.eigen, id);
  }

  function geldend(stand, id) {
    return heeftEigen(stand, id) ? stand.eigen[id] : stand.algemeen;
  }

  /** Eigen begint als kopie van algemeen; terug naar algemeen wist de eigen. */
  function zetEigen(stand, id, aan) {
    if (!aan) delete stand.eigen[id];
    else if (!heeftEigen(stand, id)) stand.eigen[id] = keuzes(null, stand.algemeen);
  }

  /** Wijzig een keuze in het regime dat bij dit stuk geldt. */
  function zet(stand, id, veld, waarde) {
    var doel = geldend(stand, id);
    var nieuw = {};
    nieuw[veld] = waarde;
    nieuw = keuzes(nieuw, doel);
    doel[veld] = nieuw[veld];
  }

  /* Een stap omhoog of omlaag: hoogte, volume of toonlengte. */
  function stap(stand, id, veld, delta) {
    var nu = geldend(stand, id)[veld];
    if (veld === "lengte") {
      var i = LENGTES.indexOf(nu) + delta;
      if (i >= 0 && i < LENGTES.length) zet(stand, id, veld, LENGTES[i]);
      return;
    }
    zet(stand, id, veld, nu + delta);
  }

  var api = {
    KLANKEN: KLANKEN,
    LENGTES: LENGTES,
    VOLUMES: VOLUMES,
    sterkte: sterkte,
    OPNAMEN: OPNAMEN,
    opname: opname,
    doUitKruizen: doUitKruizen,
    nootnaam: nootnaam,
    notennaam: notennaam,
    inzetRegel: inzetRegel,
    downloadRegel: downloadRegel,
    bladRegel: bladRegel,
    MAX_HALVE_TONEN: MAX_HALVE_TONEN,
    verschuif: verschuif,
    octaafHoger: octaafHoger,
    OCTAVEN: OCTAVEN,
    verschuivingTekst: verschuivingTekst,
    kortTeken: kortTeken,
    instellingen: instellingen,
    heeftEigen: heeftEigen,
    geldend: geldend,
    zetEigen: zetEigen,
    zet: zet,
    stap: stap,
    beginnoten: beginnoten,
    frequentie: frequentie,
    speelschema: speelschema,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.__inzetKern = api;
})(typeof window !== "undefined" ? window : globalThis);
