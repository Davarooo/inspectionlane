"""Save the station lists that states only show through their own finder, map or PDF. Usage: python scripts/fetch_finders.py RAW_DIR [state ...]

One slow request at a time. Writes one <state>.json per state for import_stations.py. PA and HI are PDFs and need pdftotext (poppler).
"""
import html
import http.cookiejar
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

RAW = Path(sys.argv[1])
GA = "https://cleanairforce.app/forms/stations_findbycounty.cfm"
VA = "https://testing.virginiavip.org/FindATestCenter/GetStationGrid?centerLat=38.845&centerLon=-77.306&stationType=InspectionFacilities&searchFilter=&take=10000"
NV = "https://dmvapp.nv.gov/DMV/OBL/Business_Reports/Pages/BusinessLicenses.aspx?LT=EPES"
NC = "https://apps.ncdot.gov/dmv/emissions/Search.ashx?feed=json&searchTerm={}&searchField=zip&numberToReturn=800"
WI = "https://www.wisconsinvip2.org/FindATestCenter/GetStationGrid?centerLat=43.04&centerLon=-87.9&stationType=InspectionFacilities&searchFilter=&take=10000"
CT = "https://ctemissions.com/FindATestCenter/GetStationGrid?centerLat=41.6&centerLon=-72.7&stationType=test&searchFilter=&take=10000"
MA = "https://massdashboard.com/public/forms/Locator.aspx/GetLocations"
MO = "https://apps.mshp.dps.mo.gov/HP81Web/stationLocations.jsp"
RI = "https://www.riinspection.org/Pages/InspectionStations.aspx"
VT = "https://www.vt-avip.com/VTPublicWeb/stationLocator"
NM = "https://www.google.com/maps/d/kml?mid=1lvn_nV0OIbTKwUDGaaMi_ULsBz4eMSY&forcekml=1"  # the map embedded in cabq.gov/airquality/vehicle-emissions-testing
PA = "https://docs.penndot.pa.gov/Public/DVSPubsForms/New%20Safety%20Station.pdf"
HI = "https://hidot.hawaii.gov/highways/files/2025/08/Cars-and-Trucks-Active-Station-Listing.pdf"
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
web.addheaders = [("User-Agent", "station-list-import/1.0")]


def get(url, form=None):
    time.sleep(.4)
    return web.open(url, urllib.parse.urlencode(form).encode() if form else None, timeout=60).read().decode("utf-8", "replace")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def hidden(page):
    """The hidden fields an ASP.NET page wants back."""
    form = {}
    for t in re.findall(r'<input[^>]*type="hidden"[^>]*>', page):
        v = re.search(r'value="([^"]*)"', t)
        form[re.search(r'name="([^"]*)"', t)[1]] = html.unescape(v[1]) if v else ""
    return form


