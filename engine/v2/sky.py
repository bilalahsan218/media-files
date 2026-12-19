# ==================================================================== sun & moon (drawn in code, dark-lime theme)
MOONC = (232, 238, 214)

def _tex(n, seed=5):
    rng = np.random.default_rng(seed + n); acc = np.zeros((n, n), "float32"); amp = 1.0
    for o in range(4):
        g = rng.random((3 * 2 ** o + 2, 3 * 2 ** o + 2)).astype("float32")
        im = Image.fromarray((g * 255).astype("uint8")).resize((n, n), Image.BICUBIC)
        acc += np.asarray(im).astype("float32") / 255 * amp; amp *= .5
    return (acc - acc.mean()) / (acc.std() + 1e-6)

@functools.lru_cache(maxsize=600)
def moon_spr(r, pq, dq=0):
    """phase pq/96: 0 new, .25 first quarter (lit right), .5 full; dark dq/10: the moon loses its light."""
    p = pq / 96; dark = dq / 10
    n = 2 * r + 4; c = (n - 1) / 2
    yy, xx = np.mgrid[0:n, 0:n].astype("float32")
    u = (xx - c) / r; v = (yy - c) / r; rr = u * u + v * v
    w = np.sqrt(np.clip(1 - rr, 0, 1))
    ang = 2 * math.pi * p; sx, sz = math.sin(ang), -math.cos(ang)
    lit = np.clip((u * sx + w * sz) * 4 + .15, 0, 1) ** .9 * (.62 + .38 * w)
    tex = _tex(n); albedo = 1 - .16 * np.clip(tex * .6, 0, 1.4) + .04 * np.clip(-tex, 0, 1)
    b = (lit * albedo + .06 * (1 - lit)) * (1 - .9 * dark)
    rgb = np.array(MOONC, "float32")[None, None, :] * b[..., None]
    rgb += np.array((26, 30, 10), "float32")[None, None, :] * dark * w[..., None]          # ashen olive when it darkens
    edge = np.clip((1 - np.sqrt(rr)) * r, 0, 1)
    rim = np.clip(1 - np.abs(np.sqrt(rr) - .985) * r * .5, 0, 1) * dark * .8               # a thin lime rim on the dark moon
    rgb = rgb * (1 - rim[..., None]) + np.array(EMBER, "float32") * rim[..., None] * .55
    out = np.dstack([np.clip(rgb, 0, 255), edge * 255]).astype("uint8")
    return Image.fromarray(out, "RGBA")

def moon_body(L, x, y, r, phase, dark=0.0, a=1.0, glow_a=.28):
    pq = int(round((phase % 1) * 96)) % 96; dq = int(round(min(1, max(0, dark)) * 10))
    br = (1 - abs(((phase % 1) - .5) * 2) * .7) * (1 - dark)
    if glow_a > 0: light(L, x, y, int(r * 2.6), MOONC, glow_a * br * a)
    put(L, moon_spr(int(r), pq, dq), x, y, 1, a)

@functools.lru_cache(maxsize=6)
def _rays(r, seed=0):
    s = int(r * 7); im = Image.new("L", (s, s), 0); d = ImageDraw.Draw(im); c = s / 2
    rng = np.random.default_rng(int(r) + seed)
    for i in range(60):
        a = i / 60 * 2 * math.pi + rng.uniform(-.05, .05); ln = r * rng.uniform(1.5, 3.3); wd = rng.uniform(2, 8)
        d.line((c + math.cos(a) * r * .9, c + math.sin(a) * r * .9, c + math.cos(a) * ln, c + math.sin(a) * ln), fill=int(rng.uniform(50, 130)), width=int(wd))
    im = im.filter(ImageFilter.GaussianBlur(r * .09))
    rgba = Image.new("RGBA", (s, s), HOT + (0,)); rgba.putalpha(im); return rgba

def sun_body(L, x, y, r, t, a=1.0):
    r = int(r)
    if a <= .01: return
    light(L, x, y, r * 6, EMBER, .3 * a); light(L, x, y, int(r * 2.6), HOT, .65 * a)
    put(L, _rays(r).rotate((t * 5) % 360, Image.BICUBIC), x, y, 1 + .04 * math.sin(t * 1.3), a * .85)
    put(L, _rays(r, 1).rotate((-t * 3.5) % 360, Image.BICUBIC), x, y, .82, a * .6)
    put(L, disc(r, WHITEHOT + (255,)), x, y, 1, a)
    light(L, x, y, int(r * 1.15), (255, 255, 236), .55 * a)

