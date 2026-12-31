"""Pawsfold: build the static site from data/register.json. Safe to re-run; rewrites site/*.html.
Rules: only businesses on a council's licence register; never a home address; facts only from
the council register or the business itself; every listing dated."""
import datetime, html, json, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import price_pages as PP

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
D = json.load(open(os.path.join(ROOT, "data", "register.json"), encoding="utf-8"))
CHECKED = D["checked"]; C = D["councils"]
BASE = "https://www.pawsfold.co.uk"
e = lambda s: html.escape(str(s), quote=True)

P = []
for name, kind, council, place, stars in D["places"]:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("&", "and")).strip("-")
    if any(q["slug"] == slug for q in P): slug += "-" + council  # same name on two registers (e.g. a franchise): keep the first URL, suffix the later one
    P.append(dict(name=name, kind=kind, council=council, place=place, stars=stars, slug=slug))
EN = D.get("enrich", {})
for p in P: p.update(EN.get(p["slug"], {}))
PP.setup(P, C)
UNS = {"cat": ("1493548578639-b0c241186eb0", "Erik-Jan Leusink", "A cat dozing on a blanket"),
       "cat2": ("1546618389-edc7251944b1", "Alexander McFeron", "A black cat on a knitted blanket"),
       "dog": ("1590590024926-6eece48bf24e", "Dan (danmakesgames)", "A springer spaniel in a field"),
       "dog2": ("1565719832264-fa517dd7215d", "Tamas Tokos", "A golden retriever puppy on the grass")}
def uimg(k, w=900, h=None, lazy=True, sizes="(max-width: 700px) 100vw, 50vw"):
    return ""  # stock photos retired 17 Dec 2026
    pid, who, what = UNS[k]
    u = lambda W: f"https://images.unsplash.com/photo-{pid}?auto=format&amp;fit=crop&amp;w={W}" + (f"&amp;h={int(W*h/w)}" if h else "") + "&amp;q=70"
    return (f'<img src="{u(w)}" srcset="{u(600)} 600w, {u(w)} {w}w, {u(1400)} 1400w" sizes="{sizes}" alt="{e(what)}" width="{w}" height="{h or int(w*.66)}"'
            + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')
def ucredit(k): return ''
cats = [p for p in P if p["kind"] in ("cats", "both")]
dogs = [p for p in P if p["kind"] in ("dogs", "both")]
AREA_PAGE = {"horsham": "kennels-catteries-horsham-district.html", "mid-sussex": "kennels-catteries-mid-sussex.html",
             "brighton-hove": "kennels-catteries-brighton-hove.html",
             "canterbury": "kennels-catteries-canterbury.html",
             "winchester": "kennels-catteries-winchester.html",
             "runnymede": "kennels-catteries-runnymede.html"}
for _k in C: AREA_PAGE.setdefault(_k, f"kennels-catteries-{_k}.html")
CK = lambda k: C[k].get("checked", CHECKED)  # per-council checked date, falls back to the global one
KIND = {"cats": "Cats", "dogs": "Dogs", "both": "Cats and dogs"}

STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z"/></svg>'
def stars(n, size=""):
    return (f'<span class="stars{size}" role="img" aria-label="{n} out of 5 stars">' +
            "".join(f'<i class="{"on" if k < n else "off"}">{STAR}</i>' for k in range(5)) + "</span>")

NAV = [("catteries-sussex.html", "Catteries"), ("dog-kennels-sussex.html", "Dog kennels"),
       ("whats-on.html", "Dog events"), ("puppy-yoga.html", "Puppy yoga"), ("guides/index.html", "Guides"),
       ("list-your-business.html", "For businesses")]

# Christmas dressing: set XMAS = False in January and rebuild to take it all down.
XMAS = True
DRIFT_SVG = ('<div class="drift" aria-hidden="true"><svg viewBox="0 0 1440 70" preserveAspectRatio="none">'
             '<path class="d-snow" d="M0 38 C120 14 240 16 360 30 S600 52 720 34 960 8 1080 24 1320 50 1440 30 V70 H0Z"/>'
             '<path class="d-ground" d="M0 52 C160 36 300 40 420 48 S660 62 800 50 1040 32 1180 44 1380 62 1440 52 V70 H0Z"/></svg></div>')
INDEXED = []
def fit(t, brand=" | Pawsfold"):
    """Search results cut titles at about 60 characters, so the brand goes on only when it fits."""
    t = t.replace(brand, ""); return t + brand if len(t + brand) <= 62 else t
def page(path, title, desc, body, ld=None, h1_crumbs=None, index=True):
    title = fit(title)
    if index and path not in INDEXED: INDEXED.append(path)
    up = "../" * path.count("/")
    XMAS_CLASS = ""
    XMAS_FONT = ""
    DRIFT = ""
    nav = "".join(f'<li><a href="{up}{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a></li>' for h, t in NAV)
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []) if x)
    canon = BASE + "/" + ("" if path == "index.html" else path.replace("guides/index.html", "guides/"))
    return f"""<!doctype html>
<html lang="en-GB"{XMAS_CLASS}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{"" if index else '<meta name="robots" content="noindex,follow">'}
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Pawsfold">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:locale" content="en_GB"><meta name="theme-color" content="#173B2D">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="{up}assets/fonts/young-serif.woff2" as="font" type="font/woff2" crossorigin>{XMAS_FONT}
<link rel="stylesheet" href="{up}assets/site.css">
{lds}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="wrap head-in">
<a class="logo" href="{up or './'}"><svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="20" r="6"/><circle cx="7.5" cy="12.5" r="3"/><circle cx="13" cy="7.5" r="3"/><circle cx="19" cy="7.5" r="3"/><circle cx="24.5" cy="12.5" r="3"/></svg>Pawsfold</a>
<nav aria-label="Main"><ul>{nav}</ul></nav>
</div></header>
<main id="main">
{body}
</main>
{DRIFT}<footer class="foot"><div class="wrap foot-in">
<div><a class="logo" href="{up or './'}">Pawsfold</a><p>An independent UK guide to licensed kennels, catteries, puppy yoga and dog events, built from council licence registers. Every business with its own page here is on its council's licence register, and every entry carries the date we checked it.</p></div>
<div><h2>Find</h2><ul><li><a href="{up}catteries-sussex.html">Licensed catteries</a></li><li><a href="{up}dog-kennels-sussex.html">Licensed dog kennels</a></li><li><a href="{up}kennel-cattery-star-ratings-by-council.html">Star ratings by council</a></li>{"".join(f'<li><a href="{up}{AREA_PAGE[k]}">{e(C[k]["area"])}</a></li>' for k in AREA_PAGE)}</ul></div>
<div><h2>Guides</h2><ul><li><a href="{up}guides/kennel-prices.html">Kennel prices</a></li><li><a href="{up}guides/cattery-prices.html">Cattery prices</a></li><li><a href="{up}guides/dog-day-care-prices.html">Dog day care prices</a></li><li><a href="{up}guides/vaccinations-for-kennels-and-catteries.html">Vaccinations before boarding</a></li><li><a href="{up}guides/long-stay-cat-boarding.html">Long stays for cats</a></li><li><a href="{up}guides/rabbit-and-guinea-pig-boarding.html">Rabbits and guinea pigs</a></li><li><a href="{up}guides/kennel-and-cattery-star-ratings.html">What the star ratings mean</a></li><li><a href="{up}guides/questions-to-ask-before-booking-kennels.html">Questions to ask before you book</a></li><li><a href="{up}guides/kennels-or-home-boarding.html">Kennels or home boarding?</a></li><li><a href="{up}whats-on.html">Dog events in the UK</a></li><li><a href="{up}puppy-yoga.html">Puppy yoga in the UK</a></li><li><a href="{up}puppy-therapy-for-workplaces.html">Puppy therapy for workplaces</a></li></ul></div>
<div><h2>Pawsfold</h2><ul><li><a href="{up}about.html">How we check</a></li><li><a href="{up}list-your-business.html">List your business, free</a></li><li><a href="{up}privacy.html">Privacy notice</a></li><li><a href="{up}terms.html">Terms of use</a></li></ul></div>
</div><div class="wrap foot-base"><span>© {datetime.date.today().year} Pawsfold</span><span>Licence registers checked {CHECKED}</span></div></footer>
<script src="{up}assets/site.js" defer></script>
</body>
</html>
"""

def card(p, up=""):
    c = C[p["council"]]
    where = ", ".join(x for x in (p["place"], c["area"]) if x)
    rating = (f'<div class="rating">{stars(p["stars"])}<span>{p["stars"]} stars, published by the council</span></div>' if p["stars"]
              else (f'<div class="rating said">{stars(p["stated_stars"])}<span>The business says {p["stated_stars"]} stars. The council doesn\'t publish ratings.</span></div>' if p.get("stated_stars")
              else '<div class="rating none"><span>Star rating not published by the council. Ask to see the licence: it shows the rating.</span></div>'))
    return (f'<article class="card" data-kind="{p["kind"]}"><div class="card-top"><h3><a class="stretch" href="{up}kennels/{p["slug"]}.html">{e(p["name"])}</a></h3>'
            f'<span class="kind kind-{p["kind"]}">{KIND[p["kind"]]}</span></div>'
            f'<p class="where">{e(where)}</p>{rating}'
            f'<p class="src">On the <a href="{e(c["url"])}" rel="noopener">{e(c["name"])} licence register</a>, checked {CK(p["council"])}.</p></article>')

