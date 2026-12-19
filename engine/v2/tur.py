
# ==================================================================== tur (reel42): the mountain, its cracks and collapse, ranges, valley, nights grid
_MT = {}
def _profile(w, h, seed):
    """ridge height (0..h) along x: a rugged massif with a main summit, a second crag and broken shoulders"""
    rng = np.random.default_rng(seed); xs = np.linspace(0, 1, w)
    pk = .52 + rng.uniform(-.03, .03)
    y = np.exp(-((xs - pk) / .17) ** 2) * .72 + np.exp(-((xs - pk + .17) / .09) ** 2) * .38 + np.exp(-((xs - pk - .2) / .12) ** 2) * .42
    y += np.clip(1 - np.abs(xs - .5) * 2.1, 0, 1) ** 1.3 * .22
    n = np.zeros(w)
    for f, a in ((7, .05), (17, .03), (41, .018), (97, .009), (210, .004)):
        ph = rng.uniform(0, 6.28); n += a * (1 - 2 * np.abs(np.sin(xs * f * math.pi / 2 + ph)))
    y = np.clip(y + n * np.clip(y * 3, 0, 1), 0, None); y = y / y.max()
    edge = np.clip(np.minimum(xs, 1 - xs) / .05, 0, 1); return y * edge * h

def mtn_sprite(w=900, h=620, seed=4, rim=EMBER):
    key = (w, h, seed, rim)
    if key in _MT: return _MT[key]
    prof = _profile(w, h, seed); P = 40
    m = Image.new("L", (w + 2 * P, h + 2 * P), 0); d = ImageDraw.Draw(m)
    pts = [(P + i, P + h - prof[i]) for i in range(w)]; d.polygon([(P, P + h)] + pts + [(P + w - 1, P + h)], fill=255)
    M = np.asarray(m).astype("float32") / 255
    yy, xx = np.mgrid[0:h + 2 * P, 0:w + 2 * P].astype("float32")
    g = np.clip((yy - P) / h, 0, 1)
    body = np.zeros((h + 2 * P, w + 2 * P, 3), "float32")
    for c, (a, b) in enumerate(zip((52, 56, 40), (13, 14, 11))): body[..., c] = a + (b - a) * g ** .8
    # light from upper left: faces turned left are brighter
    slope = np.zeros(w); slope[1:-1] = (prof[2:] - prof[:-2]) / 2
    lit = np.clip(slope / 3.0, -1, 1); litmap = np.zeros_like(M); litmap[:, P:P + w] = lit[None, :]
    body *= (1 + .35 * litmap * (1 - g) ** 1.5)[..., None]
    # strata: contour lines that follow the ridge, faint lime
    st = Image.new("L", m.size, 0); ds = ImageDraw.Draw(st)
    for j in range(1, 9):
        f = j / 9; s_ = 1 - f * .9
        ln = [(P + i, P + h - prof[i] * s_ - f * 26 * math.sin(i / 41 + j)) for i in range(0, w, 6)]
        ds.line(ln, fill=int(46 * (1 - f * .6)), width=2)
    rg_ = np.random.default_rng(seed + 1)
    for j in range(46):
        x0 = rg_.uniform(.06, .94) * w; y0 = h - prof[int(x0)] + rg_.uniform(4, 30); x, y = x0, y0; ln = [(P + x, P + y)]
        dx = (x0 / w - .5) * 1.4
        for _ in range(int(rg_.uniform(4, 11))):
            x += dx * 14 + rg_.uniform(-8, 8); y += rg_.uniform(18, 34); ln.append((P + x, P + y))
        ds.line(ln, fill=int(rg_.uniform(30, 80)), width=int(rg_.uniform(1, 3)))
    st = np.asarray(st.filter(ImageFilter.GaussianBlur(.8))).astype("float32") / 255 * M
    body += st[..., None] * np.array(rim, "float32") * .55
    # rim light along the ridge
    rl = Image.new("L", m.size, 0); dr = ImageDraw.Draw(rl); dr.line(pts, fill=255, width=4)
    rg = np.asarray(rl.filter(ImageFilter.GaussianBlur(10))).astype("float32") / 255
    rl = np.asarray(rl.filter(ImageFilter.GaussianBlur(1.2))).astype("float32") / 255
    side = np.clip(.45 + .55 * (litmap + .2), .25, 1)
    rgb = body * M[..., None] + (rl * side)[..., None] * np.array(rim, "float32") * 1.0 + (rg * side * .9)[..., None] * np.array(rim, "float32") * .7
    a = np.clip(M + rg * side * .8 + rl * side, 0, 1)
    rgb = rgb / np.maximum(a, 1e-3)[..., None]
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype("uint8")
    spr = Image.fromarray(out, "RGBA"); _MT[key] = (spr, prof, P); return _MT[key]

