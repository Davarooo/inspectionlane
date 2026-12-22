"""Pages for check engine codes: "will I pass inspection with this code?"

RULES is shared by every code page: what each program does with a lit check engine light and how the retest works.
Read on RULES_DATE from the page linked in each row. `fails` is "yes", "unsure" (no official page we read says it) or
"no" (no such check). Don't turn an "unsure" into a "yes" from memory or from another website.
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
           "One free within 30 days, at the original station",
           [("Louisiana DEQ", "https://deq.louisiana.gov/faq/category/vehicle")]),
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
           [("Ohio EPA fact sheet", "https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/27/echeck/docs/Readiness-fact-sheet.pdf"), ("Ohio EPA report", "https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/27/echeck/docs/2023-Annual-Report.pdf")]),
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
    "UT": ("Yes, in five counties", "yes", "Yes in Salt Lake County, if the light is on with a code. We couldn't confirm the wording for Cache, Davis, Utah and Weber",
           "Salt Lake County: up to two free within 30 days, at the same station",
           [("Salt Lake County study guide", "https://www.saltlakecounty.gov/globalassets/1-site-files/health/programs/air/tech_studyguide.pdf"), ("Salt Lake County rules", "https://saltlakecounty.gov/globalassets/1-site-files/health/regs/vehicleemissions.pdf")]),
    "VT": ("Yes, cars 16 model years old or newer", "yes", "Yes, if the light is on with the engine running. The July 2026 changes didn't remove this",
           "Repair and go back for the retest. The state pages give no number of days",
           [("Vermont DMV", "https://dmv.vermont.gov/node/1413"), ("Vermont Public, August 2026", "https://www.vermontpublic.org/local-news/2026-08-21/vermonts-new-car-inspection-rules-ease-up-on-brake-rust-tire-cracks-and-dashboard-lights")]),
    "VA": ("Yes, 1996 and newer, in Northern Virginia", "yes", "Yes, if an emissions code has turned the light on",
           "One free within 14 days, at the original station",
           [("Virginia rule 9VAC5-91-420", "https://law.lis.virginia.gov/admincode/title9/agency5/chapter91/section420"), ("Virginia DEQ", "https://www.deq.virginia.gov/air-energy/vehicle-emissions-air-check/why-did-my-vehicle-fail")]),
    "WV": ("No emissions test. West Virginia does a safety inspection", "unsure", "Not confirmed. The State Police pages we read don't mention the engine light",
           "Within five days at the same station, only the items that failed are checked again",
           [("West Virginia State Police", "https://www.wvsp.gov/departments/trafficsafety/Pages/generalinspectionrequirements.aspx")]),
    "WI": ("Yes, 1996 and newer, in seven southeastern counties", "yes", "Yes, if there's a code and the light is on",
           "Up to two within 30 days, at no extra charge",
           [("Wisconsin rule Trans 131", "https://www.epa.gov/system/files/documents/2025-04/wi-trans131.pdf"), ("Wisconsin Legislative Council", "https://docs.legis.wisconsin.gov/misc/lc/issue_briefs/2026/transportation/ib_vehicle_emissions_testing_el_2026_07_09")]),
}

CATALYST_READY = "The catalyst self-check must be finished"

# `extra` adds a line to a state's retest cell; `body` goes before the state table and `after` below it.
CODES = {
    "P0420": dict(
        name="Catalyst system efficiency below threshold (bank 1)",
        title="P0420 Code: Will Your Car Pass Inspection? By State",
        desc="Can you pass inspection with a P0420 code? Usually not while the check engine light is on. Rules and free retests by state, causes and repair costs.",
        cost="About $200 to $4,000, from an oxygen sensor to a new catalytic converter",
        body="""<h2 id="meaning">What P0420 means</h2>
<p>The full name is "catalyst system efficiency below threshold, bank 1". In plain words, your car's computer thinks the catalytic converter isn't cleaning the exhaust well enough.</p>
<p>It decides by comparing two oxygen sensors, one before the converter and one after it. In a healthy car they read very differently. When the second starts to copy the first, the computer stores P0420 and turns on the light. Bank 1 is the side of the engine with cylinder 1. The same fault on the other side is P0430.</p>
<p>The car often drives as usual, so many people first hear about it at the inspection.</p>
<h2>What usually causes it</h2>
<ul><li><b>A worn-out converter.</b> This is the most common cause.</li>
<li><b>An exhaust leak near the sensors.</b> A cracked manifold or a bad gasket can throw off the readings, even if the converter is fine.</li>
<li><b>A bad oxygen sensor or its wiring.</b> The computer is only as good as what the sensor tells it.</li>
<li><b>A misfire.</b> Fuel that doesn't burn in the engine overheats the converter and can melt it. If you also have P0300, fix that first or the new converter may fail too.</li>
<li><b>Oil or coolant getting into the exhaust.</b> Both coat the converter. An engine that burns oil can ruin the next one too.</li>
<li><b>The car's software.</b> On some models the maker's fix starts with an update, not a converter. Honda says so for the 2014 to 2016 CR-Z, and Ford for some 2022 and 2023 F-150 hybrids.</li></ul>
<h2>Before you buy a converter</h2>
<ol class="steps"><li><b>Ask for every stored code, not only P0420.</b> A misfire or sensor code changes the repair.</li>
<li><b>Have the exhaust checked for leaks.</b> It's quicker and cheaper than guessing.</li>
<li><b>Ask a dealer about service bulletins</b> for your exact model and year.</li>
<li><b>Check the warranty.</b> Federal law covers the catalytic converter for 8 years or 80,000 miles, even if you bought the car used.</li></ol>
<h2 id="cost">What the repair costs</h2>
<dl class="facts"><dt>Oxygen sensor</dt><dd>$200 to $500, parts and labor (<a href="https://www.consumeraffairs.com/automotive/oxygen-sensor-replacement-cost.html" rel="noopener">ConsumerAffairs</a>)</dd>
<dt>Exhaust manifold gasket</dt><dd>$417 to $596 on average (<a href="https://www.repairpal.com/estimator/exhaust-manifold-gasket-replacement-cost" rel="noopener">RepairPal, September 2026</a>)</dd>
<dt>Catalytic converter</dt><dd>$1,000 to $4,000, parts and labor (<a href="https://www.aaa.com/autorepair/articles/how-much-does-a-catalytic-converter-cost" rel="noopener">AAA</a>)</dd></dl>
<p>These are national ranges, not quotes. Your model and local labor rates decide the price.</p>
<p><b>Ordering a converter online?</b> California, Colorado, Maine and New York have their own rules for aftermarket converters and want ones approved to California's standard. In Maine that covers 2001 and newer cars certified for all 50 states. Ask the shop before you buy, because the cheapest one may not be legal there.</p>""",
        extra={**{k: CATALYST_READY for k in ("CT", "IL", "MD", "MA", "NJ", "OR", "VA", "WI")},
               "MO": "A new converter only counts toward a cost waiver if the failed report shows a code from P0420 to P0439",
               "CA": "If you qualify by income, the state can pay up to $1,450 toward repairs on a 1996 or newer car",
               "VT": "If the repair costs more than $200 and no warranty covers it, ask about a one-year extension"},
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
             ("Maryland rule 11.14.08.13, retests", "https://www.law.cornell.edu/regulations/maryland/COMAR-11-14-08-13"), ("California BAR: repair assistance", "https://www.bar.ca.gov/cap/repair"),
             ("Vermont DMV: time extension", "https://dmv.vermont.gov/enforcement-and-safety/vehicle-inspections/time-extension-waiver")]),
}
