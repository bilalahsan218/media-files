# ==================================================================== Firon reel: the sea from above, the parting, crossing dots, the sinking crown, the shore sign
SEA_Y0, SEA_Y1 = 900, 1430

def sea(L, t, k, gap=0.0, y0=SEA_Y0, y1=SEA_Y1, rows=17, rough=1.0, dim=1.0):
    """the sea seen from above: rows of moving wave lines; gap (px) opens a dry path down the middle"""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, y0 - 30, W, y1 + 30), fill=(14, 22, 10, int(150 * k * dim)))
    xs = np.arange(-20, W + 21, 12)
    for j in range(rows):
        f = j / (rows - 1); y = y0 + (y1 - y0) * f
        amp = (7 + 6 * math.sin(j * 1.7)) * rough
        ys = y + amp * np.sin(xs * .018 + t * (1.2 + .25 * (j % 3)) + j * 1.3) + 3 * np.sin(xs * .05 - t * 2 + j)
        g = gap * (.82 + .18 * math.sin(math.pi * f)) / 2
        edge = abs(f - .5) * 2
        a = int(255 * k * dim * (.30 + .45 * (1 - edge)))
        col = EMBER if j % 2 else (150, 190, 40)
        for side in (-1, 1):
            if g > 2:
                m = (xs - 540) * side > g
                seg = [(float(x), float(yy)) for x, yy, mm in zip(xs, ys, m) if mm]
            else:
                seg = [(float(x), float(yy)) for x, yy in zip(xs, ys)] if side == 1 else []
            if len(seg) > 1: d.line(seg, fill=col + (a,), width=3)
            if g > 2 and seg:                        # white foam where the water is held back
                ex = seg[0] if side == 1 else seg[-1]
                fr = 4 + 2 * math.sin(t * 5 + j)
                d.ellipse((ex[0] - fr, ex[1] - fr, ex[0] + fr, ex[1] + fr), fill=WHITEHOT + (int(220 * k * dim),))
    if gap > 4:                                     # the dry path glows faintly
        d.rectangle((540 - gap * .38, y0 - 10, 540 + gap * .38, y1 + 10), fill=(60, 70, 20, int(70 * k)))
    lay = lay.filter(ImageFilter.GaussianBlur(.6)); L.paste(lay, (0, 0), lay)

def crossers(L, t, t0, dur, n=34, col=BONE, y0=SEA_Y1 + 60, y1=SEA_Y0 - 70, spread=60, seed=2, a=1.0, stop=None):
    """a stream of dots walking up the dry path (from the near shore to the far shore)"""
    if t < t0: return
    rng = np.random.default_rng(seed); d = ImageDraw.Draw(L, "RGBA")
    for i in range(n):
        st = t0 + i / n * dur * .55; q = _pin_((t - st) / (dur * .5))
        if q <= 0: continue
        qq = E("power1.inOut")(q)
        if stop is not None: qq = min(qq, stop)
        x = 540 + rng.uniform(-spread, spread) * (1 - .4 * qq) + 4 * math.sin(t * 3 + i)
        y = lerp(y0, y1 - rng.uniform(0, 70), qq); r = 6 + 2 * rng.random()
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(235 * a),))

def ripple(L, x, y, t, t0, n=3, rmax=220, col=HOT, dur=1.6):
    d = ImageDraw.Draw(L, "RGBA")
    for i in range(n):
        q = (t - t0 - i * .3) / dur
        if 0 < q < 1:
            r = 20 + rmax * E("power2.out")(q)
            d.ellipse((x - r, y - r * .35, x + r, y + r * .35), outline=col + (int(200 * (1 - q)),), width=3)

def crown(L, x, y, t, size, a=1.0, col=HOT, sink=0.0, rot=0.0):
    """Pharaoh's power, shown only as a crown; sink 0..1 drags it under: shrink, darken, bubbles"""
    if a <= 0: return
    s = size * (1 - .55 * sink); aa = a * (1 - .9 * sink)
    light(L, x, y, int(size * 1.4), col, .35 * aa)
    put(L, icon("crown", int(s), col, 1.8), x, y + 60 * sink, 1, aa, rot=rot)
    if 0 < sink < 1:
        d = ImageDraw.Draw(L, "RGBA")
        for i in range(10):
            q = ((t * .9 + i / 10) % 1); bx = x + 40 * math.sin(i * 2.3 + t); by = y + 40 * sink - q * 140
            r = 3 + 3 * (1 - q); d.ellipse((bx - r, by - r, bx + r, by + r), outline=WHITEHOT + (int(200 * (1 - q) * sink),), width=2)

def crown_dust(L, x, y, t, t0, size=180, dur=2.6, col=HOT):
    """the crown breaks into dust that drifts away and falls"""
    k = _pin_((t - t0) / dur)
    spr = icon("crown", size, col, 1.8)
    if k <= 0: put(L, spr, x, y, 1, 1); return
    A = np.asarray(spr.getchannel("A")); ys_, xs_ = np.nonzero(A > 80)
    rng = np.random.default_rng(9); idx = rng.choice(len(xs_), min(900, len(xs_)), replace=False)
    d = ImageDraw.Draw(L, "RGBA")
    for i in idx:
        px = x - spr.width / 2 + xs_[i]; py = y - spr.height / 2 + ys_[i]
        dl = rng.uniform(0, .45); q = _pin_((k - dl) / (1 - dl)); q = E("power2.in")(q)
        dx = q * (rng.uniform(-60, 220) + 40 * math.sin(i)); dy = q * (rng.uniform(80, 420))
        a = int(255 * (1 - q) ** 1.3)
        if a > 4: d.ellipse((px + dx - 1.6, py + dy - 1.6, px + dx + 1.6, py + dy + 1.6), fill=col + (a,))

def high_ground(L, t, k, x=540, y=1300, w=520, h=170):
    """a raised shore above the water line, where the sign is set"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k)
    pts = [(x - w / 2 + w * u, y - h * math.sin(math.pi * u) ** 1.6) for u in np.linspace(0, 1, 60)]
    d.polygon(pts + [(x + w / 2, y + 40), (x - w / 2, y + 40)], fill=(26, 30, 10, A))
    d.line(pts, fill=EMBER + (A,), width=4)

def beacon(L, x, y, t, k, h=420):
    """a vertical beam of light marking the sign"""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(12):
        ww = 70 * (1 - i / 12) + 6
        d.rectangle((x - ww, y - h * k, x + ww, y), fill=HOT + (int(14 * k),))
    lay = lay.filter(ImageFilter.GaussianBlur(14)); L.paste(lay, (0, 0), lay)
    light(L, x, y, 200, HOT, .45 * k)

def date_card(top, big, sub, w=420, h=360):
    c = dcard(w, h, 30, (22, 26, 8), EMBER, 3)
    a = forged(top, "sl", 24, EMBER, 6)[0]; b = forged(big, "cz", 170, HOT, 2)[0]; s = forged(sub, "cz", 40, BONE, 4)[0]
    c.alpha_composite(a, ((w - a.width) // 2, 20)); c.alpha_composite(b, ((w - b.width) // 2, 60)); c.alpha_composite(s, ((w - s.width) // 2, h - 100)); return c
