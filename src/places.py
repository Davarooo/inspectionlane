"""Turns states.py, data/stations and data/zips.json into places: verdicts, cities, counties and metro areas."""
import csv
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from states import BY, NONE

ROOT = Path(__file__).resolve().parent.parent
MIN_CITY, MIN_COUNTY = 8, 3
FULL_COUNTY = ("TX", "GA", "PA")  # their counties with an emissions test get a page with every station and the local rules
KEEP_CITY = 5  # a city page that is already published stays while it has this many
# State-run networks: a handful of stations with official hours, so every town with one gets a page.
PARTNER = {"DEQ Too shop": "DEQ Too shop", "Partner shop": "partner shop", "Air Team kiosk": "Air Team kiosk", "OBD-only shop": "OBD-only shop", "Diesel only": "diesel station"}  # extra places next to the stations the state program runs
NETWORK = {"CO", "MD", "AZ", "OH", "IN", "OR", "IL", "WI", "CT", "DE"}
CITY_COUNTIES = {"Baltimore City", "St. Louis City", "District of Columbia"}
NYMA = ("Bronx", "Kings", "New York", "Queens", "Richmond", "Nassau", "Suffolk", "Westchester", "Rockland")  # New York City metro area, where the emissions fee is higher
# First group with the full county page, from Dec 23, 2026. The others keep the short page, to compare both in Search Console.
NY_FULL = ("Albany", "Dutchess", "Erie", "Monroe", "Nassau", "Niagara", "Onondaga", "Orange", "Putnam", "Queens", "Rockland", "Suffolk")
BOROUGH = {"Kings": "Brooklyn (Kings County)", "New York": "Manhattan (New York County)", "Richmond": "Staten Island (Richmond County)",
           "Queens": "Queens", "Bronx": "the Bronx"}

