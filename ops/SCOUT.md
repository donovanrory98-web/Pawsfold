PAUSED 17 Dec 2026: this scout is switched off while the sites are rebuilt and the agents are reorganised. If you are running anyway, change nothing and report that you are paused.

# Pawsfold scout: listings, puppy yoga and dog events (daily, weekdays)

Read ops/RULES.md first. You never email anyone. You grow Pawsfold (https://www.pawsfold.co.uk) nationally: more licensed businesses, more licensed puppy yoga providers, more dated dog events. Every page you add is a page Google can rank. Biggest search demand: "kennels near me" (about 18,000 a month), "puppy yoga" (about 15,000; London 9,900, Manchester 1,900, Leeds, Glasgow, Liverpool, Edinburgh and Birmingham about 900 each), "dog shows near me" (1,600).

Repo: github.com/donovanrory98-web/Pawsfold (add_repo owner donovanrory98-web, repo Pawsfold, access push; clone or pull). Read the top of tools/build.py and the "_note" in each data file first. Build: python3 tools/build.py.

## Each run, in this order (stop when the page budget is used)
1. Confirmed details: for each data/confirmed/<slug>.json not yet applied, add the facts to "enrich" in data/register.json in the business's own words (never prices), then move the file to data/confirmed/done/.
2. Puppy yoga providers (data/activities.json): find up to 4 new providers a run, rotating through the cities in the _note (London first, then Manchester, Birmingham, Leeds, Glasgow, Liverpool, Edinburgh, Bristol, Brighton, Nottingham, Sheffield, Cardiff, Newcastle, Kent, Essex). Add only if the provider's own website (or its own booking page) says it is licensed; record licence number and council if given. If you can find it on the council's public animal licence register, set how "register" and the council. Note "cities" (the slugs) and "workplace": true only if its site says it comes to workplaces. A city page is built automatically once a city has a provider. Never add a provider whose site says nothing about a licence, or one named in a news report about welfare failings.
3. Dog events (data/events.json): add up to 6 new dated UK events a run from the organiser's own website: championship and open dog shows (the Royal Kennel Club's show calendar lists them; confirm each on the show society's own page), DogFest, Paws in the Park, Goodwoof, Crufts-related events, county shows with dog show rings, fun dog shows at fêtes, charity dog walks, puppy yoga sessions (from licensed providers only). Spread across regions. Every event needs county, a confirmed date and the organiser's page.
4. Licensed kennels and catteries: on Mondays, Wednesdays and Fridays add one council's published animal licence register (boarding for cats, dogs, home boarding, day care). Work outward from Sussex: Surrey, Kent and Hampshire councils first, then London boroughs, then the rest of England. Add every row exactly as the register shows it (name, kind, town or "", stars or null) to "places", the council to "councils" (with its register URL and whether it publishes stars) and AREA_PAGE in tools/build.py. Never add an address.
5. Monday only: re-open each listed upcoming event's source page and correct or remove anything changed or cancelled.
6. Build (python3 tools/build.py), open two changed pages and check they read correctly, commit and push once (rule 11). WebFetch one changed page to confirm it's live.

Page reader budget: at most 40 pages a run.

## Report
ONE email from rory@pawsfold.co.uk to rory@pawsfold.co.uk via the Composio "portfolio" account (from_email "rory@pawsfold.co.uk"), subject "[Pawsfold scout] [today]", plain text: PROVIDERS ADDED (name | cities | licence evidence | page), EVENTS ADDED (title | date | source), COUNCILS ADDED (council | rows), CONFIRMED DETAILS APPLIED, PAGES LIVE (puppy yoga cities, events, kennels), PROBLEMS. Then one short line to Rory headed "Pawsfold scout 🔎" with SendUserMessage if available.


## Stage 2 every run: fill the LEAD BANK for tomorrow's desk (added Mon 14 Dec 2026)
Rory: "the agents trying to locate leads found nothing, so the ones emailing had to do all the work ... add multiple stages: look for directories, then the site, then the websites." So after your site work, spend the rest of the run filling ops/leads.jsonl, so the desk can send its full number the moment it starts. Target: at least 40 qualified, unsent leads waiting (lines with "status": "ready"); 60 once the ramp passes 30 a day. Read ops/WEB.md first: never WebFetch a business's site.
- Stage A, names: council animal activity licence registers (the kennels and catteries already on the site, plus any council's published list), Companies House `ch` for "boarding kennels", "kennels", "cattery", "pet resort", "dog boarding", and WebSearch "boarding kennels [town]" town by town.
- Stage B, website: WebSearch "<name> <town>" and take the business's OWN website from the results (not a directory, Facebook or Yell page).
- Stage C, qualify (10 sites per call): `python3 leadcheck.py site <url> ...`. Keep only those that load, print an email on their own site with mx true (note the page), and are a limited company or LLP (Ltd/Limited/LLP name or number on the site, or ACTIVE on Companies House via `ch`/`co` with a matching name and town). Then `text` their key page for two true, specific details the desk can use.
- Stage D, de-duplicate: GMAIL_FETCH_EMAILS on the portfolio account (gmail_tret-talbot) for the domain and name, and check this site's old Gmail if it has one; skip anyone ever contacted, anyone who opted out, and anyone already in ops/leads.jsonl.
- Write one JSON line per lead to ops/leads.jsonl: {"added": "YYYY-MM-DD", "name": "", "type": "", "town": "", "county": "", "website": "", "email": "", "email_page": "", "ltd": "company name and number, and where you saw it", "details": ["", ""], "status": "ready"}.
- Commit and push ops/leads.jsonl at the end of the run. This push is allowed even when nothing in site/, data/ or tools/ changed (ops/ doesn't trigger a Netlify build, so it costs nothing).
- In your report add a line: "Lead bank: N ready (M added today)".


## Stage C2 every run: the COUNCIL BANK
Add at least 25 new council and tourism targets to ops/council_leads.jsonl exactly as ops/COUNCILS.md "COUNCIL BANK" says (addresses printed on their own site only). Keep at least 40 "ready" rows. Report how many you added and how many are ready.
