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

# (line, gap after the previous line). x1-x3 shout over each other.
CUE = [("a0", .35), ("a1", .3), ("r1", .34), ("c1", .3), ("c2", .14), ("r3", .3), ("d1", .4), ("dA", .14), ("dB", .08), ("dC", .08), ("x1", .06), ("x2", None), ("x3", None),
       ("d2", .02), ("d3", .45), ("v1", 1.2), ("v2", 2.15), ("v3", .14), ("l1", .8), ("l2", .4), ("l3", .3), ("s1", .4), ("s2", .42), ("s3", .38), ("s4", .5), ("w1", .5), ("w2", .2), ("e1", .4), ("e2", .3)]
T, ENV, clips, end = {}, {}, {}, 0
for k, gap in CUE:
    x = tight(k)
    if k == "x3": x = x[:int(1.3 * SR)]
    t = end + gap if gap is not None else T["x1"][0] + (.15 if k == "x2" else .35)
    clips[k] = x; T[k] = [round(t, 3), round(t + len(x) / SR, 3)]; end = max(end, T[k][1])
    m = len(x) // 1600; ENV[k] = [round(float(v), 2) for v in np.minimum(1, np.abs(x[:m * 1600]).reshape(m, 1600).mean(1) / .13)]
TOTAL = round((end + 1.5) * 30) / 30; N = int(SR * TOTAL)
open(HERE + "/timeline.js", "w").write(f"// written by audio.py\nconst T={json.dumps(T)},ENV={json.dumps(ENV)};window.DUR={TOTAL};\n")
print(TOTAL, T)
vox = np.zeros(N)
for k, x in clips.items(): put(vox, x, T[k][0], .62 if k in ("x1", "x2", "x3") else 1)
vox = np.tanh(vox * 1.6); vox *= .7 / np.abs(vox).max()

# No drums anywhere: effects are air, glass and a clock; tension comes from the strings.
ABC = (.48, .59, .77); TURN = T["v1"][1] + 1.2
fx = np.zeros(N); at = lambda k, f=0: T[k][0] + f * (T[k][1] - T[k][0])
air = lambda t, g=.8, d=.4: put(fx, whoosh(d), max(0, t - d * .75), g)
tick = lambda t, g=.3: put(fx, tone(2600, 2500, .03, 120) + .5 * tone(5200, 5100, .03, 160), t, g)
ding = lambda t, fs, g=.2: [put(fx, tone(f, f, .8, 5), t + i * .06, g) for i, f in enumerate(fs)]
def swell(a, b, g): n = int((b - a) * SR); x = np.convolve(rng.normal(size=n), np.ones(6) / 6, "same"); put(fx, x * np.linspace(0, 1, n) ** 3, a, g)   # reversed-cymbal style rise, cut dead
def ticks(a, b, step=.5): [tick(t, .34 if i % 2 else .24) for i, t in enumerate(np.arange(a, b, step))]
ticks(.05, T["a1"][0] - .1); swell(T["a1"][0] - .9, T["a1"][0] - .02, .7)
for k in ("r1", "c1", "r3", "d1", "s1", "w1", "e1", "e2"): air(T[k][0])
for k in ("dA", "dB", "dC", "w2"): air(T[k][0], .5, .25)
swell(T["x1"][0], T["d2"][0] - .02, .8)
for i in range(4): put(fx, tone(4300, 4300, .05, 40), T["d2"][1] + .1 + i * .1, .12)      # crickets after the shouting stops
ticks(T["d3"][0], T["d3"][1]); ticks(T["d3"][1] + .1, T["v1"][0] - .1, .18)               # the clock runs faster through 3, 2, 1
for f in ABC: ding(at("d3", f), (1175,), .22)
put(fx, tone(900, 240, .22, 14), T["c1"][1] - .12, .5); ding(T["c1"][1] - .05, (1760, 1480), .16)      # the fresher meets the pole
swell(T["v1"][0] - .35, T["v1"][0], .6); ticks(T["v1"][1] + .1, TURN, .3)
for i in (0, .42, .84): put(fx, tone(3300, 3250, .12, 30) + .6 * tone(4900, 4880, .12, 34), T["v1"][1] + .25 + i, .22)      # spoon on glass
hum = np.arange(int((T["l1"][0] - .2 - T["v3"][0] + .06) * SR)) / SR; put(fx, np.sin(2 * np.pi * 1000 * hum), T["v3"][0] - .06, .07)      # test-card tone
ticks(T["l1"][0], T["l3"][0] - .1); swell(T["l1"][1] - .3, T["l2"][0], .5); ding(T["l3"][0], (740, 988, 1245))
for f in (.27, .42, .6): air(at("l3", f), .6, .25)
for k in ("s1", "s2", "s3"): put(fx, tone(1000, 1500, .08, 30), T[k][1] + .08, .6)
ding(T["s4"][0], (740, 988, 1245, 1480), .24); ding(at("w1", .5), (988, 1245, 1480)); put(fx, tone(1000, 1500, .08, 30), T["e2"][0] + 2.5, .5)

