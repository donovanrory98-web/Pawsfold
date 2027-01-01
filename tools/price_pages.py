"""Price, vaccination and long-stay guides, and the price blocks on council, business and home pages.
Everything comes from data/prices.json (read on each business's own website) and Defra's statutory guidance.
To change a price: edit the JSON, change "checked", run python3 tools/build.py. Medians and ranges work themselves out."""
import html, json, os, re, statistics as st
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8")); PR = J["places"]; CHECKED = J["checked"]
e = lambda s: html.escape(str(s), quote=True)
NUM = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
word = lambda n: NUM[n] if n < len(NUM) else (("twenty-" + NUM[n - 20]) if 20 < n < 30 else str(n))
gbp = lambda n: f"£{n:,.0f}" if abs(n - round(n)) < .005 else f"£{n:,.2f}"
cap = lambda s: s[:1].upper() + s[1:]
B = {}  # slug -> business from build.py
G = "https://www.gov.uk/government/publications/animal-activities-licensing-guidance-for-local-authorities/"
CATG = G + "cat-boarding-licensing-statutory-guidance-for-local-authorities"; DOGG = G + "dog-kennel-boarding-licensing-statutory-guidance-for-local-authorities"
SP = json.load(open(os.path.join(ROOT, "data", "small_pets.json"), encoding="utf-8"))  # rabbits and guinea pigs
DC = json.load(open(os.path.join(ROOT, "data", "day_care.json"), encoding="utf-8")); CARE = {p["slug"]: p for p in DC["places"] if p.get("slug")}  # dog day care
def setup(places, councils): B.update({p["slug"]: p for p in places}); B["_c"] = councils
def rows(k): return sorted(((s, v[k], v) for s, v in PR.items() if k in v), key=lambda x: (x[1]["one"], B[x[0]]["name"]))
def low(x): return x[:1].lower() + x[1:] if x.startswith(('From ', 'Up ')) else x
def one_txt(q): return cap(q.get("txt") or (("from " if q.get("frm") else "") + gbp(q["one"])))
def two_txt(q): return cap(q.get("txt2") or (gbp(q["two"]) if "two" in q else ""))
def rng(k, f="one"):
    v = [q[f] for _, q, _ in rows(k) if f in q]; return min(v), st.median(v), max(v), len(v)
near = lambda n: f"£{round(n)}"
def link(s, up="../"): return f'<a href="{up}kennels/{s}.html">{e(B[s]["name"])}</a>'
def where(s):
    p = B[s]; a = B["_c"][p["council"]]["area"]; return e(", ".join(x for x in (p["place"], a) if x and x != p["name"]))
def star(s):
    p = B[s]
    if p["stars"]: return f'{p["stars"]} of 5'
    if p.get("stated_stars"): return f'{p["stated_stars"]} of 5, it says'
    return "Ask"
def names(ss, up="../"):
    a = [link(s, up) for s in ss]; return a[0] if len(a) == 1 else ", ".join(a[:-1]) + " and " + a[-1]
def table(k, what, up="../"):
    body = "".join(f'<tr><th scope="row">{link(s, up)}<small>{where(s)}</small></th><td data-l="One {what}">{e(one_txt(q))}</td><td data-l="Two sharing"{"" if two_txt(q) else " class=" + chr(34) + "none" + chr(34)}>{e(two_txt(q)) or "&ndash;"}</td><td data-l="Council stars">{e(star(s))}</td></tr>' for s, q, _ in rows(k))
    return (f'<div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Where</th><th scope="col">One {what}, a day</th><th scope="col">Two sharing</th><th scope="col">Council stars</th></tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="note">Read on each one\'s own website on {CHECKED}; Hammerpond\'s' + (" and Acorn's" if k == "cat" else "") + ' on 13 December. A dash means it doesn\'t publish that price. "Ask" means the council doesn\'t publish star ratings: the rating is printed on the licence.</p>')
def stay(k, days):
    lo, mid, hi, _ = rng(k)
    return ('<div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Length of stay</th><th scope="col">At the cheapest</th><th scope="col">In the middle</th><th scope="col">At the dearest</th></tr></thead><tbody>'
            + "".join(f'<tr><th scope="row">{t}</th><td data-l="At the cheapest">{gbp(lo * d)}</td><td data-l="In the middle"><b>{gbp(mid * d)}</b></td><td data-l="At the dearest">{gbp(hi * d)}</td></tr>' for t, d in days) + '</tbody></table></div>')
def by_star(k):
    out = {}
    for s, q, _ in rows(k):
        if B[s]["stars"]: out.setdefault(B[s]["stars"], []).append(q["one"])
    return {n: (min(v), st.median(v), max(v), len(v)) for n, v in out.items()}
def rule(field, k): return [(s, PR[s][field]) for s, _, _ in rows(k) if field in PR[s]]
def bullets(field, k): return "<ul>" + "".join(f"<li>{link(s)}: {e(t)}.</li>" for s, t in rule(field, k)) + "</ul>"
crumbs = lambda t: f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">{e(t)}</li></ol></nav>'
def ld(base, path, crumb, head):
    return [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": base + "/"}, {"@type": "ListItem", "position": 2, "name": "Guides", "item": base + "/guides/"}, {"@type": "ListItem", "position": 3, "name": crumb, "item": f"{base}/{path[:-5]}"}]},
            {"@context": "https://schema.org", "@type": "Article", "headline": head, "dateModified": "2026-12-31", "author": {"@type": "Organization", "name": "Pawsfold"}}]
def counted(k):
    both = [s for s, _, v in rows(k) if v.get("days") == "both"]; free = [(s, v["days_txt"]) for s, _, v in rows(k) if v.get("days") in ("free", "half")]
    return both, free