def cells(page, n):
    trs = [[text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", t, re.S)] for t in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S)]
    return [t for t in trs if len(t) == n]


def ga():
    out = {}
    for v, name in re.findall(r'<option value="(\d+)"[^>]*>(.*?) County</option>', get(GA)):
        page = get(GA, {"NTAForm": "findStations", "searchCounty": v})
        rows = re.findall(r'<div class="col"><strong>(.*?)</strong>(.*?)</div>\s*<div class="col text-capitalize">(.*?)</div>.*?query=([\d.-]+)%2C([\d.-]+)', page, re.S)
        said = re.search(r"We found ([\d,]+) Station", page)
        assert said and int(said[1].replace(",", "")) == len(rows), (name, said and said[1], len(rows))
        out[name] = [[text(n), text(p), [text(x) for x in a.split("<br>")], float(la), float(lo)] for n, p, a, la, lo in rows]
    return out


def opus(url):
    """The finder that VA, WI and CT share."""
    return [{k: x[k] for k in ("Name", "Address1", "Address2", "City", "Zip", "Phone", "TypeDisplay", "IsClosed", "Latitude", "Longitude", "WeeklySchedule", "StationHourDescription")} for x in json.loads(get(url))]


def va():
    return opus(VA)


def wi():
    return opus(WI)


def ct():
    return opus(CT)


def nv():
    first = get(NV)

    def rows(page):
        trs = [[text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", t, re.S)] for t in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S)]
        return [t for t in trs if len(t) == 9 and re.match(r"\d{5}", t[3])]
    form = hidden(first) | {"ctl00$ContentPlaceHolder1$dd_station_co": "All", "ctl00$ContentPlaceHolder1$rb_station_ty": "All", "__EVENTTARGET": "ctl00$ContentPlaceHolder1$GV_BusinessLicenses"}
    out = rows(first)
    last = max(int(p) for p in re.findall(r"Page\$(\d+)", first))
    for p in range(2, last + 1):
        for _ in range(4):  # the site now and then answers without the table
            got = rows(get(NV, form | {"__EVENTARGUMENT": f"Page${p}"}))
            if got:
                break
            time.sleep(3)
        assert got and (p == last or len(got) == 50), (p, len(got))
        out += got
    assert len({tuple(x) for x in out}) == len(out)
    return out


def nc():
    """The finder only takes a city or a ZIP code, so ask for every ZIP code in the state."""
    zips = json.loads((Path(__file__).resolve().parent.parent / "data" / "zips.json").read_text(encoding="utf-8"))
    out = {}
    for z in sorted(z for z, v in zips.items() if v[0] == "NC"):
        page = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", get(NC.format(z)))  # stray backslashes in some names
        for x in json.loads(page, strict=False)["stations"]:
            if x:
                out[x["id"]] = {k: x[k] for k in ("name", "address", "city", "county", "zip", "type", "heavy", "geopoint")}
    return list(out.values())


def ma():
    q = {"latitude": 42.36, "longitude": -71.06, "searchDistance": "20000", "locationType": "S", "vehicleMake": "X"}
    req = urllib.request.Request(MA, json.dumps(q).encode(), {"Content-Type": "application/json; charset=utf-8"})
    return [{k: x[k] for k in ("Name", "Address", "City", "State", "Zip", "Phone", "StationType", "Lat", "Lon")} for x in json.loads(web.open(req, timeout=60).read())["d"]]


def mo():
    return [t[1:] for t in cells(get(MO), 8) if t[0].isdigit()]


def ri():
    first = get(RI)
    box = "ctl00$MainContent$ddlCity"
    towns = [html.unescape(v) for v in re.findall(r'<option value="([^"]*)"', first.split("ddlCity")[2].split("</select>")[0])]
    form = hidden(first) | {"__EVENTTARGET": box, "ctl00$MainContent$ddlZip": re.search(r'ddlZip".*?value="([^"]*)"', first, re.S)[1]}
    out = []
    for town in towns:
        page = get(RI, form | {box: town})
        got = cells(page.split("MainContent_dgSchedule")[-1], 6)
        said = re.search(r"Result: (\d+) Inspection Station", page)
        assert int(said[1] if said else 0) == len(got), (town, said and said[0], len(got))
        out += got
    return out


def vt():
    """The finder searches up to 50 miles around a point, so ask from points that cover the state."""
    get(VT)  # opens the session
    out = {}
    for lat, lon in ((42.9, -72.8), (43.4, -72.7), (43.9, -72.6), (44.3, -73.0), (44.3, -72.2), (44.7, -73.0), (44.8, -72.0)):
        page = get(VT, {"inspecSType": "true", "_inspecSType": "on", "_replaceSType": "on", "carVType": "true", "_carVType": "on", "_busVType": "on", "_motoVType": "on",
                        "address": "Vermont", "latitude": lat, "longitude": lon, "distance": 50})
        out |= {tuple(t): t for t in cells(page, 4)}
    return list(out.values())


def nm():
    out = []
    for p in re.findall(r"<Placemark>(.*?)</Placemark>", get(NM), re.S):
        f = dict(re.findall(r'<Data name="([^"]*)">\s*<value>(.*?)</value>', p, re.S))
        out.append([html.unescape(x) for x in (text(p.split("</name>")[0]), *(f.get(k, "") for k in ("Street Address", "City", "Zip", "Phone Number", "Combined Station Type", "Latitude", "Longitude")))])
    return out


def pdf(url, *args):
    data = web.open(url, timeout=120).read()
    return subprocess.run(["pdftotext", *args, "-", "-"], input=data, stdout=subprocess.PIPE, check=True).stdout.decode()


def pa():
    """A 560-page table. Each word goes to the column it starts in and to the row whose station number is closest in height."""
    pages = defaultdict(list)
    for line in pdf(PA, "-tsv").splitlines():
        f = line.split("\t")
        if f[0] == "5" and 200 < float(f[7]) < 800:  # below the header, above the page number
            pages[int(f[1])].append((round(float(f[7])), float(f[6]), f[11]))
    edges = (130, 270, 305, 488, 660, 740, 790)  # county, name, number, address, mailing address, phone, inspects cars
    out = []
    for words in pages.values():
        tops = sorted(y for y, x, _ in words if 270 < x < 305)
        table = [[[] for _ in range(8)] for _ in tops]
        for y, x, w in words:
            table[min(range(len(tops)), key=lambda i: abs(tops[i] - y))][sum(x >= e for e in edges)].append((y, x, w))
        out += [[" ".join(w for _, _, w in sorted(c)) for c in (r[0], r[1], r[3], r[5], r[6])] for r in table]
    assert all(re.search(r" PA \d{5}", r[2]) for r in out)
    return out


def hi():
    out, county = [], ""
    for line in pdf(HI, "-layout").splitlines():
        if re.fullmatch(r"\s*[A-Z]+ COUNTY\s*", line):
            county = line.split()[0].title()
        m = re.match(r"(\S.*?)\s{2,}(\S.*?)\s{2,}(9\d{4})\s+(.*?)\s*(\d{10})?$", line)
        if m:
            out.append([county, *(x or "" for x in m.groups())])
        elif re.search(r"\b96\d{3}\b", line):
            print("skip", line.strip())
    return out


if __name__ == "__main__":
    for fn in (ga, va, nv, nc, wi, ct, ma, mo, ri, vt, nm, pa, hi):
        if len(sys.argv) < 3 or fn.__name__ in sys.argv[2:]:
            data = fn()
            (RAW / f"{fn.__name__}.json").write_text(json.dumps(data, indent=0))
            print(fn.__name__, sum(map(len, data.values())) if isinstance(data, dict) else len(data))
