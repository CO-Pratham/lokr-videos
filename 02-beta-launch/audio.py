"""Mixes voice, SFX and music into out/mix.wav. Times match S and HERO in index.html.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" audio.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(HERE))
from sound import *
O = 1.75; TOTAL = 27.75; N = int(SR * TOTAL)
vox = place(HERE, [("a1", .13, 2.3, .2), ("b1", .17, 1.35, 3.05), ("b2", .16, 1.35, 4.85), ("b3", .17, 1.35, 6.65), ("b4", .14, 1.2, 8.45), ("b5", .16, 1.25, 10.25),
    ("a5", .14, 1.0, 10.45 + O), ("a5", 1.75, 2.8, 11.4 + O), ("a5", 3.5, 5.3, 12.45 + O), ("a6", .14, 1.5, 14.5 + O), ("a6", 2.32, 3.82, 16.0 + O),
    ("w1", .15, 1.5, 19.35), ("w1", 2.21, 4.2, 20.95), ("a7", .15, .95, 24.05), ("a7", 1.74, 2.8, 24.95)], N)
fx = np.zeros(N); noise = lambda d: rng.normal(size=int(d * SR))
slam = lambda t, g=1: (put(fx, tone(170, 45, .35, 11), t, .9 * g), put(fx, noise(.12) * env(int(.12 * SR), d=45), t, .35 * g))
def riser(a, b, g): n = int((b - a) * SR); put(fx, (np.sin(2 * np.pi * np.cumsum(np.linspace(120, 900, n)) / SR) * .5 + noise((b - a))[:n] * .4) * np.linspace(0, 1, n) ** 2, a, g)
for t in (.02, 1.38): slam(t, .7)
for t in np.arange(1.45, 2.05, .09): put(fx, tone(2100, 1500, .05, 70), t, .3)         # shackle rattles
riser(1.9, 2.75, .6); put(fx, whoosh(.7), 2.35, 1); slam(2.8)                            # dive through the keyhole
for t in (3.0, 4.8, 6.6, 8.4, 10.2, 10.25 + O, 11.3 + O, 12.35 + O): put(fx, whoosh(.3), t - .22, .8); slam(t)
scr = noise(.4); put(fx, np.convolve(scr, [1, -1], "same") * (np.sin(np.arange(len(scr)) / SR * 2 * np.pi * 9) ** 2), 10.55 + O, .3)   # marker
for t in (11.62 + O, 11.78 + O): put(fx, whoosh(.14), t, 1); put(fx, tone(420, 160, .12, 25), t + .05, .5)   # the X
d = np.arange(int(1.35 * SR)) / SR; put(fx, (np.sign(np.sin(2 * np.pi * 95 * d)) * .3 + noise(1.35)[:len(d)] * .4) * (.6 + .4 * np.sin(2 * np.pi * 31 * d)) * np.minimum(1, (1.35 - d) / .1), 12.6 + O, .28)   # shredder
riser(13.6 + O, 14.3 + O, .7); slam(14.32 + O, 1.3); put(fx, tone(2400, 1200, .12, 30), 14.64 + O, .6)   # burst, shackle clicks open
for j in range(4): put(fx, tone(420 + 120 * j, 300 + 120 * j, .14, 18), 14.55 + O + j * .09, .55)   # B E T A
slam(15.15 + O); slam(16.0 + O); [put(fx, tone(f, f, .7, 6), 16.05 + O, .22) for f in (880, 1109, 1319)]
for t in (23.55, 23.95, 24.07, 24.25, 24.37, 25.35): put(fx, tone(700, 1100, .07, 32), t, .3)
put(fx, whoosh(), 23.35, .7); put(fx, tone(1000, 1500, .08, 30), 26.0, .6); [put(fx, tone(f, f, .8, 5), 26.1, .18) for f in (740, 1109, 1480)]

# auto: engine putter under the city ride, revving between stops; two horn toots
e = np.arange(int(9.1 * SR)) / SR; rev = 1 + .5 * sum(np.exp(-((e + 2.9 - a) / .2) ** 2) for a in (4.65, 6.45, 8.25, 10.05))
put(fx, np.sign(np.sin(2 * np.pi * np.cumsum(38 * rev) / SR)) * np.exp(-((np.cumsum(19 * rev) / SR) % 1) * 5) * rev, 2.9, .13)
for t in (3.6, 3.78, 9.95): put(fx, tone(480, 470, .13, 6) + tone(600, 590, .13, 6), t, .22)
put(fx, whoosh(), 19.0, .8); put(fx, tone(900, 1300, .08, 30), 22.15, .6); [put(fx, tone(f, f, .6, 6), 22.4 + i * .07, .22) for i, f in enumerate((660, 880, 1109))]   # waitlist joined

s = jm.Song(); groove(s, 0, 1.9, False); groove(s, 3.0, 13.6 + O, True); groove(s, 14.32 + O, 27.4, True)
for i, t in enumerate(jm._beats(14.32 + O, 27.2, jm.BEAT / 2)): s.note(8, t, MEL[i % 8] + 12, jm.BEAT * .4, 88)   # brighter once the beta drops
mus = jm._synth(s, TOTAL, OUT, "bed"); mus *= .5 / np.abs(mus).max(); mus[int((13.7 + O) * SR):int((14.3 + O) * SR)] *= .1
mixdown(vox, mus, fx, OUT)
