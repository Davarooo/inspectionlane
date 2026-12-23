"""Turn the official downloads into data/stations/<state>.csv. Usage: python scripts/import_stations.py RAW_DIR [state ...]

The raw files are the ones fetch_finders.py saves.
Only businesses are kept. Personal licenses (technicians, inspectors) are never imported.
"""
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

RAW = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "data" / "stations"
TODAY = date.today()
FIELDS = ["name", "address", "city", "zip", "county", "phone", "type", "hours"]
UP = {"LLC", "MVC", "ABC", "ASAP", "AJ", "NTB", "WNY", "DFW", "AA", "EZ", "LHM", "DCH", "BBC", "AFB", "II", "III", "IV", "USA", "BMW", "GMC", "VW", "NE", "NW", "SE", "SW", "FM", "US", "TX", "NY", "NJ", "CA", "AAA", "BP", "LP", "LLP", "PC", "DBA", "SR", "IH", "RV"}
LOW = {"of", "and", "the", "at", "in", "on", "de", "la"}
CITY_FIX = {"Marieta": "Marietta", "Dectaur": "Decatur", "John’s Creek": "Johns Creek", "Sugarhill": "Sugar Hill", "Suwanne": "Suwanee", "Dalls": "Dallas", "Brookyln": "Brooklyn", "De Soto": "DeSoto", "Elpaso": "El Paso", "Leauge City": "League City", "Rosenburg": "Rosenberg", "Channel View": "Channelview", "Laporte": "La Porte", "Crossroads": "Cross Roads",
            "Lackland Afb": "Lackland AFB",
            "Mc Kinney": "McKinney", "Mckinney": "McKinney", "Desoto": "DeSoto", "Mclean": "McLean", "Mcfarland": "McFarland", "Mcgregor": "McGregor", "Mcallen": "McAllen",
            "Ft Worth": "Fort Worth", "Ft. Worth": "Fort Worth", "La Canada": "La Canada Flintridge", "N Hollywood": "North Hollywood", "So San Francisco": "South San Francisco", "S San Francisco": "South San Francisco",
            "Winston Salem": "Winston-Salem", "N Wilkesboro": "North Wilkesboro", "N. Wilkesboro": "North Wilkesboro", "Mt Vernon": "Mount Vernon", "Mt Kisco": "Mount Kisco", "Pt Jefferson": "Port Jefferson"}


def title(s):
    s = re.sub(r"\s+", " ", (s or "").replace("\\", "")).strip(" ,")
    s = re.sub(r",(?=[A-Za-z])", ", ", s)
    words = []
    for i, w in enumerate(s.split(" ")):
        bare = re.sub(r"[^A-Za-z0-9]", "", w)
        if bare.upper() in UP or (re.search(r"\d", bare) and not re.fullmatch(r"\d+(st|nd|rd|th)", bare, re.I)) or re.fullmatch(r"([A-Za-z][.&])+[A-Za-z]?\.?", w):
            words.append(w.upper())
        elif i and bare.lower() in LOW:
            words.append(w.lower())
        else:
            t = "-".join(p[:1].upper() + p[1:].lower() for p in w.split("-"))
            t = re.sub(r"([&/(.])([a-z])", lambda m: m[1] + m[2].upper(), t)
            t = re.sub(r"^#([a-z])$", lambda m: "#" + m[1].upper(), t)
            words.append(re.sub(r"^Mc([a-z])", lambda m: "Mc" + m[1].upper(), t))
    return " ".join(words)


def city(s):
    c = title(re.sub(r",.*$|\s+(TX|\d{5})$", "", s or "").rstrip("."))
    return CITY_FIX.get(c, c)


def phone(s):
    d = re.sub(r"\D", "", s or "")
    return f"({d[:3]}) {d[3:6]}-{d[6:]}" if len(d) == 10 and d[0] not in "01" else ""


def row(name, address, cty, z="", county="", ph="", kind="", hours="", keep=False):
    return dict(name=name if keep else title(name), address=title(address), city=city(cty), zip=(z or "")[:5], county=county, phone=phone(ph), type=kind, hours=hours)


