# ==================================================================== scene kit (reference style)
HDR = {1: ("A HIDDEN HABIT", ""), 2: ("A SMALL REQUEST", ""), 3: ("TODAY'S TOPIC", ""), 4: ("CLOSE THE PATHS", ""), 5: ("AN-NUR 24:30", "QURAN"),
       6: ("THE MEANING", "AN-NUR 24:30"), 7: ("IT STARTS WITH THE EYES", "AN-NUR 24:30-31"), 8: ("JUST A VIDEO?", ""), 9: ("THE HADITH", "SAHIH MUSLIM 2657"),
       10: ("SAHIH MUSLIM 2657", "HADITH"), 11: ("THE MEANING", "SAHIH MUSLIM 2657"), 12: ("THE LESSON", ""), 13: ("WHAT NOW?", ""), 14: ("STEP ONE", ""),
       15: ("STEP TWO", ""), 16: ("STEP THREE", ""), 17: ("NIKAH", ""), 18: ("SAHIH AL-BUKHARI 5066", "HADITH"), 19: ("IF YOU SLIP", ""),
       20: ("AZ-ZUMAR 39:53", "QURAN"), 21: ("THE MEANING", "AZ-ZUMAR 39:53"), 22: ("TAWBAH", ""), 23: ("REMEMBER", ""), 24: ("DUA", ""), 25: ("SHARE THE MESSAGE", "")}
LAST = 25
def fin(L, n, t, inv=False):
    INV[0] = inv
    title, src = HDR[n]; chrome(L, n, title, src, t, ON(f"s{n}a") - .7); captions(L, t); return L
def scrim(L): L.paste(HALF, (0, 0), HALF); return L
def WARP(a, b, q):
    q = E("power2.inOut")(_pin_(q))
    A = zoom(a.convert("RGB"), 1 + .35 * q); B = zoom(b.convert("RGB"), 1.25 - .25 * q)
    return Image.blend(A, B, q)
def RISE(a, b, q):
    q = E("power3.inOut")(_pin_(q)); A = a.convert("RGB"); B = b.convert("RGB")
    out = Image.new("RGB", (W, H), CHAR); dy = int(H * .55 * q)
    out.paste(A, (0, dy)); Bz = zoom(B, 1.12 - .12 * q)
    return Image.blend(out, Bz, q)
def DROP(a, b, q):
    """the camera sinks: the old frame rises away, the new one settles from below"""
    q = E("power3.inOut")(_pin_(q)); A = a.convert("RGB"); B = b.convert("RGB")
    out = Image.new("RGB", (W, H), CHAR); out.paste(A, (0, -int(H * .5 * q)))
    return Image.blend(out, zoom(B, 1.1 - .1 * q), q)
def FLASH(a, b, q):
    q = _pin_(q); base = a if q < .5 else b; k = 1 - abs(q * 2 - 1)
    return Image.blend(base.convert("RGB"), Image.new("RGB", (W, H), (206, 244, 30)), E("power2.inOut")(k) * .9)
def XF2(a, b, q): return Image.blend(a.convert("RGB"), b.convert("RGB"), E("power2.inOut")(_pin_(q)))
GLOWS = {i: [(540, 950), (300, 1100), (780, 1000)][i % 3] for i in range(1, 26)}
def bg(t, n, a=.55):
    gx, gy = GLOWS[n]; return char_bg(t, gx + 80 * math.sin(t * .13), gy + 60 * math.cos(t * .1), a)
def G(L, text, y, t, t0, col=None, size=32, until=None): gloss(L, text, W / 2, y, t, t0, col or (220, 214, 170), size, until=until)
def LBL(L, text, y, t, t0, until=None, col=None): label(L, text, W / 2, y, t, t0, col or (220, 200, 120), 16, until=until)
def ring_lines(L, lines, t, cy=1040, size=54, until=None, col=WHITEHOT, gapf=1.38):
    n = len(lines); gap = size * gapf
    for i, (txt, t0) in enumerate(lines):
        forge(L, txt, "ar", size, W / 2, cy - (n - 1) * gap / 2 + i * gap, t, t0, col, gr=14, until=until)
def icon_card(L, x, y, w, h, t, t0, ic, title, sub, col=None, k_out=1.0, sub_t=None, tsize=34, ssize=26):
    col = col or EMBER
    k = ui_card(L, x, y, w, h, t, t0, k_out=k_out)
    if k <= 0: return
    yy = y + 40 * (1 - tw(t, t0, .6, "back.out(1.3)"))
    d = ImageDraw.Draw(L, "RGBA"); tx = x - w / 2 + 36
    d.rounded_rectangle((tx, yy - 54, tx + 108, yy + 54), radius=20, fill=(44, 46, 40, int(255 * k)))
    put(L, icon(ic, 64, col, 2.2), tx + 54, yy, 1, k)
    ti = T(title, SL(tsize, "Bold"), BONE, track=1); put(L, ti, tx + 136 + ti.width / 2, yy - (24 if sub else 0), 1, k)
    if sub:
        ks = tw(t, sub_t if sub_t is not None else t0 + .3, .5, "power3.out") * k_out
        if ks > 0: su = T(sub, SL(ssize, "SemiBold"), col, track=1); put(L, su, tx + 136 + su.width / 2 + 30 * (1 - ks), yy + 26, 1, ks)
