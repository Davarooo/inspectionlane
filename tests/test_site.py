import csv
import html
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import build  # noqa: E402
from places import FULL_COUNTY, METROS, NYMA, NY_FULL, verdict  # noqa: E402
from states import BY, NONE, STATES  # noqa: E402

DIST = build.DIST


@pytest.fixture(scope="session", autouse=True)
def site():
    build.build()
    return {u: h for u, (h, _) in build.pages.items()}


def test_every_state_has_a_page(site):
    assert len(STATES) + len(NONE) == 51
    assert all(build.state_url(c) in site for c in [*BY, *NONE])


def test_every_rule_has_an_official_source():
    for s in STATES:
        assert s["src"] and s["lead"] and s["ans"], s["code"]
        assert all(u.startswith(("https://", "http://www.drivecleanpa.state.pa.us/")) for _, u in s["src"])  # that one has no https


def test_internal_links_and_anchors_work(site):
    ids = {u: set(re.findall(r'\bid="([^"]+)"', h)) for u, h in site.items()}
    bad = set()
    for u, h in site.items():
        for href in re.findall(r'href="(/[^"]*|#[^"]*)"', h):
            path, _, frag = href.partition("#")
            path = (path or u).split("?")[0]
            if path in site:
                if frag and frag not in ids[path] and not frag.startswith("zip-"):
                    bad.add((u, href))
            elif not (DIST / path.lstrip("/")).is_file():
                bad.add((u, href))
    assert not bad, sorted(bad)[:10]


def test_titles_and_descriptions_are_unique_and_fit(site):
    titles, descs = {}, {}
    for u, h in site.items():
        t = re.search(r"<title>(.*?)</title>", h).group(1)
        d = re.search(r'name="description" content="(.*?)"', h).group(1)
        assert t not in titles, (u, titles.get(t))
        assert d not in descs, (u, descs.get(d))
        titles[t], descs[d] = u, u
        assert len(t) <= 75, (u, t)
        assert h.count("<h1") == 1, u


def test_no_empty_or_broken_text(site):
    for u, h in site.items():
        body = re.sub(r"<script.*?</script>|<[^>]+>", " ", h.replace(">None<", "\u2014"), flags=re.S)
        assert not re.search(r"\bnan\b|\{\w+\}|—", body), u


def test_station_data_is_complete():
    for f in (ROOT / "data" / "stations").glob("*.csv"):
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        assert rows
        for r in rows:
            assert r["name"] and r["address"] and r["city"] and r["county"], (f.name, r)
            assert not r["zip"] or re.fullmatch(r"\d{5}", r["zip"]), (f.name, r)
            assert not r["phone"] or re.fullmatch(r"\(\d{3}\) \d{3}-\d{4}", r["phone"]), (f.name, r)


def test_lists_cover_the_whole_state_program():
    n = {k: len(v) for k, v in build.stations.items()}
    assert n["TX"] > 4500 and n["CA"] > 5000 and n["NY"] > 7000 and n["NJ"] > 600
    assert n["GA"] > 600 and n["VA"] > 450 and n["NV"] > 400 and n["NC"] > 5000 and n["IL"] == 31 and n["OR"] == 160
    assert n["PA"] > 10000 and n["MO"] > 2500 and n["MA"] > 1000 and n["VT"] > 700 and n["HI"] > 500 and n["RI"] > 330 and n["CT"] > 150 and n["WI"] > 150 and n["NM"] > 70 and n["DE"] == 4
    assert {r["county"] for r in build.stations["GA"]} >= set(BY["GA"]["counties"])
    assert {r["county"] for r in build.stations["TX"]} == set(BY["TX"]["counties"])


def test_pennsylvania_says_who_tests_emissions(site):
    rows = build.stations["PA"]
    for c in BY["PA"]["counties"]:
        mine = [r["type"] == "Safety and emissions" for r in rows if r["county"] == c]
        assert .5 < sum(mine) / len(mine) < .97, c
    assert "also test emissions" in site["/pennsylvania/pittsburgh/"] and 'data-type="Safety and emissions"' in site["/pennsylvania/pittsburgh/"]


