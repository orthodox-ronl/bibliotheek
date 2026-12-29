// Tests voor static/oefenspeler/notenbalk-svg.js: welke plaatjes de speler probeert.
// Draaien: node --test tests/oefenspeler-notenbalk-svg.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

globalThis.window = globalThis;
const require = createRequire(import.meta.url);
require("../static/oefenspeler/notenbalk-svg.js");
const { kandidaten } = globalThis.__oefenBalkSvg;

test("zonder translit: gewoon plaatje, met oefen eerst de variant per lettergreep", () => {
  assert.deepEqual(kandidaten({ basis: "s/x.eigen-", oefen: false, vsa: false }), ["s/x.eigen-notes.svg"]);
  assert.deepEqual(kandidaten({ basis: "s/x.eigen-", oefen: true, vsa: true }), [
    "s/x.eigen-vsa-notes.oefen.svg",
    "s/x.eigen-vsa-notes.svg",
  ]);
});

test("translit: valt terug op een enkel schrift en dan op het gewone plaatje", () => {
  const l = kandidaten({ basis: "b.eigen-", oefen: false, vsa: false, translit: "beide" });
  assert.deepEqual(l, [
    "b.eigen-notes.translit-beide.svg",
    "b.eigen-notes.translit-latn.svg",
    "b.eigen-notes.translit-cyrl.svg",
    "b.eigen-notes.svg",
  ]);
});