TOWNS = json.loads((OUT.parent / "towns.json").read_text(encoding="utf-8"))
# Postal names of neighborhoods that the Census has no entry for.
TOWNS["NY"] |= {t: ["Queens"] for t in ("Long Island City,Springfield Gardens,Jackson Heights,South Ozone Park,Ozone Park,South Richmond Hill,Richmond Hill,Forest Hills,St. Albans,Cambria Heights,College Point,East Elmhurst,"
                                        "Elmhurst,Rockaway Park,Rockaway Beach,Far Rockaway,Howard Beach,Fresh Meadows,Floral Park,Queens Village,Woodhaven,Flushing,Jamaica").split(",")}
TOWNS["NY"] |= {"Preston Hollow": ["Albany"], "Jefferson Valley": ["Westchester"]}
TOWNS["CA"] |= {"La Crescenta": ["Los Angeles"]}
ALIAS = {"NY": {"Lic": "Long Island City", "Li City": "Long Island City", "Nyc Manhattan": "New York", "Manhattan": "New York", "NY": "New York",
                "Crnton on Hdsn": "Croton-on-Hudson", "Crtn on Hdsn": "Croton-on-Hudson", "Crtn on Hudsn": "Croton-on-Hudson", "Croton": "Croton-on-Hudson", "Hastng on Hud": "Hastings-on-Hudson", "Hastngs on Hud": "Hastings-on-Hudson",
                "Hsting on Hdsn": "Hastings-on-Hudson", "Cornwall on Hd": "Cornwall-on-Hudson", "Briarcliff": "Briarcliff Manor", "North Tarrytown": "Sleepy Hollow", "Guildrlnd Ct": "Guilderland Center", "Feurabush": "Feura Bush",
                "Harpursvile": "Harpursville", "Champlian": "Champlain", "Clinton Cors": "Clinton Corners", "Standfordville": "Stanfordville", "Bernhard Bay": "Bernhards Bay", "Middlegrove": "Middle Grove", "Highland Hills": "Highland Mills",
                "West Hampton Bech": "Westhampton Beach", "Wht Sulphr Springs": "White Sulphur Springs", "Upr Grandview": "Upper Grandview", "Rockville": "Rockville Centre", "Long Island": "Long Island City"}, "UT": {"West Valley": "West Valley City"}}
SHORT = dict(HTS="Heights", HGTS="Heights", HGHTS="Heights", STA="Station", STN="Station", STATN="Station", PK="Park", PRK="Park", SPGS="Springs", SPG="Springs", SPRGS="Springs", SPNGS="Springs", SPRNG="Springs", FLS="Falls", CTR="Center", CNTR="Center",
             LK="Lake", LKS="Lakes", JCT="Junction", JUNCT="Junction", FT="Fort", MTN="Mountain", CTY="City", BCH="Beach", HBR="Harbor", VLY="Valley", HVN="Haven", CRK="Creek", TWP="Township", GDNS="Gardens", BRG="Bridge", BRDG="Bridge", BR="Bridge",
             PLNS="Plains", CLFS="Cliffs", CL="Cliffs", PT="Point", VLG="Village", MNR="Manor", MANR="Manor", CRTHSE="Court House", CH="Court House")
FIRST = {"N": "North", "NO": "North", "S": "South", "SO": "South", "E": "East", "W": "West", "PT": "Port", "PRT": "Port", "MT": "Mount", "ST": "St.", "SAINT": "St.", "STE": "Ste.", "FT": "Fort"}


def letters(s):
    return re.sub(r"[^a-z]", "", re.sub(r"\bsaint\b", "st", s.lower()))


def spelled_out(name):
    w = [re.sub(r"\W", "", x).upper() for x in name.split()]
    return " ".join([FIRST.get(w[0], name.split()[0]) if len(w) > 1 else name] + [SHORT.get(x, y) for x, y in zip(w[1:], name.split()[1:])])


def shortens(a, b):
    """True when each word of `a` is a cut down version of the same word of `b`: 'Prt Jffrsn Sta', 'Port Jefferson Station'."""
    a, b = [[letters(x) for x in s.split()] for s in (a, b)]

    def fits(x, y):
        rest = iter(y)
        return x[:1] == y[:1] and all(c in rest for c in x)
    return len(a) == len(b) > 1 and all(fits(x, y) for x, y in zip(a, b))


