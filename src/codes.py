"""Pages for check engine codes: "will I pass inspection with this code?"

RULES is shared by every code page: what each program does with a lit check engine light and how the retest works.
Read on RULES_DATE from the page linked in each row. `fails` is "yes", "unsure" (no official page we read says it) or
"no" (no such check, or the light alone doesn't fail the car). Don't turn an "unsure" into a "yes" from memory or from another website.
CODES holds what belongs to one code only. A page is built for each entry, so add a code only when its text is ready.
"""
RULES_DATE = "2026-12-22"

US_RULE = ("Federal rule for engine light tests, 40 CFR 85.2207", "https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-85/subpart-W/section-85.2207")

# state: (who gets the computer check, fails, words for that column, retest, sources)
RULES = {
    "AZ": ("Yes, in the Phoenix and Tucson areas", "yes", "Yes, if the light stays on or the computer reports it on",
           "Free within 60 days of the first test",
           [("Arizona rule R18-2-1006", "https://www.law.cornell.edu/regulations/arizona/Ariz-Admin-Code-SS-R18-2-1006"), ("myAZcar FAQ", "https://myazcar.com/faqs")]),
    "CA": ("Yes, 1996 and newer", "yes", "Yes, if the light stays on with the engine running",
           "Repair and test again. The state pages we read don't promise a free retest",
           [("BAR test reference", "https://www.bar.ca.gov/industry/PDTC"), ("BAR brochure", "https://www.bar.ca.gov/pdf/smog-check-brochure.pdf")]),
    "CO": ("Yes, along the Front Range", "yes", "Yes, if the light is on",
           "One free within 10 calendar days, at any Air Care Colorado center",
           [("Colorado CDPHE", "https://cdphe.colorado.gov/motor-vehicle-emissions/emissions-inspections-for-gasoline-powered-vehicles"), ("Regulation 11", "https://regulations.justia.com/states/colorado/1000/1001/rule-5-ccr-1001-13/part-c/section-5-ccr-1001-13-c-vi")]),
    "CT": ("Yes, statewide", "yes", "Yes, if the light stays on",
           "One free within 60 days, at any test center",
           [("Connecticut OBD brochure", "https://ctemissions.com/Documents/OBD-Brochure-081221.pdf")]),
    "DE": ("Yes, gas cars from 1996 and diesels from 1997", "yes", "Yes, if the light is on for any trouble code",
           "Repair and go back. The pages we read give no deadline",
           [("Delaware rule 1126", "https://www.law.cornell.edu/regulations/delaware/7-Del-Admin-Code-SS-1126-4.0"), ("Delaware DMV handout", "https://citizen.dmv.de.gov/forms/veh_serv_forms/pdfs/Vehicle%20Failed%20Emissions%20Handout.pdf")]),
    "DC": ("Yes, 1996 and newer", "yes", "Yes, if the light is on when you arrive",
           "Two free within 20 calendar days",
           [("DC DMV: common failures", "https://dmv.dc.gov/service/common-causes-inspection-failure%E2%80%94personal-vehicles"), ("DC DMV: retests", "https://dmv.dc.gov/service/vehicle-inspection-unable-tests-failures-and-re-tests")]),
    "GA": ("Yes, in 13 metro Atlanta counties", "yes", "Yes, if the light is on",
           "One free within 30 days, at the same station, with the repair form filled in",
           [("Georgia's Clean Air Force: OBD", "https://cleanairforce.com/motorists/before-you-test/learn-about-obd-testing"), ("after you test", "https://cleanairforce.com/motorists/after-you-test")]),
    "HI": ("No. Hawaii only does a safety check", "no", "No emissions test, and the inspection rules don't mention the engine light",
           "Free within 30 days for whatever failed",
           [("Hawaii inspection rules", "https://hidot.hawaii.gov/highways/files/2026/01/HAR-19-133.2-Amendment-and-compilation-Ramseyer-20251106AS.pdf"), ("Section 19-133.2-23", "https://www.law.cornell.edu/regulations/hawaii/Haw-Code-R-SS-19-133-2-23")]),
    "IL": ("Yes, 1996 and newer, around Chicago and Metro-East", "yes", "Yes, if there's an emissions code and the light is on",
           "The first two need no approval. Bring the repair form",
           [("Illinois Air Team FAQ", "https://illinoisairteam.net/frequently-asked-questions")]),
    "IN": ("Yes, 1996 and newer, in Lake and Porter counties", "yes", "Yes. One stored trouble code is enough",
           "Drive 3 to 5 days first. The repair person must sign the back of the report",
           [("Clean Air Car Check: failures", "https://cleanaircarcheck.com/?p=13274"), ("Clean Air Car Check: OBD", "https://cleanaircarcheck.com/wp-content/uploads/2024/10/UnderstandingOnboardDiag_Brochure_v6.pdf")]),
    "LA": ("Yes, 1996 and newer gas cars, in five Baton Rouge parishes", "yes", "Yes. Louisiana lists trouble codes first among the reasons cars fail",
           "One free within 30 days, at the original station. Bring the completed Repair Form",
           [("Louisiana DEQ", "https://deq.louisiana.gov/faq/category/vehicle"), ("DEQ inspection program", "https://www.deq.louisiana.gov/page/motor-vehicle-inspection-and-maintenance")]),
    "ME": ("Yes, 1996 and newer, in Cumberland County only", "yes", "Yes in Cumberland County, if there's a code and the light is on",
           "Go back after the repair. The station may charge again",
           [("Maine inspection rules, section 175", "https://regulations.justia.com/states/maine/16/222/chapter-1/sec2-222-1-175/"), ("Maine DEP", "https://www.maine.gov/dep/air/mobile/enhancedautoinsp.html")]),
    "MD": ("Yes, 1996 and newer, in 13 counties and Baltimore City", "yes", "Yes, if the car has stored emissions trouble codes",
           "The first one is free if you go by the date on your report. After that it's $30",
           [("Maryland MVA brochure EP-016", "https://mva.maryland.gov/vehicles/Documents/Brochures/EP-016.pdf"), ("Maryland MVA", "https://mva.maryland.gov/title-registration/vehicle-emissions-safety-inspections/vehicle-emissions-inspection")]),
    "MA": ("Yes, cars less than 15 years old", "yes", "Yes, if the test finds the problem",
           "One free within 60 days, at the same station",
           [("Massachusetts Vehicle Check", "https://www.mavehiclecheck.com/motorists-basicinfo")]),
    "MO": ("Yes, around St. Louis", "yes", "Yes, if the light stays on with the engine running",
           "One free within 20 business days, at the same station",
           [("Missouri rule 10 CSR 10-5.381", "https://law.cornell.edu/regulations/missouri/10-CSR-10-5-381"), ("Gateway VIP", "https://gatewayvip.mo.gov/?p=653")]),
    "NV": ("Yes, 1996 and newer, around Las Vegas and Reno", "yes", "Yes, while the light is on",
           "Repair and pass a retest. The state page gives no free retest",
           [("Nevada DMV: OBD testing", "https://dmv.nv.gov/emission_obd.htm")]),
    "NJ": ("Yes, 1996 and newer", "yes", "Yes, if the light stays on with the engine running",
           "Up to one month after the last day of the month on your sticker",
           [("New Jersey rule 7:27B-5.6", "https://www.law.cornell.edu/regulations/new-jersey/N-J-A-C-7-27B-5-6"), ("NJ MVC: failed inspection", "https://www.nj.gov/mvc/inspection/failedinsp.htm")]),
    "NM": ("Yes, 1996 and newer, in Bernalillo County", "yes", "Yes. Either the light or a stored code is enough",
           "One free within 90 days, at the program's headquarters",
           [("New Mexico rule 20.11.100.17", "https://regulations.justia.com/states/new-mexico/title-20/chapter-11/part-100/section-20-11-100-17"), ("City of Albuquerque", "https://cabq.gov/airquality/vehicle-emissions-testing")]),
    "NY": ("Yes, from two to 25 model years old", "yes", "Yes, if the light is on",
           "At any inspection station, after the repair",
           [("New York DEC", "https://dec.ny.gov/environmental-protection/air-quality/motor-vehicle-inspection-maintenance-programs"), ("New York DMV", "https://dmv.ny.gov/inspection/new-york-vehicle-inspection-program-nyvip")]),
    "NC": ("Yes, in 19 counties", "yes", "Yes, if the computer has turned the light on",
           "Free within 60 days, at the original station",
           [("North Carolina DEQ", "https://www.deq.nc.gov/about/divisions/air-quality/motor-vehicles-and-air-quality/inspection-maintenance-im-program/emissions-inspection-results-information")]),
    "OH": ("Yes, 1996 and newer, in seven northeast counties", "unsure", "Not confirmed. Ohio EPA says a light that stays on may mean more repairs, but no official page we read says it fails you",
           "Drive two or three days after the repair, then test again",
           [("Ohio EPA fact sheet", "https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/27/echeck/docs/Readiness-fact-sheet.pdf"), ("Ohio EPA report, archived copy", "https://web.archive.org/web/2025/https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/27/echeck/docs/2023-Annual-Report.pdf")]),
    "OR": ("Yes, 1996 and newer, around Portland and Medford", "yes", "Yes, if the computer has turned the light on",
           "Free",
           [("Oregon rule 340-256-0355", "https://www.law.cornell.edu/regulations/oregon/Or-Admin-Code-SS-340-256-0355"), ("Oregon DEQ", "https://www.oregon.gov/deq/Vehicle-Inspection/Pages/Failed-vehicle.aspx")]),
    "PA": ("Yes, most cars from 1996 on, in 17 counties", "yes", "Yes, if the light stays on or there's a code with the light on",
           "One free within 30 days, at the same station",
           [("Pennsylvania Code, chapter 177", "https://epa.gov/sites/default/files/2017-08/documents/title_67_chapter_177_subchapter_c_eim_testing_20_pgs.pdf")]),
    "RI": ("Yes, 1996 and newer", "unsure", "Not confirmed. The rules require the computer test, but the text we read doesn't say what a lit light does",
           "One free within 30 days, at the same station",
           [("Rhode Island rule 280-RICR-30-15-1", "https://rules.sos.ri.gov/regulations/part/280-30-15-1"), ("Rhode Island DMV FAQ", "https://dmv.ri.gov/registrations-plates-titles/inspections-emissions/faqs")]),
    "TX": ("Yes, gas cars 2 to 24 years old, in 18 counties", "yes", "Yes, if there's a code and the light is on",
           "One free within 15 days, at the same station",
           [("Texas DPS: emissions testing", "https://www.dps.texas.gov/node/379"), ("30 Tex. Admin. Code 114.53", "https://www.law.cornell.edu/regulations/texas/30-Tex-Admin-Code-SS-114-53")]),
    "UT": ("Yes, in five counties", "yes", "Yes in Salt Lake County, if the light is on with a code, and in Cache County, if it's on with the engine running. We couldn't confirm the wording for Davis, Utah and Weber",
           "Salt Lake County: up to two free within 30 days. Cache County: one free within 15 days. Both at the same station",
           [("Salt Lake County study guide, archived copy", "https://web.archive.org/web/20250413115203/https://www.saltlakecounty.gov/globalassets/1-site-files/health/programs/air/tech_studyguide.pdf"), ("Salt Lake County rules", "https://www.saltlakecounty.gov/globalassets/1-site-files/health/regulations/regulation-pdfs/vehicleemissions.pdf"), ("Cache County rules", "https://www.utah.gov/pmn/files/1128313.pdf")]),
    "VT": ("Yes, cars 16 model years old or newer", "yes", "Yes, if the light is on with the engine running. The July 2026 changes didn't remove this",
           "Repair and go back for the retest. The state pages give no number of days",
           [("Vermont DMV", "https://dmv.vermont.gov/node/1413"), ("Vermont Public, August 2026", "https://www.vermontpublic.org/local-news/2026-08-21/vermonts-new-car-inspection-rules-ease-up-on-brake-rust-tire-cracks-and-dashboard-lights")]),
    "VA": ("Yes, 1996 and newer, in Northern Virginia", "yes", "Yes, if an emissions code has turned the light on",
           "One free within 14 days, at the original station",
           [("Virginia rule 9VAC5-91-420", "https://law.lis.virginia.gov/admincode/title9/agency5/chapter91/section420"), ("Virginia DEQ", "https://www.deq.virginia.gov/air-energy/vehicle-emissions-air-check/why-did-my-vehicle-fail")]),
    "WV": ("No emissions test. West Virginia does a safety inspection", "no", "No, not for the light alone. If it stays on and the inspector finds no defect, the State Police manual says not to reject the car",
           "Within five days at the same station, only the items that failed are checked again",
           [("West Virginia State Police manual", "https://www.wvsp.gov/media/65/download?inline"), ("Rejection procedure", "https://www.wvsp.gov/media/67/download?inline")]),
    "WI": ("Yes, 1996 and newer, in seven southeastern counties", "yes", "Yes, if there's a code and the light is on",
           "Up to two within 30 days, at no extra charge",
           [("Wisconsin rule Trans 131", "https://www.epa.gov/system/files/documents/2025-04/wi-trans131.pdf"), ("Wisconsin Legislative Council", "https://docs.legis.wisconsin.gov/misc/lc/issue_briefs/2026/transportation/ib_vehicle_emissions_testing_el_2026_07_09")]),
}