def orbit_ring(L, cx, cy, rx, ry, col=(70, 82, 24), a=1.0, width=2, k=1.0, start=-90):
    if k <= 0 or a <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    d.arc((cx - rx, cy - ry, cx + rx, cy + ry), start, start + 360 * min(1, k), fill=col + (int(255 * a),), width=width)

# ---------- the Metonic dial: 19 years outside, 235 months inside ----------
def metonic_dial(L, cx, cy, t, t_in, t0, dur, R1=330, R2=238, done_t=None):
    k = tw(t, t_in, .8, "power3.out")
    if k <= 0: return 0
    f = E("power1.inOut")(_pin_((t - t0) / dur)) if t > t0 else 0.0
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k)
    rr1 = R1 * lerp(.8, 1, k); rr2 = R2 * lerp(.7, 1, k)
    d.ellipse((cx - rr1, cy - rr1, cx + rr1, cy + rr1), outline=(58, 68, 18, A), width=2)
    d.ellipse((cx - rr2, cy - rr2, cx + rr2, cy + rr2), outline=(58, 68, 18, A), width=2)
    for i in range(19):
        an = -math.pi / 2 + i / 19 * 2 * math.pi; on = i < f * 19 - 1e-6
        c = (HOT if on else (78, 90, 30)) + (A,)
        d.line((cx + math.cos(an) * (rr1 - 16), cy + math.sin(an) * (rr1 - 16), cx + math.cos(an) * (rr1 + 16), cy + math.sin(an) * (rr1 + 16)), fill=c, width=6)
    for i in range(235):
        an = -math.pi / 2 + i / 235 * 2 * math.pi; on = i < f * 235 - 1e-6
        c = (EMBER if on else (60, 70, 22)) + (A,)
        d.line((cx + math.cos(an) * (rr2 - 9), cy + math.sin(an) * (rr2 - 9), cx + math.cos(an) * (rr2 + 9), cy + math.sin(an) * (rr2 + 9)), fill=c, width=2)
    if f > 0:
        d.arc((cx - rr1 - 30, cy - rr1 - 30, cx + rr1 + 30, cy + rr1 + 30), -90, -90 + 360 * f, fill=HOT + (A,), width=4)
        d.arc((cx - rr2 + 24, cy - rr2 + 24, cx + rr2 - 24, cy + rr2 - 24), -90, -90 + 360 * f, fill=EMBER + (int(A * .8),), width=3)
        an = -math.pi / 2 + f * 2 * math.pi
        sx, sy = cx + math.cos(an) * (rr1 + 30), cy + math.sin(an) * (rr1 + 30)
        light(L, sx, sy, 90, HOT, .6); put(L, dot_spr(13, WHITEHOT, 10), sx, sy)
        mx, my = cx + math.cos(an) * (rr2 - 24), cy + math.sin(an) * (rr2 - 24)
        moon_body(L, mx, my, 16, .5, glow_a=.5)
    if done_t is not None and t >= done_t:          # alignment flash at the top
        q = _pin_((t - done_t) / 1.4); r = 40 + 420 * E("power2.out")(q)
        d.ellipse((cx - r, cy - rr1 - 30 - r, cx + r, cy - rr1 - 30 + r), outline=HOT + (int(220 * (1 - q)),), width=5)
        light(L, cx, cy - rr1 - 30, 260, HOT, .9 * (1 - q) + .25)
    return f

