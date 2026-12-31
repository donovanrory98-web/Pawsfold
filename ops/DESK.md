# Pawsfold desk: outreach, links and inbox (daily, weekdays)

SENDING (Rory, 31 Dec 2026): nothing new goes out until Monday 4 January 2027. Until then, answer people who write to us and gather leads (ops/LEADS.md). From then on follow ops/SEND.md. It wins over every email template, number, reminder rule and order of work below.

Read ops/RULES.md and ops/EMAIL.md first and follow them exactly. Pawsfold (https://www.pawsfold.co.uk) is an independent UK guide to licensed kennels, catteries and dog boarders (from council licence registers, with council star ratings where published), plus puppy yoga providers that are licensed or say so on their own site, and UK dog events. National since 13 Dec 2026. The Pawsfold scout (ops/SCOUT.md) adds businesses, providers and events to the site; you write to people and look after the inbox.

## Step 1: inbox (first)
Mail to rory@pawsfold.co.uk since the last "[Pawsfold desk]" report, plus older unanswered replies to our threads. Sort each:
A) A business confirming or correcting details: reply in thread "Hi [name],\nThank you so much, that's really helpful. I'll update [Business]'s page and send you the link once it's live.\nBest wishes,\nRory\nPawsfold". Write their facts, in their words, to data/confirmed/<slug>.json (keys: name, facts [list], date, thread), then put them on the page yourself (ops/SEND.md, part 6).
B) Only asking if it costs anything: "There's no cost at all, I just want to help people find you." plus a one-line thanks.
C) Says it added a link: read their page with leadcheck text (ops/WEB.md); if a link to pawsfold.co.uk is there, reply "Thank you so much for adding the link, that's really kind! Best wishes, Rory, Pawsfold". Record under LINKS WON.
D) Opt-outs: send nothing; record.
E) Netlify form emails: "business-listing" = NEW SIGN-UPS. "workplace-enquiry" (a company asking about a puppy session) = WORKPLACE ENQUIRIES: Rory paid the ICO data protection fee on 21 Dec 2026, so the hold on passing details is over, but each one still goes to Rory first: record organisation, town, date and team size only (never the person's name or email) and create a draft to Rory with first line "[NEEDS RORY: workplace enquiry from <organisation>; ICO paid, OK to pass to a provider?]". Rory chooses the provider.
F) Anything else (money, premium, advertising, partnerships, calls or visits, complaints, removal or data requests, press, welfare concerns about a provider, anything unclear): draft a reply in thread whose first line is "[NEEDS RORY: reason]".

## Step 2: send (weekdays, from Monday 4 January 2027)
Follow ops/SEND.md. The words come from Rory's doc, which it tells you how to open. The older templates, lead banks (ops/*.jsonl) and orders of work that were here have been taken out.
Finding more businesses, when ops/SEND.md says to: Companies House through leadcheck (ops/WEB.md), `python3 leadcheck.py ch "<word>" 3` for "boarding kennels", "kennels", "cattery", "catteries", "pet resort", "dog boarding", "puppy yoga". Then WebSearch the company's name and town for its own website, and `leadcheck.py site` on 10 at a time. Keep those that load, print an address on their own site (mx true) and fit this site.

## Step 4: report
ONE email from rory@pawsfold.co.uk to rory@pawsfold.co.uk, subject "[Pawsfold desk] [today, e.g. Mon 14 Dec 2026]", plain text, sections ("none" if empty): SENT TODAY (business | kennel/provider/organiser/link | Ltd number | address and the page it's printed on), REPLIES ANSWERED, CONFIRMED BUSINESSES, NEW SIGN-UPS, WORKPLACE ENQUIRIES (no personal details), LINKS WON, OPT-OUTS, BOUNCES, SOLE TRADERS NOT EMAILED, NEEDS RORY, TOTALS (sent today vs limit, bounces last 7 days, replies so far, links won to date, pages read). Then one short message to Rory headed "Pawsfold desk 🐾" with SendUserMessage if available.
Page reader: at most 80 pages a run. Commit data/confirmed/ files and push once only if you wrote any (rule 11).
