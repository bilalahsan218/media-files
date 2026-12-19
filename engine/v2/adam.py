# ==================================================================== Adam reel: earth, heavenly lights, the heart, two paths (dark-lime)
@functools.lru_cache(maxsize=4)
def _land(n, seed=11):
    rng = np.random.default_rng(seed + n); acc = np.zeros((n, 2 * n), "float32"); amp = 1.0
    for o in range(5):
        k = 3 * 2 ** o
        g = rng.random((k + 1, 2 * k + 1)).astype("float32"); g[:, -1] = g[:, 0]
        im = Image.fromarray((g * 255).astype("uint8")).resize((2 * n, n), Image.BICUBIC)
        acc += np.asarray(im).astype("float32") / 255 * amp; amp *= .5
    return (acc - acc.mean()) / (acc.std() + 1e-6)

@functools.lru_cache(maxsize=200)
def earth_spr(r, rq, stain_q=0):
    """a dark globe with lime-lit land; rq/72 = turn; stain_q/10 = coral shadow (corruption, bloodshed)."""
    n = 2 * r + 4; c = (n - 1) / 2
    yy, xx = np.mgrid[0:n, 0:n].astype("float32")
    u = (xx - c) / r; v = (yy - c) / r; rr = u * u + v * v
    w = np.sqrt(np.clip(1 - rr, 0, 1))
    lon = (np.arctan2(u, w + 1e-6) / math.pi * .5 + .5 + rq / 72) % 1; lat = np.clip(np.arcsin(np.clip(v, -1, 1)) / math.pi + .5, 0, .999)
    land = _land(256)
    hgt = land[(lat * 255).astype(int), (lon * 511).astype(int)]
    is_land = np.clip((hgt - .25) * 3, 0, 1)
    sun = np.clip(-u * .55 - v * .35 + w * .75, 0, 1) ** 1.2
    ocean = np.array((10, 16, 8), "float32"); landc = np.array((70, 92, 14), "float32")
    rgb = (ocean[None, None, :] * (1 - is_land[..., None]) + landc[None, None, :] * is_land[..., None]) * (.35 + .9 * sun[..., None])
    st = stain_q / 10
    if st > 0:
        blot = np.clip((land[((lat * 255 + 60) % 256).astype(int), (lon * 511).astype(int)] - .6) * 2.5, 0, 1) * st
        rgb = rgb * (1 - blot[..., None] * .7) + np.array(BLOOD, "float32") * blot[..., None] * .55 * (.4 + .6 * sun[..., None])
    rim = np.clip(1 - w, 0, 1) ** 3
    rgb += np.array(EMBER, "float32") * rim[..., None] * .45
    edge = np.clip((1 - np.sqrt(rr)) * r, 0, 1)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), edge * 255]).astype("uint8"), "RGBA")

def earth(L, x, y, r, t, a=1.0, stain=0.0, spin=.6, glow=.35):
    if a <= 0: return
    light(L, x, y, int(r * 2.4), EMBER, glow * a)
    put(L, earth_spr(int(r), int(t * spin) % 72, int(round(min(1, stain) * 10))), x, y, 1, a)

# ---------- the heavens glorifying: rings of light motes circling
_MT = np.random.default_rng(23)
MOTES = [(_MT.integers(0, 5), _MT.uniform(0, 6.283), _MT.uniform(.7, 1.3), _MT.uniform(1.5, 4)) for _ in range(260)]
def motes(L, t, k, cx, cy, R0=160, dR=70, tilt=.42, speed=.25, bright=1.0):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    for ring, ph, sp, sz in MOTES:
        R = (R0 + ring * dR) * (.7 + .3 * k)
        an = ph + t * speed * sp * (1 if ring % 2 == 0 else -1) * (1.3 - ring * .12)
        x = cx + math.cos(an) * R; y = cy + math.sin(an) * R * tilt
        depth = .55 + .45 * math.sin(an)
        al = int(min(255, 255 * k * depth * bright)); s = sz * (.6 + .6 * depth)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(HOT if ring < 2 else EMBER) + (al,))
    light(L, cx, cy, int((R0 + 4 * dR) * 1.2), EMBER, .18 * k * bright)

