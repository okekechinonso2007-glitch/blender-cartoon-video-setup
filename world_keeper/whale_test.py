"""Example of a long camera move: two people on a rock in a storm. python3 tools/camera_example.py OUT.mp4   or   OUT.png 0.3 3 5 (single moments)"""
import math, os, random, subprocess, sys
import cv2, numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import person, rough, spec
from rich import *
DAD = spec(style='crop', hat='brim', wear='coat', top='#4a4438', top_dark='#26231e', trim='#9a8455', beard='#2b211c', width=1.04, length=1.06, skin='#8f6c4e')
GIRL = spec(style='long', wear='robe', width=.94, length=.94, top='#6b3531', top_dark='#3f1f20', trim='#b59a66', hair='#3a2018', skin='#a98562')
SECS, BOOM = 10.6, 6.9
TOP = [(-1380, 90), (-1330, -40), (-1120, -200), (-720, -352), (-250, -418), (200, -430), (800, -405), (1400, -330), (1850, -285), (2060, -430), (2160, -455), (2190, -380), (2300, -215), (2900, -60), (3500, 40), (3820, 20)]
LOW = [(3850, 110), (3400, 210), (2700, 420), (1900, 690), (1000, 880), (200, 930), (-500, 840), (-1050, 560), (-1330, 250)]


def key(t, *ks):
    """Smooth travel between (time, value) points."""
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return x + (y - x) * ease((t - a) / (b - a))
    return ks[-1][1]
def fly(t): u = max(0, t - BOOM - .12); return 5600 * (1 - math.exp(-u * 1.15)) if u else 0.0                                # how high the water has thrown them
def swell(t): return 20 * math.sin(t * 1.25)
def camera(t):
    """The cameraman: creeps in, thinks better of it, walks slowly back, waits... then is late looking up."""
    z = math.exp(key(t, (0, math.log(1.02)), (2.0, math.log(1.17)), (6.3, math.log(.176)), (BOOM + .25, math.log(.171)), (9.0, math.log(.40)), (SECS, math.log(.43))))
    x = key(t, (0, -40), (2.0, 20), (6.3, 1180), (BOOM + .25, 1210), (8.7, 60), (SECS, 0)); h = fly(t - .22)
    y = key(t, (0, -830), (2.0, -870), (6.3, -620), (BOOM + .25, -640)) if t < BOOM + .25 else -640 + (-430 - h - 260 + 640) * ease((t - BOOM - .25) / 1.5)
    j = 1 + 7 * math.exp(-max(0, t - BOOM) * 2.2) * (t > BOOM); hand = lambda a, b: math.sin(t * a) + .6 * math.sin(t * b + 1) + .35 * math.sin(t * a * 3.1)
    return Cam(x + 3.4 * j * hand(1.7, 2.9) / z, y + 3.4 * j * hand(2.1, 1.3) / z, z, roll=.007 * j ** .5 * hand(.9, 1.6) + key(t, (0, .025), (6.3, 0), (BOOM + .3, 0), (8.2, -.05), (SECS, .02)))


