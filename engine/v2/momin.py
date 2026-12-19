
# ==================================================================== momin (reel44): phone, iman meter, paths, tasbih, rings, return path
def phone(L, cx, cy, t, k=1.0, s=1.0, on=1.0, tiles=None, a=1.0, rot=0.0):
    """a phone with a lime rim; on = screen brightness (0 = switched off); tiles = list of (alpha, dx, dy, rot) for 6 app tiles"""
    if k <= 0 or a <= 0: return
    w, h = int(300 * s), int(600 * s)
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 30
    d.rounded_rectangle((o, o, o + w, o + h), radius=int(44 * s), fill=(22, 23, 18, 255), outline=EMBER + (255,), width=max(2, int(4 * s)))
    sc = (o + 14 * s, o + 34 * s, o + w - 14 * s, o + h - 34 * s)
    base = tuple(int(c * (.25 + .75 * on)) for c in (40, 44, 30)) if on > 0 else (10, 10, 8)
    d.rounded_rectangle(sc, radius=int(30 * s), fill=base + (255,))
    d.rounded_rectangle((o + w / 2 - 40 * s, o + 14 * s, o + w / 2 + 40 * s, o + 24 * s), radius=5, fill=(60, 62, 50, 255))
    if on > 0 and tiles is None:
        for j in range(5):
            y = sc[1] + 40 * s + j * 86 * s; d.rounded_rectangle((sc[0] + 22 * s, y, sc[2] - 22 * s, y + 60 * s), radius=int(12 * s), fill=(70, 78, 40, int(200 * on)))
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True) if abs(rot) > .1 else im
    if on > .05: put(L, radial(int(320 * s), EMBER, .9, 1.3), cx, cy, 1, .22 * on * a * k)
    put(L, im, cx, cy + 80 * (1 - k), lerp(.9, 1, k), a * min(1, k * 1.4))
    if tiles is not None and on > 0:
        for i, (ta, dx, dy, tr) in enumerate(tiles):
            if ta <= 0: continue
            c, r_ = i % 2, i // 2
            x = cx + (-60 + c * 120) * s + dx; y = cy + (-150 + r_ * 130) * s + dy
            tl = Image.new("RGBA", (int(100 * s), int(100 * s)), (0, 0, 0, 0)); dt = ImageDraw.Draw(tl)
            dt.rounded_rectangle((0, 0, tl.width - 1, tl.height - 1), radius=int(22 * s), fill=(88, 96, 52, 255), outline=(150, 170, 60, 255), width=2)
            put(L, tl, x, y, 1, ta * a, rot=tr)

def meter(L, x, y, w, val, t, t0, label="IMAN", col=None, k_out=1.0):
    k = tw(t, t0, .6) * k_out
    if k <= 0: return
    col = col or EMBER; d = ImageDraw.Draw(L, "RGBA"); h = 26
    d.rounded_rectangle((x, y - h / 2, x + w, y + h / 2), radius=13, fill=(36, 38, 30, int(240 * k)), outline=(80, 84, 66, int(255 * k)), width=2)
    vw = max(0, (w - 8) * val)
    if vw > 4: d.rounded_rectangle((x + 4, y - h / 2 + 4, x + 4 + vw, y + h / 2 - 4), radius=9, fill=col + (int(255 * k),))
    lb = T(label, SL(20, "Bold"), BONE, track=3); put(L, lb, x + lb.width / 2, y - 38, 1, k)
    pc = T(f"{int(round(val * 100))}%", SL(20, "Bold"), col, track=1); put(L, pc, x + w - pc.width / 2, y - 38, 1, k)

