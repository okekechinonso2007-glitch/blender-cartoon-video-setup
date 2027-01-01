"""New-style sample pictures. python3 style_test.py hunter|bear|house OUT.png"""
import importlib.util, math, random, sys
import cv2, numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import fur, person, rough, spec
from rich import *
HUNTER = spec(style=None, hat='fur', old=1, width=1.0, length=1.12, beard='#8d8577', wear='straw', scar=True, skin='#836648', dark='#513a2a', brow=1.5)


def moonsnow(c, y=1000, seed=4, x0=-900, x1=2000, base='#8ea3bd'):
    r = random.Random(seed); pts = [(x0 + i * (x1 - x0) / 9, y + r.uniform(-34, 34)) for i in range(10)]; smooth(c, pts, False); c.line_to(x1, 3200); c.line_to(x0, 3200); c.close_path(); c.set_source_rgba(*rgba(base)); c.fill()
    for i in range(46):                                                         # drifts and little shadows in the snow
        x, yy = r.uniform(x0, x1), y + 60 + r.random() ** 1.3 * 900; w = 60 + (yy - y) * .5 * r.uniform(.5, 1.3); smooth(c, [(x - w, yy), (x, yy - w * .10), (x + w, yy + 4), (x, yy + w * .06)]); fill(c, r.choice(('#6d84a4', '#a9bcd2', '#7b92b0')), .45)
    for i in range(150): x, yy = r.uniform(x0, x1), y + 40 + r.random() * 1000; ellipse(c, x, yy, 2.4, 2); fill(c, '#f2f7fc', .8)


