(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var cache = {};
  function get(url) {
    return cache[url] || (cache[url] = fetch(url).then(function (r) { if (!r.ok) throw r; return r.json(); }));
  }
  function el(tag, cls, text) {
    var x = document.createElement(tag);
    if (cls) x.className = cls;
    if (text) x.textContent = text;
    return x;
  }
  function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f.']/g, "").replace(/\bsaint\b/g, "st").replace(/[\s,]+/g, " ").trim(); }

  // Search box: suggestions for places, a jump to the checker for ZIP codes.
  var q = $("q"), sug = $("sug"), picks = [], cur = -1, CHECK = "/do-i-need-an-emissions-test/";
  function show(r) {
    picks = r; sug.textContent = "";
    r.forEach(function (p, i) {
      var li = el("li", "", p[0]);
      li.id = "s" + i; li.setAttribute("role", "option");
      if (p[2]) li.appendChild(el("span", "", p[2].toLocaleString("en-US") + (p[2] === 1 ? " station" : " stations")));
      li.addEventListener("mousedown", function (ev) { ev.preventDefault(); location.href = p[1]; });
      sug.appendChild(li);
    });
    sug.hidden = !r.length; q.setAttribute("aria-expanded", String(!!r.length)); mark(-1);
  }
  function find(text) {
    return get("/data/search.json").then(function (all) {
      var t = norm(text);
      if (!t) return [];
      var a = [], b = [];
      all.forEach(function (p) {
        var x = norm(p[0]);
        if (x.indexOf(t) === 0) a.push(p); else if (x.indexOf(" " + t) > 0) b.push(p);
      });
      a.sort(function (x, y) { return (norm(y[0]) === t) - (norm(x[0]) === t); });
      return a.concat(b).slice(0, 7);
    });
  }
  function close() { sug.hidden = true; q.setAttribute("aria-expanded", "false"); q.removeAttribute("aria-activedescendant"); cur = -1; }
  function mark(i) {
    cur = i;
    [].forEach.call(sug.children, function (li, k) { li.setAttribute("aria-selected", k === i); });
    if (i >= 0) q.setAttribute("aria-activedescendant", "s" + i); else q.removeAttribute("aria-activedescendant");
  }
  function goZip(z) {
    if (location.pathname === CHECK) { if (location.hash === "#" + z) check(); else location.hash = z; }
    else location.href = CHECK + "#" + z;
  }
  if (q) {
    q.addEventListener("input", function () {
      var text = q.value;
      if (/^\s*\d/.test(text) || text.trim().length < 2) { picks = []; close(); return; }
      find(text).then(function (r) {
        if (q.value !== text) return;
        show(r);
      }).catch(function () {});
    });
    q.addEventListener("keydown", function (ev) {
      if (sug.hidden) return;
      if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
        ev.preventDefault();
        mark((cur + (ev.key === "ArrowDown" ? 1 : picks.length || 1) + (cur < 0 && ev.key === "ArrowUp" ? 1 : 0)) % picks.length);
      } else if (ev.key === "Escape") close();
    });
    q.addEventListener("blur", close);
    q.form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var text = q.value.trim(), zip = text.match(/\b\d{5}\b/);
      if (zip) { close(); q.blur(); goZip(zip[0]); return; }
      if (cur >= 0) { location.href = picks[cur][1]; return; }
      if (!text) { q.focus(); return; }
      find(text).then(function (r) { // "Fulton County" exists in two states: let the person choose.
        var same = r.filter(function (p) { return norm(p[0].split(",")[0]) === norm(text); });
        if (same.length > 1) show(same); else if (r.length) location.href = (same[0] || r[0])[1]; else goZip("?" + encodeURIComponent(text)); }).catch(function () { location.href = "/states/"; });
    });
  }

  // ZIP checker
  var out = $("result");
  var ICON = { yes: "M12 20.5l5 5 11-11", part: "M20 11v11M20 28v.5", no: "M13 13l14 14M27 13L13 27" };
  function icon(kind) {
    var ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), c = document.createElementNS(ns, "circle"), p = document.createElementNS(ns, "path");
    [["width", 40], ["height", 40], ["viewBox", "0 0 40 40"], ["aria-hidden", "true"]].forEach(function (a) { s.setAttribute(a[0], a[1]); });
    [["cx", 20], ["cy", 20], ["r", 20], ["fill", "#1C1B19"]].forEach(function (a) { c.setAttribute(a[0], a[1]); });
    [["d", ICON[kind]], ["fill", "none"], ["stroke", "#FFD23F"], ["stroke-width", 3.4], ["stroke-linecap", "round"], ["stroke-linejoin", "round"]].forEach(function (a) { p.setAttribute(a[0], a[1]); });
    s.appendChild(c); s.appendChild(p);
    return s;
  }
  function say(text) { out.textContent = ""; out.appendChild(el("p", "alert", text)); }
  function check() {
    var h = decodeURIComponent(location.hash.slice(1));
    if (!h || !/^(\d{5}$|\?)/.test(h)) return;
    if (h[0] === "?") { q.value = h.slice(1); say("We couldn't find \u201c" + h.slice(1) + "\u201d. Try the ZIP code, or pick your state below."); return; }
    q.value = h;
    get("/data/zip" + h[0] + ".json").then(function (d) {
      var p = d.p[d.z[h]];
      if (!p) { say("We don't have ZIP code " + h + ". It may be a PO box or a very new one. Try a neighboring ZIP, or pick your state below."); return; }
      out.textContent = "";
      out.appendChild(el("h2", "", h + " \u00b7 " + p[0]));
      if (p[1].length > 1) out.appendChild(el("p", "", "This ZIP code crosses county lines. Go by the county on your registration."));
      p[1].forEach(function (c) {
        var box = el("div", "answer " + c[1]), t = el("div");
        box.appendChild(icon(c[1])); t.appendChild(el("b", "v", c[2])); t.appendChild(el("p", "", d.t[c[3]]));
        box.appendChild(t); out.appendChild(box);
      });
      var next = el("div", "next");
      p[2].forEach(function (l, i) { var a = el("a", i ? "btn" : "btn y", l[0]); a.href = l[1]; next.appendChild(a); });
      out.appendChild(next);
    }).catch(function () { say("The checker didn't load. Check your connection, or pick your state below."); });
  }
  if (out) { window.addEventListener("hashchange", check); check(); }

  // Station list: filter and show more
  var list = $("list"), more = $("more"), f = $("f"), count = $("count"), shown = 20;
  var redraw = function () {};
  if (list && more) {
    var rows = [].map.call(list.children, function (li) { return { li: li, text: norm(li.querySelector("b").textContent + " " + li.querySelector(".a").textContent), type: li.querySelector(".x").textContent }; });
    var pills = [].slice.call(document.querySelectorAll(".pill"));
    list.classList.add("open");
    var draw = function () {
      var t = norm(f.value), on = pills.filter(function (p) { return p.getAttribute("aria-pressed") === "true"; })[0], hit = 0;
      rows.forEach(function (r) {
        var ok = (!t || r.text.indexOf(t) >= 0) && (!on || r.type.indexOf(on.dataset.type) >= 0);
        if (ok) hit++;
        r.li.classList.toggle("off", !ok || hit > shown);
        r.li.classList.toggle("miss", !ok);
      });
      more.hidden = hit <= shown;
      count.textContent = t || on ? (hit ? hit + (hit === 1 ? " match" : " matches") : "No matches. Try less text.") : "";
    };
    f.addEventListener("input", function () { shown = 20; draw(); });
    more.addEventListener("click", function () {
      var first = shown; shown += 20; draw();
      var vis = rows.filter(function (r) { return !r.li.classList.contains("off"); });
      if (vis[first]) { var a = vis[first].li.querySelector("a"); if (a) a.focus({ preventScroll: true }); }
    });
    pills.forEach(function (p) {
      p.addEventListener("click", function () {
        var was = p.getAttribute("aria-pressed") === "true";
        pills.forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        p.setAttribute("aria-pressed", String(!was)); shown = 20; draw();
      });
    });
    var fromHash = function () {
      var m = location.hash.match(/^#zip-(\d{5})$/);
      if (m) { f.value = m[1]; shown = 20; draw(); f.scrollIntoView({ block: "center" }); }
    };
    window.addEventListener("hashchange", fromHash);
    draw(); fromHash();
    redraw = function () { shown = 20; rows.sort(function (a, b) { return a.li.km - b.li.km; }); draw(); };
  }

  // Map: loaded only when it comes into view. Numbered pins for the stations on screen, dots for the rest.
  var box = $("map"), near = $("near");
  function far(a, b) {
    var k = Math.PI / 180, x = (b[1] - a[1]) * k * Math.cos((a[0] + b[0]) / 2 * k), y = (b[0] - a[0]) * k;
    return Math.sqrt(x * x + y * y) * 3959; // miles
  }
  function at(li) { return li.dataset.p ? li.dataset.p.split(",").map(Number) : null; }
  function add(tag, a) { var x = document.createElement(tag); Object.keys(a).forEach(function (k) { x[k] = a[k]; }); document.head.appendChild(x); return x; }
  function start() {
    var L = window.L, items = [].slice.call(document.querySelectorAll(".stations li[data-p]"));
    var map = L.map(box, { scrollWheelZoom: false, preferCanvas: true });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map);
    var pins = L.layerGroup().addTo(map), wait;
    function card(li) {
      var d = el("div"), go = li.querySelector(".x a:last-child").cloneNode(true);
      d.appendChild(el("b", "", li.querySelector("b").textContent));
      d.appendChild(el("span", "", li.querySelector(".a").textContent));
      d.appendChild(go);
      return d;
    }
    function draw(fit) {
      pins.clearLayers();
      var seen = [], all = [];
      items.forEach(function (li) {
        var p = at(li);
        if (li.classList.contains("miss")) return;
        all.push(p);
        if (li.classList.contains("off")) { L.circleMarker(p, { radius: 5, color: "#1C1B19", weight: 1, fillColor: "#FFD23F", fillOpacity: 1 }).bindPopup(function () { return card(li); }).addTo(pins); return; }
        seen.push(p);
        L.marker(p, { icon: L.divIcon({ className: "pin", html: li.querySelector(".n").textContent, iconSize: [30, 30] }), title: li.querySelector("b").textContent, alt: li.querySelector("b").textContent, zIndexOffset: 500 }).bindPopup(function () { return card(li); }).addTo(pins);
      });
      if (fit && all.length) map.fitBounds(near.me ? seen.concat([near.me]) : all, { padding: [28, 28], maxZoom: 15 });
      if (near.me) L.circleMarker(near.me, { radius: 8, color: "#fff", weight: 3, fillColor: "#1769C2", fillOpacity: 1 }).bindPopup("You are here").addTo(pins);
    }
    draw(true);
    box.draw = draw;
    new MutationObserver(function () { clearTimeout(wait); wait = setTimeout(function () { draw(true); }, 120); }).observe(list, { subtree: true, attributes: true, attributeFilter: ["class"] });
  }
  if (box) {
    var load = function () {
      load = function () {};
      add("link", { rel: "stylesheet", href: "/leaflet/leaflet.css" });
      add("script", { src: "/leaflet/leaflet.js", onload: start, onerror: function () { box.hidden = true; } });
    };
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); load(); } }, { rootMargin: "150px" }).observe(box); else load();
    if (!navigator.geolocation) near.hidden = true;
    near.addEventListener("click", function () {
      near.textContent = "Finding you\u2026";
      navigator.geolocation.getCurrentPosition(function (g) {
        near.me = [g.coords.latitude, g.coords.longitude];
        near.textContent = "Sorted by distance";
        var lis = [].slice.call(list.children);
        lis.forEach(function (li) {
          var p = at(li), old = li.querySelector(".mi");
          li.km = p ? far(near.me, p) : 1e9;
          if (old) old.remove();
          if (p) li.querySelector("div").insertBefore(el("span", "mi", (li.km < 10 ? li.km.toFixed(1) : Math.round(li.km)) + " miles away"), li.querySelector(".x"));
        });
        lis.sort(function (a, b) { return a.km - b.km; }).forEach(function (li, i) { list.appendChild(li); li.querySelector(".n").textContent = i + 1; });
        redraw();
        if (box.draw) box.draw(true); else load();
      }, function () { near.textContent = "We couldn't get your location"; }, { timeout: 10000, maximumAge: 300000 });
    });
  }
})();