jm.PROG.update({0: 48, 1: 44, 2: 46, 3: 43, 4: 89, 5: 8, 6: 49}); STR, TREM, HARP, BASS, PAD, CEL, SLOW = range(7); s = jm.Song()
def hold(ch, a, b, ps, v): [s.note(ch, a, p, b - a, v) for p in ps]
def creep(a, b, v=62):
    """Suspense: low D drone, a semitone rubbing against it in shivering strings, a lonely celesta."""
    hold(BASS, a, b, (26, 38), v + 14); hold(PAD, a, b, (50,), v)
    for i, t in enumerate(np.arange(a, b, 1.2)): hold(TREM, t, min(b, t + 1.3), ((62, 63), (62, 65), (61, 62), (62, 68))[i % 4], v)
    for i, t in enumerate(np.arange(a + .3, b, .6)): s.note(CEL, t, (86, 85, 81, 80, 86, 87, 81, 80)[i % 8], .5, v)
def chase(a, b, v=74, step=.15):
    """Running short strings in D minor over held basses: urgent, still no drums."""
    for i, t in enumerate(np.arange(a, b - .05, step)): s.note(STR, t, (50, 50, 46, 45)[i // 16 % 4] + (12, 15, 12, 19, 12, 20, 19, 15)[i % 8], step * .75, v + (14 if i % 4 == 0 else 0))
    for i, t in enumerate(np.arange(a, b, step * 16)): e = min(b, t + step * 16); hold(BASS, t, e, ((38, 26), (38, 26), (34,), (33,))[i % 4], v); hold(TREM, t, e, ((62, 65), (65, 69), (62, 65), (61, 64))[i % 4], v - 18)
def climb(a, b):
    n = 14                                              # every step a semitone higher and louder, then cut
    for i in range(n): t = a + (b - a) * i / n; hold(TREM, t, t + (b - a) / n, (62 + i, 68 + i), 60 + 4 * i); hold(STR, t, t + (b - a) / n, (50 + i,), 55 + 4 * i)
def light(a, b, v=70):
    """Relief: warm D major, harp rolling, once Lokr is named."""
    for i, t in enumerate(np.arange(a, b, 1.6)): e = min(b, t + 1.6); c = jm.CHORDS[i % 4]; hold(SLOW, t, e, c, v - 8); hold(BASS, t, e, (jm.ROOTS[i % 4],), v)
    for i, t in enumerate(np.arange(a, b - .05, .2)): c = jm.CHORDS[i // 8 % 4]; s.note(HARP, t, (c[0], c[1], c[2], c[0] + 12, c[1] + 12, c[0] + 12, c[2], c[1])[i % 8] + 12, .5, v + 10)
g = lambda k: T[k][0]
creep(0, g("a1") - .05, 70); hold(STR, g("a1"), g("a1") + .9, (50, 57, 62, 65, 68), 112); hold(TREM, g("a1"), g("r1") - .1, (62, 68, 74), 96)
chase(g("r1") - .1, g("d1") - .1); creep(g("d1") - .1, g("dA") - .05); chase(g("dA") - .05, g("x1"), 78, .13); climb(g("x1"), g("d2"))
creep(g("d3") - .1, g("v1") - .05, 60); creep(g("v1") - .05, TURN, 74); hold(STR, TURN, TURN + .8, (50, 56, 62, 68, 69, 75), 118); hold(TREM, TURN, g("v2"), (62, 68, 75), 100)
creep(g("l1") - .1, g("l3") - .05, 60); light(g("l3"), TOTAL - .5, 74)
mus = jm._synth(s, TOTAL, OUT, "bed"); mus *= .55 / np.abs(mus).max()
i, j = int(g("d2") * SR), int((g("d3") - .1) * SR); mus[i:j] *= np.maximum(.04, np.exp(-np.arange(j - i) / SR * 25))       # dead silence on "shaant"
mus[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))
mixdown(vox, mus, fx, OUT)