# ---------- calendar card (illustration: phases on the same dates) ----------
CAL_MOONS = {3: 0.0, 11: .25, 18: .5, 26: .75}
@functools.lru_cache(maxsize=8)
def cal_card(title, w=640, h=520, shift=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, w - 3, h - 3), 26, fill=(20, 24, 8, 236), outline=EMBER + (200,), width=3)
    tf = CZ(34); d.text((w / 2, 52), title, font=tf, fill=HOT, anchor="mm")
    d.line((40, 92, w - 40, 92), fill=(70, 82, 24, 255), width=2)
    nf = ID("SemiBold", 22); cw = (w - 60) / 7; ch = (h - 130) / 5
    for day in range(1, 32):
        i = day - 1; cx = 30 + cw * (i % 7) + cw / 2; cy = 116 + ch * (i // 7) + ch / 2
        if day in CAL_MOONS:
            m = moon_spr(17, int(CAL_MOONS[day] * 96) % 96, 0)
            if CAL_MOONS[day] == 0.0: d.ellipse((cx - 17 + shift, cy - 4 - 17, cx + 17 + shift, cy - 4 + 17), outline=(150, 160, 120, 255), width=2)
            else: im.alpha_composite(m, (int(cx - m.width / 2 + shift), int(cy - 4 - m.height / 2)))
            d.text((cx, cy + 26), str(day), font=nf, fill=HOT, anchor="mm")
        else:
            d.text((cx, cy), str(day), font=nf, fill=(150, 146, 140), anchor="mm")
    return im
def cal_moon_pos(day, x, y, w=640, h=520):
    i = day - 1; cw = (w - 60) / 7; ch = (h - 130) / 5
    return x - w / 2 + 30 + cw * (i % 7) + cw / 2, y - h / 2 + 116 + ch * (i // 7) + ch / 2 - 4

# ---------- time rings: day, month, year ----------
def time_ring(L, x, y, r, t, k, kind, a=1.0, spin=1.0):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k * a)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(18, 22, 7, int(220 * k * a)), outline=EMBER + (A,), width=3)
    if kind == "day":            # the sun arcs over a horizon line
        q = (t * .35 * spin) % 1; an = math.pi * (1 + q)
        d.line((x - r * .7, y + r * .25, x + r * .7, y + r * .25), fill=(90, 100, 40, A), width=2)
        sx, sy = x + math.cos(an) * r * .58, y + r * .25 + math.sin(an) * r * .58
        if sy < y + r * .25 + 4: put(L, dot_spr(13, WHITEHOT, 8), sx, sy, 1, k * a)
    elif kind == "month":        # the moon runs through its phases
        moon_body(L, x, y, int(r * .48), (t * .25 * spin) % 1, a=k * a, glow_a=.2)
    else:                        # a year: one orbit around the sun
        an = t * .9 * spin
        d.ellipse((x - r * .62, y - r * .62, x + r * .62, y + r * .62), outline=(80, 92, 30, A), width=2)
        put(L, dot_spr(10, WHITEHOT, 8), x, y, 1, k * a)
        put(L, dot_spr(6, (180, 230, 240), 0), x + math.cos(an) * r * .62, y + math.sin(an) * r * .62, 1, k * a)

# ---------- falling stars / panic dots for the Day of Resurrection ----------
_FS = np.random.default_rng(41)
FALL = [(_FS.uniform(0, W), _FS.uniform(0, 1), _FS.uniform(.7, 1.6), _FS.uniform(0, 1)) for _ in range(70)]
def falling_stars(L, t, k):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    for x, ph, sp, s in FALL:
        q = (t * .35 * sp + ph) % 1; y = -80 + q * 1500; xx = x + q * 120
        ln = 40 + 90 * s; al = int(200 * k * (1 - q) ** .6)
        d.line((xx - 8 * ln / 100, y - ln, xx, y), fill=HOT + (al,), width=2)
        d.ellipse((xx - 2, y - 2, xx + 2, y + 2), fill=WHITEHOT + (al,))

_PD = np.random.default_rng(52)
PANIC = [(_PD.uniform(80, 1000), _PD.uniform(1180, 1360), _PD.uniform(0, 6.28), _PD.uniform(.6, 1.4)) for _ in range(46)]
def panic_dots(L, t, k, t0):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); q = max(0, t - t0)
    for x, y, ph, sp in PANIC:
        dx = math.cos(ph) * q * 70 * sp + 6 * math.sin(t * 9 * sp + ph); dy = math.sin(ph) * q * 14 * sp
        px, py = x + dx, y + dy; al = int(230 * k)
        d.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(236, 232, 220, al))

def link_line(L, x0, y0, x1, y1, k, snap=0.0, col=EMBER):
    """a dashed link that draws on, then snaps in the middle and the halves fall away"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); n = 26
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for i in range(n):
        a0, a1 = i / n, (i + .55) / n
        if a0 > k: break
        a1 = min(a1, k)
        px0, py0 = lerp(x0, x1, a0), lerp(y0, y1, a0); px1, py1 = lerp(x0, x1, a1), lerp(y0, y1, a1)
        if snap > 0:
            side = -1 if a0 < .5 else 1
            dist = abs(a0 - .5) < .12
            if dist and snap > .05: continue
            off = snap * (1 - abs(a0 - .5) * 1.6) * 60
            px0 += side * off * .3; px1 += side * off * .3; py0 += off; py1 += off
        d.line((px0, py0, px1, py1), fill=(BLOOD if snap > 0 else col) + (int(255 * (1 - .5 * snap)),), width=4)
    if snap > 0 and snap < 1:
        light(L, mx, my, 140, BLOOD, .7 * (1 - snap))
