/*
 * Oefenspeler, geluid (Web Audio). De piano is dezelfde opname als bij Inzet
 * (static/inzet-klanken, keuze van de opname via static/js/inzet-kern.js); de
 * andere klanken maakt de browser zelf.
 */
(function () {
  "use strict";

  var GOLVEN = { sine: 0.42, triangle: 0.36, square: 0.13, sawtooth: 0.15 };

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

    function opname(midi) {
      return window.__inzetKern.opname("piano", midi);
    }

    function haal(midi) {
      var o = opname(midi);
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

    function speel(midi, begin, duur, klank, isEigen) {
      var bron;
      var sterkte;
      var piano = klank === "piano";
      if (piano) {
        var o = opname(midi);
        var b = buffers[o.bestand] && buffers[o.bestand].klaar;
        if (!b) return;
        bron = context.createBufferSource();
        bron.buffer = b;
        bron.playbackRate.value = o.snelheid;
        sterkte = 0.45 / o.piek;
      } else {
        bron = context.createOscillator();
        bron.type = klank;
        bron.frequency.value = 440 * Math.pow(2, (midi - 69) / 12);
        sterkte = GOLVEN[klank];
      }
      var g = context.createGain();
      var slot = begin + Math.max(duur - 0.03, 0.05); /* los van de volgende noot */
      g.gain.setValueAtTime(0, begin);
      g.gain.linearRampToValueAtTime(sterkte, begin + (piano ? 0.003 : 0.02));
      g.gain.setValueAtTime(sterkte, Math.max(begin + 0.025, slot - 0.04));
      g.gain.linearRampToValueAtTime(0, slot + 0.03);
      bron.connect(g);
      g.connect(isEigen ? eigen : anderen);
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
      laad: function (midis) {
        return Promise.all(midis.map(haal));
      },
      speel: speel,
      stil: function () {
        klinkt.slice().forEach(function (b) {
          try { b.stop(); } catch (e) { /* al gestopt */ }
        });
        klinkt = [];
      },
      /* s: instellingen 0..100 (stereo -100..100); aan: niet gedempt */
      meng: function (s, eigenAan, anderenAan) {
        var n = context.currentTime;
        function zet(p, v) { p.setTargetAtTime(v, n, 0.02); }
        zet(hoofd.gain, s.volume / 100);
        zet(eigen.gain, eigenAan ? s.eigen / 100 : 0);
        zet(anderen.gain, anderenAan ? s.anderen / 100 : 0);
        if (pan.pan) zet(pan.pan, s.stereo / 100);
      },
    };
  }

  window.__oefenKlank = { maak: maak };
})();