CATALYST_READY = "The catalyst self-check must be finished"
CATALYST = {**{k: CATALYST_READY for k in ("CT", "IL", "MD", "MA", "NJ", "OR", "VA", "WI")},
            "MO": "A new converter only counts toward a cost waiver if the failed report shows a code from P0420 to P0439"}
HELP = {"CA": "If you qualify by income, the state can pay up to $1,450 toward repairs on a 1996 or newer car",
        "VT": "If the repair costs more than $200 and no warranty covers it, ask about a one-year extension"}
REPAIRED_READY = {"WI": "The self-check for the repaired part must be finished"}
EVAP = {"CO": "A missing or faulty gas cap fails the test even with the light off",
        "CT": "While you drive it ready, keep the tank between a quarter and three quarters full",
        "IL": "If a loose cap was the cause, tighten it and the light should go out in a few days",
        "LA": "If the gas cap itself fails, you need a new one made for your car",
        "NV": "The DMV says to check the gas cap before anything else",
        "NM": "Cars from 1975 to 2005 also get a gas cap pressure test",
        "NY": "The inspector also looks at the gas cap",
        "NC": "If the cap was loose, the state says tightening it usually fixes the problem",
        "OR": "The fuel vapor self-check must be finished",
        "VA": "A missing gas cap gets the car turned away"}

