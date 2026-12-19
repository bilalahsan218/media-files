
# ==================================================================== jahez kit (reel37): homes, items, flows, ring, jars, weights
IRON_L, IRON_M, IRON_D = (196, 200, 196), (128, 132, 130), (58, 60, 60)
_old_pal = _pal
def _pal(kind):
    if kind == "i": return (IRON_L, IRON_M, IRON_D)
    return _old_pal(kind)

def bez(p0, p1, p2, q):
    a = (1 - q) ** 2; b = 2 * (1 - q) * q; c = q * q
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])

def home(L, x, y, s, t, k, glow=0.0, squash=0.0, tint=None, shake=0.0, label=None, lt=None, lab_col=None):
    """a simple home: lime outline, dark body, warm windows; squash pushes it down under weight"""
    if k <= 0: return
    col = tint or LIME; a = int(255 * k); d = ImageDraw.Draw(L, "RGBA")
    ox = shake * math.sin(t * 47) * 6
    sq = 1 - .32 * squash; w = s * (1 + .12 * squash); bh = s * .62 * sq; rh = s * .42 * sq
    x0, x1 = x - w / 2 + ox, x + w / 2 + ox; top = y - bh
    if glow > 0: light(L, x, y - bh * .5, int(s * 1.1), (255, 214, 140), .35 * glow * k)
    d.rectangle((x0, top, x1, y), fill=(18, 20, 8, int(235 * k)))
    d.rectangle((x0, top, x1, y), outline=col + (a,), width=5)
    d.polygon([(x0 - 18, top + 2), (x + ox, top - rh), (x1 + 18, top + 2)], fill=(24, 26, 10, int(240 * k)))
    d.line([(x0 - 18, top + 2), (x + ox, top - rh), (x1 + 18, top + 2)], fill=col + (a,), width=6, joint="curve")
    dw = w * .2; dh = bh * .52
    d.rounded_rectangle((x + ox - dw / 2, y - dh, x + ox + dw / 2, y), radius=8, outline=col + (a,), width=4)
    win = (int(lerp(60, 255, glow)), int(lerp(64, 214, glow)), int(lerp(30, 140, glow)))
    for fx in (-.3, .3):
        wx = x + ox + w * fx; wy = top + bh * .38; ww = w * .13
        d.rectangle((wx - ww, wy - ww * .8, wx + ww, wy + ww * .8), fill=win + (int(230 * k),), outline=col + (a,), width=3)
    if squash > .35:   # cracks appear under heavy load
        cq = _pin_((squash - .35) / .5)
        for (cx, cy, ang) in ((x0 + w * .25, top + 6, 1.2), (x1 - w * .22, top + 10, 1.9)):
            pts = [(cx + ox, cy)]
            for j in range(4): pts.append((pts[-1][0] + 14 * math.cos(ang + (-.6 if j % 2 else .6)), pts[-1][1] + 16 * cq))
            d.line(pts, fill=BLOOD + (int(220 * k * cq),), width=3)
    if label: label_fn(L, label, x, y + 40, t, lt if lt is not None else 0, lab_col or BONE, 18)

def label_fn(L, text, x, y, t, t0, col, size): label(L, text, x, y, t, t0, col, size)

def item(L, name, x, y, size, t, t0, col=None, lab=None, rot=0.0, k_out=1.0, bob=True):
    """an object (lucide icon) that drops in with a bounce and bobs gently"""
    col = col or HOT; k = tw(t, t0, .55, "back.out(1.7)") * k_out
    if k <= 0: return
    yy = y - 120 * (1 - E("power2.out")(_pin_((t - t0) / .45))) + (5 * math.sin(t * 1.8 + x * .01) if bob else 0)
    put(L, icon(name, size, col, 2.0), x, yy, lerp(.4, 1, k), k, rot=rot)
    if lab: label(L, lab, x, yy + size * .62, t, t0 + .1, BONE, 16)

