# ==================================================================== masjid.py (reel40): mosque line art, Isra map, qibla compass, chat, hub, timeline
# Places only. No person is ever drawn, and nothing moves along the Isra route.

@functools.lru_cache(maxsize=24)
def aqsa_spr(s=420, col=EMBER):
    """Al-Masjid al-Aqsa as line art: the seven-arch front of the Qibli mosque, its dome behind (not the golden Dome of the Rock)"""
    W_, H_ = int(s * 1.16), int(s * .86)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, int(s * .012)); lw2 = max(2, lw - 1); c = col + (255,)
    x0, x1 = (W_ - s) / 2, (W_ + s) / 2; base_y = H_ * .94; top_y = H_ * .5
    cx = W_ / 2; dr = s * .16; drum_top = top_y - s * .06
    d.rectangle((cx - dr * 1.08, drum_top, cx + dr * 1.08, top_y), fill=(24, 25, 21, 255), outline=c, width=lw)
    d.chord((cx - dr, drum_top - dr * 1.05, cx + dr, drum_top + dr * 1.05), 180, 360, fill=(24, 25, 21, 255), outline=c, width=lw)
    for k_ in (.35, .7):   # dome ribs
        d.arc((cx - dr * k_, drum_top - dr * 1.05, cx + dr * k_, drum_top + dr * 1.05), 180, 360, fill=col + (110,), width=lw2)
    fy = drum_top - dr * 1.05; d.line((cx, fy, cx, fy - s * .05), fill=c, width=lw2)
    d.ellipse((cx - s * .012, fy - s * .065, cx + s * .012, fy - s * .04), outline=c, width=lw2)
    d.rectangle((x0, top_y, x1, base_y), fill=(24, 25, 21, 255), outline=c, width=lw)
    d.line((x0, top_y + s * .045, x1, top_y + s * .045), fill=col + (150,), width=lw2)
    n = 7; aw = s / n
    for i in range(n):
        big = i == 3; ax0 = x0 + i * aw + aw * (.12 if big else .18); ax1 = x0 + (i + 1) * aw - aw * (.12 if big else .18)
        ay_top = top_y + s * (.085 if big else .11); r = (ax1 - ax0) / 2
        d.line((ax0, ay_top + r, ax0, base_y), fill=c, width=lw2); d.line((ax1, ay_top + r, ax1, base_y), fill=c, width=lw2)
        d.arc((ax0, ay_top, ax1, ay_top + 2 * r), 180, 360, fill=c, width=lw2)
    d.line((x0 - s * .1, base_y, x1 + s * .1, base_y), fill=c, width=lw)
    return im

@functools.lru_cache(maxsize=24)
def kaaba_spr(s=200, col=EMBER):
    """the Ka'bah as a simple cube with its band and door, in line art"""
    W_, H_ = int(s * 1.25), int(s * 1.15)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, int(s * .02)); c = col + (255,)
    fx0, fy0 = W_ * .12, H_ * .32; fw, fh = s * .6, s * .62; dp = s * .32; dy = dp * .42
    top = [(fx0, fy0), (fx0 + dp, fy0 - dy), (fx0 + fw + dp, fy0 - dy), (fx0 + fw, fy0)]
    side = [(fx0 + fw, fy0), (fx0 + fw + dp, fy0 - dy), (fx0 + fw + dp, fy0 + fh - dy), (fx0 + fw, fy0 + fh)]
    front = [(fx0, fy0), (fx0 + fw, fy0), (fx0 + fw, fy0 + fh), (fx0, fy0 + fh)]
    d.polygon(top, fill=(40, 42, 36, 255), outline=c); d.polygon(side, fill=(20, 21, 18, 255), outline=c); d.polygon(front, fill=(28, 29, 25, 255), outline=c)
    for poly in (top, side, front): d.line(poly + [poly[0]], fill=c, width=lw)
    by = fy0 + fh * .22
    d.line((fx0, by, fx0 + fw, by), fill=c, width=lw * 2); d.line((fx0 + fw, by, fx0 + fw + dp, by - dy), fill=c, width=lw * 2)
    d.rectangle((fx0 + fw * .62, fy0 + fh * .42, fx0 + fw * .84, fy0 + fh * .8), outline=c, width=max(1, lw - 1))
    return im

