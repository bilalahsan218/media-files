# ==================================================================== jinn.py (reel41): globe, the Koh-e-Qaf ring (a story), materials (clay, fire, light), prayer line, pillar
# No jinn, angel, prophet or person is ever drawn. Only places, materials and words.

def globe(L, cx, cy, r, t, k, a=1.0, spin=.22):
    """a line-art earth: dark disc, rotating meridians, parallels, soft rim glow"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); al = int(255 * k * a)
    light(L, cx, cy, int(r * 1.5), (150, 200, 30), .16 * k * a)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(22, 23, 19, int(245 * k * a)))
    for i in range(7):
        ph = (i / 7) * math.pi + t * spin
        rx = abs(math.cos(ph)) * r
        front = math.sin(ph) > 0
        d.ellipse((cx - rx, cy - r, cx + rx, cy + r), outline=EMBER + (int(al * (.55 if front else .22)),), width=2)
    for lat in (-60, -30, 0, 30, 60):
        yy = cy + r * math.sin(math.radians(lat)); hw = r * math.cos(math.radians(lat))
        d.ellipse((cx - hw, yy - hw * .14, cx + hw, yy + hw * .14), outline=EMBER + (int(al * (.5 if lat == 0 else .3)),), width=2)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=EMBER + (al,), width=4)

def _ring_pts(cx, cy, R, ry, h, n=120, seed=7):
    rng = np.random.default_rng(seed); hs = rng.uniform(.55, 1.0, n)
    pts = []
    for i in range(n):
        th = i / n * 2 * math.pi
        bx, by = cx + R * math.cos(th), cy + ry * math.sin(th)
        pts.append((th, bx, by, h * hs[i] * (1 if i % 2 else .35)))
    return pts

def qaf_ring(L, cx, cy, r, t, k, crumble=0.0, half="back", seed=7):
    """the popular-story mountain ring around the earth, drawn in two halves (behind and in front of the globe); crumble turns it to dust"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    R, ry, h = r * 1.55, r * .42, r * .32
    pts = _ring_pts(cx, cy + r * .12, R, ry, h, seed=seed)
    a0 = k * (1 - _pin_(crumble * 1.3))
    col = (150, 150, 140)
    seg = []
    for (th, bx, by, hh) in pts + [pts[0]]:
        front = math.sin(th) > 0
        if (half == "front") != front:
            if len(seg) > 1: d.line(seg, fill=col + (int(255 * a0 * (1 if half == "front" else .45)),), width=3)
            seg = []; continue
        seg.append((bx, by - hh))
    if len(seg) > 1: d.line(seg, fill=col + (int(255 * a0 * (1 if half == "front" else .45)),), width=3)
    if crumble > 0:
        rng = np.random.default_rng(seed + 99)
        for j in range(260):
            th = rng.uniform(0, 2 * math.pi); front = math.sin(th) > 0
            if (half == "front") != front: continue
            bx, by = cx + R * math.cos(th), cy + r * .12 + ry * math.sin(th) - h * rng.uniform(.2, 1)
            c = _pin_(crumble * 1.2 - rng.uniform(0, .25))
            px = bx + math.cos(th) * 120 * c + rng.normal(0, 18) * c; py = by + 260 * c * c * rng.uniform(.5, 1.2)
            al = int(220 * k * (1 - c) * _pin_(c * 8))
            if al < 3: continue
            s = rng.uniform(1.5, 3.5); d.ellipse((px - s, py - s, px + s, py + s), fill=(170, 168, 158, al))