def row(p, up=""):
    c = C[p["council"]]
    if p["stars"]:
        r = f'{stars(p["stars"], " sm")}<span class="r-note">{p["stars"]} of 5, council</span>'
    elif p.get("stated_stars"):
        r = f'{stars(p["stated_stars"], " sm")}<span class="r-note">{p["stated_stars"]} of 5, says the business</span>'
    else:
        r = '<span class="r-note r-none">Not published. Ask to see the licence.</span>'
    return (f'<li class="reg-row" data-kind="{p["kind"]}" data-area="{p["council"]}">'
            f'<a class="reg-name" href="{up}kennels/{p["slug"]}.html">{e(p["name"])}</a>'
            + (f'<span class="reg-where">{e(p["place"])}<small>{e(c["area"])}</small></span>' if p["place"] else f'<span class="reg-where">{e(c["area"])}</span>') +
            f'<span class="kind kind-{p["kind"]}">{KIND[p["kind"]]}</span>'
            f'<span class="reg-rating">{r}</span></li>')

def listing(items, up="", show_filter=True, areas=False):
    filt = ""
    if show_filter or areas:
        filt = '<div class="reg-tools">'
        if show_filter:
            filt += ('<div class="filter" role="group" aria-label="Who is it for?"><button type="button" data-f="" aria-pressed="true">Everyone</button>'
                     '<button type="button" data-f="cats" aria-pressed="false">Cats</button><button type="button" data-f="dogs" aria-pressed="false">Dogs</button></div>')
        if areas:
            filt += ('<label class="area-pick">Area <select data-area-filter><option value="">All the areas we cover</option>' +
                     "".join(f'<option value="{k}">{e(C[k]["area"])}</option>' for k in AREA_PAGE) + '</select></label>')
        filt += '<p class="reg-count" aria-live="polite"></p></div>'
    head = ('<div class="reg-head" aria-hidden="true"><span>Business</span><span>Town</span><span>Licensed for</span><span>Council star rating</span></div>')
    return (filt + '<div class="register">' + head + '<ol class="reg-list">' +
            "".join(row(p, up) for p in sorted(items, key=lambda p: (-(p["stars"] or p.get("stated_stars") or 0), p["name"]))) + "</ol></div>"
            + ('<p class="reg-more" hidden><button type="button" class="btn ghost-dark">Show all</button></p>' if len(items) > 12 and show_filter else ""))

def itemlist(items, name):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name, "numberOfItems": len(items),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"]} for i, p in enumerate(items)]}

QUESTIONS = [
 ("Can I see your licence?", "Every licensed kennel and cattery should display its licence. It names the activities it covers, the star rating and the expiry date."),
 ("Can I look round first?", "A good kennel or cattery is happy to show you where your pet will sleep and exercise. Book a visit before the busy holidays."),
 ("What vaccinations do you need to see?", "Most ask for an up-to-date vaccination card. Check what they need, and how long before your stay, as some vaccines need time to take effect."),
 ("How are the animals exercised and checked?", "Ask how often dogs go out, whether cats have a run, and who checks on them overnight."),
 ("What happens if my pet is unwell?", "Ask which vet they use, how they'll contact you, and how vet bills are handled."),
 ("Can I bring their own food and bedding?", "Familiar food and a blanket that smells of home can make a big difference, especially for cats."),
]
def faq_ld(qa): return None  # FAQ rich results retired in 2026; questions stay on the page
def _old_faq_ld(qa): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}

STARS_TABLE = """<div class="table-wrap"><table class="stars-table"><caption>How a council sets the rating and licence length</caption>
<thead><tr><th scope="col">What the inspector found</th><th scope="col">Low risk</th><th scope="col">Higher risk</th></tr></thead>
<tbody>
<tr><th scope="row">Higher standards met</th><td>""" + stars(5, " sm") + """<span>5 stars, licence for 3 years</span></td><td>""" + stars(4, " sm") + """<span>4 stars, 2 years</span></td></tr>
<tr><th scope="row">Minimum standards met</th><td>""" + stars(3, " sm") + """<span>3 stars, 2 years</span></td><td>""" + stars(2, " sm") + """<span>2 stars, 1 year</span></td></tr>
<tr><th scope="row">Minor failings</th><td>""" + stars(1, " sm") + """<span>1 star, 1 year</span></td><td>""" + stars(1, " sm") + """<span>1 star, 1 year</span></td></tr>
</tbody></table></div>
<p class="note">From the government's statutory guidance for councils (Defra). "Risk" is based on the business's compliance history.</p>"""

def write(path, s):
    full = os.path.join(SITE, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(s)

# ---------- homepage ----------
counts = Counter(p["council"] for p in P)
rated = sum(1 for p in P if p["stars"] or p.get("stated_stars"))
CHECK = [("The licence", "Ask to see it. It should be on display and it names what they're licensed for, the star rating and when it runs out."),
         ("Where they'll sleep", "Look at the actual pen or kennel, not just the reception. Is it warm, dry and clean, and does it smell like it?"),
         ("Exercise and company", "How often do dogs go out, and with whom? Do cats get a run with a view?"),
         ("Vaccinations", "What do they need to see, and how long before the stay? Some jabs need a couple of weeks to take effect."),
         ("If they're poorly", "Which vet do they use, how will they reach you, and who pays?"),
         ("A bit of home", "Can you bring their own food, bed or a blanket that smells of you? It helps, especially for cats."),
         ("Drop-off times", "Many close on bank holidays or Sunday afternoons. Plan the journey round them."),
         ("Insurance", "Are animals in their care covered?")]
import math, random
def _lights():
    rnd = random.Random(7); out = ['<svg class="lights" viewBox="0 0 1200 70" preserveAspectRatio="xMidYMin slice" aria-hidden="true"><path class="wire" d="M-10 8']
    for k in range(7): out.append(f' Q{k*180+80} 52 {k*180+170} 8')
    out.append('"/>')
    cols = ["#F6C451", "#E0533F", "#FFF0C7", "#7CC48A", "#F29A3A"]; n = 0
    for k in range(7):
        x0, x1, cx = k*180-10, k*180+170, k*180+80
        for t in (.2, .42, .62, .82):
            x = (1-t)**2*x0 + 2*(1-t)*t*cx + t*t*x1; y = (1-t)**2*8 + 2*(1-t)*t*52 + t*t*8
            ang = math.degrees(math.atan2(2*(1-t)*(52-8) + 2*t*(8-52), 2*(1-t)*(cx-x0) + 2*t*(x1-cx)))
            out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.0f})"><rect x="-3" y="0" width="6" height="5" rx="1" fill="#2B3B33"/>'
                       f'<ellipse class="bulb b{n%4}" cx="0" cy="12" rx="5" ry="8" fill="{cols[n % 5]}"/></g>'); n += 1
    return "".join(out) + "</svg>"
def _snow():
    rnd = random.Random(3)
    return '<div class="snow" aria-hidden="true">' + "".join(
        f'<i style="--x:{rnd.uniform(0,100):.1f}%;--s:{rnd.choice([3,4,4,5,6])}px;--d:{rnd.uniform(9,18):.1f}s;--w:{rnd.uniform(-30,30):.0f}px;animation-delay:-{rnd.uniform(0,18):.1f}s"></i>' for _ in range(34)) + "</div>"
HOLLY = ('<svg class="holly" viewBox="0 0 48 32" aria-hidden="true"><path fill="#2F6B4F" d="M24 18C19 17 16 13 15 8c-2 2-4 2-6 1 1 3 0 5-3 6 3 1 4 3 3 6 2-1 5-1 6 1 2-3 5-4 9-4z"/>'
         '<path fill="#22553E" d="M24 18c5-1 8-5 9-10 2 2 4 2 6 1-1 3 0 5 3 6-3 1-4 3-3 6-2-1-5-1-6 1-2-3-5-4-9-4z"/>'
         '<circle cx="21" cy="20" r="3.4" fill="#C2392F"/><circle cx="27" cy="20" r="3.4" fill="#C2392F"/><circle cx="24" cy="24.5" r="3.4" fill="#A92E25"/></svg>')
HERO_DRIFT = ('<svg class="hero-drift" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true">'
              '<path fill="#FFFFFF" d="M0 40 C140 18 260 26 380 40 S640 60 780 42 1000 14 1140 30 1360 56 1440 38 V80 H0Z"/>'
              '<path fill="var(--paper)" d="M0 58 C180 44 320 48 460 56 S720 70 860 60 1100 44 1240 54 1400 68 1440 62 V80 H0Z"/></svg>')
def area_dir():
    REGION = {"South East": ["horsham", "mid-sussex", "brighton-hove", "canterbury", "dover", "sevenoaks", "winchester", "runnymede", "spelthorne"], "East of England": ["west-norfolk", "west-suffolk", "mid-suffolk", "babergh"], "Midlands and South West": ["south-derbyshire", "newcastle-under-lyme", "stroud"], "North": ["york", "kirklees", "lancaster", "bolton"]}
    seen = {k for v in REGION.values() for k in v}; REGION["More areas"] = [k for k in AREA_PAGE if k not in seen]
    out = ""
    for r, ks in REGION.items():
        if not ks: continue
        li = ""
        for k in ks:
            it = [p for p in P if p["council"] == k]; five = sum(p["stars"] == 5 for p in it)
            li += f'<li><a href="{AREA_PAGE[k]}">{e(C[k]["area"])}</a><span>{len(it)} licensed' + (f', {five} with five stars' if C[k]["stars_published"] and five else '') + '</span></li>'
        out += f'<div><h3>{r}</h3><ul>{li}</ul></div>'
    return f'<section class="wrap block" id="areas"><h2>Find your council area</h2><p>Each page compares the licensed kennels and catteries on that council\'s register, and says which to shortlist for a dog, a cat or both.</p><div class="area-dir">{out}</div></section>'