def seated(c, s, mood, look, blink, t, fly_=0.0, seed=1):
    """Sitting, hips at 0,0. In the air the arms and legs fly out."""
    k = math.sin(t * 9 + seed) * fly_
    for q in (-1, 1):                                                           # far to near: legs
        if fly_ < .5: L = [(q * 40, -30), (q * 92, -76), (q * 128, -52), (q * 116, 60), (q * 104, 150), (q * 58, 150), (q * 62, 50), (q * 30, 30)]; f = [(q * 50, 138), (q * 112, 138), (q * 142, 176), (q * 128, 192), (q * 50, 190)]
        else: d = 40 * k * q; L = [(q * 24, -40), (q * 84, -40), (q * 126, 90), (q * 96 + d, 230), (q * 52 + d, 228), (q * 58, 110), (q * 16, 30)]; f = [(q * 46 + d, 220), (q * 104 + d, 222), (q * 140 + d, 256), (q * 120 + d, 274), (q * 46 + d, 266)]
        part(c, L, '#37332f' if s is DAD else s['top'], '#1c1a1a' if s is DAD else s['top_dark'], '#6a6156', 10, 7); part(c, f, '#2a1f19', '#120d0b', '#6b523e', 6, 6)
    c.save(); c.translate(0, -470); c.rectangle(-400, -400, 800, 880); c.clip()
    if fly_ > .5:
        for q in (-1, 1): a = -.9 + .35 * k * q; x1, y1 = q * (150 + 130 * math.cos(a)), 200 + 170 * math.sin(a); part(c, [(q * 110, 160), (q * 120, 240), (x1 + q * 10, y1 + 34), (x1, y1 - 30)], s['top'], s['top_dark'], s['trim'], 10, 7); ellipse(c, x1 + q * 18, y1, 26, 28); c.set_source_rgba(*rgba(s['skin'])); c.fill_preserve(); stroke(c, w=6)
    person(c, s, mood, look=look, blink=blink); c.restore()
    if fly_ < .5:
        for q in (-1, 1): part(c, [(q * 176, -250), (q * 128, -260), (q * 104, -120), (q * 62, -62), (q * 84, -34), (q * 150, -90)], s['top'], s['top_dark'], s['trim'], 9, 7); part(c, [(q * 92, -72), (q * 50, -66), (q * 44, -36), (q * 84, -26)], s['skin'], s['dark'], s['lit'], 6, 6)
        r = random.Random(seed)
        for _ in range(60): x, y = r.uniform(-120, 120), r.uniform(-330, -120); c.move_to(x, y); c.line_to(x - 2, y + r.uniform(8, 20)); stroke(c, '#c3d6ea', 2, .45)   # wet cloth


