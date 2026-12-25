"""What a city page or a short county page says that no other page does, counted from the official lists.

Functions take the build module's data (B). Nothing here is written by hand per place: when a list changes, the text follows.
If the data can't say something for a place, the line is left out.
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AROUND = json.loads((ROOT / "data" / "neighbors_more.json").read_text(encoding="utf-8"))
with open(ROOT / "data" / "study" / "counties.csv", newline="", encoding="utf-8") as f:
    CARS = {(r["code"], re.sub(r" County$", "", r["county"])): r for r in csv.DictReader(f)}
with open(ROOT / "data" / "study" / "states.csv", newline="", encoding="utf-8") as f:
    STATE_CARS = {r["code"]: int(r["vehicles_per_station"]) for r in csv.DictReader(f)}
SUFFIX = {"STREET": "St", "ST": "St", "AVENUE": "Ave", "AVE": "Ave", "AV": "Ave", "ROAD": "Rd", "RD": "Rd", "BOULEVARD": "Blvd", "BLVD": "Blvd", "DRIVE": "Dr", "DR": "Dr", "LANE": "Ln", "LN": "Ln", "HIGHWAY": "Hwy", "HWY": "Hwy",
          "PARKWAY": "Pkwy", "PKWY": "Pkwy", "PIKE": "Pike", "TURNPIKE": "Tpke", "TPKE": "Tpke", "TPK": "Tpke", "ROUTE": "Rt", "RTE": "Rt", "RT": "Rt", "COURT": "Ct", "CT": "Ct", "FREEWAY": "Fwy", "FWY": "Fwy", "PLACE": "Pl", "PL": "Pl", "WAY": "Way"}
SIDES = {"N", "S", "E", "W", "NE", "NW", "SE", "SW", "NORTH", "SOUTH", "EAST", "WEST"}
MILE = 1.609344
SERVED = {}


def street(address):
    """'1204-B N. Main Street Ste 4' -> 'Main St'. Empty when the name isn't clear enough to count."""
    m = re.match(r"\d[\d-]*[A-Za-z]?\s+(.+)", address)
    if not m:
        return ""
    words = re.split(r",|#|\b(?:ste|suite|unit|bldg|building|apt|lot|bay|po box|p\.o\.)\b", m[1], maxsplit=1, flags=re.I)[0].replace(".", "").split()
    while words and words[0].upper() in SIDES:
        words.pop(0)
    out = []
    for i, w in enumerate(words):
        if w.upper() in ("HIGHWAY", "HWY", "ROUTE", "RTE", "RT"):  # "US Hwy 70" is one road: without the number it isn't a name
            if i + 1 < len(words) and re.fullmatch(r"\d+[A-Z]?", words[i + 1]):
                return " ".join([*out, SUFFIX[w.upper()], words[i + 1]])
            if not i or out[0].upper() in ("US", "STATE", "OLD", "COUNTY", "NC", "SR"):
                return ""
        if i and w.upper() in SUFFIX:
            out.append(SUFFIX[w.upper()])
            break
        out.append(w.upper() if w.upper() in ("US", "NC", "SR") else w.capitalize() if w.isupper() or w.islower() else w)
    else:
        return ""  # no street type at the end: a highway number, a grid address or a typo
    return " ".join(out) if len(out) > 1 and re.search("[A-Za-z]", out[0]) and len(out) < 6 else ""


def join(items):
    return " and ".join(filter(None, [", ".join(items[:-1]), items[-1]]))


def miles(d):
    m = d / MILE
    return "under a mile" if m < 1 else f"{m:.0f} mile{'' if round(m) == 1 else 's'}"


def facts(B, rows):
    return '<dl class="facts">' + "".join(f"<dt>{B.e(a)}</dt><dd>{b}</dd>" for a, b in rows) + "</dl>"


def busiest_streets(B, rows, towns=False):
    """`towns` for a whole county, where every place has its own Main St."""
    c = Counter(s + (f" in {r['city']}" if towns else "") for r in rows if (s := street(r["address"])))
    top = [(s, k) for s, k in sorted(c.items(), key=lambda x: (-x[1], x[0])) if k >= (2 if len(rows) < 25 else 3)][:3]
    if not top:
        return ""
    return f"{join([f'{B.n(k)} on {B.e(s)}' for s, k in top])}."


