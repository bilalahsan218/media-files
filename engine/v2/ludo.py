
# ==================================================================== ludo (reel43): 3D dice, the ludo board, an old nard board, coins, a stamp
PIPS = {1: [(0, 0)], 2: [(-.5, -.5), (.5, .5)], 3: [(-.5, -.5), (0, 0), (.5, .5)], 4: [(-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)],
        5: [(-.5, -.5), (.5, -.5), (0, 0), (-.5, .5), (.5, .5)], 6: [(-.5, -.55), (.5, -.55), (-.5, 0), (.5, 0), (-.5, .55), (.5, .55)]}
_CV = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], "float32")
# faces: (vertex indices in order, outward normal, value, u axis, v axis)
_FACES = [((4, 5, 7, 6), (1, 0, 0), 1, (0, 1, 0), (0, 0, 1)), ((0, 2, 3, 1), (-1, 0, 0), 6, (0, 1, 0), (0, 0, 1)),
          ((2, 6, 7, 3), (0, 1, 0), 2, (1, 0, 0), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0), 5, (1, 0, 0), (0, 0, 1)),
          ((1, 3, 7, 5), (0, 0, 1), 3, (1, 0, 0), (0, 1, 0)), ((0, 4, 6, 2), (0, 0, -1), 4, (1, 0, 0), (0, 1, 0))]
def _rot(ax, ay, az):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

