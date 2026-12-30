"""What helps search engines and AI assistants quote the site: llms.txt, robots.txt, JSON-LD and the sourced short answers.

Everything is made from the same data as the pages. Functions take the build module (B).
FACTS holds the text of the answer boxes. `uses` ties each claim to the words in states.py it comes from:
if a rule changes there, the tests fail until the sentence is read again.
"""
import json

# Search and assistant crawlers, named one by one. "*" already allows them; this makes the permission explicit.
BOTS = ["Googlebot", "Google-Extended", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Perplexity-User",
        "ClaudeBot", "Claude-SearchBot", "Claude-User"]


def robots(B):
    agents = "\n".join(f"User-agent: {b}" for b in BOTS)
    return f"User-agent: *\nAllow: /\n\n# Search and AI assistants\n{agents}\nAllow: /\n\nSitemap: {B.SITE}/sitemap.xml\n"


# guide -> (text of 40 to 60 words, [(state, index of its source in states.py, words of the rule the sentence comes from)])
FACTS = {
    "emissions-test-cost": (
        "Connecticut charges $20. Massachusetts charges $35 a year and Rhode Island $55 every two years, with the safety inspection included. Georgia caps the test at $25. "
        "In 2027 the most a station can charge around Las Vegas is $84.50. California stations set their own price and add an $8.25 state certificate fee.",
        [("CT", 1, "$20 at any test center"), ("MA", 0, "$35 for most vehicles"), ("RI", 0, "$55 for cars and light trucks"), ("GA", 0, "Up to $25."),
         ("NV", 0, "2027 maximum in Clark County: $84.50"), ("CA", 0, "$8.25 state certificate fee")]),
    "what-to-bring": (
        "Texas, Hawaii and West Virginia ask for proof of insurance. New Jersey wants your license, registration and insurance card, and turns down photocopies. "
        "Colorado and Oregon need no paperwork for a regular test. Connecticut suggests cash, because some test centers don't take cards. For a retest, bring the first report and the repair receipts.",
        [("TX", 0, "Proof of insurance."), ("HI", 0, "Your insurance card"), ("WV", 0, "Proof of current insurance"), ("NJ", 4, "photocopies, faxes and emails aren't accepted"),
         ("CO", 1, "No paperwork, just the car"), ("OR", 4, "Just the test: no paperwork"), ("CT", 1, "some don't take cards or checks")]),
    "failed-emissions-test": (
        "Many states give one free retest, but the deadline changes: 15 days in Texas, 30 days in Georgia and Pennsylvania, and 60 days in Connecticut and Massachusetts. "
        "All but Connecticut say it must be at the same station. Federal law also covers the catalytic converter for 8 years or 80,000 miles.",
        [("TX", 0, "One free retest at the same station within 15 days"), ("GA", 0, "One free retest at the same station within 30 days"), ("PA", 1, "One free retest at the same station within 30 days"),
         ("CT", 0, "One free retest, within 60 days"), ("MA", 0, "One free retest at the same station within 60 days")]),
    "emissions-exemptions": (
        "Old cars: California exempts gas cars from 1975 and older, Texas those more than 24 years old and Georgia those 25 model years or older. "
        "New cars: Arizona skips the first five years and Colorado the first seven model years. Electric cars are exempt in all five states, though Texas still charges them a $7.50 fee.",
        [("CA", 1, "Gasoline model year 1975 and older"), ("TX", 0, "more than 24 years old"), ("GA", 0, "Vehicles 25 model years old or older"), ("AZ", 0, "Vehicles five years old or less"),
         ("CO", 0, "The first seven model years"), ("TX", 0, "The $7.50 state fee still applies"), ("CA", 1, "Electric vehicles"), ("GA", 0, "Battery electric"), ("AZ", 0, "Electric vehicles"), ("CO", 0, "All-electric vehicles")]),
    "moving-to-a-new-state": (
        "After you register, Rhode Island gives a used car 5 days, Massachusetts 7 and Vermont 15. West Virginia counts 10 days from titling. "
        "D.C. wants a passing inspection before it registers the car, and so does Georgia in its 13 testing counties. New York accepts an out-of-state sticker until it expires, or for one year.",
        [("RI", 0, "pass an inspection within 5 days"), ("MA", 0, "within 7 days of registering"), ("VT", 0, "within 15 days of registering"), ("WV", 0, "10 days from titling"),
         ("DC", 0, "must pass a D.C. inspection before you can register it"), ("GA", 0, "test in Georgia before you register"), ("NY", 0, "stays valid until it expires, or for one year")]),
    "electric-cars": (
        "Official pages in {ev} states and D.C. say electric cars skip the emissions test. New York, North Carolina, Pennsylvania, Rhode Island and Virginia still require their safety inspection. "
        "Texas charges its $7.50 state fee anyway, Ohio also exempts plug-in hybrids, and Indiana asks owners to apply for the exemption online.",
        [("NY", 0, "Safety inspection only."), ("NC", 0, "Safety inspection only."), ("PA", 0, "The safety inspection still applies"), ("RI", 0, "Safety only, every two years"), ("VA", 0, "The safety inspection still applies"),
         ("TX", 0, "The $7.50 state fee still applies"), ("OH", 0, "Exempt, including plug-in hybrids"), ("IN", 1, "quick online application")]),
    "diesel-cars": (
        "Texas, Georgia and Illinois exempt diesels from the emissions test. California tests diesels from model year 1998 on and Wisconsin from 2007 on, both up to 14,000 lbs. "
        "In Northern Virginia the rule covers 1997 and newer diesels under 8,501 lbs, and Nevada tests them up to 14,000 lbs around Las Vegas and Reno.",
        [("TX", 0, "Diesel vehicles"), ("GA", 0, "Diesel vehicles"), ("IL", 0, "Diesel vehicles"), ("CA", 1, "Model year 1998 and newer is tested, up to 14,000 lbs"),
         ("WI", 0, "Model year 2007 and newer is tested, up to 14,000 lbs"), ("VA", 0, "1997 and newer under 8,501 lbs is tested"), ("NV", 0, "Tested up to 14,000 lbs")]),
    "classic-cars": (
        "Some states use a fixed model year: 1975 and older for gas cars in California, 1966 and older in Arizona, 1967 and older in Nevada, and 1995 and older in Utah and Wisconsin. "
        "Others use age. Georgia exempts cars from 25 model years old, and Texas those more than 24 years old.",
        [("CA", 1, "Gasoline model year 1975 and older is exempt"), ("AZ", 0, "Model year 1966 and older is exempt"), ("NV", 0, "Model year 1967 and older is exempt"), ("UT", 0, "Model year 1995 and older is exempt"),
         ("WI", 0, "Model year 1995 and older is exempt"), ("GA", 0, "Exempt from 25 model years old"), ("TX", 0, "More than 24 years old: exempt")]),
    "how-often": (
        "New York, Massachusetts, Vermont and Maine inspect every year across the whole state. Texas, Georgia and Nevada test every year, but only in some counties. "
        "Connecticut, New Jersey and Delaware go every two years. In Illinois, Missouri and Ohio, even model years are due in even years and odd ones in odd years.",
        [("NY", 0, "Every 12 months"), ("MA", 0, "Every year"), ("VT", 0, "Every year"), ("ME", 0, "Every year"), ("TX", 0, "Every year"), ("GA", 0, "Every year"), ("NV", 0, "Every year"),
         ("CT", 0, "Every two years"), ("NJ", 0, "Every two years"), ("DE", 0, "Every two years"), ("IL", 0, "even model years in even years"), ("MO", 0, "even model years in even years"), ("OH", 0, "even model years in even years")]),
}