home = f"""<section class="hero"><div class="wrap hero-in">
<div class="hero-copy">
<h1>Licensed kennels and catteries, checked against the council&rsquo;s own register</h1>
<p class="lede">Every kennel, cattery and dog boarder here holds a licence from its council. We've checked each one against the council's own register, and we show you the star rating the inspector gave, wherever the council publishes it.</p>
<p class="hero-jump"><a class="btn primary" href="#register">See all {len(P)} we&rsquo;ve checked</a><a class="textlink" href="guides/questions-to-ask-before-booking-kennels.html">What to ask on a visit</a></p>
<p class="season"><span>{"Away over Christmas or New Year? The nicest places fill up first, so book a visit soon." if datetime.date.today().month in (10, 11) or (datetime.date.today().month == 12 and datetime.date.today().day < 21) else "Booking for Easter or the summer holidays? The best places fill first, so visit early."}</span></p>
</div>
<div class="hero-art"><!--pic:slot--></div>
</div></section>

{area_dir()}
<section class="wrap block" id="register" aria-labelledby="reg-h">
<div class="reg-intro"><h2 id="reg-h">The register, made readable</h2>
<p>Councils publish their licence lists as PDFs and spreadsheets. Here are the same businesses in one place, highest rated first. So far we've covered {len(AREA_PAGE)} council areas, from Kent to Lancashire.</p></div>
{listing(P, "", True, True)}
<p class="note">Checked against each council's register on {CHECKED}. Horsham and Mid Sussex don't publish star ratings, so for those we show a rating only when the business tells us its own.</p>
</section>

{PP.home_block()}
<section class="wrap block split"><div><h2>What the stars mean</h2>
<p>An inspector visits before the council grants a licence. The rating comes from two things: how well the place meets the welfare standards, and its track record. Four or five stars means it goes beyond the minimum.</p>
<p>A newer business often starts lower simply because it has no track record yet, so a three-star newcomer can be a lovely place. Ask them.</p>
<p><a class="textlink" href="guides/kennel-and-cattery-star-ratings.html">How star ratings work</a> and <a class="textlink" href="kennel-cattery-star-ratings-by-council.html">how many hold five stars, council by council</a></p></div>
<div>{STARS_TABLE}</div></section>

<section class="wrap block visit" aria-labelledby="visit-h"><div class="visit-in">
<div><h2 id="visit-h">Take this on your visit</h2><p>Ten minutes looking round tells you more than any review. Tick them off as you go.</p>
<p><a class="textlink" href="guides/questions-to-ask-before-booking-kennels.html">Why each one matters</a></p></div>
<ul class="ticks">{"".join(f'<li><label><input type="checkbox"><span><b>{e(t)}</b> {e(x)}</span></label></li>' for t, x in CHECK)}</ul>
</div></section>

<section class="wrap block"><div class="cta"><div><h2>Run a licensed kennel or cattery?</h2><p>Your listing is free. Send us your website, what you offer and your star rating, and we'll add it to your page.</p></div><a class="btn light" href="list-your-business.html">List your business</a></div></section>"""
write("index.html", page("index.html", "Licensed Kennels, Catteries & Puppy Yoga | Pawsfold",
      f"Find a licensed kennel or cattery. {len(P)} businesses checked against council licence registers, with star ratings and what to ask before you book.",
      home, [{"@context": "https://schema.org", "@type": "WebSite", "name": "Pawsfold", "url": BASE + "/"}, faq_ld(QUESTIONS)]))

# ---------- listing pages ----------
def list_page(path, title, desc, h1, intro, items, crumbs, show_filter=True, photo=None, extra="", after=""):
    photo = None
    body = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">{e(crumbs)}</li></ol></nav>' +
            (f'<header class="page-head with-photo"><div><h1>{e(h1)}</h1><p class="lede">{intro}</p></div><figure>{uimg(photo, 800, 560, False, "(max-width: 860px) 100vw, 40vw")}<small>{ucredit(photo)}</small></figure></header>' if photo else f'<header class="page-head"><h1>{e(h1)}</h1><p class="lede">{intro}</p></header>') + extra + f'{listing(items, "", show_filter)}{after}'
            f'<aside class="aside"><h2>Before you book</h2><ul>{"".join(f"<li><b>{e(q)}</b> {e(a)}</li>" for q, a in QUESTIONS[:3])}</ul>'
            f'<p><a class="textlink" href="guides/questions-to-ask-before-booking-kennels.html">All the questions to ask</a></p></aside></div>')
    write(path, page(path, title, desc, body, [itemlist(items, h1)]))

def names(xs, up=""):
    a = [f'<a href="{up}kennels/{p["slug"]}.html">{e(p["name"])}</a>' for p in sorted(xs, key=lambda p: p["name"])]
    return a[0] if len(a) == 1 else ", ".join(a[:-1]) + " and " + a[-1]
def which(items, where):
    """'Which one should you choose?': built only from the register and what each business says on its own site."""
    d5 = [p for p in items if p["stars"] == 5 and p["kind"] in ("dogs", "both")]; c5 = [p for p in items if p["stars"] == 5 and p["kind"] in ("cats", "both")]
    d4 = [p for p in items if p["stars"] == 4 and p["kind"] in ("dogs", "both")]; both = [p for p in items if p["kind"] == "both"]; said = [p for p in items if p.get("says")]
    low = [p for p in items if p["stars"] in (1, 2)]
    li = []
    if d5: li.append(f"<li><b>For a dog, start with the five-star places.</b> {names(d5)}. Five stars means the inspector found higher standards and a good record.</li>")
    if d4: li.append(f"<li><b>Four stars is still above the minimum.</b> {names(d4)}. The higher standards are met; the business just doesn't have the lowest risk score yet, which is common for newer ones.</li>")
    if c5: li.append(f"<li><b>For a cat, the five-star choices:</b> {names(c5)}.</li>")
    if both: li.append(f"<li><b>If you have a cat and a dog,</b> one drop-off is easier: {names(both)} {'is' if len(both) == 1 else 'are'} licensed for both. Ask how far apart they're kept.</li>")
    if low: li.append(f"<li><b>Rated one or two stars:</b> {len(low)} here. Two stars can simply mean a new business. One star means the inspector found minor failings, so ask what they were and what has changed.</li>")
    if not any(p["stars"] for p in items): li.append("<li><b>Ask for the rating.</b> The council doesn't put star ratings on its public list, but every licence has one printed on it, and the licence has to be on display. Anyone proud of theirs will show you.</li>")
    out = f'<section class="block" id="which"><h2>Which should you choose{where}?</h2><ul class="ticks plain">{"".join(li)}</ul>'
    if said and len(items) > 60:
        out += '<p>We\'ve read what ' + str(len(said)) + ' of these say on their own websites: their pages show opening hours, prices and rules. Compare <a class="textlink" href="guides/' + ('cattery' if sum(p['kind'] == 'cats' for p in items) > sum(p['kind'] == 'dogs' for p in items) else 'kennel') + '-prices.html">prices side by side</a>.</p>'
    elif said:
        out += "<h3>What we know about each one</h3>" + "".join(f'<p><b><a href="kennels/{p["slug"]}.html">{e(p["name"])}</a></b> ({KIND[p["kind"]].lower()}{", " + e(p["place"]) if p["place"] else ""}). {" ".join(e(x).rstrip(".") + "." for x in p["says"])}</p>' for p in sorted(said, key=lambda p: p["name"])) + '<p class="note">From each business\'s own website, read in December 2026.</p>'
    return out + '<p>Not sure whether kennels suit your dog at all? Read <a class="textlink" href="guides/kennels-or-home-boarding.html">kennels or home boarding: which is right?</a></p></section>'
def star_dist(items):
    return Counter(p["stars"] for p in items if p["stars"])
def area_stats(k, items):
    c = C[k]; kinds = Counter(p["kind"] for p in items); d = star_dist(items); rated = sum(d.values())
    both = kinds.get("both", 0); dogs = kinds.get("dogs", 0) + both; cats = kinds.get("cats", 0) + both
    sc = c.get("scope")
    what = {"kc": "kennels, catteries and dog day care centres with a current licence", "asked": "kennels and catteries that asked the council to show their details"}.get(sc, "licensed businesses")
    txt = (f"{e(c['name'])}'s register lists {len(items)} {what} (checked {CK(k)}): "
           f"{dogs} licensed for dogs and {cats} for cats" + (f", {both} of them for both. " if both else ". "))
    if c["stars_published"] and rated:
        five = d.get(5, 0)
        rest = ", ".join(f"{d.get(n, 0)} with {n} star{'s' if n > 1 else ''}" for n in (4, 3, 2, 1) if d.get(n))
        txt += (f"The council publishes star ratings: {five} of the {rated} rated businesses hold five stars, the top rating "
                f"({100 * five / rated:.0f}%)" + (f", then {rest}." if rest else "."))
    if sc: txt += " People who board dogs in their own home are on the council's register too. We leave them out here to protect home addresses, so check the register itself for those."
    return f'<!--photo:{k}:wide--><p class="area-note">{txt}</p>'

list_page("catteries-sussex.html", f"{len(cats)} Licensed Catteries Compared by Star Rating | Pawsfold",
          f"{len(cats)} licensed catteries across {len(AREA_PAGE)} English council areas, each checked against its council's licence register, with star ratings where published.",
          "Licensed catteries, compared by star rating", f"{len(cats)} catteries and cat boarders, each on its council's licence register. We show the star rating wherever the council publishes it.", cats, "Catteries", False, "cat2", after=which(cats, " for your cat"))
list_page("dog-kennels-sussex.html", f"{len(dogs)} Licensed Dog Kennels Compared by Star Rating | Pawsfold",
          f"{len(dogs)} licensed dog kennels and dog boarders across {len(AREA_PAGE)} English council areas, checked against council licence registers, with star ratings where published.",
          "Licensed dog kennels and boarders, compared by star rating", f"{len(dogs)} kennels and dog boarders, each on its council's licence register. We show the star rating wherever the council publishes it.", dogs, "Dog kennels", False, "dog2", after=which(dogs, " for your dog"))
