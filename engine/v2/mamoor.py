# ==================================================================== mamoor.py (reel39): seven heavens as rings, the house as light only, counters, rows
# Nothing here draws a person, an angel or a building: the heavens are abstract rings, the house is light and its name.

def heavens(L, t, k, f=0.0, base_y=1100, gap=330, lit=0.0, rx=420, ry=70, a=1.0, chips=True, lab7_t=None, seed=30):
    """seven thin rings stacked upward. f: which ring the view sits on (0..6, float = camera rising);
    ring i is drawn at base_y + (f - i) * gap. lit: how many rings are lit (fractional fades the next one in)."""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    for i in range(7):
        y = base_y + (f - i) * gap
        if y < -140 or y > H + 140: continue
        on = _pin_(lit - i)
        col = tuple(int(lerp(c0, c1, on)) for c0, c1 in zip((96, 98, 88), EMBER))
        al = int(255 * k * a * lerp(.5, 1, on))
        if on > 0: light(L, 540, y, int(rx * .9), (150, 200, 30), .10 * on * k * a)
        d.ellipse((540 - rx, y - ry, 540 + rx, y + ry), outline=col + (al,), width=2 + int(on * 2))
        rng = np.random.default_rng(seed + i)
        for j in range(34):
            an = rng.uniform(0, 2 * math.pi) + t * (.10 + .03 * i) * (1 if i % 2 else -1)
            px = 540 + (rx + rng.normal(0, 5)) * math.cos(an); py = y + (ry + rng.normal(0, 3)) * math.sin(an)
            tw_ = .5 + .5 * math.sin(t * rng.uniform(1.2, 3) + j)
            r = (1.3 + 1.7 * on) * (.6 + .5 * tw_)
            d.ellipse((px - r, py - r, px + r, py + r), fill=(col if on > .3 else (160, 160, 150)) + (int(al * (.25 + .6 * tw_)),))
        if chips:
            cx, cy = 540 + rx + 50, y
            d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=(col if on > .5 else (38, 39, 34)) + (al,), outline=col + (al,), width=2)
            put(L, _chip_num(i + 1, on > .5), cx, cy, 1, k * a)
    if lab7_t is not None:
        y7 = base_y + (f - 6) * gap
        label(L, "THE SEVENTH HEAVEN", 540, y7 + ry + 46, t, lab7_t, EMBER, 18)

@functools.lru_cache(maxsize=32)
def _chip_num(n, dark):
    return T(str(n), SL(22, "Bold"), (16, 18, 6) if dark else BONE)

def beacon(L, x, y, t, k, r=170, rays=True):
    """Al-Bayt al-Ma'mur as light only: layered glow, a slow thin dust ring and soft rays. Its form is not described, so none is drawn."""
    if k <= 0: return
    pulse = 1 + .05 * math.sin(t * 2.2)
    light(L, x, y, int(r * 2.5 * pulse), (150, 200, 30), .30 * k)
    light(L, x, y, int(r * 1.25 * pulse), (226, 255, 120), .42 * k)
    light(L, x, y, int(r * .55), WHITEHOT, .75 * k)
    if rays:
        d = ImageDraw.Draw(L, "RGBA")
        for i in range(18):
            an = i / 18 * 2 * math.pi + t * .07
            r0, r1 = r * .62, r * (1.2 + .18 * math.sin(t * 1.3 + i * 1.7))
            d.line((x + r0 * math.cos(an), y + r0 * math.sin(an), x + r1 * math.cos(an), y + r1 * math.sin(an)), fill=HOT + (int(52 * k),), width=3)
    orbit(L, x, y, int(r * 1.05), t, k, n=100, ring_a=.9)

@functools.lru_cache(maxsize=256)
def _num_spr(s, size, col):
    return T(s, ID("Bold", size), col)

def counter(L, x, y, t, t0, target, size=190, dur=1.5, col=None, until=None, step=1000):
    """a big number counting up (expo ease, ticks in steps) with a pop on arrival"""
    k = tw(t, t0, .3)
    if k <= 0: return 0
    ko = 1.0 if until is None else 1 - tw(t, until, .35)
    if ko <= 0: return 0
    q = E("expo.out")(_pin_((t - t0) / dur))
    v = target if q >= .999 else int(target * q / step) * step
    sc = lerp(1.22, 1, E("back.out(1.6)")(_pin_((t - t0) / .55)))
    if q >= .999 and t - t0 - dur < .5: sc *= 1 + .05 * math.sin(_pin_((t - t0 - dur) / .5) * math.pi)
    put(L, _num_spr(f"{v:,}", size, col or EMBER), x, y, sc, k * ko)
    return k * ko

