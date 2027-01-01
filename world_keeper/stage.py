"""Light, darkness, snow and captions: the finishing that makes every story picture match the basement."""
import math, random
import cv2, numpy as np
from character import INK, ellipse, rgba
from scene import H, W, _gx, _gy, big, drawn, over, pool, small_pool

WARM, COLD, RED = (1.0, .66, .32), (.50, .68, 1.0), (.95, .16, .10)


def lit(img, lights, ambient=(.16, .17, .22), dark=.9):
    """lights: a list of (x, y, size, colour, strength). Everything else falls into shadow, in soft cartoon steps."""
    L = np.ones((H // 4, W // 4, 3), np.float32) * np.array(ambient, np.float32); keep = np.ones_like(L)
    for x, y, r, col, k in lights:
        col = np.array(col, np.float32); p = small_pool(x, y, r) ** .5; q = np.floor(p * 5) / 5; p = .55 * p + .45 * cv2.GaussianBlur(q, (0, 0), 1.75)   # a little stepping
        L += p[..., None] * k * col; keep *= 1 - .13 * k * small_pool(x, y, r * .8)[..., None] * col
    d = np.hypot((_gx - 540) / 800, (_gy - 900) / 1220)[..., None]; edge = (1 - np.clip(d - .5, 0, 1) * dark * 1.3).clip(.05, 1)
    img = np.clip(img * big(np.minimum(L, 1.5)), 0, 1)
    return (1 - (1 - img) * big(keep)) * big(edge)[..., None]


def paint(*fns):
    """Draw layers from back to front."""
    img = np.zeros((H, W, 3), np.float32)
    for f in fns: img = over(img, drawn(f))
    return img


def snow(c, n=160, seed=1, t=0.0, big=1.0, a=.85):
    r = random.Random(seed)
    for _ in range(n):
        z = r.random() ** 2; x = (r.uniform(0, W) - t * (60 + 90 * z) + 20 * math.sin(t * 2 + z * 9)) % W; y = (r.uniform(0, H) + t * (130 + 260 * z)) % H
        ellipse(c, x, y, (2 + 8 * z) * big, (2 + 9 * z) * big); c.set_source_rgba(*rgba('#dfe2e0', a * (.45 + .5 * z))); c.fill()


def caption(c, s, y=1330, size=112, col='#f1e8d2', grow=1.0):
    """Big spoken words. Put *stars* round words to make them amber."""
    c.select_font_face('Permanent Marker'); c.set_font_size(size); sp = size * .30; ws, hot = [], False
    for w in s.split():
        hot = hot or w.startswith('*'); ws.append((w.strip('*'), hot)); hot = hot and not w.endswith('*')
    wid = [c.text_extents(w)[4] for w, _ in ws]; tot = sum(wid) + sp * (len(ws) - 1)
    if tot > 850: return caption(c, s, y, size * 845 / tot, col, grow)
    c.save(); c.translate(520, y - size * .35); c.scale(grow, grow); x = -tot / 2
    for (w, h), d in zip(ws, wid):
        c.move_to(x, size * .35); c.text_path(w); c.set_source_rgba(*rgba(INK)); c.set_line_width(size * .24); c.stroke_preserve()
        c.set_source_rgba(*rgba('#e0a13c' if h else col)); c.fill(); x += d + sp
    c.restore()


def finish(img, words=None, y=1330):
    if words: img = over(img, drawn(lambda c: caption(c, words, y)))
    return np.clip(img + np.random.default_rng(3).normal(0, .010, (H, W, 1)).astype(np.float32), 0, 1)