def cattery():
    lo, mid, hi, n = rng("cat"); t2 = rng("cat", "two"); S = by_star("cat"); both, free = counted("cat")
    return (f'<div class="wrap prose">{crumbs("Cattery prices")}<h1>How much does a cattery cost?</h1>'
        f'<p class="lede">About {near(mid)} a day for one cat. That\'s the middle price at {word(n)} licensed catteries in England whose price lists we\'ve read. The cheapest charges {gbp(lo)} and the dearest {gbp(hi)}. Two cats sharing a pen cost about {near(t2[1])} a day between them.</p>'
        '<h2>What a stay costs for one cat</h2>' + stay("cat", (("Three days", 3), ("One week", 7), ("Two weeks", 14), ("A month (30 days)", 30))) +
        '<p class="note">Before any discount. Some catteries charge for the day you drop off and the day you collect, so a seven-night stay can cost eight days: see below.</p>'
        f'<h2>{cap(word(n))} catteries\' prices</h2>' + table("cat", "cat") +
        '<h2>Do more stars mean a higher price?</h2>'
        f'<p>No. The {word(S[5][3])} catteries with five stars from their council run from {gbp(S[5][0])} to {gbp(S[5][2])} a day, with {gbp(S[5][1])} in the middle. The {word(S[3][3])} with three stars run from {gbp(S[3][0])} to {gbp(S[3][2])}, with {gbp(S[3][1])} in the middle. Some of the cheapest here have the top rating. <a href="kennel-and-cattery-star-ratings.html">What the stars mean</a>.</p>'
        '<h2>How the days are counted</h2>'
        f'<p>This changes the bill more than the headline price. {names(both)} charge for the first day and the last, whatever time you arrive. At others you can save the last day:</p><ul>' + "".join(f"<li>{link(s)}: {e(t)}.</li>" for s, t in free) + '</ul>'
        '<p>Take seven nights for one cat. Winterpick costs £105 if you collect before 10am. Old School charges eight days, which is £136.</p>'
        '<h2>Minimum stays and deposits</h2><p>A two-day trip can be billed as three or more. These catteries publish a minimum:</p>' + bullets("min", "cat") +
        '<p>Deposits vary more than the prices do:</p>' + bullets("dep", "cat") +
        '<h2>Christmas and bank holidays</h2>' + bullets("peak", "cat") +
        f'<p>{link("penny-lane-cattery")} near Whitstable says it charges no extra for bank holidays or Christmas.</p>'
        '<h2>Other extras to ask about</h2><ul>'
        f'<li><b>Medication.</b> {link("moss-hall-farm-cattery")} adds £1 a day. {link("clay-hill-cattery")} charges £18 a day in 2027 for a cat on insulin, against £15. {link("the-poynings-cat-boarding-hotel")} gives tablets free but won\'t give injections.</li>'
        f'<li><b>Heating.</b> {link("cress-green-cattery")} adds £1 a day from October to April. {link("the-poynings-cat-boarding-hotel")} and {link("coxford-down-cattery")} include it.</li>'
        f'<li><b>VAT.</b> {link("moss-hall-farm-cattery")} lists its prices before VAT. {link("nutwood-cattery")} and {link("appletree-cattery")} show them with it.</li></ul>'
        '<h2>How to pay less</h2><ul>'
        f'<li>Let two cats from the same home share. At {link("old-school-cattery")} the second cat adds £5 a day, and at {link("hocus-pocus-cat-hotel")} £6.</li>'
        '<li>Collect in the morning if the last day is free before a set time.</li>'
        f'<li>Bring your own food where it\'s cheaper: {link("lindcoly-kennels-and-cattery")} takes money off.</li>'
        '<li>Going for a month? <a href="long-stay-cat-boarding.html">Four catteries give a long-stay discount</a>.</li></ul>'
        '<h2>Before you book</h2><p>Go and look first, and ask to see the licence. <a href="questions-to-ask-before-booking-kennels.html">What to ask on a visit</a>, <a href="vaccinations-for-kennels-and-catteries.html">which vaccinations your cat needs</a>, and <a href="../catteries-sussex.html">every licensed cattery we\'ve checked</a>.</p>'
        '<p class="note">Run one of these catteries, and has a price changed? Email rory@pawsfold.co.uk and we\'ll correct it.</p></div>')

