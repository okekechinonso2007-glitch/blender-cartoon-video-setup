"""The 6-second opening: the boy spins the wheel and it lands on a country.

python3 opening.py PLATES_FOLDER OUT.mp4 SPOT.json        make the video
python3 opening.py PLATES_FOLDER OUT.png SPOT.json 0.5 3  look at a few moments (seconds) side by side

SPOT.json says where the story happens. Any country works:
  {"country": "Japan", "state": "Hokkaido", "town": "Tomamae", "year": "1915", "lat": 44.3, "lon": 141.65}
state, town, year, lat and lon may be left out. Towns that are not in maps/ need lat and lon.
"""
import glob, json, math, os, subprocess, sys, wave
from multiprocessing import Pool
import cairocffi as cairo
import cv2, numpy as np
from character import INK as INK_HEX, boy_at_wheel, hand, rgba, sleeve
import world
from props import pointer, wheel_base, wheel_disc, wheel_light
from scene import H, W, drawn, load, over, pool, room

FPS, LENGTH, FAR = 24, 6.0, 1.25
# Real seconds -> the moment of the act. Change the top row to make any part faster or slower.
REAL = [0, .30, 2.15, 3.05, 4.05, 6.0]        # start, lets go, wheel stops, falls into the map, pin hits, end
ACT = [3.60, 4.05, 8.75, 9.95, 11.55, 13.0]
DIVE, PIN = 9.95, 11.55                       # when we fall into the map, and when the pin hits
SPIN, STOP = 4.05, 8.75                       # when he lets go, and when the wheel stops
VP = (540, 899)                               # the point the camera moves towards
NEAR_BOY, NEAR_WHEEL = 2.6, 1.5               # how far the boy and the wheel are from the camera, close up
STEP = 2 * math.pi / 12
RED = (.95, .16, .10)                         # the red glow on his face: the channel's signature
THE = ('USA', 'UNITED STATES', 'NETHERLANDS', 'PHILIPPINES', 'BAHAMAS', 'CZECH REPUBLIC', 'DOMINICAN REPUBLIC', 'MALDIVES', 'UNITED ARAB EMIRATES')


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def go(t, a, b): return ease((t - a) / (b - a))
def mix(a, b, f): return a + (b - a) * f


def set_times(stop=2.15, end=6.0):
    """Fits the opening to the voice: when the wheel stops, and when the opening ends."""
    global LENGTH
    REAL[:] = [0, .30, stop, stop + .90, stop + 1.90, end]; LENGTH = end


def act(t): return float(np.interp(t, REAL, ACT))
def real(t): return float(np.interp(t, ACT, REAL))


def camera(t):
    """Metres the camera is behind its close-up place. Below 0 is closer still."""
    return FAR * .5 * (1 - go(t, 2.9, 6.6)) - .12 * go(t, 5, 8.6) - .16 * go(t, 8.7, 10.3)


def turn(t, target):
    """How far the wheel has spun."""
    pull = -.24 * go(t, 3.62, 3.98)
    if t < SPIN: return pull
    total = 2 * math.pi * 3 - target * STEP + .24 - .08        # stops just past a peg, for suspense
    u = min(1, (t - SPIN) / (STOP - SPIN))
    a = -.24 + total * (1 - (1 - u) ** 2.3) * min(1, .35 + u * 18)
    if t > STOP:                                                                # rolls back off the last peg
        k = t - STOP; a -= .05 * (1 - math.exp(-7 * k) * math.cos(15 * k))
    return a


def kick(t, target):
    """The pegs flick the pointer."""
    a = turn(t, target) / STEP + .5; speed = abs(turn(t + .02, target) - turn(t - .02, target)) / .04
    if speed < .02: return 0
    ph = a - math.floor(a)
    if speed > 5: return -.34 + .10 * math.sin(t * 91)
    return -.48 * (max(0, (ph - .72) / .28) ** 1.5 if ph > .3 else math.exp(-ph * 14) * math.cos(ph * 34) * .7)


