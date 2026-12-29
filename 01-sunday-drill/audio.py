"""Mixes voice, SFX and an original music bed into out/mix.wav. Times match T and the events in index.html.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" audio.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(HERE))
from sound import *
TOTAL = 26.5; N = int(SR * TOTAL)

VO = [("v1", .15, 1.2, .35), ("v1", 1.97, 2.8, 1.5), ("v2", .13, 1.75, 2.6), ("v2", 2.46, 5.25, 4.3),
      ("v3", .14, 1.9, 7.3), ("v3", 2.62, 3.4, 9.2), ("v3", 4.09, 5.05, 10.0), ("v4", .13, 2.8, 11.9), ("v4", 3.57, 4.5, 14.65),
      ("v5", .14, 1.8, 19.8), ("v5", 2.48, 3.3, 21.5), ("v6", .14, .85, 22.7), ("v7", .15, .95, 23.5), ("v7", 1.74, 2.8, 24.35)]
vox = place(HERE, VO, N)

fx = np.zeros(N)
def drill(a, b, g):                                    # hammer drill: motor buzz chopped by percussion
    t = np.arange(int((b - a) * SR)) / SR; ph = 2 * np.pi * 118 * t + 1.5 * np.sin(2 * np.pi * 3 * t)
    x = (.5 * np.sign(np.sin(ph)) + .35 * np.sin(3.01 * ph) + .5 * rng.normal(size=len(t))) * (.45 + .55 * (np.sin(2 * np.pi * 27 * t) > 0))
    x = np.convolve(x, np.ones(9) / 9, "same"); e = np.minimum(1, np.minimum(t / .02, (b - a - t) / .06)); put(fx, x * e, a, g)
drill(0, .42, .8); drill(.42, 2.5, .3)                 # loud, then ducks under the voice
wall = np.zeros(N); keep = fx; fx = wall; drill(2.5, 7.1, .3); fx = keep   # same drill through a wall
fx += np.convolve(wall, np.ones(110) / 110, "same") * 1.6
key = lambda: tone(1500 + rng.uniform(-200, 200), 700, .035, 90) + .4 * rng.normal(size=int(.035 * SR)) * env(int(.035 * SR), d=160)
for a, b, n in ((2.75, 4.25, 18), (9.2, 11.0, 21)):
    for t in np.linspace(a, b, n): put(fx, key(), t + rng.uniform(-.015, .015), .16)
for t in np.linspace(5.95, 6.85, 18): put(fx, tone(500, 350, .04, 60), t, .22)     # backspace
for t in (2.4, 8.75, 11.45, 14.7, 19.55, 21.35): put(fx, whoosh(), t, .55)
put(fx, tone(180, 60, .4, 9), 7.2, .7); put(fx, tone(300, 900, .16, 12), 7.25, .35)  # mascot lands
put(fx, tone(900, 1300, .08, 30), 11.3, .4); put(fx, tone(150, 70, .25, 16), 11.75, .7)  # post, pinned
for t, f in ((15.5, 660), (17.0, 880)): put(fx, tone(f, f, .4, 9) + .6 * tone(f * 1.5, f * 1.5, .4, 9), t, .3)
put(fx, tone(180, 520, .3, 7) * (1 + .5 * np.sin(np.arange(int(.3 * SR)) / SR * 2 * np.pi * 22)), 17.75, .35)  # boing
for i, t in enumerate(np.linspace(19.8, 21.35, 13)): put(fx, tone(1200 if i % 2 else 900, 800, .03, 100), t, .25)  # clock
put(fx, tone(200, 60, .5, 8), 22.6, .8); drill(26.0, 26.5, .55)                      # drill again: joins the loop

# music: own plucky groove (pizz bass, marimba, claps), not the Jebyatri theme
s = jm.Song()
groove(s, 2.5, 7.0, False); groove(s, 7.2, 17.0, True); groove(s, 17.75, 19.6, True); groove(s, 19.8, 21.4, False); groove(s, 22.6, 25.8, True)
mus = jm._synth(s, TOTAL, OUT, "bed"); mus *= .5 / np.abs(mus).max()
for a, b in ((17.0, 17.7), (21.45, 22.55), (25.95, 26.5)): mus[int(a * SR):int(b * SR)] *= .08   # breath before each payoff

mixdown(vox, mus, fx, OUT)
