"""Segment the user's voiceover (user_voice.wav, 24 kHz mono) into caption chunks on natural pauses.
Writes segs.json = [[start, end], ...] in seconds (file time). Chunks are speech runs joined across short
pauses, kept between MIN and MAX seconds where the pauses allow."""
import json, sys
import numpy as np, soundfile as sf
a, sr = sf.read("user_voice.wav", dtype="float32")
hop = int(sr * .01); n = len(a) // hop
rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)); rms = np.convolve(rms, np.ones(3) / 3, "same")
thr = max(.006, np.percentile(rms, 60) * .12)
on = rms > thr
# speech runs, filling holes shorter than 120 ms
runs, i = [], 0
while i < n:
    if on[i]:
        j = i
        while j < n and on[j]: j += 1
        runs.append([i, j]); i = j
    else: i += 1
merged = []
for r in runs:
    if merged and r[0] - merged[-1][1] < 12: merged[-1][1] = r[1]
    else: merged.append(r)
merged = [r for r in merged if r[1] - r[0] >= 8]
MIN, MAX, PAUSE = 1.4, 4.6, .30
segs = []
for s, e in merged:
    s, e = s / 100, e / 100
    if segs and (s - segs[-1][1] < PAUSE or (segs[-1][1] - segs[-1][0]) < MIN) and (e - segs[-1][0]) <= MAX: segs[-1][1] = e
    else: segs.append([s, e])
segs = [[round(max(0, s - .03), 3), round(e + .04, 3)] for s, e in segs]
json.dump(segs, open("segs.json", "w"))
for k, (s, e) in enumerate(segs): print(k, s, e, round(e - s, 2), round(segs[k + 1][0] - e, 2) if k + 1 < len(segs) else "")
print("N", len(segs), "first", segs[0][0], "last", segs[-1][1])