def kennel():
    lo, mid, hi, n = rng("dog"); t2 = rng("dog", "two"); S = by_star("dog"); both, free = counted("dog"); night = [s for s, _, v in rows("dog") if v.get("days") == "night"]
    return (f'<div class="wrap prose">{crumbs("Kennel prices")}<h1>How much do dog kennels cost?</h1>'
        f'<p class="lede">About {near(mid)} a day for one dog. That\'s the middle price at {word(n)} licensed kennels in England whose price lists we\'ve read. They run from {gbp(lo)} to {gbp(hi)}. Two dogs sharing cost {gbp(t2[0])} to {gbp(t2[2])} between them.</p>'
        '<h2>What a stay costs for one dog</h2>' + stay("dog", (("Three days", 3), ("One week", 7), ("Two weeks", 14))) +
        '<p class="note">Ordinary days, before Christmas or bank holiday rates.</p>'
        f'<h2>{cap(word(n))} kennels\' prices</h2>' + table("dog", "dog") +
        '<h2>By the day or by the night?</h2>'
        f'<p>Check this before you compare two prices. {names(night)} charge by the night. {names(both)} charge by the day and count both the first and the last. So for seven nights, Harvest at £30 a day comes to £240 for eight days, and Penny Paws at £35 a night comes to £245. The dearer-looking one costs almost the same.</p><p>{cap(word(len(free)))} let you off some or all of the last day:</p><ul>' + "".join(f"<li>{link(s)}: {e(t)}.</li>" for s, t in free) + '</ul>'
        '<h2>Does the size of the dog matter?</h2>'
        f'<p>At four of them. {link("hest-bank-kennels")} charges £21 to £26, {link("lindcoly-kennels-and-cattery")} £22 to £27 and {link("longcroft-boarding-kennels-and-cattery")} £23 to £25, all by size. {link("church-farm-boarding-kennels-and-cattery")} says its £17 depends on size and breed. {link("harfields-pet-retreat")} takes only small and medium dogs, up to 50cm at the shoulder.</p>'
        '<h2>Christmas, New Year and bank holidays</h2>' + bullets("peak", "dog") +
        '<p>At Harvest, one dog from 23 to 27 December comes to £330: four days at double and Christmas Day at triple. The same five days in an ordinary week cost £150.</p>'
        '<h2>Do more stars mean a higher price?</h2>'
        f'<p>Not here. The {word(S[5][3])} kennels with five stars charge from {gbp(S[5][0])} to {gbp(S[5][2])}, and the {word(S[3][3])} with three stars from {gbp(S[3][0])} to {gbp(S[3][2])}. <a href="kennel-and-cattery-star-ratings.html">What the stars mean</a>.</p>'
        '<h2>What the price should include</h2><p>By law every licensed kennel has to walk your dog at least once a day or give it time in a secure open space, and keep the sleeping area above 10°C and below 26°C. Beyond that they differ:</p><ul>'
        f'<li><b>Walks.</b> {link("lindcoly-kennels-and-cattery")} and {link("penny-paws-kennels")} walk dogs twice a day. {link("longcroft-boarding-kennels-and-cattery")} exercises them one at a time, at least three times. {link("harfields-pet-retreat")} gives four outdoor sessions.</li>'
        f'<li><b>Food.</b> {link("rose-cottage-farm-kennels-and-cattery")}, {link("longcroft-boarding-kennels-and-cattery")} and {link("three-oaks-boarding-kennels")} include it. At {link("penny-paws-kennels")} and {link("harfields-pet-retreat")} you bring your own.</li>'
        f'<li><b>Heating.</b> {link("harvest-kennels")} keeps underfloor heating at 18°C day and night.</li></ul>'
        '<h2>How to pay less</h2><ul>'
        f'<li>Let two dogs from the same home share. The second adds £10 a day at {link("brookfield-place-kennels")} and at Penny Paws. At {link("three-oaks-boarding-kennels")} it adds £38.</li>'
        '<li>Collect early where the last day is free.</li><li>Avoid bank holidays, which are double at several of these.</li></ul>'
        '<p>Only away for the day? See <a href="dog-day-care-prices.html">what dog day care costs</a>.</p>'
        '<h2>Before you book</h2><p>Kennel cough is the vaccine that catches people out: four of these kennels won\'t take a dog without it. <a href="vaccinations-for-kennels-and-catteries.html">Which vaccinations your dog needs</a>. Then see <a href="questions-to-ask-before-booking-kennels.html">what to ask on a visit</a> and <a href="../dog-kennels-sussex.html">every licensed kennel we\'ve checked</a>.</p>'
        f'<p class="note">The legal minimums come from Defra\'s <a href="{DOGG}" rel="noopener">guidance on boarding dogs in kennels</a>, updated 1 June 2026. Run one of these kennels, and has a price changed? Email rory@pawsfold.co.uk and we\'ll correct it.</p></div>')

KC = {"required": "Required", "recommended": "Recommended, not required", "optional": "Up to you"}
def vaccines():
    kc = sorted(((s, v) for s, v in PR.items() if "kc" in v), key=lambda x: (list(KC).index(x[1]["kc"]), B[x[0]]["name"])); req = [s for s, v in kc if v["kc"] == "required"]
    t = "".join(f'<tr><th scope="row">{link(s)}<small>{where(s)}</small></th><td data-l="Kennel cough">{KC[v["kc"]]}</td><td data-l="How long before"{"" if v.get("kc_txt") else " class=" + chr(34) + "none" + chr(34)}>{e(cap(v.get("kc_txt", ""))) or "&ndash;"}</td></tr>' for s, v in kc)
    cats = [(s, PR[s]["vac_cat"]) for s in sorted(PR, key=lambda s: B[s]["name"]) if "vac_cat" in PR[s]]
    return (f'<div class="wrap prose">{crumbs("Vaccinations")}<h1>What vaccinations does your pet need for kennels or a cattery?</h1>'
        '<p class="lede">A dog needs an up-to-date record for parvovirus, distemper, infectious hepatitis and leptospirosis. A cat needs one for feline infectious enteritis and cat flu. Kennel cough is up to each kennel, so ask when you book.</p>'
        '<h2>What the law asks for</h2>'
        '<div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Pet</th><th scope="col">Must be up to date</th><th scope="col">Up to the business</th><th scope="col">Before a first stay</th></tr></thead><tbody>'
        '<tr><th scope="row">Dogs</th><td data-l="Must be up to date">Canine parvovirus, distemper, infectious hepatitis (adenovirus) and leptospirosis</td><td data-l="Up to the business">Kennel cough</td><td data-l="Before a first stay">A puppy\'s first course finished at least two weeks before</td></tr>'
        '<tr><th scope="row">Cats</th><td data-l="Must be up to date">Feline infectious enteritis (also called feline parvovirus or panleukopenia), and cat flu (herpesvirus and calicivirus)</td><td data-l="Up to the business">Feline leukaemia</td><td data-l="Before a first stay">Each cattery sets its own. Bryony Cottage and Pine Farm ask for two weeks</td></tr></tbody></table></div>'
        f'<p class="note">From Defra\'s statutory guidance for councils on <a href="{DOGG}" rel="noopener">boarding dogs in kennels</a> and <a href="{CATG}" rel="noopener">boarding cats</a>, both updated 1 June 2026. Kennels and catteries must see the vet\'s record before your pet stays, and homeopathic vaccines don\'t count.</p>'
        '<h2>Do you need the kennel cough vaccine?</h2>'
        f'<p>Often. We read what {word(len(kc))} licensed kennels say about it. {cap(word(len(req)))} won\'t take a dog without it; the rest leave it to you.</p>'
        f'<div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Kennel</th><th scope="col">Kennel cough vaccine</th><th scope="col">How long before the stay</th></tr></thead><tbody>{t}</tbody></table></div>'
        '<p>The notice matters because the usual vaccine is live. Eardley Hall warns that a dog that has just had it may pass it on for about ten days. So have it done three weeks ahead and every kennel in this table will accept it on time.</p>'
        '<p>It doesn\'t rule out kennel cough. Ranworth Lodge tells owners it gives less than full protection.</p>'
        f'<p class="note">Read on each kennel\'s own website on {CHECKED}. Kennels change their rules, so check when you book.</p>'
        '<h2>What catteries ask for</h2><ul>' + "".join(f"<li>{link(s)}: {e(x)}.</li>" for s, x in cats) + '</ul>'
        f'<p>Most also want cats treated for fleas and worms. {link("old-school-cattery")} asks for that at least seven days before.</p>'
        '<h2>Does your cat need to be neutered?</h2>'
        f'<p>Male cats often do. {link("brook-farm-cattery")} only takes neutered cats. {link("old-school-cattery")} won\'t take un-neutered males over five months, {link("nutwood-cattery")} and {link("coxford-down-cattery")} over six, and {link("the-willows-cattery")} over seven.</p>'
        '<h2>What if your pet has a titre test instead of a booster?</h2>'
        '<p>The guidance lets a kennel or cattery accept a vet\'s certificate of a recent titre test in place of a booster, as long as the certificate says it\'s valid for the current period. It\'s their choice, and some refuse. '
        f'{link("longcroft-boarding-kennels-and-cattery")} says it doesn\'t accept them. Ask before you pay a deposit.</p>'
        '<h2>What to take with you</h2><ul><li>The vaccination card, or a photo of it sent ahead if they prefer that.</li><li>The dates of the last flea and worm treatments.</li><li>Your vet\'s name and number, and someone nearby they can ring in an emergency. Boarders have to keep a record of all of these.</li><li>Any medicine, with written instructions.</li></ul>'
        '<h2>When should you book the vet?</h2><p>Four weeks before the trip is a safe target. That leaves time for a booster, for kennel cough three weeks ahead, and for a first course to be finished two weeks before.</p>'
        '<p>See <a href="kennel-prices.html">what kennels cost</a>, <a href="cattery-prices.html">what catteries cost</a> and <a href="questions-to-ask-before-booking-kennels.html">what else to ask</a>.</p>'
        '<p class="note">This is what boarding businesses ask for, not medical advice. Your vet can tell you which vaccines suit your pet.</p></div>')

