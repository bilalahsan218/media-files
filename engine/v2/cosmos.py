# ==================================================================== the cosmos (drawn in code, dark-lime theme)
from ir_icons import icon
OLIVE = (64, 74, 10); LIMEDIM = (120, 150, 20); STARW = (236, 242, 222)

@functools.lru_cache(maxsize=4)
def _space_bg(cx=540, cy=820):
    """near-black space with the theme's olive glow"""
    c = np.zeros((H, W, 3), "float32") + np.array(VOID, "float32")
    g = np.exp(-(((_xx - cx) / 700) ** 2 + ((_yy - cy) / 900) ** 2))[..., None]
    c = c + (np.array((34, 40, 8), "float32") - c) * g * .9
    return c
@functools.lru_cache(maxsize=2)
def _nebula(seed=7, w=1500, h=2300):
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), "float32"); amp = 1; tot = 0
    for o in range(5):
        n = rng.random((4 * 2 ** o + 2, 3 * 2 ** o + 2)).astype("float32")
        im = Image.fromarray((n * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
        acc += np.asarray(im).astype("float32") / 255 * amp; tot += amp; amp *= .55
    acc /= tot; acc = np.clip((acc - .5) * 2.4, 0, 1) ** 1.6
    rgba = np.zeros((h, w, 4), "uint8"); col = np.array(OLIVE, "float32") * .6 + np.array(LIMEDIM, "float32") * .4
    rgba[..., :3] = col.astype("uint8"); rgba[..., 3] = (acc * 120).astype("uint8")
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(10))
def space(t, neb_a=1.0, drift=(14, -9), glow_cy=820):
    L = Image.fromarray(_space_bg(540, glow_cy).astype("uint8"))
    if neb_a > 0:
        n = _nebula(); x = int(210 + 120 * math.sin(t * .03) + t * drift[0] * .2) % 400; y = int(190 + t * drift[1] * .2) % 380
        c = n.crop((x, y, x + W, y + H))
        if neb_a < 1: c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * neb_a)))
        L.paste(c, (0, 0), c)
    return L

# ---------- stars in depth: the camera flies forward, so everything streams outward (expansion feel) ----------
_R3 = np.random.default_rng(3)
N3 = 520
S3 = np.c_[_R3.uniform(-1, 1, N3) * 2.2, _R3.uniform(-1, 1, N3) * 3.6, _R3.uniform(.05, 1, N3), _R3.uniform(.6, 1.8, N3), _R3.uniform(0, 6.28, N3)]
def starfield(L, t, z_of_t, cx=540, cy=900, a=1.0, streak=0.0, tint=STARW):
    """z_of_t: camera travel (monotonic); stars wrap in depth. streak: motion-blur length factor."""
    d = ImageDraw.Draw(L, "RGBA"); f = 420
    for x, y, z0, s, ph in S3:
        z = (z0 - z_of_t) % 1.0 + .03
        px, py = cx + x / z * f * .25, cy + y / z * f * .25
        if not (-40 < px < W + 40 and -40 < py < H + 40): continue
        r = min(4.2, s * .5 / z ** .6); al = min(1, (1 - z) * 1.6) * a * (.7 + .3 * math.sin(t * 2 + ph))
        if al < .03: continue
        col = tint + (int(255 * al),)
        if streak > 0:
            z2 = z + streak * .03; qx, qy = cx + x / z2 * f * .25, cy + y / z2 * f * .25
            d.line((qx, qy, px, py), fill=col, width=max(1, int(r)))
        d.ellipse((px - r, py - r, px + r, py + r), fill=col)

