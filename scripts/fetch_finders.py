"""Save the official station lists: downloads, station finders, maps and PDFs. Usage: python scripts/fetch_finders.py RAW_DIR [state ...]

One slow request at a time. Writes one file per state for import_stations.py. PA, HI and UT are PDFs and need pdftotext (poppler).
"""
import html
import http.cookiejar
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

RAW = Path(sys.argv[1])
CA = "https://dca.app.box.com/s/oss6hf8jys2bmgxqd2gdz7w4oepm2il9"  # "Download public info file" on dca.ca.gov/consumers/public_info
NY = "https://data.ny.gov/resource/nhjr-rpi2.csv?$limit=100000"
NJ = "https://data.nj.gov/resource/t6tk-mr48.csv?$limit=10000"
MD = "https://opendata.maryland.gov/resource/7wvg-ezcw.csv"
AZ = "https://services.arcgis.com/SzoH1oFM2apCSkx3/ArcGIS/rest/services/VEC/FeatureServer/0/query?where=1%3D1&outFields=*&f=json"
TX = "https://www.dps.texas.gov/apps/rsd/vi/VIactiveStationLocator/default.aspx"
UT = "https://www.saltlakecounty.gov/globalassets/1-site-files/health/programs/air-quality/vehicle-emissions-program/emissions_stations.pdf"
UT_DAVIS = "https://www.aircheckdavis.org/InspectionStations"
UT_UTAH = "https://airquality.utahcounty.gov/station-search"  # the page carries the whole list, with each station's fee
OH = "https://www.ohioecheck.info/locations"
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
PA_TESTS = "http://www.drivecleanpa.state.pa.us/stations/"  # the site has no https
VT_TOWNS = "https://www2.census.gov/geo/docs/reference/codes2020/national_cousub2020.txt"
HI = "https://hidot.hawaii.gov/highways/files/2025/08/Cars-and-Trucks-Active-Station-Listing.pdf"
HI_PAGE = "https://hidot.hawaii.gov/highways/library/motor-vehicle-safety-office/"
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
web.addheaders = [("User-Agent", "station-list-import/1.0")]


def get(url, form=None):
    return raw(url, form).decode("utf-8", "replace")


def raw(url, form=None):
    for wait in (3, 15, 0):
        time.sleep(.4)
        try:
            return web.open(url, urllib.parse.urlencode(form).encode() if form else None, timeout=120).read()
        except urllib.error.HTTPError as x:
            if x.code < 500 and x.code != 429 or not wait:
                raise
        except OSError:
            if not wait:
                raise
        time.sleep(wait)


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


def ca():
    """A shared Box folder with one folder per board. The file name carries a number that can change."""
    def items(url):
        return {html.unescape(b): a for a, b in re.findall(r'"typedID":"([^"]+)"[^{]*?"name":"([^"]*)"', get(url))}
    for page in range(1, 9):
        board = next((i for b, i in items(f"{CA}?page={page}").items() if b.startswith("AutomotiveRepair")), None)
        if board:
            break
    file = next(i for b, i in items(f"{CA}/folder/{board.removeprefix('d_')}").items() if b.startswith("AutomotiveRepair_Data"))
    data = raw(f"https://dca.app.box.com/index.php?rm=box_download_shared_file&shared_name={CA.rsplit('/', 1)[1]}&file_id={file}")
    assert data.startswith(b"Agency Name\tLicense Type"), data[:80]
    return "ca.tsv", data


def ny():
    return "ny.csv", raw(NY)


def nj():
    return "nj.csv", raw(NJ)


def md():
    return "md.csv", raw(MD)


def az():
    return json.loads(get(AZ))


def ut():
    """Every county keeps its own list. Weber and Cache are in data/hand/ut: their sites don't open from here."""
    (RAW / "slc.txt").write_bytes(pdf(UT, "-layout").encode())
    # Only what a driver needs: these lists also carry the owners' names and mailing addresses.
    davis = []
    for c in re.findall(r"<option[^>]*>([^<]+)</option>", re.search(r'<select[^>]*id="City".*?</select>', get(UT_DAVIS), re.S)[0]):
        if not c.startswith("Select"):
            for x in json.loads(get(f"{UT_DAVIS}/GetList?City={urllib.parse.quote(html.unescape(c))}")) or []:
                davis.append([x["Name"], re.search(r"[?&]q=(.*?),%20", x["Address"])[1], x["City"], x["ZipCode"], x["Phone"]])
    page = get(UT_UTAH)
    page = page[page.index('\\"data\\":[{\\"id\\"') + len('\\"data\\":'):]
    found, _ = json.JSONDecoder().raw_decode(json.loads('"' + page[:page.index("</script>")].rsplit('"', 1)[0] + '"'))
    utah = [[x["stationName"], f"{x['houseNumber']} {x['streetPreDir'] or ''} {x['streetName']}", x["city"], x["zipcode"], f"{x['areacode']}{x['prefix']}{x['suffix']}", x["test_1996Fee"], x["test_1995Fee"]] for x in found]
    return {"Davis": sorted(map(list, {tuple(x) for x in davis})), "Utah": utah}


def oh():
    """The map on the page carries every station, repair shop and kiosk."""
    page = get(OH)
    found, _ = json.JSONDecoder().raw_decode(page[re.search(r"var data = ", page).end():])
    return [[x["CompanyName"], x["Name"], x["Address"], x["Phone"], text(x["StationType"]), text(x["ServiceHours"].replace("</li>", ";")), x["GeoLat"], x["GeoLong"]] for x in found]


