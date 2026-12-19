
# ==================================================================== ref style (reel38): charcoal grain, headline text, UI cards, lime pills, orbit ring
CHAR = (17, 18, 14)
_GRAIN = None
def _grain():
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(7); _GRAIN = []
        for i in range(4):
            g = rng.normal(0, 1, (H // 2, W // 2)).astype("float32")
            g = np.asarray(Image.fromarray(np.clip(g * 40 + 128, 0, 255).astype("uint8")).resize((W, H), Image.BILINEAR)).astype("float32") - 128
            _GRAIN.append(g * .09)
    return _GRAIN

_VIG = None
def _vig():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype("float32")
        r = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .48) / (H * .62)) ** 2)
        _VIG = np.clip(1.0 - .55 * r ** 2.2, .35, 1.0)[..., None]
    return _VIG

_GLOW = {}
def _glow_spr(r, col):
    key = (r, col)
    if key not in _GLOW:
        s = int(r * 2.4); im = Image.new("L", (s, s), 0); d = ImageDraw.Draw(im)
        d.ellipse((s / 2 - r * .55, s / 2 - r * .55, s / 2 + r * .55, s / 2 + r * .55), fill=255)
        m = im.filter(ImageFilter.GaussianBlur(r * .38))
        spr = Image.new("RGBA", (s, s), col + (0,)); spr.putalpha(m); _GLOW[key] = spr
    return _GLOW[key]

def char_bg(t, gx=None, gy=None, a=.55, col=(150, 190, 20)):
    """charcoal with film grain, a soft drifting lime glow and a vignette (from the reference reels)"""
    gx = gx if gx is not None else 300 + 120 * math.sin(t * .11)
    gy = gy if gy is not None else 1250 + 90 * math.cos(t * .09)
    L = Image.new("RGBA", (W, H), CHAR + (255,))
    g = _glow_spr(700, col); g2 = g.copy(); g2.putalpha(g.getchannel("A").point(lambda v: int(v * a)))
    L.alpha_composite(g2, (int(gx - g.width / 2), int(gy - g.height / 2)))
    A = np.asarray(L.convert("RGB")).astype("float32")
    A = A * _vig() + _grain()[int(t * 12) % 4][..., None]
    return Image.fromarray(np.clip(A, 0, 255).astype("uint8")).convert("RGB")

def lime_punch(t):
    """full lime frame with grain, for punch lines (as in the references)"""
    A = np.zeros((H, W, 3), "float32"); A[:] = (206, 244, 30)
    A = A * (0.9 + .1 * _vig()) + _grain()[int(t * 12) % 4][..., None] * .8
    return Image.fromarray(np.clip(A, 0, 255).astype("uint8")).convert("RGB")

# ------------------------------------------------------------------ headline: sentence-case words appear as spoken
def _sans(s): return ID("SemiBold", s)
def _serif(s): return CG(int(s * 1.16), 600)
@functools.lru_cache(maxsize=3000)
def _bword(w, f, col):
    """word sprite whose box is symmetric around the cap height, so every word shares one baseline when centred"""
    bh = f.getbbox("H"); bp = f.getbbox(w); ex = max(0, bp[3] - bh[3], bh[1] - bp[1]); pad = 4
    top, bot = bh[1] - ex, bh[3] + ex
    m = Image.new("L", (bp[2] - bp[0] + 2 * pad, bot - top + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - bp[0], pad - top), w, font=f, fill=255)
    im = Image.new("RGBA", m.size, col + (255,)); im.putalpha(m); return im

def _word(w, style, size, dark):
    ink = (22, 26, 6) if dark else BONE
    if style == "i": return _bword(w, _serif(size), (60, 80, 0) if dark else HOT)
    if style == "h":
        tx = T(w, _sans(size), (16, 18, 6)); pad = int(size * .14)
        im = Image.new("RGBA", (tx.width + 2 * pad, tx.height + pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, pad * .3, im.width - 1, im.height - 1), radius=int(size * .12), fill=((22, 26, 6) if dark else EMBER) + (255,))
        if dark: tx = T(w, _sans(size), EMBER)
        im.alpha_composite(tx, (pad, int(pad * .3))); return im
    if style == "d": return _bword(w, _sans(size), (70, 90, 10) if dark else (120, 118, 112))
    if style == "r": return _bword(w, _sans(size), (150, 30, 20) if dark else BLOOD)
    return _bword(w, _sans(size), ink)

