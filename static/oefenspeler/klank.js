/*
 * Oefenspeler, geluid (Web Audio). Dezelfde instrumenten als bij Inzet: de
 * opnamen komen uit static/inzet-klanken (keuze via static/js/inzet-kern.js),
 * orgel, fluit en stemfluit maakt de browser zelf (zelfde boventonen als in
 * static/js/inzet.js). Daarnaast enkele eenvoudige klanken.
 */
(function () {
  "use strict";

  var GOLVEN = { sine: 0.42, triangle: 0.36, square: 0.13, sawtooth: 0.15 };
  var BOVENTONEN = {
    orgel: { volume: 0.4, sterkte: [0, 1, 0.5, 0.3, 0.15, 0.08] },
    fluit: { volume: 0.48, sterkte: [0, 1, 0.12, 0.05] },
    stemfluit: { volume: 0.32, sterkte: [0, 1, 0.8, 0.75, 0.6, 0.5, 0.4, 0.3, 0.22, 0.16, 0.1] },
  };

  function maak(context, laadOpname) {
    var buffers = {};
    var klinkt = [];
    var hoofd = context.createGain();
    var pers = context.createDynamicsCompressor(); /* acht stemmen: niet vervormen */
    hoofd.connect(pers);
    pers.connect(context.destination);

    var eigen = context.createGain();
    var anderen = context.createGain();
    var pan = context.createStereoPanner ? context.createStereoPanner() : context.createGain();
    eigen.connect(pan);
    pan.connect(hoofd);
    anderen.connect(hoofd);

    var golven = {};
    /* Per andere stem een eigen knop, zodat je er een of meer kunt uitzetten. */
    var perStem = {};
    var uitStemmen = {};

    function stemKnop(stem) {
      if (stem === undefined) return anderen;
      if (!perStem[stem]) {
        perStem[stem] = context.createGain();
        perStem[stem].gain.value = uitStemmen[stem] ? 0 : 1;
        perStem[stem].connect(anderen);
      }
      return perStem[stem];
    }

    function opname(klank, midi) {
      return window.__inzetKern.opname(klank, midi); /* null: geen opname */
    }

    function haal(klank, midi) {
      var o = opname(klank, midi);
      if (!o) return Promise.resolve();
      if (!buffers[o.bestand]) {
        buffers[o.bestand] = laadOpname(o.bestand)
          .then(function (data) {
            return new Promise(function (ok, fout) {
              context.decodeAudioData(data, ok, fout);
            });
          })
          .then(function (b) {
            buffers[o.bestand].klaar = b;
            return b;
          });
        buffers[o.bestand].catch(function () {
          delete buffers[o.bestand];
        });
      }
      return buffers[o.bestand];
    }

    function speel(midi, begin, duur, klank, isEigen, nadruk, stem) {
      var bron;
      var sterkte;
      var o = opname(klank, midi);
      var boven = BOVENTONEN[klank];
      if (o) {
        var b = buffers[o.bestand] && buffers[o.bestand].klaar;
        if (!b) return;
        bron = context.createBufferSource();
        bron.buffer = b;
        bron.playbackRate.value = o.snelheid;
        sterkte = 0.45 / o.piek;
      } else {
        bron = context.createOscillator();
        if (boven) {
          golven[klank] = golven[klank] || context.createPeriodicWave(
            new Float32Array(boven.sterkte.length), new Float32Array(boven.sterkte));
          bron.setPeriodicWave(golven[klank]);
        } else bron.type = klank;
        bron.frequency.value = 440 * Math.pow(2, (midi - 69) / 12);
        sterkte = boven ? boven.volume : GOLVEN[klank];
      }
      sterkte *= nadruk || 1;
      var g = context.createGain();
      var slot = begin + Math.max(duur - 0.03, 0.05); /* los van de volgende noot */
      g.gain.setValueAtTime(0, begin);
      g.gain.linearRampToValueAtTime(sterkte, begin + (o ? 0.003 : 0.02));
      g.gain.setValueAtTime(sterkte, Math.max(begin + 0.025, slot - 0.04));
      g.gain.linearRampToValueAtTime(0, slot + 0.03);
      bron.connect(g);
      g.connect(isEigen ? eigen : stemKnop(stem));
      bron.start(begin);
      bron.stop(slot + 0.05);
      klinkt.push(bron);
      bron.onended = function () {
        var i = klinkt.indexOf(bron);
        if (i >= 0) klinkt.splice(i, 1);
        g.disconnect();
      };
    }

    return {
      /* tonen: [[instrument, midi]] */
      laad: function (tonen) {
        return Promise.all(tonen.map(function (t) { return haal(t[0], t[1]); }));
      },
      speel: speel,
      stil: function () {
        klinkt.slice().forEach(function (b) {
          try { b.stop(); } catch (e) { /* al gestopt */ }
        });
        klinkt = [];
      },
      /* s: instellingen 0..100 (stereo -100..100); eigenAan: niet gedempt;
         uit: {stemnummer: true} voor de andere stemmen die niet klinken */
      meng: function (s, eigenAan, uit) {
        var n = context.currentTime;
        function zet(p, v) { p.setTargetAtTime(v, n, 0.02); }
        zet(hoofd.gain, s.volume / 100);
        zet(eigen.gain, eigenAan ? s.eigen / 100 : 0);
        zet(anderen.gain, s.anderen / 100);
        uitStemmen = uit || {};
        Object.keys(perStem).forEach(function (i) { zet(perStem[i].gain, uitStemmen[i] ? 0 : 1); });
        if (pan.pan) zet(pan.pan, s.stereo / 100);
      },
    };
  }

  window.__oefenKlank = { maak: maak };
})();