def ev_exempt(B):
    """States, without D.C., whose official page says electric cars skip the emissions test."""
    return [s["code"] for s in B.ACTIVE if s["code"] != "DC" and s["ev"].startswith(("Exempt", "Safety", "No emissions test"))]


def box(B, head, text, src):
    return (f'<div class="answer"><div><b class="v">{B.e(head)}</b><p>{text}</p><p class="src">{src}</p></div></div>')


def guide_facts(B, slug):
    """(text, links to the pages it comes from, date) of a guide's answer box."""
    if slug == "check-engine-light":  # comes from codes.py, like the code pages
        sure = [k for k, r in B.RULES.items() if r[1] == "yes" and k != "DC"]
        text = (f"On cars that get the plug-in (OBD) test, mostly 1996 and newer, a lit check engine light fails you in {len(sure)} states and D.C. We couldn't confirm it in Ohio and Rhode Island. "
                "Hawaii and West Virginia don't test emissions. After clearing codes, Ohio EPA says two or three days of normal driving usually complete the self-checks.")
        return text, f'<a href="{"" if B.renewed(B.code_url("P0420")) else "/check-engine-light/p0420/"}#states">The rule and its official source, state by state</a>, and {B.link(B.OHR[1], B.OHR[0])}', B.RULES_DATE
    text, uses = FACTS[slug]
    seen = {}
    for st, i, _ in uses:
        seen.setdefault(st, B.BY[st]["src"][i])
    links = ", ".join(f'<a href="{B.e(u)}" rel="noopener" title="{B.e(t)}">{B.e(B.BY[st]["name"])}</a>' for st, (t, u) in seen.items())
    if slug == "failed-emissions-test":
        links += f', {B.link(B.EPA_W[1], "EPA")}'
    return text.replace("{ev}", str(len(ev_exempt(B)))), links, min(B.BY[st]["checked"] for st in seen)