def skin(c, t):
    r = random.Random(4); o = TOP + LOW; c.save(); smooth(c, o); c.set_source_rgba(*rgba('#47525b')); c.fill_preserve(); c.clip()
    smooth(c, [(-1400, 180), (-700, 300), (300, 330), (1500, 290), (2600, 180), (3900, 60), (3900, 1000), (-1400, 1000)]); fill(c, '#76848c'); smooth(c, [(-1400, 330), (-500, 560), (600, 640), (2000, 480), (2600, 1000), (-1400, 1000)]); fill(c, '#a3aeb0')
    for i in range(520):                                                        # mottled wet hide that passes for stone
        x = r.uniform(-1380, 3700) if i > 190 else r.gauss(0, 420); y = r.uniform(-430, 330); w = r.uniform(14, 95); smooth(c, [(x - w, y), (x - w * .2, y - w * .28), (x + w, y + w * .1), (x + w * .3, y + w * .34)]); fill(c, r.choice(('#353f47', '#59656e', '#2c353c', '#66737b')), .6)
    for i in range(150):
        x = r.uniform(-1300, 3300) if i > 46 else r.gauss(0, 420); y = r.uniform(-420, 250); d = r.uniform(40, 190); q = r.uniform(-.5, .5); smooth(c, [(x, y), (x + d * .4, y + d * (.2 + q * .3)), (x + d * .6, y + d * q * .6), (x + d, y + d * q)], False); stroke(c, r.choice(('#1b2228', '#8c9aa3', '#1b2228')), r.uniform(2, 5), .75)
    for i in range(17): y0 = 300 + i * 34; smooth(c, [(-1340 + i * 52, y0 - 40), (-700, y0 + 70 + i * 6), (100, y0 + 90 + i * 2), (900 - i * 20, y0 + 30)], False); stroke(c, '#4d595f', 9, .8); smooth(c, [(-1340 + i * 52, y0 - 30), (-700, y0 + 82 + i * 6), (100, y0 + 101 + i * 2), (900 - i * 20, y0 + 40)], False); stroke(c, '#c6ced0', 4, .6)
    for i in range(230):                                                        # barnacles, in colonies
        cx, cy = ((-1180, -60), (-300, -330), (330, -300), (-60, -170), (2080, -300), (900, -250), (-900, 130))[i % 7]; x, y, s = r.gauss(cx, 95), r.gauss(cy, 52), r.uniform(7, 21); ellipse(c, x, y, s, s * .86); c.set_source_rgba(*rgba(r.choice(('#b7b6a6', '#98998c', '#cfcdbb')))); c.fill_preserve(); stroke(c, INK, 3); ellipse(c, x, y - s * .1, s * .42, s * .34); fill(c, '#23282b')
        for a in range(5): c.move_to(x + s * .5 * math.cos(a * 1.26), y + s * .45 * math.sin(a * 1.26)); c.line_to(x + s * .9 * math.cos(a * 1.26), y + s * .8 * math.sin(a * 1.26))
        stroke(c, '#5d5f56', 2)
    c.restore(); smooth(c, o); stroke(c, INK, 13)
    for x0, y0, n in ((-420, -396, 9), (250, -424, 8), (480, -414, 7)):          # weed stuck to its back
        for i in range(n): x = x0 + i * 15; d = 50 + 34 * math.sin(i * 2.1); w = 9 * math.sin(t * 2 + i); smooth(c, [(x - 6, y0), (x - 9 + w, y0 + d * .5), (x + w * 1.6, y0 + d), (x + 6 + w, y0 + d * .5), (x + 6, y0)]); c.set_source_rgba(*rgba(('#3c4a2c', '#55623a', '#2b3822')[i % 3])); c.fill_preserve(); stroke(c, INK, 2.5)
    smooth(c, [(-1370, 120), (-1100, 200), (-800, 226), (-560, 300), (-420, 400)], False); stroke(c, INK, 18); smooth(c, [(-1360, 136), (-1100, 216), (-800, 242), (-570, 314)], False); stroke(c, '#c6ced0', 5, .5)
    op = ease((t - 5.3) / .45) * (1 - math.exp(-((t - 6.35) / .07) ** 2)); ex, ey = -430, 190                                   # the eye: it was watching all along
    smooth(c, [(ex - 120, ey + 6), (ex - 30, ey - 66), (ex + 80, ey - 48), (ex + 128, ey + 20), (ex + 30, ey + 70), (ex - 70, ey + 56)]); c.set_source_rgba(*rgba('#2a3238')); c.fill_preserve(); stroke(c, INK, 8)
    for i in range(3): smooth(c, [(ex - 130 - i * 16, ey + 30), (ex - 20, ey + 84 + i * 20), (ex + 130 + i * 12, ey + 40)], False); stroke(c, '#1b2228', 5)
    if op > .05: ellipse(c, ex + 6, ey + 4, 62, 50 * op); c.set_source_rgba(*rgba('#e9c063')); c.fill_preserve(); stroke(c, INK, 7); c.save(); ellipse(c, ex + 6, ey + 4, 62, 50 * op); c.clip(); ellipse(c, ex + 14, ey - 6, 30, 30); fill(c, '#7a4a18'); ellipse(c, ex + 14, ey - 6, 17, 22); fill(c, INK); ellipse(c, ex + 2, ey - 20, 9, 9); fill(c, '#fffbe6'); c.restore()
    else: smooth(c, [(ex - 66, ey + 2), (ex + 6, ey + 24), (ex + 76, ey + 6)], False); stroke(c, INK, 9)
def fin(c, t):
    w = 60 * math.sin(t * 1.1); pts = [(-150, 560), (220, 600), (420, 1050 + w), (560, 1560 + w), (470, 1650 + w), (240, 1420 + w), (-20, 1000 + w * .5)]; part(c, pts, '#3c4850', '#222b32', '#7e8f99', 40, 12); [(ellipse(c, x, y + w, 26, 20), fill(c, '#9fabad', .7)) for x, y in ((60, 1120), (160, 1270), (290, 1430), (400, 1580))]
