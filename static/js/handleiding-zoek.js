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
  var voorb = root.querySelector(".handleiding-zoek-voorbeelden");
  var catP = root.querySelector(".handleiding-zoek-catalogus");
  var catA = root.querySelector(".handleiding-zoek-catalogus-knop");
  var zoeker = null;
  var cat = "";
  var zichtbaar = 40;
  var laatsteQ = "";
  var OPSLAG = "handleiding-zoek-q";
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
    if (!input.value) {
      try { input.value = window.sessionStorage.getItem(OPSLAG) || ""; } catch (e) {}
    }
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
  // De index bevat adressen vanaf de siteroot ("/handleiding/..."); op GitHub Pages
  // staat de site onder een submap, dus het basispad komt uit het adres van de index.
  var BASIS = (root.getAttribute("data-index") || "").replace(/zoek\/handleiding\.json.*$/, "");
  function metBasis(url) {
    return BASIS.replace(/\/$/, "") + url;
  }
  function link(e) {
    if (e.niveau !== "opties") return { href: metBasis(e.url), extra: "" };
    var delen = metBasis(e.url).split("#");
    return {
      href: delen[0] + "?niveau=opties" + (delen[1] ? "#" + delen[1] : ""),
      extra: ' <span class="handleiding-zoek-niveau">alleen bij “Alle opties”</span>',
    };
  }
  function toonChips(r) {
    chips.innerHTML = "";
    if (r.categorieen.length < 2 && !cat) { chips.hidden = true; return; }
    chips.hidden = false;
    var lijst = [{ naam: "", label: "Alles", aantal: null }].concat(r.categorieen.map(function (c) {
      return { naam: c.naam, label: c.naam, aantal: c.aantal };
    }));
    lijst.forEach(function (c) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "handleiding-zoek-cat" + (c.naam === cat ? " is-actief" : "");
      b.setAttribute("aria-pressed", c.naam === cat ? "true" : "false");
      b.textContent = c.label + (c.aantal ? " " + c.aantal : "");
      b.addEventListener("click", function () { cat = c.naam; zichtbaar = 40; zoek(true); });
      chips.appendChild(b);
    });
  }
  function zoek(behoudCat) {
    if (!zoeker) return;
    var q = input.value.trim();
    if (behoudCat !== true && q !== laatsteQ) { cat = ""; zichtbaar = 40; }
    laatsteQ = q;
    try { window.sessionStorage.setItem(OPSLAG, q); } catch (e) {}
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
      : r.modus === "woorden-typo" ? " (zoekterm iets ruimer gelezen)"
      : r.modus === "woorden-ruim" ? " (plaatsen waar de meeste woorden voorkomen)" : "";
    meta.textContent = r.totaal ? tel + " gevonden" + wijze + (r.categorieen.length > 1 ? ". Categorie:" : "") : "";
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
  toggle.addEventListener("click", function () { if (panel.hidden) open(); else sluit(); });
  root.querySelectorAll("[data-site-zoek-close]").forEach(function (el) { el.addEventListener("click", sluit); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") sluit(); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); zoek(); var eerste = out.querySelector(".handleiding-zoek-treffer a"); if (eerste) eerste.focus(); });
  input.addEventListener("input", function () { zoek(); });
  panel.addEventListener("keydown", pijl);
})();
