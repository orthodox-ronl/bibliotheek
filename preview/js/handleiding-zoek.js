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
  var voorb = root.querySelector(".handleiding-zoek-voorbeelden");
  var catP = root.querySelector(".handleiding-zoek-catalogus");
  var catA = root.querySelector(".handleiding-zoek-catalogus-knop");
  var zoeker = null;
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
  function link(e) {
    if (e.niveau !== "opties") return { href: e.url, extra: "" };
    var delen = e.url.split("#");
    return {
      href: delen[0] + "?niveau=opties" + (delen[1] ? "#" + delen[1] : ""),
      extra: ' <span class="handleiding-zoek-niveau">alleen bij “Alle opties”</span>',
    };
  }
  function zoek() {
    if (!zoeker) return;
    var q = input.value.trim();
    var r = zoeker.zoek(q);
    voorb.hidden = !!q;
    catalogusKnop(q);
    if (r.modus === "leeg") {
      meta.textContent = "";
      out.innerHTML = "";
      return;
    }
    var tel = r.totaal === 1 ? "1 plek" : r.totaal + " plekken";
    var wijze = r.modus === "syntax" ? " (letterlijk gezocht)" : r.modus === "woorden-typo" ? " (let op: zoekterm iets ruimer gelezen)" : "";
    meta.textContent = r.totaal ? tel + " gevonden" + wijze : "";
    if (!r.resultaten.length) {
      out.innerHTML = '<p class="catalogus-zoek-leeg">Niets gevonden in de handleiding. Probeer een ander woord, of zoek in de catalogus met de knop hieronder.</p>';
      return;
    }
    out.innerHTML = r.resultaten.slice(0, 40).map(function (h) {
      var e = h.e;
      var l = link(e);
      var kruimel = [e.pad, e.soort !== "uitleg" ? e.soort : ""].filter(Boolean).join(" › ");
      var titel = e.kop && e.kop !== e.titel ? esc(e.titel) + " › " + esc(e.kop) : esc(e.titel);
      return '<div class="handleiding-zoek-treffer"><a href="' + esc(l.href) + '">' + titel + "</a>" + l.extra +
        (kruimel ? ' <span class="handleiding-zoek-sectie">' + esc(kruimel) + "</span>" : "") +
        '<br><span class="handleiding-zoek-fragment">' + markeer(h.snippet) + "</span></div>";
    }).join("");
  }
  toggle.addEventListener("click", function () { if (panel.hidden) open(); else sluit(); });
  root.querySelectorAll("[data-site-zoek-close]").forEach(function (el) { el.addEventListener("click", sluit); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") sluit(); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); zoek(); });
  input.addEventListener("input", zoek);
})();
