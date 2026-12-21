"""Save the station lists that GA, VA, NV and NC only show through their own finder. Usage: python scripts/fetch_finders.py RAW_DIR

One slow request at a time. Writes ga.json, va.json, nv.json and nc.json for import_stations.py.
"""
import html
import http.cookiejar
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1])
GA = "https://cleanairforce.app/forms/stations_findbycounty.cfm"
VA = "https://testing.virginiavip.org/FindATestCenter/GetStationGrid?centerLat=38.845&centerLon=-77.306&stationType=InspectionFacilities&searchFilter=&take=10000"
NV = "https://dmvapp.nv.gov/DMV/OBL/Business_Reports/Pages/BusinessLicenses.aspx?LT=EPES"
NC = "https://apps.ncdot.gov/dmv/emissions/Search.ashx?feed=json&searchTerm={}&searchField=zip&numberToReturn=800"
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
web.addheaders = [("User-Agent", "station-list-import/1.0")]


def get(url, form=None):
    time.sleep(.4)
    return web.open(url, urllib.parse.urlencode(form).encode() if form else None, timeout=60).read().decode("utf-8", "replace")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def ga():
    out = {}
    for v, name in re.findall(r'<option value="(\d+)"[^>]*>(.*?) County</option>', get(GA)):
        page = get(GA, {"NTAForm": "findStations", "searchCounty": v})
        rows = re.findall(r'<div class="col"><strong>(.*?)</strong>(.*?)</div>\s*<div class="col text-capitalize">(.*?)</div>.*?query=([\d.-]+)%2C([\d.-]+)', page, re.S)
        said = re.search(r"We found ([\d,]+) Station", page)
        assert said and int(said[1].replace(",", "")) == len(rows), (name, said and said[1], len(rows))
        out[name] = [[text(n), text(p), [text(x) for x in a.split("<br>")], float(la), float(lo)] for n, p, a, la, lo in rows]
    return out


def va():
    return [{k: x[k] for k in ("Name", "Address1", "Address2", "City", "Zip", "Phone", "TypeDisplay", "IsClosed", "Latitude", "Longitude")} for x in json.loads(get(VA))]


def nv():
    first = get(NV)

    def rows(page):
        trs = [[text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", t, re.S)] for t in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S)]
        return [t for t in trs if len(t) == 9 and re.match(r"\d{5}", t[3])]
    form = {}
    for t in re.findall(r'<input[^>]*type="hidden"[^>]*>', first):
        v = re.search(r'value="([^"]*)"', t)
        form[re.search(r'name="([^"]*)"', t)[1]] = html.unescape(v[1]) if v else ""
    form |= {"ctl00$ContentPlaceHolder1$dd_station_co": "All", "ctl00$ContentPlaceHolder1$rb_station_ty": "All", "__EVENTTARGET": "ctl00$ContentPlaceHolder1$GV_BusinessLicenses"}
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


if __name__ == "__main__":
    for fn in (ga, va, nv, nc):
        if len(sys.argv) < 3 or fn.__name__ in sys.argv[2:]:
            data = fn()
            (RAW / f"{fn.__name__}.json").write_text(json.dumps(data, indent=0))
            print(fn.__name__, sum(map(len, data.values())) if isinstance(data, dict) else len(data))
