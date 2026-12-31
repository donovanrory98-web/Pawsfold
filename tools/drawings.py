"""Draws Pawsfold's pictures: the kennel block, the star rating plates and the three kinds of boarding.
    pip install --break-system-packages cairosvg uharfbuzz fonttools pillow
    python3 tools/drawings.py
Counts come from data/register.json and rules from the guides. If a guide changes, change the words here and run it again."""
import collections, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site"); sys.path.insert(0, os.path.join(ROOT, "tools", "carto"))
from sketch import *
INK, INK2, TEAL, DEEP, SOFT, PAPER, LINE, GOLD, GOLDS, CREAM = "#17262A", "#4A5B5F", "#0F4C5C", "#0A3743", "#DCEBEC", "#EDF2F2", "#D3DFDF", "#E3A21A", "#FBF0D6", "#FBF6EA"
B, M, D = "atkb", "atk", "young"


def star(a, x, y, r, fill, stroke=None):
    p = [(x + (r if i % 2 == 0 else r * .46) * math.sin(math.pi * i / 5), y - (r if i % 2 == 0 else r * .46) * math.cos(math.pi * i / 5)) for i in range(10)]
    a.line(p, stroke, 1.5, close=True, fill=fill)


def stars(a, x, y, n_, r=11, gap=27, on=GOLD, off="#CBD6D6"):
    """x is the middle of the row."""
    for i in range(5): star(a, x + (i - 2) * gap, y, r, on if i < n_ else off)


def mirror(a, f):
    f(); a.open(transform="scale(-1 1)"); f(); a.close()


def eyes(a, x, y, r=7, iris=INK, slit=False):
    for q in (-1, 1):
        a.circle(q * x, y, r, iris)
        if slit: a.ellipse(q * x, y, r * .32, r * .82, INK)
        a.circle(q * x + r * .34, y - r * .36, r * .32, "#fff")


def dog(a, x, y, k=1.0, kind="beagle"):
    """Head and shoulders of a dog. x, y is the bridge of the nose."""
    C = {"beagle": ("#B9713A", "#FFFFFF", "#7A4522"), "lab": ("#2B3336", "#39444A", "#20272A"), "westie": ("#FFFFFF", "#F3EFE6", "#E9E3D6"), "spaniel": ("#6E3B22", "#FFFFFF", "#552B17"), "golden": ("#E0A95A", "#F2CF97", "#C68A3C")}[kind]
    coat, muz, ear = C; a.open(transform=f"translate({x} {y}) scale({k})")
    # chest and collar
    a.path("M-44 34C-58 74 -66 120 -66 170H66C66 120 58 74 44 34Z", coat if kind != "beagle" else "#FFFFFF")
    if kind == "beagle": a.path("M-44 34C-58 74 -66 120 -66 170H-30C-34 120 -30 90 -22 66Z", coat); a.path("M44 34C58 74 66 120 66 170H30C34 120 30 90 22 66Z", coat)
    if kind == "spaniel": a.path("M-22 62C-30 100 -28 140 -24 170H24C28 140 30 100 22 62Z", muz)
    a.path("M-50 70Q0 98 50 70L53 84Q0 114 -53 84Z", GOLD if kind in ("lab", "spaniel") else TEAL); a.circle(0, 104, 9, "#fff" if kind in ("lab", "spaniel") else GOLD, INK, 1.4)
    if kind == "westie":
        def e(): a.path("M-22 -44L-46 -92Q-52 -62 -48 -30Z", muz); a.path("M-28 -48L-43 -78Q-46 -58 -43 -40Z", "#EFC9BF")
        mirror(a, e); d = "M"
        P = [(58 if i % 2 else 50, i * 360 / 30) for i in range(30)]; a.poly([(r * 1.02 * math.sin(math.radians(t)), -6 + r * 1.08 * -math.cos(math.radians(t))) for r, t in P], coat)
        P = [(37 if i % 2 else 31, i * 360 / 22) for i in range(22)]; a.poly([(r * math.sin(math.radians(t)), 24 - r * .86 * math.cos(math.radians(t))) for r, t in P], muz)
    else:
        a.path("M-48 -18C-48 -66 48 -66 48 -18C48 10 38 20 34 36C28 62 -28 62 -34 36C-38 20 -48 10 -48 -18Z", coat)
        if kind == "beagle": a.path("M0 -54C10 -40 12 -20 20 -4C34 10 38 22 34 36C28 62 -28 62 -34 36C-38 22 -34 10 -20 -4C-12 -20 -10 -40 0 -54Z", muz)
        elif kind == "spaniel": a.path("M0 -54C7 -36 8 -20 14 -4C28 8 36 20 33 36C28 60 -28 60 -33 36C-36 20 -28 8 -14 -4C-8 -20 -7 -36 0 -54Z", muz)
        else: a.ellipse(0, 28, 29, 25, muz)
        if kind == "spaniel":
            def e(): a.path("M-40 -42C-66 -44 -80 -10 -78 22C-76 50 -62 62 -50 52C-42 44 -46 24 -42 8C-40 -8 -34 -24 -40 -42Z", ear); a.path("M-66 40q6 8 10 0M-70 22q6 8 12 0", None, "#3F1F10", 2, opacity=".5")
        else:
            def e(): a.path("M-34 -46C-58 -52 -74 -30 -72 2C-70 28 -58 34 -50 24C-42 12 -46 -4 -40 -18Z" if kind != "golden" else "M-34 -46C-56 -54 -72 -36 -70 -4C-68 18 -58 24 -50 14C-42 4 -44 -8 -40 -20Z", ear)
        mirror(a, e)
    eyes(a, 20, -10, 6.8, INK if kind != "lab" else "#C98A2B")
    if kind == "lab": [a.circle(q * 20, -10, 3.6, INK) for q in (-1, 1)]; [a.circle(q * 20 + 2, -12, 1.9, "#fff") for q in (-1, 1)]
    a.path("M-13 12Q0 5 13 12Q13 22 0 28Q-13 22 -13 12Z", INK if kind != "lab" else "#0E1315"); a.ellipse(-4, 12.6, 4, 2, "#fff", opacity=".45")
    a.path("M0 27V36M0 36Q-9 46 -19 39M0 36Q9 46 19 39", None, INK if kind != "lab" else "#0E1315", 2.8)
    if kind in ("golden", "beagle"): a.path("M-9 42Q0 47 9 42Q10 60 0 61Q-10 60 -9 42Z", "#E28C86"); a.line([(0, 46), (0, 55)], "#C66A66", 1.6)
    a.close()