HELP_SRC = [("California BAR: repair assistance", "https://www.bar.ca.gov/cap/repair"), ("Vermont DMV: time extension", "https://dmv.vermont.gov/enforcement-and-safety/vehicle-inspections/time-extension-waiver")]
EVAP_SRC = [("Colorado CDPHE: gas cap check", "https://cdphe.colorado.gov/motor-vehicle-emissions/emissions-inspections-for-gasoline-powered-vehicles"),
            ("Oregon rule 340-256-0355", "https://www.law.cornell.edu/regulations/oregon/Or-Admin-Code-SS-340-256-0355"),
            ("GM bulletin on P0442 and P0455 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2021/MC-10198890-9999.pdf"),
            ("Nissan bulletin NTB13-097 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2022/MC-10208948-0001.pdf")]


def costs(*rows):
    """The repair cost list: (part, range, source, url)."""
    return ('<h2 id="cost">What the repair costs</h2>\n<dl class="facts">' + "\n".join(f'<dt>{a}</dt><dd>{b} (<a href="{u}" rel="noopener">{s}</a>)</dd>' for a, b, s, u in rows)
            + "</dl>\n<p>These are national ranges, not quotes. Your model and local labor rates decide the price.</p>")


RP = "RepairPal, September 2026"
O2 = ("Oxygen sensor", "$200 to $500, parts and labor", "ConsumerAffairs", "https://www.consumeraffairs.com/automotive/oxygen-sensor-replacement-cost.html")
CONVERTER = ("Catalytic converter", "$1,000 to $4,000, parts and labor", "AAA", "https://www.aaa.com/autorepair/articles/how-much-does-a-catalytic-converter-cost")
MANIFOLD = ("Exhaust manifold gasket", "$417 to $596 on average", RP, "https://www.repairpal.com/estimator/exhaust-manifold-gasket-replacement-cost")
MAF = ("Airflow sensor", "$274 to $381 on average", RP, "https://repairpal.com/estimator/mass-airflow-sensor-replacement-cost")
INTAKE = ("Intake manifold gasket", "$683 to $834 on average", RP, "https://repairpal.com/estimator/intake-manifold-gasket-replacement-cost")
PURGE = ("Purge valve", "$210 to $251 on average", RP, "https://repairpal.com/estimator/purge-valve-replacement-cost")
CANISTER = ("Charcoal canister", "$558 to $643 on average", RP, "https://repairpal.com/estimator/fuel-evaporative-canister-replacement-cost")
COIL = ("Ignition coil", "$238 to $320 on average", RP, "https://www.repairpal.com/estimator/ignition-coil-replacement-cost")
PLUGS = ("Spark plugs", "$100 to $250 on most cars, and $500 or more on some larger engines", "AAA", "https://ww2.aaa.com/autorepair/articles/what-is-the-average-spark-plug-replacement-cost")
CAP = ("Gas cap", "$15 to $60 for the part, or $75 to $160 at a shop", "Jerry", "https://jerry.ai/car-repair/gas-cap-replacement-cost/")
SMOKE = ("Smoke test to find a leak", "$100 to $200 more", "Jerry", "https://jerry.ai/car-repair/gas-cap-replacement-cost/")

