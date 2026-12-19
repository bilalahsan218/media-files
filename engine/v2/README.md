# Reel engine v2 (the dark kit used from reel 30 onward)

Python + Pillow + OpenCV + ffmpeg. 1080x1920, 30 fps. Every frame is drawn in code.
Built for Urdu reels on the user's own voiceover; the AI-explainer category reuses it with its own look file.

## Setup (once per session)
```bash
pip install --break-system-packages sherpa-onnx soundfile opencv-python-headless numpy pillow
mkdir -p ~/tts && cd ~/tts && curl -sL -o ws.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 && tar xjf ws.tar.bz2
mkdir -p ~/fonts && cd ~/fonts && npm pack @fontsource/amiri @fontsource/noto-nastaliq-urdu @fontsource/cinzel @fontsource/cormorant-garamond lucide-static && for f in *.tgz; do tar xzf $f --one-top-level; done
python3 -c "import PIL.features as f; print(f.check('raqm'))"   # must print True
```
Inter Display, Lora and DejaVu Sans Mono come from /usr/share/fonts.

## Start a project
```bash
mkdir -p ~/work/reel01 && cd ~/work/reel01
cp ~/media-files/engine/v2/*.py ~/media-files/engine/v2/*.sh . && chmod +x *.sh
mkdir -p icons && cp ~/fonts/lucide-static-*/package/icons/*.svg icons/
cp ~/media-files/engine/v2/templates/{build_timeline.py,sound_example.py,thumb_example.py} .
```

## Pipeline (user voiceover)
1. `ffmpeg -i voice.mp3 -ar 24000 -ac 1 user_voice.wav`
2. `python3 seg.py` -> segs.json (speech chunks on pauses)
3. `python3 asr_pieces.py > asr_all.txt`; long chunks: `C=$(python3 gaps.py 2.4 json); python3 asr_pieces.py "$C"`
4. Numbers: `python3 asr_pieces.py win a b` (Whisper mis-normalises digits; always re-check)
5. Write text_draft.txt (`scene|caption` per piece); set CUTS/MERGE in build_timeline.py
6. `cp segs.json segs_orig.json && python3 build_timeline.py && python3 align.py` -> timeline.json with word times
7. keys.txt: caption words drawn in the accent colour
8. scenes.py: kit helpers + one function per scene, cues on `ON(id)`, `WT(id, k)` (see templates/scenes_example.py)
9. `./asm.sh` -> reel.py; `python3 reel.py info`; `./mont.sh t1 .. t8` -> pv/m.png contact sheet
10. Render halves in parallel: `OMP_NUM_THREADS=1 nohup python3 reel.py range a b partN.mp4 > log_partN.txt &`
11. `python3 sound.py` -> mix.wav, then loudness limit (`volume=-0.4dB,alimiter=limit=0.82:attack=3:release=60:level=false`)
12. `python3 thumb.py`; `./wait.sh` concats, burns the thumbnail on the first 0.5 s, muxes, encodes (crf 23, maxrate 2M)

## Files
- look.py: palette, fonts, header chrome, brand bar, captions. Copy to look_<category>.py to restyle (default args bind at import, so the palette must change here, not later).
- kit.py: cam, shake_img, shock, motes, chip, pop, quote_card, head (spans: *italic*, [highlight], ~dim~, !red!).
- refstyle.py: char_bg and the reference look; word sprites share one baseline.
- momin.py: phone, meter, paths, rings. ludo.py: die3d, board, coin, stamp. Others: themed props (sky, world, sea...).
- ir_audio.py: whoosh_all, wind, finish(track=..., track_db=-9). TRACK defaults to the Islamic nasheed: pass another track for other categories.
- templates/photo_bg_example.py: Unsplash photo graded into the palette with Ken Burns (grade(), photo()).