def cat(a, x, y, k=1.0, kind="tabby"):
    C = {"tabby": ("#8C989C", "#E9EDEE", "#5E6A6F", "#D9A62B"), "ginger": ("#E08A3C", "#FCEBD6", "#BF6A22", "#5E8F6B"), "black": ("#2B3336", "#FFFFFF", "#1C2326", "#D9A62B")}[kind]
    coat, muz, str_, iris = C; a.open(transform=f"translate({x} {y}) scale({k})")
    a.path("M-34 30C-50 70 -54 110 -54 170H54C54 110 50 70 34 30Z", coat); a.path("M-16 46C-24 80 -22 120 -20 170H20C22 120 24 80 16 46Z", muz)
    def e(): a.path("M-14 -40L-46 -78Q-54 -48 -50 -14Z", coat); a.path("M-24 -42L-43 -66Q-47 -46 -45 -28Z", "#E9B7AC")
    mirror(a, e); a.path("M-52 -8C-52 -56 52 -56 52 -8C52 26 28 42 0 42C-28 42 -52 26 -52 -8Z", coat)
    if kind != "black":
        a.path("M-4 -44Q0 -30 4 -44M-18 -42Q-14 -28 -12 -26M18 -42Q14 -28 12 -26", None, str_, 5)
        def s(): a.path("M-50 0Q-40 -2 -34 4M-47 14Q-38 10 -32 14", None, str_, 4.4)
        mirror(a, s)
        def s2(): a.path("M-50 84Q-38 86 -30 94M-53 110Q-40 112 -30 120M-54 136Q-42 138 -30 146", None, str_, 5)
        mirror(a, s2)
    a.ellipse(-10, 20, 14, 12, muz); a.ellipse(10, 20, 14, 12, muz)
    for q in (-1, 1): a.ellipse(q * 21, -6, 10, 9, iris); a.ellipse(q * 21, -6, 3.4, 8, INK); a.circle(q * 21 + 3, -10, 2.4, "#fff")
    a.path("M-6 9H6Q5 16 0 18Q-5 16 -6 9Z", "#D97C73"); a.path("M0 18V23M0 23Q-6 30 -13 26M0 23Q6 30 13 26", None, INK, 2.2)
    def w(): a.path("M-22 18L-58 11M-22 22L-60 24M-22 26L-56 36", None, "#fff" if kind == "black" else INK2, 1.5, opacity=".75")
    mirror(a, w); a.path("M-34 52Q0 74 34 52L37 63Q0 88 -37 63Z", TEAL if kind != "tabby" else GOLD); a.circle(0, 80, 7, GOLD if kind != "tabby" else "#fff", INK, 1.3)
    a.close()


def paws(a, x, y, col, k=1.0, gap=38):
    for q in (-1, 1): a.rect(x + q * gap * k - 17 * k, y - 15 * k, 34 * k, 30 * k, col, INK, 2 * k, r=14 * k, stroke_opacity=".25"); [a.line([(x + q * gap * k + d * k, y + 1 * k), (x + q * gap * k + d * k, y + 10 * k)], INK, 2 * k, opacity=".5") for d in (-5, 5)]


