"""Cover / thumbnail for the Momin reel (1080x1920; key content inside the 3:4 crop, y 240..1680)."""
import sys
sys.argv = ["reel.py", "info"]
import reel as RL
t = 30.0
L = RL.char_bg(t, 540, 1120, .62)
RL.phone(L, 540, 1130, t, 1.0, 1.0, 1.0, tiles=[(0, 0, 0, 0)] * 6)
RL.put(L, RL.icon("eye-off", 170, RL.EMBER, 2.0), 540, 1110, 1, 1)
RL.shock(L, 540, 1110, t, t - .35, 420, RL.EMBER, 3, 1.1, 3)
L = L.convert("RGB"); L.paste(RL.HALF, (0, 0), RL.HALF)
RL.INV[0] = False
RL.put(L, RL._hdr(1, "A HIDDEN HABIT", "QURAN  ·  SUNNAH", False), RL.W / 2, 118, 1, 1)
RL.head(L, [("Guard your [gaze],", 0)], 9, x=72, y=345, size=104, wrap=1000)
RL.head(L, [("strengthen your *iman.*", 0)], 9, x=72, y=470, size=96, wrap=1000)
RL.head(L, [("How to break free from a *hidden habit*.", 0)], 9, x=72, y=610, size=42, wrap=940)
RL.put(L, RL.chip("LOWER THE GAZE  ·  DON'T DESPAIR", size=32, padx=34, pady=18), RL.W / 2, 1545, 1, 1)
RL.put(L, RL.T("AN-NUR 24:30   ·   MUSLIM 2657   ·   AZ-ZUMAR 39:53", RL.SL(20, "Bold"), (220, 200, 120), track=3), RL.W / 2, 1624, 1, 1)
RL.put(L, RL._brand(False), RL.W / 2, 1838, 1, .9)
L.save("Momin_Gaze_Thumbnail.png")
L.crop((0, 240, 1080, 1680)).resize((540, 720)).save("crop34.png")
print("ok")
