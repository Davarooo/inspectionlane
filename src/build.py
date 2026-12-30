"""Build inspectionlane.com into dist/. Standard library only: python src/build.py"""
import hashlib
import html
import json
import math
import os
import re
import shutil
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import geo
import local
import study
from codes import CODES, RULES, RULES_DATE
from guides import EPA_W, GUIDES, OHR
from none_facts import FACTS as NONE_FACTS, READ_ON
from places import FULL_COUNTY, BOROUGH, LISTS, METROS, MIN_CITY, NETWORK, NOUN, NYMA, NY_FULL, PARTNER, TERM, cname, cost, km, load, price, slug, state_url, tidy, verdict
from states import BY, CHECKED, NONE, NONE_SRC, STATES

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE = "https://inspectionlane.com"
NAME = "Inspection Lane"
EMAIL = "calendars261@gmail.com"
MAKER = "the Inspection Lane team"  # who signs the site on /about/
ADS_ENABLED = False  # turn on only after AdSense approves the site
ADSENSE = "pub-1997024368338369"
CLOUDFLARE = "8042707b3f194eb39e8e027441008130"  # public token of Cloudflare Web Analytics; empty = visits are not measured
INDEXNOW = "3e31deaf075244f19618105730337152"
SHOWN = 20
BIG = 100  # from this many stations on, a city page folds its ZIP codes
TODAY = date.today().isoformat()
YEAR = 2027  # the year in the titles: raise it each January, after reading the rules of each state again
# Pages with their own local data go live in batches, to watch Search Console between one and the next: 1 = pages Google hadn't shown yet,
# 2 = pages with impressions, 3 = pages with clicks and all of New York. Pages in no list of data/waves.json are batch 1. 0 puts every page back as it was.
WAVE = int(os.environ.get("WAVE", 3))
LAST_YEAR = set()  # states whose titles stay one year behind until an official page confirms the new year


def year(st=""):
    return YEAR - 1 if st in LAST_YEAR else YEAR


def day(iso):
    d = date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}"


CHECKED_H = day(CHECKED)
READ = json.loads((ROOT / "data" / "checked.json").read_text())  # when each station list was last read
GRID = "AK 1 1,ME 11 1,WI 6 2,VT 10 2,NH 11 2,WA 1 3,ID 2 3,MT 3 3,ND 4 3,MN 5 3,IL 6 3,MI 7 3,NY 9 3,MA 10 3,OR 1 4,NV 2 4,WY 3 4,SD 4 4,IA 5 4,IN 6 4,OH 7 4,PA 8 4,NJ 9 4,CT 10 4,RI 11 4,CA 1 5,UT 2 5,CO 3 5,NE 4 5,MO 5 5,KY 6 5,WV 7 5,VA 8 5,MD 9 5,DE 10 5,AZ 2 6,NM 3 6,KS 4 6,AR 5 6,TN 6 6,NC 7 6,SC 8 6,DC 9 6,OK 4 7,LA 5 7,MS 6 7,AL 7 7,GA 8 7,HI 1 8,TX 4 8,FL 9 8"
POPULAR = [("TX", "Houston"), ("CA", "Los Angeles"), ("NY", "Brooklyn"), ("GA", "Atlanta"), ("TX", "Dallas"), ("IL", "Chicago"), ("AZ", "Phoenix"), ("CO", "Denver"),
           ("TX", "San Antonio"), ("NV", "Las Vegas"), ("PA", "Philadelphia"), ("CA", "San Diego"), ("TX", "Austin"), ("NC", "Charlotte"), ("CA", "San Jose"), ("UT", "Salt Lake City")]
LOGO = ('<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><rect x="2" y="2" width="30" height="30" rx="9" fill="#1C1B19"/><path d="M8.5 22A8.5 8.5 0 0 1 25.5 22" stroke="#FFD23F" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
        '<path d="M17 22L22 14.5" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><circle cx="17" cy="22" r="2.4" fill="#fff"/></svg>')
SITUATIONS = [
    ("My registration is due", "See if you need a test first", "y", "M7 3h10v18H7zM10 8h4M10 12h4M10 16h2", "/do-i-need-an-emissions-test/"),
    ("I failed my test", "Retests, repairs and waivers", "r", "M12 3l9 16H3zM12 10v4M12 17v.5", "/failed-emissions-test/"),
    ("I just moved here", "Deadlines for new residents", "b", "M3 11l9-7 9 7v9H3zM9 20v-6h6v6", "/moving-to-a-new-state/"),
    ("My check engine light is on", "Why it fails you and what to do", "r", "M5 9h3l2-3h4l2 3h3v8H5zM9 13h6", "/check-engine-light/"),
    ("I drive an electric car", "You're likely exempt, with small print", "b", "M13 2L5 14h6l-1 8 8-12h-6z", "/electric-cars/"),
    ("I want to know the price", "Fees and maximums in every state", "y", "M12 3v18M16.5 7.5C15.5 6 14 5.5 12 5.5c-2.500 0-4.500 1-4.500 3.200s2 2.800 4.500 3.300 4.500 1.100 4.500 3.300-2 3.200-4.500 3.200c-2 0-3.500-.5-4.500-2", "/emissions-test-cost/"),
]
ILLUSTRATION = (ROOT / "src" / "station.svg").read_text(encoding="utf-8").strip()

zips, stations, cities, counties = load()
NEIGHBOR_COUNTIES = json.loads((ROOT / "data" / "neighbors.json").read_text(encoding="utf-8"))
BEACON = f"""<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{CLOUDFLARE}"}}'></script>\n""" if CLOUDFLARE else ""
WAVES = {u: int(w) for w, us in json.loads((ROOT / "data" / "waves.json").read_text(encoding="utf-8")).items() for u in us}
pages = {}  # url -> (html, index?)


def renewed(url):
    return WAVES.get(url, 1) <= WAVE


def e(s):
    return html.escape(str(s), quote=True)


def n(x):
    return f"{x:,}"


def plural(x, word):
    return f"{n(x)} {word}{'' if x == 1 else 's'}"


def ad(kind="wide"):
    if not ADS_ENABLED:
        return ""
    return f'<div class="ad {kind}"><ins class="adsbygoogle" data-ad-client="ca-{ADSENSE}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}})</script></div>'


def link(url, text, cls=""):
    ext = ' rel="noopener"' if url.startswith("http") else ""
    return f'<a href="{e(url)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{ext}>{e(text)}</a>'


def ul(items, cls=""):
    return f'<ul{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>" if items else ""


SEARCH = '<span class="long">Search</span><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 20.5l-5-5M17.5 10.5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/></svg>'


def search(big=False):
    label = "Where's your car registered?" if big else "City, county or ZIP"
    return (f'<form class="search{" big" if big else ""}" action="/do-i-need-an-emissions-test/" role="search"><label for="q">{label}</label>'
            f'<input id="q" name="q" autocomplete="off" placeholder="{"ZIP code, city or county" if big else label}" role="combobox" aria-expanded="false" aria-controls="sug" aria-autocomplete="list">'
            f'<button>{"Show me" if big else SEARCH}</button><ul id="sug" role="listbox" aria-label="Suggestions" hidden></ul></form>')


def site_data():
    """This module, for geo.py."""
    return SimpleNamespace(**globals())


