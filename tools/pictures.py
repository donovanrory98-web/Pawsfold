"""Puts Pawsfold's drawings and town maps on the pages, gives every page its own share picture and lists them in the sitemap.
Runs on every deploy after photos.py and before clean_urls.py. Pictures are made by tools/maps.py and tools/drawings.py. Safe to run twice."""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picturelib import *
S = Site(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "https://www.pawsfold.co.uk", "Pawsfold")
text = lambda x: re.sub(r"\s+", " ", html.unescape(TAG.sub("", x))).strip()
AND = lambda L: L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]


def after(t, pat, tag):
    x = re.search(pat, t); return end_tag(t, x.start(), tag) if x else -1


def page(u, t):
    m = S.man.get(u); H = text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)); home = S.man["/"]
    if u == "/":
        f = S.figure(u, home, home["alt"], "", True, cls="hhouse", links=False, credit="").replace("<figcaption> <small></small></figcaption>", ""); t = t.replace("<!--pic:slot-->", "<!--pic:slot-->" + f, 1)
        n = S.man["/#map"]; g = S.figure(u, n, f"Map of the {len(n['links'])} council areas Pawsfold covers in England, with the number of licensed kennels and catteries in each: {AND(n['names'])}", "How many licensed businesses each council lists. Pick a number to see them.")
        x = re.search(r'(<section class="wrap block" id="areas"><h2>[^<]*</h2><p>.*?</p>)', t, re.S)
        if x: t = t[:x.end()] + g + t[x.end():]
        return S.head(u, t, "/" + home["share"], home["alt"])
    if not m: return S.head(u, t, "/" + home["share"], home["alt"])
    if m["kind"] == "council":
        T = m["towns"]; c = m["council"]; alt = f"Map of {m['area']} showing " + (f"where its {m['n']} licensed kennels and catteries are: " + AND([f"{a} {b}" for a, b in T[:6]]) if T else f"the area {c} licenses")
        on = sum(b for _, b in T); cap = "Circles show how many licensed businesses the register lists in each town, never an address." if T else f"The area {esc(c)} licenses. Its register doesn't say which town each business is in."
        if T and m["off"]: cap += f" {m['off']} more {'has' if m['off'] == 1 else 'have'} no town we can place."
        f = S.figure(u, m, alt, cap, links=False); i = after(t, r'<p class="area-note">', "p")
        if i < 0: i = after(t, r'<header class="page-head">', "header")
        t = t[:i] + f + t[i:]; return S.head(u, t, "/" + m["share"], alt)
    if m["kind"] == "nation":
        w = "catteries and cat boarders" if "catter" in u else "dog kennels and boarders"; alt = f"Map of licensed {w} in {len(m['links'])} council areas in England: {AND(m['names'])}"
        f = S.figure(u, m, alt, f"How many licensed {w} each council lists. Pick a number to see that area."); i = after(t, r'<header class="page-head">', "header"); t = t[:i] + f + t[i:]
        return S.head(u, t, "/" + m["share"], alt)
    alt = m.get("alt") or f"{H}. Drawing of dogs and cats looking over kennel doors"
    if m.get("desk"):
        f = S.figure(u, m, alt, esc(m["cap"]), "lede" in t, links=False, credit="").replace(" <small></small>", "")
        i = t.find("<!--pic:here-->") + 15 if "<!--pic:here-->" in t else after(t, r'<div class="area-facts">', "div") if "area-facts" in t else after(t, r'<p class="lede">', "p")
        if i > 0: t = t[:i] + f + t[i:]
    return S.head(u, t, "/" + m["share"], alt)


def main():
    n = 0
    for loc in re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(S.site, "sitemap.xml"), encoding="utf-8").read()):
        u = re.sub(r"/index$", "/", re.sub(r"\.html$", "", loc.replace(S.base, ""))) or "/"; f = S.file(u)
        if not f: continue
        t = page(u, S.undo(open(f, encoding="utf-8").read())); open(f, "w", encoding="utf-8").write(t); n += 1
    print(f"pictures: {n} pages, {S.sitemap()} different pictures in the sitemap")


if __name__ == "__main__": main()