def mountain(L, x, base_y, t, k=1.0, w=900, h=620, seed=4, a=1.0, sc=1.0, breathe=True):
    """the mountain rising in; (x, base_y) is the centre of its foot"""
    if k <= 0 or a <= 0: return
    spr, prof, P = mtn_sprite(w, h, seed)
    s = sc * (1 + (.006 * math.sin(t * .5) if breathe else 0))
    yy = base_y - h / 2 * s + 160 * (1 - k)
    put(L, spr, x, yy, s, a * min(1, k * 1.3))

def peak_xy(x, base_y, w=900, h=620, seed=4, sc=1.0):
    spr, prof, P = mtn_sprite(w, h, seed); i = int(np.argmax(prof))
    return x + (i - w / 2) * sc, base_y - prof[i] * sc

def ground(L, y, a=1.0, col=(20, 21, 16)):
    """a flat plain from y down, with a lime horizon hairline"""
    if a <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    d.rectangle((0, y, W, H), fill=col + (int(255 * a),))
    d.line((0, y, W, y), fill=EMBER + (int(90 * a),), width=2)
    for i in range(7):
        yy = y + 18 * (i + 1) ** 1.6
        d.line((0, yy, W, yy), fill=(46, 48, 36, int(110 * a * (1 - i / 7))), width=1)

def _range_prof(seed, amp, n=W + 400):
    rng = np.random.default_rng(seed); xs = np.arange(n)
    y = np.zeros(n)
    for f, a in ((1 / 420, 1), (1 / 170, .45), (1 / 60, .14), (1 / 21, .05)):
        y += a * np.sin(xs * f * 2 * math.pi + rng.uniform(0, 6.28))
    return (y - y.min()) / (y.max() - y.min()) * amp
_RG = {}
def ranges(L, t, base_y, a=1.0, cam_x=0.0, layers=((11, 210, .25, (30, 32, 26)), (12, 150, .5, (22, 24, 19)))):
    """distant ridges behind the hero, parallax with cam_x"""
    if a <= 0: return
    for seed, amp, par, col in layers:
        if (seed, amp) not in _RG:
            pr = _range_prof(seed, amp); m = Image.new("L", (len(pr), int(amp) + 40), 0)
            ImageDraw.Draw(m).polygon([(0, amp + 40)] + [(i, amp + 20 - pr[i]) for i in range(len(pr))] + [(len(pr) - 1, amp + 40)], fill=255)
            lay = Image.new("RGBA", m.size, col + (0,)); lay.putalpha(m)
            rim = Image.new("L", m.size, 0); ImageDraw.Draw(rim).line([(i, amp + 20 - pr[i]) for i in range(0, len(pr), 3)], fill=90, width=2)
            rl = Image.new("RGBA", m.size, EMBER + (0,)); rl.putalpha(rim.filter(ImageFilter.GaussianBlur(1)))
            lay.alpha_composite(rl); _RG[(seed, amp)] = lay
        lay = _RG[(seed, amp)]
        ox = -200 - cam_x * par + 30 * math.sin(t * .05 + seed)
        put(L, lay, ox + lay.width / 2, base_y - lay.height / 2 + 20, 1, a)

