"""'Starline's Lullaby': a soft music-box waltz, synthesized so the app ships its own music.
F major, 72 bpm, 3/4, 16 bars (40 s), seamless loop (the reverb tail is folded back onto the start).
Usage: python3 make_music.py out.wav      (needs numpy)"""
import sys, wave, numpy as np

SR, BPM = 44100, 72
BEAT = 60 / BPM
BARS = 16
LEN = int(BARS * 3 * BEAT * SR)
rng = np.random.default_rng(7)

def hz(name):
    n = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    acc = name[1:-1]; n += acc.count("#") - acc.count("b")
    return 440 * 2 ** ((n + 12 * (int(name[-1]) + 1) - 69) / 12)

L = np.zeros(LEN + SR * 4); R = np.zeros_like(L)
def put(sig, t, vol, pan=0.0):
    i = int(t * SR); sig = sig[: len(L) - i]
    L[i:i + len(sig)] += sig * vol * (1 - pan) ** 0.5
    R[i:i + len(sig)] += sig * vol * (1 + pan) ** 0.5

def musicbox(f, dur=2.2):
    t = np.arange(int(dur * SR)) / SR
    # tine: fundamental + octave + an inharmonic 'ping' partial, fast-decaying sparkle on top
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
         + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3.5)
         + 0.12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 9))
    return s * np.minimum(1, t / 0.004)

def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * d * t + rng.random() * 6) for f in freqs for d in (0.997, 1.003))
    env = np.minimum(1, t / 0.9) * np.minimum(1, (dur - t) / 0.9)   # slow, fluffy swell
    return s * env / (2 * len(freqs))

def bass(f, dur=BEAT * 2.6):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 1.4) * np.minimum(1, t / 0.03)

chords = ["F", "Dm", "Bb", "C", "F", "Am", "Bb", "C", "Dm", "Bb", "F", "C", "Bb", "C", "F", "F"]
tones = {"F": ["F3", "A3", "C4"], "Dm": ["D3", "F3", "A3"], "Bb": ["Bb2", "D3", "F3"],
         "C": ["C3", "E3", "G3"], "Am": ["A2", "C3", "E3"]}
melody = [  # (note or None, beats) per bar, 3 beats each
    [("A4", 1), ("C5", 1), ("F5", 1)], [("E5", 2), ("D5", 1)], [("D5", 1), ("F5", 1), ("D5", 1)], [("C5", 3)],
    [("A4", 1), ("C5", 1), ("F5", 1)], [("G5", 2), ("E5", 1)], [("F5", 1), ("D5", 1), ("Bb4", 1)], [("C5", 2), ("E5", 1)],
    [("F5", 1), ("A5", 1), ("F5", 1)], [("D5", 2), ("F5", 1)], [("C5", 1), ("A4", 1), ("C5", 1)], [("G4", 3)],
    [("D5", 1), ("F5", 1), ("Bb5", 1)], [("A5", 1), ("G5", 1), ("E5", 1)], [("F5", 3)],
    [(None, 1), ("A5", .5), ("C6", .5), ("F6", 1)],
]
assert all(abs(sum(b for _, b in bar) - 3) < 1e-9 for bar in melody)

for bar, (ch, notes) in enumerate(zip(chords, melody)):
    t0 = bar * 3 * BEAT
    c = tones[ch]
    put(pad([hz(n) for n in c] + [hz(c[0][:-1] + str(int(c[0][-1]) + 1))], 3 * BEAT + 0.9), t0, 0.10)
    put(bass(hz(c[0][:-1] + str(int(c[0][-1]) - (0 if int(c[0][-1]) < 3 else 1)))), t0, 0.22)
    for beat in (1, 2):                                   # gentle "pah-pah" of the waltz
        for k, n in enumerate(c[1:]):
            put(musicbox(hz(n[:-1] + str(int(n[-1]) + 1)), 1.2), t0 + beat * BEAT + k * 0.012, 0.07, -0.35 + 0.7 * k)
    t = t0
    for n, b in notes:
        if n:
            put(musicbox(hz(n)), t, 0.26, 0.15)
            put(musicbox(hz(n) * 2, 1.0), t + 0.008, 0.05, -0.2)   # shimmering octave ghost
        t += b * BEAT
    if bar in (7, 15):                                     # a soft sparkle at the end of each phrase
        for k, n in enumerate(["C6", "F6", "A6", "C7"]):
            put(musicbox(hz(n), 1.2), t0 + 2 * BEAT + k * 0.09, 0.05, -0.6 + 0.4 * k)

# Dreamy reverb: convolve with decaying stereo noise (2.4 s), mix 35%.
ir_t = np.arange(int(2.4 * SR)) / SR
def ir(): return rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.6) * 0.03
def conv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[: len(x)]
L, R = L + 0.35 * conv(L, ir()), R + 0.35 * conv(R, ir())

# Seamless loop: fold everything after the last bar back onto the start.
tail = len(L) - LEN
L[:tail] += L[LEN:]; R[:tail] += R[LEN:]
L, R = L[:LEN], R[:LEN]
# Gentle low cut (one-pole) so it stays soft on tablet speakers, then peak-normalize to -3 dBFS.
for x in (L, R):
    y = np.zeros_like(x); a = 0.995; prev_x = prev_y = 0.0
    for i in range(0, len(x)):
        prev_y = a * (prev_y + x[i] - prev_x); prev_x = x[i]; y[i] = prev_y
    x[:] = y
peak = max(np.abs(L).max(), np.abs(R).max())
st = (np.stack([L, R], 1) / peak * 10 ** (-3 / 20) * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print(f"wrote {sys.argv[1]}: {LEN / SR:.1f}s loop")
