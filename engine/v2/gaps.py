"""List internal pauses (energy dips) inside segments longer than MAXLEN s.
  python3 gaps.py 4.2          -> human list
  python3 gaps.py 2.4 json     -> {"idx": [cut nearest the middle]} for asr_pieces.py"""
import json, sys
import numpy as np, soundfile as sf
a, sr = sf.read("user_voice.wav", dtype="float32")
hop = int(sr * .01); n = len(a) // hop
rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)); rms = np.convolve(rms, np.ones(5) / 5, "same")
segs = json.load(open("segs.json")); MAXLEN = float(sys.argv[1]) if len(sys.argv) > 1 else 4.2
out = {}
for k, (s, e) in enumerate(segs):
    if e - s < MAXLEN: continue
    i0, i1 = int(s * 100) + 40, int(e * 100) - 40
    if i1 <= i0: continue
    seg = rms[i0:i1]; thr = np.percentile(rms[int(s * 100):int(e * 100)], 50) * .25
    dips, j = [], 0
    while j < len(seg):
        if seg[j] < thr:
            m = j
            while m < len(seg) and seg[m] < thr: m += 1
            dips.append(((i0 + (j + m) / 2) / 100, (m - j) / 100)); j = m
        else: j += 1
    if not dips:   # fall back to the lowest point
        jj = int(np.argmin(seg)); dips = [((i0 + jj) / 100, 0.0)]
    if len(sys.argv) > 2:
        mid = (s + e) / 2; best = min(dips, key=lambda d: abs(d[0] - mid) - d[1] * 4); out[str(k)] = [round(best[0], 2)]
    else: print(k, s, e, [(round(t, 2), round(d, 2)) for t, d in dips])
if len(sys.argv) > 2: print(json.dumps(out))