_mem = {}


def plates(folder):
    if folder not in _mem and glob.glob(os.path.join(folder, '*.jpg')):           # the kit's small copies
        _mem[folder] = [(float(os.path.basename(f)[:-4]), cv2.imread(f)[..., ::-1].copy(), cv2.imread(f[:-4] + '.png', -1).astype(np.float32) / 1000) for f in sorted(glob.glob(os.path.join(folder, '*.jpg')))]
    if folder not in _mem:
        fs = sorted(glob.glob(os.path.join(folder, 'p_*.npz')))
        _mem[folder] = [(float(d['back']), d['img'], d['z']) for d in map(np.load, fs)]
    return _mem[folder]


def prepare(a):
    f, back = a; z = load(f)['Depth'].reshape(H, W)
    np.savez(f[:-4] + '.npz', back=back, img=(np.clip(room(f), 0, 1) * 255).astype(np.uint8), z=np.minimum(z, 60).astype(np.float32))


def room_at(folder, back):
    """The nearest filmed picture, nudged so the camera move is perfectly smooth."""
    b, img, z = min(plates(folder), key=lambda p: abs(p[0] - back)); d = back - b
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); k = (np.maximum(z, .6) + d) / np.maximum(z, .6)
    k = cv2.GaussianBlur(k, (0, 0), 2)
    mx, my = VP[0] + (xx - VP[0]) * k, VP[1] + (yy - VP[1]) * k
    return (cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255,
            cv2.remap(z, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) + d)


def disc(countries, glow):
    """The wheel's face, drawn once and then turned like a real object."""
    key = (tuple(countries), glow)
    if key not in _mem:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1000, 1000); c = cairo.Context(s); c.translate(500, 500)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); wheel_disc(c, 440, countries, glow); s.flush()
        _mem[key] = np.frombuffer(s.get_data(), np.uint8).reshape(1000, 1000, 4).copy()
    return _mem[key]


def turned(tex, x, y, r, a0, a1):
    n = max(1, min(9, int(abs(a1 - a0) / .035) + 1)); acc = np.zeros((H, W, 4), np.float32)
    for i in range(n):                                                          # several angles = motion blur
        a = mix(a0, a1, i / n); k = r / 440; co, si = math.cos(a) * k, math.sin(a) * k
        m = np.float32([[co, -si, x - 500 * co + 500 * si], [si, co, y - 500 * si - 500 * co]])
        acc += cv2.warpAffine(tex, m, (W, H), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR)
    acc /= 255 * n; return acc[..., 2::-1], acc[..., 3:]


