"""Shared by every reel audio.py: loading, SFX synths, music groove, voice placement and final mix."""
import os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.expanduser("~/Desktop/AI Video/series/jebyatri/engine"))
import jmusic as jm                                    # reused: MIDI writer + fluidsynth soundfont
SR = jm.SR; rng = np.random.default_rng(1)

def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def put(buf, x, t, g=1.0):
    i = int(t * SR); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x * g
def env(n, a=.004, d=8): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-d * t)
def tone(f0, f1, dur, d=8): f = np.linspace(f0, f1, int(dur * SR)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(f), d=d)
def whoosh(dur=.35): n = int(dur * SR); x = np.convolve(rng.normal(size=n), np.ones(12) / 12, "same"); return x * np.sin(np.pi * np.arange(n) / n) ** 2

def place(here, VO, N):
    """VO rows: (file, from, to, place at). Splits long TTS pauses so each phrase lands on its picture."""
    vox = np.zeros(N); end = 0
    for f, a, b, t in VO:
        assert t >= end - .15, f"voice overlap at {t}"; end = t + b - a
        x = load(f"{here}/voices/{f}.mp3")[int(a * SR):int(b * SR)]; k = int(.03 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
        put(vox, x, t)
    return vox * .7 / np.abs(vox).max()

jm.PROG[8] = 12; B = jm.BEAT; MEL = [74, 78, 81, 78, 83, 81, 78, 74]
def groove(s, a, b, full):
    for i, t in enumerate(jm._beats(a, b, B / 2)):
        bar = i // 8 % 4; r = jm.ROOTS[bar] + 12
        if i % 8 in (0, 3, 4, 6): s.note(jm.PIZZ, t, r + (0, 0, 0, 7, 12, 0, 7, 0)[i % 8], B * .4, 95)
        if not full: continue
        if i % 2: [s.note(8, t, p, B * .3, 62) for p in jm.CHORDS[bar]]
        if i % 8 in (0, 1, 3, 5, 6): s.note(8, t, jm.CHORDS[bar][i % 3] + 12, B * .4, 92)
        s.note(jm.DRUM, t, jm.SHAKER, .1, 60 if i % 2 else 45)
        if i % 4 == 0: s.note(jm.DRUM, t, jm.KICK, .2, 105)
        if i % 4 == 2: s.note(jm.DRUM, t, jm.CLAP, .2, 85)

def mixdown(vox, mus, fx, OUT):
    lvl = np.convolve(np.abs(vox), np.ones(4800) / 4800, "same"); duck = 1 - .6 * np.clip(lvl / .04, 0, 1)
    mix = vox * 1.25 + mus * .75 * duck + fx * .42 * (.45 + .55 * duck); mix *= .9 / np.abs(mix).max()
    with wave.open(OUT + "/raw.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + "/raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.6dB", "-ar", str(SR), "-ac", "2", OUT + "/mix.wav"], check=True); os.remove(OUT + "/raw.wav")
