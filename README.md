# inspectionlane.com

US guide to emissions tests and car inspections: rules by state, station lists, and a ZIP code checker. Static site, Python standard library only.

```
python src/build.py                              # writes dist/
python -m pytest -q                              # builds and checks everything
python -m http.server -d dist                    # preview
python scripts/refresh_stations.py RAW_DIR CACHE_DIR [pa nc ...]   # re-read the lists (~15 min for all 20), place new addresses
python scripts/check_links.py                    # outside links that no longer work, after building
python scripts/geocode_stations.py CACHE_DIR RAW_DIR/ny.csv   # only to redo every map position from zero (1 GB)
python scripts/import_zips.py RAW_DIR            # refresh data/zips.json from Census files
```

After building, commit `data/lastmod.json`: it holds the date of the last real change of each page for the sitemap.

## Reuse

The repository is public because the site is hosted from it. That isn't a license to reuse our work: the terms are at https://inspectionlane.com/data-terms/ (text in `text_pages()`, `src/build.py`). The facts in the station lists belong to nobody, and each agency's own terms apply to its files. Leaflet and the font keep their own licenses.

## Where things are

- `src/states.py`: every rule, with its sources and the date checked. An empty field means the official page didn't say. Don't fill gaps from memory.
- `src/places.py`: the yes / part / no verdict for a state or county, station lists, cities, counties, metro areas.
- `src/guides.py`: national guides. `src/codes.py`: check engine code pages (state rules shared by all, plus the text of each code). `src/build.py`: page templates, search and ZIP data, sitemap.
- `data/stations/*.csv`: one list per state. `data/hand/*.csv`: short lists copied from an official page.
- `src/study.py`, `scripts/study.py`, `data/study/`: the station study. A dated snapshot that the weekly refresh doesn't touch; `scripts/study.py` explains how to make a new edition. `scripts/study_chart.py` draws its chart.
- `src/geo.py`: llms.txt, robots.txt, JSON-LD and the sourced answer boxes of the home page, `/states/` and the guides. Each sentence is tied to the rule in `states.py` it comes from: if the rule changes, a test fails until the sentence is read again.
- `static/`: CSS, JS, font (Schibsted Grotesk, OFL), icons, share image.

## Automatic refresh

`.github/workflows/refresh.yml` runs every Monday (09:17 UTC) and by hand from the Actions tab. For each state it runs `fetch_finders.py` and `import_stations.py`, and compares the result with the last list. A list that fails, moves by more than 8%, loses most of a county or loses a column is not used: the last one stays, with its date (`data/checked.json`, shown on the pages). If everything passes the tests, it commits to `main` and starts the publish workflow.

- The run's summary says what changed per state and which outside links are broken.
- The run turns red, and GitHub emails, when a list hasn't had a good read for 40 days or the tests fail.
- Texas and Pennsylvania answered GitHub in only one of three runs (Dec 21, 2026). When they don't, they keep the last list. If that lasts, read them from another machine: `python scripts/refresh_stations.py RAW CACHE tx pa`, then test, commit and open a pull request.
- To accept a real big change: run it by hand with the state and "accept".
- A pull request that touches `scripts/` runs the same thing without saving.
- `places.tidy()` cleans spacing and stray punctuation in names and addresses when the site is built. The files keep the text of the state, because `coords.json` and `zip_fill.json` use it as a key.
- `places.price()` is the "Cost" line of the answer box and the ZIP checker. Only Oregon and Utah County publish a price per shop: don't estimate the others.
- The lists in `data/hand` (CO, DC, DE, IL, IN, OR, and Weber and Cache counties in `ut/`) are typed from a page: check them by hand and update their date in `data/checked.json`.
- Town names are corrected on import with `data/towns.json` (Census spellings, made by `import_towns.py`): "Prt Jffrsn Sta" and "Port Jeff Sta" are one town. Names without a sure match stay as the state wrote them.
- A city page appears at 8 stations and stays down to 5. A page that disappears goes to `data/gone.json` and sends people to the page written next to it.

## Station sources

`fetch_finders.py` downloads all of these.

