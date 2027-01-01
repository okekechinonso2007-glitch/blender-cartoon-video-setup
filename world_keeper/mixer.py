"""Scary sound effects and simple background beds, all made from scratch (free to use), and the final mix.

The owner's own effects: put them in the story's sounds/ folder. roar.mp3 replaces the built-in roar; a new name
(bell.mp3) can be used in a scene's effects as bell@1.2.
"""
import glob, os
import numpy as np
from voice import samples

SR = 44100
BUILT_IN = 'hit bighit hush wind growl roar breath swipe crash shot fire scratch heart thunder rain creak knock whisper water bell'.split()
X = lambda d: np.arange(max(1, int(d * SR))) / SR
r = np.random.default_rng(5)


def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f * np.exp(-(q / hi) ** 4) * (1 - np.exp(-(q / lo) ** 4)), len(x))
def noise(d, lo, hi): x = band(r.normal(0, 1, max(8, int(d * SR))), lo, hi); return x / (np.abs(x).max() + 1e-9)
def thud(f=40, d=1.3):
    x = X(d); s = np.sin(2 * np.pi * (f * x + 8 * (1 - np.exp(-x * 12)))) * np.exp(-x * 3); return s + .9 * np.tanh(6 * s) * np.exp(-x * 8)   # the second part is heard on a phone
def growl(d, f0=58):
    x = X(d); f = f0 * (1 + .10 * np.sin(x * 9) + .05 * np.sin(x * 31)) * (1 - .25 * x / d); ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph + k) / k ** .8 for k in range(1, 15)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 27 * x + 3 * np.sin(x * 11)))); n = noise(d, 120, 900); s = s + 2.2 * n[:len(s)]
    s = band(np.tanh(s * .9), 45, 1500); return s / np.abs(s).max() * np.sin(np.pi * np.clip(x / d, 0, 1)) ** .6