def door(a, x, y, who, kind, n_stars=5, num=None, w=206, col=TEAL):
    """One kennel: a plate with stars, a top opening with somebody in it, and a half door. x, y is the bottom left."""
    h = 372; top = y - h; a.rect(x, top + 42, w, h - 42, DEEP, r=5); a.rect(x + 12, top + 54, w - 24, 150, "#2B6170"); a.id = getattr(a, "id", 0) + 1; cid = f"d{a.id}"
    a.clip(cid, f"M{x + 12} {top + 20}H{x + w - 12}V{top + 206}H{x + 12}Z"); a.path(f"M{x + 12} {top + 54}h{w - 24}v22h-{w - 24}Z", "#174A57")
    a.open(clip_path=f"url(#{cid})"); (dog if who == "dog" else cat)(a, x + w / 2, top + (136 if who == "dog" and kind != "westie" else 146), 1.06 if kind != "westie" else .98, kind); a.close()
    dy = top + 200; a.rect(x + 12, dy, w - 24, h - 212, col)
    for i in range(1, 6): a.line([(x + 12 + i * (w - 24) / 6, dy), (x + 12 + i * (w - 24) / 6, y - 12)], DEEP, 2.4, opacity=".6")
    a.line([(x + 18, y - 24), (x + w - 18, dy + 24)], "#1C6577", 15); a.rect(x + 12, dy, w - 24, 17, "#1C6577"); a.rect(x + 12, y - 29, w - 24, 17, "#1C6577")
    a.rect(x + w - 40, dy + 56, 20, 9, GOLD, r=3); a.circle(x + w - 22, dy + 60, 5, "#B27A0B")
    pc = {"beagle": "#fff", "lab": "#39444A", "westie": "#fff", "spaniel": "#fff", "golden": "#F2CF97", "tabby": "#E9EDEE", "ginger": "#FCEBD6", "black": "#fff"}[kind]; paws(a, x + w / 2, dy + 2, pc, .8 if who == "dog" else .66, 44)
    a.rect(x + 14, top - 6, w - 28, 40, CREAM, INK, 2.4, r=4); stars(a, x + w / 2, top + 14.5, n_stars, 12, 30)


CAST = [("dog", "beagle", 5), ("cat", "tabby", 4), ("dog", "lab", 5), ("cat", "ginger", 3), ("dog", "spaniel", 5), ("dog", "westie", 4)]


def block(cast=CAST, pad=60, W=None, tall=690, sky=PAPER, ground=True):
    """The kennel block."""
    n_ = len(cast); w = 206; gap = 26; L = n_ * w + (n_ - 1) * gap; W = W or L + 2 * pad + 60; a = Art(W, tall, sky); x0 = (W - L) / 2; g = tall - 78
    a.rect(0, g, W, tall - g, "#C9D8D4"); a.rect(0, g, W, 6, DEEP)
    for i in range(0, W, 58): a.path(f"M{i + (i % 3) * 7} {g + 34 + (i % 4) * 7}h16", None, "#A9BFB9", 4)
    a.rect(x0 - 34, g - 430, L + 68, 430, CREAM)
    for i in range(1, 15): a.line([(x0 - 34, g - 430 + i * 29), (x0 + L + 34, g - 430 + i * 29)], "#E7DEC9", 2.4)
    a.poly([(x0 - 66, g - 428), (x0 - 20, g - 556), (x0 + L + 20, g - 556), (x0 + L + 66, g - 428)], INK2)
    for r in range(1, 5): a.line([(x0 - 66 + r * 9, g - 428 - r * 25.6), (x0 + L + 66 - r * 9, g - 428 - r * 25.6)], INK, 2, opacity=".5")
    a.rect(x0 - 70, g - 436, L + 140, 15, DEEP); a.rect(x0 - 26, g - 562, L + 52, 12, DEEP)
    for i, (who, kind, s) in enumerate(cast): door(a, x0 + i * (w + gap), g, who, kind, s)
    a.rect(x0 - 34, g, L + 68, 9, DEEP); return a


def wrap(a, x, y, txt, size, font, fill, w, lh, anchor="start"):
    L, cur = [], ""
    for t in txt.split():
        if width((cur + " " + t).strip(), size, font) > w: L.append(cur); cur = t
        else: cur = (cur + " " + t).strip()
    L.append(cur)
    for i, l in enumerate(L): a.text(x, y + i * lh, l, size, font, fill, anchor)
    return y + (len(L) - 1) * lh


MEAN = [(5, "Higher standards met, low risk", "Licence for 3 years"), (4, "Higher standards met, higher risk", "2 years"), (3, "Minimum standards met, low risk", "2 years"), (2, "Minimum standards met, higher risk", "1 year"), (1, "Minor failings found", "1 year")]
WHO = [("dog", "beagle"), ("cat", "ginger"), ("dog", "spaniel"), ("cat", "tabby"), ("dog", "westie")]