def world(L, t, base=1330, cam_x=0.0, sa=.6, ra=1.0):
    stars2(L, t, sa, ymax=base - 80); ranges(L, t, base, ra, cam_x); ground(L, base)
def ref_lbl(L, text, y, t, t0, until=None): label(L, text, W / 2, y, t, t0, (220, 200, 120), 17, until=until)

def HP(L, t, phases, **kw):
    """phases: [(t_end or None, segs, opts)]: shows one phase at a time, each fading before the next"""
    for i, (te, segs, opts) in enumerate(phases):
        ts = phases[i - 1][0] if i else -1e9
        if ts is not None and t < ts: continue
        if te is not None and t >= te: continue
        o = dict(kw); o.update(opts)
        head(L, segs, t, until=(te - .3) if te is not None else None, **o); return
def rows(L, items, t, y0=640, gap=150, w=880, h=128, k_out=1.0, tsize=32, ssize=24):
    for i, (ic, title, sub, t0, col) in enumerate(items):
        icon_card(L, 540, y0 + i * gap, w, h, t, t0, ic, title, sub, col=col, k_out=k_out, tsize=tsize, ssize=ssize)
def pill_pop(L, text, x, y, t, t0, size=26, outline=False, col=None, k_out=1.0, sh=True, rot=0):
    k = tw(t, t0, .5, "back.out(1.7)") * k_out
    if k <= 0: return 0
    put(L, chip(text, col=col, size=size, outline=outline) if col is None or col != RED else red_chip(text, size), x, y, lerp(1.35, 1, k), k, rot=rot)
    if sh and k_out >= 1: shock(L, x, y, t, t0 + .05, 220, col or EMBER, 2, .9, 2, .45)
    return k
def red_chip(text, size=24): return chip(text, col=RED, ink=(255, 244, 236), size=size)
def big_icon(L, name, x, y, t, t0, size=150, col=None, k_out=1.0, glow=True):
    k = tw(t, t0, .6, "back.out(1.5)") * k_out
    if k <= 0: return 0
    col = col or HOT
    if glow: light(L, x, y, size * 1.4, col, .25 * k)
    put(L, icon(name, size, col, 1.8), x, y + 6 * math.sin(t * 1.3), lerp(.6, 1, k), k); return k
def icons_row(L, items, t, y=1000):
    for i, (nm, t0, lab) in enumerate(items):
        x = 540 + (i - (len(items) - 1) / 2) * 240; yy = y + 12 * math.sin(t * 1.5 + i)
        ui_card(L, x, yy, 200, 200, t, t0 - .1)
        icon_pop(L, nm, x, yy - 18, t, t0, 92, EMBER, press_t=t0 + .25)
        label(L, lab, x, yy + 64, t, t0 + .1, BONE, 18)

# ==================================================================== S1 a hidden habit
def s1(t):
    L = bg(t, 1, .5)
    tilt = 4 * math.sin(t * .6)
    phone(L, 540, 1030, t, tw(t, 0, 1.2, "power3.out"), .95, 1.0, rot=tilt)
    v = 1 - .72 * tw(t, WT("s1c", 5), WT("s1e", 6) - WT("s1c", 5), "power1.inOut")
    meter(L, 250, 1440, 580, v, t, ON("s1b"))
    if t > WT("s1e", 5): big_icon(L, "heart-crack", 540, 1310 if False else 640, t, WT("s1e", 5) - .1, 110, RED)
    motes(L, t, .3)
    L = cam(L, t, 0, 16, 1050, .07, (WT("s1c", 8), WT("s1d", 4), WT("s1e", 5))); scrim(L)
    HP(L, t, [(ON("s1b") - .2, [("How to stay away from", WT("s1a", 0) - .1), ("*indecent videos*", WT("s1a", 1) - .1), ("and [strengthen your iman]?", WT("s1a", 8) - .1)], {"size": 64}),
             (None, [("A *habit* that slowly", WT("s1b", 7) - .1), ("pulls you [away from Allah],", WT("s1c", 5) - .1), ("takes your *peace*,", WT("s1d", 4) - .1),
                     ("and weakens your iman.", WT("s1e", 5) - .1)], {"size": 60})])
    return fin(L, 1, t)

# ==================================================================== S2 a small request
def s2(t):
    L = bg(t, 2); motes(L, t, .3)
    icon_card(L, 540, 720, 860, 150, t, WT("s2b", 4) - .2, "circle-play", "OUR EARLIER VIDEOS", "DEEN, MADE SIMPLE", k_out=1 - tw(t, ON("s2e") - .3, .4), tsize=32, ssize=24)
    icons_row(L, [("heart", WT("s2e", 12) - .15, "LIKE"), ("share-2", WT("s2f", 4) - .15, "SHARE"), ("user-check", WT("s2g", 3) - .15, "FOLLOW"), ("bell", WT("s2g", 5) - .15, "SUBSCRIBE")], t, 980)
    L = cam(L, t, ON("s2a"), 20, 1100, .04, (WT("s2e", 12), WT("s2g", 5))); scrim(L)
    HP(L, t, [(ON("s2b") - .2, [("Before we go on,", WT("s2a", 0) - .1), ("a *small* request.", WT("s2a", 5) - .1)], {}),
             (None, [("Watch our *earlier videos* too.", WT("s2b", 4) - .1)], {})])
    return fin(L, 2, t)