def longstay():
    lo, mid, hi, n = rng("cat"); L = [s for s, _ in rule("long", "cat")]; disc = [s for s in L if "discount" in PR[s]["long"] or "%" in PR[s]["long"]]
    m = "".join(f'<tr><th scope="row">{link(s)}<small>{where(s)}</small></th><td data-l="30 days, one cat">{gbp(PR[s]["cat"]["one"] * 30)}</td><td data-l="Long stays">{e(cap(PR[s]["long"]))}</td></tr>' for s in L)
    return (f'<div class="wrap prose">{crumbs("Long stays for cats")}<h1>Can you board a cat for a month or longer?</h1>'
        f'<p class="lede">Yes. {link("cherries-cattery")} takes bookings of any length, and {word(len(disc))} of the {word(n)} catteries whose prices we\'ve read take money off for about a month or more. At the middle price of {near(mid)} a day, 30 days for one cat cost {gbp(mid * 30)} before any discount.</p>'
        '<h2>Catteries that say they do long stays</h2>'
        f'<div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Cattery</th><th scope="col">30 days for one cat</th><th scope="col">What it says about long stays</th></tr></thead><tbody>{m}</tbody></table></div>'
        f'<p class="note">Thirty times the daily price in our <a href="cattery-prices.html">cattery price guide</a>, before the discount. Read on their own websites on {CHECKED}. Clay Hill\'s 10% would take its £450 to £405.</p>'
        f'<p>{link("penny-lane-cattery")} near Whitstable and {link("park-farm-cattery")} near Burton upon Trent also say they take long stays, without publishing prices.</p>'
        '<h2>What a month costs</h2>' + stay("cat", (("Four weeks", 28), ("A month (30 days)", 30), ("Three months (90 days)", 90))) +
        '<h2>What the rules say about long stays</h2>'
        '<p>The government\'s guidance counts anything over three weeks as long term. From then on the cattery must check your cat for weight loss or gain, and ask a vet if it\'s worried. These rules apply however long the stay:</p>'
        '<ul><li>Someone looks in on the cat at least every three hours from 8am to 6pm.</li><li>The sleeping area is kept between 15°C and 26°C.</li><li>One cat gets a sleeping area of at least 0.85 square metres.</li><li>It has toys, a scratching post and somewhere to hide.</li><li>The cattery holds your contact details, a local emergency contact and your vet\'s.</li></ul>'
        f'<p class="note">From Defra\'s <a href="{CATG}" rel="noopener">statutory guidance on cat boarding</a>, updated 1 June 2026.</p>'
        '<h2>Sort these out before you go</h2><ul>'
        '<li><b>The booster.</b> If it runs out while you\'re away, have it done early. The cattery has to see a current record.</li>'
        '<li><b>Flea and worm treatment.</b> Ask who gives the next dose, and leave the tablets or drops.</li>'
        '<li><b>Vet bills.</b> Agree in writing how much the cattery can spend without reaching you, and check that your insurance covers boarding.</li>'
        '<li><b>Someone nearby.</b> Name a friend who can make decisions if you can\'t be reached.</li>'
        '<li><b>How you\'ll pay.</b> Bishops Waltham asks for each month in advance. Coxford Down and Nutwood bill monthly.</li></ul>'
        '<h2>How to choose for a long stay</h2><ul>'
        f'<li>Ask for more room. {link("coxford-down-cattery")} has a large suite at £26 a day, {link("the-alpine-hotel-for-cats")} has suites with extra play space, and {link("cherries-cattery")} has pens with an outside area for £2 a day more.</li>'
        '<li>Ask what happens every day: who plays with the cat, and for how long.</li>'
        f'<li>Ask for updates. Cherries has a webcam you can pay for.</li>'
        '<li>Try a weekend first. You\'ll find out how your cat eats and settles before you commit to a month.</li></ul>'
        '<h2>When a cattery isn\'t the answer</h2><p>An old cat, or one that hides from strangers, may do better at home with someone living in.</p>'
        '<p><a href="kennels-or-home-boarding.html">Kennels, home boarding or a cattery: which is right?</a> And <a href="../catteries-sussex.html">every licensed cattery we\'ve checked</a>.</p></div>')