for k, path in AREA_PAGE.items():
    items = [p for p in P if p["council"] == k]; a = C[k]["area"]
    note = ("The council publishes star ratings, so they're shown here." if C[k]["stars_published"]
            else "The council's register doesn't publish star ratings yet, so ask each business to show you its licence.")
    list_page(path, f"Kennels & Catteries in {a}: {len(items)} Licensed | Pawsfold",
              f"{len(items)} kennels, catteries and dog boarders in {a}, checked against {C[k]['name']}'s licence register on {CK(k)}.",
              f"Kennels and catteries in {a}", f"{len(items)} licensed businesses on {e(C[k]['name'])}'s register, checked {CK(k)}. {note}", items, a, extra=area_stats(k, items), after=PP.area_block(a, [p["slug"] for p in items]) + which(items, f" in {e(a)}"))

# ---------- star ratings by council (the registers, compared) ----------
_rows = []; _pub = []; _all_rated = Counter()
for k in AREA_PAGE:
    items = [p for p in P if p["council"] == k]; c = C[k]; d = star_dist(items); rated = sum(d.values()); kinds = Counter(p["kind"] for p in items)
    if c["stars_published"] and rated: _pub.append(k); _all_rated.update(d)
    _rows.append(f'<tr><th scope="row"><a href="{AREA_PAGE[k]}">{e(c["area"])}</a><br><small class="note">{e(c["name"])}</small></th><td class="n">{len(items)}</td>'
                 f'<td class="n">{kinds.get("dogs", 0) + kinds.get("both", 0)}</td><td class="n">{kinds.get("cats", 0) + kinds.get("both", 0)}</td>'
                 + ("".join(f'<td class="n">{d.get(n, 0)}</td>' for n in (5, 4, 3, 2, 1)) + f'<td class="n"><b>{100 * d.get(5, 0) / rated:.0f}%</b></td>' if (c["stars_published"] and rated) else '<td colspan="6" class="note">Not published on the register</td>')
                 + f'<td><a href="{e(c["url"])}" rel="noopener">Register</a>, checked {CK(k)}</td></tr>')
_rated = sum(_all_rated.values()); _five = _all_rated.get(5, 0)
_sr = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">Star ratings by council</li></ol></nav>'
       f'<header class="page-head"><h1>Kennel and cattery star ratings, council by council</h1><p class="lede">Every council licenses the kennels, catteries and dog boarders in its area, and an inspector gives each one a star rating. Some councils publish those ratings; some don\'t. Here is what {len(AREA_PAGE)} councils\' registers show, read one by one.</p></header>'
       f'<div class="area-facts"><div><p class="k">Licensed businesses on these registers</p><p class="v">{len(P)}</p><p class="s">{len(AREA_PAGE)} council areas.</p></div>'
       f'<div><p class="k">Councils that publish star ratings</p><p class="v">{len(_pub)} of {len(AREA_PAGE)}</p><p class="s">The others list the licence but not the rating.</p></div>'
       f'<div><p class="k">Rated businesses holding five stars</p><p class="v">{100 * _five / _rated:.0f}%</p><p class="s">{_five} of {_rated}, where ratings are published.</p></div></div>'
       '<section class="block"><div class="table-wrap"><table class="stars-table"><thead><tr><th scope="col">Council area</th><th scope="col" class="n">Licensed</th><th scope="col" class="n">Dogs</th><th scope="col" class="n">Cats</th>'
       '<th scope="col" class="n">5 stars</th><th scope="col" class="n">4</th><th scope="col" class="n">3</th><th scope="col" class="n">2</th><th scope="col" class="n">1</th><th scope="col" class="n">Share at 5 stars</th><th scope="col">Source</th></tr></thead>'
       f'<tbody>{"".join(_rows)}</tbody></table></div>'
       '<p class="note" style="margin-top:.8rem">Counts are of businesses licensed for boarding cats or dogs (including home boarding and day care where the council lists them), as each register showed on the date checked. A business licensed for both counts once in each of the dogs and cats columns.</p></section>'
       f'<section class="block split"><div><h2>What the stars mean</h2><p>The rating comes from two things: how well the place meets the welfare standards, and its track record. Five stars means higher standards and a low-risk history, and earns the longest licence, three years.</p><p>A newer business often starts lower simply because it has no track record yet, so ask. <a class="textlink" href="guides/kennel-and-cattery-star-ratings.html">How star ratings work</a></p></div><div>{STARS_TABLE}</div></section>'
       '<aside class="aside"><h2>Use these figures</h2><p>You\'re welcome to use this table, with a link to this page. If you\'re a council and we\'ve misread your register, email rory@pawsfold.co.uk and we\'ll correct it the same day.</p></aside></div>')
write("kennel-cattery-star-ratings-by-council.html", page("kennel-cattery-star-ratings-by-council.html", "Kennel & Cattery Star Ratings by Council | Pawsfold",
      f"What council registers show about {len(P)} licensed kennels and catteries in {len(AREA_PAGE)} areas: who publishes star ratings, and how many hold five stars.",
      _sr, [{"@context": "https://schema.org", "@type": "Dataset", "name": "Kennel and cattery licence star ratings by council",
             "description": "Licensed animal boarding businesses and their published star ratings on council licence registers, counted by Pawsfold.",
             "url": BASE + "/kennel-cattery-star-ratings-by-council.html", "creator": {"@type": "Organization", "name": "Pawsfold"},
             "isBasedOn": [C[k]["url"] for k in AREA_PAGE], "spatialCoverage": "England"}]))

# ---------- guides ----------
G1 = f"""<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">Star ratings</li></ol></nav>
<h1>Kennel and cattery star ratings, explained</h1>
<p class="lede">Since October 2018, every business in England that boards cats or dogs needs a licence from its local council. The licence carries a star rating from one to five. Here is what the stars mean, and how to use them.</p>
<h2>Who needs a licence</h2><p>Boarding cats, boarding dogs in kennels, home boarding of dogs and dog day care are all licensed activities. The council inspects the premises before granting a licence, and again when it's renewed.</p>
<h2>How the rating is decided</h2><p>The inspector looks at two things. First, welfare standards: whether the business has minor failings, meets the minimum standards, or meets the optional higher standards. Second, risk, which is based on the business's compliance history. Only a business that meets the higher standards can get four or five stars.</p>
{STARS_TABLE}
<h2>What a low rating might mean</h2><p>A newer business is often rated as higher risk simply because it has no track record yet, so it can't get above four stars at first. A one-star rating means the inspector found minor failings. It's worth asking what they were and what has changed.</p>
<h2>Where to see the rating</h2><p>The rating is printed on the licence, and the licence should be displayed by the business. Councils are also asked to keep a list of licensed businesses and their ratings on their websites, though not every council publishes the ratings yet. Where it does, Pawsfold shows them.</p>
<h2>Can a business change its rating?</h2><p>Yes. A business can appeal within 21 days of its licence being issued, or ask for a re-inspection during the licence once it has made improvements. The re-inspection should happen within three months of the request.</p>
<p class="note">Source: Animal activity licensing process: statutory guidance for local authorities (Defra, GOV.UK). Checked {CHECKED}.</p></div>"""
write("guides/kennel-and-cattery-star-ratings.html", page("guides/kennel-and-cattery-star-ratings.html",
      "Kennel & Cattery Star Ratings Explained (1 to 5) | Pawsfold",
      "What the one to five star ratings on kennel and cattery licences mean, how councils decide them, how long each licence lasts and how to check one.",
      G1, [{"@context": "https://schema.org", "@type": "Article", "headline": "Kennel and cattery star ratings, explained", "dateModified": "2026-12-02", "author": {"@type": "Organization", "name": "Pawsfold"}}]))
MORE_Q = QUESTIONS + [
 ("Are you insured?", "Ask whether the business has insurance that covers animals in its care."),
 ("What are your opening hours for drop-off and collection?", "Many kennels and catteries close on bank holidays or Sunday afternoons. Plan your journey around them."),
 ("Can my pets share?", "Cats from the same home can often share a pen, and some kennels let dogs from one family board together. Ask before you book."),
 ("What if my pet needs medicine?", "Ask whether staff can give tablets or injections, and whether there's a charge."),
]