# ---------- the heart that breaks, and light that pours through
def heart_pts(x, y, s, n=90):
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        hx = 16 * math.sin(a) ** 3; hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((x + hx * s / 16, y + hy * s / 16))
    return pts
CRACK = [(0, -.62), (-.12, -.35), (.1, -.1), (-.09, .2), (.07, .48), (0, .78)]
def heart_break(L, x, y, s, t, k_in, k_crack, k_light):
    if k_in <= 0: return
    if k_light > 0:
        light(L, x, y, int(s * 3.2), HOT, .55 * k_light); light(L, x, y, int(s * 1.4), WHITEHOT, .5 * k_light)
        rays = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
        for i in range(14):
            an = -math.pi / 2 + (i - 6.5) * .16 + .03 * math.sin(t + i); ln = s * (2.2 + .6 * math.sin(t * 1.3 + i))
            dr.polygon([(x, y), (x + math.cos(an - .04) * ln, y + math.sin(an - .04) * ln), (x + math.cos(an + .04) * ln, y + math.sin(an + .04) * ln)], fill=HOT + (int(60 * k_light),))
        rays = rays.filter(ImageFilter.GaussianBlur(10)); L.paste(rays, (0, 0), rays)
    sp = 14 * k_crack                                     # the two halves part slightly
    for side in (-1, 1):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        pts = heart_pts(x + side * sp, y, s * (.85 + .15 * k_in))
        d.polygon(pts, fill=(22, 26, 9, int(235 * k_in)), outline=EMBER + (int(255 * k_in),))
        d.line(pts + [pts[0]], fill=EMBER + (int(255 * k_in),), width=6)
        m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
        crack = [(x + side * sp + cx * s, y + cy * s) for cx, cy in CRACK]
        if side < 0: dm.polygon(crack + [(x - 3 * s, y + 3 * s), (x - 3 * s, y - 3 * s)], fill=255)
        else: dm.polygon(crack + [(x + 3 * s, y + 3 * s), (x + 3 * s, y - 3 * s)], fill=255)
        L.paste(lay, (0, 0), ImageChops.multiply(lay.getchannel("A"), m) if k_crack > 0 else lay)
    if k_crack > 0:
        d = ImageDraw.Draw(L, "RGBA")
        crack = [(x + cx * s, y + cy * s) for cx, cy in CRACK]
        n = max(2, int(len(crack) * min(1, k_crack * 1.5)))
        d.line(crack[:n], fill=(WHITEHOT if k_light > 0 else HOT) + (255,), width=int(4 + 8 * k_light), joint="curve")