def test_texas_stations_can_be_found_by_zip(site):
    rows = build.stations["TX"]
    assert sum(bool(r["zip"]) for r in rows) / len(rows) > .7
    known = {z for z, v in build.zips.items() if v[0] == "TX"}
    assert {r["zip"] for r in rows if r["zip"]} <= known
    for c in ("houston", "san-antonio", "dallas", "austin"):
        h = site[f"/texas/{c}/"]
        assert "Closest to a ZIP code" in h and h.count('href="#zip-') > 20


def test_map_points_are_inside_the_country_and_match_the_list(site):
    placed = total = 0
    for rows in build.stations.values():
        for r in rows:
            total += 1
            if r["pos"]:
                placed += 1
                assert 18 < r["pos"][0] < 50 and -161 < r["pos"][1] < -66, r
    assert placed / total > .85
    h = site["/georgia/atlanta/"]
    assert 'id="map"' in h and h.count("data-p=") > 45


def lookup(z):
    d = json.loads((DIST / "data" / f"zip{z[0]}.json").read_text())
    return d["p"][d["z"][z]]


@pytest.mark.parametrize("z,kind", [("77002", "yes"), ("79401", "no"), ("30303", "yes"), ("31401", "no"), ("33130", "no"), ("89101", "yes"), ("87124", "no"),
                                    ("04101", "yes"), ("20001", "yes"), ("83702", "no"), ("92101", "part"), ("90012", "yes"), ("60601", "yes"), ("46204", "no")])
def test_zip_checker(z, kind):
    assert lookup(z)[1][0][1] == kind


def test_zip_checker_names_the_right_place():
    for z, name in {"60601": "Chicago, IL", "10001": "New York, NY", "77002": "Houston, TX", "22030": "Fairfax, VA", "90012": "Los Angeles, CA"}.items():
        assert lookup(z)[0] == name


def test_zip_checker_links_exist(site):
    for f in (DIST / "data").glob("zip*.json"):
        for place in json.loads(f.read_text())["p"]:
            assert all(u.split("#")[0] in site for _, u in place[2])
    assert all(u.split("#")[0] in site for _, u, *_ in json.loads((DIST / "data" / "search.json").read_text()))


def test_county_names_match_the_census():
    known = {(v[0], c) for v in build.zips.values() for c in v[1]}
    for s in STATES:
        for c in [*s["counties"], *s["partial"]]:
            assert (s["code"], c) in known, (s["code"], c)
    for m in METROS:
        for c in [*m[2], *m[3], *m[4].split(",")]:
            assert (m[0], c) in known, (m[0], c)
    for st, rows in build.stations.items():
        for c in {r["county"] for r in rows}:
            assert (st, c) in known, (st, c)


def test_verdicts():
    assert verdict("TX", "Harris")[0] == "yes" and verdict("TX", "Lubbock")[0] == "no"
    assert verdict("IL", "Will")[0] == "part" and verdict("FL")[0] == "no"
    assert "Safety yes, emissions no" in verdict("PA", "Butler")[1]
    assert verdict("LA", "Livingston")[0] == "yes" and verdict("LA", "Orleans")[0] == "no" and "QR sticker" in verdict("LA", "Orleans")[2]


def test_ads_stay_off_until_approved(site):
    assert build.ADS_ENABLED is False
    assert not any('class="adsbygoogle"' in h for h in site.values())
    assert (DIST / "ads.txt").read_text().startswith("google.com, pub-1997024368338369")


