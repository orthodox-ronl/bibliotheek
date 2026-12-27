// Contract AP1 (VSA-tooling docs/formats/afspeelpartituur.md): bogen, bindingen, balken en
// stokken hebben de kleur van hun stem. Draaien: node --test tests/oefenspeler-afspeelpartituur.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";

globalThis.window = globalThis;
const require = createRequire(import.meta.url);
require("../static/oefenspeler/notenbalk-svg.js");
const { kleurStemdelen, STEMDELEN } = globalThis.__oefenBalkSvg;
const css = readFileSync(new URL("../static/oefenspeler/speler.css", import.meta.url), "utf8");

function nep(stem) {
  const klassen = new Set();
  return { klassen, getAttribute: () => stem, classList: { add: (k) => klassen.add(k) } };
}

test("AP1: de eigen stem krijgt ob-mijn, de andere stemmen ob-ander", () => {
  const delen = [nep("S"), nep("A"), nep("B")];
  kleurStemdelen(delen, "S");
  assert.deepEqual([...delen[0].klassen], ["ob-mijn"]);
  assert.deepEqual([...delen[1].klassen], ["ob-ander"]);
  assert.deepEqual([...delen[2].klassen], ["ob-ander"]);
});

test("AP1: de speler pakt alle stemonderdelen (boog, binding, balk, stok)", () => {
  for (const kiezer of ["path.melisma-slur", "path.tie", "line.beam", "line.stem"])
    assert.ok(STEMDELEN.includes(kiezer), kiezer);
});

test("AP1: speler.css heeft voor elk onderdeel een regel voor mijn en voor andere stemmen", () => {
  const regels = [
    [".obs .ob-mijn.melisma-slur", "0b5bd3"],
    [".obs .ob-ander.melisma-slur", "9a9a9a"],
    [".obs .ob-mijn.tie", "0b5bd3"],
    [".obs .ob-ander.tie", "9a9a9a"],
    [".obs line.beam.ob-mijn", "0b5bd3"],
    [".obs line.beam.ob-ander", "9a9a9a"],
    [".obs line.stem.ob-mijn", "0b5bd3"],
  ];
  for (const [kiezer, kleur] of regels) {
    const rij = css.split("\n").find((r) => r.includes(kiezer));
    assert.ok(rij && rij.toLowerCase().includes(kleur), `regel voor ${kiezer} ontbreekt of heeft de verkeerde kleur`);
  }
});
