"""Draws Pawsfold's maps from data/register.json. Run by hand after a register is read again or an area is added:
    pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj
    python3 tools/maps.py
A circle sits on a town and shows how many licensed businesses the register lists there. Never a pin on an address: many are people's homes."""
import collections, json, math, os, re, sys
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site"); sys.path.insert(0, os.path.join(ROOT, "tools", "carto"))
from carto import *
ST = {"sea": "#CFE1E4", "shore": [(13, "#D7E6E8"), (8, "#E0ECEC"), (3.6, "#EAF2F0")], "ramp": [(0, "#F7F8F1"), (35, "#EFF4EA"), (90, "#DEE9DC"), (170, "#C9DACF"), (300, "#B0C7BE"), (600, "#9AB4AC"), (1000, "#A5BAB3")],
      "relief": .85, "shadow": "#33545a", "glow": 40, "coast": "#7FA2A4", "river": "#9CC0C8", "edge": "#0F4C5C", "wash": "#F3F6F3", "paper": "#FFFFFF", "halo": "#F8FAF5", "town": "#3F5358", "town2": "#74868A", "ink": "#17262A", "sub": "#4A5B5F", "title": "#0F4C5C",
      "pin": "#0F4C5C", "pinline": "#FFFFFF", "rail": "#4A5B5F", "f_town": ("atkb", "atk"), "f_pin": "atkb", "f_num": "atkb", "f_title": "young", "f_sub": "atk"}
CRED = "pawsfold.co.uk. Contains OS data © Crown copyright 2026"
AREA = {"horsham": "Horsham", "mid-sussex": "Mid Sussex", "brighton-hove": "Brighton and Hove", "canterbury": "Canterbury", "winchester": "Winchester", "runnymede": "Runnymede", "south-derbyshire": "South Derbyshire", "sevenoaks": "Sevenoaks", "york": "York", "west-suffolk": "West Suffolk", "mid-suffolk": "Mid Suffolk", "babergh": "Babergh",
        "west-norfolk": "King's Lynn and West Norfolk", "kirklees": "Kirklees", "lancaster": "Lancaster", "dover": "Dover", "spelthorne": "Spelthorne", "bolton": "Bolton", "newcastle-under-lyme": "Newcastle-under-Lyme", "stroud": "Stroud"}
# places the register names in its own way, from Ordnance Survey's list of place names (National Grid, hundreds of metres)
ALSO = {("winchester", "alresford"): ("New Alresford", 4588, 1327), ("winchester", "whiteley"): ("Whiteley", 4523, 1094), ("winchester", "waterlooville"): ("Waterlooville", 4682, 1093), ("west-norfolk", "tilneyandwiggenhall"): ("Tilney and Wiggenhall", 5583, 3162), ("west-norfolk", "upwellanddelph"): ("Upwell", 5505, 3028),
        ("west-norfolk", "terrington"): ("Terrington", 5551, 3203), ("west-norfolk", "emnethandoutwell"): ("Emneth and Outwell", 5504, 3055), ("west-norfolk", "walsokenwestwaltonandwalpole"): ("West Walton", 5471, 3133), ("west-norfolk", "massinghamandcastleacre"): ("Massingham and Castle Acre", 5808, 3190), ("babergh", "copdock"): ("Copdock", 6115, 2414),
        ("babergh", "milden"): ("Milden", 5951, 2462), ("babergh", "wherstead"): ("Wherstead", 6157, 2407), ("kirklees", "cumberworth"): ("Upper Cumberworth", 4204, 4087), ("kirklees", "birchencliffe"): ("Birchencliffe", 4119, 4187), ("kirklees", "scammonden"): ("Scammonden", 4045, 4163), ("kirklees", "croslandmoor"): ("Crosland Moor", 4122, 4153),
        ("horsham", "copsale"): ("Copsale", 5172, 1252), ("horsham", "wiston"): ("Wiston", 5144, 1142), ("horsham", "ifield"): ("Ifield", 5249, 1371), ("horsham", "ifieldcrawley"): ("Ifield", 5249, 1371), ("south-derbyshire", "mickleover"): ("Mickleover", 4308, 3344), ("south-derbyshire", "barrowontrent"): ("Barrow upon Trent", 4353, 3285),
        ("mid-suffolk", "winston"): ("Winston", 6182, 2615), ("mid-suffolk", "buxhall"): ("Buxhall", 6003, 2579), ("lancaster", "scotforth"): ("Scotforth", 3480, 4594), ("spelthorne", "sunbury"): ("Sunbury-on-Thames", 5101, 1700), ("spelthorne", "staines"): ("Staines-upon-Thames", 5035, 1716), ("stroud", "elmore"): ("Elmore", 3788, 2152), ("stroud", "cambridgenearslimbridge"): ("Cambridge", 3749, 2036)}
