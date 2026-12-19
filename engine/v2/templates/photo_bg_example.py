"""Unsplash photo-background test: two shots, graded dark-lime, with the house kit on top."""
import sys, cv2
exec(open("base.py").read())

DUR = 10.0; CUT = 4.9; TRL = .7
R_END[0] = DUR
HDR[1] = ("THE MOUNTAINS", ""); HDR[2] = ("AL-GHASHIYAH 88:19", "QURAN")

def grade(path, lift=1.0, lime=.18, sat=.35, scale=1.22):
    """cover-fit at `scale`, crush to the reel palette: warm-black shadows, lime-tinted highlights, low saturation"""
    im = cv2.imread(path)[:, :, ::-1].astype(np.float32) / 255
    h, w = im.shape[:2]; s = max(W * scale / w, H * scale / h)
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    Y = (im @ np.array([.299, .587, .114], np.float32))[..., None]
    im = Y + (im - Y) * sat
    im = np.clip(im * lift, 0, 1) ** 1.12
    Yn = (im @ np.array([.299, .587, .114], np.float32))[..., None]
    shadow = np.array([14, 15, 11], np.float32) / 255; hi = np.array([226, 250, 140], np.float32) / 255
    tint = shadow * (1 - Yn) + hi * Yn
    im = im * (1 - lime) + tint * lime * (.4 + Yn)
    hh, ww = im.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    v = 1 - .55 * (((xx - ww / 2) / (ww / 2)) ** 2 * .6 + ((yy - hh / 2) / (hh / 2)) ** 2 * .8)
    im *= np.clip(v, .25, 1)[..., None]
    return np.clip(im * 255, 0, 255).astype(np.uint8)

PEAK = grade("photos/peak2400.jpg", lift=1.1, lime=.20, sat=.30)
ROCK = grade("photos/glacier.jpg", lift=1.5, lime=.22, sat=.22, scale=1.18)

def photo(img, t, t0, dur, z0, z1, fx0, fx1, fy0, fy1):
    """Ken Burns: zoom z0->z1 while the frame centre moves (fx,fy are fractions of the photo)"""
    q = E("sine.inOut")(_pin_((t - t0) / dur)); qy = E("power3.inOut")(_pin_((t - t0) / min(dur, 2.6)))
    z = lerp(z0, z1, q); fx = lerp(fx0, fx1, q); fy = lerp(fy0, fy1, qy)
    hh, ww = img.shape[:2]; sc = z
    cx = min(max(fx * ww, W / 2 / z), ww - W / 2 / z); cy = min(max(fy * hh, H / 2 / z), hh - H / 2 / z)
    M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(out).convert("RGBA")

def fin_t(L, n, t, t0):
    INV[0] = False; title, src = HDR[n]; chrome(L, n, title, src, t, t0 - .5); return L

def a(t):
    L = photo(PEAK, t, 0, CUT + TRL, .9, 1.1, .5, .54, .40, 1.0)
    stars2(L, t, .35, ymax=1150); motes(L, t, .28)
    light(L, 590, 1560, 560, HOT, .12 * tw(t, 1.8, 1.4))
    L = cam(L, t, 0, CUT + 1, 1050, .03, (2.35,))
    scrim(L)
    head(L, [("Have you ever *looked*", .35), ("at a mountain", 1.0), ("[and wondered?]", 1.9)], t, size=68)
    if t > 2.4: label(L, "REFLECT  ·  COMMENTARY", W / 2, 520, t, 2.4, (220, 200, 120), 17)
    return fin_t(L, 1, t, 0)

def b(t):
    t0 = CUT
    L = photo(ROCK, t, t0 - TRL, DUR - t0 + TRL, 1.0, 1.1, .52, .56, 1.0, 1.0)
    stars2(L, t, .3, ymax=900)
    light(L, 600, 1440, 480, HOT, .10 * tw(t, t0 + .6, 1.2)); motes(L, t, .3)
    L = cam(L, t, t0, 6, 1000, .03, (t0 + 1.2,))
    scrim(L)
    forge(L, "وَإِلَى ٱلْجِبَالِ كَيْفَ نُصِبَتْ", "ar", 78, W / 2, 560, t, t0 + .35, WHITEHOT, gr=14)
    quote_card(L, ["And at the mountains -", "how they are erected?"], "AL-GHASHIYAH 88:19", W / 2, 880, 880, t, t0 + 1.2, size=50)
    return fin_t(L, 2, t, t0)

def frame(t):
    if t < CUT - TRL / 2: return a(t).convert("RGB")
    if t > CUT + TRL / 2: return b(t).convert("RGB")
    q = (t - (CUT - TRL / 2)) / TRL
    return WARP(a(t), b(t), q)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]: frame(float(tt)).save(f"pv/t{tt}.png")
    else:
        import subprocess
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "silent.mp4"], stdin=subprocess.PIPE)
        for i in range(int(DUR * 30)): p.stdin.write(np.asarray(frame(i / 30)).tobytes())
        p.stdin.close(); p.wait()
