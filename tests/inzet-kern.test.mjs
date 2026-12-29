import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const Kern = require("../static/js/inzet-kern.js");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

const noot = (voice, step, octave, alter) =>
  `<note><pitch><step>${step}</step>${alter ? `<alter>${alter}</alter>` : ""}` +
  `<octave>${octave}</octave></pitch><voice>${voice}</voice></note>`;
const rust = (voice) => `<note><rest/><voice>${voice}</voice></note>`;
const stuk = (p1, p2) =>
  `<score-partwise><part-list><score-part id="P1"><part-name></part-name></score-part></part-list>` +
  `<part id="P1">${p1}</part><part id="P2">${p2}</part></score-partwise>`;

test("eerste noot per stem in de volgorde S, A, T, B; rust telt niet", () => {
  const xml = stuk(
    rust(1) + noot(1, "A", 4) + noot(1, "G", 4) + noot(2, "F", 4),
    noot(1, "C", 4) + noot(2, "B", 2, -1),
  );
  assert.deepEqual(Kern.beginnoten(xml).map(({ stem, midi }) => ({ stem, midi })), [
    { stem: "S", midi: 69 },
    { stem: "A", midi: 65 },
    { stem: "T", midi: 60 },
    { stem: "B", midi: 46 },
  ]);
});

test("ontbrekende stem of andere opbouw geeft null", () => {
  assert.equal(Kern.beginnoten(stuk(noot(1, "A", 4), noot(1, "C", 4))), null);
  assert.equal(Kern.beginnoten("<score-partwise/>"), null);
});

test("partituur met vier delen: S, A, T en B", () => {
  const deel = (i, step, octave) => `<part id="P${i}">${noot(1, step, octave)}</part>`;
  const xml = `<score-partwise>${deel(1, "A", 4)}${deel(2, "F", 4)}${deel(3, "C", 4)}${deel(4, "F", 3)}</score-partwise>`;
  assert.deepEqual(
    Kern.beginnoten(xml).map((n) => n.midi),
    [69, 65, 60, 53],
  );
});

test("toonhoogte en tijden", () => {
  assert.equal(Kern.frequentie(69), 440);
  assert.equal(Kern.frequentie(57), 220);
  const schema = Kern.speelschema(
    ["S", "A", "T", "B"].map((stem) => ({ stem, midi: 69 })),
  );
  assert.deepEqual(
    schema.map((t) => [t.stem, Number(t.start.toFixed(1)), t.duur]),
    [["S", 0, 0.5], ["A", 0.6, 0.5], ["T", 1.2, 0.5], ["B", 1.8, 0.5]],
  );
});

test("elke from-ir in de catalogus levert vier beginnoten", () => {
  const dir = path.join(root, "content-source", "catalogus");
  const files = readdirSync(dir, { recursive: true }).filter((f) =>
    f.endsWith(".mvsa.from-ir.musicxml"),
  );
  const fout = files.filter(
    (f) => !Kern.beginnoten(readFileSync(path.join(dir, f), "utf8")),
  );
  assert.deepEqual(fout, []);
});

test("verschuiven en tenor/bas een octaaf hoger", () => {
  const noten = [
    { stem: "S", midi: 69 }, { stem: "A", midi: 65 },
    { stem: "T", midi: 60 }, { stem: "B", midi: 53 },
  ];
  assert.deepEqual(Kern.verschuif(noten, -2, false).map((n) => n.midi), [67, 63, 58, 51]);
  assert.deepEqual(Kern.verschuif(noten, -2, true).map((n) => n.midi), [67, 63, 70, 63]);
  assert.deepEqual(Kern.verschuif([{ stem: "", midi: 65 }], 1, true).map((n) => n.midi), [66]);
});

test("teksten, notennamen en do", () => {
  assert.deepEqual(
    [0, 1, -2, 3, -4, 5].map(Kern.verschuivingTekst),
    ["zoals genoteerd", "een halve toon hoger", "1 toon lager", "1½ toon hoger",
      "2 tonen lager", "2½ toon hoger"],
  );
  assert.deepEqual([0, 1, -2, 3].map(Kern.kortTeken), ["0", "+½", "−1", "+1½"]);
  assert.equal(Kern.nootnaam(63), "Es");
  const doBij = (k) => {
    const d = Kern.doUitKruizen(`<key><fifths>${k}</fifths></key>`);
    return Kern.notennaam(d.step, d.alter);
  };
  assert.deepEqual([-7, -3, -1, 0, 1, 6].map(doBij), ["Ces", "Es", "F", "C", "G", "Fis"]);
  assert.equal(Kern.doUitKruizen("<key/>"), null);
});