def saturdays(B, rows):
    """Only where the state publishes hours for every station of the page."""
    timed = [r["hours"] for r in rows if re.search(r"\b(Mon|Tue)\b", r["hours"]) and "office hours" not in r["hours"]]
    if not timed or len(timed) < len(rows):
        return ""
    is_open = sum(bool(re.search(r"\bto Sat\b|Sat(?: and Sun)?: *\d|Mon to Sun", h)) for h in timed)
    if len(rows) == 1:
        return "Open on Saturdays." if is_open else "The published hours show no Saturday opening."
    if not is_open:
        return "None opens on Saturdays, by the published hours."
    return f"{'Both' if is_open == 2 else f'All {is_open}'} open on Saturdays, by the published hours." if is_open == len(rows) else f"{B.n(is_open)} of the {B.n(len(rows))} {'opens' if is_open == 1 else 'open'} on Saturdays, by the published hours."


def fees(B, rows):
    amounts = [int(m[1]) for r in rows if (m := re.match(r"(?:Shop|Test) fee: \$(\d+)", r["hours"]))]
    if len(amounts) < 2:
        return ""
    lo, hi = min(amounts), max(amounts)
    kind = "shop fee, before the DEQ certificate," if any(r["hours"].startswith("Shop fee") for r in rows) else "test fee"
    return f"The {len(amounts)} that publish a {kind} " + (f"all charge ${lo}." if lo == hi else f"charge from ${lo} to ${hi}.")


def outside(B, c, limit=3):
    """The closest stations beyond the city that can give a car from this county the test it needs."""
    if not c["pos"] or c["st"] in B.NETWORK:
        return []
    la, lo = c["pos"]
    near = sorted((B.km(c["pos"], r["pos"]), r["name"], id(r), r) for r in B.stations[c["st"]]
                  if r["pos"] and r["city"] != c["name"] and abs(r["pos"][0] - la) < .4 and abs(r["pos"][1] - lo) < .5)
    out = []
    for d, _, _, r in near:
        if d <= 40 and B.suits(c["st"], c["county"], r):
            out.append((d, r))
            if len(out) == limit:
                break
    return out


def zips_served(B, c):
    """In states with a handful of stations: the ZIP codes of the testing area whose closest station is in this city, by place."""
    st = c["st"]
    if st not in SERVED:
        spots = [(r["pos"] or (B.zips[r["zip"]][3:] if r["zip"] in B.zips else None), r["city"]) for r in B.stations[st] if r["type"] != "Diesel only"]
        spots = [(p, city) for p, city in spots if p]
        found = SERVED[st] = defaultdict(lambda: defaultdict(list))
        for z, (state, places, name, lat, lon) in B.zips.items():
            if state == st and B.verdict(st, places[0])[0] != "no":
                d, city = min((B.km((lat, lon), p), city) for p, city in spots)
                if d <= 80:
                    found[city][name or ""].append(z)
    return SERVED[st].get(c["name"], {})


def served_line(B, c):
    towns = zips_served(B, c)
    if not towns:
        return ""
    order = sorted(towns, key=lambda t: (not t, -len(towns[t]), t))
    shown = "; ".join(f"{B.e(t) or 'outside any town'} ({', '.join(sorted(towns[t])[:6])}{' and more' if len(towns[t]) > 6 else ''})" for t in order[:12])
    return shown + (f"; and {B.plural(len(order) - 12, 'more place')}" if len(order) > 12 else "") + "."