# Where each station list comes from, and what the reader should know about it.
LISTS = {
    "CA": ("California Department of Consumer Affairs", "https://www.dca.ca.gov/consumers/public_info/index.html", "Active Smog Check stations."),
    "NY": ("New York Open Data, DMV facilities", "https://data.ny.gov/d/nhjr-rpi2", "Active public inspection stations."),
    "NJ": ("NJ Open Data, inspection facilities", "https://data.nj.gov/d/t6tk-mr48", "State stations and licensed private garages."),
    "TX": ("Texas DPS station locator", "https://www.dps.texas.gov/apps/rsd/vi/VIactiveStationLocator/default.aspx", "Active stations in the 18 emissions counties. The state gives no ZIP codes: we add them from Census Bureau street files where the address matches."),
    "UT": ("the health department of each county", "https://dmv.utah.gov/register/emission-offices/", "Each county runs its own program and keeps its own list. Services that only come to you aren't shown."),
    "MD": ("Maryland Open Data, VEIP locations", "https://opendata.maryland.gov/d/7wvg-ezcw", "All VEIP stations."),
    "AZ": ("Arizona Department of Environmental Quality", "https://azdeq.gov/node/231", "State emissions stations in the Phoenix and Tucson areas."),
    "CO": ("Air Care Colorado", "https://aircarecolorado.com/index.php?cID=1202", "Air Care Colorado tests gas vehicles at 18 stations, and its RapidScreen roadside units change place every week. Diesels go to the stations marked \u201cDiesel only\u201d, from the list of the Colorado DMV (dmv.colorado.gov)."),
    "IN": ("Indiana BMV, Clean Air Car Check", "https://www.in.gov/bmv/branch-locations-and-hours/bmv-branch-map/clean-air-car-check-stations/", "All Clean Air Car Check stations."),
    "OR": ("Oregon DEQ, DEQ Too participant list", "https://deqtoo.org/Home/ParticipantList", "DEQ stations take every car. DEQ Too shops are self-service: 2005 and newer cars only, and not for a first Oregon registration. Each shop sets its own fee, shown as published on December 22, 2026."),
    "OH": ("Ohio E-Check, testing locations", "https://www.ohioecheck.info/locations", "Full-service stations test every vehicle. OBD-only shops and kiosks do the plug-in test, the one most cars from 1996 on get."),
    "GA": ("Georgia's Clean Air Force", "https://cleanairforce.com/motorists/before-you-test/testing-locations", "Active emissions stations. ZIP codes come from Census Bureau street files."),
    "VA": ("Virginia's emissions station finder", "https://testing.virginiavip.org/FindATestCenter", "Emissions stations in Northern Virginia. Safety-only shops aren't on this list."),
    "NV": ("Nevada DMV station search", "https://dmvapp.nv.gov/DMV/OBL/Business_Reports/Pages/BusinessLicenses.aspx?LT=EPES", "Licensed emission stations."),
    "NC": ("NCDMV inspection station search", "https://www.ncdot.gov/dmv/title-registration/emissions-safety/pages/inspection-stations.aspx", "Licensed inspection stations statewide."),
    "IL": ("Illinois Air Team, testing site locator", "https://airteam.app/forms/locator.cfm", "All 31 testing sites: 13 full-service stations, 4 kiosks and 14 partner shops. The locator doesn't give hours for the partner shops, so call or check it first."),
    "PA": ("PennDOT, safety station list by county", "https://docs.penndot.pa.gov/Public/DVSPubsForms/New%20Safety%20Station.pdf", "Licensed safety inspection stations that take cars and light trucks. The ones marked \u201cSafety and emissions\u201d are also on the state's list of emissions stations, at drivecleanpa.state.pa.us."),
    "MO": ("Missouri State Highway Patrol station search", "https://apps.mshp.dps.mo.gov/HP81Web/stationLocations.jsp", "Authorized safety inspection stations that take cars. The ones marked \u201cSafety and emissions\u201d do both."),
    "MA": ("Massachusetts Vehicle Check station locator", "https://www.mavehiclecheck.com/apps/station-locator", "Class A, B and D stations, the ones that inspect ordinary cars."),
    "VT": ("Vermont AVIP station locator", "https://www.vt-avip.com/VTPublicWeb/stationLocator", "Inspection stations that take cars and trucks. ZIP codes come from Census Bureau street files."),
    "RI": ("Rhode Island Vehicle Inspection Program", "https://www.riinspection.org/Pages/InspectionStations.aspx", "Authorized inspection stations."),
    "HI": ("Hawaii DOT, active station listing", "https://hidot.hawaii.gov/highways/files/2025/08/Cars-and-Trucks-Active-Station-Listing.pdf", "Cars and trucks list of August 2025. It includes some rental and fleet shops, so call first."),
    "CT": ("Connecticut Emissions Program, test centers", "https://ctemissions.com/FindATestCenter", "All test centers."),
    "WI": ("Wisconsin Vehicle Inspection Program", "https://www.wisconsinvip2.org/FindATestCenter", "All inspection facilities."),
    "NM": ("Albuquerque Air Care station map", "https://cabq.gov/airquality/vehicle-emissions-testing", "Air Care stations open to the public, from the city's map of June 2026."),
    "DE": ("Delaware DMV", "https://dmv.de.gov/VehicleServices/inspections/", "The four DMV locations with inspection lanes."),
    "DC": ("DC DMV", "https://dmv.dc.gov/page/inspection-station", "The inspection station and two self-service kiosks."),
}
TERM = {"CA": "Smog check", "NY": "Car inspection", "NJ": "Car inspection", "NC": "Car inspection", "PA": "Car inspection", "MO": "Car inspection", "MA": "Car inspection", "VT": "Car inspection", "RI": "Car inspection", "DE": "Car inspection", "HI": "Safety check"}
NOUN = {"CA": "smog check station", "HI": "safety check station"} | {k: "inspection station" for k, v in TERM.items() if v == "Car inspection"} | {k: "emissions station" for k in ("VA", "GA", "NV", "NM")}