def meaning(phone=False):
    """What each star rating means, on five kennel doors."""
    if not phone:
        a = Art(1600, 700); g = 440; a.rect(0, 0, 1600, g, CREAM); a.rect(0, g, 1600, 8, DEEP)
        for i in range(1, 16): a.line([(0, i * 29), (1600, i * 29)], "#E7DEC9", 2.4)
        for i, ((s_, l, y_), (who, kind)) in enumerate(zip(MEAN, WHO)):
            x = 57 + i * 316; door(a, x, g, who, kind, s_, w=222); cx = x + 111; a.text(cx, g + 62, f"{s_} star" + ("s" if s_ > 1 else ""), 38, D, TEAL, "middle"); z = wrap(a, cx, g + 104, l, 25, B, INK, 270, 33, "middle"); a.text(cx, z + 42, y_, 25, M, INK2, "middle")
        return a
    a = Art(900, 1210)
    for i, ((s_, l, y_), (who, kind)) in enumerate(zip(MEAN, WHO)):
        y = 20 + i * 238; a.rect(20, y, 860, 218, "#fff", LINE, 2, r=14); q = f"m{i}"; a.clip(q, f"M20 {y + 14}q0 -14 14 -14H250V{y + 218}H34q-14 0 -14 -14Z"); a.open(clip_path=f"url(#{q})"); a.rect(20, y, 230, 218, CREAM); a.open(transform=f"translate(20 {y + 12})"); door(a, 12, 372, who, kind, s_, w=206); a.close(); a.close()
        a.text(282, y + 66, f"{s_} star" + ("s" if s_ > 1 else ""), 44, D, TEAL); z = wrap(a, 282, y + 116, l, 34, B, INK, 570, 42); a.text(282, z + 46, y_, 32, M, INK2)
    return a


def kinds(phone=False):
    """Kennels, home boarding and a cattery."""
    T = [("Dog kennels", "25 dogs or fewer for each member of staff"), ("Home boarding", "10 dogs or fewer for each carer"), ("Cattery", "A pen with a run at least 1.8m high")]
    def panel(i):
        b = Art(510, 430); g = 352
        if i == 0:
            b.rect(0, 0, 510, 430, "#D8E8EA"); b.rect(0, g, 510, 78, "#C9D8D4"); b.rect(20, 0, 470, g, CREAM); [b.line([(20, y), (490, y)], "#E7DEC9", 2.4) for y in range(24, g, 29)]
            b.open(transform="translate(54 12) scale(.916)"); door(b, 0, 371, "dog", "beagle", 5); door(b, 232, 371, "dog", "golden", 4); b.close(); b.rect(0, g, 510, 6, DEEP)
        if i == 1:
            b.rect(0, 0, 510, 430, GOLDS); b.rect(0, g, 510, 78, "#D9C7A3"); b.rect(0, g - 8, 510, 9, "#fff"); b.rect(60, 48, 120, 110, "#CFE3E8", INK, 4); b.line([(120, 48), (120, 158)], INK, 3); b.rect(52, 158, 136, 9, "#fff", INK, 2.4)
            b.rect(300, 60, 90, 70, "#fff", INK, 3); b.path("M308 122l22 -28 16 18 12 -14 24 24Z", SOFT); b.line([(452, 344), (452, 150)], INK2, 5); b.path("M424 150l12 -44h32l12 44Z", GOLD); b.rect(434, 342, 36, 9, INK2, r=3)
            b.path("M92 336v-84q0 -26 26 -26h226q26 0 26 26v84Z", TEAL); b.rect(66, 268, 44, 76, "#1C6577", r=16); b.rect(352, 268, 44, 76, "#1C6577", r=16); b.rect(104, 296, 254, 44, "#1C6577", r=8); b.line([(231, 298), (231, 338)], DEEP, 3); b.rect(84, 342, 14, 12, INK); b.rect(364, 342, 14, 12, INK)
            b.clip("so", "M60 100H400V300H60Z"); b.open(clip_path="url(#so)"); dog(b, 178, 232, .98, "spaniel"); b.close(); paws(b, 178, 298, "#fff", .8, 40)
        if i == 2:
            b.rect(0, 0, 510, 430, "#E6EFE6"); b.rect(0, g, 510, 78, "#C9D8D4"); b.rect(40, 46, 176, g - 46, CREAM, INK, 4); [b.line([(42, y), (214, y)], "#E7DEC9", 2.4) for y in range(75, g, 29)]
            b.rect(216, 46, 236, g - 46, "#fff", INK, 4, fill_opacity=".55"); [b.line([(x, 48), (x, g - 2)], "#8FA7A9", 1.6) for x in range(236, 452, 20)]; [b.line([(218, y), (450, y)], "#8FA7A9", 1.6) for y in range(66, g, 20)]; b.rect(30, 34, 436, 14, DEEP)
            b.rect(56, 236, 146, 11, INK2); b.line([(74, 247), (74, 276)], INK2, 5); b.line([(184, 247), (184, 276)], INK2, 5); b.path("M66 236q0 -26 32 -26h62q32 0 32 26Z", GOLD); b.clip("ct", "M40 40H216V236H40Z"); b.open(clip_path="url(#ct)"); cat(b, 128, 172, .86, "tabby"); b.close(); b.path("M66 236q8 -14 32 -14h62q24 0 32 14Z", "#C98A10")
            b.rect(262, 214, 130, 10, INK2); b.clip("cu", "M216 48H452V215H216Z"); b.open(clip_path="url(#cu)"); cat(b, 326, 150, .8, "ginger"); b.close(); paws(b, 326, 216, "#FCEBD6", .5, 40)
            b.line([(484, 50), (484, g - 2)], TEAL, 4); [b.line([(474, y), (494, y)], TEAL, 4) for y in (50, g - 2)]; b.rect(0, g, 510, 6, DEEP)
        return b
    a = Art(1600, 600) if not phone else Art(900, 1070)
    for i, (t, l) in enumerate(T):
        p = panel(i); body = f'<defs>{"".join(p.defs)}</defs>{"".join(p.o)}'.replace('id="d', f'id="k{i}d').replace("url(#d", f"url(#k{i}d")
        if not phone: x = 25 + i * 520; a.raw(f'<svg x="{x}" y="20" width="510" height="430" viewBox="0 0 510 430">{body}</svg>'); a.text(x, 504, t, 38, D, TEAL); a.text(x, 546, l, 25, M, INK2)
        else: y = 16 + i * 350; a.raw(f'<svg x="16" y="{y}" width="386" height="326" viewBox="0 0 510 430">{body}</svg>'); a.text(432, y + 110, t, 46, D, TEAL); wrap(a, 432, y + 162, l, 33, M, INK2, 440, 42)
    return a


