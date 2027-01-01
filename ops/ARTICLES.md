# Pawsfold: the article plan (31 December 2026)

Rory, 31 Dec 2026: "how do we go down the article route for all the sites? Like, think massively now." The lesson from a rival wine guide: 126 visits a
month became 3,404 in eleven months, and about 70% of them land on two pages, one of them about a single named place. Pawsfold already shows at places
6 to 12 for the names of individual kennels, so facts about named kennels come first, then questions, then lists.

## Published on 31 December 2026
- guides/kennel-prices (15 licensed kennels), guides/cattery-prices (25 licensed catteries), guides/vaccinations-for-kennels-and-catteries (9 kennels' kennel cough rules, 9 catteries' rules), guides/long-stay-cat-boarding.
- 40 kennels and catteries now have their own facts and prices on their page, so those pages are open to Google (they were hidden before). Council pages show local prices.
- Fuller: guides index, list-your-business, about, homepage prices.
- guides/rabbit-and-guinea-pig-boarding: nine places' prices (data/small_pets.json), vaccine rules, floor plans to one scale, and the licence gap. Built by small() in tools/price_pages.py. Add a place: one line in the JSON.

- guides/dog-day-care-prices: 134 named day cares in England, by region, for a full day, a half day and two dogs (data/day_care.json, built by daycare() in tools/price_pages.py). Nobody else names them:
  the biggest study, by Genera, read 238 and named none, and the directory sites give a guess like "£20 to £40". Add one: a line in the JSON. The figures in the words are checked by an assert, so the
  build stops if they no longer match. Re-read it in June.
- Titles on the kennel and cattery pages now carry the price or the stars: "Acorn Cattery, West Chiltington: £18 a Day, Hours & Licence". People find those pages at places 4 to 12 by name, and nobody clicked.
- Five more places have their own facts: Poochy Pals, Dog Stories, Bed and Biscuits, Scenterbarks and Macadoodle.

## Every week: name five more places
The register has 267 businesses; 51 have facts from their own website. Each week read five more (ops/WEB.md, the sandbox, never WebFetch), check the postcode is in the right council, and add
website, says (3 to 5 facts), says_checked, and prices to the two data files. Their page opens to Google by itself. Aim: 120 by the end of June.

## Next guides, in this order (one a week)
| # | Article | Why (what people type) | Read |
|---|---|---|---|
| 1 | Dog home boarding prices and rules | "home boarding dogs cost", "licence" | Defra's home boarding guidance, home boarders' price pages |
| 2 | Kennels near Gatwick, Heathrow and Stansted | "kennels near heathrow airport" | Ashview, Willows, Hickstead and others on the registers |
| 3 | Can kennels give insulin or medication? | "cattery that gives insulin injections" | places already read: Copdock, Coxford Down, Clay Hill, Alpine |
| 4 | First time in kennels: how to prepare a dog, and trial days | "first time in kennels" | Dogs Trust, RSPCA, kennels' own advice |
| 5 | Dog shows in 2027, by month | "dog shows 2027" | data/events.json, The Kennel Club, organisers |
| 6 | Kennels that take puppies: the age limits | "how old does a puppy have to be for kennels" | kennels' own rules, Defra |
| 7 | Raw feeding, own food and special diets in kennels | "kennels raw food" | kennels' own rules |
| 8 | Christmas kennels: who is open, minimum stays and double rates (live by 1 September) | "kennels open christmas day" | data/prices.json, re-read in August |

## What a page has to have (set on 31 December 2026)
We read the pages that come up first for five searches: English Bacchus, dog day care prices, Christmas wedding venues in Sussex, smoke control areas and heat pump tariffs.
They run from 285 words to 2,742, so length isn't what puts them there. The shortest one is a government page that gives its answer in the first 58 words.
What beats them is what they leave out: prices that are missing, years old or behind a paywall, sets of city pages that all say the same thing, and tariff pages with three different dates on them.
1. The answer, with a number in it, in the first two sentences.
2. A table of facts we read ourselves that day. Each row links to where it came from, and the page says the date.
3. One thing nobody else has: a price compared across the whole register, a sum worked out for two people, a mistake on the official page, a closure date.
4. Help choosing. "Under £20", "with a dog", "for a big family". Say which one we'd pick and why.
5. Real names and real numbers, and what we couldn't find out.
6. A title that says exactly what's on the page, with the number or the place in it. Up to 62 characters, and no two pages the same.
7. A description in whole sentences, 110 to 160 characters. It should answer the question too.
8. Links to it from three pages that already get seen, and a line in this file.
9. A date to read the sources again.
Leave it out if we can't meet number 2 or number 3. A page that only says what the others say won't be clicked.

## How to write one
1. Read at least ten first-hand sources that day. Put every price and rule in data/prices.json with the day you read it.
2. Answer the question in the first two sentences. Then the table, then what changes the answer, then what to do next.
3. Say something only we can say: a price compared across 25 catteries, stars against price, days counted against nights.
4. Rules come only from Defra's statutory guidance and name its date.
5. Build it in tools/price_pages.py or tools/build.py, add it to GL (the guides index) and give it a line in PAGES in tools/drawings.py. Then choose its photograph in data/look.json ("Photographs, paper" in RULES.md). Titles up to 62 characters, descriptions 110 to 160.
6. No long dashes, no filler. Never invent or guess. Leave out what you can't find.
7. One push a day at most. Netlify charges for each one.

## Checking what works (first Monday of the month)
Search Console, 28 days, by page. In the top 10: add a section and link to it from three more pages. Between 11 and 30: answer the searches it's shown for, in their words. Nothing after 60 days: fold it into a stronger page and redirect.

## Keeping facts right
Re-read data/prices.json and data/small_pets.json in March (new season prices) and September. Coxford Down goes up on 1 April 2027. Hickstead Lodge is closed 22 May to 6 June 2027: take that line off after.
