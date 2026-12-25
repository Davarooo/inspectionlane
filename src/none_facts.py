"""What each state without a program (or whose program ended) does ask for: deadlines for new residents, VIN checks and tests it used to have.

Each row is (label, text, source name, source link). Every text was read on the linked official page on the date in READ_ON.
Leave a row out when no official page says it. Where two official pages disagree, the text says so.
"""
READ_ON = "2026-12-25"

FACTS = {
    "AL": [
        ("New residents", "You have 30 days from the day the car enters Alabama to register it, if its out-of-state registration is still valid.", "Alabama Department of Revenue", "https://www.revenue.alabama.gov/faqs/i-just-moved-to-alabama-how-long-do-i-have-before-i-must-register-my-vehicle"),
        ("One-time check", "A car getting its first Alabama title has its VIN, make, year, model and color checked in person. Renewals skip it, and so do cars registered in Alabama this year or in the last two.", "Alabama Administrative Code 810-5-1-.247", "https://admincode.alaleg.gov/api/rule/810-5-1-.247"),
    ],
    "AK": [
        ("New residents", "If you plan to stay, apply for registration within 10 days of arriving or of taking a job. Visitors can drive on a valid out-of-state registration for 60 days.", "Alaska DMV", "https://dmv.alaska.gov/general-information/visiting-or-new-to-alaska/"),
        ("Bringing a title from another state", "Bring the current title and a signed Form V1. The title costs $15, and recording a loan another $15. Plates are extra.", "Alaska DMV", "https://dmv.alaska.gov/vehicle-services/transfer-my-vehicle-from-another-state/"),
        ("Tests that ended", "Fairbanks stopped its emissions program on January 1, 2010, and Anchorage on March 1, 2012. Older posts about an “I/M certificate” are out of date.", "Alaska Department of Environmental Conservation", "https://dec.alaska.gov/air/anpms/vehicle-emissions"),
    ],
    "AR": [
        ("New residents", "The state portal gives new residents 30 days to get an Arkansas license and register the car.", "Arkansas.gov", "https://portal.arkansas.gov/helpful-link/obtain-a-new-drivers-license-and-register-your-vehicle/"),
        ("Just bought it", "You have 60 days to register. The motor vehicle office page uses the same 60 days for people new to the state, so go by the shorter one to be safe.", "Arkansas Department of Finance and Administration", "https://dfa.arkansas.gov/mydmv-service/register-your-new-vehicle"),
        ("What they check instead", "Proof that the car was assessed, that you owe no personal property tax, and that it is insured.", "Arkansas Department of Finance and Administration", "https://www.dfa.arkansas.gov/office/motor-vehicle/faqs-for-dsmv/"),
    ],
    "FL": [
        ("New residents", "Title and register the car within 10 days of settling, starting a job or enrolling children in public school. You need Florida insurance first.", "Florida Highway Safety and Motor Vehicles", "https://www.flhsmv.gov/new-resident/"),
        ("One-time check", "Someone has to look at the VIN of a used car that isn't titled in Florida yet: a police officer, a licensed Florida dealer, a notary, or a tax collector's employee. It goes on form HSMV 82042.", "Form HSMV 82042", "https://www.flhsmv.gov/pdf/forms/82042.pdf"),
        ("First Florida plate", "Expect a $225 initial registration fee if you have no Florida plate to transfer.", "Florida Highway Safety and Motor Vehicles", "https://www.flhsmv.gov/motor-vehicles-tags-titles/license-plates-registration/motor-vehicle-registrations/"),
        ("The test it used to have", "Until 2000, cars in Broward, Dade, Duval, Hillsborough, Palm Beach and Pinellas counties needed an emissions inspection. The legislature repealed the program that year.", "Florida Senate, SB 1092 of 2000", "https://flsenate.gov/Session/Bill/2000/1092/Analyses/20001092SGO_SB1092.go.pdf"),
    ],
    "ID": [
        ("New residents", "Title and register the car within 30 days of moving, even if the old registration is still valid.", "Idaho Transportation Department", "https://itd.idaho.gov/guide/new-to-idaho/"),
        ("One-time check", "A car from another state, or one never titled in Idaho, has its VIN inspected. A DMV employee can do it during your visit, so bring the car. A police officer or an Idaho dealer can do it too.", "Idaho Transportation Department", "https://itd.idaho.gov/dmv/vehicle-titles/"),
        ("What it costs", "The title is $14 plus what your county adds: $21 in total in Ada County, for example. Filing more than 30 days after a private sale adds $20.", "Idaho Transportation Department", "https://itd.idaho.gov/dmv/vehicle-titles/"),
    ],
    "IA": [
        ("New residents", "Title and register the car at your county treasurer's office within 30 days of becoming a resident.", "Iowa DOT", "https://iowadot.gov/registration-plates/vehicle-registration"),
        ("Rebuilt cars", "A repaired salvage car needs a salvage theft examination before it gets a rebuilt title and plates. A certified peace officer does it in about 45 minutes. It costs $53, paid online first.", "Iowa DOT", "https://iowadot.gov/registration-plates/other-vehicle-services/salvage-vehicles"),
    ],
    "KS": [
        ("One-time check", "Any car with an out-of-state title needs a VIN inspection (form MVE-1) before Kansas will title it, whatever its age. So does a rebuilt salvage car.", "Kansas Department of Revenue", "https://ksrevenue.gov/dovtitlefaq.html"),
        ("What the check costs", "$20. Take the car, the signed title, your purchase papers and an ID.", "Kansas Highway Patrol", "https://kansashighwaypatrol.gov/pag5"),
        ("Just bought it", "Apply within 60 days of the purchase date to avoid a penalty.", "Kansas Department of Revenue", "https://ksrevenue.gov/dovtitlefaq.html"),
    ],
    "KY": [
        ("New residents", "Apply for registration in your county within 15 days of bringing the car to Kentucky. The title has to be changed within 10 days of settling.", "Kentucky Transportation Cabinet", "https://drive.ky.gov/Drivers/Pages/New-To-Kentucky.aspx"),
        ("One-time check", "The sheriff's office inspects a car brought in from another state before it can be titled. It costs $15, plus $20 if the inspector has to travel to the car. One inspection is good in every Kentucky county.", "KRS 186A.115", "https://apps.legislature.ky.gov/law/statutes/statute.aspx?id=56308"),
        ("Who skips it", "New cars sold by a licensed Kentucky dealer.", "KRS 186A.115", "https://apps.legislature.ky.gov/law/statutes/statute.aspx?id=56308"),
        ("The test Louisville used to have", "Jefferson County's emissions test ended on November 1, 2003.", "EPA, Federal Register", "https://www.govinfo.gov/content/pkg/FR-2005-05-18/html/05-9905.htm"),
        ("The test Northern Kentucky used to have", "In Boone, Campbell and Kenton counties, the EPA approved ending it in 2005.", "EPA, Federal Register", "https://www.govinfo.gov/content/pkg/FR-2005-10-04/pdf/05-19875.pdf"),
    ],
    "MI": [
        ("New residents", "Once you live in Michigan you must buy a Michigan plate. The state's page gives no number of days. You need an office visit, with everyone named on the title.", "Michigan Department of State", "https://www.michigan.gov/sos/license-id/new-michigan-residents"),
        ("What to bring", "The original title (no photocopies), Michigan no-fault insurance, your ID and, if you have it, the last registration.", "Michigan Department of State", "https://www.michigan.gov/sos/license-id/new-michigan-residents"),
        ("Metro Detroit", "The governor ordered the old emissions test to end with 1995. A 1996 law lets the state bring one back in Wayne, Oakland and Macomb counties only as a backup plan if ozone limits are broken.", "Michigan Senate, Public Act 166 of 1996", "https://legislature.mi.gov/documents/1995-1996/billanalysis/Senate/htm/1995-SFA-0747-E.htm"),
    ],
    "MN": [
        ("New residents", "You have 60 days to register a passenger car. If the old registration has expired, register right away.", "Minnesota Driver and Vehicle Services", "https://dps.mn.gov/divisions/dvs/vehicle/vehicle-title-and-registration-those-new-mn"),
        ("What to bring", "The current title, the odometer reading, your ID, and the insurer's name, policy number and expiration date.", "Minnesota Driver and Vehicle Services", "https://dps.mn.gov/divisions/dvs/vehicle/vehicle-title-and-registration-those-new-mn"),
        ("The test it used to have", "Twin Cities drivers had an emissions test until a 1999 law ended it, by March 1, 2000 at the latest.", "Minnesota House Research", "https://www.house.mn.gov/hrd/as/81/as178.pdf"),
    ],
    "MS": [
        ("New residents", "You have 30 days to register the car, as long as the old registration or plate is still valid. Being late brings the usual penalties plus $250.", "Mississippi Department of Revenue", "https://www.dor.ms.gov/motor-vehicle/motor-vehicle-frequently-asked-questions"),
        ("Just bought it", "You have 30 business days from the purchase date.", "Mississippi Department of Revenue", "https://www.dor.ms.gov/motor-vehicle/motor-vehicle-frequently-asked-questions"),
        ("The sticker it used to have", "The yearly safety inspection was repealed on July 1, 2015. What stayed is the window tint rule: tinted windows need a label showing they let at least 28% of the light through.", "Mississippi House Bill 982", "https://www.driverservicebureau.dps.ms.gov/sites/default/files/2017-01/HB982.pdf"),
    ],
    "MT": [
        ("New residents", "Apply for a Montana title and register the car within 60 days of becoming a resident.", "Montana Motor Vehicle Division", "https://mvdmt.gov/vehicle-registration"),
        ("Older cars", "A light vehicle 11 or more years old can be registered permanently, so there is nothing to renew while you own it.", "Montana Motor Vehicle Division", "https://mvdmt.gov/faq/"),
        ("One-time check", "A police officer checks the VIN of cars that come from outside the United States, need a bonded title or need a new VIN. A county can ask for it in other cases. Salvage cars pay $18.50.", "Montana form MV20", "https://mvdmt.gov/wp-content/uploads/2023/10/MV20-1.pdf"),
    ],
    "NE": [
        ("New residents", "You have 30 days after arriving to get a Nebraska title and registration.", "Nebraska DMV", "https://dmv.nebraska.gov/dvr/new-nebraska"),
        ("One-time check", "The sheriff inspects a car that comes from another state. That is the first step, at most county motor vehicle offices, and it costs $10. In Douglas County only one office does it: 411 North 84th Street, Omaha.", "Nebraska DMV", "https://dmv.nebraska.gov/dvr/new-nebraska"),
        ("Don't wait too long", "The inspection is good for 90 days. A car that already has a Nebraska title doesn't need one.", "Nebraska DMV", "https://dmv.nebraska.gov/node/471"),
    ],
    "NH": [
        ("New residents", "You have 60 days to register the car, at the town or city clerk's office where you live. Bring the title and proof that you live there.", "New Hampshire DMV", "https://dmv.nh.gov/vehicles-boats-or-titles/vehicle-registrations/new-resident-new-hampshire"),
        ("One-time check", "Some cars need their VIN verified on form TDMV 19A: antiques, cars from another country, and cars from states that only title the last 10 model years. An inspection station, a dealer or a police officer can do it.", "New Hampshire DMV", "https://www.dmv.nh.gov/vehicles-boats-or-titles/vehicle-identification-number-vin-verification"),
    ],
    "ND": [
        ("New residents", "Register when you take a job or when you have lived there for 90 days, whichever comes first. Full-time students and military members can keep their home-state plates.", "North Dakota Highway Patrol", "https://www.nd.gov/ndhp/node/134"),
        ("What it costs", "The title is $5, plus a $1.50 disposal fee and the license fee for your vehicle. A car bought in another state to use in North Dakota also owes 5% excise tax.", "North Dakota DOT, registration manual", "https://www.dot.nd.gov/sites/www/files/documents/Motor%20Vehicle%20Services/registration-manual.pdf"),
        ("Salvage cars", "A car with a salvage title has to be inspected before it can be registered.", "North Dakota DOT, registration manual", "https://www.dot.nd.gov/sites/www/files/documents/Motor%20Vehicle%20Services/registration-manual.pdf"),
    ],
    "OK": [
        ("One-time check", "A car that was registered in another state is looked at in person before it gets an Oklahoma title. They note the VIN and the odometer and compare them with your papers.", "Oklahoma Administrative Code 260:135-7-183", "https://law.cornell.edu/regulations/oklahoma/OAC-260-135-7-183"),
        ("Where, and what to bring", "Go to Service Oklahoma or a licensed operator with the car, the out-of-state title, Form 701-6, your license and proof of Oklahoma insurance.", "Service Oklahoma", "https://oklahoma.gov/service/all-services/auto-vehicle/title-transfers.html"),
        ("The sticker it used to have", "Oklahoma dropped its $5 yearly inspection with House Bill 1081 in 2001. One dollar of it moved to the tag renewal.", "Oklahoma Senate", "https://oksenate.gov/press-releases/mandatory-vehicle-inspections-abolished-repeal-will-save-oklahomans-12-million"),
    ],
    "SC": [
        ("New residents", "You have 45 days to register a car that was properly registered in another state. If that registration has expired, it is due right away.", "South Carolina Code 56-3-212", "https://www.scstatehouse.gov/code/t56c003"),
        ("Pay the county first", "Property tax on the car goes to your county before the DMV will register it.", "South Carolina DMV", "https://dmv.sc.gov/vehicle-owners/moving-to-sc"),
        ("What it costs", "About $305 at the DMV: a $250 infrastructure fee, $15 for the title and $40 for a two-year plate.", "South Carolina DMV", "https://dmv.sc.gov/vehicle-owners/moving-to-sc"),
    ],
    "SD": [
        ("New residents", "You have 90 days from your arrival to title and license the car.", "South Dakota Department of Revenue", "https://dor.sd.gov/individuals/individual-faqs/"),
        ("Just bought it", "You have 45 days. After that a late fee grows by $1 a week, up to $50.", "South Dakota Department of Revenue", "https://dor.sd.gov/individuals/motor-vehicle/all-vehicles-title-fees-registration/"),
        ("What it costs", "4% excise tax on the purchase price and $10 for the title, plus the plate, which depends on weight and age.", "South Dakota Department of Revenue", "https://dor.sd.gov/individuals/motor-vehicle/all-vehicles-title-fees-registration/"),
        ("Rebuilt cars", "Rebuilt vehicles do get an inspection. Ask the Motor Vehicle Division before you buy one.", "South Dakota Department of Revenue", "https://dor.sd.gov/individuals/motor-vehicle/all-vehicles-title-fees-registration/"),
    ],
    "TN": [
        ("Nashville", "Davidson County's emissions test ended on February 5, 2022. You don't need one to register or renew.", "Metro Public Health Department", "https://nashville.gov/departments/health/environmental-health/vehicle-inspection"),
        ("Chattanooga and the Nashville suburbs", "The EPA approved dropping the test in Hamilton, Rutherford, Sumner, Williamson and Wilson counties too, effective September 16, 2021. Old pages and signs may still mention it.", "EPA, Federal Register", "https://www.govinfo.gov/content/pkg/FR-2021-08-17/pdf/2021-17214.pdf"),
        ("New residents", "Go to your county clerk with your ID, proof that you live there, the latest out-of-state registration, and the title or your lender's name and address.", "Tennessee Department of Revenue", "https://www.tn.gov/revenue/title-and-registration/vehicle-titling/titling-a-vehicle-new.html"),
    ],
    "WA": [
        ("The test it used to have", "Washington's emission checks ended on January 1, 2020, after 38 years. Removing or disabling emissions parts is still illegal.", "Washington Department of Ecology", "https://ecology.wa.gov/air-climate/air-quality/vehicle-emissions/emissions-check-ends"),
        ("New residents", "You have 30 days after moving to get a Washington license and register the car. The license comes first.", "Washington Department of Licensing", "https://dol.wa.gov/node/472"),
        ("Rebuilt or homemade cars", "The State Patrol inspects the VIN of rebuilt total losses, homemade cars and cars without a proper VIN. It is by appointment only, and a licensing office gives you the request form first.", "Washington State Patrol", "https://wsp.wa.gov/vin-inspections"),
    ],
    "WY": [
        ("One-time check", "A car from another state needs its VIN inspected by local police or the sheriff before you can register it. It costs $10.", "Uinta County, New to Wyoming", "https://uintacountywy.gov/888/New-to-Wyoming"),
        ("New residents", "If you have a job there, Teton County says to register within 30 days of arriving. Take the VIN form, the title, your current registration and proof of insurance to the county clerk.", "Teton County Clerk", "https://tetoncountywy.gov/317/Transferring-Your-Out-of-State-Vehicle-t"),
        ("Bought from a person", "In Laramie County, a car bought from a private seller or an out-of-state dealer needs the VIN check too. A Wyoming dealer can do its own.", "Laramie County Clerk", "https://laramiecountywy.gov/County-Government/Elected-Officials/County-Clerk/Motor-Vehicle-Titles/Frequently-asked-questions-about-titling"),
    ],
}