# ==================================================================== S3 today's topic
def s3(t):
    L = bg(t, 3)
    phone(L, 820, 1250, t, tw(t, ON("s3a"), 1.0), .55, .7, rot=-8, a=.8)
    lime_pill(L, "01", "HOW TO STAY AWAY FROM THIS SIN", 100, 760, 880, t, WT("s3c", 6) - .2)
    lime_pill(L, "02", "HOW TO MAKE YOUR IMAN STRONG", 100, 870, 880, t, WT("s3d", 5) - .2)
    motes(L, t, .3)
    L = cam(L, t, ON("s3a"), 13, 1000, .05, (WT("s3c", 6), WT("s3d", 5))); scrim(L)
    head(L, [("Today: the habit of watching", WT("s3a", 0) - .1), ("[indecent videos].", WT("s3a", 5) - .1)], t)
    return fin(L, 3, t)

# ==================================================================== S4 close the paths
def s4(t):
    L = bg(t, 4)
    paths(L, t, ON("s4b") - .3, WT("s4c", 2) - .1)
    kc = tw(t, WT("s4d", 5) - .1, .5, "back.out(1.6)")
    if kc > 0: put(L, chip("CLOSE THE PATHS", size=30), 540, 1500, lerp(1.4, 1, kc), kc)
    motes(L, t, .3)
    L = cam(L, t, ON("s4a"), 11, 1050, .06, (WT("s4c", 2), WT("s4d", 5))); scrim(L)
    HP(L, t, [(ON("s4c") - .2, [("Islam doesn't only forbid", WT("s4b", 1) - .1), ("the *big sins*,", WT("s4b", 3) - .1)], {"size": 66}),
             (None, [("it keeps you from the [paths]", WT("s4c", 2) - .1), ("that *lead* to them.", WT("s4d", 5) - .1)], {"size": 66})])
    return fin(L, 4, t)

# ==================================================================== S5 An-Nur 24:30 (recitation)
def s5(t):
    L = bg(t, 5, .45)
    lines = [("قُل لِّلْمُؤْمِنِينَ يَغُضُّوا", WT("s5b", 0)), ("مِنْ أَبْصَارِهِمْ وَيَحْفَظُوا فُرُوجَهُمْ", WT("s5b", 3)),
             ("ذَٰلِكَ أَزْكَىٰ لَهُمْ", WT("s5c", 0)), ("إِنَّ اللَّهَ خَبِيرٌ بِمَا يَصْنَعُونَ", WT("s5d", 0))]
    orbit(L, W / 2, 1020, 440, t, tw(t, ON("s5b") - .8, 1.8))
    ring_lines(L, [(a, t0 - .1) for a, t0 in lines], t, 1010, 58, gapf=1.65)
    ref_lbl(L, "AN-NUR 24:30", 1320, t, WT("s5d", 3))
    motes(L, t, .35, col=DUST)
    L = cam(L, t, ON("s5a"), 14, 1000, .05, [x[1] for x in lines]); scrim(L)
    head(L, [("Surah *An-Nur*, verse [30]:", WT("s5a", 4) - .1)], t, size=62)
    return fin(L, 5, t)

# ==================================================================== S6 the meaning of 24:30
def s6(t):
    L = bg(t, 6)
    rows(L, [("eye-off", "LOWER THE GAZE", None, WT("s6b", 3) - .2, EMBER), ("shield", "GUARD YOUR CHASTITY", None, WT("s6c", 4) - .2, EMBER),
             ("droplet", "PURER FOR THEM", None, WT("s6d", 5) - .2, EMBER)], t, 700, 150, h=120)
    ref_lbl(L, "AN-NUR 24:30  ·  SAHIH INTERNATIONAL", 1130, t, WT("s6e", 2))
    big_icon(L, "eye", 540, 1300, t, WT("s6e", 10) - .2, 110)
    motes(L, t, .3)
    L = cam(L, t, ON("s6a"), 15, 1000, .05, (WT("s6b", 3), WT("s6c", 4), WT("s6d", 5), WT("s6e", 10))); scrim(L)
    HP(L, t, [(ON("s6e") - .2, [("“Tell the *believing men*", WT("s6a", 1) - .1), ("to lower their [gaze].”", WT("s6b", 3) - .1)], {}),
             (None, [("“Allah is *Acquainted*", WT("s6e", 2) - .1), ("with [what they do].”", WT("s6e", 10) - .1)], {})])
    return fin(L, 6, t)

# ==================================================================== S7 purity starts with the eyes
def s7(t):
    L = bg(t, 7)
    TE = WT("s7b", 0) - .1; TF = ON("s7f") - .2
    ke = tw(t, ON("s7a") - .3, .8) * (1 - tw(t, TE, .35)); ko = tw(t, TE, .45, "back.out(1.6)") * (1 - .6 * tw(t, TF, .5))
    if ke > 0: light(L, 540, 980, 260, HOT, .25 * ke); put(L, icon("eye", 260, HOT, 1.6), 540, 980 + 6 * math.sin(t), 1, ke)
    if ko > 0:
        light(L, 540, 980, 260, EMBER, .3 * ko); put(L, icon("eye-off", 260, EMBER, 1.6), 540, 980 + 6 * math.sin(t), lerp(1.2, 1, ko), ko)
        if t < TE + 1.2: shock(L, 540, 980, t, TE, 380, EMBER, 2, 1.1, 3)
    pill_pop(L, "AN-NUR 24:31", 540, 1280, t, WT("s7g", 3) - .1, 30)
    motes(L, t, .3)
    L = cam(L, t, ON("s7a"), 22, 1000, .05, (TE, WT("s7e", 6), WT("s7g", 3))); scrim(L)
    HP(L, t, [(ON("s7c") - .2, [("Purity *begins*", WT("s7a", 5) - .1), ("with guarding the [gaze].", WT("s7b", 0) - .1)], {"size": 70}),
             (TF, [("Not only *avoiding* the act,", WT("s7c", 3) - .1), ("but guarding the eyes from", WT("s7d", 1) - .1), ("what [stirs desire].", WT("s7e", 6) - .1)], {"size": 62}),
             (None, [("The same rule for", WT("s7f", 3) - .1), ("*believing women*:", WT("s7f", 5) - .1)], {"size": 66})])
    return fin(L, 7, t)