def home_block():
    """What everything costs, side by side, each with a photograph. The figures work themselves out from the data files."""
    import puppy_yoga as PY
    c, d = rng("cat"), rng("dog"); F = sorted(p["full"] for p in DC["places"]); R = sorted(p["r1"] for p in SP["places"]); y = PY.home_line()
    def tile(k, name, v, per, rest, url, n=""):
        return (f'<a class="bd{n}" href="{url}"><span class="lk-print"><!--lk:{k}:card--></span><span class="bd-k">{name}</span><span class="bd-v">{v}</span><span class="bd-p">{per}</span><span class="bd-s">{rest}</span></a>')
    return ('<section class="wrap block" id="boarding-prices"><h2>What it costs</h2><p>The middle price for each, from price lists we\'ve read ourselves. Tap one to see who charges what.</p><div class="bds">'
            + tile("kennel", "Dog kennels", near(d[1]), "a day for one dog", f"{gbp(d[0])} to {gbp(d[2])} at {word(d[3])} licensed kennels", "guides/kennel-prices.html")
            + tile("twocats", "Catteries", near(c[1]), "a day for one cat", f"{gbp(c[0])} to {gbp(c[2])} at {word(c[3])} licensed catteries", "guides/cattery-prices.html")
            + tile("running", "Dog day care", near(st.median(F)), "for a full day", f"{gbp(F[0])} to {gbp(F[-1])} at {len(F)} day cares", "guides/dog-day-care-prices.html")
            + tile("rabbit", "Rabbits", near(st.median(R)), "a day for one rabbit", f"{gbp(R[0])} to {gbp(R[-1])} at {word(len(R))} places", "guides/rabbit-and-guinea-pig-boarding.html")
            + tile("fivegold", "Puppy yoga", near(y[1]), "for about an hour", f"{gbp(y[0])} to {gbp(y[2])} at {word(len(PY.P))} providers", "puppy-yoga.html", " bd-wide")
            + "</div></section>")

def area_block(area, slugs):
    c = [s for s in slugs if "cat" in PR.get(s, {})]; d = [s for s in slugs if "dog" in PR.get(s, {})]
    if not c and not d: return ""
    li = lambda s, k: f'<li><b>{link(s, "")}</b>: {e(low(one_txt(PR[s][k])))}' + (f'; two sharing, {e(low(two_txt(PR[s][k])))}' if two_txt(PR[s][k]) else "") + "</li>"
    out = f'<section class="block" id="prices"><h2>What does boarding cost in {e(area)}?</h2><p>Daily prices from the ones that publish them.</p>'
    if d: out += f'<h3>Dogs</h3><ul>{"".join(li(s, "dog") for s in sorted(d, key=lambda s: PR[s]["dog"]["one"]))}</ul>'
    if c: out += f'<h3>Cats</h3><ul>{"".join(li(s, "cat") for s in sorted(c, key=lambda s: PR[s]["cat"]["one"]))}</ul>'
    return out + (f'<p class="note">From their own websites, read on {CHECKED if not any("read" in PR[s] for s in c + d) else "31 December 2026, or 13 December for Hammerpond and Acorn"}. Across all the price lists we\'ve read, the middle price is {near(rng("cat")[1])} for a cat and {near(rng("dog")[1])} for a dog: <a href="guides/cattery-prices.html">cattery prices</a> and <a href="guides/kennel-prices.html">kennel prices</a>.</p></section>')

def care_txt(d): return ("from " if d.get("from") else "") + gbp(d["full"]) + " a day" + (f", or {gbp(d['half'])} for a half day" if "half" in d else "") + (", collection included" if d.get("collection") else "") + (f". {cap(d['note'])}" if d.get("note") else "")
def biz_block(slug):
    v = PR.get(slug); d = CARE.get(slug)
    if not v and not d: return ""
    if not v: return (f'<section class="says"><h2>Day care prices</h2><ul><li>One dog: {e(care_txt(d))}</li></ul><p class="src">From <a href="{e(d["url"])}" rel="noopener">its own website</a>, read on {DC["checked"]}. See <a href="../guides/dog-day-care-prices.html">{len(DC["places"])} day cares compared</a>, where the middle price is {gbp(st.median(p["full"] for p in DC["places"]))}.</p></section>')
    li = []
    for k, w in (("dog", "dog"), ("cat", "cat")):
        if k in v:
            q = v[k]; mid = rng(k)[1]; li.append(f"One {w}: {one_txt(q)}" + ("" if re.search("night|day", one_txt(q)) else " a day"))
            if two_txt(q): li.append(f"Two {w}s sharing: {two_txt(q)}")
    if d: li.append(f"Day care for one dog: {care_txt(d)}")
    if v.get("days") == "both": li.append("The first and last days are both charged")
    elif v.get("days") in ("free", "half"): li.append(cap(v["days_txt"]))
    elif v.get("days") == "night": li.append("Charged by the night")
    for k, t in (("min", "Minimum"), ("peak", "Busy dates"), ("long", "Long stays"), ("dep", "Deposit")):
        if k in v: li.append(f"{t}: {v[k]}")
    if "kc" in v: li.append(f"Kennel cough vaccine: {KC[v['kc']].lower()}" + (f", {v['kc_txt']}" if v.get("kc_txt") else ""))
    if "vac_dog" in v: li.append(f"Vaccinations for dogs: {v['vac_dog']}")
    if "vac_cat" in v: li.append(f"Vaccinations for cats: {v['vac_cat']}")
    pr = "dog" in v or "cat" in v
    cmp_ = [f'<a href="../guides/{"kennel" if k == "dog" else "cattery"}-prices.html">{word(rng(k)[3])} {"kennels" if k == "dog" else "catteries"} compared</a>, where the middle price is {near(rng(k)[1])}' for k in ("dog", "cat") if k in v]
    see = "See " + " and ".join(cmp_) if cmp_ else '<a href="../guides/vaccinations-for-kennels-and-catteries.html">What other kennels and catteries ask for</a>'
    note = " " + e(v["note"]) if v.get("note") else ""
    return (f'<section class="says"><h2>{"Prices and rules" if pr else "Vaccination rules"}</h2><ul>' + "".join(f"<li>{e(x)}</li>" for x in li)
            + f'</ul><p class="src">From its own website, read on {v.get("read", CHECKED)}.{note} {see}.</p></section>')


