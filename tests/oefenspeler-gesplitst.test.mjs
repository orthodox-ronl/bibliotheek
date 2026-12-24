// Gesplitste stemmen (B naast B2) in de oefenspeler en bij de inzettonen.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const require = createRequire(import.meta.url);
const Kern = require("../static/oefenspeler/kern.js");
const Inzet = require("../static/js/inzet-kern.js");
globalThis.window = {};
require("../static/oefenspeler/notenbalk-svg.js");
const Balk = globalThis.window.__oefenBalkSvg;

const noot = (step, octave, voice) =>
  `<note><pitch><step>${step}</step><octave>${octave}</octave></pitch><duration>1</duration><voice>${voice}</voice></note>`;
const deel = (id, noten) =>
  `<part id="${id}"><measure number="1"><attributes><divisions>1</divisions></attributes>${noten.join("<backup><duration>1</duration></backup>")}</measure></part>`;
const xml =
  `<?xml version="1.0"?><score-partwise><identification><miscellaneous>` +
  `<miscellaneous-field name="vsa-stemmen">P1:1=S,2=A;P2:1=T,2=B,3=B2</miscellaneous-field>` +
  `</miscellaneous></identification><part-list><score-part id="P1"><part-name/></score-part>` +
  `<score-part id="P2"><part-name/></score-part></part-list>` +
  deel("P1", [noot("A", 4, 1), noot("F", 4, 2)]) +
  deel("P2", [noot("C", 4, 1), noot("F", 3, 2), noot("F", 2, 3)]) +
  `</score-partwise>`;

test("speler noemt de gesplitste bas Bas 1 en Bas 2 en kent hun stem in het plaatje", () => {
  const p = Kern.leesStuk(xml).partijen;
  assert.deepEqual(p.map((x) => [x.stem, x.letter, x.svg, x.balk]), [
    ["Sopraan", "S", "S", "P1"],
    ["Alt", "A", "A", "P1"],
    ["Tenor", "T", "T", "P2"],
    ["Bas 1", "B1", "B", "P2"],
    ["Bas 2", "B2", "B2", "P2"],
  ]);
});

test("inzettonen van alle stemmen; het octaaf hoger geldt ook voor B2", () => {
  const noten = Inzet.beginnoten(xml);
  assert.deepEqual(noten.map((n) => [n.stem, n.midi]), [
    ["S", 69], ["A", 65], ["T", 60], ["B", 53], ["B2", 41],
  ]);
  assert.deepEqual(Inzet.verschuif(noten, 0, "b").map((n) => n.midi), [69, 65, 60, 65, 53]);
});

test("een gedeelde nootkop hoort ook bij de eigen stem", () => {
  const n = (stem, q, gedeeld) => ({
    stem, q, maat: 1, cx: 10, cy: 20, systeem: null,
    g: { stem, hasAttribute: () => gedeeld },
  });
  const noten = [n("B", 0, false), n("B2", 0, true), n("T", 1, false)];
  assert.deepEqual(Balk.gedeeldeKoppen(noten, "B2").map((g) => g.stem), ["B"]);
  assert.deepEqual(Balk.gedeeldeKoppen(noten, "B"), []);
});