GUIDANCE = "https://www.gov.uk/government/publications/animal-activities-licensing-guidance-for-local-authorities"
G3 = f"""<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">Kennels or home boarding</li></ol></nav>
<h1>Kennels, home boarding or a cattery: which is right for your pet?</h1>
<p class="lede">All three need a council licence in England, but the rules they work to are different. Here is what each has to provide, and which kind of pet tends to suit which.</p>
<h2>The short answer</h2>
<ul><li><b>Choose kennels</b> if your dog is used to other dogs nearby, needs secure runs, or you want staff on site and set routines.</li>
<li><b>Choose home boarding</b> if your dog sleeps in the house, hates being alone or is unsettled by noise. Ask how many other dogs will be there.</li>
<li><b>Choose a cattery</b> if your cat copes with a new room of its own. A nervous or elderly cat may be happier at home with someone calling in.</li></ul>
<h2>What the licence makes each one do</h2>
<div class="table-wrap"><table class="stars-table"><thead><tr><th scope="col">The rule</th><th scope="col">Dog kennels</th><th scope="col">Home boarding</th><th scope="col">Catteries</th></tr></thead><tbody>
<tr><th scope="row">Animals per member of staff</th><td>25 or fewer; 15 for the higher standard</td><td>10 or fewer; 8 for the higher standard</td><td>25 or fewer; 20 for the higher standard</td></tr>
<tr><th scope="row">Exercise</th><td>At least one walk a day, or time in a secure open space</td><td>At least one walk a day</td><td>A run at least 1.8m high</td></tr>
<tr><th scope="row">Exercise for the higher standard</th><td>Two sessions a day, 20 minutes each at least</td><td>Two walks a day, 20 minutes each at least</td><td>Not applicable</td></tr>
<tr><th scope="row">Warmth where they sleep</th><td>Above 10&deg;C and below 26&deg;C</td><td>Between 10&deg;C and 26&deg;C</td><td>15&deg;C to 26&deg;C, never below 10&deg;C; 18&deg;C for the higher standard</td></tr>
<tr><th scope="row">Sharing</th><td>Only dogs from the same home, with your written consent</td><td>A room of its own to retreat to, apart from other dogs</td><td>Only cats from the same home, with your written consent</td></tr>
<tr><th scope="row">Time alone</th><td>Checked at least once between 6pm and 8am for the higher standard</td><td>Not routinely left more than 3 hours in 24</td><td>Checked no more than 3 hours apart from 8am to 6pm</td></tr>
<tr><th scope="row">Vaccinations</th><td colspan="3">An up-to-date record must be seen for every animal. For dogs, a first course must be finished at least two weeks before the stay. Some places also ask for kennel cough.</td></tr>
</tbody></table></div>
<p class="note">From Defra's <a href="{GUIDANCE}" rel="noopener">statutory guidance for councils</a> on kennel, home and cat boarding, read on 22 December 2026. It applies in England.</p>
<h2>When kennels are the better choice</h2>
<p>A licensed kennel is built for the job. There must be two secure barriers between a dog and the way out, somewhere to isolate a dog that falls ill, and a sleeping area at least twice the space the dog needs to lie flat. Newer kennels must give at least 1.9 square metres of sleeping space. If your dog is strong, a digger or an escape artist, that matters more than a sofa.</p>
<p>What to look at on the visit: how noisy it is, whether the bedding is dry, and how long each dog is really out. Four and five-star kennels must plan two sessions of at least 20 minutes a day.</p>
<h2>When home boarding is the better choice</h2>
<p>Your dog stays in someone's house, with one carer looking after ten dogs at most. The licence states the maximum number, so ask to see it and count. The carer needs your written consent before your dog is walked with others, fed next to them or shares the garden. Nobody may walk more than six at once.</p>
<p>Arrange a meeting first, with the household's own dogs there. If children live in the house, tell the carer how your dog is with them.</p>
<h2>When a cattery is the better choice</h2>
<p>A licensed cat pen has a sleeping area and a run, at least 1.8 metres high, with solid walls between neighbours so that strangers can't stare or sneeze at each other. Cats from different homes may never share. Staff must seek a vet's advice if a cat hasn't eaten for 48 hours, so tell them what normal looks like for yours.</p>
<h2>Which star rating should you look for?</h2>
<p>Three stars or more means the place met every minimum standard with a good record. Four or five means it met the higher standards in the table above. <a href="kennel-and-cattery-star-ratings.html">How the stars are worked out</a>.</p>
<h2>Questions people ask</h2>
<h3>Does a home boarder need a licence?</h3><p>Yes, if they do it as a business. The guidance leaves out people whose trading income is below the HMRC trading allowance. The licence holder's name and number must be shown on their website.</p>
<h3>Can two dogs from the same home share a kennel?</h3><p>Yes, with your written permission, which must also let the staff separate them if they fall out.</p>
<h3>Will my dog be checked at night?</h3><p>Dogs in four and five-star kennels must be checked at least once overnight, in person or by camera. Elsewhere, ask.</p>
<p><a href="../dog-kennels-sussex.html">See {len(dogs)} licensed dog boarders</a>, <a href="../catteries-sussex.html">{len(cats)} licensed catteries</a>, or <a href="questions-to-ask-before-booking-kennels.html">the questions to ask on a visit</a>.</p></div>"""
write("guides/kennels-or-home-boarding.html", page("guides/kennels-or-home-boarding.html",
      "Kennels or Home Boarding: Which Is Right for Your Dog? | Pawsfold",
      "Kennels, home boarding or a cattery? What the licence makes each one do on staffing, walks, warmth and vaccinations, and which suits which pet.",
      G3, [{"@context": "https://schema.org", "@type": "Article", "headline": "Kennels, home boarding or a cattery: which is right for your pet?", "dateModified": "2026-12-22", "author": {"@type": "Organization", "name": "Pawsfold"}}]))
GOOD = {
 "Can I see your licence?": "It's on the wall by the entrance, which is where the rules say it must be. They're also required to show the licence holder's name and number on their website.",
 "Can I look round first?": "Yes, with a time offered this week. Be wary if you're only shown the reception.",
 "What vaccinations do you need to see?": "They ask for the record itself, not your word. For dogs, a first course has to be finished at least two weeks before the stay.",
 "How are the animals exercised and checked?": "Real times. Every dog must get at least one walk or time in a secure open space each day. Higher-rated places plan two sessions of 20 minutes or more.",
 "What happens if my pet is unwell?": "A named vet, a separate place to isolate a sick animal, and a plan for reaching you. For a cat that hasn't eaten in 48 hours, they must seek a vet's advice.",
 "Can I bring their own food and bedding?": "Yes, labelled. If you bring toys, a cattery must keep them in your cat's pen and give them back.",
 "Are you insured?": "They name the insurer without having to look it up.",
 "What are your opening hours for drop-off and collection?": "Written hours, including bank holidays, and what a late collection costs.",
 "Can my pets share?": "Only if they come from the same home, with your written consent. Animals from different homes should never share a unit.",
 "What if my pet needs medicine?": "They ask for the dose in writing and tell you who gives it. Acorn Cattery in West Sussex, for example, says it gives medication at no extra charge.",
}
G2 = (f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">Questions to ask</li></ol></nav>'
      f'<h1>Questions to ask a kennel or cattery before you book</h1><p class="lede">A short visit and a few questions tell you more than any review. Here is what to ask, and why.</p>'
      + "<!--photo:dog:wide-->" + "".join(f"<h2>{e(q)}</h2><p>{e(a)}</p><p><b>A good answer:</b> {e(GOOD[q])}</p>" for q, a in MORE_Q) +
      '<h2>Which places can you rule out?</h2><ul><li>No licence on show, or a licence for a different activity from the one you want.</li><li>More animals than the number printed on the licence.</li><li>No interest in your vaccination record.</li><li>You can\'t see where your pet will sleep.</li></ul>'
      f'<p class="note">The rules quoted here come from Defra\'s <a href="{GUIDANCE}" rel="noopener">statutory guidance for councils</a>, read on 22 December 2026.</p>'
      '<h2>What will it cost?</h2><p>About ' + PP.near(PP.rng("dog")[1]) + ' a day for a dog and ' + PP.near(PP.rng("cat")[1]) + ' for a cat, going by the price lists we\'ve read. See <a href="kennel-prices.html">kennel prices</a> and <a href="cattery-prices.html">cattery prices</a>, and <a href="vaccinations-for-kennels-and-catteries.html">which vaccinations they\'ll ask for</a>.</p>'
      '<h2>When to book</h2><p>The best kennels and catteries fill up early for Easter, the summer holidays and Christmas. If you know your dates, book a visit as soon as you can.</p></div>')
write("guides/questions-to-ask-before-booking-kennels.html", page("guides/questions-to-ask-before-booking-kennels.html",
      "10 Questions to Ask a Kennel or Cattery Before You Book | Pawsfold",
      "What to ask a kennel or cattery before you book: the licence, a visit, vaccinations, exercise, vets, food and medicine.", G2, [faq_ld(MORE_Q)]))
_n = PP.word
for _p, _t, _d, _b, _c, _h in (
    ("guides/cattery-prices.html", f"Cattery Prices UK: What {PP.rng('cat')[3]} Licensed Catteries Charge", f"Cat boarding costs from {PP.gbp(PP.rng('cat')[0])} to {PP.gbp(PP.rng('cat')[2])} a day. Compare {PP.rng('cat')[3]} licensed catteries' prices for one cat or two, with deposits, minimum stays and Christmas rates.", PP.cattery(), "Cattery prices", "How much does a cattery cost?"),
    ("guides/kennel-prices.html", f"Dog Kennel Prices UK: {PP.rng('dog')[3]} Licensed Kennels Compared", f"Dog boarding costs from {PP.gbp(PP.rng('dog')[0])} to {PP.gbp(PP.rng('dog')[2])} a day. Compare {PP.rng('dog')[3]} licensed kennels' prices, by the day or the night, for one dog or two, with Christmas rates.", PP.kennel(), "Kennel prices", "How much do dog kennels cost?"),
    ("guides/vaccinations-for-kennels-and-catteries.html", "Vaccinations for Kennels and Catteries: What You Need", "Which vaccinations dogs and cats need before boarding in England, whether kennel cough is required, and how long before the stay, from licensed kennels.", PP.vaccines(), "Vaccinations", "What vaccinations does your pet need for kennels or a cattery?"),
    ("guides/long-stay-cat-boarding.html", "Long-Stay Cat Boarding: What a Month Costs, and Discounts", "Can you board a cat for a month or longer? What 30 days cost, the catteries that give a long-stay discount, and what the rules say after three weeks.", PP.longstay(), "Long stays for cats", "Can you board a cat for a month or longer?"),
    ("guides/dog-day-care-prices.html", f"Dog Day Care Prices: {len(PP.DC['places'])} Day Cares in England Compared", f"Dog day care costs about £30 a day. See what {len(PP.DC['places'])} named day cares in England charge for a full day, a half day and two dogs, region by region.", PP.daycare(), "Dog day care prices", "How much does dog day care cost?"),
    ("guides/rabbit-and-guinea-pig-boarding.html", f"Rabbit and Guinea Pig Boarding: Prices at {len(PP.SP['places'])} UK Places", f"What rabbit and guinea pig boarding costs at {PP.word(len(PP.SP['places']))} places, for one pet or two, with their vaccine rules, bank holiday charges and how much room you get.", PP.small(), "Rabbits and guinea pigs", "Rabbit and guinea pig boarding: who takes them and what it costs")):
    write(_p, page(_p, _t, _d, _b, PP.ld(BASE, _p, _c, _h)))