# ---------- dog day care ----------
def daycare():
    P = DC["places"]; n = len(P); F = sorted(p["full"] for p in P); q = st.quantiles(F, n=4); mid = st.median(F); by = {p["name"]: p for p in P}
    H = [p for p in P if "half" in p]; T = [p for p in P if "two" in p]; C = [p for p in P if p.get("collection")]; LON = st.median(p["full"] for p in P if p["region"] == "London")
    assert mid == 30 and (F[0], F[-1]) == (15, 86) and round(st.median(p["half"] for p in H), 1) == 20.5 and st.median(p["two"] - p["full"] for p in T) == 20, "the words below quote these: check them"
    x = lambda k, t=None: f'<a href="{e(by[k]["url"])}" rel="noopener">{e(t or k)}</a>'
    R = {}; [R.setdefault(p["region"], []).append(p) for p in P]; order = sorted(R, key=lambda r: (st.median(p["full"] for p in R[r]), r))
    reg = "".join(f'<tr><th scope="row"><a href="#{re.sub("[^a-z]+", "-", r.lower())}">{e(r)}</a></th><td><b>{gbp(st.median(p["full"] for p in R[r]))}</b></td><td>{gbp(min(p["full"] for p in R[r]))} to {gbp(max(p["full"] for p in R[r]))}</td><td>{len(R[r])}</td></tr>' for r in order)
    month = lambda pr, d: gbp(round(pr * d * 52 / 12)); cols = ((26, "£26 a day"), (30, "£30 a day"), (35, "£35 a day"), (LON, f"{gbp(LON)}, London"))
    mon = "".join(f'<tr><th scope="row">{t}</th>' + "".join(f'<td data-l="{l}">{month(pr, d)}</td>' for pr, l in cols) + '</tr>' for t, d in (("1 day a week", 1), ("2 days", 2), ("3 days", 3), ("5 days", 5)))
    dash = "&ndash;"
    def cell(p, k):
        if k not in p: return f'<td data-l="{"Half day" if k == "half" else "Two dogs"}" class="none">{dash}</td>'
        if k != "full": return f'<td data-l="{"Half day" if k == "half" else "Two dogs"}">{gbp(p[k])}</td>'
        extra = ([("with collection")] if p.get("collection") else []) + ([p["note"]] if p.get("note") else [])
        return f'<td data-l="Full day"><div><a href="{e(p["url"])}" rel="noopener">{"From " if p.get("from") else ""}{gbp(p["full"])}</a>' + (f'<small>{e(cap(". ".join(extra)))}</small>' if extra else "") + '</div></td>'
    def tab(r):
        L = sorted(R[r], key=lambda p: (p["full"], p["name"]))
        return (f'<details class="region" id="{re.sub("[^a-z]+", "-", r.lower())}"><summary><h3>{e(r)}</h3> <span>{len(L)} day cares, {gbp(L[0]["full"])} to {gbp(L[-1]["full"])}</span></summary><div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Where</th><th scope="col">Full day</th><th scope="col">Half day</th><th scope="col">Two dogs</th></tr></thead><tbody>'
                + "".join(f'<tr><th scope="row">{link(p["slug"]) if p.get("slug") else e(p["name"])}<small>{e(cap(p["where"]))}</small></th>{cell(p, "full")}{cell(p, "half")}{cell(p, "two")}</tr>' for p in L) + '</tbody></table></div></details>')
    return (f'<div class="wrap prose">{crumbs("Dog day care prices")}<h1>How much does dog day care cost?</h1>'
        f'<p class="lede">About {gbp(mid)} a day for one dog. That\'s the middle price at {n} day cares in England whose price lists we read on {DC["checked"]}. Half of them charge between {near(q[0])} and {near(q[2])}. In London the middle is {gbp(LON)}. A half day is about £20 in most places.</p>'
        '<h2>What it costs near you</h2><div class="table-wrap tight"><table class="stars-table"><thead><tr><th scope="col">Region</th><th scope="col">Middle price</th><th scope="col">Range</th><th scope="col">We read</th></tr></thead>'
        f'<tbody>{reg}</tbody></table></div>'
        f'<p>The cheapest of all is £15 at {link("rose-cottage-farm-kennels-and-cattery")} near York. The dearest is £86 at {x("King’s Dog Daycare", "King’s")} in Chelsea and Fulham, which only takes small dogs.</p>'
        '<p class="note">Genera, which makes booking software for day cares, <a href="https://www.generasoftware.com/research/dog-daycare-prices" rel="noopener">read 238 licensed ones</a> in October 2026 and got £32.50. It didn\'t name them. Ours comes out lower because it includes people who look after a few dogs at home.</p>'
        '<h2>What it adds up to in a month</h2><div class="table-wrap tight"><table class="stars-table"><thead><tr><th scope="col">Your dog goes</th>' + "".join(f'<th scope="col">{l}</th>' for _, l in cols) + f'</tr></thead><tbody>{mon}</tbody></table></div>'
        '<p class="note">Fifty-two weeks divided by twelve, before any discount for regular days.</p>'
        '<h2>Is a half day worth it?</h2>'
        f'<p>Only if you\'re out for a morning. A half day costs about two-thirds of a full one, so two of them cost more than one full day. {len(H)} of these places do one. It\'s usually up to five hours, but {x("Happy Dogs Daycare")} means four and {x("Tails In The City")} means six.</p>'
        '<h2>What does a second dog cost?</h2>'
        f'<p>About £20 more, which is roughly 30% off. At {x("Leconfield Kennels", "Leconfield")} it\'s only £8. At {x("The Mucky Hound")} it\'s £40.</p>'
        '<h2>Does the price include collection?</h2>'
        f'<p>Usually not. {cap(word(len(C)))} of these do include it, and their middle price is {gbp(st.median(p["full"] for p in C))}. Others charge on top. {x("PawPrints Doggy Day Care", "PawPrints")} in Manchester is £5 one way or £7 both ways, {x("The Doggy Day Care Centre")} in Northumberland starts at £4 a journey, and {x("Bruce’s")} is £12 a day.</p>'
        '<h2>How to pay less</h2><ul>'
        f'<li><b>Pick regular days.</b> {x("Bruce’s")} in Tunbridge Wells drops from £47 to £36 if your dog goes four or five days a week.</li>'
        f'<li><b>Buy a block.</b> {x("Doggy Daycare Trafford Park")} charges £35 a day or £140 for Monday to Friday, which is £28 a day.</li>'
        f'<li><b>Ring a boarding kennel.</b> Some of the lowest prices here are kennels that take dogs for the day: {link("rose-cottage-farm-kennels-and-cattery")} at £15, {x("Rex Pet Hotel")} at £18, {x("Honeybottom Kennels")} at £20 and {x("Leconfield Kennels", "Leconfield")} at £22.</li>'
        f'<li><b>Book ahead.</b> {x("The Doggy Den")} near Scarborough takes £4 off.</li></ul>'
        f'<h2>All {n} prices, by region</h2><p>Each price links to the page we read it on.</p>' + "".join(tab(r) for r in sorted(R)) +
        f'<p class="note">Read on {DC["checked"]}. One dog, one day, at the price you\'d pay without a block booking. "From" means it goes up with the size of the dog, the days or the distance. A dash means the website doesn\'t give that price. We haven\'t checked every licence, but the ones with a page on Pawsfold are on their council\'s register.</p>'
        '<h2>What should you get for the money?</h2><p>Dog day care needs a council licence in England. The rules councils work to say:</p><ul>'
        '<li>No more than ten dogs for each member of staff.</li><li>At least six square metres for each dog, counting indoors and out.</li><li>A warm place to rest, and somewhere to get away from the other dogs.</li><li>At least one walk a day if there\'s no open space to run in.</li>'
        '<li>Proof of <a href="vaccinations-for-kennels-and-catteries.html">vaccinations</a> before your dog starts. Kennel cough is up to them.</li></ul>'
        '<p>They also have to show the licence number on their website. If you can\'t find one, ask. Four or five stars means they do more than the minimum. <a href="kennel-and-cattery-star-ratings.html">What the stars mean</a>.</p>'
        '<h2>What to ask before the first day</h2><ul>'
        f'<li><b>How long is a full day?</b> {x("A Groom With A View")} in Lincoln charges £33 for up to eight hours and £40 for ten. {x("Woof Terrace")} gives you twelve for £30.</li>'
        f'<li><b>Is there a trial, and what does it cost?</b> {x("Dogs Play Centre")} charges £9 and {x("The Bark Yard")} £15 for two hours. {x("The Doggy Day Care Centre")} charges £35 a day for the first two days.</li>'
        f'<li><b>What if I\'m late?</b> {x("The Dawg House")} adds £8 for every 15 minutes, and {x("The Dog Club")} £10 for every 30.</li>'
        f'<li><b>What if I cancel?</b> {x("Planet Paws")} charges £17 if you give less than a day\'s notice.</li>'
        f'<li><b>Does my dog have to be neutered?</b> {x("Mowgli’s Mutts")} takes un-neutered males up to a year old.</li></ul>'
        '<h2>Away overnight?</h2><p>A day care licence doesn\'t cover nights, so check it has one for boarding too. Kennels cost <a href="kennel-prices.html">about ' + near(rng("dog")[1]) + ' a day</a>, and here\'s <a href="kennels-or-home-boarding.html">how kennels and home boarding compare</a>.</p>'
        f'<p class="note">The legal minimums come from Defra\'s <a href="{G}dog-day-care-licensing-statutory-guidance-for-local-authorities" rel="noopener">guidance on dog day care</a>, updated 1 June 2026. Run one of these day cares, or want to be added? Email rory@pawsfold.co.uk.</p></div>')


