"""Turn the official downloads into data/stations/<state>.csv. Usage: python scripts/import_stations.py RAW_DIR

Raw files (see README for the links): ca.tsv (California DCA), ny.csv, nj.csv, md.csv, az.json, tx.json, slc.txt.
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


def fix_typos(rows):
    """A city spelled once or twice, one slip away from a big city that shares its ZIP code, is a typo ("Brookyln")."""
    size = Counter(r["city"] for r in rows)
    by_zip = defaultdict(set)
    for r in rows:
        if r["zip"]:
            by_zip[r["zip"]].add(r["city"])
    for r in rows:
        if size[r["city"]] <= 2:
            for big in by_zip.get(r["zip"], ()):
                if size[big] >= 8 and SequenceMatcher(None, r["city"].lower(), big.lower()).ratio() > 0.82:
                    r["city"] = big


def write(code, rows):
    rows = list(rows)
    fix_typos(rows)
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
    for x in csv.DictReader(open(RAW / "md.csv")):
        m = re.match(r"(.+?),\s*([A-Za-z ]+?),?\s*(?:MD,?)?\s*(\d{5})", x["address"])
        cty = re.sub(r"\s+MD$", "", m[2])
        county = re.sub(r",.*| - VEIP.*", "", x["name"]).replace(" County", "").replace(" East", "")
        hours = x["hours"].replace(" ;", "; ").replace("a.m.", "am").replace("p.m.", "pm").replace("p.m", "pm").replace("am to ", " am - ").replace("00pm", "00 pm").replace("Mon-Thu-Fri", "Mon, Thu, Fri").replace("Tue-Wed", "Tue, Wed")
        yield row(x["name"].replace(" - VEIP Station", "") + " VEIP station", m[1], cty, m[3], county, x["phone"], "Self-service kiosk" if x["kiosk"] == "Yes" else "", re.sub(r"\s+", " ", hours).strip(), keep=True)


def az():
    for f in json.load(open(RAW / "az.json"))["features"]:
        a = f["attributes"]["ADDRESS"]
        m = re.match(r"(.+?),\s*([A-Za-z ]+?),\s*(?:AZ)?\s*(\d{5})", a)
        if not m:
            print("skip", a)
            continue
        code = f["attributes"]["ID"]
        yield row(f"{m[2]} emissions station {code}", m[1], m[2], m[3], "Pima" if code.startswith("P") else "Pinal" if m[2] == "Apache Junction" else "Maricopa", keep=True)


def tx():
    for county, rows in json.load(open(RAW / "tx.json")).items():
        for n, a, c, p, t in rows:
            if "OBD" in t:
                yield row(n, a, c, "", title(county), p, "Commercial inspections too" if "C" in t.replace("OBD", "") else "")


def ut():
    for line in open(RAW / "slc.txt"):
        m = re.match(r"(\S.*?)\s{2,}(\S.*?)\s{2,}(\S.*?)\s{2,}(84\d{3})\s+(\(\d{3}\) ?\d{3}-\d{4})?", line)
        if m:
            yield row(m[1], m[2], m[3], m[4], "Salt Lake", m[5])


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


def hand(code):
    """Short lists typed from an official page (see data/hand/*.csv and the README for the link and date)."""
    return list(csv.DictReader(open(OUT.parent / "hand" / f"{code}.csv", encoding="utf-8")))


if __name__ == "__main__":
    for fn in (ca, ny, nj, md, az, tx, ut, ga, va, nv, nc):
        if len(sys.argv) < 3 or fn.__name__ in sys.argv[2:]:
            write(fn.__name__, fn())
    for f in sorted((OUT.parent / "hand").glob("*.csv")):
        write(f.stem, hand(f.stem))