# ==================================================================== S8 just a video?
def s8(t):
    L = bg(t, 8)
    TC = ON("s8d") - .2
    phone(L, 540, 1060, t, tw(t, ON("s8a") - .3, 1.0), .75, .9, rot=3 * math.sin(t * .7), a=1 - .7 * tw(t, TC, .5))
    pill_pop(L, "“IT'S ONLY A VIDEO”", 330, 780, t, WT("s8b", 10) - .1, 26, outline=True, k_out=1 - tw(t, TC, .4), rot=-3)
    pill_pop(L, "“I DID NOTHING”", 760, 880, t, WT("s8c", 4) - .1, 26, outline=True, k_out=1 - tw(t, TC, .4), rot=3)
    pill_pop(L, "THE SIN OF THE EYES", 540, 1020, t, WT("s8e", 2) - .1, 34, col=RED)
    motes(L, t, .3)
    L = cam(L, t, ON("s8a"), 15, 1000, .05, (WT("s8b", 10), WT("s8c", 4), WT("s8e", 2))); scrim(L)
    HP(L, t, [(ON("s8b") - .2, [("But here is something", WT("s8a", 2) - .1), ("very *important*.", WT("s8a", 4) - .1)], {"size": 66}),
             (TC, [("Sometimes we tell ourselves:", WT("s8b", 1) - .1)], {"size": 58}),
             (None, [("The Prophet ﷺ warned us", WT("s8d", 1) - .1), ("about the [sins of the eyes] too.", WT("s8e", 2) - .1)], {"size": 58})])
    return fin(L, 8, t)

# ==================================================================== S9 the hadith in Sahih Muslim
def s9(t):
    L = bg(t, 9)
    icon_card(L, 540, 820, 880, 160, t, WT("s9a", 0) - .2, "book-open", "SAHIH MUSLIM 2657", "NARRATED BY ABU HURAIRAH (RA)", sub_t=WT("s9a", 5), tsize=34, ssize=24)
    big_icon(L, "eye", 540, 1100, t, WT("s9b", 0) - .2, 100)
    motes(L, t, .3)
    L = cam(L, t, ON("s9a"), 8, 950, .05, (WT("s9a", 5), WT("s9b", 8))); scrim(L)
    HP(L, t, [(ON("s9b") - .2, [("Sahih *Muslim*, hadith [2657]", WT("s9a", 0) - .1)], {"size": 60}),
             (None, [("The Prophet ﷺ *said*:", WT("s9b", 0) - .1)], {"size": 62})])
    return fin(L, 9, t)

# ==================================================================== S10 the hadith in Arabic
def s10(t):
    L = bg(t, 10, .45)
    lines = [("إِنَّ اللَّهَ كَتَبَ عَلَى ابْنِ آدَمَ", WT("s10a", 0)), ("حَظَّهُ مِنَ الزِّنَى", WT("s10a", 6)), ("أَدْرَكَ ذَلِكَ لاَ مَحَالَةَ", WT("s10b", 0)),
             ("فَزِنَى الْعَيْنَيْنِ النَّظَرُ", WT("s10c", 0)), ("وَزِنَى اللِّسَانِ النُّطْقُ", WT("s10d", 0)), ("وَالنَّفْسُ تَمَنَّى وَتَشْتَهِي", WT("s10e", 0)),
             ("وَالْفَرْجُ يُصَدِّقُ ذَلِكَ أَوْ يُكَذِّبُهُ", WT("s10f", 0))]
    orbit(L, W / 2, 1010, 470, t, tw(t, ON("s10a") - .8, 1.8))
    ring_lines(L, [(a, t0 - .1) for a, t0 in lines], t, 1000, 48, gapf=1.95)
    ref_lbl(L, "SAHIH MUSLIM 2657", 1370, t, WT("s10f", 3))
    motes(L, t, .35, col=DUST)
    L = cam(L, t, ON("s10a"), 16, 1000, .04, [x[1] for x in lines[2:]]); scrim(L)
    head(L, [("Sahih *Muslim* [2657]", ON("s10a") - .5)], t, size=58)
    return fin(L, 10, t)

