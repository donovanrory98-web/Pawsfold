"""Puppy yoga: what it costs, who runs it, and what each says about its puppies. Everything comes from data/puppy_yoga.json.
Builds puppy-yoga.html (the whole UK) and puppy-yoga/<place>.html for the places in PAGES. Called from tools/build.py."""
import datetime, html, json, os, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "data", "puppy_yoga.json"), encoding="utf-8"))
P = sorted(D["providers"], key=lambda p: (p["price"], p["name"])); N = D["noprice"]; W = D["work"]
e = lambda s: html.escape(str(s), quote=True)
gbp = lambda n: f"£{n:,.0f}" if float(n).is_integer() else f"£{n:,.2f}"
WORD = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
word = lambda n: WORD[n] if n < len(WORD) else str(n)
cap = lambda s: s[:1].upper() + s[1:]
_d = datetime.date.fromisoformat(D["read"]); READ = f"{_d.day} {_d:%B %Y}"
mid, lo, hi = st.median(p["price"] for p in P), P[0], P[-1]
CUD = sorted((p for p in P if "cuddle" in p), key=lambda p: p["cuddle"]["price"])
REG = "https://www.animal-licensing.uk/authority/lb-islington"
GOV = "https://publications.parliament.uk/pa/cm5901/cmselect/cmenvfru/581/report.html"
KC = "https://thekennelclub.org.uk/health-and-dog-care/health/health-and-care/a-z-of-health-and-care-issues/why-does-my-puppy-sleep-so-much"
SWNS = "https://discover.swns.com/2026/04/petition-launched-to-ban-cruel-puppy-cuddling-and-dog-yoga-events/"
by = {p["name"]: p for p in P}
a = lambda p, t=None: f'<a href="{e(p["url"])}" rel="noopener">{e(t or p["name"])}</a>'
txt = lambda p: p.get("txt") or gbp(p["price"])


def table(L):
    """Prices side by side. On a phone each provider becomes its own card."""
    def row(p):
        pr = f'<b>{gbp(p["price"])}</b>' + ("<small>and up</small>" if txt(p).startswith("From") else "") + (f'<small>{e(p["small"])}</small>' if p.get("small") else "") + (f'<small>plus {gbp(p["fee"]) if p["fee"] >= 1 else str(round(p["fee"] * 100)) + "p"} booking fee</small>' if p.get("fee") else "") + (f'<small>{e(p["family"])}</small>' if p.get("family") else "")
        cu = f'{gbp(p["cuddle"]["price"])}<small>{e(p["cuddle"]["mins"])}</small>' if p.get("cuddle") else '&ndash;'
        return (f'<tr><th scope="row">{a(p)}<small>{e(p["where"])}</small></th><td data-l="One class"><div>{pr}</div></td><td data-l="What you get"><div>{e(p["what"])}</div></td>'
                f'<td data-l="Cuddles only"{"" if p.get("cuddle") else " class=none"}><div>{cu}</div></td><td data-l="Ages"{"" if p.get("ages") else " class=none"}><div>{e(p.get("ages", "")) or "&ndash;"}</div></td></tr>')
    return ('<div class="table-wrap stack py-t"><table class="stars-table"><thead><tr><th scope="col">Where</th><th scope="col">One class</th><th scope="col">What you get</th><th scope="col">Cuddles only</th><th scope="col">Ages</th></tr></thead><tbody>'
            + "".join(row(p) for p in L) + "</tbody></table></div>")


def hour(L):
    """How the hour splits: a bar for each provider that says."""
    L = [p for p in L if p.get("yoga") and p["name"] != "Yogi Paws"]
    L.sort(key=lambda p: -p["puppies"])
    return ('<figure class="hour" role="img" aria-label="' + e("; ".join(f'{p["name"]}: {p["yoga"]} minutes of yoga and {p["puppies"]} with the puppies' for p in L)) + '">'
            + "".join(f'<div class="hr-row"><span class="hr-n">{e(p["name"])}</span><span class="hr-bar"><i style="flex:{p["puppies"]}">{p["puppies"]} min puppies</i><b style="flex:{p["yoga"]}">{p["yoga"]} min yoga</b></span></div>' for p in L) + "</figure>")


def dates(L):
    return '<ul class="py-d">' + "".join(f'<li>{a(p)}, {e(p["where"])}. {e(p["next"])}.</li>' for p in L if p.get("next")) + "</ul>"


def board(tiles):
    return '<div class="py-board">' + "".join(f'<div class="py-tile"><span class="k">{k}</span><span class="v">{v}</span><span class="s">{s}</span></div>' for k, v, s in tiles) + "</div>"