def official(name, county, towns):
    """The official spelling of a town written short or with a slip, or the same name when nothing fits for sure."""
    if name in towns:
        return name
    same = {}
    for t, cs in towns.items():
        same.setdefault(letters(t), []).append((county not in cs, t))
    full = spelled_out(name)
    for x in (name, full):
        if letters(x) in same:
            return min(same[letters(x)])[1]
    here = [t for t, cs in towns.items() if county in cs]
    short = [t for t in here if shortens(full, t) or shortens(name, t)]
    if len(short) == 1:
        return short[0]
    close = [(SequenceMatcher(None, letters(full), letters(t)).ratio(), t) for t in here if letters(t)[:1] == letters(full)[:1]]
    close = sorted((c for c in close if c[0] >= .89), reverse=True)
    if close and len(full) > 6 and full.split()[0][:4] not in ("Nort", "Sout", "East", "West"):
        return close[0][1]
    return full


def fix_towns(st, rows):
    """One spelling per town, or a town ends up with several half empty pages ("Bayshore" and "Bay Shore")."""
    size = Counter(r["city"] for r in rows)
    towns = dict(TOWNS[st])
    for r in rows:  # postal names that aren't Census places count too, when several stations agree and nothing is cut short
        if size[r["city"]] >= 3 and spelled_out(r["city"]) == r["city"] and all(re.search("[aeiouy]", w.lower()) for w in r["city"].split()):
            if not any(letters(r["city"]) == letters(t) for t in TOWNS[st]) and official(r["city"], r["county"], TOWNS[st]) == r["city"]:
                towns.setdefault(r["city"], []).append(r["county"])
    memo = {}
    for r in rows:
        k = r["city"], r["county"]
        if k not in memo:
            alias = ALIAS.get(st, {})
            name = official(alias.get(k[0], k[0]), k[1], towns)
            memo[k] = alias.get(name, name)
        r["city"] = memo[k]
    # What is left once or twice, one slip away from a big city in the same ZIP code, is a typo ("Brookyln").
    size, by_zip = Counter(r["city"] for r in rows), defaultdict(set)
    for r in rows:
        if r["zip"] and size[r["city"]] >= 8:
            by_zip[r["zip"]].add(r["city"])
    for r in rows:
        if size[r["city"]] <= 2 and r["city"] not in TOWNS[st]:
            like, big = max(((SequenceMatcher(None, r["city"].lower(), b.lower()).ratio(), b) for b in by_zip.get(r["zip"], ())), default=(0, ""))
            if like > .82:
                r["city"] = big