def hunter():
    cam = Cam(540, 960, 1.0, roll=-.02); img = night((215, 285, 118), clouds=.8)
    def wood(y, hs, seed):
        def f(c):
            r = random.Random(seed)
            for i in range(hs[0]): fir(c, -700 + i * 2500 / hs[0] + r.uniform(-50, 50), y + r.uniform(-20, 40), r.uniform(*hs[1:]), seed + i)
        return f
    img = over(img, wrap(cam.layer(wood(1090, (13, 560, 900), 3), 1.0, 4), (-1, -.7), k=.3)); img = mist(img, 700, 1250, '#6f8fbd', .8, 3)
    img = over(img, cam.layer(lambda c: moonsnow(c, 1060), .35, 2))
    def near(c): [fir(c, x, y, h, s) for x, y, h, s in ((-60, 1290, 1250, 8), (1130, 1340, 1500, 11))]; [grass(c, x, y, 8, 100, x) for x, y in ((240, 1290), (880, 1310), (985, 1270))]
    img = over(img, wrap(cam.layer(near, .18, 1.2), (-1, -.7), k=.45)); img = mist(img, 950, 1500, '#86a3c8', .45, 8)
    def man(c):
        c.translate(520, 800); c.scale(2.3, 2.3); person(c, HUNTER, 'grim', look=(-.35, .1)); r = random.Random(3)
        cape = [(-60, 150), (-150, 180), (-222, 330), (-250, 640), (250, 640), (222, 330), (150, 180), (60, 150)]
        strands(c, cape, 1500, lambda x, y: math.pi / 2 - x * .0016, lambda x, y, r: r.choice(('#b79a5f', '#8f7748', '#6b5733')) if x < 30 else r.choice(('#6b5733', '#4a3b23', '#2e2415')), 2, (26, 60), (1.3, 2.6))
        for y, d in ((232, 62), (372, 62)):                                     # two plaited rows
            for i in range(-24, 25): x = i * 10.5; yy = y + d * (x / 250) ** 2 * 1.1; (abs(x) > 215 and y < 300) or (ellipse(c, x, yy, 7, 9.5), c.set_source_rgba(*rgba('#a98b54' if x < 40 else '#5c4a2c')), c.fill_preserve(), stroke(c, INK, 2))
        bd = [(-90, 44), (-60, 84), (0, 84), (60, 84), (90, 44), (82, 120), (44, 196), (0, 222), (-44, 196), (-82, 120)]
        strands(c, fur(bd, 12, 4, 7), 620, lambda x, y: math.pi / 2 - x * .006, lambda x, y, r: r.choice(('#d9d6cc', '#b5b0a4', '#8b857a')) if x < 15 else r.choice(('#8b857a', '#5f5a54', '#3d3936')), 5, (18, 44), (1.2, 2.5))
        smooth(c, [(-30, 104), (-10, 99), (0, 102), (10, 99), (30, 107), (0, 110)]); fill(c, '#2a1715'); smooth(c, [(-24, 111), (0, 116), (24, 112)], False); stroke(c, '#7c5547', 4)
        strands(c, [(-62, 74), (0, 66), (62, 74), (52, 103), (0, 96), (-52, 103)], 170, lambda x, y: math.pi / 2 - (x / 60) * .9, lambda x, y, r: r.choice(('#e0ddd3', '#a8a296', '#6f6a62')), 8, (14, 30), (1.3, 2.4))
        hat = fur([(-120, -34), (-112, -120), (-50, -176), (50, -176), (112, -120), (120, -34), (60, -52), (-60, -52)], 11, 3, 8)
        strands(c, hat, 900, lambda x, y: math.pi / 2 - x * .009, lambda x, y, r: r.choice(('#a2835a', '#80633f', '#5d4630')) if x < 0 else r.choice(('#5d4630', '#3a2a1d', '#21170f')), 6, (14, 32), (1.3, 2.8))
        for q in (-1, 1): strands(c, fur([(q * 92, -50), (q * 124, -44), (q * 128, 60), (q * 104, 84), (q * 88, 30)], 8, 6, 7), 210, lambda x, y: math.pi / 2, lambda x, y, r: r.choice(('#9c7d55', '#6b5136', '#33261a')), 7, (12, 26), (1.3, 2.4))
        for _ in range(34):                                                     # skin: pores, lines and age spots
            x, y = r.uniform(-74, 74), r.uniform(28, 78); ellipse(c, x, y, r.uniform(.8, 2), r.uniform(.8, 1.8)); fill(c, '#3d2a1e', .5)
        for q in (-1, 1):
            for i in range(5): smooth(c, [(q * (72 + i), 6 + i * 6), (q * (84 + i * 1.5), 4 + i * 11)], False); stroke(c, INK, 1.7, .6)
            smooth(c, [(q * 20, 48), (q * 44, 56), (q * 68, 46)], False); stroke(c, '#2c1d15', 1.8, .7); smooth(c, [(q * 26, 55), (q * 46, 63), (q * 64, 55)], False); stroke(c, '#2c1d15', 1.4, .55)
            ellipse(c, q * 41 - 9, -7, 3, 4); fill(c, '#ffffff')
        smooth(c, [(51, -60), (55, 8), (46, 66)], False); stroke(c, '#e0a98e', 1.8, .8); smooth(c, [(-70, 22), (-60, 46), (-66, 64)], False); stroke(c, '#b07c62', 3)
        def lying(pts, n, seed, s0):                                            # snow caught in the fur and straw, in clumps
            q = random.Random(seed)
            for _ in range(n): u = q.random() * (len(pts) - 1); a, b = pts[int(u)], pts[int(u) + 1]; u %= 1; x, y = a[0] + (b[0] - a[0]) * u + q.gauss(0, 3), a[1] + (b[1] - a[1]) * u + abs(q.gauss(0, 7)); ellipse(c, x, y, q.uniform(.5, 1.6) * s0, q.uniform(.35, .9) * s0); fill(c, q.choice(('#dde7f1', '#c2d1e2', '#a9bdd4')), .9)
        lying([(-112, -128), (-84, -156), (-50, -180), (0, -184), (48, -180), (84, -156)], 150, 3, 7); lying([(-206, 262), (-180, 212), (-146, 178), (-112, 160)], 90, 4, 6); lying([(112, 160), (150, 180), (190, 226)], 60, 5, 5)
        for _ in range(60): x = r.uniform(-76, 76); y = r.uniform(104, 200); abs(x) < 92 - y * .3 and (ellipse(c, x, y, 2, 2), fill(c, '#f4f8fb', .8))
    lay = wrap(cam.layer(man), (-1, -.55), '#b9d2f5', .8, 8, .55, 90); img = over(img, lay)
    def gun(c):
        c.translate(905, 1330); c.rotate(.07); c.rectangle(-18, -900, 26, 760); c.set_source_rgba(*rgba('#4a4d52')); c.fill_preserve(); stroke(c, w=6); c.rectangle(-13, -900, 5, 760); fill(c, '#9fb3c8')
        for y in (-820, -560, -300): c.rectangle(-26, y, 42, 20); c.set_source_rgba(*rgba('#7c6a48')); c.fill_preserve(); stroke(c, w=4)
        st = [(-22, -330), (-46, 80), (-70, 480), (60, 520), (46, 60), (14, -330)]; part(c, st, '#6a452c', '#3c2617', '#a8764a', 16, 7); strands(c, st, 240, lambda x, y: math.pi / 2 + .03, lambda x, y, r: r.choice(('#8d5f3c', '#2b1a10', '#52341f')), 4, (50, 140), (1.2, 2.6), .7)
        for i in range(4): part(c, [(-62, -40 + i * 44), (30, -48 + i * 44), (50, -28 + i * 44), (30, -6 + i * 44), (-60, 0 + i * 44)], HUNTER['skin'], HUNTER['dark'], HUNTER['lit'], 7, 6); smooth(c, [(-10, -38 + i * 44), (-4, -26 + i * 44), (-10, -12 + i * 44)], False); stroke(c, INK, 2.2, .7); ellipse(c, 34, -28 + i * 44, 9, 11); fill(c, '#b99a78')
    img = over(img, wrap(cam.layer(gun), (-1, -.5), '#b9d2f5', .8, 6, .4, 30))
    img = light(img, [(200, 420, 1500, '#cfe0ff', .78), (1000, 1250, 900, '#ffab5c', .50)], (.40, .43, .52)); img = glow(img, 470, 1060, 210, '#b9c9dc', .30); img = glow(img, 400, 1010, 150, '#cad7e6', .24)
    img = over(img, drawn(lambda c: flakes(c, 190, 1))); b = drawn(lambda c: bokeh(c, 11, 1)); return finish(over(img, (soft(b[0], 7), soft(b[1], 7).reshape(H, W, 1))))


