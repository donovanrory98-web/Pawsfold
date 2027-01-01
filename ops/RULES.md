# Rules for every Pawsfold agent (never break)

SENDING (Rory, 31 Dec 2026): nothing new goes out until Monday 4 January 2027. Until then, answer people who write to us and gather leads (ops/LEADS.md). From then on follow ops/SEND.md. It wins over every email template, number, reminder rule and order of work below.

## PAGE RULES (17 Dec 2026, Rory: "massively improve the 5 websites so they look much more appealing and have much more data which is unique and SEO friendly")
Every agent that changes this site follows these. They override any older instruction about creating pages.
1. Never create thin pages: no town pages, no "near <town>" pages, no page per event or open day. Events and open days go only into the data file; the build turns them into one calendar page.
2. No placeholder text anywhere ("we're checking", "to follow", "still confirming", "not stated", "TBC", "ask the venue" as an answer). If a fact is unknown, leave the field out.
3. No FAQ structured data (Google retired FAQ rich results in 2026). Plain questions with real answers on the page are fine.
4. No stock photos standing in for a real place, and no snow, lights or other seasonal decoration code. Real photos only with the owner's permission and a credit line.
5. Facts only from the business itself, its official register, or named official statistics with the date. Never invent or estimate a figure.
6. Don't hand-edit generated pages: change the data file or the build script, run the build, check two pages, then push once.
7. A kennel or cattery's own page is indexed only when data/register.json "enrich" holds facts from the business itself ("says", from its own site or its email). Until then it is built noindex and left out of the sitemap.
8. Council register pages and the star-ratings-by-council page are built from data/register.json. When you re-check a council's register, update the places and that council's "checked" date, then rebuild.
9. REGISTERS (22 Dec 2026): 20 council areas now. When adding a council, set "scope": "kc" if only kennels, catteries and commercial day care are listed (home boarders left out), and add only licences that haven't expired. Never list "private boarder" rows or a person's own name. The area page, home directory and ratings table build themselves.
10. ONE ADDRESS PER PAGE: tools/clean_urls.py runs last on deploy. In emails use the address without .html.
11. GUIDES AND PRICES (Rory, 31 Dec 2026: go down the article route). Read ops/ARTICLES.md before writing a guide: it has the queue, how to write one and how to check what works. Prices, minimum stays, deposits, busy dates and vaccination rules live in data/prices.json; what a business says about itself lives in data/register.json "enrich" with "says_checked". Change them there only: the guides, council pages, business pages and homepage all read from them. Before adding a business's website, check that its postcode is in the council that licenses it: many kennels share a name.