def test_sitemap_and_indexnow(site):
    locs = [x.text for x in ElementTree.parse(DIST / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert len(locs) == len(set(locs)) == len(site) - 1
    assert build.INDEXNOW in (ROOT / "scripts" / "indexnow.py").read_text()
    assert (DIST / f"{build.INDEXNOW}.txt").exists()


def test_refresh_keeps_the_last_list_when_the_new_one_looks_wrong():
    sys.path.insert(0, str(ROOT / "scripts"))
    from refresh_stations import STATES as AUTO, problem
    old = list(csv.DictReader(open(ROOT / "data" / "stations" / "nj.csv", encoding="utf-8")))
    assert problem(old, old) == "" and problem(old, old[5:]) == ""
    assert "empty" in problem(old, [])
    assert "stations" in problem(old, old[:400])
    assert "addresses" in problem(old, [r | {"address": "1 " + r["address"]} for r in old])
    assert "phone" in problem(old, [r | {"phone": ""} for r in old])
    assert "Warren" in problem(old, [r for r in old if r["county"] != "Warren"])
    assert set(build.READ) == set(build.LISTS) == set(build.stations) and {s.upper() for s in AUTO} < set(build.READ)


def test_removed_pages_send_people_on(site):
    for u in json.loads((ROOT / "data" / "gone.json").read_text()):
        assert u not in site
        assert re.search(r"url=([^\"]+)", (DIST / u.strip("/") / "index.html").read_text())[1] in site


def test_towns_have_one_spelling(site, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "."])
    sys.path.insert(0, str(ROOT / "scripts"))
    from import_stations import TOWNS, official
    for name, county, want in [("Prt Jffrsn Sta", "Suffolk", "Port Jefferson Station"), ("Longislandcity", "Queens", "Long Island City"), ("Bayshore", "Suffolk", "Bay Shore"), ("W Seneca", "Erie", "West Seneca"),
                               ("East Rochester", "Monroe", "East Rochester"), ("Huntington", "Suffolk", "Huntington"), ("St Albans", "Queens", "St. Albans")]:
        assert official(name, county, TOWNS["NY"]) == want
    assert not [u for u in site if re.search(r"-(sta|fls|hts|hgts|spgs|cty|pk|jct|ctr|twp)/$|/(n|s|e|w|no|so)-", u)]


def test_study_matches_its_data(site):
    import study
    h = site[study.URL]
    for f in ("states.csv", "counties.csv", "chart.png"):
        assert (DIST / study.URL.strip("/") / f).is_file()
    r = list(study.rows.values())
    assert [int(x["vehicles_per_station"]) for x in r] == sorted(int(x["vehicles_per_station"]) for x in r)
    assert all(round(int(x["household_vehicles"]) / int(x["stations"])) == int(x["vehicles_per_station"]) for x in r)
    assert not {"IL", "OR", "OH", "HI", "LA", "ME", "WV"} & set(study.rows)
    assert "one per 608 household vehicles" in h or study.DATE.year > 2026
    assert study.about(608) == "610" and study.about(215486) == "215,000"


def test_closest_stations(site):
    """The five stations stored for a ZIP code are really the five closest that can do its test."""
    for z in ("77002", "19103", "80202", "27601", "63101", "10001", "05401"):
        st, cs, _, lat, lon = build.zips[z]
        d = json.loads((DIST / "data" / "near" / f"{z[:3]}.json").read_text())
        mid, got = d["z"][z][:2], [d["s"][i] for i in d["z"][z][2:]]
        assert mid == [lat, lon]
        want = sorted(build.km((lat, lon), r["spot"]) for r in build.stations[st] if r["spot"] and build.suits(st, cs[0], r))[:5]
        want = [x for x in want if x <= build.FAR]
        assert [round(build.km((lat, lon), r[7:9]), 6) for r in got] == [round(x, 6) for x in want] and want, z


def test_closest_stations_only_where_they_help(site):
    def near(z):
        f = DIST / "data" / "near" / f"{z[:3]}.json"
        d = json.loads(f.read_text()) if f.exists() else {"z": {}}
        return [d["s"][i] for i in d["z"].get(z, [0, 0])[2:]]
    assert not near("33101")  # Florida has no test
    assert not near("23220")  # Virginia's list only covers emissions, and Richmond needs safety only
    assert not near("79901") or near("79901")[0][2] == "El Paso"
    assert not near("79401")  # Lubbock is outside the Texas testing area
    assert all(r[5] != "Safety only" for r in near("28202"))  # Charlotte needs emissions
    assert all(r[5] == "Safety and emissions" for z in ("63101", "19103") for r in near(z))  # so do St. Louis and Philadelphia


def test_every_town_can_be_searched(site):
    got = {x[0]: x[1] for f in (DIST / "data" / "place").glob("*.json") for x in json.loads(f.read_text())}
    assert all(build.zips[z][0] == name[-2:] for name, z in got.items())
    assert {"Bellaire, TX", "Miami, FL", "Springfield, IL"} <= set(got)


def test_state_pages_do_not_repeat_the_lead(site):
    for s in build.STATES:
        if s["kind"] != "ended":
            h = site[build.state_url(s["code"])]
            assert h[h.index("<main"):].count(html.escape(s["lead"])) == 1, s["code"]


def test_emissions_counties_have_every_station_and_their_rules(site):
    """The 56 counties of Texas, Georgia and Pennsylvania that test."""
    seen = 0
    for st in FULL_COUNTY:
        for name in BY[st]["counties"]:
            c = build.counties[st, name]
            h = site[c["url"]]
            items = re.findall(r'<li[^>]*><span class="n".*?</li>', h, flags=re.S)
            assert len(items) == len(c["rows"]), name
            assert "rules at a glance" in h and f"Counties next to {name} County" in h, name
            if st == "PA":
                both = ["<span>Safety and emissions</span>" in i for i in items]
                assert both == sorted(both, reverse=True) and any(both), name
            seen += 1
    assert seen == 56


def test_new_york_counties_have_every_station_and_the_right_fee(site):
    """The counties in NY_FULL. The others keep the short page."""
    pages = [c for (st, name), c in build.counties.items() if st == "NY" and name in NY_FULL]
    assert len(pages) == len(NY_FULL) and all(c["page"] for c in pages)
    assert "rules at a glance" not in site["/new-york/oneida-county/"]
    for c in pages:
        h, name = site[c["url"]], c["name"]
        main = h[h.index("<main"):]
        assert len(re.findall(r'<li[^>]*><span class="n"', main)) == len(c["rows"]), name
        most = "$37" if name in NYMA else "$21"
        assert f"{most} at most for a 1996 or newer car, and" in main and "rules at a glance" in main, name
        towns = main.split("<h2>Stations by town</h2>")[1].split("</section>")[0]
        assert sum(int(x) for x in re.findall(r"<span>(\d+) station", towns) + re.findall(r" \((\d+)\)</span>", towns)) == len(c["rows"]), name
        across = [x for x in build.NEIGHBOR_COUNTIES["NY"][name] if (x in NYMA) != (name in NYMA)]
        assert ("not where you live" in main) == bool(across), name
    assert "Westchester County it's $37" in html.unescape(site["/new-york/putnam-county/"])


def test_neighbors_are_mutual():
    for st, found in build.NEIGHBOR_COUNTIES.items():
        assert set(found) == ({c for s, c in build.counties if s == "NY"} if st == "NY" else set(BY[st]["counties"])), "run scripts/import_neighbors.py"
        for a, near in found.items():
            assert near and a not in near
            assert all(a in found[b] for b in near if b in found), a


def test_price_is_in_sight():
    """Every city, county, metro and state page that needs a test shows a price line in the answer box, and so does the ZIP checker."""
    for f in ("texas/houston", "illinois/chicago", "oregon/portland", "pennsylvania/philadelphia", "georgia/cobb-county", "wisconsin", "indiana"):
        page = (build.DIST / f / "index.html").read_text(encoding="utf-8")
        assert '<p class="fee">' in page.split("</section>")[0], f
    d = json.loads((build.DIST / "data" / "zip6.json").read_text(encoding="utf-8"))
    assert d["t"][d["p"][d["z"]["60601"]][1][0][4]].startswith("Free")


def test_partner_shops_dont_hide_the_official_stations():
    d = json.loads((build.DIST / "data" / "near" / "972.json").read_text(encoding="utf-8"))
    assert "DEQ station" in [d["s"][i][5] for i in d["z"]["97214"][2:]]
    fees = [r["hours"] for r in build.stations["OR"] if r["type"] == "DEQ Too shop"]
    assert len(fees) == 153 and all(f.startswith(("Shop fee: $", "No shop fee")) for f in fees)


def test_names_and_addresses_are_tidy():
    tidy = build.tidy
    assert tidy("Joe's Auto , LLC.") == "Joe's Auto, LLC" and tidy("659 Grand Ave_ste A") == "659 Grand Ave Ste A"
    assert tidy("918 E Armstrong Ave Unit# c") == "918 E Armstrong Ave Unit C" and tidy("#1 Smog # 2") == "#1 Smog #2"
    assert not [r["name"] for rows in build.stations.values() for r in rows if r["name"][-1] in ".,;*_" or "_" in r["address"]]


def test_diesel_only_stations_are_never_the_closest_for_a_gas_car():
    for z3, z in (("802", "80202"), ("809", "80907")):
        d = json.loads((build.DIST / "data" / "near" / f"{z3}.json").read_text(encoding="utf-8"))
        assert "Diesel only" not in [d["s"][i][5] for i in d["z"][z][2:]]
    assert sum(r["type"] == "Diesel only" for r in build.stations["CO"]) == 34


def test_ohio_and_utah_lists_are_whole():
    assert len(build.stations["OH"]) >= 50 and sum(r["type"].startswith("Full service") for r in build.stations["OH"]) >= 20
    n = {c: len(build.counties["UT", c]["rows"]) for c in build.BY["UT"]["counties"]}
    assert min(n.values()) > 50, n
    assert sum(r["hours"].startswith("Test fee: $") for r in build.counties["UT", "Utah"]["rows"]) > 180
    d = json.loads((build.DIST / "data" / "near" / "846.json").read_text(encoding="utf-8"))
    assert {build.zips[d["s"][i][3]][1][0] for i in d["z"]["84604"][2:]} == {"Utah"}


def test_virginia_says_how_to_find_a_safety_station():
    page = (DIST / "virginia" / "index.html").read_text(encoding="utf-8")
    assert 'id="safety-stations"' in page and "(804) 743-2217" in page
    data = json.loads((DIST / "data" / "zip2.json").read_text(encoding="utf-8"))
    richmond, arlington = (data["p"][data["z"][z]] for z in ("23220", "22201"))
    assert richmond[2][0][1] == "/virginia/#safety-stations"
    assert "list of safety stations" in data["t"][richmond[1][0][3]]
    assert all("safety-stations" not in x[1] for x in arlington[2])


def test_code_pages(site):
    active = {s["code"] for s in STATES if s["kind"] != "ended"}
    assert set(build.RULES) == active
    for who, fails, said, retest, src in build.RULES.values():
        assert who and said and retest and src and all(u.startswith("https://") for _, u in src)
        assert fails in ("yes", "unsure", "no") and said.startswith({"yes": "Yes", "unsure": "Not confirmed", "no": "No"}[fails])
    for code, c in build.CODES.items():
        h = site[build.code_url(code)]
        assert set(c["extra"]) <= active and all(f'/check-engine-light/#{k.lower()}"' in h or f'<tr id="{k.lower()}"' in h for k in active)
        assert f'href="{build.code_url(code)}"' in site["/check-engine-light/"]


def test_titles_carry_the_right_year(site):
    late = {build.state_url(c) for c in build.LAST_YEAR}
    seen = set()
    for u, h in site.items():
        title = html.unescape(re.search(r"<title>(.*?)</title>", h)[1])
        assert "{" not in title, u
        years = set(re.findall(r"\b20[2-9]\d\b", title))
        if u == build.study.URL or not years:
            continue
        state = "/" + u.split("/")[1] + "/"
        assert years == {str(build.YEAR - (state in late))}, (u, title)
        seen.add(state)
    assert late <= seen


def ld(h):
    out = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)]
    return {x["@type"]: x for d in out for x in d.get("@graph", [d])}