def tally(phone=False):
    """Every rated business we have read, one small door each."""
    R = json.load(open(os.path.join(ROOT, "data/register.json"), encoding="utf-8")); C = collections.Counter(p[4] for p in R["places"]); per, dw, dh, gx = (42, 19, 30, 28) if not phone else (24, 24, 38, 35.4); rows = {s_: -(-C[s_] // per) for s_ in range(1, 6)}
    lh = dh + 9; H = sum(rows.values()) * lh + 5 * (34 if not phone else 92) + 30; a = Art(1600 if not phone else 900, int(H)); y = 30
    for s_ in range(5, 0, -1):
        if not phone: stars(a, 116, y + 15, s_, 15, 36); a.text(232, y + 28, str(C[s_]), 40, D, TEAL); x0 = 380
        else: stars(a, 110, y + 22, s_, 17, 41); a.text(232, y + 36, str(C[s_]), 44, D, TEAL); y += 62; x0 = 26
        for i in range(C[s_]):
            x, yy = x0 + (i % per) * gx, y + (i // per) * lh; a.rect(x, yy, dw, dh, DEEP if s_ < 4 else TEAL, r=2); a.rect(x + dw * .16, yy + dh * .1, dw * .68, dh * .34, GOLD if s_ == 5 else "#9FC0C6"); a.circle(x + dw * .76, yy + dh * .66, dw * .07, GOLDS)
        y += rows[s_] * lh + (34 if not phone else 30)
    return a, C


def card(title, sub, src, crop):
    """A share picture: a few words beside a close-up of a drawing."""
    a = Art(1200, 675); b = src; x, y, w = crop
    a.raw(f'<svg x="540" y="0" width="660" height="675" viewBox="{x} {y} {w} {w * 675 / 660:.1f}" preserveAspectRatio="xMidYMid slice"><defs>{"".join(b.defs)}</defs>{"".join(b.o)}</svg>'); a.rect(0, 0, 540, 675, TEAL); L = title.split("|"); size = min([62] + [62 * 452 / max(width(l, 62, D), 1) for l in L]); y = 150
    for l in L: a.text(46, y, l, size, D, "#fff"); y += size * 1.18
    y += 6
    for l in sub.split("|"): a.text(46, y, l, 29, M, SOFT); y += 40
    a.path("M64 604q14 0 19 13 4 12 -8 13 -11 -3 -22 0 -12 -1 -8 -13 5 -13 19 -13Z", GOLD); [a.ellipse(64 + dx, 604 + dy, 6, 8, GOLD) for dx, dy in ((-21, -2), (-8, -14), (8, -14), (21, -2))]
    a.text(102, 624, "pawsfold.co.uk", 28, B, "#fff"); return a


def rabbit(a, x, y, k=1.0, kind="agouti"):
    """Head, ears and shoulders of a rabbit. x, y is the bridge of the nose."""
    coat, muz, inner = {"agouti": ("#A78A6B", "#F2E8DA", "#E9B7AC"), "grey": ("#8C989C", "#EDF1F1", "#E9B7AC")}[kind]; a.open(transform=f"translate({x} {y}) scale({k})")
    a.path("M-36 30C-56 72 -62 120 -62 170H62C62 120 56 72 36 30Z", coat); a.path("M-18 48C-30 84 -30 124 -26 170H26C30 124 30 84 18 48Z", muz)
    def e(): a.path("M-8 -34C-34 -58 -46 -112 -30 -128C-12 -138 -2 -86 0 -42Z", coat); a.path("M-13 -46C-28 -66 -36 -104 -27 -114C-16 -118 -9 -82 -8 -50Z", inner)
    mirror(a, e); a.path("M-46 -4C-46 -52 46 -52 46 -4C46 30 26 48 0 48C-26 48 -46 30 -46 -4Z", coat)
    for q in (-1, 1): a.ellipse(q * 11, 24, 16, 14, muz); a.ellipse(q * 27, -6, 10, 11, muz)
    eyes(a, 27, -6, 7.6); a.rect(-5, 34, 10, 12, "#fff", INK2, 1.2, r=2); a.path("M-7 12H7Q5 20 0 21Q-5 20 -7 12Z", "#D97C73"); a.path("M0 21V28M0 28Q-6 35 -14 31M0 28Q6 35 14 31", None, INK, 2.2)
    def w(): a.path("M-24 22L-60 15M-24 26L-61 29M-24 30L-56 42", None, INK2, 1.5, opacity=".7")
    mirror(a, w); a.close()


def guinea(a, x, y, k=1.0):
    """Head and shoulders of a guinea pig."""
    a.open(transform=f"translate({x} {y}) scale({k})"); a.path("M-50 10C-78 40 -84 90 -84 170H84C84 90 78 40 50 10Z", "#C8843F"); a.path("M20 20C60 30 84 90 84 170H18C10 110 8 60 20 20Z", "#2B3336")
    def e(): a.path("M-34 -34C-66 -46 -74 -14 -58 -2C-48 4 -38 -10 -34 -34Z", "#8A5226"); a.path("M-40 -28C-58 -34 -62 -14 -54 -8C-48 -6 -42 -16 -40 -28Z", "#E9B7AC")
    mirror(a, e); a.path("M-54 4C-54 -52 54 -52 54 4C54 40 30 56 0 56C-30 56 -54 40 -54 4Z", "#C8843F"); a.path("M8 -37C42 -36 54 -18 54 4C54 32 40 48 22 53C26 24 24 -10 8 -37Z", "#2B3336")
    a.path("M-9 -38C-3 -20 -3 0 -16 18C-26 32 -22 52 0 56C22 52 26 32 16 18C3 0 3 -20 9 -38Z", "#FFFFFF"); a.circle(31, -8, 10, "#4B565A"); eyes(a, 31, -8, 7); a.path("M-8 22H8Q6 31 0 32Q-6 31 -8 22Z", "#D97C73"); a.path("M0 32V38M0 38Q-6 44 -13 40M0 38Q6 44 13 40", None, INK, 2.2)
    def w(): a.path("M-22 32L-54 28M-22 36L-55 41", None, INK2, 1.5, opacity=".7")
    mirror(a, w); a.close()


def hutch():
    """A wooden hutch with a rabbit and a guinea pig looking out."""
    a = Art(620, 690, PAPER); g = 612; a.rect(0, g, 620, 78, "#C9D8D4"); a.rect(0, g, 620, 6, DEEP); [a.path(f"M{i + (i % 3) * 7} {g + 34 + (i % 4) * 7}h16", None, "#A9BFB9", 4) for i in range(0, 620, 58)]
    for x in (96, 494): a.rect(x, 520, 30, 92, "#7A4F2C")
    a.rect(70, 214, 480, 330, "#C08A56"); [a.line([(70, y), (550, y)], "#A87443", 2.4) for y in range(248, 540, 34)]; a.poly([(34, 220), (78, 128), (542, 128), (586, 220)], INK2); a.rect(30, 212, 560, 16, DEEP); a.line([(56, 176), (564, 176)], INK, 2, opacity=".5")
    for i, (x, w, f) in enumerate(((96, 210, lambda: rabbit(a, 201, 406, .98)), (330, 194, lambda: guinea(a, 427, 416, .92)))):
        a.rect(x, 252, w, 250, "#4A3423"); a.clip(f"h{i}", f"M{x} 252H{x + w}V502H{x}Z"); a.open(clip_path=f"url(#h{i})"); f(); [a.path(f"M{x + j * 13} 502q{(-1) ** j * 9} -{18 + (j * 7) % 13} {(-1) ** j * 3} -{30 + (j * 5) % 15}", None, GOLD if j % 2 else "#C9952B", 4) for j in range(1, w // 13 + 1)]; a.close()
        a.rect(x, 252, w, 250, None, "#8A5A32", 10)
    a.rect(524, 300, 24, 74, "#CFE3E8", INK, 2.4, r=6); a.line([(536, 374), (536, 392)], INK, 4); a.rect(84, 514, 452, 16, "#8A5A32"); return a


ROOMS = [("Maggie's Kitties", "Cage", 1.18, .58, "£18 a day", 1), ("The Warren", "Indoor hutch", 2.44, .61, "£19 a night", 1), ("Maggie's Kitties", "Enclosure 2", 2.55, 1.0, "£25 a day", 2), ("The Warren", "Cottage", 2.44, 1.83, "From £25 a night", 2), ("The Warren", "Penthouse", 3.05, 2.44, "From £29 a night", 2)]


def bun(a, x, y, m, turn=0, col="#A78A6B"):
    """A rabbit from above, 40cm long at m pixels to the metre."""
    k = .4 * m / 100; a.open(transform=f"translate({n(x)} {n(y)}) rotate({turn}) scale({k:.3f})"); a.circle(-46, 0, 10, "#fff"); a.ellipse(-8, 0, 38, 25, col); a.ellipse(34, 0, 20, 16, col); a.ellipse(16, -9, 20, 6, "#8A6F53"); a.ellipse(16, 9, 20, 6, "#8A6F53"); a.close()


def rooms(phone=False):
    """How big the pens are, all to one scale, next to the guidance for two rabbits at home."""
    size = lambda w, d: f"{w:.1f}m by {d:.1f}m".replace(".0m", "m")
    def pen(a, x, y, w, d, m, home=False, k=2):
        W, H = w * m, d * m
        if home: a.rect(x, y, W, H, SOFT, TEAL, 4, r=4, stroke_dasharray="14 9")
        else: a.rect(x, y, W, H, GOLDS, INK, 4, r=4); [a.path(f"M{n(x + W * (.08 + .13 * i))} {n(y + H * (.2 + (i * 37 % 60) / 100))}l{m * .07:.1f} -{m * .05:.1f}", None, "#D9B451", 3) for i in range(7)]
        a.open(); bun(a, x + W * (.3 if k > 1 else .5), y + H * (.5 if d < .8 else .36), m, 0 if d < .8 else -18)
        if k > 1: bun(a, x + W * .72, y + H * .66, m, 24, "#8C989C")
        a.close()
    L = [("Guidance at home", "For two rabbits", 3.0, 1.8, "Scottish Government", 2)] + ROOMS
    if not phone:
        a = Art(1600, 520); m = 78; base = 260
        for i, (who, what, w, d, pr, k) in enumerate(L):
            cx = 146 + i * 262; pen(a, cx - w * m / 2, base - d * m, w, d, m, not i, k); y = base + 48; a.text(cx, y, who, 29, D, TEAL, "middle"); a.text(cx, y + 40, what, 25, B, INK, "middle"); a.text(cx, y + 76, size(w, d), 25, M, INK2, "middle"); a.text(cx, y + 120, pr, 25 if i else 23, B if i else M, INK if i else INK2, "middle")
        a.line([(20, 480), (20 + m, 480)], INK, 4); [a.line([(x, 472), (x, 488)], INK, 4) for x in (20, 20 + m)]; a.text(34 + m, 489, "1 metre", 24, M, INK2); return a
    m = 112; hs = [max(q[3] * m, 150) + 46 for q in L]; a = Art(900, int(sum(hs)) + 70); y = 20
    for i, ((who, what, w, d, pr, k), h) in enumerate(zip(L, hs)):
        pen(a, 16, y, w, d, m, not i, k); a.text(400, y + 34, who, 40, D, TEAL); a.text(400, y + 78, what, 33, B, INK); a.text(400, y + 118, size(w, d), 32, M, INK2); a.text(400, y + 158, pr, 33, B if i else M, INK if i else INK2); y += h
    a.line([(18, y + 14), (18 + m, y + 14)], INK, 4); [a.line([(x, y + 4), (x, y + 24)], INK, 4) for x in (18, 18 + m)]; a.text(34 + m, y + 25, "1 metre", 32, M, INK2); return a


two = lambda *c: block([dict((k[1], k) for k in CAST + [("dog", "golden", 4)])[x] for x in c], W=620)
DOGS, CATS, BOTH, PUPS = (lambda: two("beagle", "spaniel")), (lambda: two("tabby", "ginger")), (lambda: two("beagle", "tabby")), (lambda: two("golden", "westie"))
Z = (20, 60, 580)
PAGES = {   # page: (file name, drawing, share words, share drawing and close-up, description, caption)
    "/": ("licensed-kennels-and-catteries-home", "three", ("Licensed kennels|and catteries", "Checked against the|council's own register", BOTH, Z), "Drawing of a kennel block with a beagle, a tabby cat and a spaniel looking over the doors, each with a council star rating above", ""),
    "/guides/kennel-and-cattery-star-ratings": ("what-kennel-star-ratings-mean", meaning, ("What the stars|mean", "Kennel and cattery|ratings, explained", DOGS, Z), "The five kennel and cattery star ratings: 5 stars, higher standards and low risk, 3 year licence; 4 stars, higher standards and higher risk; 3 stars, minimum standards and low risk; 2 stars, minimum standards and higher risk; 1 star, minor failings", "How a council decides the stars and how long the licence lasts. From Defra's guidance for councils in England. Higher risk can just mean a newer business."),
    "/guides/kennels-or-home-boarding": ("kennels-home-boarding-or-cattery", kinds, ("Kennels, home|boarding or|a cattery?", "Which is right|for your pet", (lambda: two("golden", "ginger")), Z), "Drawing comparing dog kennels, home boarding in a living room and a cattery pen with an outside run", "The three kinds of licensed boarding in England, and one rule each must follow."),
    "/kennel-cattery-star-ratings-by-council": ("kennel-star-ratings-tally", tally, ("Star ratings,|council by|council", "What 20 registers show", (lambda: two("lab", "tabby")), Z), "", "Each small door is one licensed business whose council publishes its rating."),
    "/guides/kennel-prices": ("dog-kennel-prices", None, ("What do dog|kennels cost?", "Licensed kennels' own|prices, side by side", DOGS, Z)), "/guides/cattery-prices": ("cattery-prices", None, ("What does a|cattery cost?", "Licensed catteries' own|prices, side by side", CATS, Z)),
    "/guides/vaccinations-for-kennels-and-catteries": ("vaccinations-for-kennels", None, ("Vaccinations|for kennels|and catteries", "What the law asks for,|and what kennels add", BOTH, Z)), "/guides/long-stay-cat-boarding": ("long-stay-cat-boarding", None, ("Boarding a cat|for a month|or longer", "What it costs, and who|gives a discount", (lambda: two("tabby", "ginger")), Z)),
    "/guides/dog-day-care-prices": ("dog-day-care-prices", None, ("What does dog|day care cost?", "134 day cares' own|prices, by region", (lambda: two("golden", "spaniel")), Z)),
    "/guides/rabbit-and-guinea-pig-boarding": ("rabbit-and-guinea-pig-boarding", rooms, ("Rabbit and|guinea pig|boarding", "What it costs, and how|much room they get", hutch, Z), "Floor plans to one scale. Scottish Government guidance for two rabbits at home, 3m by 1.8m. Maggie's Kitties cage, 1.2m by 0.6m, £18 a day. The Warren's indoor hutch, 2.4m by 0.6m, £19 a night. Maggie's Kitties enclosure 2, 2.5m by 1m, £25 a day. The Warren's Cottage, 2.4m by 1.8m, from £25 a night. The Warren's Penthouse, 3m by 2.4m, from £29 a night", "Five pens at two places, drawn to one scale from the sizes on their websites. The rabbits are 40cm long."),
    "/guides/questions-to-ask-before-booking-kennels": ("questions-to-ask-a-kennel", None, ("Questions to ask|before you book", "For kennels|and catteries", (lambda: two("spaniel", "westie")), Z)), "/guides/": ("pet-boarding-guides", None, ("Pet boarding|guides", "Star ratings, costs|and what to ask", (lambda: two("westie", "tabby")), Z)),
    "/about": ("about-pawsfold", None, ("How we check", "Every listing comes from|a council register", (lambda: two("lab", "ginger")), Z)), "/list-your-business": ("list-your-kennel-or-cattery", None, ("Run a kennel|or cattery?", "Add your details", (lambda: two("beagle", "ginger")), Z)), "/privacy": ("privacy", None, ("Privacy|notice", "", BOTH, Z)),
    "/whats-on": ("dog-events-uk", None, ("Dog events|in the UK", "Shows, walks and|days out", (lambda: two("spaniel", "golden")), Z)), "/puppy-yoga": ("puppy-yoga-uk", None, ("Puppy yoga|in the UK", "Where it runs, and what|to ask first", PUPS, Z)), "/puppy-therapy-for-workplaces": ("puppy-therapy-for-workplaces", None, ("Puppies in the|workplace", "Who comes to you, and|how to plan it", (lambda: two("golden", "beagle")), Z)),
    "/kennels/winterpick-cattery": ("winterpick-cattery", None, ("Winterpick|Cattery", "Licensed by Horsham|District Council", CATS, Z)), "/kennels/nutwood-cattery": ("nutwood-cattery", None, ("Nutwood|Cattery", "Licensed by Horsham|District Council", (lambda: two("ginger", "tabby")), Z)), "/kennels/acorn-cattery": ("acorn-cattery", None, ("Acorn|Cattery", "Licensed by Horsham|District Council", (lambda: two("ginger", "tabby")), Z)),
    "/kennels/copsale-cattery": ("copsale-cattery", None, ("Copsale|Cattery", "Licensed by Horsham|District Council", CATS, Z)), "/kennels/hammerpond-kennels-and-cattery": ("hammerpond-kennels-and-cattery", None, ("Hammerpond|Kennels|and Cattery", "Licensed by Horsham|District Council", BOTH, Z)),
    "/kennels/leander-international-kennels": ("leander-international-kennels", None, ("Leander|International|Kennels", "Licensed by Mid Sussex|District Council", (lambda: two("golden", "spaniel")), Z)), "/kennels/hilltops-cattery-ltd": ("hilltops-cattery", None, ("Hilltops|Cattery", "Licensed by Canterbury|City Council", CATS, Z)),
}


if __name__ == "__main__":
    p = os.path.join(ROOT, "data/pictures.json"); man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    for u, v in PAGES.items():
        key, fn, (t, sub, src, crop) = v[:3]; e = {"kind": "drawing", "share": f"assets/share/{key}.jpg"}; save(card(t, sub, src(), crop).image(1200), os.path.join(SITE, e["share"]), 86)
        if fn:
            e.update(alt=v[3], cap=v[4]); d, f = f"assets/drawings/{key}.webp", f"assets/drawings/{key}-phone.webp"
            if fn == "three": save(block([CAST[0], CAST[1], CAST[4]], W=860).image(1200), os.path.join(SITE, d), 86)
            else:
                r, q = fn(False), fn(True)
                if fn is tally: C = r[1]; r, q = r[0], q[0]; e["alt"] = "Chart of kennel and cattery star ratings, one door for each licensed business: " + ", ".join(f"{C[i]} with {i} star" + ("s" if i > 1 else "") for i in range(5, 0, -1))
                save(r.image(1600), os.path.join(SITE, d), 86); save(q.image(900), os.path.join(SITE, f), 86); e["phone"] = f
            e["desk"] = d
        man[u] = e
    json.dump(man, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print(len(man), "entries")