_SK = np.random.default_rng(77)
SKY = [(_SK.uniform(0, W), _SK.uniform(0, 1250) ** 1.1 / 1250 ** .1, _SK.uniform(.5, 2.0), _SK.uniform(0, 6.28), _SK.uniform(.4, 2.2)) for _ in range(220)]
def stars2(L, t, a=1.0, ymax=1200):
    if a <= .02: return
    d = ImageDraw.Draw(L, "RGBA")
    for x, y, r, ph, sp in SKY:
        if y > ymax: continue
        tw_ = .5 + .5 * math.sin(t * sp + ph); al = int(220 * a * tw_ * (1 - y / 1400))
        if al > 6: d.ellipse((x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill=(236, 240, 222, al))

# ---------------------------------------------------------------- cracks and collapse
def _crack_paths(w, h, seed):
    spr, prof, P = mtn_sprite(w, h, seed); rng = np.random.default_rng(seed + 9); paths = []
    pk = int(np.argmax(prof))
    for j in range(7):
        x0 = pk + rng.uniform(-90, 90); x0 = int(np.clip(x0, 5, w - 5)); y0 = h - prof[x0] + 6
        pts = [(x0, y0)]; x, y = x0, y0; ang = math.pi / 2 + rng.uniform(-.7, .7)
        for s in range(14):
            ang += rng.uniform(-.45, .45); L_ = rng.uniform(18, 46)
            x += math.cos(ang) * L_; y += math.sin(ang) * L_
            if y > h - 4 or x < 4 or x > w - 4: break
            if h - y > prof[int(x)] - 4: y = h - prof[int(x)] + 8
            pts.append((x, y))
        paths.append(pts)
    return paths
_CK = {}
def cracks(L, x, base_y, t, t0, dur=.9, w=900, h=620, seed=4, sc=1.0, a=1.0, t_off=None):
    if t_off is not None: a *= 1 - tw(t, t_off, .35)
    if t < t0 or a <= 0: return
    key = (w, h, seed)
    if key not in _CK: _CK[key] = _crack_paths(w, h, seed)
    q = _pin_((t - t0) / dur); d = ImageDraw.Draw(L, "RGBA")
    for j, pts in enumerate(_CK[key]):
        qq = _pin_(q * 1.3 - j * .05); n = max(2, int(len(pts) * qq))
        if qq <= 0: continue
        P_ = [(x + (px - w / 2) * sc, base_y - (h - py) * sc) for px, py in pts[:n]]
        d.line(P_, fill=(6, 7, 5, int(255 * a)), width=max(3, int(7 * sc))); d.line(P_, fill=EMBER + (int(150 * a),), width=1)

_SH = {}
def _shards(w, h, seed, cell=40):
    spr, prof, P = mtn_sprite(w, h, seed); rng = np.random.default_rng(seed + 3)
    A = np.asarray(spr.getchannel("A")); out = []
    nx, ny = w // cell + 2, h // cell + 2
    grid = [[(P + i * cell + rng.uniform(-.35, .35) * cell, P + j * cell + rng.uniform(-.35, .35) * cell) for j in range(ny)] for i in range(nx)]
    for i in range(nx - 1):
        for j in range(ny - 1):
          q4 = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
          tris = [[q4[0], q4[1], q4[2]], [q4[0], q4[2], q4[3]]] if rng.random() < .5 else [[q4[0], q4[1], q4[3]], [q4[1], q4[2], q4[3]]]
          for poly in tris:
            cx = sum(p[0] for p in poly) / 3; cy = sum(p[1] for p in poly) / 3
            if not (0 <= int(cy) < A.shape[0] and 0 <= int(cx) < A.shape[1]) or A[int(cy), int(cx)] < 60: continue
            x0 = int(min(p[0] for p in poly)); y0 = int(min(p[1] for p in poly)); x1 = int(max(p[0] for p in poly)) + 1; y1 = int(max(p[1] for p in poly)) + 1
            m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(px - x0, py - y0) for px, py in poly], fill=255)
            c = spr.crop((x0, y0, x1, y1)); al = ImageChops.multiply(c.getchannel("A"), m); c.putalpha(al)
            if c.getbbox() is None: continue
            hr = 1 - (cy - P) / h                                   # 1 at the top
            out.append((c, (x0 + x1) / 2 - P - w / 2, (y0 + y1) / 2 - P - h, hr, rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(-60, 60)))
    return out

def collapse(L, x, base_y, t, t0, dur=2.4, w=900, h=620, seed=4, sc=1.0, a=1.0):
    """the mountain breaks into pieces that fall and spread into a low, levelled bed of rubble and dust"""
    key = (w, h, seed)
    if key not in _SH: _SH[key] = _shards(w, h, seed)
    q = (t - t0) / dur
    if q <= 0: return mountain(L, x, base_y, t, 1, w, h, seed, a, sc, breathe=False)
    # the levelled bed grows
    kb = E("power2.out")(_pin_(q * 1.2)); d = ImageDraw.Draw(L, "RGBA")
    if kb > 0:
        bw = w * sc * (.55 + .5 * kb); bh = 46 * sc * kb
        d.ellipse((x - bw / 2, base_y - bh, x + bw / 2, base_y + bh * .6), fill=(30, 31, 25, int(255 * a)))
        d.arc((x - bw / 2, base_y - bh, x + bw / 2, base_y + bh * .6), 190, 350, fill=EMBER + (int(120 * a * kb),), width=2)
    for spr, ox, oy, hr, side, r1, rot in _SH[key]:
        delay = (1 - hr) * .32 + r1 * .12
        qi = _pin_((q - delay) / .55)
        if qi <= 0:
            put(L, spr, x + ox * sc, base_y + oy * sc, sc, a); continue
        fall = E("power2.in")(qi)
        tx = ox * (1.25 + .5 * r1) + side * 60; ty = -10 - r1 * 30
        px = lerp(ox, tx, E("power2.out")(qi)); py = lerp(oy, ty, fall)
        al = a * (1 - .75 * _pin_((qi - .7) / .3))
        s_ = sc * (1 - .45 * fall)
        put(L, spr, x + px * sc, base_y + py * sc, s_, al, rot=rot * fall)
    # debris
    rng = np.random.default_rng(8); d = ImageDraw.Draw(L, "RGBA")
    for i in range(90):
        st = rng.uniform(0, .45); qq = _pin_((q - st) / .7)
        if qq <= 0 or qq >= 1: continue
        x0 = rng.uniform(-.35, .35) * w; y0 = -rng.uniform(.1, .9) * h; vx = rng.uniform(-1, 1) * 320; vy = -rng.uniform(80, 360)
        px = x + (x0 + vx * qq) * sc; py = base_y + (y0 + vy * qq + 900 * qq * qq) * sc
        if py > base_y: continue
        r = rng.uniform(1.5, 4.5) * sc; al = int(230 * a * (1 - qq))
        d.ellipse((px - r, py - r, px + r, py + r), fill=((180, 186, 150) if i % 3 else EMBER) + (al,))
    # dust
    rng = np.random.default_rng(5)
    for i in range(26):
        st = rng.uniform(0, .5); qq = _pin_((q - st) / .9)
        if qq <= 0 or qq >= 1: continue
        ox = rng.uniform(-.55, .55) * w * sc; rr = rng.uniform(70, 150) * sc
        put(L, radial(70, (150, 152, 128), .9, 1.4), x + ox * (1 + .6 * qq), base_y - 40 - rng.uniform(40, h * .8) * sc * (1 - qq * .4), rr * (1 + 1.6 * qq) / 70, a * .75 * (1 - qq) * min(1, qq * 6))