def effect(put, k, t, left):
    """One effect at time t. left = seconds until the scene ends."""
    if k in ('hit', 'bighit'): p = 1 + (k == 'bighit'); put(t, thud(46), .6 + .1 * p); [put(t, np.sin(2 * np.pi * f * X(1.2)) * np.exp(-X(1.2) * 3), .09 * p) for f in (311, 330, 466, 494)]
    elif k == 'wind': x = X(left); put(t, noise(left, 250, 900)[:len(x)] * np.sin(np.pi * x / left) * (.6 + .4 * np.sin(x * 2.1)), .17)
    elif k == 'growl': put(t, growl(1.7, 52), .36)
    elif k == 'roar': put(t, growl(1.9, 92), .85); put(t, noise(1.5, 300, 2600) * np.exp(-X(1.5) * 2.2), .30); put(t, thud(38), .6)
    elif k == 'breath':
        for j in range(2): put(t + j * 1.35, noise(.75, 160, 1100) * np.sin(np.pi * X(.75) / .75) ** 1.5, .42); put(t + j * 1.35, growl(.75, 44), .16)
    elif k == 'swipe': put(t, noise(.35, 600, 5000) * np.exp(-((X(.35) - .09) / .06) ** 2), .5)
    elif k == 'crash':
        put(t, thud(60, .8), .9); put(t, noise(.5, 500, 7000) * np.exp(-X(.5) * 12), .9)
        for j in range(26): f = r.uniform(1400, 5200); put(t + r.exponential(.16), np.sin(2 * np.pi * f * X(.14)) * np.exp(-X(.14) * 45), r.uniform(.04, .16))
    elif k == 'shot': put(t, noise(.9, 60, 7000) * np.exp(-X(.9) * 16), 1.5); put(t, thud(55, 1.2), 1.0); [put(t + d, noise(.8, 150, 1400) * np.exp(-X(.8) * 6), v) for d, v in ((.28, .22), (.62, .12))]
    elif k == 'fire': [put(t + r.uniform(0, max(.1, left - .1)), noise(.03, 900, 6000) * np.exp(-X(.03) * 130), r.uniform(.1, .4)) for _ in range(int(16 * left))]; put(t, noise(left, 80, 500), .10)
    elif k == 'scratch': [put(t + .06 + 1.6 * (j / 20) ** .9, noise(.07, 1500, 6000) * np.sin(np.pi * X(.07) / .07), .20) for j in range(20)]
    elif k == 'heart':
        b = 0
        while b < left - .3: put(t + b, thud(50, .28) * np.exp(-X(.28) * 9), .62); put(t + b + .2, thud(44, .28) * np.exp(-X(.28) * 11), .42); b += .72
    elif k == 'thunder': put(t, noise(2.6, 40, 500) * np.exp(-X(2.6) * 1.3) * (.6 + .4 * np.sin(X(2.6) * 23)), 1.0); put(t, thud(36, 1.6), .7)
    elif k == 'rain': put(t, noise(left, 900, 8000) * (.9 + .1 * np.sin(X(left) * 3)), .11); [put(t + r.uniform(0, left), noise(.02, 1500, 6000) * np.exp(-X(.02) * 200), .18) for _ in range(int(20 * left))]
    elif k == 'creak': x = X(1.2); f = 210 + 160 * np.sin(x * 2.4) + 30 * np.sin(x * 17); put(t, band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (r.random(len(x)) > .3), 300, 2600) * np.sin(np.pi * x / 1.2), .30)
    elif k == 'knock': [put(t + j * .38, thud(95, .3) * np.exp(-X(.3) * 14) + .4 * noise(.3, 300, 1800) * np.exp(-X(.3) * 50), .9) for j in range(3)]
    elif k == 'whisper': x = X(left); put(t, noise(left, 1800, 6500)[:len(x)] * np.clip(np.sin(x * 19) * np.sin(x * 7.3) + .2, 0, 1) * np.sin(np.pi * x / left), .22)
    elif k == 'water': x = X(left); put(t, noise(left, 120, 1300)[:len(x)] * (.6 + .4 * np.sin(x * 1.7)) * np.sin(np.pi * x / left), .25)
    elif k == 'bell': x = X(3.2); put(t, sum(np.sin(2 * np.pi * 220 * m * x) * np.exp(-x * d) * v for m, d, v in ((1, 1, 1), (2.01, 1.6, .6), (2.76, 2.1, .5), (5.4, 4, .25))), .22)


def bed(mood, n, dread):
    """Background music made here, for when the owner has none. Moods: dread, sorrow, chase."""
    tt = np.arange(n) / SR; out = np.zeros(n)
    def put(t, s, v): i = int(t * SR); s = s[:max(0, n - i)]; out[i:i + len(s)] += s * v
    if mood == 'none': return out
    k = {'dread': 1, 'sorrow': .55, 'chase': .7}[mood]
    out += k * dread * (.075 * np.sin(2 * np.pi * 43.6 * tt) + .065 * np.sin(2 * np.pi * 46.3 * tt) + .045 * np.sin(2 * np.pi * 65.4 * tt + 2 * np.sin(tt * .7)))
    out += k * dread * .085 * sum(np.sin(2 * np.pi * f * tt + 1.5 * np.sin(tt * .5 + f)) / j for j, f in enumerate((174.6, 185, 233.1, 349.2) if mood != 'sorrow' else (174.6, 207.7, 261.6, 349.2), 1))
    out += k * .26 * dread * noise(n / SR + .01, 150, 600)[:n] * (.7 + .3 * np.sin(tt * .9)) * (.4 if mood == 'sorrow' else 1)
    if mood == 'dread': out += .020 * dread ** 3 * sum(np.sin(2 * np.pi * f * (1 + .004 * np.sin(tt * 5 + f)) * tt) for f in (523, 554, 587))
    if mood == 'sorrow':                                                        # a few lonely notes in a big empty room
        notes, t, i = (349.2, 415.3, 523.3, 392, 349.2, 311.1, 261.6, 277.2), .4, 0
        while t < n / SR: x = X(3.2); f = notes[i % 8]; s = (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x) * np.exp(-x * 3)) * np.exp(-x * 1.5); [put(t + d, s, .13 * v) for d, v in ((0, 1), (.31, .35), (.67, .2))]; t += (1.5, 1.5, 3, 1.5, 1.5, 3, 3, 4.5)[i % 8]; i += 1
    if mood == 'chase':
        t, i = 0, 0
        while t < n / SR: put(t, thud(52, .35) * np.exp(-X(.35) * 8), .32 if i % 4 else .55); i += 1; t += .31
    return out