GL = [("What it costs", [("kennel-prices.html", "How much do dog kennels cost?", f"{PP.cap(_n(PP.rng('dog')[3]))} licensed kennels compared, by the day and by the night, with Christmas rates."),
                         ("cattery-prices.html", "How much does a cattery cost?", f"{PP.cap(_n(PP.rng('cat')[3]))} licensed catteries compared, with deposits, minimum stays and extras."),
                         ("dog-day-care-prices.html", "How much does dog day care cost?", f"{len(PP.DC['places'])} day cares' prices by region, for a full day, a half day and two dogs."),
                         ("long-stay-cat-boarding.html", "Can you board a cat for a month or longer?", "What 30 days cost, who gives a discount, and the rules after three weeks."),
                         ("rabbit-and-guinea-pig-boarding.html", "Rabbit and guinea pig boarding", f"{PP.cap(_n(len(PP.SP['places'])))} places' prices for one or two, their vaccine rules, and how much room you get.")]),
      ("Before you book", [("vaccinations-for-kennels-and-catteries.html", "What vaccinations does your pet need?", "What the law asks for, and which kennels insist on kennel cough."),
                           ("questions-to-ask-before-booking-kennels.html", "Questions to ask a kennel or cattery", "Ten questions, and what a good answer sounds like."),
                           ("kennels-or-home-boarding.html", "Kennels, home boarding or a cattery: which is right?", "What each has to provide, and which pets suit which.")]),
      ("Licences and stars", [("kennel-and-cattery-star-ratings.html", "Kennel and cattery star ratings, explained", "How an inspector decides, and what a low rating can mean."),
                              ("../kennel-cattery-star-ratings-by-council.html", "Star ratings, council by council", f"What {len(AREA_PAGE)} councils' registers show, and which of them publish the stars.")])]
write("guides/index.html", page("guides/index.html", "Kennel and Cattery Guides: Prices, Vaccinations, Licences", "What kennels and catteries cost, which vaccinations your pet needs, long stays, questions to ask before you book, and what the council star ratings mean.",
      '<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li aria-current="page">Guides</li></ol></nav><h1>Guides to kennels and catteries</h1><p class="lede">Prices and rules from licensed kennels\' and catteries\' own websites, and what the law asks of them. Each guide says where its facts came from and the day we read them.</p>'
      + "".join(f'<h2>{e(h)}</h2><ul class="guide-list">' + "".join(f'<li><a href="{u}">{e(n)}</a><p>{e(d)}</p></li>' for u, n, d in L) + '</ul>' for h, L in GL) + '</div>'))

# ---------- about, business form, privacy, thanks, 404 ----------
srcs = "".join(f'<li><a href="{e(c["url"])}" rel="noopener">{e(c["name"])}</a></li>' for c in C.values())
write("about.html", page("about.html", "How We Check | Pawsfold", "How Pawsfold checks kennels and catteries against council licence registers, where the prices come from, and how to correct something.",
      f'<div class="wrap prose"><h1>How we check</h1><p class="lede">Pawsfold only lists businesses that appear on their council\'s register of licensed animal businesses.</p>'
      f'<h2>Where the information comes from</h2><p>Names, what each business is licensed for, and star ratings come from the council\'s published register, on the date shown. Anything else, like opening hours or prices, comes only from the business itself.</p><p>Registers we use:</p><ul>{srcs}</ul>'
      f'<h2>Prices</h2><p>A price on Pawsfold is one the business publishes on its own website, with the day we read it. So far that\'s {PP.word(PP.rng("cat")[3])} catteries, {PP.word(PP.rng("dog")[3])} kennels and {len(PP.DC["places"])} dog day cares. We don\'t estimate, and we leave a gap where a business doesn\'t publish a price. The day care and small pet guides also name places whose licence we haven\'t checked, and say so. <a href="guides/index.html">The price guides</a>.</p>'
      '<h2>What we never do</h2><ul><li>We never publish anyone\'s home address. Many dog boarders work from home, so we show only the town or council area.</li><li>We never guess a star rating. If the council doesn\'t publish it, we say so.</li><li>No business can pay to change what we say about it.</li></ul>'
      '<h2>Something wrong?</h2><p>If anything here is out of date, email rory@pawsfold.co.uk and we\'ll correct it.</p></div>'))
write("list-your-business.html", page("list-your-business.html", "List Your Kennel or Cattery Free | Pawsfold",
      "Licensed kennels, catteries and dog boarders can add their details to Pawsfold free. What you get, what we check and how to send them.",
      '<div class="wrap prose"><h1>List your kennel or cattery, free</h1><p class="lede">If you hold a council licence for boarding cats or dogs, you\'re welcome on Pawsfold. It costs nothing.</p>'
      '<h2>What you get</h2><ul><li>Your own page, with your licence, star rating, opening hours and what you offer.</li><li>A place on your council area\'s page and in the lists of kennels or catteries.</li><li>Your prices in our <a href="guides/kennel-prices.html">kennel</a> or <a href="guides/cattery-prices.html">cattery</a> price guide, if you publish them.</li><li>A link to your website.</li></ul>'
      '<h2>What we check</h2><p>We find you on your council\'s licence register before we list you, and put the date on your page. We never show a home address: if you board dogs at home, we show only the town or council area. If you\'re already listed and something is out of date, use the same form.</p>'
      '<h2>Send us your details</h2><form class="form" name="business-listing" method="POST" action="thanks.html" data-netlify="true" netlify-honeypot="company"><input type="hidden" name="form-name" value="business-listing">'
      '<p class="hp"><label>Leave this empty <input name="company" tabindex="-1" autocomplete="off"></label></p>'
      '<label for="b">Business name</label><input id="b" name="business" required><label for="n">Your name</label><input id="n" name="name" required autocomplete="name">'
      '<label for="em">Email</label><input id="em" name="email" type="email" required autocomplete="email"><label for="w">Website</label><input id="w" name="website" type="url" placeholder="https://">'
      '<label for="c">Licensing council</label><input id="c" name="council"><label for="m">Anything else (star rating, what you offer)</label><textarea id="m" name="message" rows="4"></textarea>'
      '<button class="btn primary" type="submit">Send</button><p class="fine">We use these details only to list your business. <a href="privacy.html">Privacy notice</a></p></form></div>'))
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from legal import privacy_html, terms_html, SITES as _LS
_L = dict(_LS["pawsfold"])
write("privacy.html", page("privacy.html", "Privacy Notice | Pawsfold", "What personal information Pawsfold collects, why, how long we keep it, and your rights.",
      '<div class="wrap prose">' + privacy_html(**{**_L, "extra": _L.get("extra_privacy", "")}) + '</div>'))
write("terms.html", page("terms.html", "Terms of Use | Pawsfold", "The terms for using Pawsfold, including how listings work and what to do if something is wrong.",
      '<div class="wrap prose">' + terms_html(**{**_L, "extra": _L.get("extra_terms", "")}) + '</div>'))
write("thanks.html", page("thanks.html", "Thank You | Pawsfold", "Thanks for getting in touch.", '<div class="wrap prose"><h1>Thank you</h1><p class="lede">We\'ve got your details and will be in touch soon.</p><p><a class="textlink" href="./">Back to Pawsfold</a></p></div>', index=False))
write("404.html", page("404.html", "Page Not Found | Pawsfold", "This page doesn't exist.", '<div class="wrap prose"><h1>We can\'t find that page</h1><p><a class="textlink" href="/">Go to the Pawsfold homepage</a></p><p>Or go straight to <a class="textlink" href="/dog-kennels-sussex.html">licensed kennels</a>, <a class="textlink" href="/catteries-sussex.html">licensed catteries</a> or <a class="textlink" href="/guides/">the guides</a>.</p></div>', index=False))