# ==================================================================== S11 the meaning of the hadith
def s11(t):
    L = bg(t, 11)
    rows(L, [("eye", "THE EYES", "THE LOOK", WT("s11b", 1) - .2, EMBER), ("message-square", "THE TONGUE", "THE SPEECH", WT("s11c", 0) - .2, EMBER),
             ("heart", "THE HEART", "DESIRES AND LONGS", WT("s11d", 0) - .2, EMBER), ("circle-help", "THE BODY", "CONFIRMS IT OR DENIES IT", WT("s11e", 4) - .2, EMBER)],
         t, 640, 148, h=126)
    ref_lbl(L, "SAHIH MUSLIM 2657  ·  SUNNAH.COM", 1240, t, WT("s11e", 8))
    motes(L, t, .3)
    L = cam(L, t, ON("s11a"), 16, 1000, .04, (WT("s11b", 1), WT("s11c", 0), WT("s11d", 0), WT("s11e", 4))); scrim(L)
    head(L, [("The Prophet ﷺ *explained*:", WT("s11a", 1) - .1)], t, size=62)
    return fin(L, 11, t)

# ==================================================================== S12 the lesson, and a note
def s12(t):
    L = bg(t, 12)
    TB = ON("s12c") - .2
    big_icon(L, "shield-check", 540, 980, t, WT("s12b", 4) - .2, 170, k_out=1 - tw(t, TB, .4))
    icon_card(L, 540, 900, 900, 170, t, WT("s12c", 8) - .2, "info", "THE SIN OF THE EYES", "NOT THE SAME AS ZINA IN ITS LEGAL RULING", sub_t=WT("s12e", 6) - .1, tsize=32, ssize=21)
    label(L, "A NOTE", W / 2, 780, t, WT("s12c", 6), (220, 200, 120), 18)
    motes(L, t, .3)
    L = cam(L, t, ON("s12a"), 16, 1000, .05, (WT("s12b", 4), WT("s12c", 8), WT("s12e", 6))); scrim(L)
    HP(L, t, [(TB, [("The lesson: guard your *gaze*", WT("s12b", 4) - .1), ("and your [desires].", WT("s12b", 6) - .1)], {"size": 62}),
             (None, [("The hadith names a *sin of the eyes*;", WT("s12c", 8) - .1), ("in law it is [not the same] as zina.", WT("s12e", 5) - .1)], {"size": 54})])
    return fin(L, 12, t)

# ==================================================================== S13 what now?
def s13(t):
    L = bg(t, 13)
    TD = ON("s13d") - .2
    pill_pop(L, "“FROM TODAY, NEVER AGAIN”", 540, 960, t, WT("s13c", 8) - .1, 30, outline=True, k_out=1 - tw(t, TD, .4))
    for i, lab in enumerate(["STEP 1", "STEP 2", "STEP 3"]):
        pill_pop(L, lab, 270 + i * 270, 1000, t, WT("s13d", 5) - .1 + i * .2, 32)
    motes(L, t, .3)
    L = cam(L, t, ON("s13a"), 15, 1000, .05, (WT("s13b", 4), WT("s13c", 5), WT("s13d", 5))); scrim(L)
    HP(L, t, [(ON("s13c") - .2, [("Caught in this *habit*?", WT("s13a", 9) - .1), ("How do you [get out]?", WT("s13b", 4) - .1)], {"size": 70}),
             (TD, [("Is a *resolution* enough?", WT("s13c", 5) - .1)], {"size": 70}),
             (None, [("[No.] You need", WT("s13d", 0) - .1), ("*practical steps*.", WT("s13d", 5) - .1)], {"size": 72})])
    return fin(L, 13, t)

# ==================================================================== S14 step one: clean the phone
def s14(t):
    L = bg(t, 14)
    T0 = WT("s14b", 5) - .1; TFL = WT("s14d", 7) - .1
    tiles = []
    for i in range(6):
        q = _pin_((t - T0 - i * .35) / .6)
        tiles.append((1 - q, (1 if i % 2 else -1) * 420 * E("power2.in")(q), -200 * q + 600 * q * q, 90 * q * (1 if i % 2 else -1)))
    ks = tw(t, TFL, .6, "back.out(1.5)")
    phone(L, 540, 1060, t, tw(t, ON("s14a") - .3, 1.0), .95, 1.0, tiles=tiles if ks <= 0 else [(0, 0, 0, 0)] * 6)
    if ks > 0:
        put(L, icon("shield-check", 150, EMBER, 2.0), 540, 1040, lerp(.6, 1, ks), ks)
        d = ImageDraw.Draw(L, "RGBA"); yy = 800 + ((t - TFL) * 260) % 520
        d.line((420, yy, 660, yy), fill=EMBER + (int(160 * ks),), width=3)
    pill_pop(L, "BLOCK", 860, 860, t, WT("s14e", 5) - .1, 28, col=RED)
    pill_pop(L, "FILTERS ON", 220, 760, t, TFL + .2, 26)
    motes(L, t, .3)
    L = cam(L, t, ON("s14a"), 20, 1050, .05, (T0, TFL, WT("s14e", 5))); scrim(L)
    HP(L, t, [(ON("s14d") - .2, [("*Step one:* remove what", WT("s14a", 0) - .1), ("[leads you to it].", WT("s14b", 5) - .1)], {"size": 66}),
             (ON("s14f") - .2, [("Install *filters*,", WT("s14d", 7) - .1), ("[block] needless sites.", WT("s14e", 5) - .1)], {"size": 66}),
             (None, [("Stay away from what", WT("s14f", 1) - .1), ("*stirs* [desire].", WT("s14f", 12) - .1)], {"size": 66})])
    return fin(L, 14, t)