def _parse(seg):
    out = []
    for tok in seg.split(" "):
        if not tok: continue
        if tok.startswith("*") and tok.endswith("*"): out.append((tok.strip("*"), "i"))
        elif tok.startswith("[") and tok.endswith("]"): out.append((tok[1:-1], "h"))
        elif tok.startswith("~") and tok.endswith("~"): out.append((tok.strip("~"), "d"))
        elif tok.startswith("!") and tok.endswith("!"): out.append((tok.strip("!"), "r"))
        else: out.append((tok, "s"))
    return out

def head(L, segs, t, x=72, y=290, size=64, wrap=936, lh=1.2, until=None, dark=False, center=False):
    """segs: [(text, t0), ...]; *italic serif*, [highlight], ~dim~, !red!. Words rise in one by one from each t0."""
    words = []
    for seg, t0 in segs:
        for j, (w, st) in enumerate(_parse(seg)): words.append((w, st, t0 + j * .07))
    ko = 1.0 if until is None else 1 - tw(t, until, .35)
    if ko <= 0: return
    sp = size * .28; lines = [[]]; cx = 0
    for w, st, t0 in words:
        im = _word(w, st, size, dark)
        if cx + im.width > wrap and lines[-1]: lines.append([]); cx = 0
        lines[-1].append((im, t0, cx)); cx += im.width + sp
    for li, line in enumerate(lines):
        lw = line[-1][2] + line[-1][0].width if line else 0
        ox = x + (wrap - lw) / 2 if center else x
        yy = y + li * size * lh
        for im, t0, px in line:
            k = tw(t, t0, .45, "power3.out")
            if k <= 0: continue
            put(L, im, ox + px + im.width / 2, yy + 26 * (1 - k), 1, k * ko)

# ------------------------------------------------------------------ UI parts
def ui_card(L, x, y, w, h, t, t0, title=None, tag=None, k_out=1.0, tilt=0.0, border=None):
    """a dark rounded card with a soft shadow, a small caps title and an optional tag; pops in"""
    k = tw(t, t0, .6, "back.out(1.3)") * k_out
    if k <= 0: return 0
    sc = lerp(.92, 1, k); yy = y + 40 * (1 - k)
    im = Image.new("RGBA", (int(w) + 60, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 40, w + 30, h + 40), radius=26, fill=(0, 0, 0, 120))
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, w + 30, h + 30), radius=26, fill=(30, 31, 27, 250), outline=(border or (64, 66, 58)) + (255,), width=3)
    if title: im.alpha_composite(T(title, SL(22, "Bold"), BONE, track=1), (56, 52))
    if tag: tg = T(tag, SL(15, "SemiBold"), ASH, track=3); im.alpha_composite(tg, (int(w) + 4 - tg.width, 58))
    put(L, im, x, yy, sc, k, rot=tilt)
    return k