def side_bear(c, col=('#8a6444', '#6a4a31', '#4a3222', '#2c1d14', '#170f0b')):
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
    for ex, ey, s in ((-96, -36, 1), (-172, -40, .7)): ellipse(c, ex, ey, 30 * s, 24 * s); fill(c, '#0d0808'); ellipse(c, ex - 3, ey, 15 * s, 14 * s); fill(c, '#ffb63e'); ellipse(c, ex - 5, ey, 5 * s, 9 * s); fill(c, INK); smooth(c, [(ex - 32 * s, ey - 12), (ex, ey - 26 * s), (ex + 34 * s, ey - 24 * s)], False); stroke(c, '#150d09', 11 * s)
    for i in range(3): smooth(c, [(-40 + i * 26, -96), (-26 + i * 26, -40), (-34 + i * 26, 16)], False); stroke(c, '#c08c74', 5)   # old scars
    c.restore()
    r = random.Random(2); top = [(-300, -586), (-170, -656), (-20, -616), (160, -566), (340, -566), (450, -490)]
    for _ in range(230): u = r.random() * 5; a, b = top[int(u)], top[int(u) + 1]; u %= 1; ellipse(c, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + abs(r.gauss(0, 13)), r.uniform(4, 13), r.uniform(3, 7)); fill(c, r.choice(('#dbe6f1', '#b9cade')), .85)