@functools.lru_cache(maxsize=24)
def nabawi_spr(s=200, col=EMBER):
    """Al-Masjid an-Nabawi as line art: a dome on a drum with one minaret"""
    W_, H_ = int(s * 1.2), int(s * 1.1)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, int(s * .02)); c = col + (255,); base_y = H_ * .95
    bx0, bx1 = W_ * .1, W_ * .72; by0 = H_ * .62
    d.rectangle((bx0, by0, bx1, base_y), fill=(24, 25, 21, 255), outline=c, width=lw)
    for i in range(4):
        ax0 = bx0 + (bx1 - bx0) * (i + .22) / 4; ax1 = bx0 + (bx1 - bx0) * (i + .78) / 4; r = (ax1 - ax0) / 2
        d.line((ax0, by0 + s * .12 + r, ax0, base_y), fill=c, width=max(1, lw - 1)); d.line((ax1, by0 + s * .12 + r, ax1, base_y), fill=c, width=max(1, lw - 1))
        d.arc((ax0, by0 + s * .12, ax1, by0 + s * .12 + 2 * r), 180, 360, fill=c, width=max(1, lw - 1))
    cx = (bx0 + bx1) / 2; dr = s * .17; dtop = by0 - s * .06
    d.rectangle((cx - dr * 1.05, dtop, cx + dr * 1.05, by0), fill=(24, 25, 21, 255), outline=c, width=lw)
    d.chord((cx - dr, dtop - dr * 1.2, cx + dr, dtop + dr * 1.2), 180, 360, fill=(24, 25, 21, 255), outline=c, width=lw)
    d.line((cx, dtop - dr * 1.2, cx, dtop - dr * 1.2 - s * .06), fill=c, width=max(1, lw - 1))
    mx = W_ * .86; mw = s * .07
    d.rectangle((mx - mw, H_ * .2, mx + mw, base_y), fill=(24, 25, 21, 255), outline=c, width=lw)
    d.rectangle((mx - mw * 1.6, H_ * .36, mx + mw * 1.6, H_ * .4), outline=c, width=max(1, lw - 1))
    d.polygon([(mx - mw, H_ * .2), (mx + mw, H_ * .2), (mx, H_ * .08)], fill=(24, 25, 21, 255), outline=c)
    d.line((mx - mw, H_ * .2, mx, H_ * .08, mx + mw, H_ * .2), fill=c, width=max(1, lw - 1))
    d.line((W_ * .04, base_y, W_ * .96, base_y), fill=c, width=lw)
    return im

@functools.lru_cache(maxsize=24)
def _bloom(spr_key, spr):
    b = spr.filter(ImageFilter.GaussianBlur(10)); a = b.getchannel("A").point(lambda v: min(255, int(v * 1.6)))
    b.putalpha(a); return b

def draw_on(L, spr, x, y, t, t0, dur=1.3, scale=1.0, alpha=1.0, bloom=True, key=None):
    """the line art reveals itself from the ground up with a bright scan edge"""
    q = E("power2.inOut")(_pin_((t - t0) / dur))
    if q <= 0 or alpha <= 0: return
    h = spr.height; s = spr.copy()
    if q < 1:
        yy = np.arange(h, dtype="float32")[:, None]; edge = h * (1 - q * 1.08)
        m = np.clip((yy - edge) / 26 + .5, 0, 1)
        a = (np.asarray(spr.getchannel("A")).astype("float32") * m).astype("uint8")
        s.putalpha(Image.fromarray(np.broadcast_to(a, (h, spr.width)).copy()))
    if bloom: put(L, _bloom(key or id(spr), spr) if q >= 1 else s.filter(ImageFilter.GaussianBlur(10)), x, y, scale, .55 * alpha * q)
    put(L, s, x, y, scale, alpha)
    if 0 < q < 1:
        ey = y - h * scale / 2 + h * scale * (1 - q * 1.08)
        light(L, x, ey, int(spr.width * .45 * scale), (226, 255, 120), .35 * alpha)