def city_section(B, c):
    st, name, rows = c["st"], c["name"], c["rows"]
    out = []
    if s := busiest_streets(B, rows):
        out.append(("Streets with more than one", s))
    if s := saturdays(B, rows):
        out.append(("Saturdays", s))
    if s := fees(B, rows):
        out.append(("Published fees", s))
    if st in B.NETWORK and (s := served_line(B, c)):
        out.append((f"ZIP codes closest to {name}", s))
    county = B.counties[st, c["county"]]
    share = Counter(r["city"] for r in county["rows"])  # a city can reach into a second county: count only this one
    if share[name] > 2 and len(share) > 1 and len(county["rows"]) >= 10:
        order = sorted(share, key=lambda x: (-share[x], x))
        i = order.index(name)
        where = B.cname(st, c["county"])
        where = B.link(county["url"], where) if county["page"] else B.e(where)
        most = "the most of any place there" if i == 0 else f"after {B.e(join(order[:i]))}" if i < 3 else f"number {i + 1} of {len(order)} places"
        out.append((f"Share of {B.cname(st, c['county'])}", f"{B.n(share[name])} of the {B.n(len(county['rows']))} stations in {where}, {most}."))
    if near := outside(B, c):
        out.append((f"Closest outside {name}, in a straight line", "<br>".join(f"{B.e(r['name'])}, {B.e(r['address'])}, {B.e(r['city'])} ({miles(d)})" for d, r in near)))
    return f"<section><h2>Finding a station around {B.e(name)}</h2>{facts(B, out)}</section>" if out else ""


def nearby_list(B, near):
    """Nearby cities with how far they are and how many stations they have, closest first."""
    return '<ul class="links one">' + "".join(f"<li>{B.link(o['url'], o['name'])}<span>{miles(d)} · {B.plural(len(o['rows']), 'station')}</span></li>" for d, o in near[:6]) + "</ul>"


def county_section(B, c):
    st, name, rows = c["st"], c["name"], c["rows"]
    here, s = B.cname(st, name), B.BY[st]
    inside = sorted((o for o in B.cities.values() if o["st"] == st and o["county"] == name), key=lambda o: (-len(o["rows"]), o["name"]))
    out = []
    big = inside[0]
    if len(inside) > 1 and len(big["rows"]) > len(inside[1]["rows"]):
        out.append(("Place with the most", f"{B.e(big['name'])}, with {B.n(len(big['rows']))} of the {B.n(len(rows))}."))
    single = [o["name"] for o in inside if len(o["rows"]) == 1]
    if single and len(inside) > 1:
        shown = sorted(single)[:8]
        more = f" and {len(single) - 8} more" if len(single) > 8 else ""
        out.append(("Places with only one station", f"{B.e(', '.join(shown) if more else join(shown))}{more}. Call before you drive there."))
    if v := busiest_streets(B, rows, True):
        out.append(("Streets with more than one", v))
    if v := saturdays(B, rows):
        out.append(("Saturdays", v))
    if v := fees(B, rows):
        out.append(("Published fees", v))
    r = CARS.get((st, name))
    if r and st in STATE_CARS:
        mine, state = int(r["vehicles_per_station"]), STATE_CARS[st]
        word = "about the same as" if abs(mine / state - 1) < .1 else "more cars for each station than" if mine > state else "fewer cars for each station than"
        out.append(("Cars per station", f"About {B.n(round(mine, -1 if mine < 1000 else -2))} household vehicles for every station, {word} {B.e(s['name'])} as a whole ({B.n(round(state, -1 if state < 1000 else -2))}). From our {B.link(B.study.URL, 'station study')} of December 2026."))
    body = f"<h2>Stations across {B.e(here)}</h2>{facts(B, out)}" if out else ""
    items = ""
    for x in AROUND.get(st, {}).get(name, []):
        o = B.counties[st, x]
        v = B.verdict(st, x)[0]
        note = ("safety and emissions" if x in s["counties"] else "safety only") if s["kind"] == "both" and s["counties"] else "no emissions test" if v == "no" else ""
        label = B.link(o["url"], B.cname(st, x)) if o["page"] else B.e(B.cname(st, x))
        items += f"<li>{label}<span>{B.plural(len(o['rows']), 'station')}{' · ' + note if note else ''}</span></li>"
    if items:
        body += f'<h2 class="gap">Counties next to {B.e(here)}</h2><ul class="links wide2">{items}</ul>'
    return f"<section>{body}</section>" if body else ""