def test_llms_txt_links_and_names_every_program(site):
    t = (DIST / "llms.txt").read_text(encoding="utf-8")
    assert t.startswith("# Inspection Lane\n\n> ") and "{" not in t
    links = re.findall(r"\]\(https://inspectionlane\.com([^)]*)\)", t)
    assert len(links) > 50 and all(u in site for u in links)
    assert all(f"[{s['name']}](" in t for s in STATES)


def test_robots_allows_search_and_ai_bots():
    from urllib.robotparser import RobotFileParser
    t = (DIST / "robots.txt").read_text()
    rp = RobotFileParser()
    rp.parse(t.splitlines())
    for bot in ("OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Googlebot", "Google-Extended", "ClaudeBot", "Claude-SearchBot", "SomeOtherBot"):
        assert rp.can_fetch(bot, "https://inspectionlane.com/texas/"), bot
    assert "Disallow" not in t and "Sitemap: https://inspectionlane.com/sitemap.xml" in t


def test_structured_data(site):
    assert {"Organization", "WebSite", "WebApplication"} == set(ld(site["/"]))
    assert "WebApplication" in ld(site["/do-i-need-an-emissions-test/"])
    assert len(ld(site["/methodology/"])["Dataset"]["isBasedOn"]) == len(build.LISTS)
    for d in ld(site[build.study.URL])["Dataset"]["distribution"]:
        assert (DIST / d["contentUrl"].removeprefix(build.SITE + "/")).is_file()
    for g in build.GUIDES:
        q = ld(site[f"/{g[0]}/"])["FAQPage"]["mainEntity"][0]
        seen = html.unescape(re.sub(r"<[^>]+>", " ", site[f"/{g[0]}/"].split("<main")[1]))
        assert q["name"] in seen and q["acceptedAnswer"]["text"].removeprefix(g[5] + " ") in seen, g[0]