LICENCE = (f'<h2 id="licence">Who\'s licensed?</h2><p>Ask four providers and you get three answers, because the rules don\'t mention puppy yoga. In England, a business that keeps or trains animals to show to an audience needs a council licence. '
           f'The government has <a href="{GOV}" rel="noopener">counted puppy yoga</a> among the animal activities that aren\'t licensed. The RSPCA thinks it should be.</p>'
           '<div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Provider</th><th scope="col">What it says about a licence</th></tr></thead><tbody>'
           f'<tr><th scope="row">Pets Yoga</th><td data-l="Licence"><div><b>Has one.</b> It shows number 008/2026-2029, and it was on <a href="{REG}" rel="noopener">Islington\'s list</a> for exhibiting animals in April 2026</div></td></tr>'
           f'<tr><th scope="row">Pupp &amp; Co</th><td data-l="Licence"><div><a href="{e(N[0]["url"])}" rel="noopener">Says it\'s fully licensed</a>. We didn\'t see a number, so ask for it</div></td></tr>'
           f'<tr><th scope="row">Puply</th><td data-l="Licence"><div>Says Islington and the City of London looked at what it does and <a href="{e(by["Puply"]["licurl"])}" rel="noopener">told it no licence is needed</a></div></td></tr>'
           f'<tr><th scope="row">Puppy Yoga UK</th><td data-l="Licence"><div>Says <a href="{e(by["Puppy Yoga UK"]["licurl"])}" rel="noopener">it doesn\'t need one</a>, because it doesn\'t own the puppies, or train or show them</div></td></tr>'
           '</tbody></table></div><p>The others don\'t mention a licence on the pages we read. If it matters to you, ask which council licenses them and look them up on its list.</p>')

ETHICS = (f'<h2 id="ethics">Is it fair on the puppies?</h2><p>People who know dogs disagree. <a href="{SWNS}" rel="noopener">Dogs Trust wants it banned</a>. The RSPCA wants strict rules, and says it\'s very unlikely a group session can meet a puppy\'s needs. '
          'Italy banned it in 2024. MPs here asked for tougher rules or a ban the same year, and the government said the laws we have can already be used.</p>'
          '<p>The people who run it say puppies gain from meeting strangers before they go to a new home. The better ones publish their rules, and those are worth comparing.</p>')

def ask():
    return ('<h2 id="ask">What to ask, and what a good answer sounds like</h2><div class="py-ask">'
            '<div><h3>How old are they?</h3><p>Eight weeks at the very least. That\'s what Pets Yoga and Paw Yoga say they work to.</p></div>'
            '<div><h3>How long are they in class?</h3><p>Puply says 35 minutes at a time and 90 minutes of play a day. Yogi Paws stops at three classes a day.</p></div>'
            f'<div><h3>Where do they sleep?</h3><p>At this age they need <a href="{KC}" rel="noopener">15 to 20 hours a day</a>. Pets Yoga sets aside 3 hours 30 minutes of naps, and Yogi Paws 50 minutes after each class.</p></div>'
            '<div><h3>Have they had their jabs?</h3><p>Puppy Yoga UK and Yogi Paws both say the first vaccination comes before the first class.</p></div>'
            '<div><h3>How many people?</h3><p>Hoxton stops at 16 for yoga and 12 for cuddles.</p></div>'
            '<div><h3>Who brings them?</h3><p>Look for the owner or breeder staying all day, and a clear answer about where the puppies go next.</p></div></div>'
            '<p>If a puppy\'s asleep, let it sleep. And if something looks wrong, tell the council where the class is held.</p>')


def office():
    """What an office session costs, and what that is a head when it's full."""
    rows = "".join(f'<tr><th scope="row">{e(k)}</th><td data-l="Price, before VAT"><div><b>{gbp(v)}</b></div></td><td data-l="For up to"{"" if n else " class=none"}><div>{f"{n} people" if n else "&ndash;"}</div></td><td data-l="Each, if full"{"" if n else " class=none"}><div>{gbp(round(v / n, 2) if v % n * 2 % n == 0 else round(v / n)) if n else "&ndash;"}</div></td></tr>' for k, v, n in W["rows"])
    h = W["head"]
    return (f'<p>{a(W)} publishes its prices, which most don\'t. They start at {gbp(W["from"])} plus VAT, and travel can be extra.</p><div class="table-wrap stack py-t"><table class="stars-table"><thead><tr><th scope="col">What your team gets</th><th scope="col">Price, before VAT</th><th scope="col">For up to</th><th scope="col">Each, if full</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="note">Read on {READ}. All are "from" prices.</p><p>{a(h)} says its puppy therapy starts at {gbp(h["price"])} a head, in an article it updated in {h["when"]}.</p>')


def crumbs(*L):
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(f'<li><a href="{h}">{t}</a></li>' if h else f'<li aria-current="page">{t}</li>' for t, h in L) + "</ol></nav>"