def write(code, rows):
    rows = list(rows)
    fix_towns(code.upper(), rows)
    seen, out = set(), []
    for r in rows:
        k = (r["name"].lower(), r["address"].lower(), r["city"].lower())
        if r["name"] and r["address"] and r["city"] and k not in seen:
            seen.add(k)
            out.append(r)
    out.sort(key=lambda r: (r["county"], r["city"], r["zip"], r["name"]))
    with open(OUT / f"{code}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(code, len(out))


def later(mdy):
    try:
        m, d, y = map(int, re.split(r"[-/]", mdy))
        return date(y, m, d) >= TODAY
    except ValueError:
        return False


def ca():
    for x in csv.DictReader(open(RAW / "ca.tsv", encoding="latin1"), delimiter="\t"):
        kind = {"Smog Station - Test & Repair": "Test and repair", "Smog Station - Test Only": "Test only"}.get(x["License Type"])
        if kind and x["Indiv/Org"] == "O" and x["License Status"] == "Active" and later(x["Expiration Date"]) and x["State"] == "CA":
            yield row(x["Org/Last Name"], " ".join([x["Address Line 1"], x["Address Line 2"]]), x["City"], x["Zip"], x["County"].title(), "", kind)


NY = dict(ALBA="Albany", ALLE="Allegany", BRON="Bronx", BROO="Broome", CATT="Cattaraugus", CAYU="Cayuga", CHAU="Chautauqua", CHEM="Chemung", CHEN="Chenango", CLIN="Clinton",
          COLU="Columbia", CORT="Cortland", DELA="Delaware", DUTC="Dutchess", ERIE="Erie", ESSE="Essex", FRAN="Franklin", FULT="Fulton", GENE="Genesee", GREE="Greene", HAMI="Hamilton",
          HERK="Herkimer", JEFF="Jefferson", KING="Kings", LEWI="Lewis", LIVI="Livingston", MADI="Madison", MONR="Monroe", MONT="Montgomery", NASS="Nassau", NEWY="New York", NIAG="Niagara",
          ONEI="Oneida", ONON="Onondaga", ONTA="Ontario", ORAN="Orange", ORLE="Orleans", OSWE="Oswego", OTSE="Otsego", PUTN="Putnam", QUEE="Queens", RENS="Rensselaer", RICH="Richmond",
          ROCK="Rockland", SARA="Saratoga", SCHE="Schenectady", SCHO="Schoharie", SCHU="Schuyler", SENE="Seneca", STLA="St. Lawrence", STEU="Steuben", SUFF="Suffolk", SULL="Sullivan",
          TIOG="Tioga", TOMP="Tompkins", ULST="Ulster", WARR="Warren", WASH="Washington", WAYN="Wayne", WEST="Westchester", WYOM="Wyoming", YATE="Yates")


def ny():
    for x in csv.DictReader(open(RAW / "ny.csv")):
        if x["business_type"] == "ISP" and later(x["expiration_date"]) and x["facility_state"] == "NY" and x["facility_county"] in NY:
            yield row(x["facility_name"] + " " + x["facility_name_overflow"], x["facility_street"], x["facility_city"], x["facility_zip_code"], NY[x["facility_county"]])


def nj():
    for x in csv.DictReader(open(RAW / "nj.csv")):
        kind = {"State Inspection Facility": "State station", "Private Inspection Facility": "Private garage"}.get(x["type"])
        if kind and x["inspection_type"] != "Diesel Only":
            name = ("NJ MVC " + title(x["st_nm"]) + " inspection station") if kind == "State station" else x["st_nm"]
            r = row(name, x["adr_street"], x["adr_city"], x["zip"].zfill(5), x["county"].title(), x["phone_no"], kind, keep=kind == "State station")
            yield r


def md():
    return points("md", md_rows())


def md_rows():
    for x in csv.DictReader(open(RAW / "md.csv")):
        m = re.match(r"(.+?),\s*([A-Za-z ]+?),?\s*(?:MD,?)?\s*(\d{5})", x["address"])
        cty = re.sub(r"\s+MD$", "", m[2])
        county = re.sub(r",.*| - VEIP.*", "", x["name"]).replace(" County", "").replace(" East", "")
        hours = x["hours"].replace(" ;", "; ").replace("a.m.", "am").replace("p.m.", "pm").replace("p.m", "pm").replace("am to ", " am - ").replace("00pm", "00 pm").replace("Mon-Thu-Fri", "Mon, Thu, Fri").replace("Tue-Wed", "Tue, Wed")
        yield row(x["name"].replace(" - VEIP Station", "") + " VEIP station", m[1], cty, m[3], county, x["phone"], "Self-service kiosk" if x["kiosk"] == "Yes" else "", re.sub(r"\s+", " ", hours).strip(), keep=True), [float(x["pointy"]), float(x["pointx"])]


AZ_ZIP = {"M01": "85306", "M13": "85286", "M14": "85374"}  # as myazcar.com, the station operator, gives them


def az():
    for f in json.load(open(RAW / "az.json"))["features"]:
        a = f["attributes"]["ADDRESS"]
        m = re.match(r"(.+?),\s*([A-Za-z ]+?),\s*(?:AZ)?\s*(\d{5})", a)
        if not m:
            print("skip", a)
            continue
        code = f["attributes"]["ID"]
        yield row(f"{m[2]} emissions station {code}", m[1], m[2], AZ_ZIP.get(code, m[3]), "Pima" if code.startswith("P") else "Pinal" if m[2] == "Apache Junction" else "Maricopa", keep=True)


def tx():
    for county, rows in json.load(open(RAW / "tx.json")).items():
        for n, a, c, p, t in rows:
            if "OBD" in t:
                yield row(n, a, c, "", title(county), p, "Commercial inspections too" if "C" in t.replace("OBD", "") else "")


ZIPS = json.loads((OUT.parent / "zips.json").read_text(encoding="utf-8"))
UT_CLOSED = re.compile(r"school district|\bafb\b|hafb|air force|enbridge|closed|\bmobile|on demand|on the spot", re.I)  # fleets, places behind a gate and services that come to you


def money(x):
    return f"${x:g}" if x == int(x) else f"${x:.2f}"


def ut():
    for line in open(RAW / "slc.txt"):
        m = re.match(r"(\S.*?)\s{2,}(\S.*?)\s{2,}(\S.*?)\s{2,}(84\d{3})\s+(\(\d{3}\) ?\d{3}-\d{4})?", line)
        if m:
            yield row(m[1], m[2], m[3], m[4], "Salt Lake", m[5])
    d = json.load(open(RAW / "ut.json"))
    for name, address, town, z, ph in d["Davis"]:
        if "Davis" in ZIPS.get(z, ("", []))[1] and not UT_CLOSED.search(f"{name} {town}"):
            address = re.sub(r"(\bWeb\b|, Kaysville).*", "", address)
            yield row(name, address, {"HAFB": "Hill AFB", "Farminton": "Farmington"}.get(title(town), town), z, "Davis", ph)
    for name, address, town, z, ph, fee, old in d["Utah"]:
        if not UT_CLOSED.search(name):
            says = f"Test fee: {money(fee)}" + (f" ({money(old)} for 1995 and older)" if old and old != fee else "") if fee else ""
            yield row(name, address, town, z, "Utah", ph, hours=says)
    for f in sorted((OUT.parent / "hand" / "ut").glob("*.csv")):
        yield from csv.DictReader(open(f, encoding="utf-8"))


def trade(name):
    """'CTC GROUP DBA VININGS VICTORY CARWASH' is known on the street by its second name."""
    return re.split(r"\s+D/?B/?A\.?:?\s+", name, flags=re.I)[-1]


def points(code, rows):
    """Keep the position published in the state's own finder (data/points), for stations the address match can't place."""
    rows = list(rows)
    keep = {f"{r['address']}|{r['city']}|{r['zip']}": p for r, p in rows if p}
    (OUT.parent / "points").mkdir(exist_ok=True)
    (OUT.parent / "points" / f"{code}.json").write_text(json.dumps(keep, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    return [r for r, _ in rows]


def ga():
    def rows():
        for county, items in json.load(open(RAW / "ga.json")).items():
            for name, ph, addr, lat, lon in items:
                m = re.match(r"(.+), GA$", addr[-1])
                yield row(trade(name), " ".join(addr[:-1]), m[1], "", {"Dekalb": "DeKalb"}.get(county, county), ph), [lat, lon]
    return points("ga", rows())


def va():
    zips = json.loads((OUT.parent / "zips.json").read_text(encoding="utf-8"))

    def rows():
        for x in json.load(open(RAW / "va.json")):
            if x["IsClosed"] or re.search(r"test test|qa$", x["Name"], re.I):  # test records of the site itself
                continue
            here = [c for c in zips[x["Zip"][:5]][1] if c in VA] or zips[x["Zip"][:5]][1]
            town = x["City"].strip().replace("Fairfax City", "Fairfax").replace("Baileys Crossroads", "Falls Church")
            # its opening hours are the same made-up week for every station, so they are left out
            yield row(x["Name"], " ".join([x["Address1"], x["Address2"] or ""]), town, x["Zip"], here[0], x["Phone"], {"Inspection/Repair": "Test and repair"}.get(x["TypeDisplay"], ""), keep=not x["Name"].isupper()), [x["Latitude"], x["Longitude"]]
    return points("va", rows())


VA = ["Arlington", "Fairfax", "Loudoun", "Prince William", "Stafford", "Alexandria (city)", "Fairfax (city)", "Falls Church (city)", "Manassas (city)", "Manassas Park (city)"]


def nv():
    for name, a, c, z, county, ph, repair, reg, diesel in json.load(open(RAW / "nv.json")):
        kind = [t for t, on in (("Repairs too", repair), ("Renews registration", reg), ("Tests diesel", diesel)) if on == "YES"]
        yield row(trade(name), a, {"N LAS VEGAS": "North Las Vegas"}.get(c, c), z, county.title(), ph, ", ".join(kind))


def nc():
    def rows():
        for x in json.load(open(RAW / "nc.json")):
            p = [float(v) for v in x["geopoint"].split()] if re.match(r"\d+\.\d+ -\d+", x["geopoint"]) else None
            town = re.sub(r"^Mt\.? ", "Mount ", title(x["city"]))
            yield row(trade(x["name"]), x["address"], NC_CITY.get(town, town), x["zip"], NC.get(x["county"], x["county"].title()), "", {"S": "Safety only"}.get(x["type"], "")), p
    return points("nc", rows())


NC = {"MCDOWELL": "McDowell"}
NC_CITY = {"New Port": "Newport", "Powells Point": "Powell's Point", "Nagshead": "Nags Head", "Lagrange": "La Grange"}


ZIPS = json.loads((OUT.parent / "zips.json").read_text(encoding="utf-8"))
ZIP_SPOTS = {}


def county_of(st, z, pos=None, first=()):
    """County of a ZIP code. When it spans several, the ones in `first` win. A ZIP code the Census doesn't map uses the closest one."""
    if ZIPS.get(z, [""])[0] != st:
        spots = ZIP_SPOTS.setdefault(st, [(v[3], v[4], k) for k, v in ZIPS.items() if v[0] == st and v[3] is not None])
        if not pos:
            return None
        z = min(spots, key=lambda s: (s[0] - pos[0]) ** 2 + (s[1] - pos[1]) ** 2)[2]
    return next((c for c in ZIPS[z][1] if c in first), ZIPS[z][1][0])


def clock(t):
    h, m = int(t[:2]), t[3:5]
    return f"{h % 12 or 12}{'' if m == '00' else ':' + m} {'am' if h < 12 else 'pm'}"


def week(days):
    """[Sunday, Monday, ...] -> 'Mon to Fri: 8 am - 5 pm; Sat: 8 am - 1 pm; Sun: Closed'"""
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    said = ["Closed" if d["IsZero"] else f"{clock(d['Start'])} - {clock(d['End'])}" for d in days[1:] + days[:1]]
    out, i = [], 0
    while i < 7:
        j = i
        while j < 6 and said[j + 1] == said[i]:
            j += 1
        out.append((names[i] if i == j else f"{names[i]} {'and' if j == i + 1 else 'to'} {names[j]}") + ": " + said[i])
        i = j + 1
    return "; ".join(out)


def opus(st, first=(), kinds=None):
    for x in json.load(open(RAW / f"{st.lower()}.json")):
        pos = [x["Latitude"], x["Longitude"]]
        if not x["IsClosed"]:
            yield row(trade(x["Name"]), " ".join([x["Address1"], x["Address2"] or ""]), x["City"], x["Zip"], county_of(st, x["Zip"][:5], pos, first), x["Phone"], (kinds or {}).get(x["TypeDisplay"], ""),
                      week(x["WeeklySchedule"]), keep=not x["Name"].isupper()), pos


def wi():
    return points("wi", opus("WI", ("Kenosha", "Milwaukee", "Ozaukee", "Racine", "Sheboygan", "Washington", "Waukesha")))


def ct():
    return points("ct", opus("CT", (), {"Full Service": "Full service"}))


BOSTON = {"DORCHESTER", "WEST ROXBURY", "ROSLINDALE", "BRIGHTON", "HYDE PARK", "ROXBURY", "ALLSTON", "EAST BOSTON", "JAMAICA PLAIN", "MATTAPAN", "SOUTH BOSTON", "CHARLESTOWN"}


def ma():
    def rows():
        for x in json.load(open(RAW / "ma.json")):
            if x["StationType"] in ("Class A", "Class B", "Class D") and x["State"] not in ("NY", "WI"):  # these inspect ordinary cars; C, E and F are commercial, M is motorcycles
                pos = [float(x["Lat"]), float(x["Lon"])]
                pos = pos if 41 < pos[0] < 43 else None
                county = county_of("MA", x["Zip"][:5], pos)
                if county:
                    part = x["City"].strip().upper() in BOSTON  # neighborhoods go on the Boston page, named in the address
                    yield row(trade(x["Name"]), x["Address"] + (", " + x["City"].strip() if part else ""), "BOSTON" if part else x["City"], x["Zip"], county, x["Phone"]), pos
                else:
                    print("skip", x)
    return points("ma", rows())


MO_CITY = {"REPUBLIC`": "REPUBLIC", "HIGHRIDGE": "HIGH RIDGE", "LAMONTE": "LA MONTE", "LAKE ST LOUIS": "LAKE ST. LOUIS"}


def mo():
    for name, address, town, z, ph, vehicles, kind in json.load(open(RAW / "mo.json")):
        if "Only" in vehicles:  # motorcycles only, commercial only
            continue
        both = "Emissions" in kind
        county = county_of("MO", z[:5], None, ("St. Louis City", "St. Louis", "St. Charles", "Jefferson") if both else ())
        if county:
            yield row(trade(name), address, MO_CITY.get(town, re.sub(r"^(ST|SAINT|STE)\.? ", lambda m: "STE. " if m[1] == "STE" else "ST. ", town.upper())), z, county, ph, "Safety and emissions" if both else "")
        else:
            print("skip", name, address, town, z)


def ri():
    for name, address, town, z, ph, diesel in json.load(open(RAW / "ri.json")):
        z = "" if z == "02884" else z  # not a real ZIP code
        town = re.sub(r".*\((.+)\)|.* - (.+)", lambda m: m[1] or m[2], town).replace("Crasnton", "Cranston")
        yield row(trade(name), address, town, z, county_of("RI", z) or {"": "Kent", "02802": "Providence", "02883": "Washington"}[z], ph, "Diesel too" if diesel == "Yes" else "", keep=not name.isupper())


# Villages that aren't towns of their own.
VT_PLACES = {v: c for c, vs in {
    "Windham": ["West Dover", "East Dover", "Westminster Station"], "Bennington": ["Bondville", "West Rupert"], "Rutland": ["Cuttingsville", "Center Rutland", "Bomoseen"],
    "Windsor": ["Bridgewater Corners", "Taftsville", "West Hartford"], "Franklin": ["East Fairfield", "Montgomery Center", "Highgate Springs"],
    "Orange": ["South Strafford", "Randolph Center", "North Thetford", "Post Mills", "East Corinth"], "Chittenden": ["Jonesville", "Underhill Center", "Essex Center"],
    "Addison": ["North Ferrisburgh"], "Caledonia": ["East Hardwick"], "Orleans": ["Craftsbury Common", "East Charleston"]}.items() for v in vs}


def vt():
    """The finder gives town names without ZIP codes: the county comes from the Census list of towns (vt_towns.txt)."""
    towns = {}
    for line in open(RAW / "vt_towns.txt", encoding="utf-8"):
        f = line.split("|")
        if f[0] == "VT":
            towns[re.sub(r" (town|city|gore|grant)$", "", f[6]).replace("St. ", "Saint ").lower()] = f[3].replace(" County", "")
    towns |= {v[2].replace("St. ", "Saint ").lower(): v[1][0] for v in ZIPS.values() if v[0] == "VT" and v[2] and v[2].replace("St. ", "Saint ").lower() not in towns}
    for name, where, ph, _ in json.load(open(RAW / "vt.json")):
        address, _, town = where.rpartition(", ")
        town = re.sub(r"\bST\.? (?=[A-Z])", "Saint ", town.strip(), flags=re.I)
        town = {"Essex Ctr": "Essex Center", "Alburg": "Alburgh"}.get(town.title(), town)
        county = towns.get(town.lower()) or VT_PLACES.get(town.title())
        if county:
            yield row(trade(name), address, town.replace("Saint ", "St. "), "", county, ph)
        else:
            print("skip", name, "|", where)


def nm():
    def rows():
        for name, address, town, z, ph, kind, lat, lon in json.load(open(RAW / "nm.json")):
            if kind.startswith(("Public", "Dealership")):
                yield row(name, address, town, z, county_of("NM", z[:5], None, ("Bernalillo",)), ph, {"Public - Inspection Only": "Test only", "Public - Inspection & Repair": "Test and repair"}.get(kind, "")), [float(lat), float(lon)]
    return points("nm", rows())


PA_CITY = {"DU BOIS": "DuBois", "DUBOIS": "DuBois", "PEACHBOTTOM": "Peach Bottom", "MT. POCONO": "Mount Pocono", "BALA- CYNWYD": "Bala Cynwyd", "BALA-CYNWYD": "Bala Cynwyd", "WINDGAP": "Wind Gap", "EIGHTYFOUR": "Eighty Four",
           "KNG OF PRUSSIA": "King of Prussia", "WASHINGTONVL": "Washingtonville"}


def pa():
    for county, name, where, ph, cars, emissions in json.load(open(RAW / "pa.json")):
        m = re.match(r"(.+?)\s*(?:P\.? ?O\.? BOX \S+)?\s*,\s+([^,]+) PA (\d{5})", where)
        if cars and m and not re.match(r"P\.? ?O\.? BOX", m[1]):
            town = re.sub(r"^MC (?=[A-Z])", "MC", m[2])
            town = re.sub(r"^([NSEW]) ", lambda d: {"N": "NORTH ", "S": "SOUTH ", "E": "EAST ", "W": "WEST "}[d[1]], town)
            r = row(trade(name), m[1], town, m[3], {"MCKEAN": "McKean", "NORTHUMBERLAN D": "Northumberland"}.get(county, county.title()), ph, "Safety and emissions" if emissions else "")
            r["city"] = PA_CITY.get(town, r["city"])
            yield r


HI_CITY = {"Kailua-Kona": "Kailua Kona", "Kanohoe": "Kaneohe", "Honollulu": "Honolulu", "Kahuilui": "Kahului", "Hickam Afb": "Hickam AFB"}


def hi():
    for county, name, address, z, town, ph in json.load(open(RAW / "hi.json")):
        if not re.match(r"P\.? ?O\.? box", address, re.I):
            town = title(town.lower())
            yield row(name, address, HI_CITY.get(town, town), z, county, ph)


OH_CITY = {"Warrensville": "Warrensville Heights", "Warrensville Hts": "Warrensville Heights", "Cleveland Hts": "Cleveland Heights", "Auburn Twp": "Chagrin Falls", "Rootstown": "Ravenna", "N Olmsted": "North Olmsted", "N Ridgeville": "North Ridgeville", "Olmsted Twp": "Olmsted Township"}
OH_ZIP = {"10632 Auburn Rd": "44024", "5093 S Prospect St": "44272"}  # the station page and the kiosk page of the same site disagree


def oh_hours(s):
    s = re.sub(r"\*?by appointment only.*", "by appointment only", re.sub(r" - Power Outage[^;]*", "", s))
    s = re.sub(r"\bM ?- ?Fr?\b", "Mon to Fri:", re.sub(r"\bM ?- ?Sa\b", "Mon to Sat:", re.sub(r"\bM-Th\b", "Mon to Thu:", s)))
    s = re.sub(r"(?<!to )\bSa\b\.?", "; Sat:", re.sub(r"\bSu\b", "; Sun:", re.sub(r"(?<=\.) F (?=\d)", "; Fri: ", s)))
    s = re.sub(r"(\d) ?([ap])\.?m\b\.?", r"\1 \2m", re.sub(r"(\d) ?(AM|PM)\b", lambda m: f"{m[1]} {m[2].lower()}", s))
    s = re.sub(r"(\d) ?([ap])(?=[ ;-])", r"\1 \2m", s).replace(":00", "")
    s = re.sub(r" ?(?:-| to )(?= ?\d) ?", " - ", s.replace("24 Hours / 7 Days a Week", "Open 24 hours, 7 days a week"))
    return re.sub(r"\s*;[\s;]*", "; ", re.sub(r"\s+", " ", s)).strip("; ").replace(" by app", ", by app")


def oh():
    def rows():
        for company, name, where, ph, kind, hours, lat, lon in json.load(open(RAW / "oh.json")):
            address, town, z = re.match(r"(.+?)\s{2,}(.+?), (?:OH|Ohio) (\d{5})", where).groups()
            address = title(address.replace("1460W 130th", "1460 W 130th")).replace(".", "")
            town = OH_CITY.get(town, town)
            z = OH_ZIP.get(address, z)
            full, kiosk = "Full-Service" in kind, "Kiosk" in company
            company = f"E-Check station, {town}" if full else f"E-Check kiosk, {town}" if kiosk else company
            kind = "Full service and 24-hour kiosk" if full and "Self-Service" in kind else "Full service" if full else "Self-service kiosk" if kiosk else "OBD-only shop"
            county = next(c for c in [*(ZIPS[z][1] if z in ZIPS else []), *TOWNS["OH"].get(town, [])] if c in OH_COUNTIES)
            r = row(company, address, town, z, county, ph, kind, oh_hours(hours), keep=True)
            yield r, [round(lat, 6), round(lon, 6)]
    return points("oh", rows())


OH_COUNTIES = {"Cuyahoga", "Geauga", "Lake", "Lorain", "Medina", "Portage", "Summit"}


def hand(code):
    """Short lists typed from an official page (see data/hand/*.csv and the README for the link and date)."""
    return list(csv.DictReader(open(OUT.parent / "hand" / f"{code}.csv", encoding="utf-8")))


if __name__ == "__main__":
    for fn in (ca, ny, nj, md, az, tx, ut, ga, va, nv, nc, wi, ct, ma, mo, ri, vt, nm, pa, hi, oh):
        if len(sys.argv) < 3 or fn.__name__ in sys.argv[2:]:
            write(fn.__name__, fn())
    for f in sorted((OUT.parent / "hand").glob("*.csv")):
        if len(sys.argv) < 3 or f.stem in sys.argv[2:]:
            write(f.stem, hand(f.stem))