def bear():
    cam = Cam(540, 960, 1.0, roll=.015); mx, my, mr = 640, 520, 290; img = night((mx, my, mr), clouds=.75, seed=6)
    def far(c): r = random.Random(4); [fir(c, -700 + i * 190, 1130 + r.uniform(-20, 20), r.uniform(430, 720) * (1.25 if abs(i * 190 - 1240) > 420 else .55), i) for i in range(14)]
    img = over(img, wrap(cam.layer(far, .6, 3), (.2, -1), k=.35)); img = mist(img, 800, 1230, '#7f9fcc', .8, 5)
    def hill(c):
        moonsnow(c, 1030, 7); r = random.Random(1)
        for i in range(9): x, y = 1010 - i * 20 + (i % 2) * 54, 1110 + i * 58; s = .6 + i * .10; ellipse(c, x, y, 30 * s, 17 * s); fill(c, '#47607f', .9); [(ellipse(c, x - 20 * s + j * 13 * s, y - 20 * s, 5 * s, 6 * s), fill(c, '#47607f', .9)) for j in range(4)]   # its tracks
    img = over(img, cam.layer(hill))
    sh = cam.layer(lambda c: (c.translate(600, 1064), c.transform(__import__('cairocffi').Matrix(.80, 0, -.42, -.55, 0, 0)), side_bear(c)), 0, 7); img = img * (1 - .72 * sh[1] * np.array([1, .86, .66], np.float32))   # moon shadow towards us
    img = over(img, wrap(cam.layer(lambda c: (c.translate(600, 1064), c.scale(.80, .80), side_bear(c))), (.25, -1), '#d5e5ff', 1.0, 8, .35, 70))
    def tufts(c): r = random.Random(8); [grass(c, r.uniform(0, 1080), y, 9, 60 + (y - 1040) * .16, int(y), '#6b6448') for y in range(1086, 1600, 46)]
    img = over(img, wrap(cam.layer(tufts), (.2, -1), k=.5)); img = light(img, [(mx, my + 250, 1250, '#dbe8ff', .85)], (.50, .55, .68))
    bx, by = 600 - .8 * 530, 1064 - .8 * 455; img = glow(img, bx + 30, by, 70, '#ffb13a', .38)
    for i, (x, y, s) in enumerate(((60, 745, 80), (10, 690, 110), (70, 640, 120))): img = glow(img, x, y, s, '#c4d5ea', .30)                                  # its breath
    img = mist(img, 1000, 1330, '#9db8dc', .34, 9); img = over(img, drawn(lambda c: flakes(c, 210, 2)))
    def man(c):                                                                 # the hunter, from behind, close to the lens
        cp = [(560, 1600), (650, 1510), (800, 1470), (960, 1500), (1070, 1590), (1160, 1990), (420, 1990)]; part(c, cp, '#57482f', '#2c2418', '#9a8252', 20, 8); strands(c, cp, 900, lambda x, y: math.pi / 2 - (x - 800) * .002, lambda x, y, r: r.choice(('#8f7748', '#5f4e30', '#2e2415')), 2, (40, 90), (2, 4))
        h = fur([(680, 1500), (668, 1400), (720, 1300), (800, 1276), (884, 1300), (934, 1400), (922, 1500), (800, 1530)], 16, 3, 8); rough(c, h); c.set_source_rgba(*rgba('#4b3a2c')); c.fill_preserve(); stroke(c, w=8); strands(c, h, 620, lambda x, y: math.pi / 2 - (x - 800) * .006, lambda x, y, r: r.choice(('#93754e', '#5d4630', '#21170f')), 4, (22, 46), (2, 4)); smooth(c, [(702, 1330), (760, 1276), (830, 1268), (900, 1310), (840, 1300), (760, 1306)]); fill(c, '#d5e0ec')
        for w, col in ((30, INK), (18, '#5b6168')): c.move_to(640, 1560); c.line_to(372, 1196); stroke(c, col, w)
        c.move_to(634, 1552); c.line_to(370, 1192); stroke(c, '#b4c8dd', 4); part(c, [(600, 1620), (560, 1540), (590, 1500), (720, 1560), (760, 1680)], '#57482f', '#2c2418', '#9a8252', 12, 8); [part(c, [(548 + i * 17, 1490 - i * -13), (566 + i * 17, 1470 + i * 13), (592 + i * 17, 1492 + i * 13), (584 + i * 17, 1520 + i * 13), (560 + i * 17, 1516 + i * 13)], '#836648', '#513a2a', '#c39a68', 5, 5) for i in range(4)]
    img = over(img, wrap(cam.layer(man, 0, 2.6), (-.2, -1), '#a9c6f2', .55, 9, .3, 50) )
    b = drawn(lambda c: bokeh(c, 9, 2)); return finish(over(img, (soft(b[0], 7), soft(b[1], 7).reshape(H, W, 1))))