def test_data_terms_are_the_only_license(site):
    for u in ("/methodology/", build.study.URL):
        assert ld(site[u])["Dataset"]["license"] == {"@type": "CreativeWork", "name": "Inspection Lane data terms", "url": build.SITE + "/data-terms/"}
    assert not [u for u, h in site.items() if re.search(r"free to (?:republish|copy|reuse)|creative commons|CC BY", h, re.I)]
    assert all('href="/data-terms/"' in h for h in site.values())


def test_answer_boxes_are_short_sourced_and_dated(site):
    for u in ["/", "/states/"] + [f"/{g[0]}/" for g in build.GUIDES]:
        boxes = re.findall(r'<div class="answer"><div><b class="v">.*?</b><p>(.*?)</p><p class="src">(.*?)</p>', site[u])
        assert len(boxes) == 1, u
        text, src = html.unescape(boxes[0][0]), boxes[0][1]
        assert 40 <= len(text.split()) <= 60, (u, len(text.split()))
        assert "href=" in src and re.search(r"last verified [A-Z][a-z]{2} \d{1,2}, \d{4}$", src), u


def test_answer_boxes_match_the_state_rules():
    """If this fails, a rule changed in states.py: read the sentence in geo.FACTS again."""
    assert set(build.geo.FACTS) | {"check-engine-light"} == {g[0] for g in build.GUIDES}
    for sl, (_, uses) in build.geo.FACTS.items():
        for st, i, words in uses:
            s = BY[st]
            said = " | ".join(x for v in s.values() for x in (v if isinstance(v, list) else [v]) if isinstance(x, str))
            assert words in said and s["src"][i], (sl, st, words)
    assert BY["ID"]["kind"] == "ended" and "effective July 1, 2023" in BY["ID"]["lead"]
    assert {s["code"] for s in STATES if s["kind"] == "safety"} == {"HI", "WV"}
    assert {k for k, r in build.RULES.items() if r[1] == "unsure"} == {"OH", "RI"} and {k for k, r in build.RULES.items() if r[1] == "no"} == {"HI", "WV"}