PAGE = lambda k: "/kennels-catteries-" + ("horsham-district" if k == "horsham" else k)
norm = lambda s: re.sub(r"[^a-z]", "", (s or "").lower())
REG = json.load(open(os.path.join(ROOT, "data/register.json"), encoding="utf-8"))
rings_of = lambda k: councils(AREA[k])[0]


def towns_in(k):
    b = poly_bbox(rings_of(k)); T = Data.get("names")["towns"]; out = {}; off = 0
    for p in REG["places"]:
        if p[2] != k: continue
        t = norm(p[3]); q = ALSO.get((k, t))
        if not q:
            c = [x for x in T if norm(x[0]) == t and b[0] - 9000 < x[2] * 100 < b[2] + 9000 and b[1] - 9000 < x[3] * 100 < b[3] + 9000] if t else []; q = (c[0][0], c[0][2], c[0][3]) if c else None
        if not q: off += 1; continue
        o = out.setdefault(q[0], {"n": q[0], "e": q[1] * 100, "nn": q[2] * 100, "num": 0}); o["num"] += 1
    return sorted(out.values(), key=lambda o: -o["num"]), off


def title_sub(k):
    P = [p for p in REG["places"] if p[2] == k]; five = sum(p[4] == 5 for p in P); return f"{len(P)} licensed" + (f", {five} with five stars" if five else "")


def council(job):
    u, k = job; c = REG["councils"][k]; rg = rings_of(k); T, off = towns_in(k); out = {"kind": "council", "area": c["area"], "council": c["name"], "n": sum(p[2] == k for p in REG["places"]), "off": off, "towns": [[t["n"], t["num"]] for t in T]}
    bb = list(poly_bbox(rg)); b2 = poly_bbox([[(t["e"], t["nn"]) for t in T]]) if T else bb; bb = (min(bb[0], b2[0]), min(bb[1], b2[1]), max(bb[2], b2[2]), max(bb[3], b2[3]))
    for kind, W, H, z in (("desk", 1440, 660, 1.27), ("phone", 800, 760, 2.1), ("share", 1200, 675, 1.62)):
        M = Map(bb, W, H, ST, z, (.05, .07, .05, .08) if kind != "share" else (.3, .06, .04, .08)).base().rivers(1.1).focus(rg, .5, 1.8); mx = max([t["num"] for t in T] or [1]); pl = None
        if kind == "share":
            ttl = "Kennels and catteries" ; sub = c["area"] + "\n" + title_sub(k); w, h = M.plate_size(ttl, sub, sb=31, ss=17); M.title(ttl, sub, "tl", sb=31, ss=17, reserve_only=True)
        M.ink(); true = [M.xy(t["e"], t["nn"]) for t in T]; R = [(11 + 9 * math.sqrt((t["num"] - 1) / max(mx - 1, 1))) * z for t in T]; true = M.apart(true, R)
        near = lambda x0, y0, x1, y1: any(x0 < x + r and x - r < x1 and y0 < y + r and y - r < y1 for (x, y), r in zip(true, R))
        sc = "br" if not near(W * .7, H - 62 * z, W, H) else "bl" if not near(0, H - 62 * z, W * .3, H) else "tr"; M.scalebar(sc, reserve_only=True)
        for (x, y), r in zip(true, R): M.take((x - r, y - r, x + r, y + r))
        f = font("atkb", 13.5 * z); L = []
        for t, (x, y), r in zip(T, true, R):
            w, h, b = M.size(t["n"], f)
            for tx, ty in M.spots(x, y, w, h, r + 4 * z):
                q = (tx - 2 * z, ty - 2 * z, tx + w + 2 * z, ty + h + 2 * z)
                if M.free(q): M.take(q); L.append((tx, ty, t["n"], b)); break
        M.towns_on = [t["n"] for t in T]
        M.towns(want=(7 if T else 9) if kind == "desk" else 5, area=rg); M.towns(want=7 if kind == "desk" else 3, faint=True, minbig=24000); M.towns(want=9 if kind == "desk" else 3, kinds="V", area=rg, faint=True, minbig=9000)
        M.cairo_again(); C = M.c
        for t, (x, y), r in zip(T, true, R):
            C.arc(x, y, r, 0, 7); C.set_source_rgba(*rgb("#0F4C5C", .94)); C.fill_preserve(); C.set_line_width(1.8 * z); C.set_source_rgb(1, 1, 1); C.stroke()
        M.ink()
        for t, (x, y), r in zip(T, true, R): g = font("atkb", r * 1.12 if t["num"] < 10 else r * .98); w, h, b = M.size(str(t["num"]), g); M.text(x - w / 2, y - h / 2, str(t["num"]), g, "#FFFFFF")
        for tx, ty, n_, b in L: M.text(tx, ty, n_, f, ST["ink"], ST["halo"], 2.4 * z, b)
        if kind == "share": M.title(ttl, sub, "tl", sb=31, ss=17)
        M.scalebar(sc); M.credit(CRED); key = f"kennels-catteries-{k}"; fn = {"desk": f"assets/maps/{key}-map.webp", "phone": f"assets/maps/{key}-map-phone.webp", "share": f"assets/share/{key}.jpg"}[kind]; M.save(os.path.join(SITE, fn), {"desk": 74, "phone": 71, "share": 78}[kind]); out[kind] = fn
    return u, out