def _room():
    """The whole house floor from straight above, 1500 wide and 4300 long: door at the bottom, the family at the top."""
    r = random.Random(5); S = []
    def floor(c):
        for i in range(-2, 11):
            x = i * 165; y = -400 - r.uniform(0, 500)
            while y < 4700:
                L = r.uniform(700, 1300); c.rectangle(x, y, 165, L); c.set_source_rgba(*rgba(r.choice(('#5f4733', '#57412f', '#674e38', '#503b2a')))); c.fill_preserve(); stroke(c, '#16100c', 7); c.rectangle(x + 5, y + 4, 4, L - 8); fill(c, '#8f6d4c', .55)
                for _ in range(11): gx, gy, gl = x + r.uniform(18, 150), y + r.uniform(10, L - 200), r.uniform(80, 260); smooth(c, [(gx, gy), (gx + r.uniform(-7, 7), gy + gl * .5), (gx + r.uniform(-4, 4), gy + gl)], False); stroke(c, '#2b1d14', r.uniform(1.5, 3.2), .7)
                if r.random() < .6: kx, ky = x + r.uniform(40, 125), y + r.uniform(80, L - 80); [(ellipse(c, kx, ky, 15 - j * 5, 23 - j * 7), stroke(c, '#22160f', 2.6, .85)) for j in range(3)]
                for yy in (y + 22, y + L - 22): [(ellipse(c, x + q, yy, 5, 5), fill(c, '#0f0b09'), ellipse(c, x + q - 1.5, yy - 1.5, 1.6, 1.6), fill(c, '#a08a6c')) for q in (30, 135)]
                y += L
    S.append(floor)
    def stain(c):                                                               # dark and quiet: a dragged trail, never more than that
        path = [(560, 3080), (640, 2800), (820, 2520), (1010, 2240), (1040, 1960), (930, 1680), (800, 1420), (770, 1180)]; q = random.Random(8)
        fine = []
        for (ax, ay), (bx, by), (cx, cy), (dx, dy) in zip([path[0]] + path, path, path[1:], path[2:] + [path[-1]]):
            for k in range(14): u = k / 14; f = lambda a, b, c_, d: .5 * (2 * b + (c_ - a) * u + (2 * a - 5 * b + 4 * c_ - d) * u * u + (3 * b - a - 3 * c_ + d) * u ** 3); fine.append((f(ax, bx, cx, dx), f(ay, by, cy, dy)))
        for j in range(64):                                                     # like a dry brush: bristles that start, thin out and stop
            o = q.gauss(0, 34); i = q.randrange(-6, len(fine) - 6); n = q.randrange(8, 34); seg = [(x + o * (1 + .25 * math.sin(y * .006)) + q.gauss(0, 1.5), y) for x, y in fine[max(0, i):i + n]]
            if len(seg) > 2: smooth(c, seg, False); stroke(c, q.choice(('#240607', '#330a0a', '#3f0c0c')), q.uniform(3, 20), q.uniform(.35, .8))
        for x, y, w in ((1030, 2130, 78), (905, 1620, 60), (600, 2950, 70)):
            for j in range(9): ellipse(c, x + q.gauss(0, w * .55), y + q.gauss(0, w * .5), w * q.uniform(.3, .8), w * q.uniform(.25, .6)); fill(c, '#2c0809', .62)
        for _ in range(70): i = q.randrange(7); u = q.random(); x = path[i][0] * (1 - u) + path[i + 1][0] * u + q.gauss(0, 85); y = path[i][1] * (1 - u) + path[i + 1][1] * u; s = q.random() ** 3 * 10 + 2; ellipse(c, x, y, s, s * q.uniform(.8, 1.4)); fill(c, '#330809', .8)
        for k, (x, y) in enumerate(((430, 2870), (610, 2540), (760, 2230))):    # wet bear tracks beside it
            c.save(); c.translate(x, y); c.rotate(.35); ellipse(c, 0, 0, 62, 46); fill(c, '#1d1210', .78); [(ellipse(c, -52 + j * 26, -62 - 10 * (1 - abs(j - 2) / 2), 13, 16), fill(c, '#1d1210', .8), c.move_to(-52 + j * 26, -88), c.line_to(-54 + j * 27, -122), stroke(c, '#1d1210', 5, .8)) for j in range(5)]; c.restore()
    S.append(stain); return S


