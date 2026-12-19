"""Whisper (Urdu) read-back of each segment in segs.json.
  python3 asr_pieces.py                      -> every segment
  python3 asr_pieces.py '{"12":[3.1]}'       -> segment 12 split at absolute time 3.1 s (file time), each piece read
  python3 asr_pieces.py win 101.2 104.0      -> one window (absolute times), for checking numbers"""
import json, sys, os
import numpy as np, soundfile as sf
import sherpa_onnx
D = os.path.expanduser("~/tts/sherpa-onnx-whisper-small/")
R = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D + "small-encoder.int8.onnx", decoder=D + "small-decoder.int8.onnx",
                                               tokens=D + "small-tokens.txt", language="ur", task="transcribe", num_threads=4)
a, sr = sf.read("user_voice.wav", dtype="float32")
def asr(s, e):
    p = np.zeros(int(sr * .6), "float32"); x = a[int(s * sr):int(e * sr)]
    st = R.create_stream(); st.accept_waveform(sr, np.concatenate([p, x, p])); R.decode_stream(st); return st.result.text.strip()
segs = json.load(open("segs.json"))
if len(sys.argv) > 1 and sys.argv[1] == "win":
    print(asr(float(sys.argv[2]), float(sys.argv[3]))); sys.exit()
cuts = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
for k, (s, e) in enumerate(segs):
    if cuts is not None and str(k) not in cuts: continue
    pts = [s] + (cuts.get(str(k), []) if cuts else []) + [e]
    for i in range(len(pts) - 1): print(f"{k}.{i} {pts[i]:.2f}-{pts[i + 1]:.2f} | {asr(pts[i], pts[i + 1])}", flush=True)
