"""Ready-made scenery and the tools every story scene uses.

K.t is the scene's clock in seconds. cue('word', 1.2) is the moment the voice says that word (1.2 if it is not said).
"""
import math, random, types
import cv2, numpy as np
import stage
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import fur, rough
from scene import drawn, over, pool
from stage import COLD, H, RED, W, WARM, lit, snow

K = types.SimpleNamespace(t=1.0, cues={})


def cue(word, default=1.0): return K.cues.get(word.lower(), default)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def shut(*at): return max([0] + [math.exp(-((K.t - b) / .06) ** 2) for b in at])   # blinking
def shake(n=3): return n * math.sin(K.t * 43), n * math.cos(K.t * 37)
def fl(): return 1 + .07 * math.sin(K.t * 13) * math.sin(K.t * 7.3)                  # flame flicker


def paint(*layers):
    """Back to front. Later layers are nearer, so the slow camera push moves them more."""
    def push(f, i):
        def g(c): k = 1 + K.t * .006 * (i + 1); c.translate(540, 860); c.scale(k, k); c.translate(-540, -860); f(c)
        return g
    return stage.paint(*[push(f, i) for i, f in enumerate(layers)])


def planks(c, y0=0, y1=H, n=9, base=('#5a4331', '#523c2c', '#624a36'), seed=1):
    r = random.Random(seed); w = W / n
    for i in range(n):
        c.rectangle(i * w, y0, w + 1, y1 - y0); c.set_source_rgba(*rgba(r.choice(base))); c.fill_preserve(); stroke(c, w=7)
        for _ in range(4):
            x = i * w + r.uniform(18, w - 18); y = r.uniform(y0, y1 - 200); smooth(c, [(x, y), (x + r.uniform(-9, 9), y + 130), (x + r.uniform(-5, 5), y + 280)], False); stroke(c, '#2c1e15', 3, .8)
        for y in (y0 + 90, y1 - 120): ellipse(c, i * w + w / 2, y, 6, 6); fill(c, INK)


def pine(c, x, y, h, col='#141c20', snowy=True):
    for i in range(5):
        w = h * (.10 + .075 * i); yy = y - h + h * .19 * i; pts = [(x, yy - h * .12), (x + w * .5, yy + h * .10), (x + w, yy + h * .17), (x + w * .3, yy + h * .15), (x - w * .3, yy + h * .15), (x - w, yy + h * .17), (x - w * .5, yy + h * .10)]
        rough(c, pts); c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, w=5)
        if snowy: smooth(c, [(x - w * .8, yy + h * .15), (x - w * .4, yy + h * .07), (x - w * .1, yy + h * .09), (x - w * .35, yy + h * .125)]); fill(c, '#a9b6bd', .8)


def over_snow(img, n, **k):
    return over(img, drawn(lambda c: snow(c, n, t=K.t, **k)))


def candle(c, x, y, h, on=1.0, s=1.0):
    part(c, [(x - 24 * s, y - h), (x + 24 * s, y - h), (x + 28 * s, y), (x - 28 * s, y)], '#d8cba6', '#8f8260', '#f3ead0', 8, 6); c.move_to(x, y - h); c.line_to(x, y - h - 20 * s); stroke(c, w=5)
    if on > .05:
        w = 5 * math.sin(K.t * 15 + x); smooth(c, [(x - 17 * s * on, y - h - 30 * s), (x + w, y - h - (30 + 88 * on) * s), (x + 17 * s * on, y - h - 30 * s), (x, y - h - 12 * s)]); c.set_source_rgba(*rgba('#ffd77a')); c.fill_preserve(); stroke(c, '#c9681c', 4)
    else:
        smooth(c, [(x, y - h - 26 * s), (x + 14 * math.sin(K.t * 3 + x), y - h - 90 * s), (x - 10, y - h - 170 * s)], False); stroke(c, '#b9b4a8', 6, .5)