def guide_box(B, slug, short):
    text, links, read = guide_facts(B, slug)
    return box(B, short, B.e(text), f"Sources: {links} · last verified {B.day(read)}")


def program_facts(B):
    k = [s["kind"] for s in B.ACTIVE if s["code"] != "DC"]
    return (f"{B.NSTATES} states and D.C. require an emissions test, a safety inspection or both, often only in some counties. {k.count('emissions')} states and D.C. only test emissions, "
            f"{k.count('both')} do both, and Hawaii and West Virginia only check safety.")


def home_box(B):
    total = sum(map(len, B.stations.values()))
    text = f"{program_facts(B)} Inspection Lane lists {B.n(total)} stations from official lists in {len(B.stations) - 1} states and D.C."
    return box(B, "Which states require a car inspection?", text, f'Sources: <a href="/methodology/">official rules and station lists, state by state</a> · last verified {B.CHECKED_H}')


def states_box(B):
    text = f"{program_facts(B)} The other {len(B.NONE) + 2} have no program for regular passenger cars. Idaho ended its emissions test on July 1, 2023."
    return box(B, f"Most states have a program, but {len(B.NONE) + 2} don't", text,
               f'Sources: official pages linked on each state page, and {B.link(B.NONE_SRC[1], B.NONE_SRC[0])} for states without a program · last verified {B.CHECKED_H}')


# ---------------------------------------------------------------- JSON-LD

C = "https://schema.org"


def script(data):
    return '<script type="application/ld+json">' + json.dumps(data).replace("</", "<\\/") + "</script>"


def org(B):
    return {"@type": "Organization", "@id": B.SITE + "/#organization", "name": B.NAME, "url": B.SITE + "/"}


def app(B):
    u = B.SITE + "/do-i-need-an-emissions-test/"
    return {"@type": "WebApplication", "@id": u + "#app", "name": "Emissions test ZIP code checker", "url": u,
            "description": "Type a U.S. ZIP code to see if the county requires an emissions test or car inspection, what it costs and which stations are closest.",
            "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "areaServed": "United States", "publisher": org(B)}


def home_ld(B):
    who = {**org(B), "logo": B.SITE + "/icon-180.png", "email": B.EMAIL, "publishingPrinciples": B.SITE + "/methodology/"}
    site = {"@type": "WebSite", "@id": B.SITE + "/#website", "name": B.NAME, "url": B.SITE + "/", "inLanguage": "en-US", "publisher": {"@id": who["@id"]}}
    return script({"@context": C, "@graph": [who, site, app(B)]})


def checker_ld(B):
    return script({"@context": C, **app(B)})


def faq_ld(question, text):
    return script({"@context": C, "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": text}}]})


def guide_ld(B, slug, question, short):
    return faq_ld(question, f"{short} {guide_facts(B, slug)[0]}")


