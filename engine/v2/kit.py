from PIL import ImageChops

# ==================================================================== kit (rebuilt): lime theme helpers, camera, shockwave, motes, scrim
LIME = (206, 244, 30); INKD = (16, 18, 6); DUST = (226, 220, 150); QUOTE = (226, 222, 196); RED = (255, 96, 72)

def _half():
    a = np.zeros((H, W), "float32"); yy = np.arange(H, dtype="float32")[:, None]
    a += np.clip((760 - yy) / 620, 0, 1) ** 1.4 * .62            # top: headline sits on dark
    a += np.clip((yy - 1420) / 380, 0, 1) ** 1.3 * .78           # bottom: captions sit on dark
    im = np.zeros((H, W, 4), "uint8"); im[..., :3] = (10, 11, 8); im[..., 3] = (np.clip(a, 0, 1) * 255).astype("uint8")
    return Image.fromarray(im, "RGBA")
HALF = _half()

def cam(L, t, t0, dur=10, cy=1000, amt=.05, punches=(), cx=W / 2, drift=6):
    """slow push-in over dur s around (cx, cy) with small punch-ins at the given times and a gentle drift"""
    q = _pin_((t - t0) / dur); z = 1 + amt * E("sine.inOut")(q)
    for p in punches:
        if p is None: continue
        if p <= t < p + .7: z += .028 * math.sin(math.pi * (t - p) / .7) * (1 - (t - p) / .7 * .4)
    dx = drift * math.sin(t * .23); dy = drift * .7 * math.cos(t * .19)
    if abs(z - 1) < .001 and drift == 0: return L
    img = L.convert("RGB")
    a = 1 / z; ox = cx - cx * a - dx * a; oy = cy - cy * a - dy * a
    return img.transform((W, H), Image.AFFINE, (a, 0, ox, 0, a, oy), Image.BICUBIC)

def shake_img(L, t, t0, amp=16, d=.6):
    dx, dy = shake(t, t0, amp, d)
    if dx == 0 and dy == 0: return L
    img = L.convert("RGB")
    return img.transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)

def shock(L, x, y, t, t0, rmax=420, col=None, width=2, dur=1.1, rings=3, flat=1.0):
    """expanding thin rings from a point"""
    col = col or EMBER; d = ImageDraw.Draw(L, "RGBA")
    for i in range(rings):
        q = (t - t0 - i * .12) / dur
        if not (0 < q < 1): continue
        r = rmax * E("expo.out")(q); a = int(200 * (1 - q) ** 1.6)
        d.ellipse((x - r, y - r * flat, x + r, y + r * flat), outline=col + (a,), width=width)

_MR = np.random.default_rng(21)
MOTES2 = [(_MR.uniform(0, W), _MR.uniform(0, H), _MR.uniform(.6, 2.4), _MR.uniform(0, 6.28), _MR.uniform(.15, .6)) for _ in range(70)]
def motes(L, t, a=.4, col=None, ymin=0, ymax=H):
    """drifting dust in the light"""
    col = col or DUST; d = ImageDraw.Draw(L, "RGBA")
    for x0, y0, s, ph, sp in MOTES2:
        x = (x0 + 18 * math.sin(t * sp + ph) + t * 6 * sp) % W; y = (y0 - t * 14 * sp) % H
        if not (ymin <= y <= ymax): continue
        al = int(255 * a * (.35 + .65 * (.5 + .5 * math.sin(t * 1.3 + ph * 3))))
        d.ellipse((x - s, y - s, x + s, y + s), fill=col + (al,))