def lime_pill(L, num, text, x, y, w, t, t0, check_t=None, col=None, dark_text=None, h=78, k_out=1.0):
    """the reference's lime step bar: number chip + bold caps label, slides in; optional check"""
    k = tw(t, t0, .6, "expo.out") * k_out
    if k <= 0: return
    col = col or EMBER; ink = dark_text or (16, 18, 6)
    im = Image.new("RGBA", (int(w), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=col + (255,))
    d.rounded_rectangle((12, 12, 12 + h - 24, h - 12), radius=10, fill=ink + (255,))
    n = T(num, SL(26, "Bold"), col); im.alpha_composite(n, (12 + (h - 24 - n.width) // 2, (h - n.height) // 2))
    tx = T(text, SL(32, "Bold"), ink, track=1); im.alpha_composite(tx, (h + 14, (h - tx.height) // 2))
    put(L, im, x - 120 * (1 - k) + w / 2, y, 1, k)
    if check_t is not None:
        kc = tw(t, check_t, .45, "back.out(2)")
        if kc > 0: put(L, icon("check", 44, ink, 3.2), x + w - 46, y, lerp(1.6, 1, kc), kc * k)

def check_row(L, text, x, y, w, t, t0, state_t=None, good=True, size=30):
    """a row: circle + label; the circle fills with a lime check (or a red cross) at state_t"""
    k = tw(t, t0, .5, "power3.out")
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); xx = x + 40 * (1 - k)
    d.rounded_rectangle((xx, y - 34, xx + w, y + 34), radius=16, fill=(38, 39, 34, int(230 * k)), outline=(70, 72, 64, a), width=2)
    ks = tw(t, state_t, .4, "back.out(2)") if state_t is not None else 0
    cc = (EMBER if good else BLOOD)
    d.ellipse((xx + 18, y - 18, xx + 54, y + 18), outline=(cc if ks > 0 else ASH) + (a,), width=3)
    if ks > 0:
        d.ellipse((xx + 18, y - 18, xx + 54, y + 18), fill=cc + (int(255 * ks),))
        put(L, icon("check" if good else "x", 26, (16, 18, 6), 3.4), xx + 36, y, lerp(1.5, 1, ks), ks)
    put(L, T(text, SL(size, "SemiBold"), BONE if ks == 0 or good else (240, 200, 190)), xx + 76 + T(text, SL(size, "SemiBold"), BONE).width / 2, y, 1, k)

def status_row(L, text, x, y, w, t, t0, st_t, kind):
    """a row with a status on the right: kind = open | closed | chained"""
    k = tw(t, t0, .5, "power3.out")
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); xx = x + 40 * (1 - k)
    d.rounded_rectangle((xx, y - 46, xx + w, y + 46), radius=18, fill=(34, 35, 31, int(235 * k)), outline=(70, 72, 64, a), width=2)
    put(L, T(text, SL(30, "Bold"), BONE, track=1), xx + 36 + T(text, SL(30, "Bold"), BONE, track=1).width / 2, y, 1, k)
    ks = tw(t, st_t, .5, "back.out(1.8)")
    rx = xx + w - 110
    if kind == "open":
        q = E("power3.out")(_pin_((t - st_t) / .5))
        d.rounded_rectangle((rx - 50, y - 24, rx + 50, y + 24), radius=24, fill=(lerp(60, 206, q), lerp(62, 244, q), lerp(56, 30, q), a))
        cx = lerp(rx - 26, rx + 26, q); d.ellipse((cx - 19, y - 19, cx + 19, y + 19), fill=(16, 18, 6, a) if q > .5 else (200, 200, 190, a))
        if ks > 0: label(L, "OPEN", rx, y + 40, t, st_t + .1, EMBER, 14)
    elif kind == "closed":
        if ks > 0: put(L, icon("lock", 54, BLOOD, 2.6), rx, y - 6 * (1 - ks), lerp(1.5, 1, ks), ks); label(L, "CLOSED", rx, y + 40, t, st_t + .1, BLOOD, 14)
    else:
        if ks > 0: put(L, icon("link", 56, (240, 200, 120), 2.6), rx, y, lerp(1.5, 1, ks), ks, rot=20 * (1 - ks)); label(L, "CHAINED", rx, y + 40, t, st_t + .1, (240, 200, 120), 14)
    if ks > 0 and t - st_t < .8: shock(L, rx, y, t, st_t, 120, EMBER if kind == "open" else BLOOD, 1, .6, 3)

def hourglass(L, x, y, s, t, k, flow, col=None):
    """a lime hourglass; flow 0..1 moves the sand from top to bottom with a falling stream"""
    if k <= 0: return
    col = col or EMBER; d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); w = s * .62; h = s
    top, bot = y - h / 2, y + h / 2
    d.rounded_rectangle((x - w / 2 - 14, top - 16, x + w / 2 + 14, top), radius=6, fill=col + (a,))
    d.rounded_rectangle((x - w / 2 - 14, bot, x + w / 2 + 14, bot + 16), radius=6, fill=col + (a,))
    # glass outline
    L_ = [(x - w / 2, top + 4), (x - 10, y - 6), (x - 10, y + 6), (x - w / 2, bot - 4)]
    R_ = [(x + w / 2, top + 4), (x + 10, y - 6), (x + 10, y + 6), (x + w / 2, bot - 4)]
    d.line(L_, fill=BONE + (int(200 * k),), width=5, joint="curve"); d.line(R_, fill=BONE + (int(200 * k),), width=5, joint="curve")
    # top sand: triangle shrinking
    ft = 1 - flow
    if ft > .02:
        hh = (h / 2 - 16) * ft; yt = y - 10 - hh; half = (w / 2 - 8) * (hh / (h / 2 - 10))
        d.polygon([(x - half, yt), (x + half, yt), (x, y - 8)], fill=col + (a,))
    if flow > .02:
        hh = (h / 2 - 16) * flow; half = (w / 2 - 10); yb = bot - 6 - hh
        d.polygon([(x - half, bot - 6), (x + half, bot - 6), (x + half * .4, yb), (x - half * .4, yb)], fill=col + (a,))
    if 0 < flow < .99:
        for i in range(6):
            q = ((t * 3 + i / 6) % 1); py = lerp(y, bot - 10 - (h / 2 - 16) * flow, q)
            d.ellipse((x - 3, py - 3, x + 3, py + 3), fill=col + (a,))

def sun_arc(L, cx, cy, r, t, k, q, labels=True, t0=0.0):
    """dawn to dusk: a dashed arc with the sun travelling along it; a ground line; Sehri and Iftar ends"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k)
    n = 40
    for i in range(n):
        if i % 2: continue
        a0 = math.pi + i / n * math.pi; a1 = math.pi + (i + 1) / n * math.pi
        d.line((cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)), fill=(110, 112, 100, a), width=4)
    m = int(n * q)
    pts = [(cx + r * math.cos(math.pi + i / 80 * math.pi * q), cy + r * math.sin(math.pi + i / 80 * math.pi * q)) for i in range(81)]
    d.line(pts, fill=EMBER + (a,), width=6, joint="curve")
    d.line((cx - r - 60, cy, cx + r + 60, cy), fill=(80, 82, 72, a), width=3)
    an = math.pi + math.pi * q; sx, sy = cx + r * math.cos(an), cy + r * math.sin(an)
    light(L, sx, sy, 130, (255, 230, 140), .5 * k)
    d.ellipse((sx - 30, sy - 30, sx + 30, sy + 30), fill=(255, 236, 160, a))
    if labels:
        put(L, icon("sunrise", 60, HOT, 2.2), cx - r, cy + 60, 1, k); label(L, "SEHRI  FAJR", cx - r, cy + 118, t, t0, BONE, 16)
        put(L, icon("sunset", 60, HOT, 2.2), cx + r, cy + 60, 1, k); label(L, "IFTAR  MAGHRIB", cx + r, cy + 118, t, t0, BONE, 16)

def orbit(L, cx, cy, r, t, k, col=None, n=160, seed=3, ring_a=.55):
    """the reference's orbit: a thin ring with drifting dust and a few bright sparks"""
    if k <= 0: return
    col = col or (226, 220, 150); d = ImageDraw.Draw(L, "RGBA")
    sweep = 360 * E("power2.out")(_pin_(k * 1.2))
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + sweep, fill=col + (int(110 * ring_a * k),), width=2)
    rng = np.random.default_rng(seed)
    for i in range(n):
        a0 = rng.uniform(0, 2 * math.pi); rr = r + rng.normal(0, 7); sp = rng.uniform(.02, .07) * (1 if i % 2 else -1)
        an = a0 + t * sp; deg = (math.degrees(an) + 90) % 360
        if deg > sweep: continue
        x = cx + rr * math.cos(an); y = cy + rr * math.sin(an); tw_ = .5 + .5 * math.sin(t * rng.uniform(1, 3) + a0 * 5)
        s = rng.uniform(.8, 2.2); al = int(255 * k * (.25 + .6 * tw_))
        d.ellipse((x - s, y - s, x + s, y + s), fill=col + (al,))
    for j in range(3):
        an = t * .35 + j * 2.1; x = cx + r * math.cos(an); y = cy + r * math.sin(an)
        light(L, x, y, 26, col, .55 * k); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 250, 220, int(255 * k)))

