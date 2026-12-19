# ==================================================================== Al-Baqarah reel: open book of light, lit house, two clouds, the greatest verse (dark-lime)
def book(L, x, y, w, t, k, open_k=1.0, glow=1.0, lines=True):
    """an open book seen from the front: two curved pages, rows of light for text, light rising off it"""
    if k <= 0: return
    S = 2; W2, H2 = int(w * 1.3), int(w * .9)
    lay = Image.new("RGBA", (W2 * S, H2 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = W2 / 2 * S, H2 * .78 * S; pw = w / 2 * S * (.15 + .85 * open_k); ph = w * .55 * S
    for side in (-1, 1):
        top = [(cx + side * pw * u, cy - ph - 18 * S * math.sin(math.pi * u) * open_k) for u in np.linspace(0, 1, 30)]
        bot = [(cx + side * pw * u, cy - 12 * S * math.sin(math.pi * u) * open_k) for u in np.linspace(1, 0, 30)]
        d.polygon(top + bot, fill=(30, 36, 10, int(235 * k)), outline=HOT + (int(255 * k),))
        d.line(top + bot + [top[0]], fill=HOT + (int(255 * k),), width=4 * S)
        if lines and open_k > .5:
            for j in range(7):
                yy = cy - ph + (j + 1.2) * ph / 8.5; a = int(200 * k * _pin_((open_k - .5) * 2))
                x0 = cx + side * pw * .14; x1 = cx + side * pw * (.86 - .1 * (j == 6))
                xs = sorted((x0, x1))
                d.line((xs[0], yy - 10 * S * math.sin(math.pi * .5) * 0, xs[1], yy), fill=EMBER + (a,), width=3 * S)
    d.line((cx, cy - ph - 4 * S, cx, cy), fill=WHITEHOT + (int(230 * k),), width=4 * S)
    lay = lay.resize((W2, H2), Image.LANCZOS)
    light(L, x, y - w * .3, int(w * .9), HOT, .45 * k * glow)
    put(L, lay.filter(ImageFilter.GaussianBlur(10)), x, y - H2 * .28, 1, .5 * k * glow)
    put(L, lay, x, y - H2 * .28, 1, 1)
    if glow > 0 and open_k > .6:                      # light rising off the open pages
        d2 = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(7)
        for i in range(26):
            q = (t * .35 + rng.random()) % 1; px = x + rng.uniform(-w * .45, w * .45) * (1 - q * .4)
            py = y - w * .5 - q * w * .9; r = 2 + 2.5 * (1 - q)
            d2.ellipse((px - r, py - r, px + r, py + r), fill=HOT + (int(200 * k * glow * math.sin(q * math.pi)),))

def house(L, x, y, s, t, k, lit=0.0):
    """a house outline; lit 0..1 fills its windows and door with warm light and sends recitation rings outward"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k)
    w = s; h = s * .72; roof = s * .45
    body = [(x - w / 2, y), (x - w / 2, y - h), (x, y - h - roof), (x + w / 2, y - h), (x + w / 2, y)]
    if lit > 0:
        light(L, x, y - h * .6, int(s * 1.2), HOT, .55 * lit * k)
        for i in range(4):                             # rings of recitation spreading out
            q = ((t * .45 + i / 4) % 1)
            r = s * .5 + q * s * 1.6
            d.ellipse((x - r, y - h * .55 - r * .8, x + r, y - h * .55 + r * .8), outline=HOT + (int(140 * lit * k * (1 - q)),), width=3)
    d.polygon(body, fill=(22, 26, 8, A)); d.line(body + [body[0]], fill=HOT + (A,), width=6, joint="curve")
    fill = (int(lerp(30, 236, lit)), int(lerp(36, 255, lit)), int(lerp(10, 150, lit)), A)
    dw = w * .2; dh = h * .48
    d.rectangle((x - dw / 2, y - dh, x + dw / 2, y), fill=fill, outline=HOT + (A,), width=4)
    for sx in (-1, 1):
        wx = x + sx * w * .28; wy = y - h * .62; ws = w * .14
        d.rectangle((wx - ws, wy - ws, wx + ws, wy + ws), fill=fill, outline=HOT + (A,), width=4)
        d.line((wx, wy - ws, wx, wy + ws), fill=HOT + (A,), width=3); d.line((wx - ws, wy, wx + ws, wy), fill=HOT + (A,), width=3)

def gloom(L, x, y, t, k, push=0.0, n=60, R0=260):
    """a ring of shapeless darkness around a point; push 0..1 drives it outward until it dissolves"""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(12)
    for i in range(n):
        an = rng.uniform(0, 2 * math.pi) + .1 * math.sin(t * .7 + i); rr = R0 + rng.uniform(-40, 80) + push * rng.uniform(380, 700)
        px = x + rr * math.cos(an); py = y + rr * math.sin(an) * .8; r = rng.uniform(40, 90) * (1 + .3 * push)
        a = int(170 * k * (1 - push) ** 1.4)
        if a > 2: d.ellipse((px - r, py - r, px + r, py + r), fill=(4, 4, 6, a))
    lay = lay.filter(ImageFilter.GaussianBlur(26)); L.paste(lay, (0, 0), lay)

def cloud(L, x, y, w, t, k, col=HOT):
    """a soft glowing cloud / shade made of overlapping lobes"""
    if k <= 0: return
    lay = Image.new("RGBA", (int(w * 1.6), int(w * .9)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = lay.width / 2, lay.height * .62
    for i, (dx, dy, r) in enumerate([(-.32, .05, .22), (-.12, -.12, .28), (.12, -.08, .26), (.32, .06, .2), (0, .08, .3)]):
        rr = w * r * (1 + .03 * math.sin(t * 1.3 + i)); px = cx + dx * w; py = cy + dy * w
        d.ellipse((px - rr, py - rr * .8, px + rr, py + rr * .8), fill=col + (int(200 * k),))
    g = lay.filter(ImageFilter.GaussianBlur(w * .06)); core = lay.filter(ImageFilter.GaussianBlur(4))
    light(L, x, y, int(w * 1.1), col, .4 * k)
    put(L, g, x, y, 1, .9); put(L, core, x, y, 1, .55)

def flock(L, x, y, t, k, n=7, sp=34, col=BONE):
    """birds in ranks: small chevrons in a V, gently flapping"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); A = int(230 * k)
    for i in range(n):
        j = i - n // 2; bx = x + j * sp; by = y + abs(j) * sp * .55 + 3 * math.sin(t * 6 + i)
        f = 7 + 4 * math.sin(t * 9 + i)
        d.line((bx - 10, by - f * .5, bx, by, bx + 10, by - f * .5), fill=col + (A,), width=3)

def orbit_rings(L, x, y, t, k, n=4, r0=170, dr=95):
    """vast slow rings of light with travelling points, for the Kursi verse"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    for i in range(n):
        r = (r0 + i * dr) * (.7 + .3 * k); fl = .36
        d.ellipse((x - r, y - r * fl, x + r, y + r * fl), outline=EMBER + (int(120 * k * (1 - i / (n + 1))),), width=2)
        for j in range(3):
            an = t * (.35 - i * .06) * (1 if i % 2 else -1) + j * 2.1 + i
            px = x + r * math.cos(an); py = y + r * fl * math.sin(an); s = 5 - i * .6
            d.ellipse((px - s, py - s, px + s, py + s), fill=WHITEHOT + (int(220 * k),))
    light(L, x, y, int(r0 * 1.4), HOT, .5 * k)

def rays(L, x, y, t, k, n=18, r0=120, r1=520):
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        an = i / n * 2 * math.pi + t * .05; w = .045
        p = [(x + r0 * math.cos(an - w), y + r0 * math.sin(an - w)), (x + r1 * math.cos(an), y + r1 * math.sin(an)), (x + r0 * math.cos(an + w), y + r0 * math.sin(an + w))]
        d.polygon(p, fill=HOT + (int(40 * k * (.6 + .4 * math.sin(t * 2 + i))),))
    lay = lay.filter(ImageFilter.GaussianBlur(10)); L.paste(lay, (0, 0), lay)
