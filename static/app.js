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
  var STATE = {};
  "al alabama,ak alaska,az arizona,ar arkansas,ca california,co colorado,ct connecticut,de delaware,dc washington dc,fl florida,ga georgia,hi hawaii,id idaho,il illinois,in indiana,ia iowa,ks kansas,ky kentucky,la louisiana,me maine,md maryland,ma massachusetts,mi michigan,mn minnesota,ms mississippi,mo missouri,mt montana,ne nebraska,nv nevada,nh new hampshire,nj new jersey,nm new mexico,ny new york,nc north carolina,nd north dakota,oh ohio,ok oklahoma,or oregon,pa pennsylvania,ri rhode island,sc south carolina,sd south dakota,tn tennessee,tx texas,ut utah,vt vermont,va virginia,wa washington,wv west virginia,wi wisconsin,wy wyoming".split(",").forEach(function (x) { STATE[x.slice(3)] = x.slice(0, 2); });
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
  // "smog check in San Jose near me" is a search for San Jose.
  function place(text) {
    return norm(norm(text).replace(/\b(near me|nearby|(vehicle|car|auto|state|safety|smog|emissions?) (inspections?|tests?|testing|checks?)|inspections?|emissions?|testing|smog|stations)\b/g, " ")).replace(/^(in|near|for) /, "");
  }
  function base(p) { return norm(p[0].split(",")[0]); }
  function names(p) { // "houston tx" and "houston texas"
    var state = p[1].split("/")[1].replace(/-/g, " ");
    if (p[3]) return [norm(p[0]), norm(p[0]) + " " + p[3].slice(-2).toLowerCase(), norm(p[0]) + " " + state];
    return p[0].indexOf(",") < 0 ? [norm(p[0])].concat(STATE[norm(p[0])] || []) : [norm(p[0]), base(p) + " " + state];
  }
  function starts(p, t) { return names(p).some(function (x) { return x.indexOf(t) === 0; }); }
  function same(p, t) { return base(p) === t || names(p).indexOf(t) >= 0; }
  function towns(t) { // towns without a page of their own: answered through one of their ZIP codes
    if (t.length < 3 || !/^[a-z]/.test(t)) return Promise.resolve([]);
    return get("/data/place/" + t[0] + ".json").then(function (all) {
      return all.map(function (p) { return [p[0], CHECK + "#" + p[1], 0]; });
    }).catch(function () { return []; });
  }
  function find(text) {
    var t = place(text);
    if (!t) return Promise.resolve([]);
    return Promise.all([get("/data/search.json"), towns(t)]).then(function (got) {
      var a = [], b = [], nick = [], have = {};
      got[0].forEach(function (p) {
        var to = p[3] ? [p[3], p[1], 0] : p;
        if (names(p).indexOf(t) >= 0 && (p[3] || t.length === 2)) { nick.push(to); have[to[0]] = 1; }
      });
      got[0].forEach(function (p) {
        var to = p[3] ? [p[3], p[1], 0] : p;
        if (have[to[0]]) return;
        if (starts(p, t)) { a.push(to); have[to[0]] = 1; } else if (norm(p[0]).indexOf(" " + t) > 0) { b.push(to); have[to[0]] = 1; }
      });
      var full = t.match(/^(.+) ([a-z]{2}|[a-z]{4,}|(?:new|north|south|west|rhode) [a-z]+)$/), st = full && STATE[full[2]];
      var c = got[1].filter(function (p) { var x = norm(p[0]); return !have[p[0]] && (x.indexOf(t) === 0 || (st && x === full[1] + " " + st)); });
      var top = function (p) { return same(p, t) ? 1 : 0; };
      var r = a.concat(c).map(function (p, i) { return [p, i]; }).sort(function (x, y) { return top(y[0]) - top(x[0]) || x[1] - y[1]; }).map(function (x) { return x[0]; }).concat(b);
      r = nick.concat(r).slice(0, 7);
      r.nick = nick.length;
      return r;
    });
  }
  function off(a, b, max) { // letters that differ, for typing slips
    if (Math.abs(a.length - b.length) > max) return 9;
    var row = [], i, j;
    for (j = 0; j <= b.length; j++) row[j] = j;
    for (i = 1; i <= a.length; i++) {
      var prev = row[0]; row[0] = i;
      for (j = 1; j <= b.length; j++) { var keep = row[j]; row[j] = Math.min(row[j] + 1, row[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1)); prev = keep; }
    }
    return row[b.length];
  }
  function guess(text) {
    var t = place(text), max = t.length > 6 ? 2 : 1;
    if (t.length < 4) return Promise.resolve([]);
    return get("/data/search.json").then(function (all) {
      return all.filter(function (p) { return !p[3]; }).map(function (p) { return [Math.min(off(t, base(p), max), off(t, norm(p[0]), max)), p]; }).filter(function (x) { return x[0] <= max; })
        .sort(function (x, y) { return x[0] - y[0] || y[1][2] - x[1][2]; }).slice(0, 5).map(function (x) { return x[1]; });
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
      var text = q.value.trim(), zip = (text.match(/\b\d{5}\b/g) || []).slice(-1); // the last one: a street number can have five digits too
      if (zip.length) { close(); q.blur(); goZip(zip[0]); return; }
      if (cur >= 0) { location.href = picks[cur][1]; return; }
      if (!text) { q.focus(); return; }
      find(text).then(function (r) {
        var t = place(text), hit = r.nick ? r.slice(0, r.nick) : r.filter(function (p) { return same(p, t); });
        if (!t) { location.href = CHECK; return; }
        if (!hit.length) hit = r;
        if (hit.length === 1 && hit[0][1].indexOf(CHECK) === 0) return guess(text).then(function (g) { // Huston, KY, or Houston with a slip?
          g = g.filter(function (p) { return p[2] >= 100 && p[0] !== hit[0][0]; });
          if (g.length) { show(g.concat(hit)); q.focus(); } else location.href = hit[0][1];
        });
        // Go straight there when it's clear which one. "Springfield" is many towns: let the person choose.
        if (hit.length === 1 || (hit.length && (norm(hit[0][0]) === t || (hit[0][2] >= 100 && hit[0][2] > 5 * hit[1][2])))) { location.href = hit[0][1]; return; }
        if (hit.length) { show(hit); q.focus(); return; }
        return guess(text).then(function (g) {
          if (g.length) { show(g); q.focus(); } else goZip("?" + encodeURIComponent(text));
        });
      }).catch(function () { location.href = "/states/"; });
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
  function far(a, b) {
    var k = Math.PI / 180, x = (b[1] - a[1]) * k * Math.cos((a[0] + b[0]) / 2 * k), y = (b[0] - a[0]) * k;
    return Math.sqrt(x * x + y * y) * 3959; // miles
  }
  function miles(d) { return d < 0.1 ? "Less than 0.1 miles" : (d < 10 ? d.toFixed(1) : Math.round(d)) + " miles"; }
  // The middle of a ZIP code and the stations closest to it, worked out when the site is built.
  function middle(z) {
    return get("/data/near/" + z.slice(0, 3) + ".json").then(function (d) {
      var m = d.z[z];
      return m ? { at: m.slice(0, 2), near: m.slice(2).map(function (i) { return d.s[i]; }) } : null;
    });
  }
  function station(r, i, d, st) {
    var li = el("li"), n = el("span", "n", String(i)), box = el("div"), x = el("span", "x"), a;
    n.setAttribute("aria-hidden", "true");
    box.appendChild(el("b", "", r[0]));
    box.appendChild(el("span", "a", (r[1] + ", " + r[2] + " " + r[3]).trim()));
    if (r[6]) box.appendChild(el("span", "h", r[6]));
    box.appendChild(el("span", "mi", r[9] ? "About " + Math.max(1, Math.round(d)) + (d < 1.5 ? " mile" : " miles") : miles(d)));
    if (r[4]) { a = el("a", "", r[4]); a.href = "tel:+1" + r[4].replace(/\D/g, ""); x.appendChild(a); }
    if (r[5]) x.appendChild(el("span", "", r[5]));
    a = el("a", "", "Directions"); a.rel = "noopener nofollow";
    a.appendChild(el("span", "sr", " to " + r[0]));
    a.href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(r[0] + ", " + r[1] + ", " + r[2] + ", " + st + " " + r[3]);
    x.appendChild(a); box.appendChild(x); li.appendChild(n); li.appendChild(box);
    return li;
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
        if (d.t[c[4]]) { var fee = el("p", "fee", " " + d.t[c[4]]); fee.insertBefore(el("b", "", "Cost"), fee.firstChild); t.appendChild(fee); }
        box.appendChild(t); out.appendChild(box);
      });
      var next = el("div", "next");
      p[2].forEach(function (l, i) { var a = el("a", i ? "btn" : "btn y", l[0]); a.href = l[1] + (i || l[1].indexOf("#") > 0 ? "" : "#zip-" + h); next.appendChild(a); });
      out.appendChild(next);
      middle(h).then(function (m) {
        if (!m || !m.near.length || q.value !== h) return;
        var ol = el("ol", "stations");
        out.insertBefore(el("h2", "", "Closest stations to " + h), next);
        m.near.forEach(function (r, i) { ol.appendChild(station(r, i + 1, far(m.at, [r[7], r[8]]), p[0].slice(-2))); });
        out.insertBefore(ol, next);
        out.insertBefore(el("p", "src", "From the official list. Miles are in a straight line from the middle of " + h + ". Call ahead: hours and services change."), next);
      }).catch(function () {});
    }).catch(function () { say("The checker didn't load. Check your connection, or pick your state below."); });
  }
  if (out) { window.addEventListener("hashchange", check); check(); }

  // Station list: filter, closest first, show more
  var list = $("list"), more = $("more"), f = $("f"), near = $("near"), count = $("count"), box = $("map"), shown = 20, asked = 0;
  if (list) {
    var rows = [].map.call(list.children, function (li, i) { return { li: li, i: i, text: norm(li.querySelector("b").textContent + " " + li.querySelector(".a").textContent), type: li.querySelector(".x").textContent }; });
    var pills = [].slice.call(document.querySelectorAll(".pill")), from = null; // from: { at: [lat, lon], zip: "77002" or "" for the person's own spot }
    list.classList.add("open");
    var draw = function () {
      var t = f && !from ? norm(f.value) : "", on = pills.filter(function (p) { return p.getAttribute("aria-pressed") === "true"; })[0], hit = 0;
      rows.forEach(function (r) {
        var ok = (!t || r.text.indexOf(t) >= 0) && (!on || r.type.indexOf(on.dataset.type) >= 0);
        if (ok) r.li.querySelector(".n").textContent = ++hit; // the first one on screen is always 1, and its pin says the same
        r.li.classList.toggle("off", !ok || hit > shown);
        r.li.classList.toggle("miss", !ok);
      });
      if (more) more.hidden = hit <= shown;
      if (count) count.textContent = t || on ? (hit ? hit + (hit === 1 ? " match" : " matches") : "No matches. Try your ZIP code, or less text.") : from ? "Closest to " + (from.zip || "you") + " first" : "";
    };
    var sort = function (to) {
      from = to; shown = 20;
      rows.forEach(function (r) {
        var p = at(r.li), about = r.li.dataset.z, old = r.li.querySelector(".mi");
        r.km = !to ? r.i : p ? far(to.at, p) : about ? far(to.at, about.split(",").map(Number)) : 1e9;
        if (old) old.remove();
        if (to && p) r.li.querySelector("div").insertBefore(el("span", "mi", miles(r.km)), r.li.querySelector(".x"));
      });
      rows.sort(function (a, b) { return a.km - b.km || a.i - b.i; }).forEach(function (r) { list.appendChild(r.li); });
      if (near) near.textContent = to && !to.zip ? "Closest to you first" : "Closest to me";
      draw();
      if (box && box.draw) box.draw();
    };
    // A ZIP code in the box means "closest to here", not "only this ZIP".
    var byZip = function (z, scroll) {
      var mine = ++asked;
      return middle(z).catch(function () { return null; }).then(function (m) {
        if (mine !== asked) return;
        if (!m) { if (from) sort(null); else draw(); return; }
        if (f) f.value = z;
        sort({ at: m.at, zip: z });
        if (rows[0].km > 60 && count) count.textContent = z + " is far from here. Try it in the search at the top.";
        if (scroll) (f || list).scrollIntoView({ block: f ? "center" : "start" });
      });
    };
    if (f) f.addEventListener("input", function () {
      var z = f.value.trim(); shown = 20; asked++;
      if (/^\d{5}$/.test(z)) byZip(z); else if (from) sort(null); else draw();
    });
    if (more) more.addEventListener("click", function () {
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
    if (near) near.addEventListener("click", function () {
      near.textContent = "Finding you\u2026";
      where(function (me) { asked++; if (f) f.value = ""; sort({ at: me, zip: "" }); }, function () { near.textContent = "Closest to me"; count.textContent = "We couldn't get your location." + (f ? " Type your ZIP instead." : ""); });
    });
    var fromHash = function () {
      var m = location.hash.match(/^#zip-(\d{5})$/);
      if (m) byZip(m[1], true);
    };
    window.addEventListener("hashchange", fromHash);
    draw(); fromHash();
  }

  // The person's own spot. Used on the device only.
  function where(ok, no) {
    if (!navigator.geolocation) { no(); return; }
    navigator.geolocation.getCurrentPosition(function (g) { ok([g.coords.latitude, g.coords.longitude]); }, no, { timeout: 10000, maximumAge: 300000 });
  }
  var locate = $("locate"), note = $("where");
  if (locate && navigator.geolocation) {
    locate.hidden = false;
    locate.addEventListener("click", function () {
      locate.textContent = "Finding you\u2026";
      var sorry = function (t) { locate.textContent = "Use my location"; note.textContent = t; };
      where(function (me) {
        get("/data/middles.json").then(function (all) {
          var best = null, d = 1e9;
          all.forEach(function (z) { var x = far(me, [z[1], z[2]]); if (x < d) { d = x; best = z[0]; } });
          if (d > 60) sorry("You seem to be outside the U.S. Type the ZIP code instead."); else { sorry(""); goZip(best); }
        }).catch(function () { sorry("That didn't load. Type your ZIP code instead."); });
      }, function () { sorry("We couldn't get your location. Type your ZIP code instead."); });
    });
  }

  // Phone menu
  var burger = $("burger");
  if (burger) burger.addEventListener("click", function () {
    burger.setAttribute("aria-expanded", String(document.querySelector(".top").classList.toggle("open")));
  });

  // Map: loaded only when it comes into view. Numbered pins for the stations on screen, dots for the rest.
  function at(li) { return li.dataset.p ? li.dataset.p.split(",").map(Number) : null; }
  function add(tag, a) { var x = document.createElement(tag); Object.keys(a).forEach(function (k) { x[k] = a[k]; }); document.head.appendChild(x); return x; }
  function start() {
    var L = window.L, items = [].slice.call(document.querySelectorAll(".stations li[data-p]"));
    var touch = window.matchMedia && matchMedia("(pointer: coarse)").matches;
    var map = L.map(box, { scrollWheelZoom: false, preferCanvas: true, dragging: !touch });
    if (touch) map.once("click", function () { map.dragging.enable(); }); // until it's tapped, a finger on the map scrolls the page
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map);
    var pins = L.layerGroup().addTo(map), wait;
    function card(li) {
      var d = el("div"), go = li.querySelector(".x a:last-child").cloneNode(true);
      d.appendChild(el("b", "", li.querySelector("b").textContent));
      d.appendChild(el("span", "", li.querySelector(".a").textContent));
      d.appendChild(go);
      return d;
    }
    function pinsFor(fit) {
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
      if (fit && all.length) map.fitBounds(from ? seen.concat([from.at]) : all, { padding: [28, 28], maxZoom: 15 });
      if (from && !from.zip) L.circleMarker(from.at, { radius: 8, color: "#fff", weight: 3, fillColor: "#1769C2", fillOpacity: 1 }).bindPopup("You are here").addTo(pins);
    }
    pinsFor(true);
    box.draw = function () { pinsFor(true); };
    new MutationObserver(function () { clearTimeout(wait); wait = setTimeout(function () { pinsFor(true); }, 120); }).observe(list, { subtree: true, attributes: true, attributeFilter: ["class"] });
  }
  if (box) {
    var load = function () {
      load = function () {};
      add("link", { rel: "stylesheet", href: "/leaflet/leaflet.css" });
      add("script", { src: "/leaflet/leaflet.js", onload: start, onerror: function () { box.hidden = true; } });
    };
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); load(); } }, { rootMargin: "150px" }).observe(box); else load();
  }
})();