# ==================================================================== S15 step two: guard your alone time
def s15(t):
    L = bg(t, 15, .4)
    stars2(L, t, .8, 1200)
    put(L, icon("moon", 110, HOT, 1.8), 840, 560 + 6 * math.sin(t * .8), 1, tw(t, ON("s15a") - .3, .8))
    kb = tw(t, ON("s15a") - .2, .8)
    if kb > 0: put(L, icon("bed-double", 230, (190, 196, 170), 1.6), 290, 1180, 1, kb * (1 - .75 * tw(t, ON("s15e") - .2, .4)))
    TM = WT("s15b", 9) - .2; mv = tw(t, TM, 1.2, "power3.inOut")
    TOFF = WT("s15d", 3) - .1; on = 1 - tw(t, TOFF, .35)
    px = lerp(330, 800, mv); py = lerp(1120, 1080, mv) - math.sin(mv * math.pi) * 120
    phone(L, px, py, t, kb, .42, on, rot=lerp(-70, 0, mv), a=1 - .65 * tw(t, ON("s15e") - .2, .4))
    if t > TOFF and t < TOFF + 1.2: shock(L, px, py, t, TOFF, 200, EMBER, 2, .9, 2)
    icons_row(L, [("droplets", WT("s15e", 0) - .15, "WUDU"), ("sunrise", WT("s15e", 2) - .15, "PRAY"), ("book-open", WT("s15e", 7) - .15, "GET BUSY")], t, 1320)
    motes(L, t, .25)
    L = cam(L, t, ON("s15a"), 18, 1050, .05, (TM + .6, TOFF, WT("s15e", 0))); scrim(L)
    HP(L, t, [(ON("s15b") - .2, [("*Step two:* guard your", WT("s15a", 0) - .1), ("[alone time].", WT("s15a", 3) - .1)], {"size": 70}),
             (ON("s15c") - .2, [("At night, keep the phone", WT("s15b", 3) - .1), ("[away from your bed].", WT("s15b", 9) - .1)], {"size": 62}),
             (None, [("Feel the pull? *Switch it off*,", WT("s15d", 1) - .1), ("make [wudu], pray, get busy.", WT("s15e", 0) - .1)], {"size": 58})])
    return fin(L, 15, t)

# ==================================================================== S16 step three: salah, Quran, dhikr
def s16(t):
    L = bg(t, 16)
    tasbih(L, 540, 1060, 250, t, tw(t, WT("s16c", 3) - .5, 1.2, "power2.out"))
    for i, (nm, w, lab, x) in enumerate([("sunrise", ("s16a", 3), "SALAH", 200), ("book-open", ("s16b", 3), "QURAN", 880)]):
        tt = WT(*w) - .15; ui_card(L, x, 1060, 190, 190, t, tt - .1); icon_pop(L, nm, x, 1042, t, tt, 88, EMBER); label(L, lab, x, 1124, t, tt + .1, BONE, 18)
    pill_pop(L, "DHIKR", 540, 1060, t, WT("s16c", 3) - .1, 34)
    motes(L, t, .3)
    L = cam(L, t, ON("s16a"), 10, 1050, .05, (WT("s16a", 3), WT("s16b", 3), WT("s16c", 3))); scrim(L)
    head(L, [("*Step three:* guard your [salah],", WT("s16a", 3) - .1), ("recite the *Quran*,", WT("s16b", 3) - .1), ("keep your heart in [dhikr].", WT("s16c", 3) - .1)], t, size=60)
    return fin(L, 16, t)

# ==================================================================== S17 nikah
def s17(t):
    L = bg(t, 17)
    rings(L, 540, 1060, t, tw(t, WT("s17a", 9) - .3, 1.0, "back.out(1.4)"))
    motes(L, t, .3)
    L = cam(L, t, ON("s17a"), 7, 1050, .06, (WT("s17b", 1),)); scrim(L)
    head(L, [("Not married, but *able* to?", WT("s17a", 4) - .1), ("Think seriously", WT("s17b", 0) - .1), ("about [nikah].", WT("s17b", 1) - .1)], t, size=70)
    return fin(L, 17, t)

# ==================================================================== S18 Sahih al-Bukhari 5066
def s18(t):
    L = bg(t, 18)
    TB = ON("s18d") - .2
    icon_card(L, 540, 820, 880, 160, t, WT("s18a", 0) - .2, "book-open", "SAHIH AL-BUKHARI 5066", "NARRATED BY ABDULLAH IBN MAS'UD (RA)", sub_t=WT("s18a", 4), k_out=1 - tw(t, TB, .4), tsize=32, ssize=21)
    icon_card(L, 540, 760, 900, 170, t, WT("s18d", 8) - .2, "heart-handshake", "WHO CAN MARRY, SHOULD MARRY", "IT HELPS LOWER THE GAZE AND GUARD CHASTITY", sub_t=WT("s18e", 2) - .1, tsize=30, ssize=19)
    icon_card(L, 540, 960, 900, 170, t, WT("s18g", 9) - .2, "moon", "WHO CANNOT, SHOULD FAST", "IT HELPS CONTROL DESIRE", sub_t=WT("s18h", 2) - .1, tsize=30, ssize=20)
    ref_lbl(L, "SAHIH AL-BUKHARI 5066  ·  SUNNAH.COM", 1110, t, WT("s18h", 6))
    motes(L, t, .3)
    L = cam(L, t, ON("s18a"), 26, 1000, .04, (WT("s18a", 4), WT("s18d", 8), WT("s18g", 9))); scrim(L)
    HP(L, t, [(ON("s18b") - .2, [("Sahih *al-Bukhari* [5066]", WT("s18a", 0) - .1)], {"size": 60}),
             (None, [("The Prophet ﷺ *advised*", WT("s18b", 1) - .1), ("[the young]:", WT("s18c", 0) - .1)], {"size": 64})])
    return fin(L, 18, t)

