"""Narrate every story line (plus titles and 'The end!') with Kokoro, a free offline voice.
Usage: python narrate.py content/stories.json OUT_DIR KOKORO_DIR   (needs kokoro-onnx, soundfile)
Writes OUT_DIR/<story>_<n>.wav, <story>_t.wav (title) and end.wav; existing files are kept."""
import json, os, sys
import soundfile as sf
from kokoro_onnx import Kokoro

VOICE, SPEED = "af_heart", 0.82          # warm voice, a little slower for young listeners
stories, out, kdir = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
k = Kokoro(os.path.join(kdir, "kokoro.onnx"), os.path.join(kdir, "voices.bin"))
lines = {"end": "The end!"}
for s in stories:
    lines[f"{s['id']}_t"] = s["title"]
    for i, (_, text) in enumerate(s["scenes"]):
        lines[f"{s['id']}_{i}"] = text
os.makedirs(out, exist_ok=True)
for name, text in lines.items():
    p = os.path.join(out, name + ".wav")
    if not os.path.exists(p):
        audio, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        sf.write(p, audio, sr)
        print(p, round(len(audio) / sr, 2), flush=True)