| File | Source |
|---|---|
| ca.tsv | https://www.dca.ca.gov/consumers/public_info/index.html (AutomotiveRepair file) |
| ny.csv | https://data.ny.gov/resource/nhjr-rpi2.csv?$limit=100000 |
| nj.csv | https://data.nj.gov/resource/t6tk-mr48.csv?$limit=10000 |
| md.csv | https://opendata.maryland.gov/resource/7wvg-ezcw.csv |
| az.json | ADEQ station layer on services.arcgis.com, linked from https://azdeq.gov/node/231 |
| tx.json | https://www.dps.texas.gov/apps/rsd/vi/VIactiveStationLocator/default.aspx, read county by county |
| ga.json | https://cleanairforce.app station finder, by `fetch_finders.py` |
| va.json | https://testing.virginiavip.org station finder (its hours are the same default for every station, so they are left out) |
| nv.json | https://dmvapp.nv.gov emissions station finder |
| nc.json | https://apps.ncdot.gov/dmv/emissions/ inspection station finder, ZIP by ZIP |
| pa.json | https://docs.penndot.pa.gov/Public/DVSPubsForms/New%20Safety%20Station.pdf, updated daily. Safety stations. The emissions ones come from the county lists at http://www.drivecleanpa.state.pa.us/stations/ (no https), joined by station number and ZIP code. If either site fails, the last list stays |
| mo.json | https://apps.mshp.dps.mo.gov/HP81Web/stationLocations.jsp |
| ma.json | https://massdashboard.com/public/forms/locator.aspx, the locator behind mavehiclecheck.com. Classes A, B and D, which inspect ordinary cars |
| vt.json, vt_towns.txt | https://www.vt-avip.com station locator, and the Census list of towns (national_cousub2020.txt) for the county |
| ri.json | https://www.riinspection.org station directory |
| ct.json, wi.json | https://ctemissions.com and https://www.wisconsinvip2.org, same software as Virginia's |
| data/zip_fill.json | ZIP codes for the lists that give none (TX, VT, GA, IL), written by `geocode_stations.py` from Census address ranges. Checked on 7 counties whose lists do give ZIP codes: 97 to 100% agree. No match, no ZIP |
| data/neighbors.json | Counties that touch each emissions county of TX, GA and PA, and each county of NY, written by `import_neighbors.py` from https://www2.census.gov/geo/docs/reference/county_adjacency/county_adjacency2025.txt |
| nm.json | The Google map embedded in https://cabq.gov/airquality/vehicle-emissions-testing |
| hi.json | https://hidot.hawaii.gov/highways/ PDF of August 2025 |
| oh.json | The map data in https://www.ohioecheck.info/locations: stations, OBD-only shops, kiosks, hours and positions |
| ut.json, slc.txt | Salt Lake County PDF, https://www.aircheckdavis.org/InspectionStations and https://airquality.utahcounty.gov/station-search (with fees). Names of owners and mailing addresses are left out |
| data/hand/ut | aircheckweber.org and aircheckcache.org, /InspectionStations, read in a browser on December 22, 2026: the first one sends an incomplete certificate chain |
| data/hand | DE (four DMV locations), IL (the 31 sites of the Air Team locator, airteam.app/forms/locator.cfm, December 22, 2026), OR (7 DEQ stations, plus the "Hosts" table of deqtoo.org/Home/ParticipantList with each shop's fee, December 22, 2026; not the dealership, provider or fleet tables), CO (18 Air Care Colorado stations, plus the diesel stations of dmv.colorado.gov/licensed-diesel-emissions-testing-stations, without the three for heavy trucks only and one closed), IN, DC: links in `LISTS` in `src/places.py` |
| zips | Census 2020 ZCTA relationship files and 2024 ZCTA gazetteer |

North Carolina marks each station S, O or E without a legend. "Safety only" for S is our reading: S is 2,205 of the 2,759 stations outside the 19 emissions counties and only a few percent inside them.

No list for Louisiana (the only one we could read is from 2017; the state DEQ page links to one on dpsweb.dps.louisiana.gov that blocks automatic reading), Maine and West Virginia (their pages don't publish one). Virginia's list is emissions only: the State Police says no list of its ~4,200 safety stations is online (vsp.virginia.gov/bfo/find-a-safety-office/, read Dec 22, 2026), so its page explains how to find one.

## Map

`data/coords.json` holds one point per station address. `geocode_stations.py` matches the address to the street and house number range in Census TIGER/Line files, so no address is sent to a geocoding service. The station finders' own points (`data/points/`) and New York's file fill gaps and check the result: the median difference is under 100 m. An address without a sure match gets no pin and the page says how many are missing.

City pages load Leaflet (in `static/leaflet/`) and OpenStreetMap tiles only when the map scrolls into view. Pin numbers match the list. "Closest to me" and "Use my location" use the location on the device only.

A five-digit number in a list's box, or `#zip-77002` in the address, puts the stations closest to that ZIP code first. The build writes `data/near/770.json` (the middle of each ZIP code and its five closest stations, chosen by `suits()` in `src/build.py`) and `data/place/h.json` (every U.S. town, for the search box). If a list starts to say who does what, teach `suits()` about it.

Only businesses are published. Never import personal licenses (inspectors, technicians).