def ld(head, url, base, trail):
    return [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": base + u} for i, (n, u) in enumerate(trail)]},
            {"@context": "https://schema.org", "@type": "Article", "headline": head, "datePublished": "2026-12-13", "dateModified": D["read"], "mainEntityOfPage": base + url, "author": {"@type": "Organization", "name": "Pawsfold"}, "publisher": {"@type": "Organization", "name": "Pawsfold"}}]


def home_line():
    return lo["price"], mid, hi["price"]


def build(write, page, base):
    n = len(P); L0 = [{**p, **p.get("london", {})} for p in P if "london" in p["near"]]; X0 = [p for p in N if "london" in p["near"]]
    H = "Puppy yoga in the UK: what it costs and where to go"
    near = lambda k: [p for p in P if k in p["near"]]
    b = ('<div class="wrap prose">' + crumbs(("Home", "./"), ("Puppy yoga", "")) + f"<h1>{H}</h1>"
         f'<p class="lede">About {gbp(mid)} for an hour. That\'s the middle price at {word(n)} providers we read on {READ}. They run from {gbp(lo["price"])} in Blackfen to {gbp(hi["price"])} at Greenwich. If you only want the puppies, a cuddle session starts at {gbp(CUD[0]["cuddle"]["price"])}.</p>'
         + board([("A puppy yoga class", gbp(mid), f'for about an hour. {gbp(lo["price"])} to {gbp(hi["price"])}'), ("Cuddles, no yoga", gbp(CUD[0]["cuddle"]["price"]), f'to {gbp(CUD[-1]["cuddle"]["price"])}, for 40 minutes to an hour'), ("Puppies at your office", gbp(W["from"]), "and up, plus VAT, for the team")])
         + f'<h2 id="prices">{cap(word(n))} providers\' prices</h2>' + table(P) +
         f'<p class="note">For one person, from each provider\'s own page on {READ}, or the venue\'s for Greenwich. Prices and dates move, so check before you travel.</p>'
         '<h2>Which would we pick?</h2><ul class="py-pick">'
         f'<li><b>To spend the least:</b> {a(by["Puppies and Paws Yoga"])} from £20.50, or {a(by["Puppy Yoga Scotland"])} and {a(by["Yogi Paws"])} at £30.</li>'
         f'<li><b>With children:</b> {a(by["Puppy Yoga London, Hoxton"], "Hoxton")} takes them from 6, {a(by["Pawsome Yoga"])} has cuddle sessions from 4, and {a(by["Puppies and Paws Yoga"])} runs family classes. Ask whether the adult needs a ticket too. At Hoxton they do.</li>'
         f'<li><b>If yoga isn\'t your thing:</b> cuddle sessions at {a(by["Pawsome Yoga"])} (£27.50), {a(by["Puppy Yoga London, Hoxton"], "Hoxton")} (£29.99) and {a(by["Puply"])} (£35).</li>'
         f'<li><b>For a birthday:</b> {a(by["Puply"])} adds a drink for £7, or afternoon tea for £27.</li>'
         f'<li><b>For the clearest rules on the puppies:</b> {a(by["Pets Yoga"])}, {a(by["Puply"])}, {a(by["Yogi Paws"])} and {a(by["Puppy Yoga UK"])} all publish theirs.</li></ul>'
         '<figure class="lk-trio"><!--lk:lap:print--><!--lk:wallpups:print--><!--lk:goldenlook:print--><figcaption>The reason anybody goes.</figcaption></figure>'
         '<h2 id="hour">What the hour is made of</h2><p>Half of it is yoga, more or less. At most classes the puppies wander about while you stretch, and the time set aside for them is 30 to 35 minutes.</p>' + hour(P) +
         '<figure class="lk-fig"><!--lk:sleepy:card--><figcaption>At eight to twelve weeks old they need <a href="' + KC + '" rel="noopener">15 to 20 hours of this a day</a>, the Kennel Club says.</figcaption></figure>'
         '<h2>What else you might pay</h2><p>Some add a booking fee, 75p or 88p on the ones we saw. A mat is included at Paw Yoga, Yogi Paws and Greenwich. Check before you pay, because East Sheen, Blackfen and Cardiff don\'t give refunds. East Sheen will move your date with 48 hours\' notice.</p>'
         f'<p>Buying it for somebody? Pets Yoga sells a £35 voucher that lasts 18 months, and Yogi Paws has them from £30.</p>'
         '<h2 id="near">Dates and places</h2><h3>London</h3>' + dates(near("london")) + '<p>All of them side by side: <a href="puppy-yoga/london.html">puppy yoga in London</a>.</p>'
         '<h3 id="manchester">Manchester and the north</h3>' + dates(near("manchester")) + f'<p>{a(by["Puppy Yoga UK"])} also visits Leeds, Liverpool, Newcastle, Sheffield and Birmingham.</p>'
         '<h3 id="south">Kent, Brighton and Bristol</h3>' + dates([by["Pawsome Yoga"], by["Puply"]]) + f'<p>{a(by["Yogi Paws"])} runs in Brighton and Hove.</p>'
         '<h3 id="scotland">Scotland</h3>' + dates(near("scotland")) +
         '<h3 id="others">Five that don\'t show a price up front</h3><ul class="py-d">' + "".join(f'<li>{a(p)}, {e(p["where"])}. {e(p["line"])}</li>' for p in N) + "</ul>"
         + LICENCE + ETHICS + ask() +
         '<h2 id="work">Puppies at work</h2>' + office() + '<p><a href="puppy-therapy-for-workplaces.html">How an office session works, and what to check</a>.</p>'
         '<h2>Run puppy yoga?</h2><p>If a price has changed, or we\'ve missed you, <a href="list-your-business.html">tell us</a> and we\'ll put it right. It\'s free to be listed.</p></div>')
    write("puppy-yoga.html", page("puppy-yoga.html", f"Puppy Yoga Prices UK {_d.year}: {n} Providers Compared",
          f"Puppy yoga costs about {gbp(mid)} an hour. Compare prices, ages and dates at {n} UK providers, see who says they're licensed, and what the RSPCA thinks.", b, ld(H, "/puppy-yoga", base, [("Home", "/"), ("Puppy yoga", "/puppy-yoga")])))
    # London has enough to stand on its own
    m = st.median(p["price"] for p in L0); H = "Puppy yoga in London: what each one charges"; tot = len(L0) + len(X0)
    b = ('<div class="wrap prose">' + crumbs(("Home", "../"), ("Puppy yoga", "../puppy-yoga.html"), ("London", "")) + f"<h1>{H}</h1>"
         f'<p class="lede">Between {gbp(L0[0]["price"])} and {gbp(L0[-1]["price"])} for a class, and most are £35 to £40. We found {word(tot)} places running it in London and read the prices at {word(len(L0))} of them on {READ}.</p>'
         + f'<h2 id="prices">{cap(word(len(L0)))} London prices</h2>' + table(L0) + f'<p class="note">For one person, from each provider\'s own page on {READ}, or the venue\'s for Greenwich.</p>'
         '<h2>By part of London</h2><ul class="py-pick"><li><b>North:</b> Pets Yoga in Angel, and Puply in Finsbury Park.</li><li><b>East:</b> Puppy Yoga London on Hoxton Square, and Pets Yoga on some weekends.</li>'
         '<li><b>South and south-east:</b> The Puppy Yoga London at Greenwich Peninsula, Puppies and Paws in Blackfen, and Take-A-Paws in Wandsworth.</li><li><b>West and south-west:</b> Puppy Yoga London in East Sheen, and Pupp &amp; Co in Notting Hill.</li></ul>'
         '<h2>What\'s on next</h2>' + dates(L0) +
         '<h2>With children</h2><p>Hoxton takes them from 6 and East Sheen from 10, both with an adult. Pupp &amp; Co starts at 12. Blackfen has family classes at £29.50.</p>'
         f'<h2>Just the puppies, please</h2><p>Two London providers sell a session with no yoga in it: {a(by["Puppy Yoga London, Hoxton"], "Hoxton")} at £29.99 for 40 minutes, and {a(by["Puply"])} at £35 for 45 minutes to an hour.</p>'
         '<figure class="lk-fig"><!--lk:goldengrass:card--><figcaption>Golden retrievers are on the mats at Angel this January.</figcaption></figure>'
         '<h2>What the hour is made of</h2>' + hour(L0) +
         f'<h2>{cap(word(len(X0)))} more, without a price up front</h2><ul class="py-d">' + "".join(f'<li>{a(p)}, {e(p["where"])}. {e(p["line"])}</li>' for p in X0) + "</ul>"
         + LICENCE + '<h2>Before you book</h2><p>Ask how old the puppies are, how long they\'re in class and where they sleep. <a href="../puppy-yoga.html#ask">Six questions, and what a good answer sounds like</a>. Dogs Trust would rather you didn\'t go at all: <a href="../puppy-yoga.html#ethics">both sides of that</a>.</p></div>')
    write("puppy-yoga/london.html", page("puppy-yoga/london.html", f"Puppy Yoga London: {tot} Places & What They Charge",
          f"Puppy yoga in London costs {gbp(L0[0]['price'])} to {gbp(L0[-1]['price'])}. Prices, ages and January dates from Hoxton and Angel to Greenwich and East Sheen, and who's licensed.", b, ld(H, "/puppy-yoga/london", base, [("Home", "/"), ("Puppy yoga", "/puppy-yoga"), ("London", "/puppy-yoga/london")])))