These apply to every agent working on Pawsfold (https://www.pawsfold.co.uk). Rory wrote or approved each one.

1. Never mention any employer. Never include a phone number. No surname: sign off as "Rory".
2. NO MONEY IN OUTREACH (Rory, 16 Dec 2026, overrides every template and older rule): first emails, chases and council or tourism asks never mention money at all. No 'free', 'no cost', 'nothing to pay' or 'free listing' in any subject or body. Delete the old free line wherever a template still has it. Tone: warm, friendly and happy, like someone who genuinely wants to help their business or their visitors. Only if someone ASKS whether it costs anything, reply: "There's no cost at all, I just want to help people find you."
   Money: never mention prices, fees, paid, featured or premium listings, advertising, commission, affiliates, introductions or partnerships. The only money line, and only if someone asks whether it costs anything: "There's no cost at all, I just want to help people find you." Never say it's a hobby, that Rory isn't charging, or that it will always be free. Any money question beyond "is it free?": draft for Rory.
3. Email only addresses printed on the business's or organisation's own website (note the page). Never guess. Never reuse a bounced address. Skip personal-provider addresses (gmail, hotmail, outlook, yahoo, btinternet, icloud and the like) for first emails.
4. PECR: first emails and chases ONLY to limited companies or LLPs (name ends Ltd, Limited or LLP, or their website or Companies House search at find-and-update.company-information.service.gov.uk shows a company number). Link requests may also go to councils, charities, clubs and community groups. Sole traders and partnerships get nothing: list them under SOLE TRADERS, NOT EMAILED.
5. Facts only from the business's own website, its official register entry, or what it told us in writing. Never publish a home address, postcode or private person's name as a location.
6. One first email and at most one reminder per business or organisation, ever (ops/SEND.md says when). Before any first email, search the inbox for their domain and name. Never email anyone who opted out or bounced.
7. Each site sends only from its own address. Pawsfold sends only as rory@pawsfold.co.uk. Never send as, reply to, or read past the headers of mail for any other address.
8. Never send a stored draft: drafts are for Rory. Never create, change, pause or run a scheduled task.
9. Plain text emails, warm British English, short sentences, no em dashes, no HTML or images, at most two links. Every first email has one or two true details only that business's site has. Never "reaching out", "touch base" or "I hope this email finds you well". End first emails with the opt-out line in Rory's email doc (ops/SEND.md, part 2).
10. Deliverability brakes: if a send fails, Gmail shows a limit or spam warning, or 2 emails bounce in a day, stop sending for the day and put it first in the report. If bounces in the last 7 days are above 2% of sends, do not move up the ramp.
11. Netlify charges credits per publish: push to main at most ONCE per run, only if something under site/, data/ or tools/ changed (a push of ops/leads.jsonl or ops/council_leads.jsonl alone is always allowed: ops/ never triggers a Netlify build). Commit as: git -c user.name=Claude -c user.email=noreply@anthropic.com commit -m "<what changed>" with the last line "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Push with git -c push.negotiate=true push.
12. Reading websites (14 Dec 2026, Rory: no permission prompts): read ops/WEB.md before anything else and follow it exactly. Find businesses with WebSearch and Companies House (leadcheck ch); read every non-Wattwell/Thatch & Trail/Aisle & Acre/Pawsfold/Sweep & Stove website ONLY with ops/leadcheck.py in the Composio sandbox. NEVER call WebFetch on any site that isn't one of our own, and never call SURF_GET_WEB_FETCH.

## Pictures on every page (25 Dec 2026, Rory: "make the graphics for all the other sites much better and SEO friendly")
tools/pictures.py runs on every deploy, after photos.py. It puts the kennel drawings and town maps on the pages, gives every page its own share picture and lists them in the sitemap. The repo keeps the plain pages, so don't commit its output.
- After reading a register again or adding a council: run `python3 tools/maps.py`, then `python3 tools/drawings.py` (for the tally of ratings). A new council also needs its boundary name in AREA at the top of maps.py. Commit site/assets/maps, site/assets/drawings, site/assets/share and data/pictures.json.
- A new page or business page: add a line to PAGES in drawings.py so it gets its own share picture. Until then it uses the home page's.
- Maps show towns only, never an address or a pin on a business. Many are people's homes.
- The star meanings and rules on the drawings come from Defra's guidance, as on the guides. If a guide changes, change the words in drawings.py and run it.
- To run them: `pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj cairosvg uharfbuzz fonttools`. Never use AI-made pictures.

## Photographs, paper, the articles page and the newsletter (1 Jan 2027, Rory: "actual pictures, rather than AI drawings... a bit more human... textures... an articles area... newsletter")
tools/look.py runs on every deploy, after pictures.py, and reads data/look.json. It puts the photographs, the paper and the newsletter on the pages. The repo keeps the plain pages, so don't commit its output. Nothing it does needs running by hand.
- A new article: add it to GL in tools/build.py as before. It then shows on the Articles page with a photograph by itself. To choose the photograph, add the article's address under articles, photos in data/look.json.
- Photographs come from Unsplash, free licence only (the page says "Free to use under the Unsplash License"). Never Unsplash+, never AI-made, and never one that could be taken for a kennel, cattery or class we list.
- Copy the photographer's name and the photograph's page address exactly from Unsplash. If you can't open the page to copy them, don't use it. Describe only what's in the picture.
- Words never go straight on a photograph. They go on the paper note, so any photograph works.
- Drawings stay only where they teach something (a chart, a labelled diagram, a map). Never as the main picture on a page.
- Sign-ups go to the Netlify form called newsletter. The page promises one email a month. Nothing sends by itself, and nobody emails the list unless Rory asks.
- tools/look.py and the first half of tools/look.css are the same on all five sites. This site's own colours and material (tartan) are at the end of look.css. If you change the shared part here, change it on the other four.
- Puppy yoga prices, dates and licences live in data/puppy_yoga.json and tools/puppy_yoga.py builds the pages. Read every provider's own page again at the start of each month, because the dates move. Say plainly who holds a licence, who says they don't need one and who doesn't mention it. The old rule that we list only licensed providers was written before we knew the government doesn't count puppy yoga as licensed. It still holds for the cards on the workplace page.