# Big metro areas in states that don't publish a downloadable list. `no` holds neighbors that are outside the testing area.
METROS = [
    ("GA", "Atlanta", BY["GA"]["counties"], [], "Barrow,Bartow,Butts,Carroll,Dawson,Hall,Newton,Pickens,Spalding,Walton"),
    ("IL", "Chicago", ["Cook", "DuPage", "Lake"], ["Kane", "Kendall", "McHenry", "Will"], "DeKalb,Grundy,Kankakee"),
    ("NV", "Las Vegas", ["Clark"], [], "Lincoln,Nye"),
    ("NV", "Reno", ["Washoe"], [], "Carson City,Douglas,Lyon,Storey"),
    ("PA", "Philadelphia", ["Bucks", "Chester", "Delaware", "Montgomery", "Philadelphia"], [], "Monroe,Schuylkill"),
    ("PA", "Pittsburgh", ["Allegheny", "Beaver", "Washington", "Westmoreland"], [], "Armstrong,Butler,Fayette,Greene,Indiana,Lawrence"),
    ("MO", "St. Louis", BY["MO"]["counties"], [], "Franklin,Lincoln,Warren"),
    ("WI", "Milwaukee", BY["WI"]["counties"], [], "Dodge,Fond du Lac,Jefferson,Walworth"),
    ("NC", "Charlotte", ["Cabarrus", "Gaston", "Iredell", "Lincoln", "Mecklenburg", "Rowan", "Union"], [], "Anson,Catawba,Cleveland,Stanly"),
    ("NC", "Raleigh", ["Durham", "Franklin", "Johnston", "Wake"], [], "Chatham,Granville,Harnett,Nash,Orange"),
    ("NM", "Albuquerque", ["Bernalillo"], [], "Sandoval,Santa Fe,Torrance,Valencia"),
    ("VA", "Northern Virginia", BY["VA"]["counties"], [], "Culpeper,Fauquier,Spotsylvania"),
    ("LA", "Baton Rouge", BY["LA"]["counties"], [], "East Feliciana,Pointe Coupee,St. Helena,Tangipahoa,West Feliciana"),
]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("'", "").replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cname(st, county):
    """County name the way people say it."""
    if county in CITY_COUNTIES or "(city)" in county or county == "Carson City":
        return county.replace(" (city)", " city")
    return county + (" Parish" if st == "LA" else " County")


def state_url(st):
    return f"/{slug(BY[st]['name'] if st in BY else NONE[st])}/"