def nation(job):
    u, key, ttl, sub, pets = job; P = [p for p in REG["places"] if pets is None or p[1] in (pets, "both")]; C = collections.Counter(p[2] for p in P); items = []
    for k in AREA:
        rg = rings_of(k); big = max(rg, key=len); x0, y0, x1, y1 = poly_bbox([big]); items.append({"n": REG["councils"][k]["area"].replace(" District", "").replace("Lancaster and Morecambe", "Lancaster"), "e": (x0 + x1) / 2, "nn": (y0 + y1) / 2, "num": C[k], "h": PAGE(k)})
    out = {"kind": "nation", "links": [[i["h"], f"{i['n']}: {i['num']} licensed"] for i in items], "names": [i["n"] for i in items], "n": len(P)}
    bb = poly_bbox([r for k in AREA for r in rings_of(k)])
    for kind, W, H, z in (("desk", 1440, 940, 1.27), ("phone", 800, 1040, 2.0), ("share", 1200, 675, 1.62)):
        M = Map(bb, W, H, ST, z, (.05, .05, .05, .06) if kind != "share" else (.4, .04, .02, .06)).base().edges(list(Data.get("county").values()), .6, .22)
        for k in AREA: M.path(rings_of(k))
        M.c.set_source_rgba(*rgb("#E3A21A", .75)); M.c.fill_preserve(); M.c.set_line_width(1.2 * z); M.c.set_source_rgb(*rgb(ST["edge"])); M.c.stroke(); M.ink()
        if kind == "share": M.title(ttl, sub, "tl", sb=33, ss=17, reserve_only=True)
        M.scalebar("br", reserve_only=True); pins = M.place_pins(items, r=12.5 if kind != "phone" else 11.5); out[kind + "_pins"] = pins
        M.name_pins(size=14 if kind != "phone" else 12.5, tries=200); M.towns(want=10 if kind == "desk" else 5, kinds="C", faint=True, sizes=(12.5, 11, 10)); M.draw_pins()
        if kind == "share": M.title(ttl, sub, "tl", sb=33, ss=17)
        M.scalebar("br"); M.credit(CRED); fn = {"desk": f"assets/maps/{key}-map.webp", "phone": f"assets/maps/{key}-map-phone.webp", "share": f"assets/share/{key}.jpg"}[kind]; M.save(os.path.join(SITE, fn), {"desk": 74, "phone": 71, "share": 78}[kind]); out[kind] = fn
    return u, out


def run(j): return (nation if len(j) > 2 else council)(j)


if __name__ == "__main__":
    n = len(REG["places"]); J = [(PAGE(k), k) for k in AREA]
    J += [("/#map", "licensed-kennels-and-catteries", "Licensed kennels\nand catteries", f"{n} checked in {len(AREA)} council areas", None), ("/catteries-sussex", "licensed-catteries", "Licensed catteries", "Compared by star rating", "cats"), ("/dog-kennels-sussex", "licensed-dog-kennels", "Licensed dog kennels", "Compared by star rating", "dogs")]
    p = os.path.join(ROOT, "data/pictures.json"); man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    with Pool(2) as q:
        for u, o in q.imap_unordered(run, J): man[u] = o
    json.dump(man, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print(len(man), "entries", {k: v.get("off") for k, v in man.items() if v.get("off")})