# ==================================================================== S19 if you slip: don't despair
def s19(t):
    L = bg(t, 19)
    TC = ON("s19c") - .2
    pill_pop(L, "TRIED MANY TIMES", 330, 840, t, WT("s19c", 4) - .1, 26, outline=True)
    pill_pop(L, "SLIPPED AGAIN", 760, 940, t, WT("s19d", 2) - .1, 26, outline=True)
    k = pill_pop(L, "DON'T DESPAIR", 540, 1120, t, WT("s19e", 1) - .1, 44)
    if k: light(L, 540, 1120, 300, EMBER, .2 * k)
    motes(L, t, .3)
    L = cam(L, t, ON("s19a"), 17, 1000, .05, (WT("s19c", 4), WT("s19d", 2), WT("s19e", 1))); scrim(L)
    HP(L, t, [(TC, [("Something everyone who", WT("s19a", 5) - .1), ("wants out must [understand]:", WT("s19a", 10) - .1)], {"size": 62}),
             (None, [("Slipped again and again?", WT("s19d", 0) - .1), ("[Don't despair] of Allah's", WT("s19e", 1) - .1), ("*forgiveness*.", WT("s19e", 12) - .1)], {"size": 62})])
    return fin(L, 19, t)

# ==================================================================== S20 Az-Zumar 39:53 (recitation)
def s20(t):
    L = bg(t, 20, .45)
    lines = [("قُلْ يَا عِبَادِيَ الَّذِينَ", WT("s20c", 0)), ("أَسْرَفُوا عَلَىٰ أَنفُسِهِمْ", WT("s20c", 4)), ("لَا تَقْنَطُوا مِن رَّحْمَةِ اللَّهِ", WT("s20d", 0)),
             ("إِنَّ اللَّهَ يَغْفِرُ الذُّنُوبَ جَمِيعًا", WT("s20e", 0)), ("إِنَّهُ هُوَ الْغَفُورُ الرَّحِيمُ", WT("s20f", 0))]
    orbit(L, W / 2, 1030, 450, t, tw(t, ON("s20c") - .8, 1.8))
    ring_lines(L, [(a, t0 - .1) for a, t0 in lines], t, 1020, 56, gapf=1.85)
    ref_lbl(L, "AZ-ZUMAR 39:53", 1340, t, WT("s20f", 3))
    motes(L, t, .35, col=DUST)
    L = cam(L, t, ON("s20a"), 18, 1000, .05, [x[1] for x in lines[2:]]); scrim(L)
    head(L, [("Surah *Az-Zumar*, verse [53]:", WT("s20a", 4) - .1)], t, size=60)
    return fin(L, 20, t)

# ==================================================================== S21 the meaning of 39:53
def s21(t):
    L = bg(t, 21)
    TG = ON("s21g") - .2
    quote_card(L, ["“O My servants who have transgressed", "against themselves, do not despair of", "the mercy of Allah. Indeed, Allah", "forgives all sins.”"], "AZ-ZUMAR 39:53", W / 2, 900, 940, t, WT("s21b", 0) - .2, size=38, until=TG)
    pill_pop(L, "THE FORGIVING, THE MERCIFUL", 540, 1240, t, WT("s21f", 1) - .1, 28, k_out=1 - tw(t, TG, .4))
    big_icon(L, "heart", 540, 1000, t, WT("s21g", 4) - .1, 180)
    motes(L, t, .35)
    L = cam(L, t, ON("s21a"), 18, 1000, .05, (WT("s21c", 4), WT("s21d", 5), WT("s21f", 1), WT("s21g", 4))); scrim(L)
    HP(L, t, [(TG, [("“O My *servants*,", WT("s21b", 2) - .1), ("do not [despair]", WT("s21c", 4) - .1), ("of the mercy of Allah.”", WT("s21c", 5) - .1)], {"size": 66}),
             (None, [("Keep this verse", WT("s21g", 0) - .1), ("in your [heart].", WT("s21g", 4) - .1)], {"size": 70})])
    return fin(L, 21, t)

# ==================================================================== S22 tawbah: turn back
def s22(t):
    L = bg(t, 22)
    TD = ON("s22d") - .2
    return_path(L, t, ON("s22a"), WT("s22f", 5) - ON("s22a"), cy=1200)
    for i, (lab, w, x, y) in enumerate([("SINCERE TAWBAH", ("s22a", 9), 300, 650), ("FIRM RESOLVE", ("s22b", 5), 760, 710), ("DON'T GO BACK", ("s22c", 5), 420, 770)]):
        pill_pop(L, lab, x, y, t, WT(*w) - .1, 24, k_out=1 - tw(t, TD, .4))
    pill_pop(L, "DON'T LEAVE SALAH OR TAWBAH", 540, 660, t, WT("s22e", 7) - .1, 24, col=None)
    pill_pop(L, "RETURN TO ALLAH", 540, 750, t, WT("s22f", 5) - .1, 30)
    motes(L, t, .3)
    L = cam(L, t, ON("s22a"), 18, 1050, .05, (WT("s22a", 9), WT("s22b", 5), WT("s22e", 7), WT("s22f", 5))); scrim(L)
    HP(L, t, [(TD, [("Made a mistake?", WT("s22a", 0) - .1), ("Make sincere [tawbah].", WT("s22a", 9) - .1)], {"size": 70}),
             (None, [("Slipped again? Don't let Shaytan", WT("s22d", 4) - .1), ("make you [leave salah].", WT("s22e", 7) - .1), ("Turn *back* to Allah.", WT("s22f", 5) - .1)], {"size": 58})])
    return fin(L, 22, t)

