"""National guides. Numbers come from states.py or from the page cited next to them."""
EPA_W = ("EPA: emissions warranty facts (420-F-09-048)", "https://19january2021snapshot.epa.gov/sites/static/files/2013-08/documents/420f09048.pdf")
EPA_Q = ("EPA: emissions warranty questions and answers (420-F-15-035)", "https://www.autosafety.org/wp-content/uploads/2018/12/EPA-Emissions-Warranty-Questions-and-Answers.pdf")
BAR = ("California BAR: on-board diagnostic test reference", "https://www.bar.ca.gov/industry/PDTC")
OHR = ("Ohio EPA: readiness fact sheet", "https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/27/echeck/docs/Readiness-fact-sheet.pdf")
GAF = ("Georgia's Clean Air Force: before you test", "https://cleanairforce.com/motorists/before-you-test")

WARRANTY = """<h2>Your car's warranty may pay for it</h2>
<p>Federal law puts an emissions warranty on every car and light truck, and it follows the car if you bought it used.</p>
<ul><li><b>8 years or 80,000 miles</b> for the catalytic converter, the engine's emissions computer (ECU) and the onboard diagnostic device (OBD).</li>
<li><b>2 years or 24,000 miles</b> for other emissions repairs the car needs to pass a required test.</li></ul>
<p>Take the car and the failed test report to a dealer or shop authorized by the manufacturer. The manufacturer has 30 days to fix it or refuse in writing. Tampering or skipped maintenance can void the coverage.</p>"""