# ---------- one page per business ----------
for p in P:
    c = C[p["council"]]; a = c["area"]
    where = ", ".join(x for x in (p["place"], a) if x)
    if p["stars"]:
        lic_rating = f'<div><dt>Star rating</dt><dd>{stars(p["stars"])} {p["stars"]} out of 5, published by the council</dd></div>'
    elif p.get("stated_stars"):
        lic_rating = f'<div><dt>Star rating</dt><dd>{stars(p["stated_stars"])} The business says {p["stated_stars"]} out of 5. The council doesn\'t publish ratings, so ask to see the licence.</dd></div>'
    else:
        lic_rating = '<div><dt>Star rating</dt><dd>Not published by the council. Ask to see the licence: the rating is printed on it.</dd></div>'
    acts = {"cats": "Boarding for cats", "dogs": "Boarding for dogs", "both": "Boarding for cats and dogs"}[p["kind"]]
    says = ""
    if p.get("says"):
        says = (f'<section class="says"><h2>What {e(p["name"])} says</h2><ul>' + "".join(f"<li>{e(x)}</li>" for x in p["says"]) +
                f'</ul><p class="src">From its own website, <a href="{e(p["website"])}" rel="noopener">{e(p["website"].split("//")[1].rstrip("/"))}</a>, read on {p.get("says_checked", CHECKED)}.</p></section>')
    else:
        says = f'<p class="note">Run {e(p["name"])}? <a href="../list-your-business.html">Send us your details</a> and we\'ll add them to this page.</p>'
    near = [q for q in P if q["council"] == p["council"] and q["slug"] != p["slug"] and (q["kind"] == p["kind"] or "both" in (q["kind"], p["kind"]))][:6]
    body = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="../{AREA_PAGE[p["council"]]}">{e(a)}</a></li><li aria-current="page">{e(p["name"])}</li></ol></nav>'
            f'<div class="biz"><div class="biz-main"><span class="kind kind-{p["kind"]}">{KIND[p["kind"]]}</span><h1>{e(p["name"])}</h1><p class="lede">{e(where)}</p>{says}{PP.biz_block(p["slug"])}'
            f'<p class="note" style="margin-top:1.4rem">Before you book any kennel or cattery: ask to see the licence and look round first. <a href="../guides/questions-to-ask-before-booking-kennels.html">The questions to ask</a>.</p></div>'
            f'<aside class="licence lic-side"><p class="licence-head">Council licence</p><dl><div><dt>Licensed by</dt><dd>{e(c["name"])}</dd></div><div><dt>Activity</dt><dd>{acts}</dd></div>{lic_rating}<div><dt>Checked</dt><dd>{CK(p["council"])}, on the <a href="{e(c["url"])}" rel="noopener">council\'s register</a></dd></div></dl></aside></div>'
            + (f'<section class="block"><h2>Other licensed options in {e(a)}</h2>' + listing(near, "../", False) + '</section>' if near else "") + '</div>')
    _v = PP.PR.get(p["slug"], {}); _pl = (p["place"] or a).split(",")[0]; _nm = p["name"]
    _pr = " and ".join(f'{PP.low(PP.one_txt(_v[q])).split(",")[0].split(" (")[0]} for a {w}' for q, w in (("dog", "dog"), ("cat", "cat")) if q in _v)
    def _px(q): t = q.get("txt", ""); return ("from " if q.get("frm") or "max" in q or re.search(r"^From |, £| to £|depending", t) else "") + PP.gbp(q["one"])   # the price goes in the title
    _dg, _ct, _cr = _v.get("dog"), _v.get("cat"), PP.CARE.get(p["slug"]); _un = "a Night" if _v.get("days") == "night" else "a Day"
    if _dg and _ct: _pt = [f"Dogs {_px(_dg)}, Cats {_px(_ct)} {_un}", f"{_px(_dg)} Dogs, {_px(_ct)} Cats"]
    elif _dg or _ct: _pt = [f"{PP.cap(_px(_dg or _ct))} {_un}, Hours & Licence", f"{PP.cap(_px(_dg or _ct))} {_un} & Licence", f"{PP.cap(_px(_dg or _ct))} {_un}"]
    elif _cr: _pt = [f"Day Care {'from ' if _cr.get('from') else ''}{PP.gbp(_cr['full'])} & Licence", f"Day Care {PP.gbp(_cr['full'])}"]
    else: _pt = [f"{p['stars']}-Star Council Licence & Facts", f"{p['stars']}-Star Council Licence"] if p["stars"] and p.get("says") else []
    if _cr and not _pr: _pr = f"day care {PP.low(PP.care_txt(_cr)).split('. ')[0]}"
    _ti = [f"{_nm}, {_pl}: {x}" for x in _pt] + [f"{_nm}: {x}" for x in _pt] + [f"{_nm}: Prices and Licence", _nm] if _pt else [f"{_nm}, {_pl}: Licence & Star Rating", f"{_nm}: Licence & Star Rating", f"{_nm}: Council Licence", _nm]
    if _pl in _nm: _ti = _ti[1:]
    _de = ([f"{_nm}, {where}: {_pr}. Opening hours, deposits, vaccination rules and its council licence, from its own website.", f"{_nm}: {_pr}. Opening hours, deposits, rules and its council licence, from its own website.", f"{_nm}: prices, opening hours, rules and council licence, from its own website and the council's register."] if _pr else
           [f"{_nm} in {where}: council licence for {acts.lower()}, star rating, what it offers and what to ask before you book.", f"{_nm}: council licence for {acts.lower()}, star rating and what to ask before you book.", f"{_nm}: council licence, star rating and what to ask."])
    write(f"kennels/{p['slug']}.html", page(f"kennels/{p['slug']}.html", next(q for q in _ti if len(q) <= 62 or q == _nm), next((q for q in _de if len(q) <= 160), _de[-1]), body,
          [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "Pawsfold", "item": BASE + "/"},
             {"@type": "ListItem", "position": 2, "name": a, "item": BASE + "/" + AREA_PAGE[p["council"]]},
             {"@type": "ListItem", "position": 3, "name": p["name"]}]}], index=bool(p.get("says"))))


# ---------- UK what's on, puppy yoga, workplace puppy days (national from 13 Dec 2026) ----------
import datetime
TODAY = datetime.date.today()
EV = json.load(open(os.path.join(ROOT, "data", "events.json"), encoding="utf-8"))["events"]
AC = json.load(open(os.path.join(ROOT, "data", "activities.json"), encoding="utf-8"))["providers"]
EVK = {"show": "Dog show", "fun-day": "Fun day", "puppy-yoga": "Puppy yoga", "training": "Training", "walk": "Group walk", "workplace": "Workplace", "other": "Event"}
CITIES = {"london": "London", "manchester": "Manchester", "birmingham": "Birmingham", "leeds": "Leeds", "liverpool": "Liverpool", "glasgow": "Glasgow",
          "edinburgh": "Edinburgh", "bristol": "Bristol", "brighton": "Brighton", "nottingham": "Nottingham", "sheffield": "Sheffield", "cardiff": "Cardiff",
          "newcastle": "Newcastle", "kent": "Kent", "essex": "Essex"}
live = sorted([x for x in EV if datetime.date.fromisoformat(x["end"]) >= TODAY], key=lambda x: (x["start"], x["title"]))
for sub in ("events", "puppy-yoga"):
    dd = os.path.join(SITE, sub); os.makedirs(dd, exist_ok=True)
    for f in os.listdir(dd):
        if f.endswith(".html"): os.remove(os.path.join(dd, f))
for old in ("puppy-yoga-sussex.html", "puppy-therapy-for-workplaces-sussex.html"):
    if os.path.exists(os.path.join(SITE, old)): os.remove(os.path.join(SITE, old))
def ev_row(x, up=""):
    return (f'<li class="reg-row"><a class="reg-name" href="{e(x["url"])}" rel="noopener">{e(x["title"])}</a>'
            f'<span class="reg-where">{e(x["venue"])}<small>{e(x["town"])}</small></span><span class="kind">{e(EVK.get(x["kind"], "Event"))}</span>'
            f'<span class="reg-rating"><span class="r-note">{e(x["when"])}</span></span></li>')
for x in live:
    ld = {"@context": "https://schema.org", "@type": "Event", "name": x["title"], "startDate": x["start"], "endDate": x["end"],
          "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
          "location": {"@type": "Place", "name": x["venue"], "address": {"@type": "PostalAddress", "addressLocality": x["town"], "addressRegion": x.get("county", ""), "addressCountry": "GB"}},
          "description": x["text"], "url": f"{BASE}/events/{x['slug']}.html", "organizer": {"@type": "Organization", "name": x["venue"], "url": x["url"]}}
    body = (f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="../whats-on.html">Dog events</a></li><li aria-current="page">{e(x["title"])}</li></ol></nav>'
            f'<span class="kind">{e(EVK.get(x["kind"], "Event"))}</span><h1>{e(x["title"])}</h1><p class="lede">{e(x["when"])}, {e(x["venue"])}, {e(x["town"])}</p><p>{e(x["text"])}</p>'
            f'<p><a class="btn primary" href="{e(x["url"])}" rel="noopener">Details and tickets from the organiser</a></p>'
            f'<p class="note">From the organiser\'s own website, checked {e(x["checked"])}. Dates can change, so check with them before you go.</p>'
            f'<h2>More dog events</h2><p>See <a href="../whats-on.html">all upcoming dog events in the UK</a>. If your dog or cat is staying behind while you travel, see <a href="../dog-kennels-sussex.html">licensed kennels</a> and <a href="../catteries-sussex.html">catteries</a>.</p></div>')
    if False: write(f"events/{x['slug']}.html", page(f"events/{x['slug']}.html", f"{x['title']} ({datetime.date.fromisoformat(x['start']):%-d %b %Y}), {x['town']} | Pawsfold"[:65],
          f"{x['title']} at {x['venue']}, {x['town']}: {x['when']}. {x['text']}"[:158], body, [ld]))
months = {}
for x in live: months.setdefault(datetime.date.fromisoformat(x["start"]).strftime("%B %Y"), []).append(x)
wo = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">Dog events</li></ol></nav>'
      f'<header class="page-head"><h1>Dog events in the UK</h1><p class="lede">Dog shows, fun dog shows, dog festivals and group walks across the UK, taken from each organiser\'s own website and updated every weekday. {len(live)} coming up.</p></header>'
      + ("".join(f'<section class="block"><h2>{e(m)}</h2><div class="register"><ol class="reg-list">' + "".join(ev_row(x) for x in xs) + '</ol></div></section>' for m, xs in months.items())
         if live else '<p>New events are added every weekday. Check back soon.</p>')
      + '<aside class="aside"><h2>Run a dog event?</h2><p>Dog shows, fun days, training days and charity walks anywhere in the UK can be listed free. <a class="textlink" href="list-your-business.html">Send us the details</a>.</p>'
      '<p>Also see <a class="textlink" href="puppy-yoga.html">puppy yoga in the UK</a> and <a class="textlink" href="puppy-therapy-for-workplaces.html">puppy therapy for workplaces</a>.</p></aside></div>')
write("whats-on.html", page("whats-on.html", "Dog Events in the UK: Dog Shows, Fun Days & Festivals | Pawsfold",
      f"{len(live)} upcoming dog events in the UK: dog shows, fun dog shows, dog festivals and walks, from organisers' own websites and updated every weekday.", wo,
      [{"@context": "https://schema.org", "@type": "ItemList", "name": "Dog events in the UK", "itemListElement": [
          {"@type": "ListItem", "position": i + 1, "url": x["url"], "name": x["title"]} for i, x in enumerate(live)]}]))

