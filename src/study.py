"""Text of /inspection-station-study/. Its numbers come from data/study/*.csv, made by scripts/study.py."""
import csv
import html
from datetime import date
from pathlib import Path

DATE = date(2026, 12, 21)
URL = "/inspection-station-study/"
DATA = Path(__file__).resolve().parent.parent / "data" / "study"
LANES = "IN DC CO DE MD AZ".split()  # the state, or its one contractor, runs the stations
NEAR = "PA NY NC RI MA NJ VT MO CT TX GA MD".split()

BOROUGH = {"NYNew York County": " (Manhattan)", "NYRichmond County": " (Staten Island)", "NYKings County": " (Brooklyn)"}

rows = {r["code"]: r for r in csv.DictReader(open(DATA / "states.csv", encoding="utf-8"))}
counties = list(csv.DictReader(open(DATA / "counties.csv", encoding="utf-8")))


def num(x):
    return f"{int(x):,}"


def about(x):
    """608 -> 600, 215486 -> 215,000: what a sentence can say without false precision."""
    x = int(x)
    step = 10 ** (len(str(x)) - 2) if x < 10_000 else 5 * 10 ** (len(str(x)) - 3)
    return f"{round(x / step) * step:,}"


def per(st):
    return about(rows[st]["vehicles_per_station"])


def ranking(state_url):
    top = max(float(r["stations_per_10k_vehicles"]) for r in rows.values())
    out = ""
    for i, r in enumerate(rows.values(), 1):
        v = float(r["stations_per_10k_vehicles"])
        out += (f'<tr><td class="num">{i}</td><th scope="row"><a href="{state_url(r["code"])}">{r["state"]}</a><small>{html.escape(r["area"])}</small></th>'
                f'<td class="num count">{num(r["stations"])}</td><td class="num">{num(r["vehicles_per_station"])}</td>'
                f'<td class="barcell"><i style="width:calc((100% - 64px) * {v / top:.4f})"></i><span>{v:.2f}</span></td></tr>')
    return ('<div class="scroll" tabindex="0" role="region" aria-label="Ranking"><table class="rank"><thead><tr><th scope="col" class="num">#</th><th scope="col">Where</th><th scope="col" class="num count">Stations</th>'
            f'<th scope="col" class="num">Household vehicles per station</th><th scope="col">Stations per 10,000 household vehicles</th></tr></thead><tbody>{out}</tbody></table></div>')


def distance():
    out = ""
    pick = sorted((rows[k] for k in NEAR), key=lambda r: float(r["pct_over_5_miles"]))
    top = max(float(r["pct_over_5_miles"]) for r in pick)
    for r in pick:
        v = float(r["pct_over_5_miles"])
        out += (f'<tr><th scope="row">{r["state"]}<small>{html.escape(r["area"])}</small></th><td class="num">{r["median_miles"]}</td>'
                f'<td class="barcell"><i style="width:calc((100% - 64px) * {v / top:.4f})"></i><span>{v:.1f}%</span></td></tr>')
    return ('<div class="scroll" tabindex="0" role="region" aria-label="Distances"><table class="rank"><thead><tr><th scope="col">Where</th><th scope="col" class="num">Miles to the nearest station, half of residents</th>'
            f'<th scope="col">Residents more than 5 miles away</th></tr></thead><tbody>{out}</tbody></table></div>')


def thin(st, k=5):
    mine = [r for r in counties if r["code"] == st and int(r["household_vehicles"]) >= 10_000]
    return mine[:k]


def thin_table():
    out = ""
    for st in ("NJ", "NY", "NC", "PA"):
        r = rows[st]
        lines = "".join(f"<li>{c['county']}{BOROUGH.get(c['code'] + c['county'], '')}<span>{num(c['vehicles_per_station'])}</span></li>" for c in thin(st))
        out += f'<div><h3>{r["state"]}</h3><p class="src">State figure: {num(r["vehicles_per_station"])}</p><ul class="links one">{lines}</ul></div>'
    return f'<div class="three">{out}</div>'


TITLE = "Car Inspection Stations per Vehicle, by State (2026 Study)"
DESC = (f"Vermont has one inspection station for every {per('VT')} household vehicles. Maryland has one for every {per('MD')}. We counted official lists in 22 states and D.C.")


