# ==================================================================== Hajr-e-Aswad reel: the Ka'bah in three-quarter view, tawaf rings, the Black Stone in its silver frame
def _cube(x, y, s):
    """corner points of the Ka'bah: base front corner at (x, y)"""
    h = s * 1.0; lw, lh = s * .78, s * .2; rw, rh = s * .62, s * .24
    B = (x, y); BL = (x - lw, y - lh); BR = (x + rw, y - rh)
    T = (x, y - h); TL = (BL[0], BL[1] - h); TR = (BR[0], BR[1] - h); TB = (BL[0] + rw, BL[1] - rh - h)
    return B, BL, BR, T, TL, TR, TB

def stone_spr(r, white=0.0, glow=0.0):
    """the Black Stone: rounded fragments set in an oval silver frame; white 0..1 lightens it"""
    S = 2; w = int(r * 2.8); lay = Image.new("RGBA", (w * S, w * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = w / 2 * S; R = r * S
    d.ellipse((c - R * 1.18, c - R * 1.32, c + R * 1.18, c + R * 1.32), fill=(196, 200, 190, 255))
    d.ellipse((c - R * .98, c - R * 1.1, c + R * .98, c + R * 1.1), fill=(40, 40, 36, 255))
    col = tuple(int(lerp(a, b, white)) for a, b in zip((22, 20, 18), (250, 250, 238)))
    rng = np.random.default_rng(3)
    for i in range(13):                                  # fragments
        an = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0, R * .55); fx = c + rr * math.cos(an); fy = c + rr * math.sin(an) * 1.1
        fr = R * rng.uniform(.22, .38)
        d.ellipse((fx - fr, fy - fr * .9, fx + fr, fy + fr * .9), fill=col + (255,), outline=tuple(int(v * .7) for v in col) + (255,), width=2 * S)
        d.ellipse((fx - fr * .5, fy - fr * .6, fx - fr * .1, fy - fr * .25), fill=(255, 255, 255, int(40 + 140 * white)))
    d.ellipse((c - R * 1.18, c - R * 1.32, c + R * 1.18, c + R * 1.32), outline=(236, 238, 230, 255), width=4 * S)
    return lay.resize((w, w), Image.LANCZOS)

def stone(L, x, y, r, t, k, white=0.0, glow=0.0):
    if k <= 0: return
    if glow > 0: light(L, x, y, int(r * 3.5), WHITEHOT if white > .5 else HOT, .5 * glow * k)
    put(L, stone_spr(int(r), round(white, 2)), x, y, 1, k)

def kaaba(L, x, y, s, t, k, white=0.0, sglow=0.0):
    if k <= 0: return
    B, BL, BR, T, TL, TR, TB = _cube(x, y, s)
    d = ImageDraw.Draw(L, "RGBA"); A = int(255 * k)
    light(L, x, y - s * .5, int(s * 1.4), HOT, .22 * k)
    d.polygon([BL, B, T, TL], fill=(14, 14, 12, A)); d.polygon([B, BR, TR, T], fill=(22, 22, 18, A)); d.polygon([TL, T, TR, TB], fill=(30, 30, 24, A))
    for P, Q in ((TL, T), (T, TR)):                        # the gold-lime band near the top, with a line of script
        f0, f1 = .2, .28
        a0 = (P[0], P[1] + s * f0); b0 = (Q[0], Q[1] + s * f0); a1 = (P[0], P[1] + s * f1); b1 = (Q[0], Q[1] + s * f1)
        d.polygon([a0, b0, b1, a1], fill=EMBER + (int(220 * k),))
        for j in range(10):
            u = (j + .3) / 10; v = u + .06
            d.line((lerp(a0[0], b0[0], u), lerp(a0[1], b0[1], u) + s * .04, lerp(a0[0], b0[0], v), lerp(a0[1], b0[1], v) + s * .04), fill=(40, 46, 10, A), width=2)
    for E_ in ((BL, B), (B, BR), (B, T), (BL, TL), (BR, TR), (TL, T), (T, TR), (TL, TB), (TR, TB)):
        d.line(E_, fill=HOT + (int(200 * k),), width=2)
    dx0 = lerp(BL[0], B[0], .58); dx1 = lerp(BL[0], B[0], .8)       # the door on the front face, raised
    dy = lambda u: lerp(BL[1], B[1], u)
    d.polygon([(dx0, dy(.58) - s * .3), (dx1, dy(.8) - s * .3), (dx1, dy(.8) - s * .72), (dx0, dy(.58) - s * .72)], fill=(150, 170, 40, int(200 * k)), outline=HOT + (A,))
    stone(L, B[0] - 6, B[1] - s * .16, s * .045, t, k, white, sglow)

def tawaf(L, x, y, t, k, front, n=90, rx=560, ry=150, speed=.18, lit=0.0):
    """people as dots circling the Ka'bah anticlockwise (seen from the front); draw the back half, then the Ka'bah, then the front half"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(14)
    for i in range(n):
        lane = rng.uniform(.62, 1.0); an = rng.uniform(0, 2 * math.pi) - t * speed / lane
        sy = math.sin(an)
        if (sy > 0) != front: continue
        px = x + rx * lane * math.cos(an); py = y + ry * lane * sy
        r = 4.2 + 2.2 * (sy + 1) / 2
        col = (int(lerp(200, 236, lit)), int(lerp(210, 255, lit)), int(lerp(190, 140, lit)))
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(220 * k * (.55 + .45 * (sy + 1) / 2)),))

def descend(L, x, y, t, t0, dur=1.4):
    """a streak of light falling from above onto a point"""
    if t < t0 or t > t0 + dur + .8: return
    q = _pin_((t - t0) / dur); yy = lerp(-100, y, E("power2.in")(q))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fade = 1 - _pin_((t - t0 - dur) / .8)
    d.line((x, yy - 420, x, yy), fill=WHITEHOT + (int(200 * fade),), width=10)
    lay = lay.filter(ImageFilter.GaussianBlur(8)); L.paste(lay, (0, 0), lay)
    light(L, x, yy, 160, WHITEHOT, .7 * fade)

def sins(L, x, y, t, t0, dur=2.4, n=70):
    """dark motes drawn in from all around onto the stone"""
    if t < t0 or t > t0 + dur + .5: return
    d = ImageDraw.Draw(L, "RGBA"); rng = np.random.default_rng(17)
    for i in range(n):
        st = rng.uniform(0, dur * .6); q = _pin_((t - t0 - st) / (dur * .5))
        if q <= 0 or q >= 1: continue
        an = rng.uniform(0, 2 * math.pi); R0 = rng.uniform(300, 600)
        px = x + R0 * (1 - E("power2.in")(q)) * math.cos(an); py = y + R0 * (1 - E("power2.in")(q)) * math.sin(an)
        r = 4 + 4 * (1 - q); d.ellipse((px - r, py - r, px + r, py + r), fill=(6, 6, 6, int(230 * math.sin(q * math.pi))))
        d.ellipse((px - r - 2, py - r - 2, px + r + 2, py + r + 2), outline=BLOOD + (int(110 * math.sin(q * math.pi)),), width=1)