# ---------- words of light descending (2:37)
_WD = np.random.default_rng(31)
WORDS = [(_WD.uniform(-260, 260), _WD.uniform(0, 1), _WD.uniform(.6, 1.2)) for _ in range(46)]
def words_descend(L, t, t0, x, y, k):
    if k <= 0 or t < t0: return
    d = ImageDraw.Draw(L, "RGBA")
    for dx, ph, sp in WORDS:
        q = ((t - t0) * .5 * sp + ph) % 1
        px = x + dx * (1 - q); py = y - 760 + q * 760; al = int(255 * k * math.sin(q * math.pi))
        d.line((px, py - 46, px, py), fill=HOT + (al // 2,), width=3); d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=WHITEHOT + (al,))
    q = ((t - t0) * .8) % 1
    for j in range(3):
        qq = (q + j / 3) % 1; r = 30 + 260 * qq
        d.ellipse((x - r, y - r * .3, x + r, y + r * .3), outline=HOT + (int(200 * k * (1 - qq)),), width=3)

# ---------- two paths: a flame of arrogance, a light that bows
def flame(L, x, y, h, t, k):
    if k <= 0: return
    light(L, x, y - h * .4, int(h * 1.3), BLOOD, .45 * k)
    for li, (col, sc) in enumerate([(BLOOD, 1.0), (FIRE, .72), ((255, 196, 120), .45)]):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); pts = []
        n = 26; hh = h * sc * k
        for i in range(n + 1):
            a = i / n; side = math.sin(a * math.pi)
            wob = 18 * math.sin(t * 7 + a * 9 + li) * a
            pts.append((x - h * .28 * sc * side * (1 - a * .6) + wob, y - hh * a))
        for i in range(n, -1, -1):
            a = i / n; side = math.sin(a * math.pi)
            wob = 18 * math.sin(t * 6.3 + a * 8 + li + 1) * a
            pts.append((x + h * .28 * sc * side * (1 - a * .6) + wob, y - hh * a))
        d.polygon(pts, fill=col + (int(220 * k),)); lay = lay.filter(ImageFilter.GaussianBlur(3 + li))
        L.paste(lay, (0, 0), lay)

def bow_light(L, x, y, t, k):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    light(L, x, y, 300, EMBER, .45 * k)
    bow = E("power2.inOut")(_pin_(k))
    r = 120; a0 = -90 - 70 * bow
    d.arc((x - r, y - r - 40, x + r, y + r - 40), a0 - 50, a0 + 50, fill=HOT + (int(255 * k),), width=10)
    for j in range(3):
        qq = ((t * .55) + j / 3) % 1; rr = 40 + 240 * qq
        d.ellipse((x - rr, y + 90 - rr * .25, x + rr, y + 90 + rr * .25), outline=EMBER + (int(190 * k * (1 - qq)),), width=3)
    put(L, dot_spr(14, WHITEHOT, 14), x, y + 90, 1, k)

# ---------- the cycle: sin -> seek forgiveness -> forgiven
def cycle3(L, cx, cy, R, t, times, labels, cols):
    d = ImageDraw.Draw(L, "RGBA"); P = []
    for i in range(3):
        an = -math.pi / 2 + i * 2 * math.pi / 3; P.append((cx + math.cos(an) * R, cy + math.sin(an) * R))
    for i in range(3):
        k = tw(t, times[i] - .15, .5, "back.out(1.6)")
        if k <= 0: continue
        x, y = P[i]; r = 72 * k
        light(L, x, y, 160, cols[i], .4 * k)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(22, 26, 9, int(240 * k)), outline=cols[i] + (255,), width=5)
        label(L, labels[i], x, y + 118, t, times[i], cols[i], 22)
        if i > 0:
            ka = tw(t, times[i] - .4, .5, "power2.inOut")
            x0, y0 = P[i - 1]; a0 = math.atan2(y - y0, x - x0)
            sx, sy = x0 + math.cos(a0) * 88, y0 + math.sin(a0) * 88; ex, ey = x - math.cos(a0) * 88, y - math.sin(a0) * 88
            mx, my = lerp(sx, ex, ka), lerp(sy, ey, ka)
            d.line((sx, sy, mx, my), fill=HOT + (230,), width=4)
            if ka > .95:
                for s in (-1, 1): d.line((ex, ey, ex - math.cos(a0 + s * .45) * 22, ey - math.sin(a0 + s * .45) * 22), fill=HOT + (230,), width=4)
    kc = tw(t, times[2] + .4, .9, "power2.inOut")
    if kc > 0:   # the loop closes back to the start: it keeps happening, and keeps being forgiven
        x0, y0 = P[2]; x1, y1 = P[0]; a0 = math.atan2(y1 - y0, x1 - x0)
        sx, sy = x0 + math.cos(a0) * 88, y0 + math.sin(a0) * 88; ex, ey = x1 - math.cos(a0) * 88, y1 - math.sin(a0) * 88
        d.line((sx, sy, lerp(sx, ex, kc), lerp(sy, ey, kc)), fill=(90, 104, 30, 200), width=3)

def ring_word(L, x, y, r, ar, en, t, t0, col=HOT):
    k = tw(t, t0 - .1, .6, "back.out(1.5)")
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); rr = r * k
    light(L, x, y, int(r * 2), EMBER, .4 * k)
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(20, 24, 8, int(235 * k)), outline=col + (255,), width=5)
    sp = forged(ar, "ar", int(r * .78), col, 0)[0]; put(L, sp, x, y - 6, 1, k)
    label(L, en, x, y + r + 40, t, t0 + .1, BONE, 22)
