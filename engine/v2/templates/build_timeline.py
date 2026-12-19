"""Cut segs_orig.json with CUTS and MERGE, pair the pieces with text_draft.txt (scene|caption per line),
pad the voice with LEAD s of silence (the thumbnail sits on the first 0.5 s), write voice_raw.wav, clips/<id>.wav,
segs.json, text.json and timeline.json (chunk starts/ends measured, words estimated by length; align.py refines)."""
import json, os
import numpy as np, soundfile as sf
LEAD = 0.6
CUTS = {117: [379.43]}
MERGE = []            # (seg, piece, seg): join piece of seg with the next segment
segs = json.load(open("segs_orig.json"))
pieces = []
for k, (s, e) in enumerate(segs):
    pts = [s] + CUTS.get(k, []) + [e]
    for i in range(len(pts) - 1): pieces.append({"seg": k, "piece": i, "s": pts[i], "e": pts[i + 1]})
for sk, pi, nk in MERGE:
    a = next(i for i, p in enumerate(pieces) if p["seg"] == sk and p["piece"] == pi)
    pieces[a]["e"] = pieces[a + 1]["e"]; del pieces[a + 1]
lines = [l.split("|", 1) for l in open("text_draft.txt", encoding="utf8").read().strip().split("\n")]
assert len(lines) == len(pieces), (len(lines), len(pieces))
a, sr = sf.read("user_voice.wav", dtype="float32")
v = np.concatenate([np.zeros(int(LEAD * sr), "float32"), a]); sf.write("voice_raw.wav", v, sr)
os.makedirs("clips", exist_ok=True)
chunks, count = [], {}
for p, (sc, txt) in zip(pieces, lines):
    sc = int(sc); count[sc] = count.get(sc, 0) + 1; cid = f"s{sc}{'abcdefghijklmnopq'[count[sc] - 1]}"
    s, e = p["s"] + LEAD, p["e"] + LEAD
    sf.write(f"clips/{cid}.wav", v[int(s * sr):int(e * sr)], sr)
    ws = txt.split(); wts = [max(2, len(w.strip("،۔:؟!"))) for w in ws]; cum = np.concatenate([[0], np.cumsum(wts)]) / sum(wts)
    words = [{"w": w, "start": round(s + (e - s) * cum[i], 3), "end": round(s + (e - s) * cum[i + 1], 3)} for i, w in enumerate(ws)]
    chunks.append({"id": cid, "scene": sc, "speaker": "N", "text": txt, "start": round(s, 3), "end": round(e, 3), "dur": round(e - s, 3),
                   "pause_after": 0, "words_estimated": words})
json.dump([[c["start"], c["end"]] for c in chunks], open("segs.json", "w"))
json.dump([{"id": c["id"], "scene": c["scene"], "text": c["text"]} for c in chunks], open("text.json", "w"), ensure_ascii=False, indent=0)
json.dump({"sr": sr, "lead_in": LEAD, "total": round(len(v) / sr, 3), "chunks": chunks}, open("timeline.json", "w"), ensure_ascii=False, indent=1)
print(len(chunks), "chunks;", "scenes", sorted(count.items()))