def _things(c):
    r = random.Random(12)
    # door sill, blown snow, slippers
    c.rectangle(-400, 3990, 2400, 90); c.set_source_rgba(*rgba('#3d2c20')); c.fill_preserve(); stroke(c, w=9); c.rectangle(-400, 4080, 2400, 900); fill(c, '#9db2cb')
    for pts, col in (([(60, 4110), (200, 4010), (380, 3950), (520, 3880), (690, 3850), (830, 3900), (1000, 3930), (1180, 4010), (1330, 4110)], '#8ea5c0'), ([(160, 4130), (330, 4030), (480, 3985), (660, 3930), (800, 3970), (980, 4000), (1210, 4130)], '#b4c5d8')): smooth(c, pts); c.line_to(1400, 4300); c.line_to(0, 4300); fill(c, col)
    for _ in range(60): x, y = r.uniform(-200, 1700), r.uniform(4110, 4700); w = r.uniform(50, 190); smooth(c, [(x - w, y), (x, y - w * .12), (x + w, y), (x, y + w * .07)]); fill(c, r.choice(('#7f96b2', '#c5d3e2')), .5)
    for k in range(5): x, y = 560 + (k % 2) * 190, 4180 + k * 92; ellipse(c, x, y, 62, 46); fill(c, '#5d7594', .85); [(ellipse(c, x - 52 + j * 26, y - 62, 12, 14), fill(c, '#5d7594', .85)) for j in range(5)]
    for _ in range(240): x, y = r.gauss(680, 230), 3960 - abs(r.gauss(0, 150)); ellipse(c, x, y, r.uniform(2, 8), r.uniform(2, 6)); fill(c, '#cbd8e6', .85)
    def slipper(x, y, s, a, k):
        c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); so = [(-62, -150), (-76, -40), (-62, 110), (0, 158), (62, 110), (76, -40), (62, -150), (0, -176)]; c.save(); c.translate(14, 18); smooth(c, so); fill(c, '#080505', .6); c.restore()
        part(c, so, '#b08d55', '#6d5531', '#dcbc80', 14, 7); c.save(); smooth(c, so); c.clip()
        for j in range(26): yy = -176 + j * 13; smooth(c, [(-80, yy + 8), (-30, yy), (30, yy + 8), (80, yy)], False); stroke(c, '#5b4526', 3, .9); [(c.move_to(-76 + i * 17 + (j % 2) * 8, yy + 2), c.line_to(-70 + i * 17 + (j % 2) * 8, yy + 10), stroke(c, '#e2c68f', 2.2, .7)) for i in range(10)]
        c.restore()
        for w, col in ((25, INK), (16, k)): smooth(c, [(-66, 30), (-34, -50), (0, -96), (34, -50), (66, 30)], False); stroke(c, col, w)
        smooth(c, [(-62, 22), (-32, -54), (0, -98)], False); stroke(c, '#e0847a', 3, .7); c.restore()
    slipper(470, 3560, 1.12, -.10, '#8c2f2a'); slipper(650, 3540, 1.12, .06, '#8c2f2a'); slipper(840, 3600, .74, .05, '#3f5a78'); slipper(985, 3490, .74, 1.15, '#3f5a78')
    # the sunken fire, kettle, a broken bowl, a wooden horse
    c.rectangle(90, 1840, 560, 560); c.set_source_rgba(*rgba('#2b1e15')); c.fill_preserve(); stroke(c, w=12); c.rectangle(120, 1870, 500, 500); c.set_source_rgba(*rgba('#8a6a48')); c.fill_preserve(); stroke(c, w=6); c.rectangle(162, 1912, 416, 416); c.set_source_rgba(*rgba('#45413d')); c.fill_preserve(); stroke(c, w=9)
    for _ in range(260): x, y = r.uniform(175, 565), r.uniform(1925, 2315); ellipse(c, x, y, r.uniform(3, 16), r.uniform(3, 9)); fill(c, r.choice(('#6a645d', '#35312e', '#7d766d')), .6)
    for a in (.3, 1.4, 2.5, 3.9, 5.2): x0, y0, x1, y1 = 370 + 46 * math.cos(a), 2120 + 46 * math.sin(a), 370 + 175 * math.cos(a), 2120 + 175 * math.sin(a); [(c.move_to(x0, y0), c.line_to(x1, y1), stroke(c, col, w)) for w, col in ((48, INK), (35, '#3c2a20'))]; c.move_to(x0, y0); c.line_to(x0 * .6 + x1 * .4, y0 * .6 + y1 * .4); stroke(c, '#e0632a', 20, .9)
    for _ in range(60): x, y = r.gauss(370, 42), r.gauss(2120, 42); ellipse(c, x, y, r.uniform(4, 12), r.uniform(4, 10)); fill(c, r.choice(('#ff9a3c', '#d9481c', '#ffd27a')), .9)
    c.save(); c.translate(1210, 2640); c.rotate(.5); ellipse(c, 14, 16, 120, 112); fill(c, '#080505', .55); ellipse(c, 0, 0, 116, 108); c.set_source_rgba(*rgba('#2f3236')); c.fill_preserve(); stroke(c, w=9); ellipse(c, -4, -6, 74, 68); c.set_source_rgba(*rgba('#3d4146')); c.fill_preserve(); stroke(c, w=6); ellipse(c, -4, -8, 17, 16); c.set_source_rgba(*rgba('#8a7a52')); c.fill_preserve(); stroke(c, w=5); part(c, [(100, -22), (176, -14), (180, 12), (102, 24)], '#2f3236', '#1a1c1f', '#6d7a88', 5, 7)
    [(ellipse(c, 92 * math.cos(i * .42), 86 * math.sin(i * .42), 6, 6), fill(c, '#5a626b')) for i in range(15)]; smooth(c, [(-70, -50), (-40, -80), (10, -90)], False); stroke(c, '#8fa3b8', 6, .8); c.restore()
    smooth(c, [(1140, 2790), (1060, 2870), (1120, 2990), (1260, 3010), (1330, 2900), (1240, 2800)]); fill(c, '#1c1917', .5); smooth(c, [(1150, 2850), (1120, 2910), (1180, 2950), (1160, 2890)]); fill(c, '#8ea3bd', .35)
    for pts in ([(200, 2640), (290, 2610), (330, 2690), (250, 2730), (190, 2710)], [(350, 2620), (420, 2650), (390, 2720), (350, 2700)], [(270, 2780), (330, 2760), (350, 2820), (290, 2830)]): part(c, pts, '#8d9aa3', '#58646d', '#d3dde4', 8, 6); m = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)); ellipse(c, m[0], m[1], 15, 9); stroke(c, '#2d4a78', 5)
    for _ in range(50): ellipse(c, r.gauss(310, 90), r.gauss(2880, 50), 5, 3.4); fill(c, '#d9ceb0')