# `extra` adds a line to a state's retest cell; `body` goes before the state table and `after` below it.
CODES = {
    "P0420": dict(
        name="Catalyst system efficiency below threshold (bank 1)",
        title="P0420 Code: Will Your Car Pass Inspection? By State",
        desc="Can you pass inspection with a P0420 code? Usually not while the check engine light is on. Rules and free retests by state, causes and repair costs.",
        cost="About $200 to $4,000, from an oxygen sensor to a new catalytic converter",
        body="""<h2 id="meaning">What P0420 means</h2>
<p>The full name is "catalyst system efficiency below threshold, bank 1". In plain words, your car's computer thinks the catalytic converter isn't cleaning the exhaust well enough.</p>
<p>It decides by comparing two oxygen sensors, one before the converter and one after it. In a healthy car they read very differently. When the second starts to copy the first, the computer stores P0420 and turns on the light. Bank 1 is the side of the engine with cylinder 1. The same fault on the other side is <a href="/check-engine-light/p0430/">P0430</a>.</p>
<p>The car often drives as usual, so many people first hear about it at the inspection.</p>
<h2>What usually causes it</h2>
<ul><li><b>A worn-out converter.</b> This is the most common cause.</li>
<li><b>An exhaust leak near the sensors.</b> A cracked manifold or a bad gasket can throw off the readings, even if the converter is fine.</li>
<li><b>A bad oxygen sensor or its wiring.</b> The computer is only as good as what the sensor tells it.</li>
<li><b>A misfire.</b> Fuel that doesn't burn in the engine overheats the converter and can melt it. If you also have <a href="/check-engine-light/p0300/">P0300</a>, fix that first or the new converter may fail too.</li>
<li><b>Oil or coolant getting into the exhaust.</b> Both coat the converter. An engine that burns oil can ruin the next one too.</li>
<li><b>The car's software.</b> On some models the maker's fix starts with an update, not a converter. Honda says so for the 2014 to 2016 CR-Z, and Ford for some 2022 and 2023 F-150 hybrids.</li></ul>
<h2>Before you buy a converter</h2>
<ol class="steps"><li><b>Ask for every stored code, not only P0420.</b> A misfire or sensor code changes the repair.</li>
<li><b>Have the exhaust checked for leaks.</b> It's quicker and cheaper than guessing.</li>
<li><b>Ask a dealer about service bulletins</b> for your exact model and year.</li>
<li><b>Check the warranty.</b> Federal law covers the catalytic converter for 8 years or 80,000 miles, even if you bought the car used.</li></ol>
""" + costs(O2, MANIFOLD, CONVERTER) + """
<p><b>Ordering a converter online?</b> California, Colorado, Maine and New York have their own rules for aftermarket converters and want ones approved to California's standard. In Maine that covers 2001 and newer cars certified for all 50 states. Ask the shop before you buy, because the cheapest one may not be legal there.</p>""",
        extra={**CATALYST, **HELP},
        after="""<h2>The light is off, but P0420 is still stored</h2>
<p>That can go either way:</p>
<ul><li><b>Still a fail:</b> Indiana fails a car for one stored code, and so does Bernalillo County, New Mexico. California fails 2010 and newer cars with a permanent code, unless they've done 15 warm-up cycles and 200 miles since the codes were cleared.</li>
<li><b>Not a fail by itself:</b> Wisconsin passes the computer test if the light isn't on, even with codes stored. Maine and Pennsylvania also look for the code and the light together.</li></ul>
<h2>Why clearing P0420 doesn't work</h2>
<p>Clearing the code also erases the car's self-checks, and too many unfinished checks get you turned away or failed. The catalyst check needs real driving to finish, and if the fault is still there, P0420 comes back.</p>
<p>There's an extra catch with this code. If you failed because of the converter, eight states won't pass you on the retest until the catalyst check has finished: Connecticut, Illinois, Maryland, Massachusetts, New Jersey, Oregon, Virginia and Wisconsin. Connecticut suggests about a week of mixed city and highway driving. Ask the shop to confirm that the catalyst monitor says "ready" before you go back.</p>""",
        src=[US_RULE, ("Kelley Blue Book: P0420", "https://www.kbb.com/obd-ii/p0420"), ("Brake & Front End: diagnosing P0420", "https://www.brakeandfrontend.com/catalytic-converters-diagnosing-p0420-or-p0430-dtcs/"),
             ("Honda service bulletin 22-040 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2022/MC-10222076-0001.pdf"), ("Ford service bulletin 25-2233 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2025/MC-11018783-0001.pdf"),
             ("EPA: emissions warranty facts", "https://19january2021snapshot.epa.gov/sites/static/files/2013-08/documents/420f09048.pdf"),
             ("California ARB: aftermarket converters", "https://ww2.arb.ca.gov/node/1169"), ("Colorado: aftermarket converters", "https://cdphe.colorado.gov/motor-vehicle-emissions/aftermarket-catalytic-converters"),
             ("Maine DEP: converter standards", "https://www.maine.gov/dep/air/mobile/catconverter.html"), ("New York DEC: converter guide", "https://extapps.dec.ny.gov/docs/air_pdf/amccguide.pdf"),
             ("Maryland rule 11.14.08.13, retests", "https://www.law.cornell.edu/regulations/maryland/COMAR-11-14-08-13"), *HELP_SRC]),
    "P0171": dict(
        name="System too lean (bank 1)",
        title="P0171 Code: Does a Lean Engine Fail Inspection? By State",
        desc="P0171 means too much air or too little fuel. See if it fails your state inspection, how the free retest works, the usual causes and what repairs cost.",
        cost="About $200 to $834, from an oxygen sensor to an intake manifold gasket",
        body="""<h2 id="meaning">What P0171 means</h2>
<p>"System too lean, bank 1" means there's too much air, or too little fuel, in the mix that burns on the cylinder 1 side of the engine.</p>
<p>The computer notices because it keeps adding fuel to get the mix right. When it has added about as much as it can and the mix is still lean, it gives up and turns on the light.</p>
<p>You may feel a rough idle, weak acceleration or stalling at stoplights. A hiss under the hood points to an air leak.</p>
<h2>What usually causes it</h2>
<ul><li><b>Air getting in where it shouldn't.</b> The most common cause. Look for a cracked hose, a loose intake duct or a leaking intake gasket.</li>
<li><b>A dirty or failing airflow sensor.</b> It tells the computer there's less air than there really is.</li>
<li><b>Not enough fuel.</b> A weak pump, a clogged filter or dirty injectors.</li>
<li><b>An exhaust leak or a bad oxygen sensor.</b> Either one can make a normal mix look lean.</li></ul>
<p>Some cars have a known weak spot. On many 2007 to 2014 GM trucks and SUVs with a V8, the engine cover can rub a hole in a breather tube. GM's fix is a new tube.</p>
<h2>What to check first</h2>
<ol class="steps"><li><b>Look at the hoses.</b> Start with the air duct between the filter and the engine, above all if someone worked there recently.</li>
<li><b>See if P0174 is there too.</b> P0171 alone suggests a problem on one side. With <a href="/check-engine-light/p0174/">P0174</a>, look for something both sides share, such as the airflow sensor or fuel pressure.</li>
<li><b>Don't start with the oxygen sensor.</b> It's often only reporting the problem. Ask the shop for a leak test first.</li></ol>
""" + costs(O2, MAF, INTAKE) + """
<p>A cracked hose can cost much less than any of these. Fix it soon either way: a lean engine can knock and overheat the catalytic converter, which is a far bigger bill.</p>""",
        extra={**REPAIRED_READY, "TX": "The state lists fuel metering problems among the reasons cars fail", **HELP},
        after="""<h2>Before you go back for the retest</h2>
<p>If the shop cleared the code, the car has to repeat its self-checks before a station can test it. In many programs, a 2001 or newer car can have only one unfinished check.</p>
<p>P0171 may take a few drives to come back, so a light that stays off the first day doesn't prove much. Drive for several days in town and on the highway. If the light is still off, ask the shop to read the fuel trim, which is how much fuel the computer is adding. If it's back near normal, the repair worked.</p>""",
        src=[US_RULE, ("Kelley Blue Book: P0171", "https://www.kbb.com/obd-ii/p0171/"), ("GM bulletin PIP5341 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2015/MC-10114925-9999.pdf"),
             ("Texas DPS: why cars fail", "https://www.dps.texas.gov/node/379"), ("North Carolina DEQ: unfinished checks", "https://www.deq.nc.gov/about/divisions/air-quality/motor-vehicles-and-air-quality/inspection-maintenance-im-program/emissions-inspection-results-information"), *HELP_SRC]),
    "P0174": dict(
        name="System too lean (bank 2)",
        title="P0174 Code: Can You Pass Inspection? Rules by State",
        desc="P0174 is a lean mix on bank 2, often together with P0171. Check if it fails inspection in your state, what to look at first and the cost of repairs.",
        cost="About $200 to $834, from an oxygen sensor to an intake manifold gasket",
        body="""<h2 id="meaning">What P0174 means</h2>
<p>P0174 is "system too lean, bank 2". The side of the engine without cylinder 1 is getting too much air for the fuel it burns.</p>
<p>You'll mostly see it on V6, V8 and flat engines, because most four-cylinder engines have only one bank. It often comes with its twin, <a href="/check-engine-light/p0171/">P0171</a>, and that pair is the best clue you have.</p>
<h2>P0174 alone, or with P0171?</h2>
<ul><li><b>Both codes:</b> suspect something that feeds the whole engine. That can be a dirty airflow sensor, low fuel pressure or a leak in the main air duct.</li>
<li><b>Only P0174:</b> suspect something on that side. That can be a leaking intake gasket, a cracked hose, a bad sensor or an exhaust leak before the sensor.</li></ul>
<p>It's a clue, not proof. An air leak close to one bank can still set both codes.</p>
<h2>Known problems on some models</h2>
<ul><li><b>GM 3.6-liter V6,</b> in models such as the 2012 to 2019 Traverse and Enclave: GM tells dealers to test a breather tube on the intake, then the purge valve.</li>
<li><b>Nissan,</b> in models such as the 2017 to 2019 Murano, Frontier and Titan: the bulletin says not to replace the air-fuel sensor unless a second code, P2096 to P2099, points to it.</li></ul>
""" + costs(O2, PURGE, MAF, INTAKE) + """
<p>Ask for the cause in writing before you approve parts. With a lean code, a sensor is easy to sell and often not the problem.</p>""",
        extra={**REPAIRED_READY, "TX": "The state lists fuel metering problems among the reasons cars fail", **HELP},
        after="""<h2>If you had both codes</h2>
<p>Make sure both are gone, not just one. One repair often clears the pair when the cause was shared. If P0174 comes back alone, there's a second leak on that side, and the light will fail you again.</p>
<p>Free retests have a deadline, and in many states you must return to the same station. Check your row above before you book the repair, so the work and a few days of driving fit inside it.</p>""",
        src=[US_RULE, ("O'Reilly: P0171 and P0174", "https://www.oreillyauto.com/check-engine-light-code-p0171-and-p0174-fuel-trim-system-lean"), ("GM bulletin PIP5549A (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2019/MC-10160986-9999.pdf"),
             ("Nissan bulletin NTB19-022 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2019/MC-10158432-9999.pdf"), ("Texas DPS: why cars fail", "https://www.dps.texas.gov/node/379"), *HELP_SRC]),
    "P0300": dict(
        name="Random or multiple cylinder misfire",
        title="P0300 Code: Will a Misfire Fail Inspection? By State",
        desc="P0300 is a random misfire. It usually fails inspection, and a flashing light means stop driving. State rules, free retests, causes and repair costs.",
        cost="About $100 to $500 for spark plugs or a coil. A ruined converter adds $1,000 to $4,000",
        body="""<h2 id="meaning">What P0300 means</h2>
<p>A misfire is when the fuel in a cylinder doesn't burn as it should. P0300 means it's happening in more than one cylinder, or moving around. Codes from P0301 up name one cylinder: P0302 is cylinder 2.</p>
<p><b>Is the light flashing? Don't drive to the inspection.</b> A flashing light means a severe misfire. Unburned fuel reaches the catalytic converter and can destroy it quickly. Nevada's DMV says to stop driving and get service right away.</p>
<p>With a steady light you may notice shaking at idle, slow acceleration or higher fuel use.</p>
<h2>What usually causes it</h2>
<ul><li><b>Worn spark plugs.</b> The most common cause, and the cheapest.</li>
<li><b>Ignition coils or wires.</b> If one cylinder's code shows up too, start there.</li>
<li><b>Fuel trouble.</b> Dirty injectors, a weak pump or an almost empty tank.</li>
<li><b>An air leak.</b> You'll often see <a href="/check-engine-light/p0171/">P0171</a> as well.</li>
<li><b>Engine wear.</b> A blown head gasket, low compression or bad timing. Less common, and the expensive one.</li></ul>
<h2>What to ask the shop</h2>
<ol class="steps"><li><b>When were the plugs last changed?</b> Check the mileage in your owner's manual before paying for a diagnosis.</li>
<li><b>Can you swap a coil to another cylinder?</b> If the misfire moves with it, the coil is bad.</li>
<li><b>Did you check compression?</b> Ask this if new plugs and coils don't fix it.</li>
<li><b>Is there a software update?</b> Honda's fix for some 2017 and 2018 CR-Vs includes an oil change and new software. Plugs only come next if the code returns.</li></ol>
""" + costs(PLUGS, COIL, CONVERTER) + """
<p>The converter is on the list because waiting can cost you one. If <a href="/check-engine-light/p0420/">P0420</a> shows up too, fix the misfire first.</p>""",
        extra={**REPAIRED_READY, "TX": "The state's own page uses a misfire code, P0301, as its example of a fail", "NV": "If the light is flashing, the DMV says to stop driving", "NY": "A blinking light means slow down and get service right away", **HELP},
        after="""<h2>A misfire that comes and goes</h2>
<p>P0300 can disappear for days, and the light with it. The code may stay stored, though, and that's enough to fail in Indiana and in Bernalillo County, New Mexico. In California, a 2010 or newer car also fails with a permanent code, unless it has done 15 warm-up cycles and 200 miles since the codes were cleared.</p>
<p>Note when it happens: cold start, rain, uphill or low fuel. That helps a shop more than the code does.</p>""",
        src=[US_RULE, ("Kelley Blue Book: P0300", "https://www.kbb.com/obd-ii/p0300"), ("Honda bulletin 19-032 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2024/MC-10253308-0001.pdf"),
             ("Nevada DMV: flashing light", "https://dmv.nv.gov/emission_obd.htm"), ("New York DEC: blinking light", "https://dec.ny.gov/environmental-protection/air-quality/motor-vehicle-inspection-maintenance-programs"), ("Texas DPS: OBD test", "https://www.dps.texas.gov/node/379"),
             ("California BAR: permanent codes", "https://www.bar.ca.gov/industry/PDTC"), *HELP_SRC]),
    "P0430": dict(
        name="Catalyst system efficiency below threshold (bank 2)",
        title="P0430 Code and Inspection: Will You Fail? State Rules",
        desc="P0430 points to the bank 2 catalytic converter. Find out if it fails inspection in your state, what to rule out first and what each repair costs.",
        cost="About $200 to $4,000, from an oxygen sensor to a new catalytic converter",
        body="""<h2 id="meaning">What P0430 means</h2>
<p>Many V6 and V8 engines have a catalytic converter on each side. P0430 says the one on bank 2, the side without cylinder 1, isn't cleaning the exhaust well enough.</p>
<p>It's the same test and the same limit as <a href="/check-engine-light/p0420/">P0420</a>, on the other side. That matters for the repair, because the shop should quote you one converter, not two.</p>
<h2>Which side is bank 2?</h2>
<p>It isn't always the passenger side. It depends on where the maker put cylinder 1. On the Honda V6 bulletin linked below, bank 2 is the front of the engine. Ask the shop to show you, because a converter on the wrong side won't fix the code.</p>
<h2>What usually causes it</h2>
<ul><li><b>A worn converter on that side.</b></li>
<li><b>An exhaust leak</b> ahead of the sensors on that side.</li>
<li><b>An oxygen sensor</b> that's failing or has damaged wiring.</li>
<li><b>An engine fault that ruined the converter,</b> such as a misfire or a bad fuel mix. Fix it first or the new one will fail too.</li>
<li><b>Software.</b> On the 2016 Pilot and some 2017 Pilots, 2017 Ridgelines and 2018 Odysseys, Honda says the computer can misjudge a good converter. The fix starts with an update, and some cars also need fuel injectors.</li></ul>
<h2>One code or both?</h2>
<p>If P0420 and P0430 appear together, two converters may have worn out at the same age. Before you pay for a pair, ask the shop to rule out a cause both sides share, such as fuel pressure or oil burning.</p>
""" + costs(O2, MANIFOLD, CONVERTER) + """
<p>Federal law covers the converter for 8 years or 80,000 miles. California, Colorado, Maine and New York also limit which aftermarket converters you can fit, so check before you order one.</p>""",
        extra={**CATALYST, **HELP},
        after="""<h2>Before the retest</h2>
<p>Eight states want proof that the new converter works. If you failed for a converter code, Connecticut, Illinois, Maryland, Massachusetts, New Jersey, Oregon, Virginia and Wisconsin won't pass you until the catalyst self-check has finished.</p>
<p>That check covers both sides of the engine, and it needs steady driving. Plan on about a week of town and highway trips, then have the shop confirm that it reads "ready".</p>
<p>In Missouri, keep the failed report. If you ask for a cost waiver, a new converter only counts when that report shows a code from P0420 to P0439. P0430 is in that range.</p>""",
        src=[US_RULE, ("Edmunds: P0430", "https://edmunds.com/obd-dtc/p0430.html"), ("Honda bulletin 19-072 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2019/MC-10162452-0001.pdf"),
             ("EPA: emissions warranty facts", "https://19january2021snapshot.epa.gov/sites/static/files/2013-08/documents/420f09048.pdf"), ("California ARB: aftermarket converters", "https://ww2.arb.ca.gov/node/1169"),
             ("Colorado: aftermarket converters", "https://cdphe.colorado.gov/motor-vehicle-emissions/aftermarket-catalytic-converters"), ("Maine DEP: converter standards", "https://www.maine.gov/dep/air/mobile/catconverter.html"),
             ("New York DEC: converter guide", "https://extapps.dec.ny.gov/docs/air_pdf/amccguide.pdf"), ("Maryland rule 11.14.08.13, retests", "https://www.law.cornell.edu/regulations/maryland/COMAR-11-14-08-13"), *HELP_SRC]),
    "P0455": dict(
        name="Evaporative system large leak",
        title="P0455 Code: Can a Gas Cap Fail Your Inspection? By State",
        desc="P0455 is a large fuel vapor leak, often a loose gas cap. See if it fails inspection in your state, what to check first and what repairs cost.",
        cost="From about $15 for a gas cap to $643 for a new charcoal canister",
        body="""<h2 id="meaning">What P0455 means</h2>
<p>Your car traps the vapor from the gas tank and burns it in the engine. Now and then the computer seals that system and checks that it holds pressure. P0455 means it found a large leak.</p>
<p>The car drives as usual. You may smell gas near the tank. If the smell is strong, have it looked at right away.</p>
<h2>Check the gas cap first</h2>
<p>A loose, cracked or missing cap is the most common cause, and you can check it yourself:</p>
<ol class="steps"><li><b>Take the cap off</b> and look at the rubber seal. Replace the cap if the seal is cracked or missing.</li>
<li><b>Put it back and turn it until it clicks,</b> if yours is the type that clicks.</li>
<li><b>Drive as usual for a few days.</b> The light doesn't go out at once. The car has to repeat the check first.</li></ol>
<p>If the light goes out and stays out, you're done. Don't go to the inspection while it's still on.</p>
<h2>If it isn't the cap</h2>
<ul><li><b>A hose that came loose or cracked,</b> often near the tank or the filler neck.</li>
<li><b>The vent valve stuck open,</b> so the system never seals.</li>
<li><b>The purge valve stuck closed,</b> so the test can't run as it should.</li>
<li><b>A cracked charcoal canister,</b> the box that stores the vapor.</li></ul>
""" + costs(CAP, SMOKE, PURGE, CANISTER),
        extra={**REPAIRED_READY, **EVAP, **HELP},
        after="""<h2>A small part, but still a fail</h2>
<p>The test doesn't care how cheap the fix is. A $15 cap that keeps the light on fails the same as a bad converter. Colorado goes further: a missing or faulty cap fails the test even when the light is off.</p>
<p>After a repair, the fuel vapor check is often one of the slowest to finish. Many programs let a 2001 or newer car have one unfinished check, so you may pass while it's still pending. Oregon is different: if you failed for a vapor leak, that check must be finished first.</p>""",
        src=[US_RULE, ("Kelley Blue Book: P0455", "https://www.kbb.com/obd-ii/p0455"), *EVAP_SRC, *HELP_SRC]),
    "P0442": dict(
        name="Evaporative system small leak",
        title="P0442 Code: Small EVAP Leak and Your State Inspection",
        desc="P0442 is a small fuel vapor leak. The car runs fine but the light can still fail you. Rules by state, how shops find the leak and repair costs.",
        cost="From about $15 for a gas cap to $643 for a new charcoal canister",
        body="""<h2 id="meaning">What P0442 means</h2>
<p>There's a small leak in the system that keeps gas vapor from escaping. "Small" here means about the size of a 0.040-inch hole, or 1 millimeter.</p>
<p>It sits between two other codes: <a href="/check-engine-light/p0455/">P0455</a> is a large leak and <a href="/check-engine-light/p0456/">P0456</a> is a very small one. The car runs the same with any of them, and most drivers only notice the light.</p>
<h2>What usually causes it</h2>
<ul><li><b>The gas cap.</b> A worn seal leaks a little even when the cap is tight.</li>
<li><b>A purge or vent valve that doesn't close fully.</b> GM names both in its bulletin for 2000 to 2021 gas models.</li>
<li><b>A line that isn't fully connected,</b> above all after work on the tank, the fuel pump or the canister.</li>
<li><b>Rust or damage on the filler neck,</b> where the cap seals.</li>
<li><b>A dried-out seal</b> on top of the fuel tank.</li></ul>
<h2>Don't replace parts by guessing</h2>
<p>Nissan's bulletin for its 2012 and newer models tells dealers not to replace the cap or any other part until they've tested the system. That's good advice for any car.</p>
<p>The usual tool is a smoke test. The shop fills the system with smoke at low pressure and looks for where it comes out. Ask for the price first, and ask to see the leak.</p>
""" + costs(CAP, SMOKE, PURGE, CANISTER),
        extra={**REPAIRED_READY, **EVAP, **HELP},
        after="""<h2>Why the light comes and goes</h2>
<p>Small leaks open and close as parts heat up and cool down. The car also needs the right conditions to run this check, so the light can go out for a while with the leak still there.</p>
<p>If the light is off on inspection day and the self-checks are finished, many states let you pass. Indiana and Bernalillo County, New Mexico, are stricter: one stored code is enough to fail. Ask a parts store or a shop to read the codes before you go.</p>""",
        src=[US_RULE, ("O'Reilly: P0442", "https://www.oreillyauto.com/how-to-hub/check-engine-light-code-p0442-small-evap-leak"), ("FenderBender: leak sizes", "https://www.fenderbender.com/running-a-shop/operations/article/33027867/diagnosing-evap-systems"), *EVAP_SRC, *HELP_SRC]),
    "P0456": dict(
        name="Evaporative system very small leak",
        title="P0456 Code: Does a Tiny EVAP Leak Fail Inspection?",
        desc="P0456 is a pinhole fuel vapor leak. It rarely affects driving, but the light can still fail you. State rules, where to look and what repairs cost.",
        cost="From about $15 for a gas cap to $643 for a new charcoal canister",
        body="""<h2 id="meaning">What P0456 means</h2>
<p>The computer found a very small leak in the fuel vapor system, about the size of a 0.020-inch hole. That's half a millimeter.</p>
<p>It isn't an emergency. The car drives normally, and you probably won't smell anything. The problem is the light: the inspection doesn't grade the size of the leak.</p>
<h2>Where a leak this small hides</h2>
<ul><li><b>The gas cap seal.</b> Dirt or a flat spot in the rubber is enough.</li>
<li><b>The edge the cap seals against.</b> A bulletin for Chrysler, Dodge, Jeep and Ram dealers describes a gouge or a paint chip there, which a new cap won't fix.</li>
<li><b>Small seals and hoses</b> around the tank and the canister.</li>
<li><b>The purge or vent valve,</b> if it doesn't close all the way.</li></ul>
<h2>What to do, in order</h2>
<ol class="steps"><li><b>Clean the cap seal and the edge of the filler neck</b> with a cloth. Look for cracks, dents and rust.</li>
<li><b>Tighten the cap and drive for several days.</b> This check doesn't run on every trip.</li>
<li><b>Try a new cap made for your car</b> if the old one looks worn.</li>
<li><b>Pay for a smoke test</b> if the light comes back. A leak this small is very hard to find by eye.</li></ol>
""" + costs(CAP, SMOKE, PURGE, CANISTER) + """
<p>For this code, finding the leak can cost more than fixing it. Agree on a limit for the diagnosis before the shop starts.</p>""",
        extra={**REPAIRED_READY, **EVAP, **HELP},
        after="""<h2>Can you just clear it before the test?</h2>
<p>It's tempting, because a tiny leak can take days to set the light again. But clearing the code also erases the other self-checks, and with too many unfinished, the station turns you away or fails you. By the time they're done, the leak may have been found again.</p>
<p>Oregon closes that gap: after a fail for a vapor leak, the fuel vapor check itself must be finished before you can pass.</p>""",
        src=[US_RULE, ("O'Reilly: P0456", "https://www.oreillyauto.com/check-engine-light-code-p0456-evap-system-leak-detected"), ("FenderBender: leak sizes", "https://www.fenderbender.com/running-a-shop/operations/article/33027867/diagnosing-evap-systems"),
             ("FCA case S2025000004 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2020/MC-10175692-9999.pdf"), *EVAP_SRC, *HELP_SRC]),
    "P0128": dict(
        name="Coolant temperature below thermostat regulating temperature",
        title="P0128 Code: Will a Bad Thermostat Fail Inspection?",
        desc="P0128 means the engine warms up too slowly, often a stuck thermostat. See if it fails inspection in your state, what to check and repair costs.",
        cost="About $477 to $747 for a new thermostat, parts and labor",
        body="""<h2 id="meaning">What P0128 means</h2>
<p>The engine isn't warming up as fast, or getting as hot, as the computer expects. It's the opposite of overheating.</p>
<p>A cold engine burns more fuel and pollutes more, so the car treats it as an emissions problem and turns on the light. You may also notice a weak heater or a temperature gauge that stays low.</p>
<h2>What usually causes it</h2>
<ul><li><b>A thermostat stuck open.</b> The most common cause. Coolant flows through the radiator all the time, so the engine never gets hot enough.</li>
<li><b>Low coolant.</b> Check it before you buy parts, and find out where it went.</li>
<li><b>A bad coolant temperature sensor.</b> The engine is warm, but the computer doesn't know it.</li>
<li><b>A radiator fan that never turns off.</b></li>
<li><b>Very cold weather and short trips.</b> The engine may not have time to warm up.</li></ul>
<h2>Check the coolant safely</h2>
<p>Do it with the engine cold. Never open the radiator cap on a hot engine, because the coolant can spray out and burn you. If the level is below the mark, top it up with the type in your owner's manual and watch whether it drops again.</p>
<h2>Sometimes it's only software</h2>
<ul><li><b>Toyota Camry, 2010 and 2011,</b> with the 2.5-liter engine and automatic transmission: Toyota updated the computer because the code came on too easily.</li>
<li><b>Subaru Forester, 2019 to 2021:</b> the code could set on long downhill drives. The fix is also an update.</li></ul>
<p>Ask a dealer to check for updates before you replace a part.</p>
""" + costs(("Thermostat, lower estimate", "$477 to $512 on average", "FIXD, December 2024", "https://www.fixdapp.com/service/car-thermostat/car-thermostat-replacement-cost/"), ("Thermostat, higher estimate", "$661 to $747 on average", "Kelley Blue Book", "https://www.kbb.com/service-repair-guide/car-thermostat-replacement-costs")) + """
<p>The two sources don't agree, so get at least two quotes. The price depends a lot on where the thermostat sits in your engine.</p>""",
        extra={**REPAIRED_READY, **HELP},
        after="""<h2>Passing in winter</h2>
<p>P0128 shows up more in cold months. Warming the car up on the way to the station won't turn off a light that's already on, and a code that's still stored is enough to fail in Indiana and in Bernalillo County, New Mexico.</p>
<p>After the repair, take a few longer drives, not only short trips. The engine has to reach full temperature for the computer to see that the problem is gone and to finish its other self-checks.</p>""",
        src=[US_RULE, ("Kelley Blue Book: P0128", "https://www.kbb.com/obd-ii/p0128"), ("Edmunds: P0128", "https://www.edmunds.com/obd-dtc/p0128-code.html"),
             ("Toyota bulletin T-SB-0045-13 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2013/SB-10061560-2280.pdf"), ("Subaru bulletin 09-75-21 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2021/MC-10199961-0001.pdf"), *HELP_SRC]),
    "P0113": dict(
        name="Intake air temperature sensor circuit high",
        title="P0113 Code: Can You Pass Inspection With It? By State",
        desc="P0113 is an air temperature sensor fault, sometimes just a loose plug. See if it fails inspection in your state, how to check it and what it costs.",
        cost="About $119 to $381, from an air temperature sensor to a full airflow sensor",
        body="""<h2 id="meaning">What P0113 means</h2>
<p>A small sensor tells the computer how warm the air going into the engine is. P0113 means its signal is too high, which usually means the circuit is open: something is unplugged, broken or dead.</p>
<p>"High" is about voltage, not heat. In fact the computer reads the air as extremely cold, around 40 degrees below zero. That can make the engine hard to start and use more fuel.</p>
<h2>What usually causes it</h2>
<ul><li><b>An unplugged or loose connector.</b> Think of this first if the light came on after a new air filter or other work under the hood.</li>
<li><b>A failed sensor.</b> On many cars it's built into the airflow sensor, so the two are replaced together.</li>
<li><b>Broken or corroded wiring.</b></li>
<li><b>A dirty air filter or sensor.</b></li>
<li><b>The engine computer.</b> Rare, and the most expensive.</li></ul>
<h2>A check you can do in five minutes</h2>
<ol class="steps"><li><b>Turn the engine off</b> and find the sensor. It's usually on the air filter box or the duct behind it.</li>
<li><b>Look at the plug.</b> Push it in until it clicks. Look for bent, green or pushed-back pins. A bulletin from the maker of Chrysler, Dodge, Jeep and Ram traces P0113 to exactly that: a pin that slid back inside the plug.</li>
<li><b>Read the air temperature with a cheap scan tool.</b> If it shows about -40 on a normal day, the circuit is open.</li></ol>
""" + costs(("Air temperature sensor", "$119 to $142 on average", RP, "https://repairpal.com/estimator/intake-air-temperature-iat-sensor-replacement-cost"), ("Airflow sensor, if it's built in", *MAF[1:])) + """
<p>If it was only the plug, it may cost you nothing.</p>""",
        extra={**REPAIRED_READY, **HELP},
        after="""<h2>You plugged it back in and the light is still on</h2>
<p>That's normal. The computer needs several good trips before it turns the light off by itself. Until then, the light still fails you.</p>
<p>You can clear the code with a scan tool, but that also resets the self-checks, and you'll need several days of mixed driving before the station can test the car. If your sticker isn't about to expire, letting the light go out by itself is simpler.</p>""",
        src=[US_RULE, ("Kelley Blue Book: P0113", "https://www.kbb.com/obd-ii/p0113"), ("JEGS: P0113 causes", "https://www.jegs.com/tech-articles/p0113-code-causes-fixes-intake-air-temperature-sensor-1-circuit-high/"),
             ("Stellantis case S2308000110 (NHTSA)", "https://static.nhtsa.gov/odi/tsbs/2023/MC-10243187-9999.pdf"), *HELP_SRC]),
}