test("inzetregel: toonsoort, namen, laddergraden en octaaftekens", () => {
  const n = (stem, step, octave, alter = 0) =>
    ({ stem, step, octave, alter, midi: 12 * (octave + 1) + "C D EF G A B".indexOf(step) + alter });
  const uit = {
    noten: [n("S", "A", 4), n("A", "F", 4), n("T", "C", 4), n("B", "F", 3)],
    dootje: Kern.doUitKruizen("<key><fifths>-1</fifths></key>"),
    mode: "majeur",
  };
  const regel = (verschuiving, hoger) =>
    Kern.inzetRegel(uit, { verschuiving, octaaf: hoger ? "tb" : "geen" });
  assert.equal(regel(0, false), "F Dur:  A,F,C-,F-  (mi,do,so-,do-)");
  assert.equal(regel(0, true), "F Dur:  A,F,C,F  (mi,do,so,do)");
  /* hoger of lager verandert de namen, niet de graden en tekens */
  assert.equal(regel(2, true), "G Dur:  B,G,D,G  (mi,do,so,do)");
  assert.equal(regel(-1, false), "E Dur:  G#,E,B-,E-  (mi,do,so-,do-)");
  assert.equal(regel(5, true), "Bb Dur:  D,Bb,F,Bb  (mi,do,so,do)");
  const hoog = { noten: [n("", "B", 5, -1)], dootje: { step: "F", alter: 0, octave: 4 }, mode: null };
  assert.equal(Kern.inzetRegel(hoog, { verschuiving: 0, octaaf: "tb" }), "Bb+  (fa+)");
  const kaal = { noten: [{ stem: "", midi: 69 }], dootje: null, mode: null };
  assert.equal(Kern.inzetRegel(kaal, { verschuiving: 1, octaaf: "geen" }), "Bb");
  const kruis = { noten: [n("", "F", 4, 1)], dootje: { step: "C", alter: 0, octave: 4 }, mode: "majeur" };
  assert.equal(Kern.inzetRegel(kruis, { verschuiving: 0, octaaf: "geen" }), "C Dur:  F#  (#fa)");
});

const STANDAARD = { verschuiving: 0, octaaf: "tb", klank: "orgel", lengte: 0.5, volume: 3 };

test("algemeen en eigen: elke keuze apart", () => {
  const stand = Kern.instellingen(null);
  Kern.stap(stand, "a", "verschuiving", -1);
  Kern.stap(stand, "a", "verschuiving", -1);
  assert.equal(Kern.geldend(stand, "b").verschuiving, -2);
  Kern.zetEigen(stand, "a", true); // kopie van algemeen
  assert.deepEqual(Kern.geldend(stand, "a"), { ...STANDAARD, verschuiving: -2 });
  Kern.stap(stand, "a", "volume", 1);
  Kern.stap(stand, "a", "lengte", 1);
  Kern.zet(stand, "a", "octaaf", "geen");
  Kern.zet(stand, "a", "klank", "piano");
  assert.deepEqual(Kern.geldend(stand, "a"),
    { verschuiving: -2, octaaf: "geen", klank: "piano", lengte: 0.8, volume: 4 });
  assert.deepEqual(Kern.geldend(stand, "b"), { ...STANDAARD, verschuiving: -2 });
  Kern.zet(stand, "b", "klank", "fluit"); // algemeen wijzigen raakt het eigen stuk niet
  assert.equal(Kern.geldend(stand, "a").klank, "piano");
  Kern.zetEigen(stand, "a", false);
  assert.equal(Kern.geldend(stand, "a").klank, "fluit");
  for (let i = 0; i < 30; i++) {
    Kern.stap(stand, "a", "verschuiving", 1);
    Kern.stap(stand, "a", "volume", 1);
    Kern.stap(stand, "a", "lengte", -1);
  }
  assert.deepEqual([stand.algemeen.verschuiving, stand.algemeen.volume, stand.algemeen.lengte],
    [12, 5, 0.3]);
});

test("opslag: kapot, oude vorm en nieuwe vorm", () => {
  assert.deepEqual(Kern.instellingen("rommel"), { versie: 2, algemeen: STANDAARD, eigen: {} });
  const oud = Kern.instellingen({
    algemeen: "99", octaaf: "geen", klank: "stemfluit", lengte: "1.2", volume: 9, eigen: { x: -2.4 },
  });
  const algemeen = { verschuiving: 12, octaaf: "tb", klank: "stemfluit", lengte: 1.2, volume: 3 };
  assert.deepEqual(oud, { versie: 2, algemeen, eigen: { x: { ...algemeen, verschuiving: -2 } } });
  Kern.zet(oud, "y", "octaaf", "geen");
  assert.deepEqual(Kern.instellingen(JSON.parse(JSON.stringify(oud))), oud);
});