@functools.lru_cache(maxsize=12)
def pot_spr(s=240, col=EMBER):
    """a clay pot (the material: clay like pottery), line art"""
    W_, H_ = int(s), int(s * 1.1)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = W_ / 2; prof = []
    for i in range(41):
        u = i / 40; y = H_ * (.08 + .86 * u)
        w = (.16 + .05 * math.cos(u * 18) * (u < .14)) if u < .18 else (.17 + .32 * math.sin(min(1, (u - .18) / .7) * math.pi * .92) ** .9)
        if u > .9: w *= 1 - (u - .9) * 2.2
        prof.append((w * W_, y))
    left = [(cx - w, y) for w, y in prof]; right = [(cx + w, y) for w, y in reversed(prof)]
    d.polygon(left + right, fill=(34, 30, 24, 255))
    lw = max(3, int(s * .018)); c = col + (255,)
    d.line(left, fill=c, width=lw); d.line(right, fill=c, width=lw)
    d.line((left[0][0] - 6, left[0][1], right[-1][0] + 6, right[-1][1]), fill=c, width=lw)
    d.line((left[-1][0], left[-1][1], right[0][0], right[0][1]), fill=c, width=lw)
    for f in (.42, .5):
        y = H_ * f; i = int((f - .08) / .86 * 40); w = prof[i][0]
        d.line((cx - w + 4, y, cx + w - 4, y), fill=col + (140,), width=max(2, lw - 1))
    return im

def flame(L, x, y, s, t, k, col=None):
    """fire as a material: layered flickering flame, a hot core and rising embers (no being)"""
    if k <= 0: return
    col = col or EMBER
    fl = 1 + .05 * math.sin(t * 9) + .03 * math.sin(t * 13.7)
    light(L, x, y, int(s * 1.3), (190, 230, 60), .28 * k)
    put(L, icon("flame", int(s * 1.25), col, 1.6), x, y - s * .05, k * fl, k * .55, rot=2 * math.sin(t * 3))
    put(L, icon("flame", int(s), (226, 255, 120), 2.0), x, y, fl, k, rot=-1.5 * math.sin(t * 4))
    light(L, x, y + s * .18, int(s * .35), WHITEHOT, .55 * k)
    d = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(5)
    for j in range(22):
        ph = (t * rng.uniform(.35, .7) + rng.uniform(0, 1)) % 1
        px = x + rng.normal(0, s * .16) + 18 * math.sin(t * 2 + j); py = y + s * .2 - ph * s * 1.4
        al = int(200 * k * (1 - ph) * _pin_(ph * 6)); r = 2 + 2 * (1 - ph)
        if al > 3: d.ellipse((px - r, py - r, px + r, py + r), fill=(226, 255, 120, al))

def light_rays(L, x, y, s, t, k):
    """light as a material: a soft core with slow rays (no being)"""
    if k <= 0: return
    light(L, x, y, int(s * 1.4), (230, 240, 190), .25 * k); light(L, x, y, int(s * .45), WHITEHOT, .7 * k)
    d = ImageDraw.Draw(L, "RGBA")
    for i in range(16):
        an = i / 16 * 2 * math.pi + t * .1; r0, r1 = s * .42, s * (.75 + .12 * math.sin(t * 1.4 + i * 1.3))
        d.line((x + r0 * math.cos(an), y + r0 * math.sin(an), x + r1 * math.cos(an), y + r1 * math.sin(an)), fill=(240, 248, 210, int(150 * k)), width=4)