# slug, menu title, h1, meta title, meta description, short answer, body before the table, (column label, state field), body after, sources
GUIDES = [
    ("emissions-test-cost", "What it costs", "How much is an emissions test in each state?", "Emissions Test Cost by State ({YEAR})",
     "What a car inspection or emissions test costs in every state that has one, from free in Delaware, Illinois, Ohio and Wisconsin to $84.50 in Las Vegas, with official sources.",
     "Free in Delaware, Illinois, Ohio and Wisconsin, about $20 to $37 in many states, and up to $84.50 in Las Vegas.",
     "<p>Some states set one price. Others set a maximum and let stations charge less. A few let each shop decide, so calling two or three pays off.</p>", ("Cost", "cost"),
     "<h2>Two ways to pay less</h2><ul><li><b>Go back to the same station.</b> Many states give a free retest only where you first tested.</li><li><b>Don't be late.</b> D.C. adds $20 right away and again every 30 days, Connecticut adds $20, and Delaware adds $20 to a late renewal.</li></ul>", []),
    ("what-to-bring", "What to bring", "What do you need to bring to a car inspection?", "What to Bring to an Emissions Test or Car Inspection",
     "Registration, insurance card, renewal notice or nothing at all: what each state asks you to bring to an emissions test or car inspection, from official pages.",
     "Take your registration, your insurance card and a way to pay. Colorado and Virginia ask for no paperwork, and New Jersey wants the originals.",
     """<ul><li><b>Registration and insurance card.</b> Keep both in the car. Texas, Pennsylvania, New Jersey, Hawaii, Vermont and West Virginia ask for proof of insurance.</li>
<li><b>Your renewal notice.</b> It says if a test is due. Wisconsin accepts it as the only paper, and in California it helps the station.</li>
<li><b>A way to pay.</b> Some shops only take cash, so ask when you call.</li>
<li><b>For a retest, the first report</b> and your repair receipts.</li></ul><h2>What each state asks for</h2>""", ("What to bring", "bring"), "", []),
    ("failed-emissions-test", "If you fail", "You failed the emissions test. Now what?", "Failed Emissions Test: Free Retests and Waivers by State",
     "What to do after a failed emissions or smog test: free retest deadlines, repair waivers and state help, plus the federal warranty that can cover the repair.",
     "Keep the report, check your warranty, repair, and go back to the same station before the free retest runs out.",
     """<ol class="steps"><li><b>Read the report.</b> It lists what failed and, on newer cars, the trouble codes the computer stored.</li>
<li><b>Check the warranty before you pay.</b> The catalytic converter is covered for 8 years or 80,000 miles.</li>
<li><b>Repair, then drive a few days.</b> Clearing codes resets the car's self-checks, and a car with unfinished checks can be turned away.</li>
<li><b>Keep every receipt.</b> Waivers count documented repairs only, and some states only count repairs by a recognized technician.</li></ol>""" + WARRANTY + "<h2>Retests, waivers and help by state</h2>", ("After a failed test", "fail"), "", [EPA_W, EPA_Q, OHR]),
    ("check-engine-light", "Check engine light", "Will my car pass with the check engine light on?", "Check Engine Light On: Will You Pass Emissions?",
     "On 1996 and newer cars, a check engine light that stays on is a failed plug-in (OBD) test. What to check first and how long to drive after clearing codes.",
     "No, not on a car that gets the plug-in (OBD) test. Fix the cause first, then drive a few days before you test.",
     """<h2>Why the light fails you</h2><p>Most 1996 and newer cars are tested by plugging into the car's computer. In California's standard, the car fails if the light stays on with the engine running. It also fails if the light doesn't come on at all with the key on, so removing the bulb doesn't help.</p>
<h2>Start with the gas cap</h2><p>A loose cap can turn the light on. Tighten it until it clicks, then drive until the light goes off by itself.</p>
<h2>Don't clear the code the night before</h2><p>Clearing codes or unplugging the battery also erases the car's self-checks, called readiness monitors. The station's computer sees them as not ready and can turn you away.</p>
<ul><li>Ohio EPA says two or three days of normal driving, with both highway and city miles, usually completes them. Older cars may need longer.</li>
<li>In California, gas cars from 2000 on may have only the evaporative system monitor unfinished. Gas cars from 1996 to 1999 may have any one.</li>
<li>California also fails 2010 and newer cars that hold a permanent trouble code, unless they've done at least 15 warm-up cycles and 200 miles since the codes were cleared.</li></ul>
<p>A scan tool shows whether the monitors are complete. Ask the shop to check before you pay for the test.</p>""" + WARRANTY, None, "", [BAR, OHR, GAF, EPA_W]),
    ("emissions-exemptions", "Who is exempt", "Which cars don't need an emissions test?", "Emissions Test Exemptions by State ({YEAR})",
     "Which cars skip the emissions test in each state: new cars, old cars, electric, diesel, motorcycles and low-mileage drivers, from official state rules.",
     "In most states: electric cars, motorcycles, cars only a few years old and cars past about 25 years.",
     "<p>Exemptions change a lot by state. One that surprises people: some places also exempt drivers who barely use the car, like Georgia drivers 65 and over, Pennsylvania cars driven under 5,000 miles in the last year and some low-mileage cars around St. Louis.</p>", ("Exempt", "exempt"), "", []),
    ("moving-to-a-new-state", "Just moved", "Moving with a car: how soon do you need an inspection?", "New Resident Car Inspection Deadlines by State",
     "How soon new residents must inspect or smog a car after moving, state by state, and where an out-of-state sticker still counts.",
     "It ranges from before you can register at all to a full year if your old sticker is still valid.",
     "<p>Many states want the test before they give you plates. Some clocks are short once you register: 5 days for a used car in Rhode Island, 7 days in Massachusetts.</p>", ("New residents and newly bought cars", "new"),
     "<h2>Good news on old stickers</h2><p>New York accepts an out-of-state inspection until it expires, or for one year after you register. West Virginia honors stickers from nine states. Georgia and Rhode Island don't accept them.</p>", []),
    ("electric-cars", "Electric cars", "Do electric cars need an emissions test?", "Do Electric Cars Need an Emissions Test? By State",
     "Electric cars skip emissions tests almost everywhere, but some states still want a safety inspection, a one-time check or a fee. See yours.",
     "No emissions test in any state we checked, but several still want a yearly safety inspection.",
     "<p>Texas still charges its $7.50 state fee, Ohio verifies the car once, and Indiana asks for a short online application. Plug-in hybrids usually test like gas cars; St. Louis is an exception.</p>", ("Electric cars", "ev"), "", []),
    ("diesel-cars", "Diesel", "Do diesel cars and trucks need an emissions test?", "Diesel Emissions Test Rules by State ({YEAR})",
     "Where diesel cars and pickups need an emissions test, which model years are covered and where they are exempt, state by state.",
     "It depends on the state: Texas and Georgia exempt them, California tests 1998 and newer.",
     "<p>Model year and weight decide it in most places. Check the gross vehicle weight rating (GVWR) on the sticker inside the driver's door.</p>", ("Diesel", "diesel"), "", []),
    ("classic-cars", "Classic cars", "Do classic cars need an emissions test?", "Classic Car Emissions Exemptions by State ({YEAR})",
     "How old a car must be to skip the emissions or smog test in each state, from 1975 and older in California to about 25 years in most places.",
     "Usually not, once they are about 25 years old. California is stricter: 1976 and newer gas cars still test.",
     "<p>Some states use a fixed model year, others a rolling age. Historic or collector plates often matter too.</p>", ("Older cars", "classic"), "", []),
    ("how-often", "How often", "How often do you need a car inspection?", "How Often Is an Emissions Test Due? By State",
     "Every year or every two years: how often each state wants an emissions test or inspection, and how early you can go.",
     "Every year in some states, every two in others. In many two-year states, even model years go in even years.",
     "", ("How often", "freq"), "", []),
]