def words(c, s, x, y, size, col='#efe6cf', a=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.select_font_face('Permanent Marker'); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(-e[2] / 2 - e[0], size * .36); c.text_path(s)
    c.set_source_rgba(*rgba(INK_HEX, a)); c.set_line_width(size * .2); c.stroke_preserve(); c.set_source_rgba(*rgba(col, a)); c.fill(); c.restore()


def place_frame(t, spot):
    """The map: fall from the whole country to the exact state or town, then the pin stabs it."""
    u = t - DIVE; z = ease((u - .15) / 1.35) ** 1.15; where = world.place(*[spot.get(k) for k in ('country', 'state', 'town', 'lat', 'lon')])
    hit = t - PIN; drop = 1 - min(1, max(0, (t - PIN + .22) / .22)); spotxy = []
    col, _ = drawn(lambda c: spotxy.append(world.draw_map(c, W, H, where, z + .05 * max(0, u - 1.5), red=go(u, .5, 1.1))))
    img = col.copy(); x, y = spotxy[0]
    def pin(c):
        if t > PIN - .22:
            if hit > 0:
                for i in range(7):                                              # cracks where it lands
                    a = i * .9 + .4; n = (34 + 23 * (i % 3)) * min(1, hit * 14)
                    c.move_to(x + 9 * math.cos(a), y + 9 * math.sin(a)); c.line_to(x + n * math.cos(a + .2), y + n * math.sin(a + .2))
                c.set_source_rgba(*rgba(INK_HEX)); c.set_line_width(6); c.stroke()
            pointer(c, x, y - 100 - 700 * drop ** 2, 2.3, .05 * math.exp(-9 * max(0, hit)) * math.sin(60 * max(0, hit)))
    img = over(img, drawn(pin))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx - x) / 800, (yy - y) / 1000)[..., None]
    fl = 1 + .04 * math.sin(t * 13) * math.sin(t * 7.3)
    img = img * np.array([1.06, .90, .70], np.float32) * np.clip(1.05 * fl - d * .95, .05, 1)
    img = img * min(1, .1 + u * 6)
    if hit > 0: img = img * (1 + .5 * math.exp(-hit * 14))
    town, state, year = spot.get('town'), spot.get('state'), str(spot.get('year', '') or '')
    big = (town or state or '').upper(); small = ', '.join(s for s in ((state if town else spot['country']) or spot['country'], year) if s).upper()
    def text(c):
        if u < 1.45: words(c, spot['country'].upper(), 540, 250, min(150, 1300 / (len(spot['country']) + 1)), a=min(1, u * 6) * (1 - go(u, 1.25, 1.45)))
        elif hit > 0 and big:
            p = 1 + .5 * math.exp(-12 * hit) * math.cos(16 * hit); words(c, big, 540, 240, min(150, 1300 / (len(big) + 1)) * p, '#e0a13c', min(1, hit * 14), -.03)
            words(c, small, 540, 372, min(72, 1500 / len(small)), a=go(hit, .22, .4))
    return over(img, drawn(text))