def _family(c):
    """The mother and the boy, under one quilt. No faces and no wounds: only her hand over his."""
    r = random.Random(3); mat = [(330, 300), (1230, 270), (1270, 1290), (300, 1310)]; rough(c, [(x + 16, y + 22) for x, y in mat]); fill(c, '#080505', .6); rough(c, mat); c.set_source_rgba(*rgba('#8b7c50')); c.fill_preserve(); stroke(c, w=10)
    c.save(); rough(c, mat); c.clip()
    for i in range(125): y = 262 + i * 8.5; c.move_to(290, y + 8); c.line_to(1290, y); stroke(c, r.choice(('#5f5433', '#a59767', '#6f6340')), 2.6, .7)
    c.restore(); c.move_to(372, 302); c.line_to(345, 1308); stroke(c, '#28303a', 40); c.move_to(1190, 274); c.line_to(1226, 1290); stroke(c, '#28303a', 40)
    def hair(x, y, s, bun, a):
        c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); pts = [(-118, 20), (-112, -76), (0, -134), (112, -76), (118, 20), (96, 110), (-96, 110)]; part(c, pts, '#1f191b', '#0d0a0c', '#4a3f45', 12, 8)
        strands(c, pts, 420, lambda x, y: math.atan2(y + 50, x) if bun else math.pi / 2 + x * .002, lambda x, y, r: r.choice(('#54484f', '#332a2e', '#0c090b')), 2, (34, 80), (1.8, 3.4))
        if bun: ellipse(c, 6, -66, 54, 48); c.set_source_rgba(*rgba('#1a1517')); c.fill_preserve(); stroke(c, w=7); [(ellipse(c, 6, -66, 42 - j * 11, 37 - j * 10), stroke(c, '#5c4f56', 3, .8)) for j in range(4)]; c.move_to(-66, -92); c.line_to(84, -42); stroke(c, INK, 13); c.move_to(-66, -92); c.line_to(84, -42); stroke(c, '#a5803f', 7)
        c.restore()
    part(c, [(480, 470), (720, 448), (1060, 470), (1070, 560), (470, 570)], '#a39676', '#6b6049', '#d6caa6', 12, 7); hair(650, 500, .98, 1, .10); hair(930, 590, .74, 0, -.22)
    q = [(450, 640), (560, 596), (700, 622), (860, 672), (1010, 660), (1110, 712), (1150, 900), (1170, 1230), (1000, 1262), (780, 1236), (560, 1268), (410, 1232), (424, 900)]; c.save(); c.translate(20, 26); smooth(c, q); fill(c, '#060404', .6); c.restore(); part(c, q, '#3d5068', '#222e3e', '#7d95b3', 26, 10)
    c.save(); smooth(c, q); c.clip()
    for i in range(7):
        for j in range(8):                                                      # patchwork quilt
            x, y = 400 + i * 116, 600 + j * 92; col = ('#4a5f7a', '#5c3a38', '#3a4a5e', '#6d6247', '#2f3d4f')[(i * 3 + j * 2) % 5]; rough(c, [(x + 4, y + 8 * math.sin(i)), (x + 112, y + 8 * math.sin(i + 1)), (x + 112, y + 88 + 8 * math.sin(i + 1)), (x + 4, y + 88 + 8 * math.sin(i))]); fill(c, col, .8)
            for k in range(7): c.move_to(x + 8 + k * 16, y + 4); c.line_to(x + 17 + k * 16, y + 4); c.move_to(x + 3, y + 8 + k * 13); c.line_to(x + 3, y + 15 + k * 13); stroke(c, '#c3b48c', 2.6, .75)
            if (i + j) % 3 == 0: [(ellipse(c, x + 58, y + 46, 9 + k * 9, 9 + k * 9), stroke(c, '#b9c4cf', 2.4, .5)) for k in range(3)]
    for pts in ([(560, 620), (600, 800), (580, 1000), (610, 1250)], [(740, 640), (770, 820), (745, 1240)], [(930, 690), (965, 850), (950, 1050), (985, 1250)], [(840, 690), (850, 900), (880, 1230)]):
        smooth(c, pts, False); stroke(c, '#131a24', 20, .45); smooth(c, [(x - 20, y) for x, y in pts], False); stroke(c, '#93a9c4', 7, .35)
    c.restore()
    def sleeve(pts, a, b, d): smooth(c, [(x + 10, y + 14) for x, y in pts]); fill(c, '#070505', .45); part(c, pts, a, b, d, 10, 8)
    sleeve([(905, 640), (985, 650), (962, 760), (915, 830), (862, 800), (888, 742)], '#4c6173', '#2c3a47', '#7c93a8'); part(c, [(868, 800), (914, 828), (890, 872), (842, 884), (824, 850)], '#b08a66', '#7a5c42', '#d8b48a', 7, 6)
    sleeve([(640, 600), (738, 620), (764, 740), (792, 806), (736, 842), (680, 760)], '#6d4442', '#432a2a', '#a06a62')
    c.save(); c.translate(820, 856); c.rotate(.42); part(c, [(-82, -24), (-24, -34), (22, -30), (30, 28), (-26, 38), (-80, 24)], '#a08060', '#6c523b', '#cfa77d', 9, 7)
    for i in range(4): part(c, [(8, -33 + i * 17), (54, -36 + i * 17), (68, -28 + i * 17), (54, -18 + i * 17), (8, -17 + i * 17)], '#a08060', '#6c523b', '#cfa77d', 4, 5); ellipse(c, 58, -28 + i * 17, 6, 4.5); fill(c, '#d9bd9a'); smooth(c, [(22, -32 + i * 17), (26, -26 + i * 17), (22, -20 + i * 17)], False); stroke(c, INK, 2, .6)
    part(c, [(-30, 26), (16, 30), (40, 46), (30, 58), (-8, 54), (-36, 42)], '#a08060', '#6c523b', '#cfa77d', 5, 5); c.restore()
    smooth(c, q[:6], False); stroke(c, INK, 32); smooth(c, q[:6], False); stroke(c, '#c5b891', 21)


