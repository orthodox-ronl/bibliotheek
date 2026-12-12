/* Zoeken in de handleiding (scherm). De zoeklogica staat in handleiding-zoek-kern.js.
   Staat los van de catalogus-zoekfunctie; een knop "Zoek ook in de catalogus"
   stuurt de term door naar /overzichten/zoeken/?q=... */
(function () {
  "use strict";
  var root = document.querySelector(".handleiding-zoek");
  var Kern = window.HandleidingZoekKern;
  if (!root || !Kern) return;
  var panel = root.querySelector(".site-zoek-panel");
  var toggle = root.querySelector(".site-zoek-toggle");
  var input = root.querySelector("input[type='search']");
  var form = root.querySelector("form");
  var meta = root.querySelector(".handleiding-zoek-meta");
  var out = root.querySelector(".handleiding-zoek-resultaten");
  var chips = document.createElement("div");
  chips.className = "handleiding-zoek-cats";
  chips.hidden = true;
  meta.parentNode.insertBefore(chips, meta.nextSibling);
  var rij = root.querySelector(".catalogus-zoek-rij");
  var geschKnop = document.createElement("button");
  geschKnop.type = "button";
  geschKnop.className = "handleiding-zoek-gesch-knop";
  geschKnop.setAttribute("aria-expanded", "false");
  geschKnop.setAttribute("aria-label", "Eerdere zoekopdrachten");
  geschKnop.title = "Eerdere zoekopdrachten";
  geschKnop.textContent = "\u25BE";
  geschKnop.hidden = true;
  var geschLijst = document.createElement("ul");
  geschLijst.className = "handleiding-zoek-gesch";
  geschLijst.hidden = true;
  rij.insertBefore(geschKnop, rij.querySelector("button[type='submit']"));
  rij.parentNode.insertBefore(geschLijst, rij.nextSibling);
  geschKnop.addEventListener("click", function () {
    var open = geschLijst.hidden;
    geschLijst.hidden = !open;
    geschKnop.setAttribute("aria-expanded", open ? "true" : "false");
  });
  var voorb = root.querySelector(".handleiding-zoek-voorbeelden");
  var catP = root.querySelector(".handleiding-zoek-catalogus");
  var catA = root.querySelector(".handleiding-zoek-catalogus-knop");
  var zoeker = null;
  var cat = "";
  var zichtbaar = 40;
  var laatsteQ = "";
  var GESCH = "handleiding-zoek-geschiedenis";
  var geschList = null;
  var loading = null;
  var VOORBEELDEN = ["@tekst", "{{< bieb", "--strict", "score-ir", "|:", "kuis", "speelplan"];

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function laad() {
    if (loading) return loading;
    loading = fetch(root.getAttribute("data-index"))
      .then(function (r) {
        if (!r.ok) throw new Error("index");
        return r.json();
      })
      .then(function (d) {
        zoeker = Kern.maakZoeker(d);
        return zoeker;
      });
    return loading;
  }
  function open() {
    panel.hidden = false;
    document.body.classList.add("site-zoek-open");
    toggle.setAttribute("aria-expanded", "true");
    toonVoorbeelden();
    laad().then(zoek).catch(function () {
      out.innerHTML = '<p class="catalogus-zoek-leeg">De zoekindex van de handleiding ontbreekt.</p>';
    });
    window.setTimeout(function () { input.focus(); }, 10);
  }
  function sluit() {
    panel.hidden = true;
    document.body.classList.remove("site-zoek-open");
    toggle.setAttribute("aria-expanded", "false");
  }
  function toonVoorbeelden() {
    if (voorb.childNodes.length) return;
    voorb.innerHTML = "<span>Probeer: </span>" + VOORBEELDEN.map(function (v) {
      return '<button type="button" class="handleiding-zoek-chip" data-q="' + esc(v) + '"><code>' + esc(v) + "</code></button>";
    }).join(" ");
    voorb.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        input.value = b.getAttribute("data-q");
        input.focus();
        zoek();
      });
    });
  }
  function markeer(sn) {
    return esc(sn.voor) + (sn.treffer ? "<mark>" + esc(sn.treffer) + "</mark>" : "") + esc(sn.na);
  }
  function catalogusKnop(q) {
    if (!q) { catP.hidden = true; return; }
    var basis = root.getAttribute("data-catalogus") || "/overzichten/zoeken/";
    catA.href = basis + "?q=" + encodeURIComponent(q);
    catA.textContent = "Zoek “" + q + "” ook in de catalogus";
    catP.hidden = false;
  }
  function metBasis(u) {
    // Index-adressen beginnen met "/"; de gepubliceerde site staat onder een basispad.
    var basis = (root.getAttribute("data-basis") || "/").replace(/\/$/, "");
    return basis + u;
  }
  function link(e) {
    var url = metBasis(e.url);
    if (e.niveau !== "opties") return { href: url, extra: "" };
    var delen = url.split("#");
    return {
      href: delen[0] + "?niveau=opties" + (delen[1] ? "#" + delen[1] : ""),
      extra: ' <span class="handleiding-zoek-niveau">staat bij \u201CAlle opties\u201D</span>',
    };
  }
  var CAT_UITLEG = {
    Commando: "Plekken die een commando of script beschrijven: wat je typt en welke opties het heeft.",
    Shortcode: "Plekken waar je zoekterm in een shortcode staat ({{< ... >}}), de codes waarmee pagina's in deze site worden opgebouwd.",
    Directive: "Regels die met @ beginnen in een .mvsa-bestand, zoals @tekst of @sectie.",
    Bestandsformaat: "Plekken waar je zoekterm als bestandsextensie voorkomt, zoals .pdf of .mxl.",
    Werktraject: "Beschrijvingen van werktrajecten: de stappen waarmee een bron tot een eindproduct wordt gemaakt.",
    Naslag: "Naslagtabellen met alle opties, vormen en waarden.",
    Foutmelding: "Plekken die een foutmelding of probleem uitleggen (Als het misgaat).",
    Frontmatter: "Sleutels bovenin een bestand, tussen de ---, zoals weergave: of publicatiestatus:. Hier staat wat ze doen en welke waarden mogen.",
    Begrip: "De uitleg van een vakwoord uit de begrippenlijst.",
    Uitleg: "Gewone uitleg en stap-voor-stap-tekst.",
  };
  function leesGesch() {
    if (geschList) return geschList;
    try { geschList = JSON.parse(window.localStorage.getItem(GESCH) || "[]"); } catch (e) { geschList = []; }
    if (!Array.isArray(geschList)) geschList = [];
    return geschList;
  }
  function bewaarGesch(q) {
    q = (q || "").trim();
    if (!q) return;
    var l = leesGesch().filter(function (x) { return x !== q; });
    l.unshift(q);
    geschList = l.slice(0, 12);
    try { window.localStorage.setItem(GESCH, JSON.stringify(geschList)); } catch (e) {}
    bouwGesch();
  }
  function bouwGesch() {
    var l = leesGesch();
    geschKnop.hidden = !l.length;
    geschLijst.innerHTML = "";
    l.forEach(function (q) {
      var li = document.createElement("li");
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = q;
      b.addEventListener("click", function () {
        input.value = q;
        geschSluit();
        zoek();
        input.focus();
      });
      li.appendChild(b);
      geschLijst.appendChild(li);
    });
    if (l.length) {
      var li = document.createElement("li");
      var w = document.createElement("button");
      w.type = "button";
      w.className = "handleiding-zoek-gesch-wis";
      w.textContent = "Geschiedenis wissen";
      w.addEventListener("click", function () {
        geschList = [];
        try { window.localStorage.removeItem(GESCH); } catch (e) {}
        bouwGesch();
        geschSluit();
      });
      li.appendChild(w);
      geschLijst.appendChild(li);
    }
  }
  function geschSluit() {
    geschLijst.hidden = true;
    geschKnop.setAttribute("aria-expanded", "false");
  }
  function toonChips(r) {
    chips.innerHTML = "";
    if (r.categorieen.length < 2 && !cat) { chips.hidden = true; return; }
    chips.hidden = false;
    var lead = document.createElement("span");
    lead.className = "handleiding-zoek-cats-lead";
    lead.textContent = "Beperk tot:";
    chips.appendChild(lead);
    var lijst = [{ naam: "", label: "Alles", aantal: r.alle, uitleg: "Toon alle gevonden plekken, ongeacht de categorie." }].concat(
      r.categorieen.map(function (c) {
        return { naam: c.naam, label: c.naam, aantal: c.aantal, uitleg: CAT_UITLEG[c.naam] || "" };
      })
    );
    lijst.forEach(function (c) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "handleiding-zoek-cat uitleg" + (c.naam === cat ? " is-actief" : "");
      b.setAttribute("aria-pressed", c.naam === cat ? "true" : "false");
      b.setAttribute("data-uitleg", c.uitleg + (c.naam ? " Dit zijn " + c.aantal + " van de " + r.alle + " gevonden plekken. Klik om alleen deze te tonen." : " Klik om het filter weg te halen."));
      b.textContent = c.label;
      b.addEventListener("click", function () { cat = c.naam; zichtbaar = 40; zoek(true); });
      chips.appendChild(b);
    });
    if (cat) {
      var st = document.createElement("p");
      st.className = "handleiding-zoek-cats-status";
      var n = r.categorieen.filter(function (c) { return c.naam === cat; })[0];
      st.textContent = "Je ziet nu alleen de categorie \u201C" + cat + "\u201D (" + (n ? n.aantal : r.totaal) + " van de " + r.alle + " plekken). ";
      var w = document.createElement("button");
      w.type = "button";
      w.className = "handleiding-zoek-cats-wis";
      w.textContent = "Toon alles";
      w.addEventListener("click", function () { cat = ""; zichtbaar = 40; zoek(true); });
      st.appendChild(w);
      chips.appendChild(st);
    }
  }
  function zoek(behoudCat) {
    if (!zoeker) return;
    var q = input.value.trim();
    if (behoudCat !== true && q !== laatsteQ) { cat = ""; zichtbaar = 40; }
    laatsteQ = q;
    var r = zoeker.zoek(q, { cat: cat });
    voorb.hidden = !!q;
    catalogusKnop(q);
    if (r.modus === "leeg") {
      meta.textContent = "";
      chips.hidden = true;
      out.innerHTML = "";
      return;
    }
    var tel = r.totaal === 1 ? "1 plek" : r.totaal + " plekken";
    var wijze = r.modus === "syntax" ? " (letterlijk gezocht)"
      : r.modus === "syntax-ruim" ? " (spaties en leestekens genegeerd)" : r.modus === "woorden-typo" ? " (zoekterm iets ruimer gelezen)"
      : r.modus === "woorden-ruim" ? " (plaatsen waar de meeste woorden voorkomen)" : "";
    meta.textContent = r.totaal ? tel + " gevonden" + wijze : "";
    toonChips(r);
    if (!r.resultaten.length) {
      out.innerHTML = '<p class="catalogus-zoek-leeg">Niets gevonden in de handleiding. Probeer een ander woord, of zoek in de catalogus met de knop hieronder.</p>';
      return;
    }
    var rest = r.resultaten.length - zichtbaar;
    out.innerHTML = r.resultaten.slice(0, zichtbaar).map(function (h) {
      var e = h.e;
      var l = link(e);
      var kruimel = [e.pad, h.cats.join(", ")].filter(Boolean).join(" \u203A ");
      var titel = e.kop && e.kop !== e.titel ? esc(e.titel) + " \u203A " + esc(e.kop) : esc(e.titel);
      return '<div class="handleiding-zoek-treffer"><a href="' + esc(l.href) + '">' + titel + "</a>" + l.extra +
        (kruimel ? ' <span class="handleiding-zoek-sectie">' + esc(kruimel) + "</span>" : "") +
        '<br><span class="handleiding-zoek-fragment">' + markeer(h.snippet) + "</span></div>";
    }).join("") + (rest > 0 ? '<p><button type="button" class="handleiding-zoek-meer">Toon ' + Math.min(rest, 40) + " meer (nog " + rest + ")</button></p>" : "");
    var meer = out.querySelector(".handleiding-zoek-meer");
    if (meer) meer.addEventListener("click", function () { zichtbaar += 40; zoek(true); });
  }
  function pijl(ev) {
    var links = Array.prototype.slice.call(out.querySelectorAll(".handleiding-zoek-treffer a"));
    if (!links.length) return;
    var nu = links.indexOf(document.activeElement);
    if (ev.key === "ArrowDown") { ev.preventDefault(); links[Math.min(nu + 1, links.length - 1)].focus(); }
    else if (ev.key === "ArrowUp") {
      ev.preventDefault();
      if (nu <= 0) input.focus(); else links[nu - 1].focus();
    }
  }
  bouwGesch();
  toggle.addEventListener("click", function () { if (panel.hidden) open(); else sluit(); });
  root.querySelectorAll("[data-site-zoek-close]").forEach(function (el) { el.addEventListener("click", sluit); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") sluit(); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); zoek(); bewaarGesch(input.value); var eerste = out.querySelector(".handleiding-zoek-treffer a"); if (eerste) eerste.focus(); });
  input.addEventListener("input", function () { zoek(); });
  panel.addEventListener("keydown", pijl);
  out.addEventListener("click", function (ev) {
    if (ev.target.closest && ev.target.closest(".handleiding-zoek-treffer a")) bewaarGesch(input.value);
  });
  document.addEventListener("click", function (ev) {
    if (!geschLijst.hidden && !ev.target.closest(".handleiding-zoek-gesch, .handleiding-zoek-gesch-knop")) geschSluit();
  });
})();