def chip(text, col=None, ink=None, size=24, padx=22, pady=12, outline=False):
    """a rounded pill sprite with bold caps"""
    col = col or EMBER; ink = ink or INKD
    tx = T(text, SL(size, "Bold"), col if outline else ink, track=2)
    im = Image.new("RGBA", (tx.width + 2 * padx, tx.height + 2 * pady), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if outline: d.rounded_rectangle((1, 1, im.width - 2, im.height - 2), radius=im.height // 2, fill=(26, 28, 20, 235), outline=col + (255,), width=2)
    else: d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=col + (255,))
    im.alpha_composite(tx, (padx, pady)); return im

def pop(L, spr, x, y, t, t0, until=None, rot=0, d=.5, ease="back.out(1.7)", s0=.6):
    k = tw(t, t0, d, ease)
    if until is not None: k *= 1 - tw(t, until, .3)
    if k <= 0: return 0
    put(L, spr, x, y + 20 * (1 - k), lerp(s0, 1, k), min(1, k), rot=rot); return k

def quote_card(L, lines, ref, x, y, w, t, t0, until=None, size=40, col=None, tag="SAHIH INTERNATIONAL"):
    """a dark card with a lime quote bar, serif translation lines and the reference"""
    k = tw(t, t0, .6, "power3.out")
    if until is not None: k *= 1 - tw(t, until, .35)
    if k <= 0: return 0
    lh = size * 1.28; h = len(lines) * lh + 120
    im = Image.new("RGBA", (int(w) + 60, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 40, w + 30, h + 40), radius=26, fill=(0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, w + 30, h + 30), radius=26, fill=(28, 29, 24, 246), outline=(64, 66, 58, 255), width=2)
    d.rounded_rectangle((52, 62, 58, h - 2), radius=3, fill=(col or EMBER) + (255,))
    for i, ln in enumerate(lines): im.alpha_composite(T(ln, CG(size, 600), QUOTE), (80, int(52 + i * lh)))
    r1 = T(ref, SL(18, "Bold"), col or EMBER, track=3); im.alpha_composite(r1, (80, int(h - 24)))
    if tag: r2 = T(tag, SL(15, "SemiBold"), ASH, track=3); im.alpha_composite(r2, (int(w) + 4 - r2.width, int(h - 22)))
    put(L, im, x, y + 40 * (1 - k), lerp(.96, 1, k), k); return k

# ---------------------------------------------------------------- head() with multi-word spans: *two words*, [two words], ~dim~, !red!
_OPEN = {"*": ("*", "i"), "[": ("]", "h"), "~": ("~", "d"), "!": ("!", "r")}
_PUN = "،.,:;!?”’)"
def _parse(seg):
    out = []; style = None; close = None
    for tok in seg.split(" "):
        if not tok: continue
        lead = ""
        while tok and tok[0] in "“‘(" and len(tok) > 1 and tok[1] in _OPEN: lead += tok[0]; tok = tok[1:]
        if style is None and tok[0] in _OPEN and len(tok) > 1:
            close, style = _OPEN[tok[0]]; tok = tok[1:]
        if lead: tok = lead + tok
        if style is not None:
            j = tok.find(close)
            if j >= 0:
                word, rest = tok[:j], tok[j + 1:]
                if word: out.append((word, style))
                if rest: out.append((rest, "p"))
                style = None
            else: out.append((tok, style))
        else: out.append((tok, "s"))
    m = []
    for w, st in out:
        if st == "h" and m and m[-1][1] == "h": m[-1] = (m[-1][0] + " " + w, "h")
        else: m.append((w, st))
    return m

@functools.lru_cache(maxsize=20)
def _pbuh(size, dark):
    return forged("ﷺ", "ar", int(size * 1.15), (40, 60, 0) if dark else HOT)[0]

@functools.lru_cache(maxsize=200)
def _pword(w, size, dark):
    f = _sans(size); bh = f.getbbox("H"); bp = f.getbbox(w); ex = max(0, bp[3] - bh[3])
    top, bot = bh[1] - ex, bh[3] + ex; pad = 4
    m = Image.new("L", (bp[2] - bp[0] + 2 * pad, bot - top + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - bp[0], pad - top), w, font=f, fill=255)
    im = Image.new("RGBA", m.size, ((22, 26, 6) if dark else BONE) + (255,)); im.putalpha(m); return im

def head(L, segs, t, x=72, y=290, size=64, wrap=936, lh=1.2, until=None, dark=False, center=False):
    """segs: [(text, t0), ...]; *italic serif*, [highlight], ~dim~, !red! (spans may hold several words). Words rise in one by one."""
    words = []
    for seg, t0 in segs:
        j = 0
        for w, st in _parse(seg):
            words.append((w, st, t0 + j * .07)); j += st != "p"
    ko = 1.0 if until is None else 1 - tw(t, until, .35)
    if ko <= 0: return
    sp = size * .28; lines = [[]]; cx = 0
    for w, st, t0 in words:
        im = _pbuh(size, dark) if w.startswith("ﷺ") else (_pword(w, size, dark) if st == "p" else _word(w, st, size, dark))
        if st == "p" and lines[-1]: cx -= sp
        elif cx + im.width > wrap and lines[-1]: lines.append([]); cx = 0
        lines[-1].append((im, t0, cx)); cx += im.width + sp
    for li, line in enumerate(lines):
        lw = line[-1][2] + line[-1][0].width if line else 0
        ox = x + (wrap - lw) / 2 if center else x
        yy = y + li * size * lh
        for im, t0, px in line:
            k = tw(t, t0, .45, "power3.out")
            if k <= 0: continue
            put(L, im, ox + px + im.width / 2, yy + 26 * (1 - k), 1, k * ko)