# ---------------------------------------------------------------- the valley (28:30): two slopes, the right bank, a plain tree
def valley(L, t, k, y=1240, a=1.0):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); al = int(255 * a * k)
    left = [(0, y - 520), (140, y - 430), (250, y - 290), (340, y - 130), (420, y - 30), (470, y)]
    right = [(W - 360, y), (W - 300, y - 40), (W - 230, y - 170), (W - 150, y - 330), (W - 70, y - 470), (W, y - 540)]
    d.polygon(left + right + [(W, H), (0, H)], fill=(22, 23, 18, al))
    d.polygon(right + [(W, H), (W - 360, H)], fill=(28, 30, 22, int(al * .7)))
    d.line(left, fill=EMBER + (int(90 * a * k),), width=3); d.line(right, fill=EMBER + (int(210 * a * k),), width=4)
    d.line((470, y, W - 360, y), fill=EMBER + (int(60 * a * k),), width=2)
    for i in range(6):
        yy = y + 16 * (i + 1) ** 1.5; d.line((0, yy, W, yy), fill=(44, 46, 34, int(90 * a * k * (1 - i / 6))), width=1)

def tree_spr(s=1.0, col=None):
    col = col or BONE; im = Image.new("RGBA", (int(260 * s), int(300 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = im.width / 2; base = im.height - 8 * s
    d.line((cx, base, cx, base - 110 * s), fill=col + (255,), width=int(6 * s))
    d.line((cx, base - 70 * s, cx - 50 * s, base - 130 * s), fill=col + (255,), width=int(4 * s))
    d.line((cx, base - 90 * s, cx + 56 * s, base - 150 * s), fill=col + (255,), width=int(4 * s))
    for (ox, oy, r) in ((-60, -160, 52), (0, -200, 66), (62, -170, 54), (-20, -140, 50), (30, -130, 46)):
        d.ellipse((cx + (ox - r) * s, base + (oy - r * .75) * s, cx + (ox + r) * s, base + (oy + r * .75) * s), outline=col + (255,), width=int(3 * s))
    return im

# ---------------------------------------------------------------- forty nights
def nights_grid(L, cx, cy, t, t_in, lit30_t0, lit30_dur, lit10_t0, lit10_dur, k_out=1.0, cols=8, gap=104):
    k = tw(t, t_in, .6) * k_out
    if k <= 0: return
    rows = 5; x0 = cx - (cols - 1) * gap / 2; y0 = cy - (rows - 1) * gap / 2
    d = ImageDraw.Draw(L, "RGBA")
    for i in range(40):
        r_, c_ = divmod(i, cols); x = x0 + c_ * gap; y = y0 + r_ * gap
        if i < 30: kl = tw(t, lit30_t0 + lit30_dur * i / 30, .3)
        else: kl = tw(t, lit10_t0 + lit10_dur * (i - 30) / 10, .3, "back.out(2)")
        ki = tw(t, t_in + i * .012, .4) * k_out
        if ki <= 0: continue
        d.rounded_rectangle((x - 40, y - 40, x + 40, y + 40), radius=16, fill=(30, 31, 26, int(235 * ki)), outline=((EMBER if i >= 30 else (90, 94, 78)) if kl > 0 else (58, 60, 52)) + (int(255 * ki),), width=2)
        col = (EMBER if i >= 30 else HOT) if kl > 0 else (70, 72, 62)
        if kl > 0: light(L, x, y, 60, EMBER, .22 * kl * ki)
        put(L, icon("moon", 40, col, 2.0), x, y, lerp(.8, 1, kl) if kl > 0 else .8, ki * (.5 + .5 * kl))