# ---------- rabbits and guinea pigs ----------
def small():
    P = sorted(SP["places"], key=lambda p: (p["r2"], p["r1"])); n = len(P); mid = lambda k: st.median(p[k] for p in P); by = {p["name"]: p for p in P}
    ext = lambda p, t=None: f'<a href="../kennels/{p["slug"]}.html">{e(t or p["name"])}</a>' if p.get("slug") else f'<a href="{e(p["url"])}" rel="noopener">{e(t or p["name"])}</a>'
    A, W, N, BQ, EW, BR, BY, HB, MK = (by[x] for x in ("The Alpine Hotel for Cats", "The Warren", "Newgate Kennels", "Binkies & Squeeks", "Ewloe Boarding Kennels", "Braeside Cattery & Kennels", "Binky's", "Hug a Bunny Hotel", "Maggie's Kitties"))
    c = lambda p, k: ("From " if p.get("frm") else "") + gbp(p[k])
    t = "".join(f'<tr><th scope="row">{ext(p)}<small>{e(p["where"])}</small></th><td data-l="One rabbit">{c(p, "r1")}</td><td data-l="Two rabbits">{c(p, "r2")}</td><td data-l="One guinea pig">{c(p, "g1")}</td><td data-l="Two guinea pigs">{c(p, "g2")}</td><td data-l="Rabbit vaccines"{"" if p.get("vac") else " class=" + chr(34) + "none" + chr(34)}>{p.get("vac") or "&ndash;"}</td></tr>' for p in P)
    req = [ext(p) for p in sorted(P, key=lambda p: p["name"].replace("The ", "")) if p.get("vac") == "Required"]; lst = lambda a: ", ".join(a[:-1]) + " and " + a[-1]
    return (f'<div class="wrap prose">{crumbs("Rabbits and guinea pigs")}<h1>Rabbit and guinea pig boarding: who takes them and what it costs</h1>'
        f'<p class="lede">About {near(mid("r1"))} a day for one rabbit, or {near(mid("r2"))} for two sharing. A pair of guinea pigs is about {near(mid("g2"))}. Those are the middle prices at {word(n)} places we\'ve read, from Falkirk to West Sussex.</p>'
        f'<h2>{cap(word(n))} places and their prices</h2><div class="table-wrap stack"><table class="stars-table"><thead><tr><th scope="col">Where</th><th scope="col">One rabbit, a day</th><th scope="col">Two sharing</th><th scope="col">One guinea pig</th><th scope="col">Two sharing</th><th scope="col">Rabbit vaccines</th></tr></thead><tbody>{t}</tbody></table></div>'
        f'<p class="note">Read on each one\'s own website on {SP["checked"]}. The Warren charges by the night. Newgate\'s are its prices from 1 January 2027. "From" means it depends on the size of the pen. A dash means the website doesn\'t say.</p>'
        f'<p>{link("hest-bank-kennels")} near Lancaster takes rabbits, guinea pigs and most other small pets too. It gives prices when you ask.</p>'
        '<h2>What a week costs</h2><p>Two rabbits, seven nights, Saturday to Saturday:</p><ul>'
        f'<li><b>{gbp(8 * A["r2"])}</b> at {ext(A)}, which charges for the first day and the last.</li><li><b>{gbp(7 * N["r2"])}</b> at {ext(N)}, if you collect by 2pm.</li><li><b>{gbp(8 * EW["r2"])}</b> at {ext(EW)} and <b>{gbp(8 * BR["r2"])}</b> at {ext(BR)}, for eight days.</li><li><b>From {gbp(7 * W["r2"])}</b> at {ext(W)}, for seven nights.</li></ul>'
        f'<p>{ext(BY)} takes 10% off a stay of seven days or more.</p>'
        '<h2>How much room will they have?</h2><!--pic:here-->'
        '<p>For two average rabbits at home, the Scottish Government\'s guidance is at least 3m by 1.8m and 90cm high, counting the shelter and the run together. A boarder doesn\'t have to meet that, and most hutches are far smaller. So ask how long they\'re let out each day. '
        f'{ext(BQ)} gives them supervised exercise daily and {ext(HB)} has outdoor runs. At {ext(W)}, the £25 Resort has its own run, open day and night.</p>'
        '<h2>Which vaccinations do rabbits need?</h2>'
        f'<p>Three diseases matter: myxomatosis, and two kinds of rabbit haemorrhagic disease, RHD1 and RHD2. One yearly vaccine can cover all three, and a rabbit can have it from five weeks old. {lst(req)} won\'t take a rabbit that isn\'t up to date. {ext(EW)} and {link("hest-bank-kennels")} recommend it.</p>'
        '<p>Take the vaccination card with you. See the vet a month before you go, since some rabbits need two vaccines given two weeks apart. None of these places lists a vaccine for guinea pigs.</p>'
        '<h2>Do rabbit boarders need a licence?</h2>'
        f'<p>Not in England. The licensing law covers boarding for cats and dogs, so a place that only takes rabbits or guinea pigs doesn\'t have to be inspected. Some hold a licence because they board cats or dogs as well: {ext(A)} is licensed by Mid Sussex, for example. That makes your own questions more important.</p>'
        '<h2>What to ask before you book</h2><ul>'
        f'<li><b>Can I see where they\'ll stay?</b> {ext(EW)} lets you look round without an appointment. {ext(W)} and {ext(MK)} don\'t let visitors in, so ask those for a video.</li>'
        f'<li><b>Where are the dogs and cats?</b> Rabbits and guinea pigs are prey animals. {ext(BQ)} won\'t take ferrets for that reason, and {ext(A)} doesn\'t board dogs.</li>'
        '<li><b>Can my pair stay together?</b> They should. The Scottish Government says it\'s always better not to separate a bonded pair, and sharing is cheaper too.</li>'
        f'<li><b>Who pays the vet?</b> {ext(N)} includes insurance in the price. {ext(MK)} doesn\'t for rabbits and guinea pigs.</li>'
        f'<li><b>Will you give medicine?</b> {ext(BR)}, {ext(BQ)} and {link("hest-bank-kennels")} do it free. {ext(W)} looks after pets recovering from an operation.</li></ul>'
        '<h2>Bank holidays and Christmas</h2><ul>'
        f'<li>{ext(A)}: double on bank holidays, and £25 extra at Christmas and New Year.</li><li>{ext(N)}: one extra day\'s charge for each public holiday.</li><li>{ext(EW)}: £10 extra if there\'s a bank holiday in the stay. You can\'t drop off or collect that day.</li><li>{ext(BY)}: no drop-offs on Sundays or bank holidays.</li></ul>'
        '<h2>What to pack</h2><ul>'
        f'<li>Their usual dry food. {ext(BQ)} asks you to bring enough for the whole stay, because a sudden change can upset a rabbit. Some others include food, so ask which brand.</li><li>The vaccination card, for rabbits.</li><li>Something that smells of home, like a bed or a hide.</li><li>Your vet\'s number, and any medicine with written instructions.</li></ul>'
        '<p>Taking a dog or cat as well? See <a href="kennel-prices.html">what kennels cost</a> and <a href="cattery-prices.html">what catteries cost</a>.</p>'
        '<p class="note">The licence rule is Schedule 1 of the <a href="https://www.legislation.gov.uk/uksi/2018/486/schedule/1" rel="noopener">2018 animal licensing regulations</a>. The space and pairs guidance is the Scottish Government\'s <a href="https://www.gov.scot/publications/pet-rabbit-welfare-guidance/pages/4/" rel="noopener">pet rabbit welfare guidance</a>. The vaccines are from the <a href="https://www.rspca.org.uk/adviceandwelfare/pets/rabbits/health/vaccinations" rel="noopener">RSPCA</a>, and your vet can say what suits your rabbit. Board rabbits or guinea pigs yourself? Email rory@pawsfold.co.uk and we\'ll add you.</p></div>')