def level(x, db):
    v = np.sqrt((x ** 2).mean() + 1e-12) if len(x) else 1; return x * 10 ** (db / 20) / v


def own_sounds(ff, folder):
    return {os.path.splitext(os.path.basename(f))[0].lower(): level(samples(ff, f, SR) / 32768, -19) for f in glob.glob(os.path.join(folder, 'sounds', '*')) if f.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg', '.aac', '.flac'))}


def mix(ff, folder, total, opening_fx, scenes, voice, music):
    """scenes: [(start, seconds, [(effect, moment)], dread)]. voice: full-length track or None. music: a mood or a file."""
    n = int(total * SR); fx = np.zeros(n); own = own_sounds(ff, folder); fx[:len(opening_fx)] += opening_fx[:n] * .8; hush = []
    def put(t, s, v):
        i = int(max(0, t) * SR); s = s[:max(0, n - i)]; fx[i:i + len(s)] += s * v
    for start, secs, effects, _ in scenes:
        for k, at in effects:
            if k == 'hush': hush.append(start + at)
            elif k in own: put(start + at, own[k], 1)
            else: effect(put, k, start + at, max(.4, secs - at))
    tt = np.arange(n) / SR; pts = [(0, .45)] + [(s + .3, d) for s, _, _, d in scenes]; dread = np.interp(tt, *zip(*pts))
    if os.path.isfile(music):
        m = level(samples(ff, music, SR) / 32768, -20 if voice is None else -25); f = min(SR, len(m) // 4); base = np.zeros(n); i = 0
        m = m.copy(); ramp = np.linspace(0, 1, f)
        while i < n:                                                            # loops, each copy melting into the next
            c = m.copy(); c[-f:] *= ramp[::-1]
            if i: c[:f] *= ramp
            c = c[:n - i]; base[i:i + len(c)] += c; i += len(m) - f
    else:
        base = bed(music, n, dread)
        if voice is not None and music != 'none': base = level(base, -24)
    fx = np.tanh(fx * 1.5); fx *= .84 / max(.3, np.abs(fx).max())
    if voice is not None:                                                       # everything steps back while the voice speaks
        v = level(voice, -18 - 2); act = np.sqrt(np.convolve(v[::100] ** 2, np.ones(66) / 66, 'same')); act = np.clip(act / .03, 0, 1); act = np.convolve(act, np.hanning(90) / np.hanning(90).sum(), 'same'); act = np.interp(np.arange(n), np.arange(len(act)) * 100, act)
        loud_ = np.percentile(np.abs(voice[np.abs(voice) > .01]) if (np.abs(voice) > .01).any() else [1], 95); v = voice / loud_ * .56
        fx *= 1 - .80 * act; base = base * (1 - .5 * act)
    else: v = 0
    quiet = np.ones(n)
    for h in hush: quiet *= 1 - .93 * np.clip((tt - h + .5) / .12, 0, 1) * (tt < h)   # the quiet before makes the next sound hurt
    out = (fx + base) * quiet + v; out = np.tanh(out * 1.15); out *= .89 / np.abs(out).max(); return out * np.clip((total - tt) / .5, 0, 1)