def tail(c, t):
    k = 50 * math.sin(t * 1.1 + 1); c.save(); c.translate(3780, 60); c.rotate(-.18 + .05 * math.sin(t * 1.1))
    part(c, [(-90, 60), (40, -260), (-40, -520 + k), (-330, -760 + k), (-520, -800 + k), (-250, -930 + k), (90, -800 + k), (210, -640 + k), (350, -820 + k), (700, -900 + k), (930, -740 + k), (640, -720 + k), (380, -500 + k), (260, -240), (150, 70)], '#3f4b54', '#232c33', '#8799a5', 36, 13)
    for a, b in (((-60, -560), (-380, -830)), ((40, -600), (-180, -880)), ((370, -560), (720, -830)), ((280, -600), (500, -850))): c.move_to(a[0], a[1] + k); c.line_to(b[0], b[1] + k); stroke(c, '#1b2228', 7, .7)
    c.restore()


def waves(c, t, seed, y, amp, x0, x1, step, col, lit, foam=.6):
    r = random.Random(seed); n = int((x1 - x0) / step); ph = [r.uniform(0, 6) for _ in range(n + 1)]
    pts = [(x0 + i * step + 30 * math.sin(t * .9 + ph[i]), y + (amp * (.55 + .45 * math.sin(t * 1.3 + ph[i])) * (-1 if i % 2 else .45))) for i in range(n + 1)]; smooth(c, pts, False); c.line_to(x1, y + 12000); c.line_to(x0, y + 12000); c.close_path(); c.set_source_rgba(*rgba(col)); c.fill()
    for i in range(1, n, 2):                                                    # white caps blown off the tops
        x, yy = pts[i]; w = step * .55; smooth(c, [(x - w, yy + amp * .55), (x - w * .3, yy + 3), (x + w * .25, yy - 2), (x + w * .8, yy + amp * .42), (x + w * .2, yy + amp * .2), (x - w * .3, yy + amp * .28)]); fill(c, lit, foam)
        for j in range(4): smooth(c, [(x - w + j * 20, yy + amp * (.8 + j * .5)), (x, yy + amp * (.5 + j * .5)), (x + w, yy + amp * (.8 + j * .45))], False); stroke(c, lit, amp * .05, foam * .45)


def bolt(c, w, col):
    for pts, k in (([(150, -20), (190, 90), (128, 170), (176, 290), (96, 400), (130, 430), (70, 590), (108, 610), (40, 800), (64, 930)], 1), ([(176, 290), (262, 380), (238, 440), (310, 540)], .5), ([(96, 400), (30, 470), (46, 520), (-20, 620)], .5)):
        for i, p in enumerate(pts): (c.line_to if i else c.move_to)(*p)
        stroke(c, col, w * k, .9)