def verse_ring(L, ar, en, ref_txt, t, ta, te, tr, cy=1040, r=360, size=70, until=None, en2=None, te2=None, k_ring=None):
    """Arabic verse centred inside the orbit ring, an italic serif translation below it and the reference (ref 3)"""
    ko = 1.0 if until is None else 1 - tw(t, until, .4)
    kr = (k_ring if k_ring is not None else tw(t, ta - .5, 1.6)) * ko
    orbit(L, W / 2, cy, r, t, kr)
    if ko <= 0: return
    if isinstance(ar, str): ar = [ar]
    for i, line in enumerate(ar):
        forge(L, line, "ar", size, W / 2, cy - 50 - (len(ar) - 1) * size * .7 + i * size * 1.35, t, ta + i * .6, WHITEHOT, gr=14, until=until)
    if en: gloss(L, en, W / 2, cy + 70 + (len(ar) - 1) * size * .35, t, te, (220, 214, 170), 32, until=until)
    if en2: gloss(L, en2, W / 2, cy + 112 + (len(ar) - 1) * size * .35, t, te2, (220, 214, 170), 32, until=until)
    if ref_txt: label(L, ref_txt, W / 2, cy + (160 if en2 else 122) + (len(ar) - 1) * size * .35, t, tr, (220, 200, 120), 16, until=until)

