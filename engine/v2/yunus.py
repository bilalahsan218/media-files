# ==================================================================== Yunus (AS) reel: side view of the sea, the laden ship, the lots, the great fish, the darknesses, the shore and the gourd vine
SURF = 960

def underwater(L, t, k, surf=SURF, rough=1.0, dark=0.0):
    """the sea seen from the side: a moving surface line, light shafts from above, deepening water, rising bubbles"""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xs = np.arange(-20, W + 21, 10)
    ys = surf + 12 * rough * np.sin(xs * .012 + t * 1.3) + 6 * rough * np.sin(xs * .031 - t * 2.1)
    poly = [(float(x), float(y)) for x, y in zip(xs, ys)] + [(W + 20, H), (-20, H)]
    d.polygon(poly, fill=(14, 24, 8, int(190 * k)))
    for j in range(8):                                    # depth bands
        y0 = surf + 60 + j * 120
        d.rectangle((0, y0, W, y0 + 120), fill=(0, 0, 0, int(18 * k * j * (1 + dark))))
    lay = lay.filter(ImageFilter.GaussianBlur(2)); L.paste(lay, (0, 0), lay)
    if dark < .8:                                          # light shafts
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        for i in range(6):
            x = 120 + i * 170 + 40 * math.sin(t * .3 + i); w = 40 + 20 * math.sin(i * 1.7)
            ds.polygon([(x - w, surf), (x + w, surf), (x + w * 2.6 + 120, H), (x - w * .4 + 120, H)], fill=HOT + (int(16 * k * (1 - dark) * (.6 + .4 * math.sin(t * .8 + i))),))
        sh = sh.filter(ImageFilter.GaussianBlur(18)); L.paste(sh, (0, 0), sh)
    d2 = ImageDraw.Draw(L, "RGBA")
    d2.line([(float(x), float(y)) for x, y in zip(xs, ys)], fill=HOT + (int(220 * k),), width=3)
    rng = np.random.default_rng(21)
    for i in range(28):                                    # bubbles
        q = (t * .12 + rng.random()) % 1; bx = rng.uniform(40, W - 40) + 10 * math.sin(t + i); by = H - q * (H - surf - 30)
        r = 2 + 4 * rng.random(); d2.ellipse((bx - r, by - r, bx + r, by + r), outline=BONE + (int(120 * k * (1 - dark * .7)),), width=2)

def ship(L, x, y, s, t, k, rough=1.0):
    """a laden ship on the surface, cargo stacked on deck, rocking with the waves"""
    if k <= 0: return
    S = 2; w, h = int(s * 1.6), int(s * 1.5)
    lay = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = int(255 * k)
    cx, by = w / 2 * S, h * .78 * S; hw = s * .7 * S; hh = s * .22 * S
    hull = [(cx - hw, by - hh), (cx + hw, by - hh), (cx + hw * .7, by), (cx - hw * .7, by)]
    d.polygon(hull, fill=(26, 30, 10, A)); d.line(hull + [hull[0]], fill=HOT + (A,), width=5 * S)
    for i in range(5):                                     # cargo
        bw = s * .16 * S; bx = cx - hw * .7 + i * bw * 1.15; bh = bw * (.8 + .3 * ((i * 7) % 3) / 2)
        d.rectangle((bx, by - hh - bh, bx + bw, by - hh), fill=(40, 46, 14, A), outline=EMBER + (A,), width=3 * S)
    d.line((cx, by - hh, cx, by - hh - s * .95 * S), fill=HOT + (A,), width=5 * S)
    d.polygon([(cx + 6 * S, by - hh - s * .9 * S), (cx + 6 * S, by - hh - s * .3 * S), (cx + s * .5 * S, by - hh - s * .35 * S)], fill=(200, 230, 90, int(170 * k)))
    lay = lay.resize((w, h), Image.LANCZOS)
    rot = 7 * rough * math.sin(t * 1.4); bob = 8 * rough * math.sin(t * 1.4 + 1)
    put(L, lay.rotate(rot, resample=Image.BICUBIC, expand=True), x, y - h * .28 + bob, 1, 1)