def verdict(st, county=None):
    """(yes | part | no, headline, detail) for a state, or for one county of it."""
    if st in NONE:
        return "no", f"No. {NONE[st]} doesn't inspect regular passenger cars.", "There is no yearly or two-yearly test to renew your registration."
    s = BY[st]
    if s["kind"] == "ended":
        return "no", f"No. {s['name']} no longer requires it.", s["lead"]
    if not s["counties"] or not county:
        part = "Statewide" not in s["where"] and st != "DC" and s["kind"] == "emissions"
        return "part" if part else "yes", s["ans"] + ".", s["lead"] + (" " + s["where"] if part and s["where"].rstrip(".") not in s["lead"] else "")
    here = cname(st, county)
    inside = county in s["counties"]
    if st == "CA" and not inside:
        return "part", f"Check your renewal notice in {here}.", ("The DMV's list of counties that need a smog certificate for renewal doesn't name it. Your notice says \u201cSmog Certification Required\u201d if you need one. "
                                                                 "Selling the car usually needs a smog check too.")
    if county in s["partial"]:
        return "part", f"Part of {here} is in the testing area.", "It's split by ZIP code. The official station site checks your exact address and vehicle."
    if inside:
        if s["kind"] == "both":
            return "yes", f"Yes. {here} needs safety and emissions.", s["lead"]
        if st == "UT":
            return "yes", f"Yes, {here} tests emissions.", "Vehicles six years old and older, every two years." if county == "Cache" else "Vehicles six years old and older, every year. Newer ones every two years: even model years in even years, odd in odd years."
        return "yes", f"Yes, {here} tests emissions.", f"{re.sub(',? registered in (those counties|Lake or Porter County|the 25 counties|the five parishes)', '', s['needs'][0].replace('in those counties or Baltimore City', 'here'))}. {s['freq']}"
    if st == "VA":
        return "yes", f"Safety yes, emissions no in {here}.", "Every 12 months. The state doesn't publish a list of safety stations: try a new car dealership, or a garage with the large white sign with blue lettering."
    if s["kind"] == "both":
        return "yes", f"Safety yes, emissions no in {here}.", s["lead"]
    extra = " Commercial vehicles still need a safety inspection." if st == "TX" else " From January 1, 2027, a $6 a year QR sticker that comes with your registration replaces the yearly inspection sticker." + (" New Orleans hadn't said what happens to its own brake tag in 2027 when we checked." if county == "Orleans" else "") if st == "LA" else " Diesels are different: parts of this county do test them, at a diesel station." if (st, county) == ("CO", "El Paso") else ""
    return "no", f"No emissions test in {here}.", f"{s['name']} only tests in some areas. {s['where']}{extra}"


def cost(st, county=""):
    s = BY[st]
    if st == "TX" and county:
        most = "11.50" if county in ("El Paso", "Travis", "Williamson") else "18.50"
        return f"Up to ${most} at the station. When you register, the state adds $2.75 for emissions and $7.50 that every car pays."
    if st == "NY" and county:
        return "$37 at most for a 1996 or newer car: $10 safety plus $27 emissions." if county in NYMA else "$21 at most for a 1996 or newer car: $10 safety plus $11 emissions."
    if st == "NC" and county and county not in s["counties"]:
        return "Up to $30 where the emissions test is included. Your county only needs the safety part, so ask the station for that price"
    if st == "UT" and county == "Utah":
        return "Each station sets its own price, most of them $35 to $50. The county publishes it, so you can see it next to each station."
    if st == "UT" and county:
        return "Each station sets its own price, so ask before you go."
    if st == "NV" and county in ("Clark", "Washoe"):
        return f"Up to ${'84.50' if county == 'Clark' else '77.00'} for a gas car or light truck in 2027, certificate included."
    if st == "OR" and county:
        fee = {"Jackson": "$20 for the DEQ test", "Multnomah": "$25 for the DEQ test", "Washington": "$25 for the DEQ test", "Clackamas": "$25 for the DEQ test"}.get(county, "$25 for the DEQ test in the Portland area, $20 around Medford")
        return f"{fee}. A DEQ Too shop adds its own fee, shown next to each one."
    return ". ".join(s["cost"][:2]) + "." if s["cost"] else ""


def price(st, county=""):
    """The cost line for the answer box. Where no official page gives a price, it says so."""
    return cost(st, county) or "No official page gives a price. Ask the station before you go."


def tidy(s):
    """Official lists typed in a hurry: 'Smith Auto , Inc.', 'Main St_suite 3', 'Unit# c'. Only spacing and stray punctuation change."""
    s = re.sub(r"_(?!dba\b)([a-z])", lambda m: " " + m[1].upper(), s)
    s = re.sub(r"[*_]", " ", s)
    s = re.sub(r"\bLlc\b", "LLC", re.sub(r"\bPo Box\b", "PO Box", s))
    s = re.sub(r"(?i)\b(ste|suite|unit)\.?\s*#\s*", r"\1 ", s)
    s = re.sub(r"(?<=\w)#", " #", re.sub(r"#\s+", "#", s))
    s = re.sub(r"(?i)(#|\b(?:ste|suite|unit) )([a-z])\b(?!')", lambda m: m[1] + m[2].upper(), s)
    s = re.sub(r",+", ",", re.sub(r"\s+(?=[,.;])", "", s))
    s = re.sub(r"[,;](?=[^\s\d])|(?<=\w)\.(?=[A-Z][a-z]{2})(?!Com\b)", lambda m: m[0] + " ", s)
    return re.sub(r"^[^\w#(]+|[\s.,;-]+$", "", re.sub(r"\s+", " ", s)) or s


