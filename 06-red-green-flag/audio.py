"""Places the voices one after another, writes their times to timeline.js (index.html draws from it) and mixes out/mix.wav.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" audio.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(HERE))
from sound import *

def tight(f, keep=.07):
    """Trim both ends and shorten every pause inside the line to `keep` seconds. Levels are evened out between speakers."""
    tmp = f"{OUT}/{f}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{HERE}/voices/{f}.mp3", "-af", "atempo=1.12", tmp], check=True)
    x = load(tmp); os.remove(tmp); w = SR // 100; n = len(x) // w
    loud = np.abs(x[:n * w]).reshape(n, w).max(1) > .012; on = np.flatnonzero(loud); k = int(keep * 100); out = []; gap = 0
    for i in range(max(0, on[0] - 2), min(n, on[-1] + 4)):
        gap = 0 if loud[i] else gap + 1
        if gap <= k: out.append(x[i * w:(i + 1) * w])
    x = np.concatenate(out); r = int(.015 * SR); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
    return x * .12 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))

# (line, gap after the previous line)
CUE = [("h0", .15), ("h1", .12), ("f1", .45), ("v1", .5), ("f2", .5), ("v2", .5), ("f3", .5), ("v3", .5), ("c1", .55), ("l1", .35), ("e1", .5)]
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

fx = np.zeros(N); at = lambda k, f=0: T[k][0] + f * (T[k][1] - T[k][0]); g = lambda k: T[k][0]
air = lambda t, v=.7, d=.4: put(fx, whoosh(d), max(0, t - d * .75), v)
ding = lambda t, fs, v=.2: [put(fx, tone(f, f, .8, 5), t + i * .06, v) for i, f in enumerate(fs)]
def thud(t, v=.9): put(fx, tone(120, 45, .35, 9), t, v); put(fx, np.diff(rng.normal(size=int(.12 * SR) + 1)) * env(int(.12 * SR), d=30), t, .5)
for k in ("f1", "f2", "f3", "c1", "e1"): air(g(k) - .03)
for k in ("v1", "v3"): thud(g(k) - .02)                  # red verdicts: stamp
ding(g("v2") - .02, (1319, 1661, 1976), .26)             # green verdict: bright ding
for k in ("v1", "v2", "v3"): put(fx, whoosh(.2), g(k) - .2, .6)
for f in (.3, .5, .7): ding(at("l1", f), (1480, 1976), .12)
ding(g("e1") + .3, (1319, 1661, 1976, 2637), .22)

s = jm.Song(); groove(s, 0, g("l1") - .1, False); groove(s, g("l1") - .1, TOTAL - .4, True)
mus = jm._synth(s, TOTAL, OUT, "bed"); mus *= .55 / np.abs(mus).max(); mus[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))
mixdown(vox, mus, fx, OUT)