def page(state_url, mail):
    assert len(rows) == 23 and list(rows)[0] == "VT" and list(rows)[-1] == "AZ" and {*LANES} == {*list(rows)[-6:]}  # the text below says so
    total = sum(int(r["stations"]) for r in rows.values())
    va, pa, md = rows["VT"], rows["PA"], rows["MD"]
    nj, ny = thin("NJ")[0], thin("NY")[0]
    day = f"{DATE:%B} {DATE.day}, {DATE.year}"
    return f"""<article class="guide study"><h1>Vermont has a car inspection station for every {per('VT')} vehicles. Maryland has one for every {per('MD')}.</h1>
<p class="short">Where a test is required, how easy it is to find a station depends mostly on who does the work: thousands of private shops, or a few state-run lanes.</p>
<p class="src">Published {day}. Based on {num(total)} stations from official lists in 22 states and D.C.</p>
<h2>What we found</h2>
<ul><li><b>Vermont and Pennsylvania have the most stations for their cars.</b> Vermont lists {num(va['stations'])} stations, one per {num(va['vehicles_per_station'])} household vehicles. Pennsylvania lists {num(pa['stations'])}, one per {num(pa['vehicles_per_station'])}.</li>
<li><b>The six places at the bottom all use a small network of lanes instead of private shops.</b> They are Indiana, D.C., Colorado, Delaware, Maryland and Arizona.</li>
<li><b>Neighbors can be far apart.</b> In Maryland's testing area, {float(md['pct_over_5_miles']):.0f}% of residents live more than 5 miles from a station. In Pennsylvania it is {pa['pct_over_5_miles']}%.</li>
<li><b>Coverage is uneven inside states too.</b> {nj['county']}, New Jersey, has {num(nj['stations'])} stations, one per {num(nj['vehicles_per_station'])} household vehicles. In Manhattan it is one per {num(ny['vehicles_per_station'])}, against {num(rows['NY']['vehicles_per_station'])} for New York State.</li></ul>
<h2>The ranking</h2><p>Where only some counties test, we count the vehicles and the stations of those counties, not of the whole state.</p>{ranking(state_url)}
<p class="src">Fewer stations doesn't mean a worse program. A state lane can test far more cars in a day than a repair shop with one bay, and some states test every two years instead of every year. We have no data on waiting times.</p>
<h2>How far people live from a station</h2><p>Straight-line distance from where people live to the nearest station on the same state's list. Driving distance is longer.</p>{distance()}
<h2>Counties with the fewest stations for their cars</h2><p>Household vehicles per station, in counties with at least 10,000 vehicles. We compare counties only in states that inspect cars statewide and name the county of each station.</p>{thin_table()}
<h2>What the ranking leaves out</h2><ul><li><b>Illinois and Oregon</b>: drivers can also test at partner shops that aren't on the lists we use.</li><li><b>Ohio</b>: the only full list we found is from 2023.</li><li><b>Hawaii</b>: the state's list is from August 2025 and mixes in rental and fleet shops.</li>
<li><b>Louisiana, Maine and West Virginia</b>: we found no current official list.</li><li><b>Virginia</b> is counted for its Northern Virginia emissions stations only, and <b>Utah</b> for Salt Lake County only, because those were the lists we had when we counted.</li></ul>
<h2>How we did it</h2><ul><li><b>Stations.</b> Official lists read on {day}. <a href="/methodology/">Each source is linked here</a>. Our other pages refresh most weeks, so their counts can differ a little from this snapshot.</li>
<li><b>Vehicles.</b> Cars, vans and light trucks kept at home, from the Census Bureau's American Community Survey 2020-2024, table B25046. It leaves out company fleets, and it includes vehicles that are exempt from testing. Missouri, for example, only inspects cars past ten model years or 150,000 miles.</li>
<li><b>Residents.</b> Census Bureau estimates for July 2025. For distances, the 2020 census center of population of each block group.</li>
<li><b>Map points.</b> We placed {min(int(rows[k]['stations_on_map_pct']) for k in NEAR)}% to 100% of the stations, depending on the state. The rest are left out of the distances, so the real ones are the same or shorter. We give no distances for Delaware, Colorado and Arizona, where one missing station would change the result.</li>
<li><b>Test area edges.</b> In Colorado and Arizona the testing area doesn't follow county lines. We used whole counties, so their figures are approximate.</li></ul>
<h2>Use this data</h2><p>Download the <a href="{URL}states.csv" download>state table (CSV)</a>, the <a href="{URL}counties.csv" download>county table (CSV)</a> or the <a href="{URL}chart.png" download>chart (PNG)</a>. You can quote the figures and show the chart, with credit to Inspection Lane and a link to this page. To republish the tables, <a href="/data-terms/">ask us first</a>.</p>
<p>Need another cut of the numbers for your state or county? Write to {mail}.</p>
<h2>Sources</h2><ul><li><a href="https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/" rel="noopener">Census Bureau: ACS 2020-2024, table B25046</a></li><li><a href="https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/" rel="noopener">Census Bureau: county population estimates, 2025</a></li>
<li><a href="https://www2.census.gov/geo/docs/reference/cenpop2020/blkgrp/" rel="noopener">Census Bureau: 2020 centers of population</a></li><li><a href="/methodology/">Station lists, state by state</a></li></ul></article>"""
