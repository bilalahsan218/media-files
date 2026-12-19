
# ==================================================================== gold & silver kit (reel36)
GOLD_L, GOLD_M, GOLD_D = (250, 244, 160), (214, 204, 70), (112, 104, 22)
SILV_L, SILV_M, SILV_D = (248, 250, 244), (186, 190, 184), (92, 96, 92)
HEATC = (255, 128, 44)

def _pal(kind):
    return (GOLD_L, GOLD_M, GOLD_D) if kind == "g" else (SILV_L, SILV_M, SILV_D)

def _mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

_COIN = {}
def coin_spr(r, kind="g", heat=0.0):
    """a minted coin: rim, bead ring and an eight-point star, lit from the top left"""
    heat = round(heat * 10) / 10; key = (int(r), kind, heat)
    if key in _COIN: return _COIN[key]
    S = 3; R = int(r) * S; im = Image.new("RGBA", (2 * R + 4, 2 * R + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Lc, Mc, Dc = [_mix(c, HEATC if j < 2 else (150, 40, 10), heat * .85) for j, c in enumerate(_pal(kind))]
    c = R + 2
    d.ellipse((c - R, c - R, c + R, c + R), fill=Dc + (255,))
    for i in range(22):  # radial shading
        q = i / 21; rr = R * (.93 - .05 * q)
        col = _mix(Lc, Mc, q); ox = -R * .1 * (1 - q); oy = -R * .12 * (1 - q)
        d.ellipse((c - rr + ox * 0 - 0, c - rr, c + rr, c + rr), fill=_mix(Mc, Lc, 1 - q) + (255,))
    ri = R * .74
    d.ellipse((c - ri, c - ri, c + ri, c + ri), outline=Dc + (255,), width=max(2, R // 28))
    for i in range(36):
        a = i / 36 * 2 * math.pi; bx = c + R * .84 * math.cos(a); by = c + R * .84 * math.sin(a); br = R * .035
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=Dc + (220,))
    # eight-point star (two squares)
    for rot in (0, math.pi / 4):
        pts = [(c + R * .42 * math.cos(rot + k * math.pi / 2), c + R * .42 * math.sin(rot + k * math.pi / 2)) for k in range(4)]
        d.polygon(pts, outline=Dc + (255,), width=max(2, R // 30))
    d.ellipse((c - R * .1, c - R * .1, c + R * .1, c + R * .1), fill=Dc + (255,))
    # specular arc
    d.arc((c - R * .9, c - R * .9, c + R * .9, c + R * .9), 200, 290, fill=(255, 255, 240, 200), width=max(2, R // 14))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    _COIN[key] = im; return im

def coin_spin(L, x, y, r, t, phase, kind="g", k=1.0, heat=0.0, rot=0.0, glow=0.0):
    """a coin turning on its vertical axis: the face squeezes and the rim shows its thickness"""
    if k <= 0: return
    c = math.cos(phase); w = max(3, int(2 * r * abs(c))); spr = coin_spr(r, kind, heat)
    if glow > 0: light(L, x, y, int(r * 2.4), HEATC if heat > .3 else _pal(kind)[0], glow * k * .5)
    th = int(r * .14 * abs(math.sin(phase))) + 1
    edge = spr.resize((w, spr.height)); dark = Image.new("RGBA", edge.size, _pal(kind)[2] + (255,)); dark.putalpha(edge.getchannel("A"))
    side = 1 if math.sin(phase) > 0 else -1
    put(L, dark, x + side * th, y, k, k, rot=rot)
    put(L, edge if c > 0 else ImageOps_mirror(edge), x, y, k, k, rot=rot)

def ImageOps_mirror(im): return im.transpose(Image.FLIP_LEFT_RIGHT)

_FLAT = {}
def flat_spr(r, kind="g", heat=0.0, tilt=.36):
    heat = round(heat * 10) / 10; key = (int(r), kind, heat, tilt)
    if key not in _FLAT:
        f = coin_spr(r, kind, heat).resize((int(2 * r) + 4, max(4, int((2 * r + 4) * tilt))))
        th = max(3, int(r * .22)); im = Image.new("RGBA", (f.width, f.height + th), (0, 0, 0, 0))
        dk = Image.new("RGBA", f.size, _mix(_pal(kind)[2], (150, 40, 10), heat * .8) + (255,)); dk.putalpha(f.getchannel("A"))
        for j in range(th, 0, -1): im.alpha_composite(dk, (0, j))
        im.alpha_composite(f, (0, 0)); _FLAT[key] = im
    return _FLAT[key]

def heap_layout(n, seed, cx, cy, w, h):
    """positions for a mound of coins: wide at the bottom, narrowing to a peak; drawn bottom-up"""
    rng = np.random.default_rng(seed); P = []
    for i in range(n):
        q = i / n; rowy = cy - h * q ** .9; half = w / 2 * (1 - q * .92)
        P.append((cx + rng.uniform(-half, half), rowy + rng.normal(0, 6), rng.choice(["g", "s"], p=[.6, .4]), rng.uniform(0, 6.28), rng.uniform(.85, 1.1)))
    return P

def heap(L, cx, cy, t, t0, n=70, w=520, h=260, r=34, dur=2.4, seed=3, heat=0.0, glints=True, kinds=None):
    """coins rain down and settle into a heaped-up mound, one after another"""
    P = heap_layout(n, seed, cx, cy, w, h)
    for i, (x, y, kd, ph, sc) in enumerate(P):
        if kinds: kd = kinds
        st = t0 + dur * i / n
        if t < st: continue
        u = min(1, (t - st) / .45); e = E("bounce.out")(u) if False else E("back.out(1.2)")(u)
        yy = lerp(y - 700, y, min(1, u ** 2 * 1.0)) if u < 1 else y
        if u < 1: yy = y - 700 * (1 - u) ** 2
        rr = r * sc
        if u < .85:   # still falling: spin
            coin_spin(L, x, yy, rr, t, ph + t * 9, kd, 1.0, heat)
        else:
            put(L, flat_spr(rr, kd, heat), x, yy, 1, 1)
    if glints and t > t0 + dur * .5:
        rng = np.random.default_rng(seed + 1)
        for j in range(6):
            i = int(rng.integers(n * .3, n)); x, y = P[i][0], P[i][1]; ph = rng.uniform(0, 6)
            sparkle(L, x, y - 6, 26, _pin_(math.sin(t * 1.7 + ph) * 2 - 1.2))

def sparkle(L, x, y, s, a, col=(255, 255, 235)):
    if a <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    for ang, ln in ((0, 1), (math.pi / 2, 1), (math.pi / 4, .45), (3 * math.pi / 4, .45)):
        dx, dy = math.cos(ang) * s * ln, math.sin(ang) * s * ln
        d.polygon([(x - dx, y - dy), (x + dy * .08, y - dx * .08), (x + dx, y + dy), (x - dy * .08, y + dx * .08)], fill=col + (int(255 * a),))
    light(L, x, y, int(s * 1.6), col, .5 * a)

def coin_rain(L, t, a=1.0, n=26, seed=4, heat=0.0, r=(22, 54), area=(0, 1920), speed=1.0):
    """coins tumbling through the frame at different depths"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(40, W - 40); sp = rng.uniform(90, 220) * speed; ph = rng.uniform(0, 1e3); rr = rng.uniform(*r); kd = "g" if rng.random() < .6 else "s"
        span = area[1] - area[0] + 200; y = area[0] - 100 + (ph * 37 + t * sp) % span
        coin_spin(L, x + 30 * math.sin(t * .7 + ph), y, rr, t, ph + t * rng.uniform(2, 5), kd, a * (.55 + .45 * rr / r[1]), heat)

def embers(L, t, a=1.0, n=60, seed=8, y0=1800, y1=600, x0=0, x1=W):
    """sparks rising from heat"""
    if a <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(x0, x1); sp = rng.uniform(60, 200); ph = rng.uniform(0, 1e3); life = (y0 - y1)
        q = ((ph + t * sp) % life) / life; y = y0 - q * life; xx = x + 30 * math.sin(t * 2 + ph) * q
        r = rng.uniform(1.5, 4) * (1 - q * .6); al = a * (1 - q) * (.5 + .5 * math.sin(t * 9 + ph))
        col = _mix((255, 230, 120), (255, 90, 30), q)
        d.ellipse((xx - r, y - r, xx + r, y + r), fill=col + (int(255 * max(0, al)),))

def haze(L, y0, y1, t, amp=4.0):
    """heat shimmer: rows wobble sideways"""
    if amp <= .2: return L
    A = np.asarray(L).copy(); y0 = max(0, int(y0)); y1 = min(H, int(y1))
    for y in range(y0, y1, 3):
        s = int(amp * math.sin(y * .045 + t * 7) * (1 - abs((y - (y0 + y1) / 2) / ((y1 - y0) / 2 + 1))))
        if s: A[y:y + 3] = np.roll(A[y:y + 3], s, axis=1)
    return Image.fromarray(A)

def chest(L, x, y, w, t, k, lid=0.0, lock_k=0.0, unlock=0.0, glow=0.0):
    """a treasure chest: lid hinges open (lid 0..1); a padlock can drop on, or spring open"""
    if k <= 0: return
    h = w * .52; d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k)
    body = (x - w / 2, y - h, x + w / 2, y)
    if glow > 0: light(L, x, y - h, int(w * .9), GOLD_L, glow * k * .6)
    d.rounded_rectangle(body, radius=14, fill=(26, 28, 12, a), outline=LIME + (a,), width=5)
    for fx in (.22, .78):
        bx = x - w / 2 + w * fx; d.rectangle((bx - 10, y - h, bx + 10, y), fill=(60, 66, 20, a))
    # lid: a rounded box whose top edge rises with the hinge at the back
    lh = h * .42; ang = lid * 1.9; top = y - h
    back_y = top; front_y = top - lh * math.cos(ang) * 0 - 0
    py = top - lh * (1 - lid) - lid * h * .9; sq = 1 - lid * .65
    lid_box = (x - w / 2, top - lh * sq - lid * h * .5, x + w / 2, top - lid * h * .5)
    d.rounded_rectangle(lid_box, radius=18, fill=(34, 36, 14, a), outline=LIME + (a,), width=5)
    d.line((x - w / 2 + 12, lid_box[3] - 6, x + w / 2 - 12, lid_box[3] - 6), fill=(60, 66, 20, a), width=6)
    if lock_k > 0:
        ly = lerp(top - 220, top + h * .32, E("back.out(1.6)")(_pin_(lock_k)))
        shack = 1 - unlock
        put(L, icon("lock-open" if unlock > .5 else "lock", 96, LIME, 2.2), x, ly - 18 * unlock, 1, k * _pin_(lock_k * 3) * (1 - _pin_((unlock - .6) * 2.5)))

def plates(L, cx, cy, t, k, heat=1.0, n=3, w=300, h=56, gap=78, rot=-8):
    """coins beaten out into flat plates, glowing"""
    if k <= 0: return
    for i in range(n):
        kk = _pin_(k * n - i)
        if kk <= 0: continue
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        base = _mix(GOLD_M, HEATC, heat); hi = _mix(GOLD_L, (255, 220, 150), heat)
        dd.rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=base + (255,))
        dd.rounded_rectangle((6, 6, w - 7, h * .45), radius=8, fill=hi + (160,))
        for j in range(5): dd.line((30 + j * 55, 8, 50 + j * 55, h - 8), fill=_mix(base, (90, 30, 10), .5) + (120,), width=3)
        y = cy - (n - 1) * gap / 2 + i * gap
        light(L, cx, y, int(w * .7), HEATC, .45 * heat * kk)
        put(L, im, cx + lerp(-500 if i % 2 else 500, 0, E("expo.out")(kk)), y, 1, kk, rot=rot + 6 * i)

def bracelet(L, x, y, r, t, k, kind="g", tilt=.34, spin=0.0, thick=None):
    """a bangle seen at an angle, turning slowly: back arc, then front arc"""
    if k <= 0: return
    thick = thick or r * .2; Lc, Mc, Dc = _pal(kind); d = ImageDraw.Draw(L, "RGBA"); n = 90
    ry = r * (tilt + .12 * math.sin(spin))
    for front in (False, True):
        for i in range(n):
            a = i / n * 2 * math.pi
            if (math.sin(a) > 0) != front: continue
            px = x + r * math.cos(a); py = y + ry * math.sin(a)
            lit = .5 + .5 * math.cos(a - 2.2 + spin)
            col = _mix(Dc, Lc, lit * (1 if front else .55)); tt = thick * (1 if front else .8) * (.5 + .5 * k)
            d.ellipse((px - tt, py - tt * .8, px + tt, py + tt * .8), fill=col + (int(255 * k),))
    for j in range(3):
        a = spin * 1.3 + j * 2.1
        if math.sin(a) > 0: sparkle(L, x + r * math.cos(a), y + ry * math.sin(a), 16, k * .8 * (.5 + .5 * math.sin(t * 3 + j)))

def vessel(L, x, y, s, t, k, kind="g", cup=True):
    """a cup (goblet) or a plate seen from the side"""
    if k <= 0: return
    Lc, Mc, Dc = _pal(kind); d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k)
    if cup:
        d.polygon([(x - s * .55, y - s), (x + s * .55, y - s), (x + s * .3, y - s * .25), (x - s * .3, y - s * .25)], fill=Mc + (a,))
        d.polygon([(x - s * .55, y - s), (x - s * .2, y - s), (x - s * .1, y - s * .3), (x - s * .3, y - s * .25)], fill=Lc + (a,))
        d.ellipse((x - s * .55, y - s * 1.08, x + s * .55, y - s * .92), fill=Dc + (a,), outline=Lc + (a,), width=3)
        d.rectangle((x - s * .06, y - s * .27, x + s * .06, y - s * .05), fill=Dc + (a,))
        d.ellipse((x - s * .32, y - s * .1, x + s * .32, y + s * .04), fill=Mc + (a,), outline=Lc + (a,), width=3)
    else:
        d.ellipse((x - s * .9, y - s * .22, x + s * .9, y + s * .1), fill=Dc + (a,))
        d.ellipse((x - s * .9, y - s * .28, x + s * .9, y + s * .02), fill=Mc + (a,), outline=Lc + (a,), width=4)
        d.ellipse((x - s * .55, y - s * .2, x + s * .55, y - s * .05), outline=Dc + (a,), width=3)
    sparkle(L, x - s * .2, y - s * (.8 if cup else .2), 14, k * (.5 + .5 * math.sin(t * 2.4 + x)))

def no_sign(L, x, y, r, t, t0, col=None):
    """a red ring draws on, then the slash strikes across"""
    col = col or BLOOD; q1 = tw(t, t0, .45, "power2.out"); q2 = tw(t, t0 + .35, .3, "power2.out")
    if q1 <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    d.arc((x - r, y - r, x + r, y + r), -90, -90 + 360 * q1, fill=col + (235,), width=12)
    if q2 > 0:
        a = math.radians(135); x0, y0 = x + r * .7 * math.cos(a), y - r * .7 * math.sin(a); x1, y1 = x - r * .7 * math.cos(a), y + r * .7 * math.sin(a)
        d.line((x0, y0, lerp(x0, x1, q2), lerp(y0, y1, q2)), fill=col + (235,), width=12)

def ribbon(L, x0, x1, y, t, k, col=None, amp=40, width=46):
    """a silk ribbon rippling"""
    if k <= 0: return
    col = col or (226, 236, 200); d = ImageDraw.Draw(L, "RGBA"); n = 60
    xe = lerp(x0, x1, E("power3.out")(k)); pts_t, pts_b = [], []
    for i in range(n + 1):
        q = i / n; x = lerp(x0, xe, q); yy = y + amp * math.sin(q * 5 + t * 2.2) * (.3 + .7 * q); ww = width * (.6 + .4 * math.cos(q * 7 + t * 1.6))
        pts_t.append((x, yy - ww / 2)); pts_b.append((x, yy + ww / 2))
    for i in range(n):
        q = i / n; sh = .55 + .45 * math.sin(q * 7 + t * 1.6)
        d.polygon([pts_t[i], pts_t[i + 1], pts_b[i + 1], pts_b[i]], fill=_mix((90, 100, 60), col, sh) + (int(235 * k),))

def scale_beam(L, x, y, t, k, tiltv=0.0, lw="", rw="", lfill=0.0, rfill=0.0):
    """a balance: post, beam tilting by tiltv (radians), two pans"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); col = LIME + (a,)
    d.line((x, y, x, y + 330), fill=col, width=8); d.polygon([(x - 90, y + 340), (x + 90, y + 340), (x + 50, y + 310), (x - 50, y + 310)], fill=col)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col)
    bl = 330; dx, dy = bl * math.cos(tiltv), bl * math.sin(tiltv)
    d.line((x - dx, y - dy, x + dx, y + dy), fill=col, width=9)
    for sgn, fill in ((-1, lfill), (1, rfill)):
        px, py = x + sgn * dx, y + sgn * dy
        d.line((px, py, px - 70, py + 170), fill=col, width=3); d.line((px, py, px + 70, py + 170), fill=col, width=3)
        d.chord((px - 110, py + 130, px + 110, py + 220), 0, 180, fill=(30, 32, 12, a), outline=col, width=5)
        if fill > 0: light(L, px, py + 165, 120, HOT, .5 * fill * k)