# ==================================================================== S23 remember
def s23(t):
    L = bg(t, 23)
    k = tw(t, ON("s23a") - .3, .8)
    if k > 0:
        light(L, 540, 1060, 280, HOT, .25 * k)
        ic = icon("rotate-ccw", 220, HOT, 1.7).rotate(-(t * 40) % 360, resample=Image.BICUBIC)
        put(L, ic, 540, 1060, lerp(.6, 1, k), k)
    pill_pop(L, "KEEP COMING BACK", 540, 1320, t, WT("s23c", 5) - .1, 32)
    motes(L, t, .3)
    L = cam(L, t, ON("s23a"), 13, 1050, .05, (WT("s23b", 2), WT("s23c", 5))); scrim(L)
    head(L, [("Strong iman doesn't mean", WT("s23a", 2) - .1), ("*never* making a mistake.", WT("s23b", 2) - .1), ("It means [coming back]", WT("s23c", 5) - .1), ("to Allah, again and again.", WT("s23c", 8) - .1)], t, size=60)
    return fin(L, 23, t)

# ==================================================================== S24 dua (lime)
def s24(t):
    L = lime_punch(t)
    ka = tw(t, ON("s24a") - .3, .8, "back.out(1.4)")
    if ka > 0: put(L, icon("moon", 120, INKD, 2.0), W / 2, lerp(400, 370 + 8 * math.sin(t * 1.6), ka), lerp(.7, 1, ka), ka)
    head(L, [("May Allah help us *guard our gaze*,", WT("s24a", 4) - .1), ("keep our hearts pure,", WT("s24a", 9) - .1), ("stay away from sin,", WT("s24b", 0) - .1),
             ("and make our [iman strong].", WT("s24c", 2) - .1)], t, y=520, size=56, dark=True, center=True)
    kb = tw(t, ON("s24d") - .1, .45, "back.out(1.6)")
    if kb > 0:
        shock(L, W / 2, 1150, t, ON("s24d") - .05, 300, INKD, 2, .9, 4)
        put(L, sticker("AMEEN", 96, INKD, LIME), W / 2, 1150, lerp(1.4, 1, kb), kb, rot=-3 + 1.5 * math.sin(t * 1.3))
    return fin(L, 24, t, inv=True)

# ==================================================================== S25 share the message
def s25(t):
    L = bg(t, 25)
    icons_row(L, [("heart", WT("s25b", 3) - .15, "LIKE"), ("share-2", WT("s25b", 13) - .15, "SHARE"), ("user-check", WT("s25c", 4) - .15, "FOLLOW"), ("bell", WT("s25c", 6) - .15, "SUBSCRIBE")], t, 920)
    pill_pop(L, "JAZAKALLAH KHAIR", 540, 1200, t, WT("s25g", 5) - .15, 36)
    motes(L, t, .35)
    L = cam(L, t, ON("s25a"), 26, 1000, .05, (WT("s25b", 3), WT("s25b", 13), WT("s25e", 1), WT("s25g", 5))); scrim(L)
    HP(L, t, [(ON("s25d") - .2, [("If this *helped* you,", WT("s25a", 6) - .1), ("please [like] and *share* it.", WT("s25b", 3) - .1)], {}),
             (ON("s25f") - .2, [("One share might reach someone", WT("s25d", 3) - .1), ("[quietly trying] to break free.", WT("s25e", 1) - .1)], {"size": 58}),
             (None, [("Let's spread this", WT("s25f", 3) - .1), ("*message* together.", WT("s25f", 5) - .1)], {})])
    return fin(L, 25, t)

def outro(prev, t, t0):
    q = _pin_((t - t0) / .45)
    L = Image.blend(prev.convert("RGB"), Image.new("RGB", (W, H), VOID), .995 * E("power2.inOut")(q))
    stars2(L, t, .6 * q)
    put(L, icon("shield-check", 110, HOT, 2.0), W / 2, 730 + 8 * math.sin(t * 1.6), 1, tw(t, t0 + .1, .6))
    forge(L, "ISLAMIC REELS", "cz", 92, W / 2, 850, t, t0 + .2, BONE, track=8)
    rule(L, W / 2, 930, 300, tw(t, t0 + .6, .6), EMBER)
    gloss(L, "Follow for more", W / 2, 990, t, t0 + .7, HOT, 46)
    gloss(L, "Share it with someone who needs it.", W / 2, 1080, t, t0 + 1.0, BONE, 32)
    return L

SC = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25]
TR = [XF2, RISE, XF2, WARP, XF2, XF2, BURN, XF2, WARP, XF2, XF2, DROP, XF2, XF2, BURN, XF2, WARP, XF2, BURN, XF2, XF2, XF2, FLASH, XF2, None]
R = U.run(SC, [f"s{i}a" for i in range(2, 26)], TR, None, tail=.6, end_len=2.4, push=0, caps=False, outro=outro)
R_END[0] = R["END_T"]
if __name__ == "__main__": cli(R)