# ---------- galaxies ----------
@functools.lru_cache(maxsize=8)
def galaxy_spr(r=220, seed=1, arms=2, col=(226, 255, 150), core=(250, 255, 230)):
    rng = np.random.default_rng(seed); s = r * 2
    acc = np.zeros((s, s), "float32"); hot = np.zeros((s, s), "float32")
    n = 9000
    for a in range(arms):
        th = rng.uniform(0, 1, n) ** .8 * 4.4
        rr = .06 + th / 4.4 * .9
        ang = th * 1.25 + a * 2 * math.pi / arms + rng.normal(0, .22, n) * (1 - rr * .4)
        rad = rr * r * .92 + rng.normal(0, 8, n)
        xs = (s / 2 + np.cos(ang) * rad).astype(int).clip(0, s - 1); ys = (s / 2 + np.sin(ang) * rad).astype(int).clip(0, s - 1)
        np.add.at(acc, (ys, xs), 1)
        bx = xs[rng.random(n) < .03]; by = ys[:len(bx)] if False else ys[rng.random(n) < .03][:len(bx)]
        np.add.at(hot, (by, bx[:len(by)]), 6)
    yy, xx = np.mgrid[0:s, 0:s].astype("float32"); dd = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    acc = np.asarray(Image.fromarray(np.clip(acc * 40, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2.2))).astype("float32") / 255
    haze = np.asarray(Image.fromarray(np.clip(acc * 255, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(14))).astype("float32") / 255
    coreg = np.exp(-(dd / .12) ** 2)
    a_ = np.clip(acc * .9 + haze * .8 + coreg * 1.2 + hot / 40, 0, 1) * np.clip(1.2 - dd, 0, 1)
    colf = np.array(col, "float32")[None, None] * (1 - coreg[..., None]) + np.array(core, "float32")[None, None] * coreg[..., None]
    out = np.zeros((s, s, 4), "uint8"); out[..., :3] = np.clip(colf, 0, 255); out[..., 3] = (a_ * 255).astype("uint8")
    return Image.fromarray(out, "RGBA")
def galaxy(L, x, y, r, t, k=1.0, seed=1, tilt=.55, spin=.06, rot0=0, a=1.0, col=(226, 255, 150)):
    if k <= 0 or a <= 0: return
    g = galaxy_spr(220, seed, 2, col)
    g = g.rotate(rot0 + t * spin * 57.3, Image.BICUBIC)
    sz = max(4, int(2 * r * k)); g = g.resize((sz, max(2, int(sz * tilt))), Image.BICUBIC)
    put(L, g, x, y, 1, a * min(1, k * 1.5))

# ---------- expanding grid (the Hubble-flow picture) ----------
def grid_flow(L, t, sc, cx=540, cy=900, step=150, a=.5, nodes=None, arrows=0.0, gal_k=1.0):
    """a grid that scales by sc about (cx,cy); galaxies ride the nodes; arrows show speed ~ distance"""
    d = ImageDraw.Draw(L, "RGBA"); st = step * sc
    n = int(W / st) + 3
    for i in range(-n, n + 1):
        x = cx + i * st; y = cy + i * st
        al = int(255 * a * .35)
        if -10 < x < W + 10: d.line((x, 200, x, 1500), fill=EMBER + (al,), width=1)
        if 200 < y < 1500: d.line((0, y, W, y), fill=EMBER + (al,), width=1)
    for (gx, gy, seed) in nodes or []:
        x = cx + gx * st; y = cy + gy * st
        if not (-60 < x < W + 60 and 180 < y < 1520): continue
        if arrows > 0 and (gx or gy):
            vx, vy = gx * 26 * arrows, gy * 26 * arrows
            d.line((x, y, x + vx, y + vy), fill=HOT + (230,), width=4)
            ang = math.atan2(vy, vx); hl = 14
            d.polygon([(x + vx, y + vy), (x + vx - hl * math.cos(ang - .5), y + vy - hl * math.sin(ang - .5)), (x + vx - hl * math.cos(ang + .5), y + vy - hl * math.sin(ang + .5))], fill=HOT + (230,))
        galaxy(L, x, y, 46, t, gal_k, seed, .6, .2)
    if nodes: put(L, dot_spr(7, WHITEHOT, 14), cx, cy)

# ---------- an observatory dome on a hill ----------
def observatory(L, t, k=1.0, slit=1.0, beam_k=0.0, x=540, base=1330):
    if k <= 0: return
    yo = (1 - E("power3.out")(k)) * 300
    d = ImageDraw.Draw(L, "RGBA")
    d.pieslice((x - 700, base - 60 + yo, x + 700, base + 260 + yo), 180, 360, fill=(14, 14, 12, 255))
    r = 120; cy = base - 40 + yo
    if beam_k > 0:
        m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
        dm.polygon([(x - 12, cy - r + 20), (x + 12, cy - r + 20), (x + 300, cy - 900), (x + 140, cy - 950)], fill=int(90 * beam_k))
        m = m.filter(ImageFilter.GaussianBlur(18)); L.paste(Image.new("RGB", (W, H), EMBER), (0, 0), m)
    d.rectangle((x - r, cy, x + r, cy + 70), fill=(30, 30, 28, 255))
    d.pieslice((x - r, cy - r, x + r, cy + r), 180, 360, fill=(46, 46, 42, 255))
    d.arc((x - r, cy - r, x + r, cy + r), 200, 300, fill=(120, 130, 90, 255), width=3)
    sw = 22 * slit; d.polygon([(x - sw, cy - r + 6), (x + sw, cy - r + 6), (x + sw * .6, cy - 4), (x - sw * .6, cy - 4)], fill=(6, 6, 6, 255))
    d.rectangle((x - 30, cy + 26, x + 30, cy + 70), fill=(12, 12, 12, 255))

# ---------- Hubble diagram (schematic) ----------
HPTS = [(.08, .1), (.12, .07), (.18, .22), (.25, .2), (.3, .33), (.36, .3), (.42, .45), (.5, .44), (.55, .58), (.62, .55), (.7, .7), (.78, .74), (.85, .86)]
def hubble_plot(L, t, t0, x0=170, y0=1180, w=740, h=560, line_t=None):
    if t < t0: return
    d = ImageDraw.Draw(L, "RGBA")
    ka = tw(t, t0, .7, "power3.out")
    d.line((x0, y0, x0 + w * ka, y0), fill=BONE + (220,), width=3); d.line((x0, y0, x0, y0 - h * ka), fill=BONE + (220,), width=3)
    label(L, "DISTANCE  →", x0 + w / 2, y0 + 40, t, t0 + .3, ASH, 22)
    k2 = tw(t, t0 + .3, .5)
    if k2 > 0:
        s = T("SPEED  →", SL(22, "SemiBold"), ASH, track=5).rotate(90, expand=True); put(L, s, x0 - 40, y0 - h / 2, 1, k2)
    for i, (px, py) in enumerate(HPTS):
        k = tw(t, t0 + .5 + i * .12, .35, "back.out(2)")
        if k > 0:
            X, Y = x0 + px * w, y0 - py * h; rr = 9 * k
            light(L, X, Y, 30, EMBER, .4 * k); d.ellipse((X - rr, Y - rr, X + rr, Y + rr), fill=HOT + (255,))
    if line_t is not None:
        kl = tw(t, line_t, 1.0, "power2.inOut")
        if kl > 0:
            d.line((x0, y0, x0 + w * .95 * kl, y0 - h * .95 * kl), fill=EMBER + (255,), width=5)
            put(L, dot_spr(6, WHITEHOT, 12), x0 + w * .95 * kl, y0 - h * .95 * kl)

# ---------- expanding-letter text (tracking grows): the word itself expands ----------
def expand_text(L, text, size, x, y, t, t0, col=BONE, track0=2, track1=26, d=2.6, until=None, fk="cz"):
    if t < t0: return
    k = tw(t, t0, .6); g = E("power2.out")(_pin_((t - t0) / d))
    if until is not None: k *= 1 - tw(t, until, .3)
    if k <= 0: return
    f = FONTS[fk](size); tr = track0 + (track1 - track0) * g
    widths = [f.getlength(ch) for ch in text]; tot = sum(widths) + tr * (len(text) - 1)
    xx = x - tot / 2
    for ch, wch in zip(text, widths):
        if ch != " ":
            s = forged(ch, fk, size, col, 0)[0]; put_fx(L, s, xx + wch / 2, y + 12 * (1 - k), 1, None, k, 0, 4 * (1 - k))
        xx += wch + tr

def icon_pop(L, name, x, y, t, t0, size=120, col=EMBER, until=None, press_t=None, ring=True):
    k = tw(t, t0, .5, "back.out(1.8)")
    if until is not None: k *= 1 - tw(t, until, .3)
    if k <= 0: return
    sc = 1.0
    if press_t is not None and press_t <= t < press_t + .45:
        q = (t - press_t) / .45; sc = 1 - .18 * math.sin(q * math.pi)
        light(L, x, y, size * 1.4, EMBER, .5 * math.sin(q * math.pi))
    if ring:
        d = ImageDraw.Draw(L, "RGBA"); r = size * .8 * k * sc
        d.ellipse((x - r, y - r, x + r, y + r), fill=(22, 26, 8, int(230 * k)), outline=EMBER + (int(200 * k),), width=3)
    put(L, icon(name, int(size * .8), col, 2.0), x, y, k * sc, k)