def storm(L, t, k):
    """rain streaks and a flicker of lightning"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(5)
    for i in range(90):
        q = (t * 1.6 + rng.random()) % 1; x = rng.uniform(-100, W); y = q * (SURF + 80)
        d.line((x, y, x + 18, y + 46), fill=BONE + (int(90 * k),), width=2)
    fl = max(0, math.sin(t * 3.1) * math.sin(t * 7.3)) ** 6
    if fl > .05:
        L.paste(Image.new("RGB", (W, H), WHITEHOT), (0, 0), Image.new("L", (W, H), int(70 * fl * k)))

def lots(L, x, y, t, k, pick=0.0):
    """three lots shuffled; the drawn one rises and glows coral"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k)
    for i in range(3):
        sh = math.sin(t * 6 + i * 2.1) * 60 * (1 - pick)
        lx = x + (i - 1) * 110 + sh; up = 120 * E("back.out(1.6)")(pick) if i == 1 else 0
        col = BLOOD if (i == 1 and pick > .3) else HOT
        d.rounded_rectangle((lx - 16, y - 120 - up, lx + 16, y - up), 10, fill=col + (A,))
        if i == 1 and pick > .3: light(L, lx, y - 60 - up, 140, BLOOD, .5 * pick)

def fish(L, x, y, s, t, k, mouth=0.0, glow=0.0, flip=False, inner=None):
    """the great fish, side view: long body, sweeping tail, an eye-less smooth outline; mouth 0..1 opens the jaw"""
    if k <= 0: return
    S = 2; w, h = int(s * 2.4), int(s * 1.1)
    lay = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = int(255 * k)
    cy = h / 2 * S; L0 = s * 2.0 * S; x0 = (w * S - L0) / 2
    sw = math.sin(t * 2.2)
    top, bot = [], []
    for u in np.linspace(0, 1, 70):                         # head at u=0 (right), tail at u=1 (left)
        th = s * .36 * S * (math.sin(math.pi * min(1, u * 1.15)) ** .7) * (1 - .55 * u ** 2)
        bend = 26 * S * sw * u ** 2
        px = x0 + L0 * (1 - u)
        top.append((px, cy - th + bend)); bot.append((px, cy + th * .9 + bend))
    jaw = mouth * s * .22 * S
    head = top[0]; bot[0] = (bot[0][0], bot[0][1] + jaw); bot[1] = (bot[1][0], bot[1][1] + jaw * .7)
    tx, ty = top[-1]; tb = 26 * S * sw
    tail = [(tx, ty), (tx - s * .35 * S, ty - s * .32 * S + tb), (tx - s * .2 * S, cy + tb), (tx - s * .35 * S, cy + s * .32 * S + tb), (bot[-1][0], bot[-1][1])]
    body = top + tail[1:4] + bot[::-1]
    d.polygon(body, fill=(18, 24, 10, A))
    if glow > 0:
        d.polygon(body, fill=(236, 255, 140, int(80 * glow * k)))
    d.line(body + [body[0]], fill=HOT + (A,), width=5 * S, joint="curve")
    for j in range(4):                                       # gill and belly lines
        gx = x0 + L0 * (.78 - j * .05)
        d.arc((gx - s * .1 * S, cy - s * .22 * S, gx + s * .1 * S, cy + s * .22 * S), 250, 290, fill=EMBER + (int(180 * k),), width=3 * S)
    for j in range(6):
        gy = cy + s * (.1 + j * .035) * S; d.line((x0 + L0 * .2, gy + 20 * S * sw * .2, x0 + L0 * .78, gy), fill=EMBER + (int(60 * k),), width=2 * S)
    lay = lay.resize((w, h), Image.LANCZOS)
    if flip: lay = lay.transpose(Image.FLIP_LEFT_RIGHT)
    if glow > 0: light(L, x, y, int(s * 1.4), HOT, .5 * glow * k)
    put(L, lay, x, y, 1, 1)