def die3d(L, cx, cy, s, ax, ay, az, a=1.0, body=(30, 32, 26), pip=None, edge=None):
    """a rounded-looking cube with pips, lit from the upper left; s = half size in px"""
    if a <= 0: return
    pip = pip or EMBER; edge = edge or EMBER
    if a < 1:
        f = max(0, a); pip = tuple(int(c * f) for c in pip); edge = tuple(int(c * f) for c in edge); body = tuple(int(c * (.5 + .5 * f)) for c in body); a = 1.0
    R = _rot(ax, ay, az); V = _CV @ R.T
    def P(v):
        f = 1 / (1 + v[2] * .06); return (cx + v[0] * s * f, cy + v[1] * s * f)
    d = ImageDraw.Draw(L, "RGBA"); light = np.array([-.45, -.6, .66]); light /= np.linalg.norm(light)
    faces = []
    for idx, n, val, u, v in _FACES:
        nn = R @ np.array(n, "float32")
        if nn[2] <= .02: continue
        faces.append((float(np.mean(V[list(idx), 2])), idx, nn, val, R @ np.array(u, "float32"), R @ np.array(v, "float32"), R @ np.array(n, "float32")))
    faces.sort(key=lambda f: -f[0])
    for z, idx, nn, val, u, v, n in faces:
        sh = .55 + .5 * max(0, float(nn @ light))
        col = tuple(int(min(255, c * sh + 6)) for c in body)
        poly = [P(V[i]) for i in idx]
        d.polygon(poly, fill=col + (int(255 * a),))
        d.line(poly + [poly[0]], fill=edge + (int(200 * a * min(1, nn[2] * 1.5)),), width=max(1, int(s * .05)))
        for pu, pv in PIPS[val]:
            c3 = n * 1.002 + u * pu * .62 + v * pv * .62
            pts = [P(c3 + (u * math.cos(th) + v * math.sin(th)) * .15) for th in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
            d.polygon(pts, fill=pip + (int(255 * a * min(1, nn[2] * 2.5)),))

# rotations that bring each value to face the camera (+z): value -> (ax, ay)
FACE_UP = {1: (0, -math.pi / 2), 6: (0, math.pi / 2), 2: (math.pi / 2, 0), 5: (-math.pi / 2, 0), 3: (0, 0), 4: (math.pi, 0)}
def roll(L, cx, cy, s, t, t0, dur=1.2, value=6, spins=2.2, seed=1, a=1.0, from_xy=None, tilt=(.38, -.42)):
    """a die tumbles in and settles on a value, then idles with a gentle sway"""
    rng = np.random.default_rng(seed); q = _pin_((t - t0) / dur)
    if t < t0: return
    e = E("power3.out")(q)
    bx, by = FACE_UP[value]; bx += tilt[0]; by += tilt[1]
    ax = bx + (1 - e) * spins * 2 * math.pi * (1 if seed % 2 else -1); ay = by + (1 - e) * spins * math.pi * rng.uniform(.6, 1.2); az = (1 - e) * rng.uniform(-2, 2)
    x, y = cx, cy
    if from_xy:
        x = lerp(from_xy[0], cx, e); y = lerp(from_xy[1], cy, e) - math.sin(min(1, q * 1.4) * math.pi) * 160 * (1 - q)
    sway = .05 * math.sin(t * .9 + seed) * q
    put(L, radial(int(s * 1.3), (0, 0, 0), .55, 1.0), x + s * .15, y + s * 1.1, 1, .5 * a * min(1, q * 2))
    die3d(L, x, y, s, ax + sway, ay + sway * .7, az, a * min(1, q * 4))

# ---------------------------------------------------------------- ludo board (top view sprite, shown in perspective)
_LB = {}
def ludo_spr(n=15, cell=48):
    if n in _LB: return _LB[n]
    S = n * cell; im = Image.new("RGBA", (S + 40, S + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 20
    d.rounded_rectangle((0, 0, S + 39, S + 39), radius=26, fill=(24, 25, 20, 255), outline=EMBER + (255,), width=3)
    cols = [EMBER, (236, 236, 224), (150, 160, 120), (88, 96, 64)]
    corners = [(0, 0), (9, 0), (9, 9), (0, 9)]
    for (cx, cy), col in zip(corners, cols):
        x0, y0 = o + cx * cell, o + cy * cell
        d.rounded_rectangle((x0 + 4, y0 + 4, x0 + 6 * cell - 4, y0 + 6 * cell - 4), radius=18, fill=col + (255,))
        d.rounded_rectangle((x0 + cell, y0 + cell, x0 + 5 * cell, y0 + 5 * cell), radius=14, fill=(22, 23, 18, 255))
        for i, j in ((1.9, 1.9), (3.1, 1.9), (1.9, 3.1), (3.1, 3.1)):
            px, py = x0 + i * cell + cell / 2, y0 + j * cell + cell / 2
            d.ellipse((px - cell * .42, py - cell * .42, px + cell * .42, py + cell * .42), fill=col + (255,))
    for i in range(n):
        for j in range(n):
            inq = (i < 6 or i > 8) and (j < 6 or j > 8)
            if inq or (6 <= i <= 8 and 6 <= j <= 8): continue
            x0, y0 = o + i * cell, o + j * cell
            fill = (36, 38, 30, 255)
            if (j == 7 and 1 <= i <= 5): fill = cols[0] + (255,)
            if (i == 7 and 1 <= j <= 5): fill = cols[1] + (255,)
            if (j == 7 and 9 <= i <= 13): fill = cols[2] + (255,)
            if (i == 7 and 9 <= j <= 13): fill = cols[3] + (255,)
            d.rectangle((x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2), fill=fill, outline=(70, 74, 60, 255), width=1)
    c = o + 7.5 * cell; h = 1.5 * cell
    for k, col in enumerate([cols[1], cols[2], cols[3], cols[0]]):
        ang = [(-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)][k]
        d.polygon([(c, c), (c + ang[0] * h, c + ang[1] * h), (c + ang[2] * h, c + ang[3] * h)], fill=col + (255,))
    _LB[n] = im; return im

def ludo_board(L, cx, cy, t, k=1.0, w=860, tilt=.42, spin=0.0, a=1.0):
    """the board lying on a table, seen at an angle; k rises it in"""
    if k <= 0 or a <= 0: return
    spr = ludo_spr(); spr = spr.rotate(spin, resample=Image.BICUBIC, expand=False) if abs(spin) > .01 else spr
    S = spr.width; top = w * (1 - tilt * .55); hgt = w * (1 - tilt)
    out = Image.new("RGBA", (int(w) + 4, int(hgt) + 4), (0, 0, 0, 0))
    # perspective: map output quad (top narrower) to source square
    dst = [((w - top) / 2, 0), ((w + top) / 2, 0), (w, hgt), (0, hgt)]; src = [(0, 0), (S, 0), (S, S), (0, S)]
    A = []; B = []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B += [X, Y]
    coef = np.linalg.solve(np.array(A, "float64"), np.array(B, "float64"))
    out = spr.transform(out.size, Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
    sh = radial(int(w * .55), (0, 0, 0), .7, 1.0)
    put(L, sh, cx, cy + hgt * .42, 1, .5 * a * k)
    put(L, out, cx, cy + 120 * (1 - k), 1, a * min(1, k * 1.3))

def board_pt(cx, cy, u, v, w=860, tilt=.42):
    """position on the tilted board for board coords u, v in 0..1"""
    top = w * (1 - tilt * .55); hgt = w * (1 - tilt); half = lerp(top, w, v) / 2
    return cx - half + 2 * half * u, cy - hgt / 2 + hgt * v

def token(L, x, y, col, s=26, a=1.0, lift=0.0):
    if a <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    d.ellipse((x - s * 1.05, y - s * .45 + 4, x + s * 1.05, y + s * .45 + 4), fill=(0, 0, 0, int(120 * a)))
    yy = y - lift
    d.ellipse((x - s, yy - s * .55 - 10, x + s, yy + s * .55 - 10), fill=tuple(int(c * .65) for c in col) + (int(255 * a),))
    d.rectangle((x - s, yy - 10 - s * .1, x + s, yy - 10), fill=tuple(int(c * .65) for c in col) + (int(255 * a),))
    d.ellipse((x - s, yy - s * .55 - 22, x + s, yy + s * .55 - 22), fill=col + (int(255 * a),), outline=(16, 18, 6, int(200 * a)), width=2)

# ---------------------------------------------------------------- an old nard board (backgammon-like): two halves of points
_NB = {}
def nard_spr(w=820, h=560):
    if (w, h) in _NB: return _NB[(w, h)]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=(52, 46, 32, 255), outline=(150, 132, 84, 255), width=4)
    d.rectangle((24, 24, w - 25, h - 25), fill=(30, 28, 20, 255)); bar = w / 2
    d.rectangle((bar - 14, 24, bar + 14, h - 25), fill=(52, 46, 32, 255))
    pw = (w / 2 - 24 - 14) / 6
    for half in (0, 1):
        x0 = 24 if half == 0 else bar + 14
        for i in range(6):
            xl = x0 + i * pw; col = (190, 170, 110, 255) if i % 2 == 0 else (110, 92, 60, 255)
            d.polygon([(xl + 2, 26), (xl + pw - 2, 26), (xl + pw / 2, h * .44)], fill=col)
            col2 = (110, 92, 60, 255) if i % 2 == 0 else (190, 170, 110, 255)
            d.polygon([(xl + 2, h - 26), (xl + pw - 2, h - 26), (xl + pw / 2, h * .56)], fill=col2)
    im = im.filter(ImageFilter.GaussianBlur(.4)); _NB[(w, h)] = im; return im

# ---------------------------------------------------------------- coins and a stamp
def coin(L, x, y, r, t, a=1.0, spin=0.0, flat=1.0):
    if a <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); sx = max(.12, abs(math.cos(spin))); ry = r * flat; th = max(4, r * .22)
    d.ellipse((x - r * sx, y - ry + th, x + r * sx, y + ry + th), fill=(120, 140, 20, int(255 * a)))
    d.rectangle((x - r * sx, y, x + r * sx, y + th), fill=(120, 140, 20, int(255 * a)))
    d.ellipse((x - r * sx, y - ry, x + r * sx, y + ry), fill=EMBER + (int(255 * a),), outline=(150, 180, 10, int(255 * a)), width=3)
    if sx > .4: d.ellipse((x - r * .62 * sx, y - ry * .62, x + r * .62 * sx, y + ry * .62), outline=(120, 150, 0, int(220 * a)), width=3)

def stamp(L, text, x, y, t, t0, col=None, size=84, rot=-8, until=None):
    col = col or RED; k = tw(t, t0, .38, "back.out(2.2)")
    if until is not None: k *= 1 - tw(t, until, .3)
    if k <= 0: return 0
    tx = T(text, SL(size, "Black") if False else SL(size, "Bold"), col, track=6)
    im = Image.new("RGBA", (tx.width + 80, tx.height + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=18, outline=col + (255,), width=7)
    d.rounded_rectangle((18, 18, im.width - 19, im.height - 19), radius=12, outline=col + (150,), width=2)
    im.alpha_composite(tx, (40, 30))
    put(L, im, x, y, lerp(1.8, 1, k), min(1, k * 1.5), rot=rot); return k