def never_row(L, text, x, y, w, t, t0, st_t, size=36):
    """a row whose status is a lime lock and the word NEVER"""
    k = tw(t, t0, .5, "power3.out")
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); xx = x + 40 * (1 - k)
    ks = tw(t, st_t, .45, "back.out(2)")
    d.rounded_rectangle((xx, y - 40, xx + w, y + 40), radius=18, fill=(38, 39, 34, int(230 * k)), outline=((EMBER if ks > .5 else (70, 72, 64)) + (a,)), width=2 + int(ks))
    d.ellipse((xx + 18, y - 18, xx + 54, y + 18), outline=ASH + (a,), width=3)
    tx = T(text, SL(size, "SemiBold"), BONE); put(L, tx, xx + 76 + tx.width / 2, y, 1, k)
    if ks > 0:
        put(L, icon("lock", 40, EMBER, 2.6), xx + w - 150, y, lerp(1.6, 1, ks), ks)
        nv = T("NEVER", SL(28, "Bold"), EMBER, track=3); put(L, nv, xx + w - 70, y, lerp(1.4, 1, ks), ks)
        if t - st_t < .8: shock(L, xx + w - 110, y, t, st_t, 140, EMBER, 1, .7, 3)

def unknown_row(L, text, x, y, w, t, t0, st_t, tag="NOT DESCRIBED", size=34):
    """a dim row with a question mark; its tag slides in at st_t"""
    k = tw(t, t0, .5, "power3.out")
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k); xx = x + 40 * (1 - k)
    d.rounded_rectangle((xx, y - 40, xx + w, y + 40), radius=18, fill=(29, 30, 26, int(225 * k)), outline=(58, 60, 54, a), width=2)
    d.ellipse((xx + 18, y - 18, xx + 54, y + 18), outline=ASH + (a,), width=3)
    put(L, _chip_q(), xx + 36, y, 1, k)
    tx = T(text, SL(size, "SemiBold"), (176, 174, 166)); put(L, tx, xx + 76 + tx.width / 2, y, 1, k)
    ks = tw(t, st_t, .45, "power3.out")
    if ks > 0:
        tg = T(tag, SL(17, "Bold"), ASH, track=3)
        d.rounded_rectangle((xx + w - tg.width - 50, y - 20, xx + w - 18, y + 20), radius=10, outline=(90, 92, 84, int(255 * ks)), width=2)
        put(L, tg, xx + w - 34 - tg.width / 2 + 20 * (1 - ks), y, 1, ks)

@functools.lru_cache(maxsize=2)
def _chip_q(): return T("?", SL(24, "Bold"), ASH)

def name_card(L, x, y, w, t, t0, name, tag, k_out=1.0, h=150):
    """a dark card with a person's name only (no figure is ever drawn)"""
    k = ui_card(L, x, y, w, h, t, t0, None, tag, k_out=k_out)
    if k <= 0: return 0
    yy = y + 40 * (1 - tw(t, t0, .6, "back.out(1.3)"))
    put(L, _name_spr(name), x, yy + 12, 1, k)
    return k

@functools.lru_cache(maxsize=16)
def _name_spr(name): return T(name, SL(46, "Bold"), BONE, track=2)

def search_bar(L, x, y, w, t, t0, text, dur=1.6, k_out=1.0):
    """a UI search bar; the query types itself with a blinking caret"""
    k = tw(t, t0, .55, "back.out(1.3)") * k_out
    if k <= 0: return
    h = 104; yy = y + 30 * (1 - min(1, k))
    im = Image.new("RGBA", (int(w) + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 26, w + 20, h + 26), radius=52, fill=(0, 0, 0, 110)); im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=52, fill=(32, 33, 29, 250), outline=(80, 82, 74, 255), width=3)
    im.alpha_composite(icon("search", 44, EMBER, 2.6), (52, 20 + (h - 44) // 2))
    n = int(len(text) * _pin_((t - t0 - .3) / dur))
    tx = T(text[:n] if n else " ", SL(36, "Medium"), BONE)
    im.alpha_composite(tx, (122, 20 + (h - tx.height) // 2))
    if (t * 2) % 1 < .55 or n < len(text):
        cx = 122 + (tx.width if n else 0) + 6
        d.line((cx, 20 + h / 2 - 22, cx, 20 + h / 2 + 22), fill=EMBER + (255,), width=3)
    put(L, im, x, yy, lerp(.94, 1, min(1, k)), min(1, k))

def day_card(L, x, y, t, t0, day, val="70,000", k_out=1.0):
    """dark card on the lime punch frame: DAY n and the number"""
    k = tw(t, t0, .55, "back.out(1.5)") * k_out
    if k <= 0: return
    im = _day_spr(day, val)
    put(L, im, x, y + 60 * (1 - k), lerp(.9, 1, k), k, rot=-2 + 4 * ((day * 37) % 3) / 2)

@functools.lru_cache(maxsize=8)
def _day_spr(day, val):
    w, h = 290, 190; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=INKD + (255,))
    a = T(f"DAY {day}", SL(22, "Bold"), (150, 180, 40), track=4); im.alpha_composite(a, ((w - a.width) // 2, 28))
    b = T(val, ID("Bold", 64), LIME); im.alpha_composite(b, ((w - b.width) // 2, 70))
    c = T("ANGELS", SL(18, "Bold"), (150, 180, 40), track=4); im.alpha_composite(c, ((w - c.width) // 2, 148))
    return im