def prayer_line(L, x0, x1, y, t, k, disturb=0.0, calm=0.0, amp=26, label_txt="THE PRAYER"):
    """a calm waveform; disturb adds a jagged red break in the middle; calm smooths it back with a lime glow"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); n = 160; pts = []; reds = []
    dz = disturb * (1 - calm); rng = np.random.default_rng(int(t * 30) % 997)
    for i in range(n + 1):
        u = i / n; x = lerp(x0, x1, u * min(1, k * 1.2))
        env = math.sin(u * math.pi) ** .6
        yy = y + amp * env * math.sin(u * 14 + t * 2.2) * .5
        mid = math.exp(-((u - .5) / .13) ** 2)
        yy += dz * mid * (rng.uniform(-1, 1) * 120 + 60 * math.sin(u * 90 + t * 20))
        pts.append((x, yy)); reds.append(dz * mid)
    for i in range(n):
        rc = reds[i]
        c = tuple(int(lerp(a, b, _pin_(rc * 2))) for a, b in zip(EMBER, (230, 70, 60)))
        d.line((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]), fill=c + (int(255 * k),), width=5)
    if calm > 0: light(L, (x0 + x1) / 2, y, 260, (150, 200, 30), .22 * calm * k)
    if label_txt: put(L, T(label_txt, SL(20, "Bold"), ASH, track=4), (x0 + x1) / 2, y + 110, 1, k)

@functools.lru_cache(maxsize=8)
def pillar_spr(s=420, col=EMBER):
    """a mosque pillar (column), line art"""
    W_, H_ = int(s * .5), int(s)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(3, int(s * .012)); c = col + (255,); cx = W_ / 2; sw = W_ * .22
    d.rectangle((cx - W_ * .42, 4, cx + W_ * .42, H_ * .07), fill=(26, 27, 23, 255), outline=c, width=lw)
    d.polygon([(cx - W_ * .38, H_ * .07), (cx + W_ * .38, H_ * .07), (cx + sw, H_ * .13), (cx - sw, H_ * .13)], fill=(26, 27, 23, 255), outline=c)
    d.line((cx - W_ * .38, H_ * .07, cx - sw, H_ * .13), fill=c, width=lw); d.line((cx + W_ * .38, H_ * .07, cx + sw, H_ * .13), fill=c, width=lw)
    d.rectangle((cx - sw, H_ * .13, cx + sw, H_ * .88), fill=(26, 27, 23, 255), outline=c, width=lw)
    for f in (-.5, 0, .5): d.line((cx + sw * f, H_ * .16, cx + sw * f, H_ * .85), fill=col + (110,), width=max(2, lw - 1))
    d.polygon([(cx - sw, H_ * .88), (cx + sw, H_ * .88), (cx + W_ * .38, H_ * .93), (cx - W_ * .38, H_ * .93)], fill=(26, 27, 23, 255), outline=c)
    d.rectangle((cx - W_ * .44, H_ * .93, cx + W_ * .44, H_ - 4), fill=(26, 27, 23, 255), outline=c, width=lw)
    return im

@functools.lru_cache(maxsize=16)
def ar_chip(txt, size=60, hot=False):
    a = T(txt, FA(size), (16, 18, 6) if hot else BONE, ar=True)
    w, h = max(a.width + 50, 110), a.height + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=(EMBER if hot else (38, 39, 34)) + (255,), outline=(EMBER if hot else (80, 82, 74)) + (255,), width=2)
    im.alpha_composite(a, ((w - a.width) // 2, (h - a.height) // 2 - 4)); return im

def converge(L, nodes, cx, cy, t):
    """dashed lines drawing from each node to a common centre"""
    d = ImageDraw.Draw(L, "RGBA")
    for (x, y, t0) in nodes:
        k = tw(t, t0, .7, "power2.out")
        if k <= 0: continue
        ex, ey = lerp(x, cx, k), lerp(y, cy, k); ln = math.hypot(ex - x, ey - y); n = max(1, int(ln / 16))
        for i in range(0, n, 2):
            a_ = (lerp(x, ex, i / n), lerp(y, ey, i / n)); b_ = (lerp(x, ex, (i + 1) / n), lerp(y, ey, (i + 1) / n))
            d.line((a_[0], a_[1], b_[0], b_[1]), fill=EMBER + (220,), width=4)

def mat_card(L, x, y, w, h, t, t0, title, sub, draw_fn=None, k_out=1.0, hi=0.0):
    """a card holding one material (clay / fire / light) with a title"""
    k = ui_card(L, x, y, w, h, t, t0, None, None, k_out=k_out, border=EMBER if hi > .5 else None)
    if k <= 0: return 0
    yy = y + 40 * (1 - tw(t, t0, .6, "back.out(1.3)"))
    if draw_fn: draw_fn(L, x, yy - h * .14, k)
    put(L, T(title, SL(28, "Bold"), BONE, track=2), x, yy + h * .26, 1, k)
    put(L, T(sub, SL(18, "SemiBold"), EMBER, track=3), x, yy + h * .37, 1, k)
    return k