test("volume: sterkte nooit boven 1", () => {
  assert.equal(Kern.sterkte(0.5, 3), 0.5);
  assert.equal(Kern.sterkte(0.5, 1), 0.1);
  assert.equal(Kern.sterkte(0.6, 5), 1);
});

test("opgenomen klanken: dichtstbijzijnde opname, op toon gecorrigeerd", () => {
  assert.equal(Kern.opname("orgel", 60), null);
  const vib = Kern.opname("vibrafoon", 69);
  assert.equal(vib.bestand, "vcsl-vibraphone/67.mp3");
  assert.equal(vib.snelheid, Math.pow(2, 2 / 12));
  /* piano 84 klinkt 9 cent te hoog en moet dus iets langzamer */
  assert.ok(Kern.opname("piano", 84).snelheid < 1);
  for (const [klank, set] of Object.entries(Kern.OPNAMEN)) {
    assert.ok(Kern.KLANKEN.includes(klank));
    for (const midi of Object.keys(set.noten)) {
      readFileSync(path.join(root, "static", "inzet-klanken", set.map, `${midi}.mp3`));
    }
  }
});

test("toonlengte in het speelschema", () => {
  const schema = Kern.speelschema([{ midi: 69 }, { midi: 69 }], 2);
  assert.deepEqual(schema.map((t) => [Number(t.start.toFixed(1)), t.duur]), [[0, 2], [2.1, 2]]);
});

test("regel voor de gedownloade PDF volgt de verschuiving, octaven zoals genoteerd", () => {
  const uit = { noten: [{ stem: "", midi: 69, step: "A", alter: 0, octave: 4 }], dootje: { step: "F", alter: 0, octave: 4 }, mode: "majeur" };
  assert.equal(Kern.downloadRegel(uit, { verschuiving: 0, octaaf: "tb" }), null);
  assert.equal(Kern.downloadRegel(uit, { verschuiving: -4, octaaf: "tb" }), "Db Dur:  F  (mi)");
});

test("octaaf: alleen de bas, en oude tbHoger-opslag", () => {
  const n = (stem, step, octave, alter = 0) =>
    ({ stem, step, octave, alter, midi: 12 * (octave + 1) + "C D EF G A B".indexOf(step) + alter });
  const noten = [n("S", "A", 4), n("A", "F", 4), n("T", "C", 4), n("B", "F", 3)];
  const midi = (octaaf) => Kern.verschuif(noten, 0, octaaf).map((x, i) => x.midi - noten[i].midi);
  assert.deepEqual(midi("geen"), [0, 0, 0, 0]);
  assert.deepEqual(midi("tb"), [0, 0, 12, 12]);
  assert.deepEqual(midi("b"), [0, 0, 0, 12]);
  assert.deepEqual(midi(true), [0, 0, 12, 12]); // oude waar/onwaar
  assert.deepEqual(midi(false), [0, 0, 0, 0]);
  const uit = { noten, dootje: Kern.doUitKruizen("<key><fifths>-1</fifths></key>"), mode: "majeur" };
  assert.equal(Kern.inzetRegel(uit, { verschuiving: 0, octaaf: "b" }),
    "F Dur:  A,F,C-,F  (mi,do,so-,do)");
  const oud = Kern.instellingen({ versie: 2, algemeen: { tbHoger: false }, eigen: { x: { tbHoger: true } } });
  assert.equal(oud.algemeen.octaaf, "geen");
  assert.equal(oud.eigen.x.octaaf, "tb");
  Kern.zet(oud, "x", "octaaf", "b");
  assert.equal(Kern.geldend(oud, "x").octaaf, "b");
  Kern.zet(oud, "x", "octaaf", "rommel");
  assert.equal(Kern.geldend(oud, "x").octaaf, "b");
});

test("mineur: kleine letter en moll", () => {
  const uit = { noten: [{ stem: "", midi: 69, step: "A", alter: 0, octave: 4 }], dootje: { step: "D", alter: 0, octave: 4 }, mode: "mineur" };
  assert.equal(Kern.bladRegel(uit, { verschuiving: 0, octaaf: "tb" }), "d moll:  A  (so)");
});