def test_ohio_follows_the_rule_of_august_2026(site):
    """OAC 3745-26-12, effective Aug 21, 2026. The copy at law.cornell.edu still had the old one."""
    s = BY["OH"]
    assert "six years" in s["exempt"][0] and "seven years" in s["exempt"][1] and s["src"][0][1].startswith("https://codes.ohio.gov/")
    for u in ("/ohio/", "/electric-cars/", "/emissions-exemptions/"):
        assert "one-time verification" not in site[u] and "verifies the car once" not in site[u] and "New vehicles for four years</li><li>Vehicles more than 25" not in site[u], u


def test_vermont_easier_rules_start_in_september(site):
    assert "since September 1, 2026" in site["/vermont/"] and "Since July 1, 2026" not in site["/vermont/"]


def test_batches_never_touch_what_ranks():
    """Address, title, H1 and answer box stay the same in every batch: only the text below them changes."""
    def core(h):
        return re.search(r"<title>.*?</title>", h)[0], re.search(r'name="description" content="[^"]*"', h)[0], re.search(r"<h1.*?</h1>", h)[0], re.search(r'<div class="answer .*?</div></div>', h, re.S)[0]

    def make(c, wave):
        build.WAVE = wave
        build.pages.clear()
        (build.city_page if "county" in c else build.county_page)(c)
        return build.pages[c["url"]][0]

    saved, wave = dict(build.pages), build.WAVE
    try:
        for c in [*list(build.cities.values())[::60], *build.counties.values()]:
            if c["page"]:
                old, new = make(c, 0), make(c, 3)
                assert core(old) == core(new), c["url"]
                assert old.count('<ol class="stations"') == new.count('<ol class="stations"'), c["url"]
                if "county" not in c and c["st"] == "NY":
                    assert old == new, c["url"]  # the New York test compares county pages: none of them may change
    finally:
        build.WAVE = wave
        build.pages.clear()
        build.pages.update(saved)