# ------------------------------------------------------------------ Isra map (real relative positions: Jerusalem is NNW of Makkah)
def map_pin(L, x, y, t, t0, title, sub, spr=None, side=1, sc=1.0):
    k = tw(t, t0, .6, "back.out(1.6)")
    if k <= 0: return 0
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * min(1, k))
    if spr is not None: put(L, spr, x, y - 18 - spr.height * sc / 2, sc * lerp(.6, 1, min(1, k)), min(1, k))
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=EMBER + (a,)); d.ellipse((x - 22, y - 22, x + 22, y + 22), outline=EMBER + (int(a * .6),), width=2)
    if t - t0 < 1.2: pulse(L, x, y, t, t0, 120, EMBER, 1.0, 1.0, 3, 2)
    tt = T(title, SL(30, "Bold"), BONE, track=3); st = T(sub, SL(19, "SemiBold"), EMBER, track=3)
    lx = x + side * 44; ox = 0 if side > 0 else -max(tt.width, st.width)
    put(L, tt, lx + ox + tt.width / 2 + side * 20 * (1 - min(1, k)), y - 16, 1, min(1, k)); put(L, st, lx + ox + st.width / 2, y + 20, 1, min(1, k))
    return k

def _bez(p0, p1, p2, u): return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])

def route(L, p0, p2, t, k, draw_k, bulge=150, col=None):
    """dashed curved route drawing itself (no moving dot)"""
    if k <= 0 or draw_k <= 0: return
    col = col or EMBER; d = ImageDraw.Draw(L, "RGBA")
    mx, my = (p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2; dx, dy = p2[0] - p0[0], p2[1] - p0[1]; ln = math.hypot(dx, dy)
    p1 = (mx - dy / ln * bulge, my + dx / ln * bulge)
    n = 90; m = int(n * draw_k)
    for i in range(m):
        if i % 3 == 2: continue
        a_ = _bez(p0, p1, p2, i / n); b_ = _bez(p0, p1, p2, (i + 1) / n)
        d.line((a_[0], a_[1], b_[0], b_[1]), fill=col + (int(235 * k),), width=5)
    light(L, *_bez(p0, p1, p2, draw_k), 70, HOT, .28 * k * (1 if draw_k < 1 else 0))

def map_grid(L, t, k, step=90):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA")
    for x in range(60, W, step):
        for y in range(420, 1520, 18): d.point((x, y), fill=(120, 122, 110, int(70 * k)))
    for y in range(420, 1520, step):
        for x in range(60, W - 40, 18): d.point((x, y), fill=(120, 122, 110, int(70 * k)))

def north_arrow(L, x, y, t, k):
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k)
    d.polygon([(x, y - 46), (x + 16, y + 10), (x, y), (x - 16, y + 10)], fill=EMBER + (a,))
    put(L, T("N", SL(26, "Bold"), BONE), x, y - 76, 1, k)

# ------------------------------------------------------------------ qibla compass (bearings measured from Madinah)
B_QUDS, B_MAKKAH = 332.0, 176.0
def _polar(cx, cy, r, b): return cx + r * math.sin(math.radians(b)), cy - r * math.cos(math.radians(b))

def qibla_compass(L, cx, cy, r, t, k, ang, quds_k=1.0, makkah_k=0.0, madinah_lab=True):
    """dial with ticks and N E S W, a lime needle at bearing ang, and markers for Bait al-Maqdis and the Ka'bah"""
    if k <= 0: return
    d = ImageDraw.Draw(L, "RGBA"); a = int(255 * k)
    light(L, cx, cy, int(r * 1.3), (150, 200, 30), .12 * k)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(26, 27, 23, int(220 * k)), outline=(90, 92, 84, a), width=3)
    d.ellipse((cx - r * .82, cy - r * .82, cx + r * .82, cy + r * .82), outline=(60, 62, 56, a), width=2)
    for b in range(0, 360, 10):
        p1 = _polar(cx, cy, r * (.88 if b % 30 else .8), b); p2 = _polar(cx, cy, r * .95, b)
        d.line((p1[0], p1[1], p2[0], p2[1]), fill=((150, 150, 140) if b % 30 else BONE) + (int(a * (.6 if b % 30 else .9)),), width=2 if b % 30 else 3)
    for lab, b in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
        px, py = _polar(cx, cy, r * .68, b); put(L, _chip_letter(lab), px, py, 1, k)
    for nm, b, kk, spr in (("BAIT AL-MAQDIS", B_QUDS, quds_k, aqsa_spr(110)), ("AL-KA'BAH", B_MAKKAH, makkah_k, kaaba_spr(70))):
        if kk <= 0: continue
        px, py = _polar(cx, cy, r * 1.0, b)
        d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=EMBER + (int(a * kk),))
        ox, oy = _polar(0, 0, 1, b)
        ix, iy = px + ox * 95, py + oy * 80
        put(L, spr, ix, iy - 18, lerp(.7, 1, kk), kk * k)
        put(L, _chip_name(nm), ix, iy + spr.height / 2 - 4, 1, kk * k)
    # needle
    tip = _polar(cx, cy, r * .74, ang); tail = _polar(cx, cy, r * .3, ang + 180)
    lft = _polar(cx, cy, r * .07, ang - 90); rgt = _polar(cx, cy, r * .07, ang + 90)
    d.polygon([tip, lft, tail, rgt], fill=(60, 62, 56, a)); d.polygon([tip, lft, (cx, cy), rgt], fill=EMBER + (a,))
    d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=(20, 21, 18, a), outline=EMBER + (a,), width=3)
    if madinah_lab: label(L, "FROM MADINAH", cx, cy + r + 44, t, -1, ASH, 18)