def terms(B):
    """Our own terms, in the form Google asks for when the license isn't a standard one."""
    return {"@type": "CreativeWork", "name": "Inspection Lane data terms", "url": B.SITE + "/data-terms/"}


def lists_ld(B):
    u = B.SITE + "/methodology/"
    total = sum(map(len, B.stations.values()))
    return script({"@context": C, "@type": "Dataset", "@id": u + "#stations", "name": "Car inspection and emissions stations in the United States", "url": u,
                   "description": f"{B.n(total)} inspection and emissions testing stations in {len(B.stations) - 1} states and D.C., compiled by Inspection Lane from the lists that state and local agencies "
                                  "publish: name, address, city, county and, where the agency gives it, phone and type of test.",
                   "creator": org(B), "license": terms(B), "isAccessibleForFree": True, "spatialCoverage": "United States", "dateModified": max(B.READ.values()),
                   "isBasedOn": [v[1] for v in B.LISTS.values()]})


def study_ld(B):
    s = B.study
    u = B.SITE + s.URL
    return script({"@context": C, "@type": "Dataset", "@id": u + "#dataset", "name": "Car inspection stations per household vehicle, by state and county (2026)", "url": u, "description": s.DESC,
                   "datePublished": s.DATE.isoformat(), "creator": org(B), "license": terms(B), "isAccessibleForFree": True, "spatialCoverage": "United States",
                   "variableMeasured": ["Inspection stations", "Household vehicles per station", "Stations per 10,000 household vehicles", "Median miles to the nearest station"],
                   "distribution": [{"@type": "DataDownload", "name": n, "encodingFormat": "text/csv", "contentUrl": u + f} for n, f in (("By state", "states.csv"), ("By county", "counties.csv"))]})


# ---------------------------------------------------------------- llms.txt

def llms(B):
    """https://llmstxt.org: a short Markdown map of the site with the key facts."""
    S = B.SITE

    def li(name, path, text):
        return f"- [{name}]({S}{path}): {text}"

    def state(s):
        cost = f" Cost: {s['cost_short']}." if s["cost_short"] else ""
        return li(s["name"], B.state_url(s["code"]), f"{s['ans']}.{cost} Checked {B.day(s['checked'])}.")

    total = sum(map(len, B.stations.values()))
    active = sorted(B.ACTIVE, key=lambda s: s["name"])
    guides = "\n".join(li(g[2], f"/{g[0]}/", g[5]) for g in B.GUIDES)
    codes = "\n".join(li(c, B.code_url(c), "what it means, repair cost and the rule in each state.") for c in B.CODES)
    return f"""# Inspection Lane

> Independent guide to emissions tests and car inspections in the United States: the rules in all 50 states and D.C., a ZIP code checker and {B.n(total)} stations from official lists in {len(B.stations) - 1} states and D.C.

{program_facts(B)}

Rules come from state agencies, statutes and regulations, linked on each state page with the date they were read. News reports are used, and named, only where a change is too new for the official page. If an official page doesn't state a detail, the site says nothing about it. Inspection Lane is not a government site.

A test often depends on the county, so check the ZIP code where the car is registered. Station lists are read again most weeks, and each page shows the date of its list.

## Tools

{li("Do I need an emissions test?", "/do-i-need-an-emissions-test/", "ZIP code checker: rule, cost and closest stations. Matching uses the Census Bureau's 2020 ZIP code areas.")}
{li("Rules by state", "/states/", "every state on one page.")}

## Reference

{li("Sources and method", "/methodology/", "the official list used for each state, its number of stations and the date it was read.")}
{li("Station study", B.study.URL, "stations per household vehicle in 22 states and D.C., with CSV downloads.")}
{li("Using our data", "/data-terms/", "figures can be quoted with credit and a link; ask before republishing the lists or tables.")}

## States with a program

{chr(10).join(state(s) for s in active)}

## Recently ended

{chr(10).join(state(s) for s in sorted(B.STATES, key=lambda s: s["name"]) if s["kind"] == "ended")}

## Guides

{guides}

## Optional: check engine codes

{codes}
"""