PY_Q = [("Is puppy yoga ethical?", "It depends on how it's run. The RSPCA and The Kennel Club have raised serious concerns about puppies being tired, handled too much or kept from water and sleep, and Italy banned puppy yoga in 2024. If you go, choose a licensed provider and use the questions below."),
        ("Does a puppy yoga business need a licence?", "In England, a business that keeps or trains animals for exhibition, including to a paying audience, needs a licence from its council. Ask which council licensed them and check its register."),
        ("How old are the puppies, and are they vaccinated?", "Ask the minimum age, whether every puppy has had its vaccinations, and whether a vet has checked them."),
        ("How long do the puppies work, and when do they rest?", "Good sessions are short, with a quiet space where puppies can sleep undisturbed and water always available."),
        ("Where do the puppies come from?", "Ask whether they come from a licensed breeder or a rescue, and what happens to them after the session."),
        ("How many people and puppies are in each class?", "Smaller groups are calmer for the puppies and for you.")]
def lic_line(a):
    L = a["licence"]
    if L["how"] == "register":
        return f'Licence confirmed on {e(L["council"])}\'s public register.'
    return 'Says it is licensed' + (f' (licence number {e(L["number"])})' if L.get("number") else "") + (f' by {e(L["council"])}' if L.get("council") else "") + '. Ask to see the licence before you book.'
def prov(a, up=""):
    return (f'<article class="card"><div class="card-top"><h3>{e(a["name"])}</h3><span class="kind">{ {"puppy-yoga": "Puppy yoga", "puppy-therapy": "Puppy therapy", "both": "Puppy yoga and therapy"}[a["kind"]] }</span></div>'
            f'<p class="where">{e(", ".join(a.get("towns", [])) or ("Comes to workplaces" if a.get("workplace") else "UK"))}</p>'
            + "".join(f"<p>{e(t)}</p>" for t in a.get("says", [])[:3]) +
            f'<p class="src">{lic_line(a)} From <a href="{e(a["website"])}" rel="noopener">its own website</a>, checked {e(a["checked"])}.</p></article>')
pys = [a for a in AC if a["kind"] in ("puppy-yoga", "both")]
work = [a for a in AC if a.get("workplace")]
city_has = {c: [a for a in pys if c in a.get("cities", [])] for c in CITIES}
live_cities = [c for c in CITIES if city_has[c]]
def city_page(c):
    name = CITIES[c]; ps = city_has[c]
    body = (f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="../puppy-yoga.html">Puppy yoga</a></li><li aria-current="page">{e(name)}</li></ol></nav>'
            f'<h1>Puppy yoga in {e(name)}</h1><p class="lede">Puppy yoga providers running sessions in {e(name)}, with what each says about its licence and the welfare questions to ask before you book.</p>'
            f'<h2>Providers in {e(name)}</h2><div class="cards">' + "".join(prov(a, "../") for a in ps) + '</div>'
            + '<h2>Before you book</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(t)}</p>" for q, t in PY_Q[1:5])
            + '<p>See <a href="../puppy-yoga.html">puppy yoga across the UK</a>, or <a href="../puppy-therapy-for-workplaces.html">puppy therapy for your workplace</a>.</p></div>')
    write(f"puppy-yoga/{c}.html", page(f"puppy-yoga/{c}.html", f"Puppy Yoga {name}: Licensed Providers & What to Ask | Pawsfold"[:65],
          f"Puppy yoga in {name}: providers running sessions in {name}, what each says about its licence, and the welfare questions to ask before you book."[:158], body, [faq_ld(PY_Q[1:5])], index=False))
for c in live_cities: city_page(c)
py_ev = [x for x in live if x["kind"] == "puppy-yoga"]
pyb = (f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">Puppy yoga</li></ol></nav>'
       '<h1>Puppy yoga in the UK</h1><p class="lede">Gentle yoga with puppies wandering between the mats. We list only providers that are licensed, or say on their own website that they are, and we put the puppies\' welfare first: here is what to check before you book.</p>'
       + ('<h2>Puppy yoga by city</h2><ul class="guide-list">' + "".join(f'<li><a href="puppy-yoga/{c}.html">Puppy yoga in {e(CITIES[c])}</a></li>' for c in live_cities) + '</ul>' if live_cities else "")
       + (f'<h2>Providers we\'ve checked</h2><div class="cards">' + "".join(prov(a) for a in pys) + '</div>' if pys else "")
       + '<p>Run puppy yoga? <a href="list-your-business.html">Tell us which council licenses you</a> and we\'ll list you free, once we\'ve found your licence.</p>'
       + (f'<h2>Upcoming puppy yoga sessions</h2><div class="register"><ol class="reg-list">' + "".join(ev_row(x) for x in py_ev) + '</ol></div>' if py_ev else "")
       + '<h2>Is puppy yoga ethical? What to ask before you book</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(t)}</p>" for q, t in PY_Q)
       + '<h2>Bringing puppies to your workplace</h2><p>Some licensed providers run sessions at offices as a wellbeing event. See <a href="puppy-therapy-for-workplaces.html">puppy therapy for workplaces</a>.</p>'
       + '<h2>More for dog owners</h2><ul><li><a href="whats-on.html">Dog events in the UK</a></li><li><a href="dog-kennels-sussex.html">Licensed dog kennels</a></li><li><a href="catteries-sussex.html">Licensed catteries</a></li></ul></div>')
write("puppy-yoga.html", page("puppy-yoga.html", "Puppy Yoga UK: Licensed Providers & Is It Ethical? | Pawsfold",
      "Puppy yoga across the UK: providers by city, what each says about its licence, and the welfare questions to ask before you book. Is puppy yoga ethical?", pyb, [faq_ld(PY_Q)]))
WK_Q = [("What happens at a workplace puppy session?", "A provider brings a small litter of puppies to your office, sets up a safe pen, and staff book short slots to sit with them. Some providers add a gentle yoga class."),
        ("How much space do we need?", "A clear, quiet meeting room or event space with an easy-to-clean floor. The provider will confirm what they need."),
        ("Does the provider need a licence?", "In England, businesses that take animals to events usually need a council licence for keeping or training animals for exhibition. Ask to see it, and check they are insured."),
        ("How do we look after the puppies' welfare?", "Ask about session length, rest breaks, the puppies' age and vaccinations, and keep the room calm. A good provider will set limits and stick to them."),
        ("How far ahead should we book?", "Popular dates such as Mental Health Awareness Week in May and the run-up to Christmas go early. A few weeks ahead is sensible.")]
wkb = (f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">Puppy therapy for workplaces</li></ol></nav>'
       '<h1>Puppy therapy and puppy yoga for workplaces</h1><p class="lede">A puppy session is one of the easiest wellbeing events to run in an office anywhere in the UK: staff book a short slot, step away from their desks and come back smiling. Here is how it works, what to check, and providers who come to you.</p>'
       + (f'<h2>Providers who come to your workplace</h2><div class="cards">' + "".join(prov(a) for a in work) + '</div>' if work else
          '<h2>Providers who come to your workplace</h2><p>Tell us your town below and we\'ll reply with licensed providers who cover it.</p>')
       + '<h2>Planning a session for your team?</h2><p>Tell us your town, rough date and team size, and we\'ll reply with licensed providers who cover your area.</p>'
       '<form class="form" name="workplace-enquiry" method="POST" action="thanks.html" data-netlify="true" netlify-honeypot="company"><input type="hidden" name="form-name" value="workplace-enquiry">'
       '<p class="hp"><label>Leave this empty <input name="company" tabindex="-1" autocomplete="off"></label></p>'
       '<label for="org">Organisation</label><input id="org" name="organisation" required><label for="wn">Your name</label><input id="wn" name="name" required autocomplete="name">'
       '<label for="we">Work email</label><input id="we" name="email" type="email" required autocomplete="email"><label for="wt">Town or city</label><input id="wt" name="town" required>'
       '<label for="wd">Rough date</label><input id="wd" name="date"><label for="ws">How many people</label><input id="ws" name="team_size">'
       '<label for="wm">Anything else</label><textarea id="wm" name="message" rows="3"></textarea>'
       '<button class="btn primary" type="submit">Send</button><p class="fine">We use these details only to reply about your event. <a href="privacy.html">Privacy notice</a></p></form>'
       + '<h2>Common questions</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(t)}</p>" for q, t in WK_Q)
       + '<p>For public classes, see <a href="puppy-yoga.html">puppy yoga in the UK</a>.</p></div>')
write("puppy-therapy-for-workplaces.html", page("puppy-therapy-for-workplaces.html", "Puppy Therapy for Workplaces: Office Puppy Days UK | Pawsfold",
      "Puppy therapy and puppy yoga for offices and teams across the UK: how a workplace session works, what to check, and licensed providers who come to you.", wkb, [faq_ld(WK_Q)]))
write("_redirects", "/events/* /whats-on.html 301\n/puppy-yoga-sussex.html /puppy-yoga.html 301\n/puppy-yoga-sussex /puppy-yoga.html 301\n/puppy-therapy-for-workplaces-sussex.html /puppy-therapy-for-workplaces.html 301\n/puppy-therapy-for-workplaces-sussex /puppy-therapy-for-workplaces.html 301\n")
EXTRA_URLS = ["whats-on.html", "puppy-yoga.html", "puppy-therapy-for-workplaces.html"] + [f"puppy-yoga/{c}.html" for c in live_cities] + [f"events/{x['slug']}.html" for x in live]

# ---------- sitemap, robots ----------
urls = [("" if u == "index.html" else u.replace("guides/index.html", "guides/")) for u in INDEXED if u not in ("privacy.html", "terms.html", "thanks.html", "404.html")]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
      "".join(f"<url><loc>{BASE}/{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print(f"built: {len(P)} businesses, {len(cats)} cat, {len(dogs)} dog; {len(INDEXED)} indexed pages")
