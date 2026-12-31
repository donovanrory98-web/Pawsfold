# Pawsfold: the article plan (31 December 2026)

Rory, 31 Dec 2026: "how do we go down the article route for all the sites? Like, think massively now." The lesson from a rival wine guide: 126 visits a
month became 3,404 in eleven months, and about 70% of them land on two pages, one of them about a single named place. Pawsfold already shows at places
6 to 12 for the names of individual kennels, so facts about named kennels come first, then questions, then lists.

## Published on 31 December 2026
- guides/kennel-prices (15 licensed kennels), guides/cattery-prices (25 licensed catteries), guides/vaccinations-for-kennels-and-catteries (9 kennels' kennel cough rules, 9 catteries' rules), guides/long-stay-cat-boarding.
- 40 kennels and catteries now have their own facts and prices on their page, so those pages are open to Google (they were hidden before). Council pages show local prices.
- Fuller: guides index, list-your-business, about, homepage prices.
- guides/rabbit-and-guinea-pig-boarding: nine places' prices (data/small_pets.json), vaccine rules, floor plans to one scale, and the licence gap. Built by small() in tools/price_pages.py. Add a place: one line in the JSON.

## Every week: name five more places
The register has 267 businesses; 45 have facts from their own website. Each week read five more (ops/WEB.md, the sandbox, never WebFetch), check the postcode is in the right council, and add
website, says (3 to 5 facts), says_checked, and prices to the two data files. Their page opens to Google by itself. Aim: 120 by the end of June.

## Next guides, in this order (one a week)
| # | Article | Why (what people type) | Read |
|---|---|---|---|
| 1 | Dog day care prices | "dog day care cost per day" | the day care businesses on the registers |
| 2 | Dog home boarding prices and rules | "home boarding dogs cost", "licence" | Defra's home boarding guidance, home boarders' price pages |
| 3 | Kennels near Gatwick, Heathrow and Stansted | "kennels near heathrow airport" | Ashview, Willows, Hickstead and others on the registers |
| 4 | Can kennels give insulin or medication? | "cattery that gives insulin injections" | places already read: Copdock, Coxford Down, Clay Hill, Alpine |
| 5 | First time in kennels: how to prepare a dog, and trial days | "first time in kennels" | Dogs Trust, RSPCA, kennels' own advice |
| 6 | Dog shows in 2027, by month | "dog shows 2027" | data/events.json, The Kennel Club, organisers |
| 7 | Kennels that take puppies: the age limits | "how old does a puppy have to be for kennels" | kennels' own rules, Defra |
| 8 | Raw feeding, own food and special diets in kennels | "kennels raw food" | kennels' own rules |
| 9 | Christmas kennels: who is open, minimum stays and double rates (live by 1 September) | "kennels open christmas day" | data/prices.json, re-read in August |

## How to write one
1. Read at least ten first-hand sources that day. Put every price and rule in data/prices.json with the day you read it.
2. Answer the question in the first two sentences. Then the table, then what changes the answer, then what to do next.
3. Say something only we can say: a price compared across 25 catteries, stars against price, days counted against nights.
4. Rules come only from Defra's statutory guidance and name its date.
5. Build it in tools/price_pages.py or tools/build.py, add it to GL (the guides index) and give it a line in PAGES in tools/drawings.py. Titles up to 62 characters, descriptions 110 to 160.
6. No long dashes, no filler. Never invent or guess. Leave out what you can't find.
7. One push a day at most. Netlify charges for each one.

## Checking what works (first Monday of the month)
Search Console, 28 days, by page. In the top 10: add a section and link to it from three more pages. Between 11 and 30: answer the searches it's shown for, in their words. Nothing after 60 days: fold it into a stronger page and redirect.

## Keeping facts right
Re-read data/prices.json and data/small_pets.json in March (new season prices) and September. Coxford Down goes up on 1 April 2027. Hickstead Lodge is closed 22 May to 6 June 2027: take that line off after.
