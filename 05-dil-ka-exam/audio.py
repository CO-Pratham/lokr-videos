"""Places the voices one after another, writes their times to timeline.js (index.html draws from it) and mixes out/mix.wav.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" audio.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(HERE))
from sound import *

def tight(f, keep=.07):
    """Trim both ends and shorten every pause inside the line to `keep` seconds. Levels are evened out between speakers."""
    tmp = f"{OUT}/{f}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{HERE}/voices/{f}.mp3", "-af", f"atempo={1 if f == 'a0' else 1.15}", tmp], check=True)   # news pace, slow opening
    x = load(tmp); os.remove(tmp); w = SR // 100; n = len(x) // w
    loud = np.abs(x[:n * w]).reshape(n, w).max(1) > .012; on = np.flatnonzero(loud); k = int(keep * 100); out = []; gap = 0
    for i in range(max(0, on[0] - 2), min(n, on[-1] + 4)):
        gap = 0 if loud[i] else gap + 1
        if gap <= k: out.append(x[i * w:(i + 1) * w])
    x = np.concatenate(out); r = int(.015 * SR); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
    return x * .12 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))

# (line, gap after the previous line)
CUE = [("a0", .3), ("a1", .7), ("q1", .45), ("r1", .22), ("q2", .4), ("r2", .22), ("q3", .4), ("r3", .3), ("l1", .55), ("s1", .4), ("s2", .3), ("s3", .35), ("w1", .5), ("w2", .2), ("e1", .5), ("e2", .75)]
T, ENV, clips, end = {}, {}, {}, 0
for k, gap in CUE:
    x = tight(k); t = end + gap; clips[k] = x; T[k] = [round(t, 3), round(t + len(x) / SR, 3)]; end = T[k][1]
    m = len(x) // 1600; ENV[k] = [round(float(v), 2) for v in np.minimum(1, np.abs(x[:m * 1600]).reshape(m, 1600).mean(1) / .13)]
TOTAL = round((end + 1.6) * 30) / 30; N = int(SR * TOTAL)
open(HERE + "/timeline.js", "w").write(f"// written by audio.py\nconst T={json.dumps(T)},ENV={json.dumps(ENV)};window.DUR={TOTAL};\n")
print(TOTAL, T)
vox = np.zeros(N)
for k, x in clips.items(): put(vox, x, T[k][0])
vox = np.tanh(vox * 1.6); vox *= .7 / np.abs(vox).max()

# No drums: a ticking exam hall, then sneaky plucked strings for the questions and a bright tune once Lokr appears.
fx = np.zeros(N); at = lambda k, f=0: T[k][0] + f * (T[k][1] - T[k][0]); g = lambda k: T[k][0]
air = lambda t, v=.7, d=.4: put(fx, whoosh(d), max(0, t - d * .75), v)
tick = lambda t, v=.3: put(fx, tone(2600, 2500, .03, 120) + .5 * tone(5200, 5100, .03, 160), t, v)
ding = lambda t, fs, v=.2: [put(fx, tone(f, f, .8, 5), t + i * .06, v) for i, f in enumerate(fs)]
def bell(a, d, v):                                      # electric school bell
    for t in np.arange(a, a + d, .055): put(fx, tone(1850, 1850, .16, 22) + .6 * tone(2790, 2790, .16, 28) + .4 * tone(4100, 4100, .16, 40), t, v)
def pen(t, d, v): n = int(d * SR); x = np.arange(n) / SR; put(fx, np.diff(rng.normal(size=n + 1)) * np.abs(np.sin(2 * np.pi * 7 * x)) * np.sin(np.pi * x / d), t, v)
[tick(t, .36 if i % 2 else .24) for i, t in enumerate(np.arange(.05, g("a1") - .6, .5))]
bell(g("a1") - .58, .5, .2); bell(g("e1") - .4, .36, .16)
for q, r in (("q1", "r1"), ("q2", "r2"), ("q3", "r3")): air(g(q) - .05); [tick(t, .2) for t in np.arange(g(q), T[q][1], .25)]; pen(g(r) + .1, .4, .2)
for k in ("l1", "s1", "w1", "e2"): air(g(k) - .05)
put(fx, whoosh(.2), at("a1", .62), .8)
for f in (.3, .46, .8): ding(at("l1", f), (1480, 1976), .15)
for k in ("s1", "s2"): put(fx, tone(1000, 1500, .08, 30), T[k][1] + .06, .6)
ding(at("s3", .5), (1319, 1661, 1976, 2637), .28); ding(at("w1", .4), (988, 1245), .2)
for f in (.42, .52, .62): put(fx, tone(700, 1000, .08, 30), at("e1", f), .5)

jm.PROG.update({0: 48, 1: 44, 2: 46, 3: 43, 4: 89, 5: 8, 6: 49, 7: 45}); STR, TREM, HARP, BASS, PAD, CEL, SLOW, PLUCK = range(8); s = jm.Song()
def hold(ch, a, b, ps, v): [s.note(ch, a, p, b - a, v) for p in ps]
def creep(a, b, v=70):
    hold(BASS, a, b, (26, 38), v + 14); hold(PAD, a, b, (50,), v)
    for i, t in enumerate(np.arange(a, b, 1.2)): hold(TREM, t, min(b, t + 1.3), ((62, 63), (62, 65), (61, 62))[i % 3], v)
    for i, t in enumerate(np.arange(a + .3, b, .6)): s.note(CEL, t, (86, 85, 81, 80)[i % 4], .5, v)
def sneak(a, b, v=80, step=.21):
    """Tiptoe strings in D minor: a quiet student looking for the answer."""
    for i, t in enumerate(np.arange(a, b - .05, step)):
        r = (38, 38, 43, 45)[i // 8 % 4]
        if i % 2 == 0: s.note(PLUCK, t, r + (12 if i % 4 == 0 else 19), .25, v)
        else: s.note(PLUCK, t, r + (27, 31, 27, 32)[i // 2 % 4], .15, v - 18)
        if i % 8 in (0, 3, 6): s.note(CEL, t, (74, 77, 80, 81, 80, 77)[(i // 2) % 6] + 12, .3, v - 12)
        if i % 16 == 0: hold(TREM, t, min(b, t + step * 16), (62, 65), 46)
TUNE = (74, 78, 81, 86, 85, 81, 78, 81, 83, 79, 83, 86, 88, 85, 81, 85)
def jingle(a, b, v=78, step=.18):
    for i, t in enumerate(np.arange(a, b - .05, step)):
        bar = i // 16 % 4; c = jm.CHORDS[bar]; s.note(CEL, t, TUNE[(i + bar * 4) % 16], step * 1.5, v + 8 if i % 2 == 0 else v - 14)
        if i % 4 == 0: s.note(PLUCK, t, jm.ROOTS[bar] + (12 if i % 8 == 0 else 19), .3, v)
        if i % 4 == 2: [s.note(PLUCK, t, p, .2, v - 14) for p in c]
        s.note(HARP, t, c[i % 3] + 12, .4, v - 6)
        if i % 16 == 0: hold(SLOW, t, min(b, t + step * 16), c, v - 16)
creep(0, g("a1") - .6); sneak(g("a1"), g("l1") - .2); jingle(g("l1") - .1, g("e1") - .45, 82); jingle(g("e1"), TOTAL - .5, 84)
mus = jm._synth(s, TOTAL, OUT, "bed"); mus *= .55 / np.abs(mus).max(); mus[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))
mixdown(vox, mus, fx, OUT)