TX_COUNTIES = "Brazoria,Collin,Dallas,Denton,El Paso,Ellis,Fort Bend,Galveston,Harris,Johnson,Kaufman,Montgomery,Parker,Rockwall,Tarrant,Travis,Williamson,Bexar"


def tx():
    """The locator answers ten stations at a time, page by page."""
    page = get(TX)
    ask = hidden(get(TX, hidden(page) | {"btnCounty": "County"}))
    out = {}
    for county in TX_COUNTIES.upper().split(","):
        page, rows, n = get(TX, ask | {"ddlCounty": county, "btnSearch": "Search"}), [], 1
        assert f"Search Results for {county} County" in page, county
        while True:
            got = [r for r in cells(page.split('id="GridView1"')[1], 5) if not re.fullmatch(r"\d+|\.\.\.", r[0])]  # not the page numbers
            assert got, (county, n)
            rows += got
            n += 1
            if f"Page${n}&#39;" not in page:
                break
            assert len(got) == 10, (county, n, len(got))
            page = get(TX.replace("default", "viSrchResults"), hidden(page) | {"__EVENTTARGET": "GridView1", "__EVENTARGUMENT": f"Page${n}"})
        out[county] = rows
    return out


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
    out = rows(first)
    last = max(int(p) for p in re.findall(r"Page\$(\d+)", first))
    for p in range(2, last + 1):
        for wait in (1, 3, 10, 20, 40):
            # The site mixes up its visitors: when somebody else opens the body shop list, page 5 of that one comes back. Ask for ours again right before.
            form = hidden(get(NV)) | {"ctl00$ContentPlaceHolder1$dd_station_co": "All", "ctl00$ContentPlaceHolder1$rb_station_ty": "All", "__EVENTTARGET": "ctl00$ContentPlaceHolder1$GV_BusinessLicenses"}
            got = rows(get(NV, form | {"__EVENTARGUMENT": f"Page${p}"}))
            if got:
                break
            time.sleep(wait)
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
    (RAW / "vt_towns.txt").write_bytes(raw(VT_TOWNS))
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
    return subprocess.run(["pdftotext", *args, "-", "-"], input=raw(url), stdout=subprocess.PIPE, check=True).stdout.decode()


def pa_tests():
    """Station number -> (ZIP code, whether it does the emissions test) from the county lists of the emissions program.

    O is the plug-in test, V the visual check. The eight northern counties only ask for the visual check; the others need the plug-in one."""
    out = {}
    for region in ("nr", "sc", "se", "sw", "non"):
        files = sorted(set(re.findall(rf'href="({region}_(?!top)[^"]+\.pdf)"', get(f"{PA_TESTS}stations_{region}.htm"), re.I)))
        assert files, region
        for f in files:
            n = 0
            for line in pdf(PA_TESTS + f, "-layout").splitlines():
                m = re.match(r"\s*([A-Z0-9]{1,4})\s{2,}\S.*?\s(\d{5})\s.*?\b([OVT](?:,[OVT])*)\s*$", line)
                if m:
                    n += 1
                    out[m[1]] = m[2], "O" in m[3] or region == "nr"
            assert n or region == "non", f  # one or two of those have no stations
    return out


def pa():
    """A 560-page table. Each word goes to the column it starts in and to the row whose station number is closest in height."""
    pages = defaultdict(list)
    for line in pdf(PA, "-tsv").splitlines():
        f = line.split("\t")
        if f[0] == "5" and 200 < float(f[7]) < 800:  # below the header, above the page number
            pages[int(f[1])].append((round(float(f[7])), float(f[6]), f[11]))
    edges = (130, 270, 305, 488, 660, 740, 790)  # county, name, number, address, mailing address, phone, inspects cars
    tests, out, found = pa_tests(), [], 0
    for words in pages.values():
        tops = sorted(y for y, x, _ in words if 270 < x < 305)
        table = [[[] for _ in range(8)] for _ in tops]
        for y, x, w in words:
            table[min(range(len(tops)), key=lambda i: abs(tops[i] - y))][sum(x >= e for e in edges)].append((y, x, w))
        for r in table:
            county, name, number, address, _, phone, cars, _ = (" ".join(w for _, _, w in sorted(c)) for c in r)
            z, emissions = tests.get(number, ("", False))
            same = bool(z) and f" PA {z}" in address  # the same number and the same ZIP code
            found += same
            out.append([county, name, address, phone, cars, same and emissions])
    assert all(re.search(r" PA \d{5}", r[2]) for r in out)
    assert found > len(tests) * .9, (found, len(tests))
    return out


def hi():
    assert HI in get(HI_PAGE), "Hawaii published a new file: update HI here and its date in LISTS (src/places.py)"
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


SOURCES = (ca, ny, nj, md, az, tx, ut, ga, va, nv, nc, wi, ct, ma, mo, ri, vt, nm, pa, hi, oh)

if __name__ == "__main__":
    for fn in SOURCES:
        if len(sys.argv) < 3 or fn.__name__ in sys.argv[2:]:
            data = fn()
            if isinstance(data, tuple):  # a file kept as it was published
                (RAW / data[0]).write_bytes(data[1])
                print(fn.__name__, len(data[1]), "bytes")
            else:
                (RAW / f"{fn.__name__}.json").write_text(json.dumps(data, indent=0))
                print(fn.__name__, sum(map(len, data.values())) if isinstance(data, dict) else len(data))