def veils(L, x, y, t, k, n=3, r0=260):
    """the darknesses: layered dark rings closing in"""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        kk = _pin_(k * n - i)
        r = (r0 + i * 150) * (1.6 - .6 * E("power2.out")(kk))
        d.ellipse((x - r, y - r * .8, x + r, y + r * .8), outline=(0, 0, 0, int(200 * kk)), width=110)
    lay = lay.filter(ImageFilter.GaussianBlur(30)); L.paste(lay, (0, 0), lay)

def shore(L, t, k, y=1320):
    """open, empty land rising out of the water on the right"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k)
    pts = [(lerp(120, W + 40, u), y - 140 * math.sin(u * math.pi * .55) ** 1.4 - 10 * math.sin(u * 9)) for u in np.linspace(0, 1, 60)]
    d.polygon(pts + [(W + 40, H), (120, H)], fill=(30, 32, 12, A)); d.line(pts, fill=HOT + (A,), width=4)

def vine(L, x, y, t, k, span=520):
    """a gourd vine growing along the ground with broad leaves and a small round gourd"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); n = 60; pts = []
    for i in range(int(n * k) + 1):
        u = i / n; px = x - span / 2 + span * u; py = y - 60 * math.sin(u * math.pi) - 18 * math.sin(u * 14 + t * .8)
        pts.append((px, py))
    if len(pts) > 1: d.line(pts, fill=(170, 220, 60, 255), width=6)
    for j in range(7):                                       # leaves unfurl as the stem passes them
        u = (j + .5) / 7
        if k < u: break
        lk = _pin_((k - u) * 6); px = x - span / 2 + span * u; py = y - 60 * math.sin(u * math.pi) - 18 * math.sin(u * 14 + t * .8)
        r = 46 * lk; side = -1 if j % 2 else 1
        cx, cy = px + side * 10, py - r * .9 * side
        d.ellipse((cx - r, cy - r * .75, cx + r, cy + r * .75), fill=(120, 190, 40, int(230 * lk)), outline=HOT + (int(255 * lk),), width=3)
        d.line((px, py, cx, cy), fill=(170, 220, 60, int(255 * lk)), width=3)
    if k > .8:
        gk = _pin_((k - .8) * 5); gx, gy = x + span * .15, y - 40
        d.ellipse((gx - 30 * gk, gy - 24 * gk, gx + 30 * gk, gy + 24 * gk), fill=(220, 236, 120, int(240 * gk)), outline=HOT + (255,), width=3)

def crowd(L, x, y, t, k, lit=0.0, n=420, w=860, h=300, seed=6):
    """a great crowd as dots; lit 0..1 sweeps light through them from the centre"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(seed)
    for i in range(n):
        px = x + rng.normal(0, w / 4); py = y + rng.normal(0, h / 4)
        if abs(px - x) > w / 2 or abs(py - y) > h / 2: continue
        dist = math.hypot((px - x) / (w / 2), (py - y) / (h / 2)); on = _pin_((lit * 1.4 - dist) * 4)
        r = 4 + 1.5 * rng.random()
        col = (int(lerp(90, 236, on)), int(lerp(96, 255, on)), int(lerp(70, 140, on)))
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(230 * k * rng.uniform(.6, 1)),))
    if lit > 0: light(L, x, y, int(w * .5), HOT, .3 * lit * k)

def dark_cloud(L, x, y, t, k, lift=0.0):
    """a heavy dark cloud of coming punishment; lift 0..1 breaks it up and carries it away"""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(13)
    for i in range(26):
        px = x + rng.uniform(-380, 380) + lift * rng.uniform(-500, 500); py = y + rng.uniform(-60, 60) - lift * rng.uniform(100, 400)
        r = rng.uniform(60, 120) * (1 + .4 * lift)
        d.ellipse((px - r, py - r * .6, px + r, py + r * .6), fill=(30, 10, 8, int(200 * k * (1 - lift) ** 1.5)))
    lay = lay.filter(ImageFilter.GaussianBlur(22)); L.paste(lay, (0, 0), lay)