def flow_path(L, p0, p2, lift, t, k, col, speed=1.0, n=26, width=5, dots=True, chevrons=True):
    """an arc from p0 to p2 drawn on (k), with chevrons streaming along it to show direction"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); p1 = ((p0[0] + p2[0]) / 2, min(p0[1], p2[1]) - lift)
    m = 60; pts = [bez(p0, p1, p2, j / m * k) for j in range(m + 1)]
    for j in range(m):
        if j % 3 == 2: continue
        d.line([pts[j], pts[j + 1]], fill=col + (150,), width=width)
    if chevrons and k > .95:
        for i in range(6):
            q = ((t * .22 * speed) + i / 6) % 1
            p = bez(p0, p1, p2, q); p_ = bez(p0, p1, p2, min(1, q + .01))
            ang = math.atan2(p_[1] - p[1], p_[0] - p[0]); a = math.sin(q * math.pi)
            for sgn in (-1, 1):
                d.line([p, (p[0] - 18 * math.cos(ang + sgn * .55), p[1] - 18 * math.sin(ang + sgn * .55))], fill=col + (int(255 * a),), width=5)
    return p1

def traveler(L, p0, p2, lift, q, spr, glow_col=None, scale=1.0, k=1.0):
    """a sprite riding the arc at fraction q"""
    if q <= 0 or q >= 1.02 or k <= 0: return
    p1 = ((p0[0] + p2[0]) / 2, min(p0[1], p2[1]) - lift); x, y = bez(p0, p1, p2, _pin_(q))
    if glow_col: light(L, x, y, 110, glow_col, .45 * k)
    put(L, spr, x, y - 4 * math.sin(q * 30), scale, k * min(1, (1.02 - q) * 12))

def ring(L, x, y, r, t, k, spin=0.0):
    """a plain iron ring, turning slowly"""
    bracelet(L, x, y, r, t, k, "i", tilt=.3, spin=spin, thick=r * .16)

def weight_drop(L, x, y, s, t, t0, col=None, lab=None, lift_t=None):
    """a heavy weight falls onto (x, y), lands with a jolt; can lift away later. Returns 0..1 load"""
    col = col or BLOOD
    if t < t0: return 0.0
    u = _pin_((t - t0) / .55); yy = lerp(y - 700, y, E("power3.in")(u))
    load = 1.0 if u >= 1 else 0.0
    if lift_t is not None and t > lift_t:
        v = _pin_((t - lift_t) / .9); yy = lerp(y, y - 900, E("power2.in")(v)); load = 1 - v
        if v >= 1: return 0.0
    light(L, x, yy, int(s * .9), col, .3)
    put(L, icon("weight", s, col, 2.4), x, yy, 1, 1)
    if lab: put(L, forged(lab, "cz", int(s * .22), col, 3)[0], x, yy + s * .7, 1, 1)
    if u >= 1: shock(L, x, y + s * .5, t, t0 + .55, 260, col, 2, .8, 4)
    return load

def jar(L, x, y, w, h, t, k, level, col=None, cap=None, cap_lab=None, lt=0.0):
    """a glass jar filled to `level` (0..1) with a gently moving surface; optional capacity line"""
    if k <= 0: return
    col = col or LIME; d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k)
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h, y
    if level > 0:
        top = y1 - (h - 16) * level
        pts = [(x0 + 6, y1 - 6)]
        for j in range(25):
            px = lerp(x0 + 6, x1 - 6, j / 24); pts.append((px, top + 6 * math.sin(j * .5 + t * 3)))
        pts.append((x1 - 6, y1 - 6))
        d.polygon(pts, fill=col + (int(150 * k),))
        light(L, x, top + 30, int(w * .7), col, .25 * k)
    d.rounded_rectangle((x0, y0, x1, y1), radius=22, outline=BONE + (int(200 * k),), width=5)
    d.rectangle((x0 + 18, y0 - 18, x1 - 18, y0 + 4), outline=BONE + (int(200 * k),), width=4)
    d.line((x0 + 16, y0 + 24, x0 + 16, y1 - 30), fill=(255, 255, 255, int(70 * k)), width=6)
    if cap is not None:
        cy = y1 - (h - 16) * cap
        for j in range(10):
            xa = lerp(x0 - 30, x1 + 30, j / 10); d.line((xa, cy, xa + (x1 - x0 + 60) / 20, cy), fill=HOT + (a,), width=4)
        if cap_lab: label(L, cap_lab, x, cy - 26, t, lt, HOT, 15)

def stamp(L, text, x, y, t, t0, col=None, rot=-8, crack_t=None, size=64):
    """a rubber stamp slams down; at crack_t it splits in two and falls away"""
    col = col or BLOOD; k = tw(t, t0, .35, "back.out(2)")
    if k <= 0: return
    spr = sticker(text, size, (22, 8, 6), col)
    if crack_t is None or t < crack_t:
        put(L, spr, x, y, lerp(1.8, 1, k), k, rot=rot)
        if t - t0 < .5: shock(L, x, y, t, t0 + .25, 260, col, 1, .6, 4)
        return
    u = t - crack_t
    if u > 1.4: return
    wd, ht = spr.size; L_ = spr.crop((0, 0, wd // 2, ht)); R_ = spr.crop((wd // 2, 0, wd, ht))
    for half, sgn in ((L_, -1), (R_, 1)):
        put(L, half, x + sgn * (wd / 4 + 120 * u), y + 700 * u * u - 60 * u, 1, max(0, 1 - u / 1.2), rot=rot + sgn * 40 * u)