def page(url, title, desc, body, crumbs=(), hero="", index=True, image="/og.png", ld_more=""):
    assert url not in pages, url
    trail = [("/", "Home"), *crumbs]
    nav = ""
    ld = ""
    if crumbs:
        nav = '<nav class="crumbs" aria-label="Breadcrumb">' + "<span aria-hidden=\"true\">›</span>".join(link(u, t) if u else f"<span>{e(t)}</span>" for u, t in trail) + "</nav>"
        items = [{"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + (u or url)} for i, (u, t) in enumerate(trail)]
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}) + "</script>"
    ld += ld_more
    ads = f'<meta name="google-adsense-account" content="ca-{ADSENSE}"><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-{ADSENSE}" crossorigin="anonymous"></script>'
    full = title if NAME in title or len(title) > 48 else f"{title} | {NAME}"
    head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
{'' if index else '<meta name="robots" content="noindex">'}<link rel="canonical" href="{SITE}{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}{url}"><meta property="og:image" content="{SITE}{image}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png">
<link rel="preload" href="/fonts/schibsted-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v={ASSET}"><script>document.documentElement.className="js"</script><script src="/app.js?v={ASSET}" defer></script>
{ads}{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""
    brand = f'<a class="brand" href="/">{LOGO}{NAME}</a>'
    menu = ('<nav class="menu" id="menu" aria-label="Main"><a href="/do-i-need-an-emissions-test/">Do I need a test?</a><a href="/states/">Rules by state</a><a href="/guides/">Help</a><a class="btn" href="/for-stations/">For stations</a></nav>')
    header = f'<header class="top{" home" if hero else ""}"><div class="bar">{brand}{"" if hero else search() + BURGER}{menu}</div>{hero}</header>'
    foot = f"""<footer><div class="wrap"><b>{NAME}</b><span>Independent guide. Not a government site.</span><a href="/states/">Rules by state</a><a href="/guides/">Help</a><a href="/methodology/">Our sources</a><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/data-terms/">Data terms</a><a href="/privacy/">Privacy</a><a href="/for-stations/">For stations</a></div></footer>
{BEACON}</body>
</html>
"""
    pages[url] = (head + header + f'<main id="main" class="wrap">{nav}{body}</main>' + foot, index)


BURGER = '<button type="button" id="burger" class="burger" aria-expanded="false" aria-controls="menu"><span class="sr">Menu</span><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>'
LOCATE = '<button type="button" id="locate" class="near" hidden>Use my location</button>'


ICON = {"yes": '<path d="M12 20.5l5 5 11-11"/>', "part": '<path d="M20 11v11M20 28v.5"/>', "no": '<path d="M13 13l14 14M27 13L13 27"/>'}


# Virginia State Police, Safety Division: vsp.virginia.gov/bfo/find-a-safety-office/ (read Dec 22, 2026)
VA_OFFICES = [("Richmond", "(804) 743-2217"), ("Culpeper", "(540) 829-7414"), ("Amherst", "(434) 946-7676"), ("Wytheville", "(276) 228-6220"), ("Waverly", "(804) 834-2368"), ("Roanoke (Salem)", "(540) 387-5437"), ("Fairfax", "(703) 803-2631")]


def va_safety():
    """Virginia has about 4,200 safety stations and says itself that no list of them is online, so this explains how to find one."""
    calls = "".join(f'<dt>{e(a)}</dt><dd><a href="tel:+1{re.sub("[^0-9]", "", t)}">{t}</a></dd>' for a, t in VA_OFFICES)
    return ('<section id="safety-stations"><h2>Where to get the safety inspection</h2>'
            "<p>Virginia has about 4,200 safety inspection stations, but the State Police says no list of them is available online. The stations on this page are the emissions ones in Northern Virginia. For the safety inspection:</p>"
            "<ul><li>Try a new car dealership. Generally, all of them do inspections.</li><li>Look for a garage with a large white sign with blue lettering. It marks an official inspection station.</li>"
            "<li>Still stuck? Call the nearest State Police safety office.</li></ul>"
            f'<dl class="facts">{calls}</dl><p class="src">From {link("https://vsp.virginia.gov/bfo/find-a-safety-office/", "Virginia State Police")} · checked Dec 22, 2026</p></section>')


def fee_line(fee):
    return f'<p class="fee"><b>Cost</b> {e(fee.rstrip(".") + ".")}</p>' if fee else ""


def answer(st, county=None, more=None, text=None, fee=None):
    v, head, said = verdict(st, county)
    fee = "" if v == "no" else price(st, county or "") if fee is None else fee
    text = said if text is None else text
    src = BY[st]["src"][0] if st in BY else NONE_SRC
    m = f" {link(*more)}" if more else ""
    return (f'<div class="answer {v}"><svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="#1C1B19"/><g fill="none" stroke="#FFD23F" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">{ICON[v]}</g></svg>'
            f'<div><b class="v">{e(head)}</b><p>{e(text)}{m}</p>{fee_line(fee)}<p class="src">From {link(src[1], src[0])} · checked {day(BY[st]["checked"]) if st in BY else CHECKED_H}</p></div></div>')


def row(i, r, st, show_city=False, away=""):
    line = f"{r['address']}, {r['city']}, {st} {r['zip']}".strip()
    where = f"{r['address']}, {r['city']} {r['zip']}" if show_city else f"{r['address']} {r['zip']}"
    q = re.sub(r"\s+", "+", re.sub(r"[^\w\s,.-]", " ", f"{r['name']}, {line}").strip())
    bits = [f'<a href="tel:+1{re.sub(r"[^0-9]", "", r["phone"])}">{e(r["phone"])}</a>' if r["phone"] else "", f"<span>{e(r['type'])}</span>" if r["type"] else "",
            f'<a href="https://www.google.com/maps/search/?api=1&amp;query={e(q)}" rel="noopener nofollow">Directions<span class="sr"> to {e(r["name"])}</span></a>']
    hours = f'<span class="h">{e(r["hours"])}</span>' if r["hours"] else ""
    mid = zips[r["zip"]][3:] if not r["pos"] and r["zip"] in zips else None  # no exact spot: good enough to sort by, not to show
    at = f' data-p="{r["pos"][0]},{r["pos"][1]}"' if r["pos"] else f' data-z="{mid[0]},{mid[1]}"' if mid else ""
    return f'<li{at}><span class="n" aria-hidden="true">{i}</span><div><b>{e(r["name"])}</b><span class="a">{e(where.strip())}{f" · {away} away" if away else ""}</span>{hours}<span class="x">{"".join(b for b in bits if b)}</span></div></li>'


def station_list(rows, st, show_city=False):
    types = Counter(t for r in rows if r["type"] for t in r["type"].split(", "))
    placed = sum(bool(r["pos"]) for r in rows)
    long = len(rows) > SHOWN
    pills = "".join(f'<button type="button" class="pill" data-type="{e(t)}" aria-pressed="false">{e(t)} <span>{n(c)}</span></button>' for t, c in types.most_common(3) if c < len(rows)) if long else ""
    box = '<label class="sr" for="f">Your ZIP code, or a street or station name</label><input id="f" type="search" placeholder="ZIP, street or name">' if long else ""
    near = '<button type="button" id="near" class="near">Closest to me</button>' if placed and len(rows) > 1 else ""
    bar = f'<div class="filters">{box}{near}{pills}<span id="count" role="status"></span></div>' if box or near else ""
    lst = "".join(row(i + 1, r, st, show_city) for i, r in enumerate(rows))
    note = "" if placed == len(rows) else f" {n(placed)} of {n(len(rows))} stations are on the map. We couldn't place the rest exactly: go by the address."
    chart = f'<div class="mapbox"><div id="map" role="region" aria-label="Map of the stations in this list"></div><p class="src" id="mapnote">Pin numbers match the list.{note}</p></div>' if placed else ""
    button = f'<button type="button" id="more" class="wide">Show {SHOWN} more stations</button>' if len(rows) > SHOWN else ""
    src = LISTS[st]
    return f'{bar}<div class="{"withmap" if chart else "nomap"}">{chart}<div><ol class="stations" id="list">{lst}</ol>{button}</div></div><p class="src">List from {link(src[1], src[0])}, checked {day(READ[st])}. {e(src[2])} {"Call ahead: hours and services change." if st in NETWORK or st == "DC" else "Call ahead: fees change." if any(r["hours"].startswith("Test fee") for r in rows) else "The state doesn't publish each shop's price, so ask when you call."}</p>'


def know(st, where, county=""):
    """Short cards built only from fields the official pages filled in."""
    s = BY[st]
    u = state_url(st)
    cards = [("What it costs", cost(st, county), u + "#cost"), ("Who is exempt", "; ".join(s["exempt"][:2]), u + "#exempt"), ("What to bring", ". ".join(x.rstrip(".") for x in s["bring"][:2]), u + "#bring"), ("If you fail", s["fail"][0] if s["fail"] else "", u + "#fail"),
             ("Check engine light on?", "Fix it first. On cars that get the plug-in test, a light that stays on is a fail." if s["kind"] != "safety" else "", "/check-engine-light/"),
             ("Electric or diesel?", " ".join(x for x in ("Electric: " + s["ev"] if s["ev"] else "", "Diesel: " + s["diesel"] if s["diesel"] else "") if x), u + "#types"),
             ("New here, or just bought the car?", s["new"][0] if s["new"] else "", u + "#new"), ("How often", s["freq"], u + "#often")]
    body = "".join(f'<a href="{a}"><b>{e(t)}</b><span>{e(d.rstrip(".") + ".")}</span></a>' for t, d, a in cards if d)
    return f'<section><h2>Good to know in {e(where)}</h2><div class="cards">{body}</div></section>'


def know_short(st, where, county):
    """The two answers people look for on the spot. The rest is one tap away on the state page."""
    s = BY[st]
    u = state_url(st)
    skip = s["kind"] == "both" and s["counties"] and county not in s["counties"]  # only the safety part applies here
    exempt, fail = ([x for x in s[k] if not (skip and "emissions" in x.lower())] for k in ("exempt", "fail"))
    cards = [("Who is exempt", "; ".join(exempt[:2]), u + "#exempt"), ("If you fail", fail[0] if fail else "", u + "#fail")]
    body = "".join(f'<a href="{a}"><b>{e(t)}</b><span>{e(d.rstrip(".") + ".")}</span></a>' for t, d, a in cards if d)
    more = [(u + "#cost", "What it costs"), (u + "#bring", "What to bring"), (u + "#types", "Electric and diesel"), (u + "#new", "New residents")]
    has = [bool(s["cost"]), bool(s["bring"]), bool(s["ev"] or s["diesel"]), bool(s["new"])]
    return f'<section><h2>Good to know in {e(where)}</h2><div class="cards">{body}</div>{chips([m for m, ok in zip(more, has) if ok])}</section>'


def alert(st, county=""):
    show = st in BY and BY[st]["alert"] and not (st == "TX" and county not in ("", "Bexar")) and not (st == "NC" and county and county not in BY[st]["counties"])
    return f'<p class="alert"><b>What\'s changing.</b> {e(BY[st]["alert"])}</p>' if show else ""


def chips(items):
    return '<div class="chips">' + "".join(link(u, t) if u else f"<span>{e(t)}</span>" for u, t in items) + "</div>"


def nearby(c, limit=10, maxkm=60):
    if not c["pos"]:
        return []
    near = sorted((km(c["pos"], o["pos"]), o["name"], o) for o in cities.values() if o["st"] == c["st"] and o["page"] and o["pos"] and o is not c)
    return [(d, o) for d, _, o in near if d <= maxkm][:limit]


def zip_block(zc, total):
    """Links that sort the list by distance to each ZIP code. Long ones fold."""
    def zip_chips(codes):
        return chips([(f"#zip-{z}", f"{z} ({k})") for z, k in sorted(codes)])

    if len(zc) < 2 or total <= SHOWN:
        return ""
    if len(zc) > 12 and total > BIG:
        return f"{zip_chips(zc.most_common(9))}<details><summary>All {len(zc)} ZIP codes</summary>{zip_chips(zc.items())}</details>"
    return zip_chips(zc.items())


def city_page(c):
    st, name, s = c["st"], c["name"], BY[c["st"]]
    rows, total = c["rows"], len(c["rows"])
    term, county, cur = TERM.get(st, "Emissions testing"), c["county"], counties[st, c["county"]]
    near = nearby(c)
    zc = Counter(r["zip"] for r in rows if r["zip"])
    if st in NETWORK:
        extra = Counter(r["type"] for r in rows if r["type"] in PARTNER)
        own = total - extra.total()
        hours = " with official hours" if not extra and rows[0]["hours"] else ""
        parts = ([plural(own, "official station") + hours] if own else []) + [plural(k, PARTNER[t]) for t, k in extra.most_common()]
        intro = f"{' and '.join(filter(None, [', '.join(parts[:-1]), parts[-1]]))} in {name}, plus the closest ones around it."
        around = [(km(c["pos"], p), r["name"], r) for r in stations[st] if r["city"] != name and r["type"] != "Diesel only" and (p := r["pos"] or (zips[r["zip"]][3:] if r["zip"] in zips else None))] if c["pos"] else []
        others = [(d, r) for d, _, r in sorted(around, key=lambda x: x[:2])[:5] if d <= 60]
        lst = station_list(rows, st)
        if others:
            lst = lst.replace('<p class="src">', f'<h2 class="gap">Other stations near {e(name)}</h2><ol class="stations">' + "".join(row(total + i + 1, r, st, True, local.miles(d) if renewed(c["url"]) else "") for i, (d, r) in enumerate(others)) + '</ol><p class="src">', 1)
    else:
        noun = NOUN.get(st, "certified station")
        intro = f"{plural(total, noun)} on the official list"
        if len(zc) > 1:
            z, k = zc.most_common(1)[0]
            intro += f", across {len(zc)} ZIP codes." + (f" {z} has the most, with {k}." if zc.total() == total else "")
        else:
            intro += "."
        only = sum(r["type"] == "Test only" for r in rows)
        if st == "CA" and only:
            intro += f" {n(only)} {'is' if only == 1 else 'are'} test-only, so {'it doesn' if only == 1 else 'they don'}'t sell repairs."
        safe = sum(r["type"] == "Safety only" for r in rows)
        if st == "NC" and safe and county in s["counties"]:
            intro += f" {n(safe)} {'does' if safe == 1 else 'do'} the safety part only, not emissions."
        both = sum(r["type"] == "Safety and emissions" for r in rows)
        if st == "MO" and county in s["counties"]:
            intro += f" {n(both)} of them also {'tests' if both == 1 else 'test'} emissions."
        if st == "PA" and county in s["counties"]:
            intro += f" {n(both)} of them also {'tests' if both == 1 else 'test'} emissions, and you need both here."
        lst = station_list(rows, st)
    h1 = f"{term} in {name}"
    title = f"{term} in {name}, {st}: {plural(total, 'Station')} ({year(st)})"
    if st in NETWORK:
        what = "Car Inspection" if st == "DE" else "VEIP Emissions Testing" if st == "MD" else "Emissions Testing"
        title = f"{what} in {name}, {st}: {'Hours and Address' if rows[0]['hours'] else 'Stations and Rules'}"
        if extra and "Diesel only" not in extra:
            title = f"Emissions Testing in {name}, {st}: {total} Places and What They Cost"
    desc = f"{intro} Addresses, {'phones, ' if rows[0]['phone'] else ''}fees, exemptions and what to do if you fail in {name}, {s['name']}."
    by_zip = zip_block(zc, total)
    zipsec = f"<div><h3>Closest to a ZIP code</h3>{by_zip}</div>" if by_zip else ""
    if near:
        ns = [(o["url"], o["name"]) for _, o in near]
    else:
        ns = [(o["url"], o["name"]) for o in sorted(cities.values(), key=lambda o: -len(o["rows"])) if o["st"] == st and o["county"] == county and o["page"] and o is not c][:10]
    new = renewed(c["url"])
    nearsec = f"<div><h3>Nearby cities</h3>{local.nearby_list(site_data(), near) if new and near else chips(ns)}</div>" if ns else ""
    crumbs = [(state_url(st), s["name"])] + ([(cur["url"], cname(st, county))] if cur["page"] else []) + [("", name)]
    body = (f'<section class="lede"><div><h1>{e(h1)}</h1><p>{e(intro)}</p></div>{answer(st, county, (state_url(st), f"All {s["name"]} rules"))}</section>{alert(st, county)}{ad()}'
            f'<section>{lst}</section>{metro_table(*METRO_OF[st, name][2:], st) if (st, name) in METRO_OF else ""}{local.city_section(site_data(), c) + know_short(st, name, county) if new else know(st, name, county)}{f"<section class=two>{zipsec}{nearsec}</section>" if zipsec or nearsec else ""}')
    page(c["url"], title, desc[:300], body, crumbs)


# What the official pages say about timing, about testing away from home and about the office that renews the registration.
TX_STICKER, GA_FAQ, PA_OTHERS = "https://twostepsonesticker.com", "https://cleanairforce.com/frequently-asked-questions", "http://www.drivecleanpa.state.pa.us/info_non.htm"
PA_VISUAL = {"Blair", "Cambria", "Centre", "Erie", "Lackawanna", "Luzerne", "Lycoming", "Mercer"}


def county_facts(st, name, here):
    """Rows of (question, answer in HTML) for a county that tests emissions."""
    s = BY[st]
    if st == "TX":
        return [("Which vehicles", "Gasoline vehicles 2 to 24 years old registered in the county."), ("Exempt", "Electric and diesel vehicles, motorcycles, and anything newer than 2 or older than 24 years."),
                ("Cost", e(cost(st, name))), ("When", f"Every year. Pass no earlier than 90 days before your registration expires ({link(TX_STICKER, 'Two Steps, One Sticker')})."),
                ("What to bring", "Proof of insurance, and payment for the station's part of the fee."), ("If you fail", "One free retest at the same station within 15 days."),
                ("Where to renew", f"Online, by mail or at the {link(f'https://www.txdmv.gov/tax-assessor-collectors/county-tax-offices/{slug(name).replace("-", "")}', f'{here} tax office')}. Online works once your passing result shows on MyTXCar.org.")]
    if st == "GA":
        return [("Which vehicles", "Gasoline cars and light trucks up to 8,500 lbs. To register in 2027: model years 2003 to 2024."), ("Exempt", "The three newest model years, vehicles 25 model years old or older, diesel, battery electric, natural gas, propane, motorcycles and RVs. Also drivers 65 and over, if the car is at least 10 model years old and driven under 5,000 miles a year."),
                ("Cost", "Up to $25. The station posts its price on its sign."), ("When", "Every year. The state suggests 4 to 6 weeks before your registration is due."),
                ("Where", f"Any station in the 13 counties. You don't have to test in {e(here)} ({link(GA_FAQ, 'Georgia Clean Air Force')})."), ("If you fail", "One free retest at the same station within 30 days, counting the day of the first test."),
                ("Where to renew", f"At the {e(here)} tag office. {link('https://dor.georgia.gov/county-tag-offices', 'Official list of tag offices')}.")]
    test = "A visual check of the emissions parts and a gas cap test. No plug-in test here." if name in PA_VISUAL else "Most cars from 1996 on get the plug-in (OBD) test."
    return [("Which vehicles", "Safety: yearly. Emissions: gas vehicles from model year 1975 on, up to 9,000 lbs, registered in the county."), ("Which emissions test", test),
            ("No emissions test for", "Current model year vehicles, vehicles driven less than 5,000 miles in the last 12 months (if you've owned the car for at least a year), classic and antique vehicles, diesel and electric."), ("Cost", "Each shop sets its own price, so compare a few before you book."), ("When", "Every year, safety and emissions together."),
            ("Where", f"Stations in other counties can also test a car registered in {e(here)} ({link(PA_OTHERS, 'Drive Clean Pennsylvania')})."),
            ("What to bring", "The registration card or the title, and proof of insurance."), ("If you fail", "One free retest at the same station within 30 days, once the repairs are done.")]


def full_county_page(c):
    """A county with an emissions test: every station, the local rules and the counties around it."""
    st, name, s = c["st"], c["name"], BY[c["st"]]
    here, both = cname(st, name), "Safety and emissions"
    total, zc = len(c["rows"]), Counter(r["zip"] for r in c["rows"] if r["zip"])
    inside = sorted((o for o in cities.values() if o["st"] == st and o["county"] == name), key=lambda o: (-len(o["rows"]), o["name"]))
    rows = sorted(c["rows"], key=lambda r: (st == "PA" and r["type"] != both, r["city"], r["name"].lower()))
    k = sum(r["type"] == both for r in rows)
    if st == "PA":
        term, head = "Safety and emissions inspection", "Inspection and Emissions"
        lead = f"{n(k)} of the {plural(total, 'inspection station')} in {here} also test emissions. They come first in the list."
        short = f"Yes, {here} needs a yearly safety inspection and an emissions test. {n(k)} of {plural(total, 'station')} do both."
    else:
        term, head = "Emissions testing", "Emissions Testing"
        places = {r["city"] for r in rows}
        lead = f"{plural(total, 'emissions station')} in {here}, " + (f"in {len(places)} cities and towns." if len(places) > 1 else f"all in {places.pop()}.")
        short = f"Yes, {here} tests emissions every year: {'gas vehicles 2 to 24 years old' if st == 'TX' else 'model years 2003 to 2024 for 2027'}. Up to ${'25' if st == 'GA' else re.search(r'[0-9.]+[0-9]', cost(st, name))[0]}. {plural(total, 'station')}."
    big = [o for o in inside if o["page"]]
    towns = f'<section><h2>Cities in {e(here)}</h2><ul class="links">' + "".join(f"<li>{link(o['url'], o['name'])}<span>{plural(len(o['rows']), 'station')}</span></li>" for o in big) + "</ul></section>" if big else ""
    facts = "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in county_facts(st, name, here))
    around = NEIGHBOR_COUNTIES[st][name]
    test, free = [x for x in around if x in s["counties"]], [x for x in around if x not in s["counties"]]
    free_urls = [(counties[st, x]["url"] if (st, x) in counties and counties[st, x]["page"] else "", x) for x in free]
    zone = (f"<div><h3>{'Also need emissions' if st == 'PA' else 'Also test'}</h3>{chips([(counties[st, x]['url'], x) for x in test])}</div>" if test else "") + (f"<div><h3>{'Safety only' if st == 'PA' else 'No emissions test'}</h3>{chips(free_urls)}</div>" if free else "")
    by_zip = zip_block(zc, total)
    zipsec = f"<section><h2>Closest to a ZIP code</h2>{by_zip}</section>" if by_zip else ""
    body = (f'<section class="lede"><div><h1>{e(term)} in {e(here)}</h1><p>{e(lead)}</p></div>{answer(st, name, (state_url(st), f"All {s["name"]} rules"))}</section>{alert(st, name)}{ad()}'
            f'<section><h2>All stations in {e(here)}</h2>{station_list(rows, st, True)}</section>{zipsec}'
            f'<section><h2>{e(here)} rules at a glance</h2><dl class="facts">{facts}</dl><p class="src">Checked {CHECKED_H}. Sources are on the {link(state_url(st) + "#sources", s["name"] + " page")}. More help: <a href="/failed-emissions-test/">if you fail</a>, <a href="/check-engine-light/">check engine light</a>.</p></section>{towns}'
            f'<section><h2>Counties next to {e(here)}</h2><p>What counts is the county where the car is registered.</p><div class="two">{zone}</div></section>')
    page(c["url"], f"{head} in {here}, {st}: {plural(total, 'Station')} ({year(st)})", short, body, [(state_url(st), s["name"]), ("", here)])


# New York inspects everywhere, so its county pages differ in the list, the fee limit and what's across the county line.
NY_FEES, NY_PROGRAM, NY_OFFICES = "https://dmv.ny.gov/document/vs-77-inspection-groups-and-fee-chart", "https://dmv.ny.gov/inspection/new-york-vehicle-inspection-program-nyvip", "https://dmv.ny.gov/contact-us/office-locations"
NY_YEAR = YEAR  # the emissions check covers model years NY_YEAR - 24 to NY_YEAR - 2


def ny_most(county):
    return re.match(r"\$\d+", cost("NY", county))[0]


def ny_facts(name, near):
    most, metro = ny_most(name), name in NYMA
    other = [x for x in near if (x in NYMA) != metro]
    line = f" The limit goes by where the station is, not where you live: in {e(' and '.join(cname('NY', x) for x in other))} it's {ny_most(other[0])}." if other else ""
    smoke = " Diesels over 8,500 lbs registered here get a smoke test instead, $25 at most." if metro else ""
    return [("Which vehicles", "Every vehicle gets the safety inspection. Most gas cars and light trucks also get the plug-in emissions check in the same visit."),
            ("Emissions check in " + str(NY_YEAR), f"Model years {NY_YEAR - 24} to {NY_YEAR - 2}. Older and newer cars, electric cars and motorcycles get the safety part only.{smoke}"),
            ("Cost", f"{most} at most for a 1996 or newer car, and stations can charge less ({link(NY_FEES, 'DMV fee chart')}).{line}"),
            ("When", "Every 12 months. The sticker runs out on the last day of the month punched on it."),
            ("No free slot?", f"A station that can't inspect the car promptly has to give you a written appointment within eight working days ({link(NY_PROGRAM, 'New York DMV')})."),
            ("If you fail", "Get the repairs done anywhere, then go back or pick another station. Within 30 days, only the part you failed is checked again. The new check is free if the car never left the station."),
            ("Renewing your registration", f"The DMV won't renew it without a passed emissions check from the last 12 months, if your car needs one. {link(NY_OFFICES, 'Find a DMV office')}."),
            ("Just bought the car?", "From a private seller, you have 10 days from the day you register it. A dealer has to get it inspected before you take it.")]


def ny_county_page(c):
    """A county of New York: every station, the towns, the rules and the fee limit on each side of the county line."""
    name, rows = c["name"], sorted(c["rows"], key=lambda r: (r["city"], r["name"].lower()))
    here, total = cname("NY", name), len(rows)
    label, near, places = BOROUGH.get(name, here), NEIGHBOR_COUNTIES["NY"][name], Counter(r["city"] for r in rows)
    order = sorted(places.items(), key=lambda x: (-x[1], x[0]))
    big, small = [x for x in order if cities["NY", x[0]]["page"]], sorted(x for x in order if not cities["NY", x[0]]["page"])
    lead = f"{plural(total, 'station')} in {len(places)} places across {label}."
    if order[0][1] >= MIN_CITY:
        lead += f" {order[0][0]} has the most, with {order[0][1]}."
    towns = '<ul class="links">' + "".join(f"<li>{link(cities['NY', t]['url'], t)}<span>{plural(k, 'station')}</span></li>" for t, k in big) + "</ul>" if big else ""
    if small:
        towns += ("<h3 class=\"gap\">Smaller places</h3>" if big else "") + chips([("", f"{t} ({k})") for t, k in small])
    around = ""
    for x in near:
        o = counties["NY", x]
        town = next((y for y in cities.values() if y["st"] == "NY" and y["county"] == x and y["page"]), None)
        url, text = o["url"] if o["page"] else town["url"] if town else "", BOROUGH.get(x, cname("NY", x))
        text = text[0].upper() + text[1:]
        around += f"<li>{link(url, text) if url else e(text)}<span>{plural(len(o['rows']), 'station')}, up to {ny_most(x)}</span></li>"
    by_zip = zip_block(Counter(r["zip"] for r in rows if r["zip"]), total)
    zipsec = f"<section><h2>Closest to a ZIP code</h2>{by_zip}</section>" if by_zip else ""
    facts = "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in ny_facts(name, near))
    body = (f'<section class="lede"><div><h1>{TERM["NY"]} in {e(label)}</h1><p>{e(lead)}</p></div>{answer("NY", name, (state_url("NY"), "All New York rules"))}</section>{alert("NY", name)}{ad()}'
            f'<section><h2>All stations in {e(label)}</h2>{station_list(rows, "NY", True)}</section>{zipsec}<section><h2>Stations by town</h2>{towns}</section>'
            f'<section><h2>{e(label[0].upper() + label[1:])} rules at a glance</h2><dl class="facts">{facts}</dl><p class="src">Checked {CHECKED_H}. Sources are on the {link(state_url("NY") + "#sources", "New York page")}. More help: <a href="/failed-emissions-test/">if you fail</a>, <a href="/check-engine-light/">check engine light</a>.</p></section>'
            f'<section><h2>Counties next to {e(label)}</h2><p>Prices are the most a station can charge to inspect a 1996 or newer car.</p><ul class="links">{around}</ul></section>')
    page(c["url"], f"{TERM['NY']} in {here}, NY: {plural(total, 'Station')} ({year('NY')})", f"{lead} Up to {ny_most(name)} for most cars. See every station on the official list, with ZIP codes, rules and what to do if you fail.", body, [(state_url("NY"), "New York"), ("", here)])


def county_page(c):
    st, name, s = c["st"], c["name"], BY[c["st"]]
    if st in FULL_COUNTY and name in s["counties"]:
        return full_county_page(c)
    if st == "NY" and name in NY_FULL:
        return ny_county_page(c)
    here = cname(st, name)
    label = BOROUGH.get(name, here) if st == "NY" else here
    inside = sorted((o for o in cities.values() if o["st"] == st and o["county"] == name), key=lambda o: (-len(o["rows"]), o["name"]))
    big = [o for o in inside if o["page"]]
    small = sorted((r for r in c["rows"] if not cities[st, r["city"]]["page"]), key=lambda r: (r["city"], r["name"].lower()))
    term = TERM.get(st, "Emissions testing")
    total = len(c["rows"])
    lead = f"{plural(total, 'station')} in {plural(len(inside), 'place')} across {label}." if len(inside) > 1 else f"{plural(total, 'station')} in {label}."
    table = ""
    if big:
        table = f'<section><h2>Cities in {e(label)}</h2><ul class="links">' + "".join(f"<li>{link(o['url'], o['name'])}<span>{plural(len(o['rows']), 'station')}</span></li>" for o in big) + "</ul></section>"
    rest = f"<section><h2>{'Stations in smaller places' if big else 'All stations'}</h2>{station_list(small, st, True)}</section>" if small else ""
    body = (f'<section class="lede"><div><h1>{e(term)} in {e(label)}</h1><p>{e(lead)}</p></div>{answer(st, name, (state_url(st), f"All {s["name"]} rules"))}</section>{alert(st, name)}{ad()}{table}{rest}{local.county_section(site_data(), c) + know_short(st, label, name) if st != "NY" and renewed(c["url"]) else know(st, label, name)}')
    title = f"{term} in {here}, {st}: {plural(total, 'Station')} ({year(st)})"
    page(c["url"], title, f"{lead} {verdict(st, name)[1]} Fees, exemptions and every station on the official list.", body, [(state_url(st), s["name"]), ("", here)])


METRO_OF = {m[:2]: m for m in METROS}
AREAS = [m for m in METROS if not (m[:2] in cities and cities[m[:2]]["page"])]  # the others share the page of their main city


def metro_table(yes, part, no, st):
    s = BY[st]
    no = no.split(",")
    here = {c["name"]: c["url"] for c in counties.values() if c["st"] == st and c["page"]}
    lst = [("Needs the emissions test", yes)] + ([("Partly, by ZIP code", part)] if part else []) + [("Outside the testing area", no)]
    tbl = "".join(f"<div><h3>{t}</h3>{chips([(here.get(c, ''), cname(st, c)) for c in v])}</div>" for t, v in lst)
    note = f"<p>Outside the testing area you still need {s['name']}'s safety inspection.</p>" if s["kind"] == "both" else ""
    return f'<section><h2>Is your {"parish" if st == "LA" else "county"} in?</h2><div class="three">{tbl}</div>{note}</section>'


def metro_page(st, name, yes, part, no):
    s = BY[st]
    table, no = metro_table(yes, part, no, st), no.split(",")
    assert set(yes) <= set(s["counties"]) and set(part) <= set(s["partial"]) and not set(no) & {*s["counties"], *s["partial"]}, name
    towns = sorted((c for c in cities.values() if c["st"] == st and c["page"] and c["county"] in [*yes, *part]), key=lambda c: (-len(c["rows"]), c["name"]))
    if towns:
        table = '<section><h2>Stations by city</h2><ul class="links">' + "".join(f"<li>{link(c['url'], c['name'])}<span>{plural(len(c['rows']), 'station')}</span></li>" for c in towns) + "</ul></section>" + table
    find = s["find"]
    no_list = f"We haven't found an official list of stations for {e(s['name'])}. Call a local inspection shop and ask if it does the emissions test before you go."
    if st == "LA":  # the only list we could read was from 2017
        no_list = f'The {link("https://www.deq.louisiana.gov/page/motor-vehicle-inspection-and-maintenance", "state DEQ page")} links to the official list of stations. We couldn\'t confirm how current it is, and shops do stop testing, so call before you go.'
    h1 = f"Emissions testing in {name}"
    areas = "parishes" if st == "LA" else "counties"
    ans = (f'<div class="answer yes"><svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="#1C1B19"/><g fill="none" stroke="#FFD23F" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">{ICON["yes"]}</g></svg>'
           f'<div><b class="v">Yes, in {len(yes)} {dict(VA="localities", LA="parishes").get(st, "counties")} around {e(name)}.</b><p>It depends on where the car is registered. {e(s["freq"])}</p>{fee_line(price(st))}<p class="src">From {link(s["src"][0][1], s["src"][0][0])} · checked {day(s["checked"])}</p></div></div>')
    if len(yes) == 1:
        ans = answer(st, yes[0])
    band = (f'<section class="band"><div><h2>Find a station</h2><p>{e(s["name"])} keeps its own live station finder{", handy to confirm a station is still active" if st in stations else ", so we send you straight there"}.</p></div>{link(find[1], find[0], "btn y")}</section>'
            if find else f'<section><h2>Find a station</h2><p>{no_list}</p></section>')
    body = (f'<section class="lede"><div><h1>{e(h1)}</h1><p>Which {areas} need the test, what it costs and where to book it.</p></div>{ans}</section>{alert(st)}{ad()}'
            f'{table}'
            f'{band}{know(st, name, yes[0] if len(yes) == 1 else "")}')
    page(f"{state_url(st)}{slug(name)}/", f"Emissions Testing in {name}: {areas.capitalize()}, Cost, Rules ({year(st)})", f"Which {areas} around {name} need an emissions test, what it costs, who is exempt and the official {s['name']} station finder.", body,
         [(state_url(st), s["name"]), ("", name)])


def state_page(s):
    st, name = s["code"], s["name"]
    u = state_url(st)
    where = "D.C." if st == "DC" else name
    mine = [c for c in cities.values() if c["st"] == st and c["page"]]
    cty = sorted((c for c in counties.values() if c["st"] == st and c["page"]), key=lambda c: c["name"])
    metros = [m for m in AREAS if m[0] == st]
    total = len(stations.get(st, []))
    if s["kind"] == "ended":
        h1, title = f"Does {name} require car inspections?", f"{name} Car Inspection: No Longer Required ({year(st)})"
    elif s["kind"] == "safety":
        h1, title = f"{name} car inspection", f"{name} Car Inspection {year(st)}: Rules, Cost and Deadlines"
    elif s["kind"] == "both":
        h1, title = f"{name} car inspection and emissions test", f"{name} Inspection and Emissions {year(st)}: Rules, Cost"
    elif st == "CA":
        h1, title = "California smog check", f"California Smog Check {year(st)}: Who Needs It, Cost, Stations"
    elif st == "LA":
        h1, title = "Louisiana inspection sticker and emissions test", f"Louisiana Inspection Sticker {year(st)}: Emissions Parishes, Cost"
    else:
        h1, title = f"Emissions testing in {where}", f"{where} Emissions Testing {year(st)}: Counties, Cost, Exemptions" if s["counties"] else f"{where} Emissions Testing {year(st)}: Rules, Cost, Exemptions"
    secs = []
    if s["counties"]:
        have = {c["name"]: c["url"] for c in cty}
        t = "Where the emissions test applies" if st != "CA" else "Counties that need a smog certificate at renewal"
        x = f"<h3>Partly, by ZIP code</h3>{chips([('', cname(st, c)) for c in s['partial']])}" if s["partial"] else ""
        secs.append(("counties", t, f"<p>{e(s['where'])}</p>{chips([(have.get(c, ''), cname(st, c)) for c in s['counties']])}{x}"))
    elif s["where"] and s["kind"] != "ended":
        secs.append(("counties", "Where it applies", f"<p>{e(s['where'])}</p>"))
    types = "".join(f"<dt>{t}</dt><dd>{e(s[k])}</dd>" for t, k in (("Electric", "ev"), ("Diesel", "diesel"), ("Classic", "classic")) if s[k])
    secs += [("needs", "Who needs it", ul(s["needs"])), ("exempt", "Who is exempt", ul(s["exempt"])), ("often", "How often", f"<p>{e(s['freq'])}</p>" if s["freq"] else ""),
             ("cost", "What it costs", ul(s["cost"])), ("bring", "What to bring", ul(s["bring"]) + ('<p><a href="/what-to-bring/">What other states ask for</a></p>' if s["bring"] else "")), ("fail", "If you fail", ul(s["fail"]) + ('<p><a href="/failed-emissions-test/">What to do after a failed test, step by step</a></p>' if s["fail"] else "")),
             ("new", "Just moved or just bought the car", ul(s["new"])), ("types", "Electric, diesel and classic cars", f"<dl>{types}</dl>" if types else "")]
    secs = [x for x in secs if x[2]]
    where_ = verdict(st)[2].replace(s["lead"], "").strip()
    short = None if s["kind"] == "ended" else " ".join(x for x in (where_, s["freq"]) if x)  # the lead is right next to it
    toc = "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in ([("stations", "Stations")] if mine or metros or st == "DC" else []) + ([("safety-stations", "Where to get the safety inspection")] if st == "VA" else []) + [x[:2] for x in secs]) if len(secs) > 2 else ""
    rules = "".join(f'<section id="{i}"><h2>{e(t)}</h2>{b}</section>' for i, t, b in secs)
    st_sec = ""
    if mine or metros:
        top = sorted(mine, key=lambda c: (-len(c["rows"]), c["name"]))
        items = "".join(f"<li>{link(c['url'], c['name'])}<span>{plural(len(c['rows']), 'station')}</span></li>" for c in top[:30])
        items += "".join(f"<li>{link(f'{u}{slug(m[1])}/', m[1])}<span>{"Parishes" if st == "LA" else "Counties"} and rules</span></li>" for m in metros)
        more = f'<details><summary>All {len(top)} cities</summary>{chips([(c["url"], c["name"]) for c in sorted(top, key=lambda c: c["name"])])}</details>' if len(top) > 30 else ""
        st_sec += f'<section id="stations"><h2>{"Stations by city" if mine else "By area"}</h2>{f"<p>{n(total)} {"emissions stations" if st == "VA" else "stations"} on the official list.</p>" if mine else ""}<ul class="links">{items}</ul>{more}</section>'
    small = sorted((r for r in stations.get(st, []) if not cities[st, r["city"]]["page"]), key=lambda r: (r["city"], r["name"])) if st in NETWORK else []
    if small:
        st_sec += f"<section><h2>In smaller places</h2>{station_list(small, st, True)}</section>"
    if cty and not {c["name"] for c in cty} <= set(s["counties"]):
        st_sec += f"<section><h2>Stations by county</h2>{chips([(c['url'], cname(st, c['name'])) for c in cty])}</section>"
    if st == "DC":
        st_sec += f'<section id="stations"><h2>Inspection station and kiosks</h2>{station_list(stations["DC"], "DC")}</section>'
    if st == "VA":
        st_sec += va_safety()
    if s["find"]:
        st_sec += f'<section class="band"{"" if mine or metros else " id=stations"}><div><h2>Find {"an emissions" if st == "VA" else "a"} station</h2><p>{e(where)} keeps its own live {"finder for emissions stations" if st == "VA" else "station finder"}.</p></div>{link(s["find"][1], s["find"][0], "btn y")}</section>'
    srcs = "<ul>" + "".join(f"<li>{link(b, a)}</li>" for a, b in s["src"]) + "</ul>"
    body = (f'<section class="lede"><div><h1>{e(h1)}</h1><p>{e(s["lead"])}</p></div>{answer(st, text=short, fee="" if s["kind"] == "ended" else s["cost_short"] or price(st))}</section>{alert(st)}{f"<nav class=toc aria-label=Sections>{toc}</nav>" if toc else ""}{ad()}'
            f'{st_sec if mine and total > 100 else ""}<div class="rules">{rules}</div>{instead(st, name) if s["kind"] == "ended" and renewed(u) else ""}{"" if mine and total > 100 else st_sec}<section id="sources"><h2>Sources</h2><p>Checked {day(s["checked"])}. If a detail isn\'t here, the official pages didn\'t state it.</p>{srcs}</section>')
    desc = f"{s['ans']}. {s['lead']}"
    if s["cost_short"]:
        desc += f" Cost: {s['cost_short']}."
    page(u, title, desc[:300], body, [("/states/", "States"), ("", name)])


def instead(st, name):
    """What a state that doesn't inspect cars does ask for, each line with its official page."""
    facts = "".join(f'<dt>{e(a)}</dt><dd>{e(b)} <span class="src">{link(u, s)}</span></dd>' for a, b, s, u in NONE_FACTS[st])
    return f'<section><h2>What {e(name)} asks for instead</h2><dl class="facts">{facts}</dl><p class="src">Read on the linked pages on {day(READ_ON)}.</p></section>'


def none_page(st, name):
    near = [x for x in NEIGHBORS[st].split() if x in BY and BY[x]["kind"] != "ended"]
    rows = "".join(f"<li>{link(state_url(x), BY[x]['name'])}<span>{e(BY[x]['ans'])}</span></li>" for x in near)
    nb = f"<section><h2>Neighbors that do test</h2><p>This matters if you're about to move, or register the car across the state line.</p><ul class=\"links one\">{rows}</ul></section>" if near else ""
    lede = (f'<section class="lede"><div><h1>Does {e(name)} require a car inspection?</h1><p>You can register and renew a regular passenger car in {e(name)} without an emissions test or a yearly safety inspection.</p></div>{answer(st)}</section>')
    if renewed(state_url(st)):
        body = (f'{lede}{instead(st, name)}{nb}'
                f'<section><h2>Still worth knowing</h2><p>Commercial trucks and buses follow separate federal rules. Leaving {e(name)}? <a href="/moving-to-a-new-state/">See how soon you\'d need a test elsewhere</a>.</p></section>')
    else:
        body = lede + (f'{nb}<section><h2>Still worth knowing</h2><ul><li>Commercial trucks and buses follow separate federal inspection rules.</li><li>A one-time VIN or title check for an out-of-state or rebuilt car is a different thing. Ask your motor vehicle office.</li>'
            f'<li>Moving to a state that tests? <a href="/moving-to-a-new-state/">See how soon you\'d need one</a>.</li></ul></section>')
    page(state_url(st), f"Does {name} Require Car Inspections? ({year(st)})", f"No. {name} has no emissions test or yearly safety inspection for regular passenger cars. See which neighboring states do.", body, [("/states/", "States"), ("", name)])


NEIGHBORS = {"AL": "GA MS TN FL", "AK": "", "AR": "LA MO TX", "FL": "GA", "IA": "IL MO WI", "KS": "CO MO", "KY": "IL IN MO OH VA WV", "MI": "IN OH WI", "MN": "WI", "MS": "LA", "MT": "", "NE": "CO MO", "ND": "",
             "OK": "CO MO NM TX", "SC": "GA NC", "SD": "", "TN": "GA MO NC VA", "WA": "OR", "WY": "CO UT"}


def tiles():
    out = ""
    for x in GRID.split(","):
        ab, c, r = x.split()
        v = verdict(ab)[0]
        nm = BY[ab]["name"] if ab in BY else NONE[ab]
        out += f'<a href="{state_url(ab)}" class="{"on" if v != "no" else "off"}" style="grid-column:{c};grid-row:{r}" aria-label="{e(nm)}">{ab}</a>'
    return f'<div class="tiles">{out}</div><p class="legend"><span><i class="on"></i>Has a program</span><span><i></i>No program</span></p>'


ACTIVE = [s for s in STATES if s["kind"] != "ended"]
NSTATES = len(ACTIVE) - 1  # D.C. is counted apart


def home():
    hero = (f'<div class="hero"><div><h1>Get your car tested, without the guesswork.</h1><p>Find out if your county requires a test, what it costs, and which stations are near you.</p>{search(True)}'
            f'<div class="hint">{LOCATE}<span id="where" role="status">Works with any U.S. ZIP code.</span></div></div><figure>{ILLUSTRATION}</figure></div>')
    sits = "".join(f'<a href="{u}"><i class="{c}"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><path d="{p}"/></svg></i><span><b>{e(t)}</b>{e(d)}</span></a>' for t, d, c, p, u in SITUATIONS)
    pop = ""
    for st, name in POPULAR:
        c = cities.get((st, name))
        if c:
            assert c["page"], name
            pop += f"<li>{link(c['url'], f'{name}, {st}')}<span>{plural(len(c['rows']), 'station')}</span></li>"
        else:
            assert any(m[:2] == (st, name) for m in METROS), name
            pop += f"<li>{link(f'{state_url(st)}{slug(name)}/', f'{name}, {st}')}<span>Counties and rules</span></li>"
    total = sum(map(len, stations.values()))
    body = (f'<section><h2 class="big">What brings you here?</h2><p class="sub">Pick the one that sounds like you. We\'ll take it from there.</p><div class="sits">{sits}</div></section><section>{geo.home_box(site_data())}</section>{ad()}'
            f'<section class="mapsec"><div><h2 class="big">{NSTATES} states and D.C. test cars. Is yours one?</h2><p>Tap your state for the rules, the fees and the stations. Even inside a testing state, many counties don\'t require it.</p></div><div>{tiles()}</div></section>'
            f'<section><h2>Popular cities</h2><ul class="links">{pop}</ul><p class="src">{n(total)} stations from official lists in {len(stations) - 1} states and D.C. For the rest we link the state\'s own finder. <a href="{study.URL}">See which states have the most stations for their cars</a>.</p></section>'
            f'<section class="band"><div><h2>Do you run an inspection station?</h2><p>Drivers are already looking you up. If your name, address or phone is wrong here, we\'ll fix it for free.</p></div><a class="btn y" href="/for-stations/">Fix your listing</a></section>')
    page("/", "Inspection Lane: Emissions Tests and Car Inspections by State", f"Find out if your county needs an emissions test or car inspection, what it costs and where to go. {n(total)} stations from official state lists.", body, hero=hero, ld_more=geo.home_ld(site_data()))


def state_table(label, key):
    out = ""
    for s in sorted(ACTIVE, key=lambda s: s["name"]):
        v = s[key]
        if not v:
            continue
        cell = ul(v) if isinstance(v, list) else f"<p>{e(v)}</p>"
        out += f'<tr><th scope="row">{link(state_url(s["code"]), s["name"])}</th><td>{cell}</td></tr>'
    return f'<table class="bystate"><thead><tr><th scope="col">State</th><th scope="col">{e(label)}</th></tr></thead><tbody>{out}</tbody></table>'


def guide_pages():
    look = "<h2>Do you have the code?</h2><p>See what it means, whether it fails you in your state and what the repair costs.</p>" + chips([(code_url(c), c) for c in CODES])
    for sl, menu, h1, title, desc, short, before, col, after, src in GUIDES:
        table = state_table(*col) if col else ""
        have = {s["code"] for s in ACTIVE if col and s[col[1]]}
        missing = [s["name"] for s in ACTIVE if col and s["code"] not in have]
        gap = f'<p class="src">Not listed because the official pages we read don\'t say: {e(", ".join(sorted(missing)).rstrip("."))}.</p>' if missing else ""
        s2 = "<ul>" + "".join(f"<li>{link(b, a)}</li>" for a, b in src) + "</ul>" if src else ""
        others = chips([(f"/{g[0]}/", g[1]) for g in GUIDES if g[0] != sl] + [("/do-i-need-an-emissions-test/", "Do I need a test?")])
        body = (f'<article class="guide"><h1>{e(h1)}</h1>{geo.guide_box(site_data(), sl, short)}{ad()}{before}{table}{gap}{after}{look + (light_table() if renewed(code_url("P0420")) else "") if sl == "check-engine-light" else ""}<h2>Sources</h2><p>{"Each state page lists the official pages behind its row. " if col else ""}Checked {CHECKED_H}.</p>{s2}<h2>More help</h2>{others}</article>')
        page(f"/{sl}/", title.replace("{YEAR}", str(YEAR)), desc, body, [("/guides/", "Help"), ("", menu)], ld_more=geo.guide_ld(site_data(), sl, h1, short))
    cards = "".join(f'<a href="/{g[0]}/"><b>{e(g[1])}</b><span>{e(g[5])}</span></a>' for g in GUIDES)
    page("/guides/", "Emissions Test and Car Inspection Help", "Short, sourced answers about emissions tests: cost, failing, exemptions, moving, check engine lights, electric, diesel and classic cars.",
         f'<h1>Help</h1><p class="short">Short answers, with the official rule for each state.</p><div class="cards"><a href="/do-i-need-an-emissions-test/"><b>Do I need a test?</b><span>Type your ZIP code and see.</span></a>{cards}<a href="{study.URL}"><b>Station study</b><span>Which states have the most inspection stations for their cars.</span></a></div>', [("", "Help")])
    page("/do-i-need-an-emissions-test/", "Do I Need an Emissions Test? Check by ZIP Code", f"Type your ZIP code to see if your county requires an emissions test or car inspection. Covers all 50 states and D.C.",
         f'<section class="lede"><div><h1>Do I need an emissions test?</h1><p>Type the ZIP code where your car is registered. That address usually decides it.</p><div class="hint">{LOCATE}<span id="where" role="status"></span></div></div></section><div id="result" role="status"></div>'
         f'<noscript><p>The ZIP checker needs JavaScript. <a href="/states/">Pick your state instead</a>.</p></noscript><section><h2>Or pick your state</h2>{tiles()}</section>'
         f'<section><h2>What usually decides it</h2><ul><li><b>Where the car is registered.</b> Many states test only around their big cities.</li><li><b>Its model year.</b> The newest cars and the oldest ones are often <a href="/emissions-exemptions/">exempt</a>.</li>'
         f'<li><b>What it runs on.</b> <a href="/electric-cars/">Electric cars</a> skip the emissions test, and <a href="/diesel-cars/">diesels</a> depend on the state.</li></ul><p class="src">ZIP to county matching uses U.S. Census Bureau 2020 ZIP code areas. A ZIP can cross county lines; when it does, we show each county.</p></section>', [("", "Do I need a test?")], ld_more=geo.checker_ld(site_data()))


def code_url(code):
    return f"/check-engine-light/{code.lower()}/"


def code_table(code):
    """Every program, with what it does about the light. Rows come from codes.RULES; `extra` is what changes with this code."""
    rows = ""
    for s in sorted(ACTIVE, key=lambda s: s["name"]):
        k = s["code"]
        who, fails, said, retest, src = RULES[k]
        u = state_url(k)
        spot = f'<a class="go" href="{u}#stations">Stations<span class="sr"> in {e(s["name"])}</span></a>' if 'id="stations"' in pages[u][0] or "id=stations" in pages[u][0] else ""
        more = CODES[code]["extra"].get(k, "")
        rows += (f'<tr id="{k.lower()}"><th scope="row">{link(u, s["name"])}{spot}</th><td data-l="Engine light checked?">{e(who)}</td><td data-l="Does {code} fail you?" class="{fails}">{e(said)}</td>'
                 f'<td data-l="Retest">{e(retest)}.{f" {e(more)}." if more else ""}<span class="src">Source: {", ".join(link(b, a) for a, b in src)}</span></td></tr>')
    return (f'<table class="bystate codes"><thead><tr><th scope="col">State</th><th scope="col">Engine light checked?</th><th scope="col">Does {code} fail you?</th><th scope="col">Retest</th></tr></thead><tbody>{rows}</tbody></table>')


def light_table():
    """Every program and what it does about the light, once, on the main check engine page. The code pages link to its rows."""
    rows = ""
    for s in sorted(ACTIVE, key=lambda s: s["name"]):
        who, fails, said, retest, src = RULES[s["code"]]
        rows += (f'<tr id="{s["code"].lower()}"><th scope="row">{link(state_url(s["code"]), s["name"])}</th><td data-l="Engine light checked?">{e(who)}</td><td data-l="Does the light fail you?" class="{fails}">{e(said)}</td>'
                 f'<td data-l="Retest">{e(retest)}.<span class="src">Source: {", ".join(link(b, a) for a, b in src)}</span></td></tr>')
    return ('<h2 id="states">Does the light fail you in your state?</h2><p>These are the states and D.C. that still have an inspection program.</p>'
            f'<table class="bystate codes"><thead><tr><th scope="col">State</th><th scope="col">Engine light checked?</th><th scope="col">Does the light fail you?</th><th scope="col">Retest</th></tr></thead><tbody>{rows}</tbody></table>'
            f'<p class="src">"Not confirmed" means that no official page we read says it either way. Ask the station before you pay. Read {day(RULES_DATE)}.</p>')


def code_states(code):
    """The states by answer, and in full only the ones where this code changes something."""
    def names(kind):
        return chips([(f"/check-engine-light/#{s['code'].lower()}", s["name"]) for s in sorted(ACTIVE, key=lambda s: s["name"]) if RULES[s["code"]][1] == kind])
    extra = CODES[code]["extra"]
    rows = "".join(f"<dt>{link(state_url(k), BY[k]['name'])}</dt><dd>{e(extra[k])}.{'' if k in ('CA', 'VT') else f' <span class=\"src\">{", ".join(link(b, a) for a, b in RULES[k][4])}</span>'}</dd>" for k in sorted(extra, key=lambda k: BY[k]["name"]))
    # California's and Vermont's help comes from pages listed under Sources, not from the ones behind the rule
    return (f'<h3>What changes with {code}</h3><dl class="facts">{rows}</dl><h3>The light fails you here</h3><p>Tap a state for its exact words, the retest and the official source.</p>{names("yes")}'
            f'<h3>Not confirmed</h3>{names("unsure")}<h3>The light alone doesn\'t fail you</h3>{names("no")}')


def code_pages():
    sure = [k for k, r in RULES.items() if r[1] == "yes" and k != "DC"]
    unsure = [BY[k]["name"] for k, r in sorted(RULES.items(), key=lambda x: BY[x[0]]["name"]) if r[1] == "unsure"]
    read = day(RULES_DATE)
    for code, c in CODES.items():
        jump = chips([(f"#{s['code'].lower()}", s["code"]) for s in sorted(ACTIVE, key=lambda s: s["code"])])
        others = chips([(code_url(x), x) for x in CODES if x != code] + [("/check-engine-light/", "Check engine light"), ("/failed-emissions-test/", "If you fail"), ("/emissions-test-cost/", "What the test costs"), ("/do-i-need-an-emissions-test/", "Do I need a test?")])
        box = (f'<div class="answer no"><svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="#1C1B19"/><g fill="none" stroke="#FFD23F" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">{ICON["no"]}</g></svg>'
               f'<div><b class="v">Usually no, not while the check engine light is on</b><p>{code} turns that light on, and a lit light fails the computer (OBD) test in {len(sure)} states and D.C. We couldn\'t confirm it in {", ".join(unsure[:-1])} and {unsure[-1]}. Hawaii and West Virginia don\'t test emissions. '
               f'Many states only test some counties: {link("/do-i-need-an-emissions-test/", "check yours by ZIP code")}.</p>{fee_line(c["cost"]).replace("<b>Cost</b>", "<b>Repair</b>")}<p class="src">Checked {read}. Sources are in each row of the table</p></div></div>')
        srcs = "<ul>" + "".join(f"<li>{link(b, a)}</li>" for a, b in c["src"]) + "</ul>"
        new = renewed(code_url(code))
        if new:
            box = box.replace("Sources are in each row of the table", '<a href="/check-engine-light/#states">The rule and source for each state</a>')
        states = code_states(code) if new else (f"<p>These are the {NSTATES} states and D.C. that still have an inspection program. The other states don't require one. Pick yours:</p>{jump}{code_table(code)}"
                                                f'<p class="src">"Not confirmed" means that no official page we read says it either way. Ask the station before you pay. Read {read}.</p>')
        body = (f'<article class="guide code"><h1>{code}: will your car pass inspection?</h1>{box}<nav class="toc" aria-label="Sections"><a href="#states">Rules by state</a><a href="#meaning">What it means</a><a href="#cost">Repair cost</a></nav>{ad()}'
                f'{c["body"]}<h2 id="states">{code} and inspection, state by state</h2>{states}'
                f'{c["after"]}<h2>Sources</h2><p>{"The state pages are linked above and in the " + link("/check-engine-light/#states", "table of all states") + "." if new else "Each row of the table links to the state's own pages."} For the rest:</p>{srcs}<h2>More help</h2>{others}</article>')
        page(code_url(code), c["title"], c["desc"], body, [("/guides/", "Help"), ("/check-engine-light/", "Check engine light"), ("", code)])


def states_index():
    def block(t, items):
        return f"<section><h2>{e(t)}</h2><ul class=\"links one\">" + "".join(f"<li>{link(state_url(s['code']), s['name'])}<span>{e(s['ans'])}</span></li>" for s in sorted(items, key=lambda s: s["name"])) + "</ul></section>"
    body = (f'<section class="mapsec"><div><h1>Car inspection rules by state</h1><p>{NSTATES} states and D.C. require an emissions test, a safety inspection or both, at least in some counties. Idaho and New Hampshire dropped theirs.</p></div><div>{tiles()}</div></section><section>{geo.states_box(site_data())}</section>'
            + block("Emissions test", [s for s in ACTIVE if s["kind"] == "emissions"]) + block("Safety and emissions", [s for s in ACTIVE if s["kind"] == "both"]) + block("Safety only", [s for s in ACTIVE if s["kind"] == "safety"])
            + block("Recently ended", [s for s in STATES if s["kind"] == "ended"])
            + f"<section><h2>No program</h2>{chips([(state_url(k), v) for k, v in sorted(NONE.items(), key=lambda x: x[1])])}<p class=\"src\">Source: {link(NONE_SRC[1], NONE_SRC[0])}</p></section>")
    page("/states/", f"Car Inspection and Emissions Rules by State ({YEAR})", f"Which states require emissions tests or safety inspections in {YEAR}: {NSTATES} states and D.C. do, {len(NONE) + 2} don't. Rules, fees and stations for each.", body, [("", "States")])


COUNTING = ("<h2>Counting visits</h2><p>We count visits with Cloudflare Web Analytics. It uses no cookies and doesn't follow you to other sites. It tells us which pages are read, from which country and from which link "
            '(<a href="https://www.cloudflare.com/privacypolicy/" rel="noopener">Cloudflare\'s privacy policy</a>).</p>') if CLOUDFLARE else ""


# Real mistakes in published rules, newest first. Add a line whenever one is fixed.
CORRECTIONS = [
    ("2026-12-23", "OH", "New vehicles are exempt for six years, and hybrids for seven. We were still following the rule from before August 21, 2026. Electric cars and plug-in hybrids are exempt without applying first."),
    ("2026-12-23", "PA", "The exemption for driving under 5,000 miles a year also needs you to have owned the car for at least a year. We had left that out."),
    ("2026-12-23", "UT", "Model year 1995 and older is exempt since October 1, 2026, and the yearly test starts at six years old."),
    ("2026-12-23", "VT", "The easier inspection rules started on September 1, 2026, not July 1."),
    ("2026-12-23", "MO", "We added exemptions that were missing."),
    ("2026-12-23", "IN", "We added exemptions that were missing."),
]


def text_pages():
    lists = "".join(f"<li><b>{e(BY[k]['name'])}</b>: {link(v[1], v[0])}. {n(len(stations[k]))} stations, checked {day(READ[k])}. {e(v[2])}</li>" for k, v in sorted(LISTS.items(), key=lambda x: BY[x[0]]["name"]))
    mail = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    T = [
        ("/about/", "About Inspection Lane", "Who makes Inspection Lane and how it is paid for.",
         f"""<p class="short">Inspection Lane answers one question well: does this car need a test, and where do I take it?</p>
<p>The rules are split across dozens of agencies. Some states test every car, some test a few counties, and several have changed their law in the last two years. We read the official pages, write them in plain English and put the stations next to them.</p>
<h2>Who makes it</h2><p>Inspection Lane is made and kept up to date by {MAKER}. The address at the bottom of this page reaches us directly.</p>
<h2>How we work</h2><ul><li>We read the rules on state and county pages, laws and regulations, and link the page next to each answer.</li><li>Our programs read the official station lists again, most of them every week. A new list goes up only if it passes our checks.</li><li>What we count ourselves, such as distances or stations per street, comes from those lists.</li><li>When an official page doesn't say something, we leave it out.</li></ul>
<h2>What we are not</h2><p>We are an independent site. We are not a government agency, we don't inspect cars, and we don't sell appointments.</p>
<h2>How it is paid for</h2><p>The site is free to use and is meant to be supported by advertising. Advertisers have no say in the rules or in the order of the stations. It is alphabetical, or by distance when you give a ZIP code or your location. In Pennsylvania's emissions counties, the stations that test emissions come first.</p>
<h2>Found a mistake?</h2><p>Write to {mail}. We check it against the official page, fix it and add it to <a href="/methodology/#corrections">our list of corrections</a>. See also <a href="/methodology/">our sources and method</a>.</p>"""),
        ("/methodology/", "Our sources and method", "Where Inspection Lane gets its rules and station lists, how often they are checked and what is left out.",
         f"""<p class="short">Every rule comes from a page we read and link. If the official page doesn't say it, we don't either.</p>
<h2>Rules</h2><p>Each state page lists its sources at the bottom. They are state agencies, statutes and regulations first. Where a change is too new for the official page, we cite the news report and say so. Last full check: {CHECKED_H}.</p>
<h2>Station lists</h2><p>We publish a list only when the state or county publishes one we can download or read in full. We try to read most of them again every week, and a new version goes up only if it passes our checks. The date next to each list is the last time we read it:</p><ul>{lists}</ul>
<p>For other states we link the official finder instead of guessing. We leave out prices, waiting times and reviews because no official list has them. We never publish personal licenses, such as those of individual inspectors.</p>
<h2>ZIP codes and counties</h2><p>Matching uses the U.S. Census Bureau's 2020 ZIP code areas. They follow mail routes closely, not perfectly, so a home near a county line should go by its registration papers.</p>
<h2>City and county pages</h2><p>A city gets its own page when it reaches eight stations on the list, or a state-run station. Smaller places appear on their county's page.</p>
<p>Some lines on those pages are our own count from the official list: how many stations share a street, how many open on Saturdays where the state publishes hours, and which ones are closest outside the city. Distances are in a straight line, so the drive is longer. Cars per station come from <a href="{study.URL}">our station study</a>.</p>
<h2>States without a program</h2><p>For each one we link the state or county page that says what new residents have to do and whether the VIN is checked. The full list of states without inspections comes from a {link(NONE_SRC[1], NONE_SRC[0])}.</p>
<h2 id="corrections">Corrections</h2><p>Rules we had wrong or incomplete, and when we fixed them:</p><ul>{"".join(f"<li><b>{day(d)}, {link(state_url(st), BY[st]['name'])}.</b> {e(t)}</li>" for d, st, t in CORRECTIONS)}</ul>"""),
        ("/contact/", "Contact", "How to reach Inspection Lane about a mistake, a station listing or anything else.",
         f"""<p class="short">Write to {mail}.</p>
<h2>A rule looks wrong</h2><p>Tell us the state, the county and what the page says. If you have the link to the official page, send it. We read the official page again before we change anything, and list the change under <a href="/methodology/#corrections">corrections</a>.</p>
<h2>A station is closed, missing or has moved</h2><p>Send its name and city. If you run it, see <a href="/for-stations/">For stations</a>: fixing a listing is free. The lists come from each state, so tell the state too.</p>
<h2>Something doesn't work on the site</h2><p>Tell us which page, and whether you were on a phone or a computer.</p>
<h2>What we can't do</h2><p>We can't look up your vehicle, your test result or your registration. Your state's motor vehicle office can. We don't book appointments or take payments: if someone asks you for money in our name, it isn't us.</p>"""),
        ("/for-stations/", "For inspection stations", "Fix your station's name, address, phone or hours on Inspection Lane for free.",
         f"""<p class="short">Fixing your listing is free. Write to {mail} from your business address.</p>
<h2>What to send</h2><ul><li>The station name as it appears on this site, and its city</li><li>Your state license or station number</li><li>What needs to change: name, address, phone or opening hours</li></ul>
<h2>What we check</h2><p>We compare it with the state's list before we change anything. If the state's record is wrong, ask the state to fix it too, because we refresh our lists from there.</p>
<h2>Closed or not on the list?</h2><p>We show stations with an active license on the official list. If yours is new, tell us and we'll look for it in the next update.</p>"""),
        ("/data-terms/", "Using our data", "What you can quote from Inspection Lane, how to credit it, and when to ask first.",
         f"""<p class="short">Quote our figures and link to us. Don't republish our station lists or tables.</p>
<h2>What you can do</h2><ul><li>Quote figures or short passages, in print or online, with credit and a link to the page they come from.</li><li>Show the chart from <a href="{study.URL}">our station study</a>, uncropped, with credit and a link to the study.</li><li>Link to any page.</li><li>Download the study's tables to check them or to do your own analysis, and publish what you find with credit and a link.</li></ul>
<h2>How to credit us</h2><p>Write \u201cSource: Inspection Lane\u201d and link those words to the page you used. In print, give the page's address.</p>
<h2>Ask us first</h2><ul><li>To republish the study's tables, or a large part of them.</li><li>To copy our station lists into another website, app or dataset, by hand or with a program.</li></ul><p>Write to {mail} and tell us what you need it for.</p>
<h2>Search engines and AI assistants</h2><p>They can read and index the site, and quote it with a link to the page.</p>
<h2>What isn't ours</h2><p>The rules, and the names, addresses and phone numbers of the stations, come from public agencies. We don't claim any right over those facts, and these terms don't limit what you do with the official lists. <a href="/methodology/">Every official source is linked here</a>: if you need a full list, get it there, under that agency's own terms.</p>
<p>These terms cover what we add: our writing, our chart, the figures we work out, and the way we choose, check and arrange the lists. Vehicle and population figures come from the Census Bureau. Map images are \u00a9 <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a>.</p>
<h2>Copies made before these terms</h2><p>The study page used to let anyone republish its tables and chart with credit and a link. Copies made while it said so can stay up on those same conditions.</p>
<h2>No guarantee</h2><p>We check the data, but lists change and we can make mistakes. Confirm anything important with the official source.</p><h2>Notice from the State of Colorado</h2><p>It applies to our list of Colorado diesel stations: \u201cThe data made available here may have been modified for use from its original source, which is the State of Colorado. THE STATE OF COLORADO MAKES NO REPRESENTATIONS OR WARRANTY AS TO THE COMPLETENESS, ACCURACY, TIMELINESS, OR CONTENT OF ANY DATA MADE AVAILABLE THROUGH THIS SITE. THE STATE OF COLORADO EXPRESSLY DISCLAIMS ALL WARRANTIES, WHETHER EXPRESS OR IMPLIED, INCLUDING ANY IMPLIED WARRANTIES OF MERCHANTABILITY, OR FITNESS FOR A PARTICULAR PURPOSE. The data is subject to change as modifications and updates are complete. It is understood that the information contained in the Web feed is being used at one's own risk.\u201d (<a href="https://cdor.colorado.gov/department-of-revenue-open-data-use-terms" rel="noopener">Department of Revenue data use terms</a>)</p>"""),
        ("/privacy/", "Privacy", "What Inspection Lane does and doesn't collect.",
         f"""<p class="short">There are no accounts, and we don't ask for your name or email.</p>
<h2>What you type</h2><p>ZIP codes and cities are looked up inside your browser. They are not sent to us: your browser downloads the file for that part of the country and does the rest.</p>
<h2>Hosting</h2><p>The site is hosted on GitHub Pages, which may log technical data such as IP addresses for security.</p>{COUNTING}
<h2>Advertising</h2><p>We load Google AdSense. Google and its partners may use cookies to show and measure ads, including ads based on your visits to this and other sites. You can turn off personalized ads in <a href="https://adssettings.google.com/" rel="noopener">Google's Ads Settings</a> or at <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info</a>. More on <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">how Google uses this data</a>.</p>
<h2>Links</h2><p>Directions open Google Maps, which has its own privacy policy.</p><h2>Maps and your location</h2><p>Station maps load their images from OpenStreetMap when the map comes into view, so its servers see your IP address (<a href="https://osmfoundation.org/wiki/Privacy_Policy" rel="noopener">their privacy policy</a>). “Use my location” and “Closest to me” ask your browser for your location. It's used on your device and never sent to us.</p><h2>Questions</h2><p>{mail}. Last updated {CHECKED_H}.</p>"""),
    ]
    for u, h, d, b in T:
        page(u, h, d, f'<article class="guide"><h1>{e(h)}</h1>{b}</article>', [("", h)], ld_more=geo.lists_ld(site_data()) if u == "/methodology/" else "")
    page(study.URL, study.TITLE, study.DESC, study.page(state_url, mail), [("", "Station study")], image=f"{study.URL}chart.png", ld_more=geo.study_ld(site_data()))
    page("/404.html", "Page not found", "This page doesn't exist.", '<article class="guide"><h1>That page isn\'t here.</h1><p class="short">Try the search above, or <a href="/states/">pick your state</a>.</p></article>', index=False)


ALIAS = {"NYC": "New York, NY", "Manhattan": "New York, NY", "LA": "Los Angeles, CA", "Philly": "Philadelphia, PA", "Vegas": "Las Vegas, NV", "SLC": "Salt Lake City, UT", "ATL": "Atlanta, GA", "STL": "St. Louis, MO", "Washington DC": "Washington, D.C.",
         "San Fran": "San Francisco, CA", "Queens": "Queens County, NY"}
CELL, FAR = 4, 80  # quarter-degree squares, and how many km away a station is still worth showing


def suits(st, county, r):
    """Can this station give a car from this county the test it needs?"""
    s = BY[st]
    if (st == "VA" and county not in s["counties"]) or (st == "UT" and county != r["county"]) or r["type"] == "Diesel only":
        return False  # Virginia's list covers part of the state; each Utah county runs its own program; most cars run on gas
    if verdict(st, county if s["counties"] else None)[0] == "no":
        return False
    if county in s["counties"]:
        return r["type"] != "Safety only" if st == "NC" else r["type"] == "Safety and emissions" if st in ("MO", "PA") else True
    return True


def near_files(d):
    """data/near/770.json: the middle of each ZIP code that starts with 770 and the five stations closest to it."""
    grid = defaultdict(list)
    for st, rows in stations.items():
        for r in rows:
            # Where the state runs a handful of stations, leaving one out would mislead: use the middle of its ZIP code.
            r["spot"] = r["pos"] or (zips[r["zip"]][3:] if st in NETWORK and r["zip"] in zips else None)
            if r["spot"]:
                grid[st, int(r["spot"][0] * CELL), int(r["spot"][1] * CELL)].append(r)
    shards = defaultdict(lambda: ({}, [], {}))
    kinds = {}
    for z, (st, cs, _, lat, lon) in zips.items():
        if st not in stations:
            continue
        zz, rows, seen = shards[z[:3]]
        y, x, best = int(lat * CELL), int(lon * CELL), []
        for ring in range(6):
            cells = [(y + i, x + j) for i in range(-ring, ring + 1) for j in range(-ring, ring + 1) if max(abs(i), abs(j)) == ring]
            for c in cells:
                for r in grid.get((st, *c), ()):
                    k = st, cs[0], r["type"], r["county"] if st == "UT" else ""
                    if k not in kinds:
                        kinds[k] = suits(st, cs[0], r)
                    if kinds[k]:
                        best.append((km((lat, lon), r["spot"]), r["name"], id(r), r))
            if st == "OR":  # DEQ Too shops can't take every car, so one of the five is always a DEQ station
                best = sorted(best, key=lambda b: b[:3])
                own = [b for b in best if b[3]["type"] not in PARTNER][:1]
                best = sorted([b for b in best if b not in own][:5 - len(own)] + own, key=lambda b: b[:3])
                if not own:
                    continue
            else:
                best = sorted(best)[:5]
            if len(best) == 5 and best[4][0] < ring * 111 / CELL * math.cos(math.radians(lat)):
                break  # nothing further out can be closer
        ids = []
        for dist, _, i, r in best:
            if dist > FAR:
                break
            if i not in seen:
                seen[i] = len(rows)
                rows.append([r["name"], r["address"], r["city"], r["zip"], r["phone"], r["type"], r["hours"], *r["spot"], *([] if r["pos"] else [1])])
            ids.append(seen[i])
        zz[z] = [lat, lon, *ids]
    (d / "near").mkdir()
    for k, (zz, rows, _) in shards.items():
        (d / "near" / f"{k}.json").write_text(json.dumps({"z": zz, "s": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def place_files(d):
    """data/place/h.json: every town in the country that starts with h, with one of its ZIP codes, the biggest towns first. For towns without a page of their own."""
    by = defaultdict(dict)
    for z, (st, _, pl, _, _) in sorted(zips.items()):
        if pl:
            by[re.sub(r"[^a-z]", "", slug(pl))[:1] or "0"].setdefault(f"{pl}, {st}", []).append(z)
    (d / "place").mkdir()
    for k, v in by.items():
        (d / "place" / f"{k}.json").write_text(json.dumps([[name, zs[0]] for name, zs in sorted(v.items(), key=lambda x: (-len(x[1]), x[0]))], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (d / "middles.json").write_text(json.dumps([[z, round(v[3], 3), round(v[4], 3)] for z, v in zips.items()], separators=(",", ":")), encoding="utf-8")


def data_files():
    """JSON for the search box and the ZIP checker. The verdict wording lives only in places.verdict()."""
    d = DIST / "data"
    d.mkdir()
    index = [[f"{c['name']}, {c['st']}", c["url"], len(c["rows"])] for c in sorted(cities.values(), key=lambda c: -len(c["rows"])) if c["page"]]
    index += [[f"{m[1]}, {m[0]}", f"{state_url(m[0])}{slug(m[1])}/", 0] for m in AREAS]
    index += [[f"{cname(c['st'], c['name'])}, {c['st']}", c["url"], len(c["rows"])] for c in counties.values() if c["page"]]
    listed = {x[0] for x in index}
    for s in ACTIVE:  # counties without a page of their own still lead to their metro area or state
        for c in [*s["counties"], *s["partial"]]:
            label = f"{cname(s['code'], c)}, {s['code']}"
            if label not in listed:
                m = next((m for m in METROS if m[0] == s["code"] and c in [*m[2], *m[3]]), None)
                index.append([label, f"{state_url(m[0])}{slug(m[1])}/" if m else f"{state_url(s['code'])}#counties", 0])
    index += [[nm, state_url(k), 0] for k, nm in sorted({**{s["code"]: s["name"] for s in STATES}, **NONE}.items())]
    index += [[k, next(x[1] for x in index if x[0] == v), 0, v] for k, v in ALIAS.items()]
    (d / "search.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    near_files(d)
    place_files(d)
    by_zip = defaultdict(Counter)
    for st, rows in stations.items():
        for r in rows:
            if r["zip"] and cities[st, r["city"]]["page"]:
                by_zip[r["zip"]][st, r["city"]] += 1
    metro = {(m[0], c): m for m in METROS for c in [*m[2], *m[3]]}
    shards = defaultdict(lambda: ({}, {}, []))
    for z, (st, cs, pl, _, _) in zips.items():
        places, zz, order = shards[z[0]]
        if z in by_zip:
            city = cities[by_zip[z].most_common(1)[0][0]]
        else:
            city = cities.get((st, pl))
        links = [["How to find a safety station", f"{state_url('VA')}#safety-stations"]] if st == "VA" and not set(cs) & set(BY["VA"]["counties"]) else []
        links += [[f"All {plural(len(city['rows']), 'station')} in {city['name']}" if len(city["rows"]) > 5 else f"Stations in {city['name']}", city["url"]]] if city and city["page"] else []
        if not links and (st, cs[0]) in counties and counties[st, cs[0]]["page"]:
            links = [[f"Stations in {cname(st, cs[0])}", counties[st, cs[0]]["url"]]]
        if not links and (st, cs[0]) in metro:
            m = metro[st, cs[0]]
            links = [[f"Emissions testing in {m[1]}", f"{state_url(st)}{slug(m[1])}/"]]
        name = BY[st]["name"] if st in BY else NONE[st]
        cards = []
        for c in cs:
            v = list(verdict(st, c if st in BY and BY[st]["counties"] else None))
            v.append("" if v[0] == "no" else price(st, c))
            if v not in [x[1] for x in cards]:
                cards.append((cname(st, c) if st != "DC" else "Washington, D.C.", v))
        key = json.dumps([st, cs, pl, links])
        if key not in places:
            places[key] = len(order)
            order.append([f"{pl}, {st}" if pl else name, [[a, *v] for a, v in cards], [*links, [f"All {name} rules", state_url(st)]]])
        zz[z] = places[key]
    for k, (_, zz, order) in shards.items():
        # share the long sentences between places
        texts, seen = [], {}
        for o in order:
            for card in o[1]:
                t = card[3]
                if t not in seen:
                    seen[t] = len(texts)
                    texts.append(t)
                card[3] = seen[t]
                if card[4] not in seen:
                    seen[card[4]] = len(texts)
                    texts.append(card[4])
                card[4] = seen[card[4]]
        (d / f"zip{k}.json").write_text(json.dumps({"t": texts, "p": order, "z": zz}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def lastmod():
    """Date of the last real change per page, kept in data/lastmod.json (commit it after building)."""
    f = ROOT / "data" / "lastmod.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    new = {}
    for u, (h, idx) in pages.items():
        if not idx:
            continue
        said = re.sub(r"(?:checked|last verified) [A-Z][a-z]{2} \d{1,2}, \d{4}", "", h[h.index("<main"):h.index("<footer>")])  # a new reading date alone is not a change
        fp = hashlib.sha256(re.search(r"<title>.*?</title>|", h).group().encode() + said.encode()).hexdigest()[:12]
        new[u] = old[u] if u in old and old[u][0] == fp else [fp, TODAY]
    gone = ROOT / "data" / "gone.json"  # pages that were published once and no longer have enough stations
    up = {u: u.rstrip("/").rsplit("/", 1)[0] + "/" for u in old}
    left = {u: to if to in new else up.get(u, "/") for u, to in sorted((up | json.loads(gone.read_text())).items()) if u not in new}
    gone.write_text(json.dumps(left, indent=0) + "\n")
    for u, to in left.items():  # GitHub Pages has no redirects of its own
        out = DIST / u.strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{SITE}{to}"><meta http-equiv="refresh" content="0;url={to}"><a href="{to}">This page moved</a>')
    f.write_text("{\n" + ",\n".join(f"{json.dumps(u)}: {json.dumps(v)}" for u, v in sorted(new.items())) + "\n}\n")
    return new


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "static", DIST)
    home()
    states_index()
    for s in STATES:
        state_page(s)
    for st, name in NONE.items():
        none_page(st, name)
    for c in counties.values():
        if c["page"]:
            county_page(c)
    for c in cities.values():
        if c["page"]:
            city_page(c)
    for m in AREAS:
        metro_page(*m)
    guide_pages()
    code_pages()
    text_pages()
    for u, (h, _) in pages.items():
        out = DIST / u.strip("/") / "index.html" if not u.endswith(".html") else DIST / u.strip("/")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(h, encoding="utf-8")
    for f in (*study.DATA.glob("*.csv"), study.DATA / "chart.png"):
        shutil.copy(f, DIST / study.URL.strip("/"))
    data_files()
    mod = lastmod()
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{v[1]}</lastmod></url>\n" for u, v in mod.items()) + "</urlset>\n")
    (DIST / "robots.txt").write_text(geo.robots(site_data()))
    (DIST / "llms.txt").write_text(geo.llms(site_data()), encoding="utf-8")
    (DIST / "ads.txt").write_text(f"google.com, {ADSENSE}, DIRECT, f08c47fec0942fa0\n")
    (DIST / f"{INDEXNOW}.txt").write_text(INDEXNOW)
    (DIST / "hashes.json").write_text(json.dumps({u: v[0] for u, v in mod.items()}))
    return len(pages)


ASSET = hashlib.sha256(b"".join((ROOT / "static" / f).read_bytes() for f in ("style.css", "app.js"))).hexdigest()[:8]

if __name__ == "__main__":
    print(build(), "pages")
