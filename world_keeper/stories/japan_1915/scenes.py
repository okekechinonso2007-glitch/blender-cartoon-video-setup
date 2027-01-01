"""Sample story: Tomamae, Hokkaido, Japan, 1915. Draws six preview pictures.  python3 scenes.py"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import cv2, numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import bear, fur, paw, person, rough, spec
from stage import COLD, H, RED, W, WARM, finish, lit, paint, snow

# ---- the cast: always drawn from these, so they never change ----
CHILD = spec(style='bowl', width=.97, length=.92, top='#41525c', top_dark='#27323a', trim='#93805c')
MOTHER = spec(style='bun', width=.92, length=1.1, top='#5d3a38', top_dark='#382324', trim='#9a8a68', skin='#9a8062')
HUNTER = spec(style=None, hat='fur', old=1, width=1.0, length=1.12, beard='#8d8577', wear='straw', scar=True, skin='#836648', dark='#513a2a', brow=1.5)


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


def village():
    def sky(c):
        c.set_source_rgba(*rgba('#26324a')); c.paint(); r = random.Random(2)
        for _ in range(70): ellipse(c, r.uniform(0, W), r.uniform(0, 620), r.uniform(1.5, 3.5), r.uniform(1.5, 3.5)); fill(c, '#dfe2d8', .8)
        smooth(c, [(-60, 900), (180, 690), (420, 760), (700, 610), (1140, 780), (1140, 1200), (-60, 1200)]); c.set_source_rgba(*rgba('#1d2738')); c.fill_preserve(); stroke(c, w=6)
    def beast(c):                                                              # the hill behind the house is not a hill
        c.translate(655, 690); rough(c, fur([(-330, 420), (-330, 120), (-250, -40), (-150, -120), (-122, -180), (-76, -150), (0, -166), (76, -150), (122, -180), (150, -120), (250, -40), (350, 110), (370, 420)], 15, 3, 12)); c.set_source_rgba(*rgba('#0b0d13')); c.fill_preserve(); stroke(c, w=5)
    def trees(c): [pine(c, x, y, h) for x, y, h in ((60, 1060, 560), (205, 1030, 430), (985, 1050, 600), (1085, 1100, 700), (330, 1010, 300))]
    def house(c):
        c.translate(600, 1180); c.rectangle(-240, -110, 480, 250); c.set_source_rgba(*rgba('#5b4431')); c.fill_preserve(); stroke(c, w=8)
        for i in range(-5, 6): c.move_to(i * 44, -110); c.line_to(i * 44, 140); stroke(c, w=4)
        c.rectangle(-170, -60, 130, 100); c.set_source_rgba(*rgba('#f6c25e')); c.fill_preserve(); stroke(c, w=9); c.move_to(-105, -60); c.line_to(-105, 40); c.move_to(-170, -10); c.line_to(-40, -10); stroke(c, w=6)
        c.rectangle(60, -50, 110, 190); c.set_source_rgba(*rgba('#33241a')); c.fill_preserve(); stroke(c, w=8)
        part(c, [(-320, -90), (-210, -210), (0, -270), (210, -210), (320, -90), (0, -112)], '#7a6746', '#4a3c29', '#a58a58', 24, 8)
        smooth(c, [(-318, -100), (-215, -222), (0, -286), (215, -222), (318, -100), (255, -138), (180, -132), (110, -196), (0, -206), (-90, -176), (-170, -150), (-250, -120)]); c.set_source_rgba(*rgba('#c3ccd0')); c.fill_preserve(); stroke(c, w=6)
    def ground(c):
        smooth(c, [(-80, 1290), (200, 1250), (540, 1325), (860, 1275), (1160, 1320), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#aab7bf')); c.fill_preserve(); stroke(c, w=7)
        for i in range(9):                                                     # tracks leading to the door
            x, y, s = 150 + i * 62 + 24 * (i % 2), 1800 - i * 50, 1.5 - i * .12; ellipse(c, x, y, 30 * s, 17 * s); fill(c, '#3f4c5a')
            for k in range(4): ellipse(c, x - 21 * s + k * 14 * s, y - 22 * s, 5 * s, 8 * s); fill(c, '#3f4c5a')
    img = lit(paint(sky, beast, trees, house, ground), [(495, 1170, 520, WARM, 1.5), (430, 330, 1500, COLD, .55)], (.22, .25, .33))
    def eyes(c):
        for q in (-1, 1): ellipse(c, 655 + q * 52, 628, 11, 8); fill(c, '#f2b04a')
    img = np.maximum(img, paint(eyes)); img = 1 - (1 - img) * (1 - .35 * (pool2(603, 628, 60) + pool2(707, 628, 60)) * np.array(WARM, np.float32))
    return over_snow(img, 190)


def pool2(x, y, r):
    from scene import pool
    return pool(x, y, r)


def over_snow(img, n, **k):
    from scene import drawn, over
    return over(img, drawn(lambda c: snow(c, n, **k)))


def child():
    def me(c): c.translate(470, 830); c.scale(2.75, 2.75); person(c, CHILD, 'terror', look=(.35, -.25))
    def mum(c): c.translate(850, 470); c.scale(2.0, 2.0); c.rotate(.08); person(c, MOTHER, 'scared', look=(-.9, .1))
    return lit(paint(planks, mum, me), [(150, 1080, 1250, WARM, 1.45)], (.10, .09, .11))


def window():
    hole = [(300, 560), (760, 540), (800, 760), (790, 1060), (560, 1090), (310, 1070), (280, 800)]
    def night(c): smooth(c, hole); fill(c, '#1b2740')
    def claw(c):
        c.rectangle(285, 535, 530, 1100); c.clip(); c.translate(560, 905); c.rotate(.10); paw(c, 2.15)
    def scars(c):                                                              # wood torn by the claws
        for i in range(5):
            x = 380 + i * 96; smooth(c, [(x - 9, 1215), (x + 9, 1215), (x + 2, 1330 + 50 * (i % 2)), (x - 22, 1480 + 40 * (i % 3))]); fill(c, '#0d0807')
            smooth(c, [(x + 10, 1220), (x + 5, 1330), (x - 18, 1470)], False); stroke(c, '#a8794a', 4)
    def frame_(c):
        for x, y, w, h in ((230, 480, 640, 62), (230, 1085, 640, 62), (222, 480, 62, 667), (812, 480, 62, 667)): c.rectangle(x, y, w, h); c.set_source_rgba(*rgba('#7b5b3d')); c.fill_preserve(); stroke(c, w=8)
    def bits(c):
        r = random.Random(12)
        for _ in range(26):                                                    # broken paper and wood flying in
            a = r.uniform(0, 6.28); d = r.uniform(330, 690); x, y = 550 + d * math.cos(a), 880 + d * 1.15 * math.sin(a); s = r.uniform(14, 50)
            rough(c, [(x + s * r.uniform(.5, 1) * math.cos(a + k), y + s * r.uniform(.5, 1) * math.sin(a + k)) for k in (0, 1.9, 3.6, 5)]); c.set_source_rgba(*rgba(r.choice(['#cdbf9b', '#7b5b3d', '#b9ab88']))); c.fill_preserve(); stroke(c, w=5)
    def lamp(c):
        c.move_to(905, 0); c.line_to(905, 250); stroke(c, w=7); part(c, [(855, 250), (955, 250), (975, 380), (835, 380)], '#e8b457', '#a8742e', '#ffe29a', 10); ellipse(c, 905, 322, 20, 34); fill(c, '#fff0c0')
    img = lit(paint(planks, night, frame_, claw, scars, bits, lamp), [(905, 330, 900, WARM, 1.35), (480, 760, 760, COLD, .6)], (.13, .11, .13))
    return over_snow(img, 70, seed=4, big=1.3)


def dark():
    def room_(c): planks(c, base=('#31241c', '#2b2019', '#362920'))
    def beast(c): c.translate(540, 760); c.scale(1.85, 1.85); bear(c, 1.0)
    img = lit(paint(room_, beast), [(540, 1650, 1600, (1.0, .34, .15), 1.75), (150, 420, 900, COLD, .30)], (.07, .06, .08))
    g = np.array([1, .6, .2], np.float32)
    for x in (378, 702): img = 1 - (1 - img) * (1 - .55 * pool2(x, 675, 105) * g)
    def sparks(c):
        r = random.Random(6)
        for _ in range(46): ellipse(c, r.uniform(0, W), r.uniform(900, H), r.uniform(2, 6), r.uniform(2, 6)); fill(c, '#ff9a3c', r.uniform(.5, 1))
    from scene import drawn, over
    return over(img, drawn(sparks))


def hunter():
    def back(c):
        c.set_source_rgba(*rgba('#56657a')); c.paint(); smooth(c, [(-60, 980), (300, 820), (700, 900), (1140, 760), (1140, 2000), (-60, 2000)]); c.set_source_rgba(*rgba('#a4b0b8')); c.fill_preserve(); stroke(c, w=6)
        for x, y, h in ((70, 1050, 820), (260, 960, 560), (860, 930, 620), (1030, 1030, 900)): pine(c, x, y, h, '#222d33')
    def man(c):
        c.save(); c.translate(530, 760); c.scale(2.35, 2.35); person(c, HUNTER, 'grim', look=(-.5, .1)); c.restore()
    def gun(c):
        c.translate(905, 1330); c.rotate(.07); c.rectangle(-18, -900, 26, 760); c.set_source_rgba(*rgba('#4a4d52')); c.fill_preserve(); stroke(c, w=7)
        part(c, [(-34, -330), (22, -330), (34, 60), (64, 520), (-52, 520), (-38, 60)], '#70462a', '#43291a', '#a06c3e', 14, 8)
        for i in range(4): part(c, [(-62, -40 + i * 44), (30, -48 + i * 44), (50, -28 + i * 44), (30, -6 + i * 44), (-60, 0 + i * 44)], HUNTER['skin'], HUNTER['dark'], HUNTER['lit'], 7, 6)
    img = lit(paint(back, man, gun), [(60, 380, 1750, (.80, .88, 1.0), 1.0), (980, 1200, 700, WARM, .25)], (.20, .22, .28))
    return over_snow(img, 230, seed=9, big=1.25)


def tally():
    def marks(c):
        planks(c, n=7, base=('#6a4e38', '#604632', '#73563e'), seed=5); r = random.Random(3)
        for i in range(102):
            g, k = divmod(i, 5); row, col = divmod(g, 5); x, y = 105 + col * 168, 235 + row * 205
            if k < 4: a, b = (x + k * 27 + r.uniform(-4, 4), y + r.uniform(-7, 7)), (x + k * 27 + r.uniform(-6, 6), y + 118 + r.uniform(-8, 8))
            else: a, b = (x - 18, y + 102), (x + 100, y + 14)
            for w, col_ in ((13, INK), (6, '#d9bd86')): c.move_to(a[0], a[1]); c.line_to(b[0], b[1]); stroke(c, col_, w)
    def old_hand(c):
        c.translate(345, 1190); c.scale(1.5, 1.5); c.rotate(-.5)
        part(c, [(60, 60), (150, 40), (420, 330), (330, 430), (90, 170)], '#3c3a3f', '#232226', '#5c5148', 18, 7)
        part(c, [(-24, -6), (40, -44), (116, -2), (150, 64), (100, 120), (30, 90)], '#836648', '#513a2a', '#b98b5c', 16, 6)
        part(c, [(-118, -84), (-104, -98), (-14, -12), (-32, 10)], '#a9adb0', '#5c6064', '#dfe3e6', 6, 5); part(c, [(-36, 6), (-12, -18), (64, 46), (40, 72)], '#5a3823', '#38220f', '#85583a', 6, 5)
        for i in range(4): part(c, [(-16 + i * 22, 4 + i * 12), (4 + i * 22, -20 + i * 12), (40 + i * 20, 20 + i * 14), (20 + i * 20, 52 + i * 12)], '#836648', '#513a2a', '#b98b5c', 6, 5)
        for i in range(3): smooth(c, [(74 + i * 16, 12 + i * 12), (92 + i * 14, 30 + i * 12), (98 + i * 12, 54 + i * 10)], False); stroke(c, w=3)
    return lit(paint(marks, old_hand), [(960, 1000, 1350, WARM, 1.4)], (.10, .09, .11))


SCENES = [('1_village', village, 'something *watches* you', 1560), ('2_child', child, 'you are *seven*', 1480), ('3_window', window, 'the window *breaks*', 1500),
          ('4_dark', dark, 'the lamp goes *out*', 1480), ('5_hunter', hunter, 'then *he* comes', 1480), ('6_tally', tally, 'one hundred and *two*', 1640)]

if __name__ == '__main__':
    small = []
    for name, fn, words, y in SCENES:
        im = (finish(fn(), words, min(y, 1500))[..., ::-1] * 255).astype(np.uint8); cv2.imwrite(f'{HERE}/{name}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92]); small.append(cv2.resize(im, (720, 1280), interpolation=cv2.INTER_AREA))
    cv2.imwrite(HERE + '/all_scenes.jpg', np.vstack([np.hstack(small[:3]), np.hstack(small[3:])]), [cv2.IMWRITE_JPEG_QUALITY, 90])