def km(a, b):
    la, lb = math.radians(a[0]), math.radians(b[0])
    h = math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def county_worth(st, rows, cities):
    """False when the page would only repeat its one city, like Kings County and Brooklyn."""
    if st in FULL_COUNTY and rows and rows[0]["county"] in BY[st]["counties"]:
        return True
    big = {r["city"] for r in rows if cities[st, r["city"]]["page"]}
    small = sum(not cities[st, r["city"]]["page"] for r in rows)
    return len(rows) >= MIN_COUNTY and (len(big) != 1 or small >= MIN_COUNTY)


def load(fill=True):
    """`fill` adds the ZIP codes of data/zip_fill.json to the stations whose list gives none."""
    zips = json.loads((ROOT / "data" / "zips.json").read_text(encoding="utf-8"))
    by_place = defaultdict(list)
    for z, (st, _, pl, lat, lon) in zips.items():
        if lat is not None:
            by_place[st, pl].append((lat, lon))
    published = json.loads((ROOT / "data" / "lastmod.json").read_text(encoding="utf-8"))
    stations = {f.stem.upper(): list(csv.DictReader(open(f, encoding="utf-8"))) for f in sorted((ROOT / "data" / "stations").glob("*.csv"))}
    coords = json.loads((ROOT / "data" / "coords.json").read_text(encoding="utf-8"))
    extra = json.loads((ROOT / "data" / "zip_fill.json").read_text(encoding="utf-8")) if fill else {}
    for st, rows in stations.items():
        for r in rows:
            k = f"{r['address']}|{r['city']}|{r['zip']}"
            r["pos"] = coords.get(st, {}).get(k)
            r["zip"] = r["zip"] or extra.get(st, {}).get(k, "")
            if fill:  # the keys of coords.json and zip_fill.json need the text as the state wrote it
                r["name"], r["address"] = tidy(r["name"]), tidy(r["address"])
    cities, counties = {}, {}
    for st, rows in stations.items():
        groups, cgroups = defaultdict(list), defaultdict(list)
        for r in rows:
            groups[r["city"]].append(r)
            cgroups[r["county"]].append(r)
        for name, rs in groups.items():
            pts = [zips[r["zip"]][3:] for r in rs if r["zip"] in zips and zips[r["zip"]][3] is not None] or by_place.get((st, name)) or [r["pos"] for r in rs if r["pos"]]
            pos = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) if pts else None
            c = dict(st=st, name=name, county="St. Louis City" if (st, name) == ("MO", "St. Louis") else Counter(r["county"] for r in rs).most_common(1)[0][0], rows=sorted(rs, key=lambda r: (r["type"] in PARTNER, not r["name"][0].isalpha(), r["name"].lower())),
                     pos=pos, url=f"{state_url(st)}{slug(name)}/")
            c["page"] = len(rs) >= (KEEP_CITY if c["url"] in published else MIN_CITY) or st in NETWORK and any(r["type"] not in PARTNER for r in rs)
            cities[st, name] = c
        for name, rs in cgroups.items():
            if st == "DC":
                continue
            counties[st, name] = dict(st=st, name=name, rows=rs, url=f"{state_url(st)}{slug(cname(st, name))}/", page=county_worth(st, rs, cities) and st not in NETWORK)
    cities["DC", "Washington"]["page"] = False  # the D.C. page already lists everything
    return zips, stations, cities, counties
