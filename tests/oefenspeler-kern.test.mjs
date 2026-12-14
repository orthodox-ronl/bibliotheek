import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { inflateRawSync } from "node:zlib";

const require = createRequire(import.meta.url);
const Kern = require("../static/oefenspeler/kern.js");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

const noot = (step, duur, extra = "") =>
  `<note><pitch><step>${step}</step><octave>4</octave></pitch><duration>${duur}</duration>${extra}</note>`;
const stuk = (maten, naam = "Alto (nl)") =>
  `<?xml version="1.0"?><score-partwise><work><work-title>A &amp; B</work-title></work>` +
  `<part-list><score-part id="P1"><part-name>${naam}</part-name></score-part></part-list>` +
  `<part id="P1">${maten}</part></score-partwise>`;
const maat = (inhoud) => `<measure number="1">${inhoud}</measure>`;
const div = `<attributes><divisions>2</divisions></attributes><sound tempo="120"/>`;

test("leest titel, stem, taalgroep en noten", () => {
  const s = Kern.leesStuk(stuk(maat(div + noot("C", 2, "<lyric><syllabic>begin</syllabic><text>Hei</text></lyric>"))));
  assert.equal(s.titel, "A & B");
  assert.equal(s.partijen[0].stem, "Alto");
  assert.equal(s.partijen[0].groep, "nl");
  const n = s.partijen[0].maten[0].noten[0];
  assert.deepEqual([n.duur, n.tekst, n.lettergreep, Kern.midi(n)], [1, "Hei", "begin", 60]);
});

test("herhaling wordt uitgeschreven en de plaats springt terug", () => {
  const s = Kern.leesStuk(stuk(
    maat(div + `<barline location="left"><repeat direction="forward"/></barline>` + noot("C", 2)) +
    maat(noot("D", 2) + `<barline location="right"><repeat direction="backward"/></barline>`) +
    maat(noot("E", 4))
  ));
  const plan = Kern.speelplan(s, 0);
  assert.deepEqual(plan.segmenten.map((x) => x.maat), [0, 1, 0, 1, 2]);
  assert.deepEqual(plan.stemmen[0].noten.map((n) => n.midi), [60, 62, 60, 62, 64]);
  assert.equal(plan.duur, 3);
  assert.ok(Math.abs(plan.plaats(1.25).q - 0.5) < 0.01);
});

test("overgebonden noten klinken als een toon", () => {
  const s = Kern.leesStuk(stuk(
    maat(div + noot("C", 2, `<tie type="start"/>`)) + maat(noot("C", 2, `<tie type="stop"/>`))
  ));
  const noten = Kern.speelplan(s, 0).stemmen[0].noten;
  assert.equal(noten.length, 1);
  assert.equal(noten[0].duur, 1);
});

test("maatStap gaat eerst naar het begin van de maat", () => {
  const s = Kern.leesStuk(stuk(maat(div + noot("C", 2)) + maat(noot("D", 4))));
  const plan = Kern.speelplan(s, 0);
  assert.equal(Kern.maatStap(plan, 0, 1), 0.5);
  assert.equal(Kern.maatStap(plan, 1.2, -1), 0.5);
  assert.equal(Kern.maatStap(plan, 0.6, -1), 0);
});

/* .mxl zonder bibliotheek uitpakken: genoeg voor onze eigen bestanden. */
function leesMxl(pad) {
  const b = readFileSync(pad);
  let eind = b.length - 22;
  while (b.readUInt32LE(eind) !== 0x06054b50) eind--;
  let p = b.readUInt32LE(eind + 16);
  for (let i = 0; i < b.readUInt16LE(eind + 10); i++) {
    const methode = b.readUInt16LE(p + 10);
    const lengte = b.readUInt32LE(p + 20);
    const nl = b.readUInt16LE(p + 28);
    const lok = b.readUInt32LE(p + 42);
    const naam = b.toString("utf8", p + 46, p + 46 + nl);
    p += 46 + nl + b.readUInt16LE(p + 30) + b.readUInt16LE(p + 32);
    if (naam.startsWith("META-INF/")) continue;
    const start = lok + 30 + b.readUInt16LE(lok + 26) + b.readUInt16LE(lok + 28);
    const data = b.subarray(start, start + lengte);
    return (methode ? inflateRawSync(data) : data).toString("utf8");
  }
  throw new Error("leeg: " + pad);
}

test("elk MusicXML-bestand in de catalogus geeft voor elke partij een speelplan", () => {
  const cat = path.join(root, "content-source", "catalogus");
  const paden = readdirSync(cat, { recursive: true }).filter((p) => p.endsWith(".mxl"));
  assert.ok(paden.length > 100);
  for (const rel of paden) {
    const s = Kern.leesStuk(leesMxl(path.join(cat, rel)));
    s.partijen.forEach((partij, i) => {
      const plan = Kern.speelplan(s, i);
      assert.ok(plan.duur > 0, `${rel} ${partij.naam}: lege duur`);
      const eigen = plan.stemmen.find((v) => v.partij === i);
      assert.ok(eigen.noten.length > 0, `${rel} ${partij.naam}: geen noten`);
      for (const n of eigen.noten)
        assert.ok(n.duur > 0 && n.midi > 20 && n.midi < 100 && n.t >= 0, `${rel}: vreemde noot`);
    });
  }
});
