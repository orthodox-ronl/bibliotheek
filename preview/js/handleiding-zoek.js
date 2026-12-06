/* Zoeken in de handleiding. Los van de catalogus-zoekfunctie: zoekt letterlijk
   (zonder hoofdletters/accenten) in de brontekst van de handleiding, dus ook
   naar syntax als `{{< pdf` of `ppp`. Alle woorden moeten voorkomen; staat de
   hele zoekterm aaneen in een pagina, dan staat die pagina bovenaan. */
(function () {
  "use strict";
  var root = document.querySelector(".handleiding-zoek");
  if (!root) return;
  var panel = root.querySelector(".site-zoek-panel");
  var toggle = root.querySelector(".site-zoek-toggle");
  var input = root.querySelector("input[type='search']");
  var form = root.querySelector("form");
  var meta = root.querySelector(".handleiding-zoek-meta");
  var out = root.querySelector(".handleiding-zoek-resultaten");
  var entries = null;
  var loading = null;

  function vouw(s) {
    return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }
  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) {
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
        entries = (d.entries || []).map(function (e) {
          e.vt = vouw(e.titel);
          e.vx = vouw(e.tekst);
          return e;
        });
        return entries;
      });
    return loading;
  }
  function open() {
    panel.hidden = false;
    document.body.classList.add("site-zoek-open");
    toggle.setAttribute("aria-expanded", "true");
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
  function fragment(e, term) {
    var i = e.vx.indexOf(term);
    if (i < 0) return "";
    var van = Math.max(0, i - 60);
    var tot = Math.min(e.tekst.length, i + term.length + 100);
    var vooraan = van > 0 ? "…" : "";
    var achteraan = tot < e.tekst.length ? "…" : "";
    return (
      vooraan + esc(e.tekst.slice(van, i)) + "<mark>" +
      esc(e.tekst.slice(i, i + term.length)) + "</mark>" +
      esc(e.tekst.slice(i + term.length, tot)) + achteraan
    );
  }
  function zoek() {
    if (!entries) return;
    var q = input.value.trim();
    if (!q) {
      meta.textContent = entries.length + " pagina's in de handleiding";
      out.innerHTML = "";
      return;
    }
    var heel = vouw(q);
    var woorden = heel.split(/\s+/).filter(Boolean);
    var hits = [];
    entries.forEach(function (e) {
      var score = 0;
      var alles = e.vt + " " + e.vx;
      if (!woorden.every(function (w) { return alles.indexOf(w) >= 0; })) return;
      if (e.vt.indexOf(heel) >= 0) score += 100;
      if (e.vx.indexOf(heel) >= 0) score += 50;
      woorden.forEach(function (w) { if (e.vt.indexOf(w) >= 0) score += 10; });
      hits.push({ e: e, score: score, term: e.vx.indexOf(heel) >= 0 ? heel : woorden[0] });
    });
    hits.sort(function (a, b) { return b.score - a.score; });
    meta.textContent = hits.length + " pagina's gevonden";
    out.innerHTML = hits.slice(0, 40).map(function (h) {
      var sec = h.e.sectie ? '<span class="handleiding-zoek-sectie">' + esc(h.e.sectie) + "</span> " : "";
      return '<div class="handleiding-zoek-treffer"><a href="' + esc(h.e.url) + '">' +
        esc(h.e.titel) + "</a><br>" + sec +
        '<span class="handleiding-zoek-fragment">' + fragment(h.e, h.term) + "</span></div>";
    }).join("");
    if (hits.length === 0) out.innerHTML = '<p class="catalogus-zoek-leeg">Niets gevonden.</p>';
  }
  toggle.addEventListener("click", function () { if (panel.hidden) open(); else sluit(); });
  root.querySelectorAll("[data-site-zoek-close]").forEach(function (el) { el.addEventListener("click", sluit); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") sluit(); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); zoek(); });
  input.addEventListener("input", zoek);
})();