def test_batches_name_real_pages(site):
    assert build.WAVE in (0, 1, 2, 3)
    assert {u for u, w in build.WAVES.items() if u.startswith("/new-york/")} and all(w == 3 for u, w in build.WAVES.items() if u.startswith("/new-york/"))
    assert not {u for u in build.WAVES if u not in site and not (DIST / u.strip("/") / "index.html").is_file()}


def test_states_without_a_program_have_their_own_official_facts():
    ended = {s["code"] for s in STATES if s["kind"] == "ended"}
    assert set(build.NONE_FACTS) == set(NONE) | ended
    texts = [t for rows in build.NONE_FACTS.values() for _, t, _, _ in rows]
    assert len(texts) == len(set(texts))
    for st, rows in build.NONE_FACTS.items():
        assert len(rows) >= 2 and all(u.startswith("https://") and (".gov" in u or u.startswith(("https://law.cornell.edu/", "https://apps.legislature.ky.gov"))) or "state." in u for _, _, _, u in rows), st


def test_local_facts():
    s = build.local.street
    assert s("1204-B N. Main Street Ste 4") == "Main St" and s("120 US Highway 70 E") == "US Hwy 70" and s("5600 Hwy 6 N") == "Hwy 6"
    assert s("3955 S Redwood Rd") == "Redwood Rd" and s("673 E 1775 South") == "" and s("P.O. Box 9") == ""
    c = build.cities["TX", "Garland"]
    near = build.local.outside(build.site_data(), c)
    assert len(near) == 3 and all(r["city"] != "Garland" for _, r in near) and [d for d, _ in near] == sorted(d for d, _ in near)