def house(cam, t=0.0):
    img = np.zeros((H, W, 3), np.float32); S = _room(); k = cam.scale()
    for f in S: img = over(img, cam.layer(f))
    img = over(img, wrap(cam.layer(_things), (-.3, 1), '#b9d2f5', .35, 5 * k, .2, 26 * k)); img = over(img, wrap(cam.layer(_family), (-1, 1), '#ffb36b', .30, 6 * k, .30, 40 * k))
    P = lambda x, y, r, col, s: (*cam.at(x, y), r * k, col, s)
    L = np.zeros((H // 4, W // 4), np.float32); pts = np.array([cam.at(*p) for p in ((-900, 5200), (2400, 5200), (2400, 4075), (1340, 4075), (1160, 2950), (540, 2830), (40, 4075), (-900, 4075))]) / 4; cv2.fillPoly(L, [pts.astype(np.int32)], 1.0); L = cv2.GaussianBlur(L, (0, 0), 7 * k)   # moonlight falling in through the open door
    dim = light(np.ones_like(img), [P(370, 2120, 1350, '#ff8a3c', 1.25), P(330, 420, 1250, '#ffb765', .95), P(1000, 900, 700, '#ffb765', .25)], (.155, .165, .225)) + up(L)[..., None] * np.array([.50, .62, .82], np.float32)
    img = img * dim; x, y = cam.at(370, 2120); img = glow(img, x, y, 330 * k, '#ff7a2a', .30)
    lx, ly = cam.at(300, 430); img = over(img, cam.layer(lambda c: (ellipse(c, 236, 446, 74, 66), fill(c, '#050303', .5), ellipse(c, 226, 430, 70, 62), c.set_source_rgba(*rgba('#8f5f35')), c.fill_preserve(), stroke(c, w=8), ellipse(c, 226, 430, 46, 40), c.set_source_rgba(*rgba('#e9a24a')), c.fill_preserve(), stroke(c, w=5), ellipse(c, 226, 430, 16, 20), fill(c, '#fff0c2')))); x, y = cam.at(226, 430); img = glow(img, x, y, 420 * k, '#ffae55', .42)
    d = drawn(lambda c: [(ellipse(c, random.Random(i).uniform(0, W), (random.Random(i + 99).uniform(0, H) + t * 30) % H, 2.5, 2.5), fill(c, '#e6d6b8', .35)) for i in range(70)]); return finish(over(img, d))


SHOTS = {'slippers': Cam(700, 3560, 1.0, .05), 'trail': Cam(690, 2350, .86, -.10), 'family': Cam(770, 800, 1.0, .06)}
if __name__ == '__main__':
    for a in sys.argv[2:]:
        img = hunter() if a == 'hunter' else bear() if a == 'bear' else house(SHOTS[a]); cv2.imwrite(f'{sys.argv[1]}/{a}.png', (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8))
