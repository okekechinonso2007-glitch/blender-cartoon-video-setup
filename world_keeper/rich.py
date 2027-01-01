"""The richer look: a real camera moving through layers at different distances, light that wraps round things, fog, blur and fine detail.

Cam(x, y, zoom): where the cameraman looks and how close he is. Layers far away change less than near ones, as in real life.
"""
import functools, math, random
import cv2, numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import fur, rough
from scene import H, W, drawn, over

GY, GX = [g.astype(np.float32) for g in np.mgrid[0:H // 4, 0:W // 4] * 4]
def up(a): return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
def rgb(h): return np.array(rgba(h)[:3], np.float32)
def ease(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def soft(a, s):
    """A quick wide blur."""
    k = 1 if s < 3 else 2 if s < 8 else 4 if s < 24 else 8
    b = cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA) if k > 1 else a
    b = cv2.GaussianBlur(b, (0, 0), max(.3, s / k)); return cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) if k > 1 else b


class Cam:
    def __init__(s, x=540, y=960, zoom=1.0, roll=0.0, tilt=0.0): s.x, s.y, s.d, s.roll, s.tilt = x, y, 1 / zoom, roll, tilt
    def scale(s, depth=0): return 1 / max(.05, s.d + depth)
    def put(s, c, depth=0): k = s.scale(depth); c.translate(W / 2, H / 2 + s.tilt); c.rotate(s.roll); c.scale(k, k); c.translate(-s.x, -s.y)
    def at(s, x, y, depth=0): k = s.scale(depth); return W / 2 + (x - s.x) * k, H / 2 + s.tilt + (y - s.y) * k
    def layer(s, fn, depth=0, blur=0.0):
        def g(c): s.put(c, depth); fn(c)
        col, a = drawn(g)
        if blur > .4: col = soft(col, blur); a = soft(a, blur).reshape(H, W, 1)
        return col, a


def wrap(lay, light=(-1, -.6), rim='#a9c6f2', k=.9, size=7, shadow=.55, deep=46):
    """Makes flat drawing look round: a bright edge towards the light and a soft shadow on the far side."""
    col, a = lay; n = math.hypot(*light); lx, ly = light[0] / n, light[1] / n; m = a[..., 0]
    def slid(d): return cv2.warpAffine(m, np.float32([[1, 0, d * lx], [0, 1, d * ly]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    edge = np.clip(m - soft(slid(-size), 1.6), 0, 1); dark = soft(np.clip(m - slid(deep), 0, 1), deep * .5) * m
    return col * (1 - shadow * np.clip(dark * 1.5, 0, 1))[..., None] + (edge * k)[..., None] * rgb(rim) * a, a


def glow(img, x, y, r, col, k): p = np.clip(1 - np.hypot(GX - x, GY - y) / r, 0, 1) ** 2.2; return 1 - (1 - img) * (1 - up(p * k)[..., None] * rgb(col))
def mist(img, y0, y1, col, k, seed=1, drift=0.0):
    """A band of fog with soft lumps."""
    n = cv2.GaussianBlur(np.random.default_rng(seed).random((12, 9)).astype(np.float32), (0, 0), 1); n = cv2.resize(n, (W // 4 + 200, H // 4), interpolation=cv2.INTER_CUBIC); n = np.roll(np.hstack([n, n[:, ::-1]]), int(drift), 1)[:, :W // 4]
    b = np.clip(1 - np.abs(GY - (y0 + y1) / 2) / ((y1 - y0) / 2), 0, 1); b = b * b * (3 - 2 * b); q = up(np.clip(b * (.35 + 1.1 * (n - .25)), 0, 1) * k)[..., None]; return img * (1 - q) + rgb(col) * q
def light(img, lights, ambient):
    """lights: (x, y, size, colour, strength)."""
    L = np.ones((H // 4, W // 4, 3), np.float32) * np.array(ambient, np.float32)
    for x, y, r, col, k in lights: L += (np.clip(1 - np.hypot(GX - x, GY - y) / r, 0, 1) ** 1.5 * k)[..., None] * rgb(col)
    return img * up(L)
def finish(img, seed=1, edge=.75, bloom=.35):
    img = np.clip(img, 0, 1.4); img = img + bloom * soft(np.clip(img - .62, 0, 1), 22)
    img = img * up(1 - edge * np.clip(np.hypot((GX - 540) / 760, (GY - 900) / 1180) - .55, 0, 1) ** 1.3)[..., None]; r = np.random.default_rng(seed)
    g = cv2.resize(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]; img = np.clip(img, 0, 1)
    return np.clip(img ** .96 + g * .010, 0, 1)


# ---- detailed things ----
def strands(c, pts, n, flow, cols, seed=1, size=(20, 42), w=(2, 4), a=.85):
    """Hair, fur, straw or grass filling a shape. flow(x, y) gives the direction (radians); cols(x, y, r) the colour."""
    r = random.Random(seed); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; c.save(); rough(c, pts); c.clip()
    for _ in range(n):
        x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)); q = flow(x, y) + r.gauss(0, .22); d = r.uniform(*size)
        c.move_to(x, y); c.curve_to(x + d * .3 * math.cos(q), y + d * .3 * math.sin(q), x + d * .7 * math.cos(q + .12), y + d * .7 * math.sin(q + .12), x + d * math.cos(q + .3), y + d * math.sin(q + .3)); stroke(c, cols(x, y, r), r.uniform(*w), a)
    c.restore()


def fir(c, x, y, h, seed=1, col='#1b2a2e', lit='#35505a', snow='#b9c9d6', dark='#0f181c'):
    """A heavy fir tree: trunk, drooping boughs made of needles, and snow lying on them."""
    r = random.Random(seed); c.rectangle(x - h * .012, y - h * .9, h * .024, h * .92); c.set_source_rgba(*rgba('#1a1412')); c.fill()
    for i in range(15):
        u = i / 14; yy = y - h * (.97 - .86 * u); w = h * (.035 + .25 * u)
        for q in (-1, 1):
            e = w * r.uniform(.82, 1.12); dr = e * r.uniform(.34, .5); tip = (x + q * e, yy + dr)
            rough(c, [(x, yy - h * .03), (x + q * e * .5, yy + dr * .28), tip] + [(x + q * e * (1 - j / 7), yy + dr * (1 - .35 * j / 7) + (h * .030 if j % 2 else 0)) for j in range(1, 8)]); c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, dark, h * .0035)
            for j in range(9):
                t = (j + .5) / 9; px, py = x + q * e * t, yy - h * .02 + (dr + h * .02) * t ** 1.2; c.move_to(px, py); c.line_to(px + q * h * .018, py + h * .036); stroke(c, lit if q < 0 else dark, h * .0035, .8)
            s = [(x + q * e * .16, yy + dr * .03), (x + q * e * .55, yy + dr * .26), (x + q * e * .97, yy + dr * .92), (x + q * e * .62, yy + dr * .56), (x + q * e * .3, yy + dr * .30)]; smooth(c, s); fill(c, snow, .92); smooth(c, s[2:] + s[:1]); fill(c, '#7f93a8', .55)


def grass(c, x, y, n=9, h=90, seed=1, col='#57513c', lean=.2):
    r = random.Random(seed)
    for i in range(n):
        q = r.uniform(-.5, .5) + lean; d = h * r.uniform(.5, 1.1); bx = x + r.uniform(-h * .3, h * .3)
        c.move_to(bx - 3, y); c.curve_to(bx, y - d * .5, bx + d * q * .4, y - d * .8, bx + d * q, y - d); c.curve_to(bx + d * q * .4 + 4, y - d * .75, bx + 6, y - d * .5, bx + 4, y); c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, '#17140f', 2)
    ellipse(c, x, y + 4, h * .5, h * .1); fill(c, '#c3d2e2', .9)


def flakes(c, n, t=0, seed=1, size=1.0, wind=90):
    r = random.Random(seed)
    for _ in range(n):
        z = r.random() ** 2.5; x = (r.uniform(0, W) - t * wind * (1 + z) + 24 * math.sin(t * 2 + z * 9)) % W; y = (r.uniform(0, H) + t * (150 + 300 * z)) % H; s = (1.6 + 6 * z) * size
        ellipse(c, x, y, s, s * 1.1); fill(c, '#e6edf2', .35 + .5 * r.random())
def bokeh(c, n, t=0, seed=3):
    """Big soft flakes right in front of the lens."""
    r = random.Random(seed)
    for _ in range(n): x = (r.uniform(-60, W + 60) - t * 300) % (W + 120) - 60; y = (r.uniform(-60, H + 60) + t * 520) % (H + 120) - 60; s = r.uniform(12, 30); ellipse(c, x, y, s, s * 1.15); fill(c, '#dfe8f0', r.uniform(.14, .38))


@functools.lru_cache(6)
def night(moon=(300, 420, 120), stars=130, top='#0a1230', low='#4b6a96', seed=2, clouds=.5, drift=0.0):
    """Sky with stars, a cratered moon with a halo, and torn clouds."""
    k = up(GY / H)[..., None]; img = rgb(top) * (1 - k ** .8) + rgb(low) * k ** .8; x, y, R = moon
    def f(c):
        r = random.Random(seed)
        for _ in range(stars): sx, sy, s = r.uniform(0, W), r.uniform(0, H * .55), r.random() ** 3 * 3 + .9; ellipse(c, sx, sy, s, s); fill(c, '#e8ecf4', r.uniform(.25, .9))
        ellipse(c, x, y, R, R); fill(c, '#dfe6ea'); c.save(); ellipse(c, x, y, R, R); c.clip(); ellipse(c, x + R * .42, y + R * .2, R * 1.05, R * 1.1); c.set_line_width(R * .3); c.set_source_rgba(*rgba('#8fa0b4', .35)); c.stroke()
        for u, v, s in ((-.35, -.3, .24), (.2, .1, .3), (-.15, .45, .17), (.45, -.4, .14), (-.6, .15, .12), (.5, .5, .12), (.05, -.6, .1)):
            ellipse(c, x + u * R, y + v * R, s * R, s * R * .92); fill(c, '#a5b3c2', .75); ellipse(c, x + u * R + s * R * .18, y + v * R + s * R * .18, s * R * .8, s * R * .72); fill(c, '#c3ced8', .8)
        c.restore()
    img = glow(img, x, y, R * 6, '#8fb2e0', .62); img = over(img, drawn(f)); img = glow(img, x, y, R * 2.0, '#cfe0f5', .35)
    n = np.random.default_rng(seed); q = sum(cv2.resize(n.random((6 * 2 ** i, 3 * 2 ** i)).astype(np.float32), (W // 4 + 300, H // 4), interpolation=cv2.INTER_CUBIC) / 2 ** i for i in range(4)) / 1.9; q = np.roll(np.hstack([q, q[:, ::-1]]), int(drift), 1)[:, :W // 4]   # mirrored, so no seam shows when it drifts
    q = np.clip((q - .5) * 4, 0, 1) * clouds * np.clip(1.35 - GY / H * 1.2, 0, 1); near = np.clip(1 - np.hypot(GX - x, GY - y) / (R * 6), 0, 1)[..., None]; q = up(q)[..., None]; return img * (1 - q) + up(rgb('#1a2542') * (1 - near) + rgb('#7d97bd') * near) * q


def moonsnow(c, y=1000, seed=4, x0=-900, x1=2000, base='#8ea3bd'):
    r = random.Random(seed); pts = [(x0 + i * (x1 - x0) / 9, y + r.uniform(-34, 34)) for i in range(10)]; smooth(c, pts, False); c.line_to(x1, 3200); c.line_to(x0, 3200); c.close_path(); c.set_source_rgba(*rgba(base)); c.fill()
    for i in range(46):                                                         # drifts and little shadows in the snow
        x, yy = r.uniform(x0, x1), y + 60 + r.random() ** 1.3 * 900; w = 60 + (yy - y) * .5 * r.uniform(.5, 1.3); smooth(c, [(x - w, yy), (x, yy - w * .10), (x + w, yy + 4), (x, yy + w * .06)]); fill(c, r.choice(('#6d84a4', '#a9bcd2', '#7b92b0')), .45)
    for i in range(150): x, yy = r.uniform(x0, x1), y + 40 + r.random() * 1000; ellipse(c, x, yy, 2.4, 2); fill(c, '#f2f7fc', .8)


def side_bear(c, dead=0.0, col=('#8a6444', '#6a4a31', '#4a3222', '#2c1d14', '#170f0b')):
    """A huge brown bear from the side, facing left, feet at y = 0, about 1250 long."""
    def coat(pts, n, seed, flow, far=0, size=(24, 54)):
        o = fur(pts, 15, seed, 9); rough(c, o); c.set_source_rgba(*rgba('#1b120d' if far else '#3a281c')); c.fill_preserve(); stroke(c, w=7)
        top = min(p[1] for p in pts); bot = max(p[1] for p in pts)
        def pick(x, y, r): u = (y - top) / (bot - top) + r.uniform(-.25, .25) + far * .5; return col[min(4, max(0, int(u * 4.4)))]
        strands(c, o, n, flow, pick, seed, size, (1.8, 4))
    down = lambda x, y: math.pi / 2 - .35; back = lambda x, y: .35 + (y + 620) / 620 * 1.0
    def leg(x, w, top, seed, far=0, k=0):
        coat([(x - w, top), (x - w * .78 + k, -190), (x - w * .7 + k * 1.3, -60), (x - w * .95 + k * 1.3, -6), (x + w * .6 + k * 1.3, 0), (x + w * .62 + k, -170), (x + w * .95, top)], 420, seed, down, far)
        for i in range(4): cx = x - w * .95 + k * 1.3 + i * w * .36; smooth(c, [(cx, -26), (cx - 20, -4), (cx - 30, 18), (cx - 6, 8), (cx + 14, -10)]); c.set_source_rgba(*rgba('#c9b88e')); c.fill_preserve(); stroke(c, w=3)
    leg(-170, 84, -330, 11, 1, 40); leg(300, 92, -330, 12, 1, -50)
    coat([(470, -470), (540, -350), (510, -210), (330, -150), (60, -128), (-200, -140), (-370, -230), (-400, -420), (-300, -580), (-170, -652), (-20, -610), (160, -560), (340, -560)], 2600, 3, back)
    leg(-290, 122, -400, 13, 0, -60); leg(390, 142, -420, 14, 0, 34)
    c.save(); c.translate(-430, -430); c.rotate(-.10)                            # the head, low, turned a little to us
    for x, y in ((48, -150), (-66, -158)): ear = fur([(x - 36, y + 46), (x - 40, y - 10), (x, y - 42), (x + 42, y - 6), (x + 36, y + 50)], 8, 5, 6); rough(c, ear); c.set_source_rgba(*rgba('#4a3222')); c.fill_preserve(); stroke(c, w=6); ellipse(c, x, y + 10, 17, 22); fill(c, '#1a100c')
    head = [(150, -120), (40, -160), (-80, -140), (-140, -70), (-200, -8), (-262, 36), (-268, 82), (-200, 118), (-90, 138), (20, 150), (150, 130), (190, 10)]
    coat(head, 1100, 7, lambda x, y: .2 + y * .004, 0, (18, 38)); o = [(-120, -46), (-196, -4), (-262, 34), (-270, 80), (-200, 112), (-96, 112), (-70, 30)]
    strands(c, fur(o, 6, 3, 6), 330, lambda x, y: .15, lambda x, y, r: r.choice(('#b08a62', '#8a6444', '#5e432e')), 9, (12, 26), (1.6, 3))
    smooth(c, [(-278, 28), (-248, 8), (-214, 18), (-216, 50), (-250, 66), (-280, 54)]); c.set_source_rgba(*rgba('#120c0c')); c.fill_preserve(); stroke(c, w=4); ellipse(c, -254, 24, 12, 5); fill(c, '#a9b9cc', .8)
    smooth(c, [(-246, 84), (-170, 92), (-110, 74), (-74, 84), (-112, 132), (-190, 136), (-240, 116)]); c.set_source_rgba(*rgba('#35100f')); c.fill_preserve(); stroke(c, w=5); smooth(c, [(-212, 128), (-160, 108), (-106, 112), (-130, 130)]); fill(c, '#8c3a36')
    for x, y, h in ((-234, 86, 32), (-200, 90, 14), (-180, 90, 14), (-148, 86, 26), (-122, 80, 13), (-226, 122, -22), (-150, 132, -20)): smooth(c, [(x - 8, y), (x + 8, y), (x + 1, y + h)]); c.set_source_rgba(*rgba('#e6d9ae')); c.fill_preserve(); stroke(c, w=2.5)
    for ex, ey, s in ((-96, -36, 1), (-172, -40, .7)):
        if dead > .5: smooth(c, [(ex - 26 * s, ey), (ex, ey + 9 * s), (ex + 26 * s, ey)], False); stroke(c, '#0d0808', 8 * s); continue
        ellipse(c, ex, ey, 30 * s, 24 * s); fill(c, '#0d0808'); ellipse(c, ex - 3, ey, 15 * s, 14 * s); fill(c, '#ffb63e'); ellipse(c, ex - 5, ey, 5 * s, 9 * s); fill(c, INK); smooth(c, [(ex - 32 * s, ey - 12), (ex, ey - 26 * s), (ex + 34 * s, ey - 24 * s)], False); stroke(c, '#150d09', 11 * s)
    for i in range(3): smooth(c, [(-40 + i * 26, -96), (-26 + i * 26, -40), (-34 + i * 26, 16)], False); stroke(c, '#c08c74', 5)   # old scars
    c.restore()
    r = random.Random(2); top = [(-300, -586), (-170, -656), (-20, -616), (160, -566), (340, -566), (450, -490)]
    for _ in range(230): u = r.random() * 5; a, b = top[int(u)], top[int(u) + 1]; u %= 1; ellipse(c, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + abs(r.gauss(0, 13)), r.uniform(4, 13), r.uniform(3, 7)); fill(c, r.choice(('#dbe6f1', '#b9cade')), .85)


def drifts(c, y0, y1, seed=3, x0=-200, x1=1280, cols=('#6d84a4', '#dbe4ec', '#7b92b0')):
    """Ripples, hollows and sparkle on snow, to put over a plain snow shape."""
    r = random.Random(seed)
    for _ in range(44): u = r.random() ** 1.3; x, y = r.uniform(x0, x1), y0 + u * (y1 - y0); w = 46 + 150 * u * r.uniform(.5, 1.2); smooth(c, [(x - w, y), (x, y - w * .10), (x + w, y + 4), (x, y + w * .06)]); fill(c, r.choice(cols), .36)
    for _ in range(120): ellipse(c, r.uniform(x0, x1), r.uniform(y0, y1), 2.2, 1.8); fill(c, '#ffffff', .8)