def frame(folder, t, spot):
    t = act(t)
    if t >= DIVE: img = place_frame(t, spot)
    else: img = _basement(folder, t, spot)
    if t < DIVE and t > DIVE - .3:                                              # fall into the winning country
        k = ((t - DIVE + .3) / .3) ** 2; s = 1 + 5 * k; acc = 0
        for i in range(4):
            q = s * (1 + .09 * i * k); acc = acc + cv2.warpAffine(img, np.float32([[q, 0, 540 - 540 * q], [0, q, 1130 - 1130 * q]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        img = acc / 4 * (1 - .85 * k)
    h = t - PIN
    if 0 < h < .4:                                                              # the hit shakes the screen
        a = 16 * math.exp(-h * 11); img = cv2.warpAffine(img, np.float32([[1, 0, a * math.sin(h * 95)], [0, 1, a * math.cos(h * 80)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    img = img + np.random.default_rng(int(t * FPS) % 5).normal(0, .009, (H, W, 1)).astype(np.float32)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def _basement(folder, t, spot):
    country = spot['country'].upper(); names = spot['wheel']; target = names.index(country); back = camera(t)
    img, z = room_at(folder, back)
    kb, kw = NEAR_BOY / (NEAR_BOY + back), NEAR_WHEEL / (NEAR_WHEEL + back)
    at = lambda x, y, k: (VP[0] + (x - VP[0]) * k, VP[1] + (y - VP[1]) * k)
    # ---- what the boy is doing ----
    won = t > STOP + .12
    mood = 'calm' if t < 2.35 else 'creepy' if t < 4.9 or won else 'curious'
    blink = max(math.exp(-((t - b) / .055) ** 2) for b in (1.55, 2.35, 4.9, 6.9, STOP + .12)); blink = blink if blink > .25 else 0
    look = (0, .75 * (1 - go(t, .95, 1.15)))
    if 2.5 < t < 4.3: look = (0, .5 * go(t, 2.9, 3.1) * (1 - go(t, 4.1, 4.3)))
    if 4.9 <= t <= STOP + .12: look = (.55 * math.sin(t * 9) * (1 - go(t, 6, 7.5)), .85)
    tilt = -.05 * go(t, 2.4, 3.2) + .09 * go(t, 5, 7.5) - .14 * go(t, STOP, STOP + .5)
    breath = 3.5 * math.sin(t * 2.3); lean = 14 * go(t, 3.55, 3.95) * (1 - go(t, 4.05, 4.5)) + 26 * go(t, 6.5, 8.6)
    bx, by = at(540, 560 + breath + lean, kb); bs = 1.62 * kb * (1 + .0016 * lean)
    wx, wy = at(540, 1500, kw); wr = 372 * kw
    # ---- hands: on the desk, then the rim, then the throw, then back to the desk ----
    rise, throw, rest = go(t, 2.55, 3.45), go(t, 3.98, 4.2), go(t, 4.12, 4.6)
    spots = []
    for q in (-1, 1):
        dx, dy = at(540 + q * 425, 1440, NEAR_BOY / (NEAR_BOY + back)); ds = 1.28 * mix(kb, kw, .3)
        ang = math.radians(50) * q + (turn(t, target) if t < SPIN else -.24)
        if q > 0: ang += math.radians(58) * throw
        rx, ry = wx + math.sin(ang) * wr * 1.07, wy - math.cos(ang) * wr * 1.07
        f = rise * (1 - rest); ix, iy = mix(dx, rx, f), mix(dy, ry, f) - 90 * kb * math.sin(math.pi * f) * (.9 if t < 4 else .5)
        spots.append((q, ix, iy, mix(ds, 1.28 * kw, f), mix(.1, .55, f) + (.5 * throw * f if q > 0 else 0), f))
    arms = lambda c: [sleeve(c, q, ((x - bx) / bs + q * 6, (y - by) / bs - 14)) for q, x, y, s, r, f in spots]
    def boy(c): c.translate(bx, by); c.scale(bs, bs); boy_at_wheel(c, mood, tilt, look=look, blink=blink)
    def boy_arms(c): c.translate(bx, by); c.scale(bs, bs); arms(c)
    b = drawn(boy); front = (z < NEAR_BOY + back).astype(np.float32)             # the desk hides his lower half
    keep = 1 - cv2.GaussianBlur(front, (0, 0), .9)[..., None]; b = (b[0] * keep, b[1] * keep)
    ar = drawn(boy_arms); b = (ar[0] + b[0] * (1 - ar[1]), ar[1] + b[1] * (1 - ar[1]))
    small = cv2.resize(b[1], (W // 4, H // 4)); sh = cv2.GaussianBlur(np.roll(small, (4, int(15 * kb)), (0, 1)), (0, 0), 6.5 * kb)
    img = img * (1 - .6 * cv2.resize(sh, (W, H))[..., None] * (z > NEAR_BOY + back)[..., None])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    shade = np.clip(1.1 - (xx - 330) / 1500 - np.clip(yy - 900, 0, None) / 2600, .5, 1.1)[..., None]
    warm = np.array([1.05, .96, .86], np.float32)
    img = over(img, b, shade * warm)
    if won:                                                                     # the red glow lights his face from below
        k = go(t, STOP + .12, STOP + .5) * (.92 + .08 * math.sin(t * 11)); col = np.array(RED, np.float32)
        lit = pool(540, wy - wr, 1000 * kb) ** .5; img = img * (1 - .45 * k * (1 - lit))
        img = img * (1 - .55 * k * lit * (1 - col)) + .34 * k * lit * col * (.25 + b[1] * .75)
    # ---- the wheel ----
    glow = target if won and (t > STOP + .55 or int((t - STOP) * 12) % 2) else None
    f = drawn(lambda c: (c.translate(wx, wy), c.scale(kw, kw), wheel_base(c, 372)))
    behind = drawn(lambda c: [hand(c, x, y, q, s, r, g) for q, x, y, s, r, g in spots if g < .5])
    d = turned(disc(names, glow), wx, wy, wr, turn(t, target), turn(act(real(t) + .6 / FPS), target))
    def top(c):
        c.save(); c.translate(wx, wy); c.scale(kw, kw); wheel_light(c, 372)
        pointer(c, 0, -402, .95, kick(t, target)); c.restore()
        for q, x, y, s, r, g in spots:
            if g >= .5: hand(c, x, y, q, s, r, g)
    p = drawn(top)
    f = (f[0] + behind[0] * (1 - f[1]), f[1] + behind[1] * (1 - f[1]))
    for l in (d, p): f = (l[0] + f[0] * (1 - l[1]), l[1] + f[1] * (1 - l[1]))
    small = cv2.resize(f[1], (W // 4, H // 4)); sh = cv2.resize(cv2.GaussianBlur(np.roll(small, (4, 5), (0, 1)), (0, 0), 4.5), (W, H))[..., None]
    img = img * (1 - .5 * sh * (1 - f[1])); img = over(img, f, np.clip(shade + .08, 0, 1.1) * warm)
    # ---- light ----
    flick = 1 + .035 * math.sin(t * 13) * math.sin(t * 7.3)
    if t < .62: flick = .34 if t < .2 or .29 < t < .37 or .46 < t < .5 else 1.05   # the lamp stutters on
    kl = 2.5 / (2.5 + back); far = np.hypot((xx - 500) / 760, (yy - 900) / 1180)[..., None]
    img = img * (1 - np.clip(far - .48, 0, 1) * 1.25).clip(.06, 1) * (.35 + .65 * flick) * (1 + .30 * back / FAR * (back > 0))
    g = np.array([1.0, .58, .22], np.float32); lamp, candle = at(86, 1112, kl), at(989, 1222, kl); cf = 1 + .12 * math.sin(t * 17) * math.sin(t * 5.1)
    glows = (1 - .30 * flick * pool(*lamp, 560 * kl) * g) * (1 - .75 * min(1, flick) * pool(*lamp, 170 * kl) * g) * (1 - .25 * cf * pool(*candle, 330 * kl) * g) * (1 - .8 * pool(*candle, 95 * kl * cf) * g)
    img = 1 - (1 - np.clip(img, 0, 1)) * glows
    # ---- words ----
    def text(c):
        a = 1 - go(t, 7.6, 8.1)
        if a > 0:
            words(c, 'WHAT IF YOU', 540, 190, 96 + 3 * (t - 3.6), a=a); words(c, 'WERE BORN...', 540, 302, 96 + 3 * (t - 3.6), '#e0a13c', a)
        k = t - STOP - .35
        if k > 0:
            pop = 1 + .55 * math.exp(-11 * k) * math.cos(16 * k); a = min(1, k * 12); size = min(156, 1250 / (len(country) + 1))
            words(c, '...IN THE' if country in THE else '...IN', 540, 120, 70, a=a); words(c, country + '?', 540, 226, size * pop, '#e0a13c', a, -.03)
    if t < 8.1 or t > STOP: img = over(img, drawn(text))
    return img


# ---- practice sound, made from scratch. The owner's own music and sounds replace this later. ----
def sound(spot, bed=True):
    """The opening's sound effects. bed=True adds the low hum under them."""
    sr = 44100; n = int(LENGTH * sr); tt = np.arange(n) / sr; r = np.random.default_rng(2); out = np.zeros(n)
    target = spot['wheel'].index(spot['country'].upper())
    def put(t, s, v): i = int(real(t) * sr); s = s[:max(0, n - i)]; out[i:i + len(s)] += s * v
    def hit(f, dec, dur): x = np.arange(int(dur * sr)) / sr; return np.sin(2 * np.pi * f * x) * np.exp(-x * dec)
    low = lambda x, k: np.convolve(x, np.ones(k) / k, 'same')
    if bed: out += .05 * np.sin(2 * np.pi * 46 * tt) * (1 + .4 * np.sin(2 * np.pi * .21 * tt)) + .035 * np.sin(2 * np.pi * 69.3 * tt + np.sin(tt * 1.3)) + .10 * low(r.normal(0, 1, n), 220)
    out += .018 * np.sin(2 * np.pi * (277 + 1.5 * np.sin(tt * 4)) * tt) * np.clip((tt - .8) / 1.2, 0, 1) * (tt < REAL[2])        # thin rising worry
    grid = np.arange(SPIN - .5, LENGTH, 1 / 2000); pos = np.floor(np.array([turn(x, target) for x in grid]) / STEP + .5)
    clicks = [grid[i + 1] for i in np.nonzero(np.diff(pos) > 0)[0]]
    for i, t in enumerate(clicks):                                              # one wooden tick for each peg that passes
        late = go(t, 5.5, STOP); tick = hit(900 + 90 * (i % 3), 95, .09) + .7 * hit(2100, 190, .09) + .5 * r.normal(0, 1, int(.09 * sr)) * np.exp(-np.arange(int(.09 * sr)) / sr * 420)
        put(t, tick, mix(.30, .85, late))
    x = np.arange(int(.9 * sr)) / sr; put(SPIN - .08, (r.normal(0, 1, len(x)) - low(r.normal(0, 1, len(x)), 9)) * np.sin(np.pi * np.clip(x / .9, 0, 1)) ** 2, .16)
    x = np.arange(int(1.3 * sr)) / sr; e = STOP + .35
    put(e, np.sin(2 * np.pi * (38 * x + 9 * (1 - np.exp(-x * 9)))) * np.exp(-x * 2.6), .6)
    for f, v in ((311, .10), (329.6, .09), (622, .05), (739, .035)): put(e, hit(f, 2.0, 1.3), v)
    x = np.arange(int(.5 * sr)) / sr; put(DIVE - .55, (r.normal(0, 1, len(x)) - low(r.normal(0, 1, len(x)), 15)) * (x / .5) ** 2 * np.exp(-np.clip(x - .42, 0, 1) * 60), .2)
    x = np.arange(int(1.4 * sr)) / sr; put(PIN, np.sin(2 * np.pi * (44 * x + 6 * (1 - np.exp(-x * 14)))) * np.exp(-x * 3.2), .6); put(PIN, hit(1250, 60, .1) + hit(520, 45, .1), .5)
    for f, v in ((207.6, .09), (220, .08), (233, .07), (466, .03)): put(PIN, hit(f, 1.6, 1.4), v)
    out *= np.clip(tt / .05, 0, 1) * np.clip((LENGTH - tt) / .25, 0, 1); out = np.tanh(out * 1.5); out *= .84 / np.abs(out).max()
    return out


def _job(a): cv2.setNumThreads(1); return frame(*a)


if __name__ == '__main__':
    folder, out = sys.argv[1:3]; spot = json.load(open(sys.argv[3])); spot.setdefault('wheel', world.wheel_for(spot['country']))
    world.place(*[spot.get(k) for k in ('country', 'state', 'town', 'lat', 'lon')])  # stop now if the place is unknown
    exrs = sorted(glob.glob(os.path.join(folder, 'p_*.exr'))); todo = [(f, FAR * (1 - i / (len(exrs) - 1))) for i, f in enumerate(exrs) if not os.path.exists(f[:-4] + '.npz')]
    with Pool(4) as pool_:
        pool_.map(prepare, todo)
        if out.endswith('.png'):
            fr = pool_.map(_job, [(folder, float(t), spot) for t in sys.argv[4:]])
            fr = [cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA) for f in fr]; fr += [np.zeros_like(fr[0])] * (-len(fr) % 4) if len(fr) > 4 else []; rows = [np.hstack(fr[i:i + 4]) for i in range(0, len(fr), 4)]
            cv2.imwrite(out, np.vstack(rows)[..., ::-1]); sys.exit()
        wav = out[:-4] + '.wav'; 
        with wave.open(wav, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((sound(spot) * 32767).astype('<i2').tobytes())
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                               '-c:v', 'libx264', '-crf', '19', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for f in pool_.imap(_job, [(folder, i / FPS, spot) for i in range(int(LENGTH * FPS))]): ff.stdin.write(f.tobytes())
        ff.stdin.close(); ff.wait()
