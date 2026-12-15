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
  assert.equal(s.partijen[0].stem, "Alt");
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

const pauzeNa = (soort = "pauze") =>
  `<direction><direction-type><other-direction>${soort}</other-direction></direction-type></direction>`;

test("pauzemarkering voegt vier tellen stilte toe, behalve na de laatste maat", () => {
  const s = Kern.leesStuk(stuk(
    maat(div + noot("C", 2) + pauzeNa()) + maat(noot("D", 2) + pauzeNa())
  ));
  const plan = Kern.speelplan(s, 0);
  /* tempo 120: een tel is 0,5 s; maat 1 duurt een kwart (0,5 s) + 2 s stilte */
  assert.equal(plan.segmenten[0].wacht, 2);
  assert.equal(plan.segmenten[1].wacht, 0);
  assert.equal(plan.duur, 0.5 + 2 + 0.5);
  assert.equal(plan.stemmen[0].noten[1].t, 2.5);
});

test("pauze-na-herhaling valt pas na de laatste ronde, pauze bij elke ronde", () => {
  const maten = (soort) =>
    maat(div + `<barline location="left"><repeat direction="forward"/></barline>` + noot("C", 2)) +
    maat(noot("D", 2) + pauzeNa(soort) + `<barline location="right"><repeat direction="backward"/></barline>`) +
    maat(noot("E", 2));
  const laatste = Kern.speelplan(Kern.leesStuk(stuk(maten("pauze-na-herhaling"))), 0);
  assert.deepEqual(laatste.segmenten.map((x) => x.wacht), [0, 0, 0, 2, 0]);
  const altijd = Kern.speelplan(Kern.leesStuk(stuk(maten("pauze"))), 0);
  assert.deepEqual(altijd.segmenten.map((x) => x.wacht), [0, 2, 0, 2, 0]);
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

const voorbeeld = (naam) =>
  Kern.leesStuk(readFileSync(path.join(root, "static", "oefenspeler", "voorbeeld", naam), "utf8"));

test("partituur met twee stemmen per balk geeft S, A, T en B", () => {
  const s = voorbeeld("trisagion-8a-slav-blad.musicxml");
  assert.deepEqual(s.partijen.map((p) => p.letter), ["S", "A", "T", "B"]);
});

test("herhaling, slot en D.S. al Fine geven dezelfde weg als het uitgeschreven bestand", () => {
  const blad = voorbeeld("trisagion-8a-slav-blad.musicxml");
  const uitgeschreven = Kern.leesStuk(leesMxl(path.join(root,
    "content-source/catalogus/trisagion/8a-slav/hemelum/trisagion-8a-slav-hemelum.mvsa.mxl")));
  const route = Kern.route(blad.partijen[0].maten);
  assert.deepEqual(route.map((r) => r.maat + 1),
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 1, 2, 3, 4, 10, 11, 3, 4, 5, 6, 7, 8, 9]);
  assert.deepEqual(route.filter((r) => r.reden).map((r) => r.reden), ["herhaling", "2e slot", "D.S."]);
  /* De toon per halve kwart; in de partituur mogen herhaalde tonen verbonden zijn. */
  const tonen = (m) => {
    const uit = [];
    for (let q = 0; q < m.duur; q += 0.5)
      uit.push(m.noten.filter((n) => n.q <= q && q < n.q + n.duur).map(Kern.midi)[0]);
    return uit;
  };
  const zonderPauze = uitgeschreven.partijen[0].maten.map((m, i) => i)
    .filter((i) => uitgeschreven.partijen[0].maten[i].noten.some((n) => !n.rust && n.tekst !== "[PAUZE]"));
  assert.equal(route.length, zonderPauze.length);
  for (let stem = 0; stem < 4; stem++)
    route.forEach((r, k) => assert.deepEqual(
      tonen(blad.partijen[stem].maten[r.maat]), tonen(uitgeschreven.partijen[stem].maten[zonderPauze[k]]),
      `stem ${stem}, maat ${r.maat + 1}`));
});

test("elke partij krijgt het tempo van de eerste", () => {
  const s = voorbeeld("trisagion-8a-slav-blad.musicxml");
  const duur = [0, 1, 2, 3].map((i) => Kern.speelplan(s, i).duur);
  assert.ok(duur.every((d) => Math.abs(d - duur[0]) < 1e-6), duur.join());
});

test("D.C. al Coda springt naar de coda", () => {
  const s = Kern.leesStuk(stuk(
    maat(div + noot("C", 2)) +
    maat(noot("D", 2) + `<sound tocoda="coda"/>`) +
    maat(noot("E", 2) + `<sound dacapo="yes"/>`) +
    maat(`<sound coda="coda"/>` + noot("F", 2))
  ));
  assert.deepEqual(Kern.volgorde(s.partijen[0].maten), [0, 1, 2, 0, 1, 3]);
});

test("transliteratie past ook op de partituurvorm", () => {
  const kaart = Kern.translitKaart(voorbeeld("trisagion-8a-slav-blad.translit.musicxml"), true);
  const blad = voorbeeld("trisagion-8a-slav-blad.musicxml");
  assert.ok(kaart.cyrl[Kern.lettergrepen(blad.partijen[0].maten[0]).join("|")]);
});

test("in een .translit-bestand telt elke andere partijgroep, ook (ksl)", () => {
  const lyric = (t) => maat(div + noot("C", 2, `<lyric><syllabic>single</syllabic><text>${t}</text></lyric>`));
  const xml = `<?xml version="1.0"?><score-partwise><part-list>` +
    `<score-part id="P1"><part-name>Soprano (nl)</part-name></score-part>` +
    `<score-part id="P2"><part-name>Soprano (ksl)</part-name></score-part></part-list>` +
    `<part id="P1">${lyric("Heer")}</part><part id="P2">${lyric("Хеер")}</part></score-partwise>`;
  assert.deepEqual(Kern.translitKaart(Kern.leesStuk(xml), true), { cyrl: { Heer: ["Хеер"] } });
  assert.deepEqual(Kern.translitKaart(Kern.leesStuk(xml)), {});
});

test("willekeurige stemnamen en aantallen blijven allemaal apart", () => {
  const namen = ["Soprano", "Soprano", "Zeep (noot)", "Bas (noot)"];
  const xml = `<?xml version="1.0"?><score-partwise><part-list>` +
    namen.map((n, i) => `<score-part id="P${i}"><part-name>${n}</part-name></score-part>`).join("") +
    `</part-list>` +
    namen.map((n, i) => `<part id="P${i}">${maat(div + noot("C", 2))}</part>`).join("") +
    `</score-partwise>`;
  const p = Kern.leesStuk(xml).partijen;
  assert.deepEqual(p.map((x) => [x.stem, x.letter]),
    [["Sopraan 1", "S1"], ["Sopraan 2", "S2"], ["Zeep", ""], ["Bas", "B"]]);
});

test("drie stemmen op een balk gaan niet verloren", () => {
  const v = (step, nr) => noot(step, 2, `<voice>${nr}</voice>`) + "<backup><duration>2</duration></backup>";
  const s = Kern.leesStuk(stuk(maat(div + v("C", 1) + v("E", 2) + v("G", 3)), "Koor"));
  assert.deepEqual(s.partijen.map((x) => x.stem), ["Koor 1", "Koor 2", "Koor 3"]);
});

test("een keten verbonden noten wordt een noot, zoals in de partituur", () => {
  const n = (duur, tie) => noot("C", duur, tie.map((x) => `<tie type="${x}"/>`).join(""));
  const s = Kern.leesStuk(stuk(maat(div +
    n(4, ["start"]) + n(2, ["stop", "start"]) + n(4, ["stop", "start"]) + n(2, ["stop"]))));
  const noten = s.partijen[0].maten[0].noten;
  assert.deepEqual(noten.map((x) => [x.duur, x.type, x.stippen]), [[6, "whole", 1]]);
});

test("VSA-tekens worden bij de goede lettergreep gezet", () => {
  const vsa = { lettergrepen: [
    { t: "Als", hoog: "", lang: "" }, { t: "Re", hoog: "", lang: "_", woordverder: true },
    { t: "gel", hoog: "/", lang: "", regeleind: true },
  ] };
  const uit = Kern.vsaBij(vsa, ["Re", "gel"]);
  assert.deepEqual(uit.map((u) => [u.hoog, u.lang, u.woordverder, u.regeleind]),
    [["", "_", true, undefined], ["/", "", undefined, true]]);
});

const testpartituur = () =>
  Kern.leesStuk(readFileSync(path.join(root, "static/oefenspeler/voorbeeld/uitvoeringstekens.musicxml"), "utf8"));

test("testpartituur: sterkte, orgelpunt, staccato en drie keer herhalen", () => {
  const s = testpartituur();
  const plan = Kern.speelplan(s, 0);
  assert.equal(plan.segmenten.filter((g) => s.partijen[0].maten[g.maat].nr === "18").length, 3);
  const noten = plan.stemmen[0].noten;
  const bij = (nr) => {
    const g = plan.segmenten.find((x) => s.partijen[0].maten[x.maat].nr === String(nr));
    return noten.filter((n) => n.t >= g.t - 1e-6 && n.t < g.t + g.duur - 1e-6);
  };
  assert.equal(bij(1)[0].sterkte, 1); /* mf */
  assert.ok(bij(9)[0].sterkte < bij(8)[0].sterkte); /* ppp onder pp */
  assert.ok(bij(10)[0].sterkte > 1.5); /* fff */
  assert.ok(bij(4)[3].sterkte > bij(3)[0].sterkte); /* crescendo */
  assert.ok(bij(7)[3].sterkte < bij(6)[0].sterkte); /* diminuendo */
  assert.ok(bij(11)[0].duur < bij(11)[1].duur / 2 + 1e-6); /* staccato */
  assert.ok(bij(12)[3].duur > bij(12)[2].duur * 1.6); /* orgelpunt */
  assert.ok(bij(14)[3].duur > bij(14)[0].duur); /* rit. */
  assert.ok(Math.abs(bij(15)[0].duur - bij(1)[0].duur) < 1e-6); /* a tempo */
});

test("testpartituur: sprongvakjes wijzen naar de maat die erop staat", () => {
  const s = testpartituur();
  const plan = Kern.speelplan(s, 0);
  const route = Kern.route(s.partijen[0].maten);
  const namen = route.map((r) => r.reden);
  assert.ok(namen.includes("D.S.") && namen.includes("coda"));
});

test("transliteratie uit de tweede tekstlaag van de partituurversie", () => {
  const lyr = (a, b) =>
    `<lyric number="1"><syllabic>single</syllabic><text>${a}</text></lyric>` +
    `<lyric number="2"><syllabic>single</syllabic><text>${b}</text></lyric>`;
  const s = Kern.leesStuk(stuk(maat(div + noot("C", 2, lyr("de", "де")) + noot("D", 2, lyr("blij", "блей")))));
  const kaart = Kern.translitKaart(s);
  assert.deepEqual(kaart.cyrl["de|blij"], ["де", "блей"]);
});
