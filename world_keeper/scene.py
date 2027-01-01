"""Puts the boy and the wheel in the basement and gives everything the same inked cartoon look.

python3 scene.py ROOM.exr OUT.png
"""
import math, sys
import cairocffi as cairo
import functools
import cv2, numpy as np
from character import boy_at_wheel, hand, sleeve
from props import WEDGES, pointer, wheel

W, H = 1080, 1920
INK = np.array([.040, .030, .036], np.float32)


def load(path):
    import OpenEXR                                                             # only needed in the workshop, with Blender
    parts = {p.name().split('.')[1]: p for p in OpenEXR.File(path).parts}
    return {k: np.asarray(list(p.channels.values())[0].pixels if len(p.channels) == 1
                          else np.dstack([c.pixels for c in p.channels.values()]), np.float32) for k, p in parts.items()}


def room(path):
    """3D render -> flat colours, stepped shadows and ink lines."""
    L = load(path); rgb = lambda k: L[k][..., :3].copy()
    light = np.clip(rgb('Diffuse Direct') + .8 * rgb('Diffuse Indirect'), 0, 12)
    light = cv2.medianBlur(np.log1p(light * 4), 5)
    for _ in range(3): light = cv2.bilateralFilter(light, 9, .5, 7)
    light = np.expm1(light) / 4
    lum = light.mean(2, keepdims=True) + 1e-4
    steps = np.array([.0, .05, .12, .26, .55, 1.05]); tone = np.array([.10, .17, .30, .48, .74, 1.0])
    out = np.full_like(lum, tone[0])
    for a, lo, hi in zip(steps[1:], tone, tone[1:]):                            # cartoon shading: a few flat steps
        t = np.clip((lum - a * .86) / (a * .28), 0, 1); out += (hi - lo) * t * t * (3 - 2 * t)
    hue = np.clip(light / lum, .35, 1.9) ** .55
    col = rgb('Diffuse Color') * out * hue * 1.25
    em = rgb('Emission'); glow = em.max(2, keepdims=True) > .05
    col = np.where(glow, em / (em.max(2, keepdims=True) + 1e-6), col)
    img = np.clip(col, 0, 1) ** (1 / 2.2)
    h, w = lum.shape[:2]; k = w / 1080
    idx, z = L['Object Index'].reshape(h, w), L['Depth'].reshape(h, w); n = L['Normal']
    e = np.zeros((h, w), np.float32); crease = np.zeros_like(e)
    for dy, dx in ((0, 1), (1, 0)):
        m = np.float32([[1, 0, dx], [0, 1, dy]]); sh = lambda a, i=cv2.INTER_NEAREST: cv2.warpAffine(a, m, (w, h), flags=i, borderMode=cv2.BORDER_REPLICATE)
        e = np.maximum(e, (sh(idx) != idx).astype(np.float32))
        crease = np.maximum(crease, ((sh(n) * n).sum(2) < .75).astype(np.float32))
    near = cv2.erode(z, np.ones((3, 3)))                                       # thicker ink on closer things
    def ink(mask, px):
        s = max(1, int(round(px * k))); return cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s, s)))
    line = np.maximum.reduce([ink(e, 2.2), ink(crease, 1.6), ink(e * (near < 4.6), 3.4), ink(e * (near < 3.1), 5)])
    img = img * (1 - line[..., None]) + INK * line[..., None]
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)


def drawn(fn):
    """Draw something in 2D and return its colour and transparency."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fn(c); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32) / 255
    return a[..., 2::-1], a[..., 3:]


def over(img, layer, tint=1.0):
    col, a = layer; return img * (1 - a) + col * tint


_gy, _gx = [g.astype(np.float32) * 4 + 1.5 for g in np.mgrid[0:H // 4, 0:W // 4]]


def small_pool(x, y, r): return np.clip(1 - np.hypot(_gx - x, _gy - y) / r, 0, 1) ** 2   # quarter size: light is soft, so nobody sees it
def big(a): return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)


@functools.lru_cache(8)
def pool(x, y, r):
    """A soft round patch of light."""
    return big(small_pool(x, y, r))[..., None]


def scene(room_img, turn=0.0, countries=WEDGES, mood='creepy', glow=None, kick=0.0, look=(0, 0), talk=0.0, blink=0.0, lamp=(86, 1112), candle=(989, 1222)):
    img = room_img.copy()
    def boy(c): c.translate(540, 560); c.scale(1.62, 1.62); boy_at_wheel(c, mood, look=look, talk=talk, blink=blink); [sleeve(c, q, (q * 196, 405)) for q in (-1, 1)]
    b = drawn(boy)
    sh = cv2.GaussianBlur(np.roll(b[1], (18, 60), (0, 1)), (0, 0), 26)[..., None]
    img = img * (1 - .6 * sh)                                                  # his shadow on the room
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    shade = np.clip(1.1 - (xx - 330) / 1500 - np.clip(yy - 900, 0, None) / 2600, .5, 1.1)[..., None]
    warm = np.array([1.05, .96, .86], np.float32)
    img = over(img, b, shade * warm)
    def front(c):
        wheel(c, 540, 1500, 372, turn, countries, glow); pointer(c, 540, 1098, .95, kick)
        for q in (-1, 1): hand(c, 540 + q * 312, 1238, q, 1.28)
    f = drawn(front)
    sh = cv2.GaussianBlur(np.roll(f[1], (16, 22), (0, 1)), (0, 0), 18)[..., None]
    img = img * (1 - .5 * sh * (1 - f[1])); img = over(img, f, np.clip(shade + .08, 0, 1.1) * warm)
    d = np.hypot((xx - 500) / 760, (yy - 900) / 1180)[..., None]
    img = img * (1 - np.clip(d - .48, 0, 1) * 1.25).clip(.06, 1)               # darkness closing in
    g = np.array([1.0, .58, .22], np.float32)                                  # glow of the lamp and candle
    glow_at = lambda p, r, k: 1 - k * pool(*p, r) * g
    img = 1 - (1 - np.clip(img, 0, 1)) * glow_at(lamp, 560, .30) * glow_at(lamp, 170, .75) * glow_at(candle, 330, .25) * glow_at(candle, 95, .8)
    grain = np.random.default_rng(1).normal(0, .011, (H, W, 1)).astype(np.float32)
    return np.clip(img + grain, 0, 1)


if __name__ == '__main__':
    r = room(sys.argv[1]); save = lambda p, i: cv2.imwrite(p, (i[..., ::-1] * 255).astype(np.uint8))
    save(sys.argv[2], scene(r))
    if len(sys.argv) > 3: save(sys.argv[3], np.clip(r, 0, 1))