@functools.lru_cache(maxsize=8)
def _chip_letter(s): return T(s, SL(30, "Bold"), EMBER if s == "N" else (190, 188, 180))
@functools.lru_cache(maxsize=8)
def _chip_name(s): return T(s, SL(18, "Bold"), BONE, track=3)

# ------------------------------------------------------------------ chat (Abu Dharr's questions, the Prophet's answers): names only
def _wrap(text, f, w):
    lines, cur = [], ""
    for wd in text.split():
        tr = (cur + " " + wd).strip()
        if f.getlength(tr) > w and cur: lines.append(cur); cur = wd
        else: cur = tr
    if cur: lines.append(cur)
    return lines

@functools.lru_cache(maxsize=32)
def bubble_spr(text, side, tag, w=700, icon_name=None):
    f = SL(34, "SemiBold"); lines = _wrap(text, f, w - 70 - (70 if icon_name else 0))
    lh = 46; bh = 34 + lh * len(lines); bw = int(max(f.getlength(l) for l in lines) + 70 + (70 if icon_name else 0))
    q = side == "q"; fill = (38, 39, 34, 250) if q else EMBER + (255,); ink = BONE if q else (16, 18, 6)
    tg = T(tag, SL(17, "Bold"), (150, 150, 140) if q else EMBER, track=3)
    if not q and tag.endswith("PROPHET"):
        pb = T("ﷺ", FA(30), EMBER, ar=True); tg2 = Image.new("RGBA", (tg.width + pb.width + 10, max(tg.height, pb.height)), (0, 0, 0, 0))
        tg2.alpha_composite(tg, (0, (tg2.height - tg.height) // 2)); tg2.alpha_composite(pb, (tg.width + 10, (tg2.height - pb.height) // 2 - 3)); tg = tg2
    H_ = bh + tg.height + 34; im = Image.new("RGBA", (bw + 30, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    by = tg.height + 12
    d.rounded_rectangle((0, by, bw, by + bh), radius=28, fill=fill, outline=((70, 72, 64, 255) if q else None), width=2 if q else 0)
    tx = (14, by + bh - 4) if q else (bw - 14, by + bh - 4)
    d.polygon([(tx[0] - 10, tx[1] - 18), (tx[0] + 10, tx[1] - 18), (tx[0] + (- 12 if q else 12), tx[1] + 16)], fill=fill)
    im.alpha_composite(tg, (10 if q else bw - tg.width - 10, 0))
    x0 = 35
    if icon_name:
        ic = icon_name(52) if callable(icon_name) else None
    for i, ln in enumerate(lines):
        t_ = T(ln, f, ink); im.alpha_composite(t_, (x0, by + 17 + i * lh + (lh - t_.height) // 2))
    return im

def chat(L, msgs, t, y_bottom=1450, gap=22, x_left=80, x_right=1000, y_top=470):
    """msgs: [(t0, side, tag, text)]; new messages push older ones up smoothly"""
    sprs = [bubble_spr(tx, sd, tg) for (t0, sd, tg, tx) in msgs]
    ks = [tw(t, m[0], .55, "power3.out") for m in msgs]
    for i, (m, spr) in enumerate(zip(msgs, sprs)):
        k = ks[i]
        if k <= 0: continue
        yb = y_bottom - sum((sprs[j].height + gap) * ks[j] for j in range(i + 1, len(msgs)))
        yc = yb - spr.height / 2 + 30 * (1 - k)
        fade = _pin_((yc - y_top) / 140)
        if fade <= 0: continue
        x = (x_left + spr.width / 2 - 30 * (1 - k)) if m[1] == "q" else (x_right - spr.width / 2 + 30 * (1 - k))
        put(L, spr, x, yc, lerp(.94, 1, k), k * fade)

# ------------------------------------------------------------------ hub and timeline
def hub_links(L, cx, cy, nodes, t):
    """nodes: [(x, y, t0)]; dashed lines draw from the centre to each node"""
    d = ImageDraw.Draw(L, "RGBA")
    for (x, y, t0) in nodes:
        k = tw(t, t0 - .2, .6, "power2.out")
        if k <= 0: continue
        ex, ey = lerp(cx, x, k), lerp(cy, y, k); ln = math.hypot(ex - cx, ey - cy); n = int(ln / 16)
        for i in range(n):
            if i % 2: continue
            a_ = (lerp(cx, ex, i / max(1, n)), lerp(cy, ey, i / max(1, n))); b_ = (lerp(cx, ex, (i + 1) / max(1, n)), lerp(cy, ey, (i + 1) / max(1, n)))
            d.line((a_[0], a_[1], b_[0], b_[1]), fill=EMBER + (220,), width=4)

def centered_pill(L, text, cx, y, t, t0, col=None, dark_text=None, k_out=1.0, h=78):
    pw = T(text, SL(32, "Bold"), (0, 0, 0), track=1).width + 64
    lime_pill(L, "", text, cx - pw / 2, y, pw, t, t0, col=col, dark_text=dark_text, h=h, k_out=k_out)

def timeline2(L, x1, x2, y, t, t0, t1, a_title, a_sub, b_title, b_sub, a_spr=None, b_spr=None, mid=None, dark=False, mid_t=None):
    """two nodes joined by a line that draws from left to right; optional middle tag"""
    d = ImageDraw.Draw(L, "RGBA"); ink = (16, 18, 6) if dark else BONE; acc = INKD if dark else EMBER
    ka = tw(t, t0, .6, "back.out(1.5)"); kl = tw(t, t1 - .6, .7, "power2.inOut"); kb = tw(t, t1, .6, "back.out(1.5)")
    if kl > 0:
        ex = lerp(x1, x2, kl); d.line((x1, y, ex, y), fill=acc + (230,), width=5)
        if kl >= 1: d.line((x2 - 26, y - 14, x2 - 8, y, x2 - 26, y + 14), fill=acc + (230,), width=5)
    for k_, x, title, sub, spr in ((ka, x1, a_title, a_sub, a_spr), (kb, x2, b_title, b_sub, b_spr)):
        if k_ <= 0: continue
        r = 20; d.ellipse((x - r, y - r, x + r, y + r), fill=acc + (int(255 * min(1, k_)),))
        if spr is not None: put(L, spr, x, y - 40 - spr.height / 2, lerp(.6, 1, min(1, k_)), min(1, k_))
        put(L, T(title, SL(26, "Bold"), ink, track=2), x, y + 52, 1, min(1, k_))
        if sub: put(L, T(sub, SL(18, "SemiBold"), (60, 80, 0) if dark else EMBER, track=3), x, y + 88, 1, min(1, k_))
    if mid and mid_t is not None:
        km = tw(t, mid_t, .5, "back.out(1.8)")
        if km > 0: put(L, sticker(mid, 40, INKD if dark else (16, 18, 6), LIME if dark else EMBER), (x1 + x2) / 2, y - 6, lerp(1.4, 1, km), km, rot=-3)

def src_row(L, text, src, x, y, w, t, t0, st_t, size=32):
    check_row(L, text, x, y, w, t, t0, st_t, size=size)
    k = tw(t, st_t, .45, "power3.out")
    if k > 0:
        tg = T(src, SL(16, "Bold"), (220, 200, 120), track=3); put(L, tg, x + w - 30 - tg.width / 2, y, 1, k)