def paths(L, t, t0, close_t, cx=540, top=820, bot=1420, a=1.0):
    """three roads converge on a red point; gates drop across them at close_t"""
    k = tw(t, t0, 1.2, "power2.out") * a
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); goal = (cx, top)
    starts = [(cx - 380, bot), (cx, bot + 40), (cx + 380, bot)]
    for i, (sx, sy) in enumerate(starts):
        q = _pin_(k * 1.2 - i * .1); n = 18
        for j in range(n):
            f0, f1 = j / n, (j + .55) / n
            if f0 > q: break
            f1 = min(f1, q)
            d.line((lerp(sx, goal[0], f0), lerp(sy, goal[1], f0), lerp(sx, goal[0], f1), lerp(sy, goal[1], f1)), fill=(150, 156, 128, int(200 * a)), width=4)
        kg = tw(t, close_t + i * .18, .45, "back.out(2)")
        if kg > 0:
            gx, gy = lerp(sx, goal[0], .45), lerp(sy, goal[1], .45)
            d.line((gx - 70 * kg, gy, gx + 70 * kg, gy), fill=EMBER + (int(255 * a),), width=10)
            shock(L, gx, gy, t, close_t + i * .18, 120, EMBER, 2, .8, 2, .4)
    kr = tw(t, t0 + .8, .6)
    if kr > 0:
        put(L, radial(90, RED, .9, 1.2), goal[0], goal[1], 1, .5 * kr * a)
        d.ellipse((goal[0] - 22, goal[1] - 22, goal[0] + 22, goal[1] + 22), fill=RED + (int(255 * kr * a),))

def tasbih(L, cx, cy, r, t, k=1.0, n=33, speed=3.0):
    """a ring of beads; a highlight steps around it like counting dhikr"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); cur = int(t * speed) % n
    for i in range(n):
        ang = -math.pi / 2 + 2 * math.pi * i / n * k
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
        hi = (i - cur) % n; lit = 1.0 if hi == 0 else (.55 if hi in (n - 1, n - 2) else 0)
        rr = 13 + 4 * lit; col = tuple(int(lerp(a_, b_, lit)) for a_, b_ in zip((70, 76, 52), EMBER))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(255 * k),))
        if lit == 1.0: put(L, radial(40, EMBER, .9, 1.2), x, y, 1, .5 * k)
    d.ellipse((cx - 16, cy + r - 6, cx + 16, cy + r + 26), fill=EMBER + (int(255 * k),))

def rings(L, cx, cy, t, k=1.0, r=110):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); off = 70 * k
    for i, sgn in enumerate((-1, 1)):
        x = cx + sgn * off; yy = cy + 6 * math.sin(t * 1.4 + i)
        d.ellipse((x - r, yy - r, x + r, yy + r), outline=EMBER + (int(255 * k),), width=16)
        d.ellipse((x - r + 5, yy - r + 5, x + r - 5, yy + r - 5), outline=(240, 255, 170, int(120 * k)), width=3)
    put(L, radial(int(r * 2), EMBER, .9, 1.3), cx, cy, 1, .18 * k)

def return_path(L, t, t0, dur=2.2, a=1.0, cy=1080):
    """a path walks forward, slips, and turns back towards the light; no traveller is drawn"""
    q = _pin_((t - t0) / dur)
    if q <= 0 or a <= 0: return
    pts = []
    for i in range(80):
        f = i / 79; x = 140 + 760 * f; y = cy + 160 * math.sin(f * math.pi * 1.0) - 60 * f
        pts.append((x, y))
    back = [(900 - 300 * f, cy - 60 - 280 * f - 80 * math.sin(f * math.pi)) for f in np.linspace(0, 1, 50)]
    full = pts + back; n = max(2, int(len(full) * q))
    d = ImageDraw.Draw(L, "RGBA")
    for j in range(0, n - 1, 2):
        col = (150, 156, 128) if j < len(pts) else EMBER
        d.line((full[j], full[j + 1]), fill=col + (int(230 * a),), width=5)
    kl = tw(t, t0 + dur * .95, .8)
    if kl > 0:
        ex, ey = back[-1]; put(L, radial(160, EMBER, .9, 1.3), ex, ey, 1, .45 * kl * a)
        d.ellipse((ex - 16, ey - 16, ex + 16, ey + 16), fill=(240, 255, 180, int(255 * kl * a)))