def frame(t):
    cam = camera(t); z = cam.scale(); air = ease((t - BOOM - .5) / 1.6); flash = max(math.exp(-((t - 3.3) / .07) ** 2), .8 * math.exp(-((t - 3.52) / .10) ** 2), math.exp(-((t - BOOM - .05) / .10) ** 2)); hz = cam.at(0, 0, 60)[1]
    my = 560 + (-cam.y - 800) * .05; img = night((760 - (cam.x) * .02, min(1500, my) - 120 + 120 * air, 150 + 130 * air), 110, '#050a18', '#31476a', 6, 1.35 - .75 * air, drift=t * 9)
    img = np.clip(img * (.80 + .15 * air) + flash * np.array([.34, .40, .52], np.float32) * up(np.clip(1.1 - GY / H, 0, 1))[..., None], 0, 1)
    if 3.2 < t < 3.66: img = over(img, drawn(lambda c: [bolt(c, w, col) for w, col in ((18, '#8fb4ff'), (6, '#ffffff'))]))
    near = ease((z - .25) / .6)
    for d, y, amp, st, col, lt, s in ((34, 0, 520, 1500, '#1d2c44', '#5f7ba0', 1), (16, 0, 420, 1150, '#1a2840', '#6d8ab0', 2), (8, 0, 300, 820, '#172439', '#7c99bd', 3), (3.6, 20, 190, 560, '#142034', '#8ea9c9', 4), (1.1, 30, 85, 300, '#101b2d', '#a5bdd8', 5)):
        sc = cam.scale(d); wid = 700 / sc; x0 = math.floor((cam.x - wid) / (2 * st)) * 2 * st if 0 else -26000 if d > 10 else -9000; img = over(img, cam.layer(lambda c: waves(c, t, s, y + swell(t * .9 + s), amp, x0, -x0, st, col, lt), d, 5.5 * near * min(1, d / 3)))
    img = mist(img, hz - 260, hz + 170, '#5b769c', .42, 3, t * 20)
    sw = swell(t); body = lambda f: (lambda c: (c.translate(0, sw), f(c, t)))
    if z < .6: img = over(img, wrap(cam.layer(body(tail)), (-.5, -1), '#b9d2f5', .6, max(2, 34 * z), .4, 150 * z))
    img = over(img, wrap(cam.layer(body(skin)), (-.5, -1), '#b9d2f5', .75, max(2, 12 * z ** .6), .45, max(8, 260 * z))); img = over(img, wrap(cam.layer(body(fin)), (-.5, -1), '#b9d2f5', .3, 3, .4, 20))
    h = fly(t); up_ = t > BOOM + .1; r = random.Random(9)
    def water(c):                                                               # the blow
        if not up_: return
        top = -430 + sw - h - 60; m = -430 + sw; n = 16; L, R_ = [], []
        for i in range(n + 1): u = i / n; y = m + (top - m) * u; w = 95 + 210 * u ** 1.5 + 24 * math.sin(t * 17 + i * 1.9); o = 40 * math.sin(t * 5 + i * .7) * u; L.append((o - w, y)); R_.append((o + w, y))
        for k_, col, a in ((1, '#7f9dbd', .75), (.72, '#b6cde2', .8), (.4, '#eef6fc', .85)): p = [((x + xx) / 2 - (xx - x) / 2 * k_, y) for (x, y), (xx, _) in zip(L, R_)] + [((x + xx) / 2 + (xx - x) / 2 * k_, y) for (x, y), (xx, _) in zip(L, R_)][::-1]; smooth(c, p); fill(c, col, a)
        for i in range(13): a_ = i * .52; s_ = 120 + 50 * math.sin(t * 13 + i * 2); ellipse(c, L[-1][0] * .5 + R_[-1][0] * .5 + 250 * math.cos(a_), top + 30 + 70 * math.sin(a_), s_, s_ * .8); fill(c, ('#b6cde2', '#eef6fc', '#dbe8f4')[i % 3], .8)   # it mushrooms at the top
        for i in range(60): x = r.uniform(-1, 1); y0 = (r.random() - t * 2.2 * (1 + r.random() * .2)) % 1; y = m + (top - m) * y0; d = r.uniform(80, 260); c.move_to(x * (90 + 200 * y0), y); c.line_to(x * (92 + 210 * y0), y + d); stroke(c, r.choice(('#ffffff', '#6e8fb3')), r.uniform(6, 20), .55)
    img = over(img, wrap(cam.layer(water), (.7, -.6), '#e6f1ff', .5, max(2, 24 * z), .3, 120 * z))
    def drops(c):
        for i in range(190 if up_ else 0):
            a, v, b = r.uniform(-1, 1), r.uniform(.25, 1.12), r.random(); u = (t * (.5 + b * .5) + b * 7) % 1.3; x = a * (160 + 900 * u); y = -430 - h * v - 700 * u + 1500 * u * u; s_ = r.uniform(7, 30); ellipse(c, x, min(0, y), s_, s_ * 1.5); fill(c, '#e3eefa', .75)
    img = over(img, cam.layer(drops))
    def two(c):
        for s, x, k, sd, q in ((DAD, -165, 1.0, 1, -1), (GIRL, 175, .80, 2, 1)):
            c.save(); f = ease((t - BOOM - .12) / .25); bob = 90 * math.sin(t * 2.6 + sd * 2) * min(1, h / 1500); c.translate(x * (1 + .45 * min(1, h / 2500)), -424 + sw - h + bob * f - (10 if s is GIRL else 0)); c.rotate(q * f * (.28 + .22 * math.sin(t * 2.1 + sd)) * min(1, h / 700)); c.scale(k, k)
            look = (key(t, (0, .2 * -q), (1.0, .2 * -q), (1.3, -.7 * q), (2.2, -.7 * q), (2.6, 0)), key(t, (0, 0), (5.6, 0), (6.2, .9), (BOOM, .9), (BOOM + .3, .5))); m = 'terror' if t > BOOM else 'scared' if s is GIRL or t > 5.9 else 'grim'
            seated(c, s, m, look, max(math.exp(-((t - b) / .06) ** 2) for b in (.8 + .2 * sd, 2.3 + .1 * sd, 4.1)), t, f, sd); c.restore()
    if not up_: sh = cam.layer(lambda c: (ellipse(c, 10, -392 + sw, 380, 46), fill(c, '#000000', .55)), 0, 12 * z); img = over(img, sh)
    img = over(img, wrap(cam.layer(two), (.6, -.7) if up_ else (-.6, -.8), '#cfe0f8', .85, max(1.6, 9 * z), .5, max(6, 70 * z)))
    # the sea in front: dark at first, clearer as we back away and see what is under it
    a0 = .965 - .57 * ease((t - 3.6) / 2.6)
    def front(c):
        r2 = random.Random(7); xs = [-5200 + i * 130 for i in range(90)]; pts = [(x, -8 + sw * .3 + 30 * math.sin(x * .011 + t * 1.6) + 15 * math.sin(x * .027 - t * 2.3)) for x in xs]; smooth(c, pts, False); c.line_to(6500, 9000); c.line_to(-5200, 9000); c.close_path()
        import cairocffi as cf; g = cf.LinearGradient(0, -40, 0, 2600); g.add_color_stop_rgba(0, *rgba('#27425f', a0 - .10)); g.add_color_stop_rgba(.25, *rgba('#142a44', a0)); g.add_color_stop_rgba(.55, *rgba('#091628', min(1, a0 + .22))); g.add_color_stop_rgba(1, *rgba('#040a14', 1)); c.set_source(g); c.fill()
        smooth(c, pts, False); stroke(c, '#d5e4f2', 15, .9); smooth(c, [(x, y + 26) for x, y in pts], False); stroke(c, '#7f9dbd', 9, .5)
        for i in range(240): x = r2.uniform(-5000, 6300) if i > 50 else r2.gauss(0, 500); y = r2.uniform(24, 150 if i <= 50 else 420) ; w = r2.uniform(20, 110); x += 24 * math.sin(t * 1.4 + i); smooth(c, [(x - w, y), (x, y - w * .12), (x + w, y + 3), (x, y + w * .08)]); fill(c, '#a9c3dc', .30)
        for i in range(26):                                                     # foam breaking against it
            x = (-1380 + i * 200) + 20 * math.sin(t * 2 + i); s_ = 30 + 26 * math.sin(t * 2.2 + i * 1.7) ** 2; [(ellipse(c, x + q * s_ * 1.1, -14 - s_ * (.5 if q else .9), s_ * (1 - .25 * abs(q)), s_ * .7), fill(c, '#dce9f5', .62)) for q in (-1, 0, 1)] if i < 19 else None
    img = over(img, cam.layer(front))
    def beam(c, x):
        import cairocffi as cf; g = cf.LinearGradient(0, cam.at(0, 0)[1], 0, cam.at(0, 3000)[1]); k = .12 * ease((.6 - z) / .3); g.add_color_stop_rgba(0, *rgba('#9cc2e6', k)); g.add_color_stop_rgba(1, *rgba('#9cc2e6', 0)); rough(c, [cam.at(x, 20), cam.at(x + 260, 20), cam.at(x + 1100, 3000), cam.at(x + 200, 3000)]); c.set_source(g); c.fill()
    if z < .6:                                                                  # moonbeams under the water
        b = drawn(lambda c: [(beam(c, x)) for x in range(-3400, 5400, 760)]); img = over(img, b)
        ex, ey = cam.at(-424, 194 + sw); img = glow(img, ex, ey, 480 * z, '#ffcf66', .55 * ease((t - 5.3) / .5))
    mx, my_ = 760 - cam.x * .02, min(1500, my) - 120 + 120 * air; img = light(img, [(540, 300, 1700, '#cfe0ff', .55), (mx, my_, 1100, '#dbe8ff', .10 * air)], (.60, .64, .74)); img = np.clip(img + flash * .10, 0, 1)
    rain = 1 - .55 * air
    def wet(c):
        q = random.Random(int(t * 30)); 
        for _ in range(int(190 * rain)): x, y, d = q.uniform(-100, W + 200), q.uniform(-100, H), q.uniform(40, 130); c.move_to(x, y); c.line_to(x - d * .26, y + d); stroke(c, '#b9cfe6', q.uniform(1.2, 3), .34)
    img = over(img, drawn(wet))
    if up_:                                                                     # water on the lens
        k = math.exp(-(t - BOOM - .1) * 1.3); q = random.Random(2); l = drawn(lambda c: [(ellipse(c, q.uniform(0, W), q.uniform(0, H) + 60 * (t - BOOM), q.uniform(8, 34), q.uniform(10, 44)), fill(c, '#dceaf7', .35 * k)) for _ in range(34)]); img = over(img, (soft(l[0], 3), soft(l[1], 3).reshape(H, W, 1)))
    return (np.clip(finish(img, int(t * 30), .6), 0, 1) * 255).astype(np.uint8)