def line_chart(L, x, y, w, h, t, k, title, ys, col=None, tag="SOME STUDIES"):
    """a small UI chart card: dashed grid, a line drawing on with dots"""
    kk = ui_card(L, x, y, w, h, t, -99 if k >= 1 else 0, None, None, k_out=k) if False else None
    if k <= 0: return
    col = col or EMBER
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=(30, 31, 27, 245), outline=(64, 66, 58, 255), width=3)
    im.alpha_composite(T(title, SL(22, "Bold"), BONE), (26, 20)); tg = T(tag, SL(13, "SemiBold"), ASH, track=3); im.alpha_composite(tg, (int(w) - 24 - tg.width, 26))
    gx0, gx1, gy0, gy1 = 30, w - 30, 70, h - 30
    for j in range(4):
        yy = lerp(gy0, gy1, j / 3)
        for xx in range(int(gx0), int(gx1), 16): d.line((xx, yy, xx + 8, yy), fill=(70, 72, 64, 255), width=1)
    q = E("power2.out")(_pin_(k)); npt = len(ys)
    pts = [(lerp(gx0, gx1, i / (npt - 1)), lerp(gy1, gy0, ys[i])) for i in range(npt)]
    upto = 1 + (npt - 1) * q; m = int(upto)
    seg = pts[:m] + ([(lerp(pts[m - 1][0], pts[min(m, npt - 1)][0], upto - m), lerp(pts[m - 1][1], pts[min(m, npt - 1)][1], upto - m))] if m < npt else [])
    if len(seg) > 1: d.line(seg, fill=col + (255,), width=5, joint="curve")
    for p in seg[:-1] if m < npt else seg: d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=col + (255,))
    put(L, im, x, y + 30 * (1 - min(1, k * 2)), lerp(.94, 1, min(1, k * 2)), min(1, k * 2))

def gift_box(L, x, y, s, t, k, open_k=0.0, label_txt="GLAD TIDINGS", locked=True, unlock=0.0):
    """the reference's JAWAB box: a dark box with a lime ribbon and a lid; a lock until it opens"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); w = s; h = s * .62
    if open_k > 0:
        light(L, x, y - h * .6, int(s * 1.2), (240, 255, 170), .6 * open_k * k)
        for i in range(14):   # rays from inside
            an = -math.pi / 2 + (i - 6.5) * .14; ln = s * (.6 + .5 * open_k)
            d.line((x, y - h * .5, x + ln * math.cos(an), y - h * .5 + ln * math.sin(an)), fill=EMBER + (int(90 * open_k * k),), width=10)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=14, fill=(26, 27, 23, a), outline=(70, 72, 64, a), width=3)
    d.rectangle((x - 16, y - h / 2, x + 16, y + h / 2), fill=EMBER + (a,))
    lid_y = y - h / 2 - 34 - open_k * s * .5; lid_rot = -24 * open_k
    lid = Image.new("RGBA", (int(w + 30), 46), (0, 0, 0, 0)); dl = ImageDraw.Draw(lid)
    dl.rounded_rectangle((0, 0, w + 29, 45), radius=10, fill=(34, 35, 30, 255), outline=(70, 72, 64, 255), width=3); dl.rectangle(((w + 30) / 2 - 16, 0, (w + 30) / 2 + 16, 45), fill=EMBER + (255,))
    put(L, lid, x - open_k * s * .25, lid_y + 23, 1, k, rot=lid_rot)
    tx = T(label_txt, SL(int(s * .1), "Bold"), BONE, track=2); put(L, tx, x, y + h * .14, 1, k * (1 - open_k * .6))
    if locked:
        kl = 1 - _pin_(unlock * 2)
        if kl > 0: put(L, icon("lock-open" if unlock > .2 else "lock", int(s * .2), EMBER, 2.6), x, y + h * .5 + 40 - 30 * unlock, 1, k * kl)
