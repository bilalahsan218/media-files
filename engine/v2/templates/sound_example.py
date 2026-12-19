"""How to be a Momin reel on the user's own voiceover: the user's track, scene whooshes and a light wind bed only."""
from reel import R
import ir_audio as A
A.start(R["DUR"])
A.whoosh_all(R["B"], .07)
A.wind(0, R["DUR"], .012)
A.finish(voice_in="voice_raw.wav")