def fire(dying=False):
    """A fire on the floor. dying=True: it is kicked apart."""
    k = 1 - ease((K.t - .25) / .35) if dying else 1
    def flames(c):
        for n, (s, col) in enumerate(((1, '#a8321a'), (.76, '#e0701f'), (.50, '#f7b93e'), (.27, '#fff0b0'))):
            for i in (-2, -1, 0, 1, 2):
                h = (620 - 130 * abs(i)) * s * (1 + .13 * math.sin(K.t * 11 + i * 2 + n)) * max(k, .04); x = 540 + i * 125 * s ** .5; w = 125 * s; sw = 34 * math.sin(K.t * 7 + i)
                smooth(c, [(x - w, 1120), (x - w * .8, 1120 - h * .4), (x + sw, 1120 - h), (x + w * .8, 1120 - h * .45), (x + w, 1120), (x, 1160)]); fill(c, col)
    def wood(c):
        c.rectangle(-200, 1160, 1480, 1000); c.set_source_rgba(*rgba('#3a2a1f')); c.fill_preserve(); stroke(c, w=8); part(c, [(90, 1190), (540, 1130), (990, 1190), (1010, 1260), (540, 1310), (70, 1260)], '#57504a', '#2b2725', '#8f6a4a', 16, 9)
        for x0, y0, x1, y1 in ((200, 1180, 850, 1080), (230, 1070, 880, 1190), (330, 1210, 760, 1210)):
            if dying: d = 260 * ease((K.t - .2) / .4); x0 -= d * .6; x1 += d; y1 -= d * .5
            for w, col in ((92, INK), (74, '#4a3022')): c.move_to(x0, y0); c.line_to(x1, y1); stroke(c, col, w)
            c.move_to(x0, y0 - 14); c.line_to(x1, y1 - 14); stroke(c, '#c2541e', 9, .9)
    def sparks(c):
        r = random.Random(6)
        for i in range(90 if dying else 40):
            if dying:
                a, v = r.uniform(3.3, 6.1), r.uniform(300, 1300); u = max(0, K.t - .2); x, y = 540 + v * u * math.cos(a), 1080 + v * u * math.sin(a) + 300 * u * u; q = max(0, 1 - u / 1.6)
            else: x, y, q = r.uniform(200, 880) + 30 * math.sin(K.t * 3 + i), 1100 - (r.uniform(0, 1000) + K.t * r.uniform(200, 500)) % 1000, .9
            ellipse(c, x, y, 6, 6); fill(c, '#ffb04a', q)
    img = lit(paint(lambda c: planks(c, base=('#3b2b20', '#35261c', '#403025')), flames, wood), [(540, 980, 1050, (1, .55, .22), 1.5 * fl() * (.25 + .75 * k))], (.05, .05, .07)); return over(img, drawn(sparks))


def candles(n=7):
    """One candle for each person lost. They go out one by one."""
    hs = [(190, 250, 160, 290, 210, 240, 120, 230, 170)[i % 9] for i in range(n)]; out = [1 - ease((K.t - .35 - 1.7 / n * i) / .12) for i in range(n)]; gap = 945 / n; s_ = min(1.35, gap / 100)
    def shelf(c): c.rectangle(-100, 1080, 1300, 70); c.set_source_rgba(*rgba('#6a4e38')); c.fill_preserve(); stroke(c, w=9); [candle(c, gap * (i + 1) - gap * .5 + 67, 1080, h * 1.35, o, s_) for i, (h, o) in enumerate(zip(hs, out))]
    return lit(paint(planks, shelf), [(gap * (i + .5) + 67, 1000 - h, 420, WARM, .8 * o * fl()) for i, (h, o) in enumerate(zip(hs, out)) if o > .02] + [(540, 400, 900, COLD, .22)], (.07, .07, .10))


def last_eyes(size=1.0):
    """Two eyes in the black. They go... and come back at the very end."""
    gone = cue('search', 2.3); back = max(K.cues.values(), default=3.4) + 1.1      # they shut at "Search for", and open again after the last word
    img = np.zeros((H, W, 3), np.float32) + np.array([.018, .02, .03], np.float32); o = (1 - shut(1.0)) * max((1 - ease((K.t - gone) / .1)) * ease(K.t / .5), ease((K.t - back) / .12))
    for q in (-1, 1): img = np.maximum(img, stage.paint(lambda c: (ellipse(c, 540 + q * 120, 700, 32, 25 * o + .1), fill(c, '#f2a53a', o), ellipse(c, 540 + q * 120, 700, 9, 17 * o + .1), fill(c, INK, o)))); img = 1 - (1 - img) * (1 - .6 * o * pool(540 + q * 120, 700, 190) * np.array([1, .5, .15], np.float32))
    return img