def block(a):
    p, f0, f1 = a; q = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -threads 1 -crf 20 -preset veryfast -pix_fmt yuv420p {p}'.split(), stdin=subprocess.PIPE); [q.stdin.write(frame(f / 30).tobytes()) for f in range(f0, f1)]; q.stdin.close(); q.wait(); return p
def sound(path):
    import wave, mixer
    fx = [('rain', 0), ('wind', 0), ('water', 0), ('creak', 2.3), ('thunder', 3.45), ('growl', 5.2), ('heart', 5.7), ('hush', BOOM), ('bighit', BOOM), ('crash', BOOM + .02), ('roar', BOOM + .1), ('thunder', BOOM + .3)]
    y = mixer.mix('ffmpeg', '/nonexistent', SECS, np.zeros(1), [(0, SECS, fx, .7)], None, 'dread'); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(mixer.SR); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
if __name__ == '__main__':
    out = sys.argv[1]; cv2.setNumThreads(1)
    if out.endswith('.png'):
        from multiprocessing import Pool
        with Pool(4) as p: fr = p.map(frame, map(float, sys.argv[2:]))
        k = float(os.environ.get('K', .5)); fr = [cv2.resize(f[..., ::-1], None, fx=k, fy=k, interpolation=3) for f in fr]; m = int(os.environ.get('N', 4)); fr += [fr[0] * 0] * (-len(fr) % m); cv2.imwrite(out, np.vstack([np.hstack(fr[i:i + m]) for i in range(0, len(fr), m)]))
    else:
        from multiprocessing import Pool
        n = int(SECS * 30); ps = [(f'{out}.{i:03d}.ts', i, min(n, i + 20)) for i in range(0, n, 20)]
        with Pool(4) as p: fs = p.map(block, ps, 1)
        open(out + '.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in fs)); sound(out + '.wav')
        subprocess.run(f'ffmpeg -v error -y -f concat -safe 0 -i {out}.txt -i {out}.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart {out}'.split(), check=True); [os.remove(f) for f in fs + [out + '.txt', out + '.wav']]
