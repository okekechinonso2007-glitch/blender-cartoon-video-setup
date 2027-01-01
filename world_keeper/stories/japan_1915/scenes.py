"""Sample story: Tomamae, Hokkaido, Japan, 1915. Every scene is a moving drawing.
"""
import math, random
import cv2, numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import bear, fur, paw, person, rough, spec
from scene import drawn, over, pool
from rich import Cam, bokeh, drifts, fir, flakes, glow, grass, light, mist, moonsnow, night, side_bear, soft, strands, up, wrap
from rich import finish as develop
from sets import COLD, H, K, glide, shine, RED, W, WARM, candle, candles, cue, ease, fire, fl, last_eyes, lit, over_snow, paint, pine, planks, shake, shut
import stage

# where it happened: this fills the wheel, the map and the words in the opening
SPOT = {'country': 'Japan', 'state': 'Hokkaido', 'town': 'Tomamae', 'year': '1915', 'lat': 44.31, 'lon': 141.66}

# ---- the cast: always drawn from these, so they never change ----
CHILD = spec(style='bowl', width=.97, length=.92, top='#41525c', top_dark='#27323a', trim='#93805c')
MOTHER = spec(style='bun', width=.92, length=1.1, top='#5d3a38', top_dark='#382324', trim='#9a8a68', skin='#9a8062')
HUNTER = spec(style=None, hat='fur', old=1, width=1.0, length=1.12, beard='#8d8577', wear='straw', scar=True, skin='#836648', dark='#513a2a', brow=1.5)


def village(beast_=True, alive=True):
    sky = night((835, 330, 105), 120, '#16233f', '#6f8fba', 4, .8) * (1.5 if alive else 1.25)
    def hills(c):
        smooth(c, [(-160, 900), (180, 690), (420, 760), (700, 610), (1240, 780), (1240, 1300), (-160, 1300)]); c.set_source_rgba(*rgba('#26344b')); c.fill_preserve(); stroke(c, w=6); [fir(c, x, 900 + 60 * math.sin(x), 150 + 40 * math.sin(x * 3), x, '#1b283b', '#2c3d55', '#8ea3bd') for x in range(-80, 1200, 62)]
    def beast(c):                                                              # the hill behind the house is not a hill
        up = 1 - ease((K.t - .3) / 1.1) if beast_ == 'rise' else 0; c.translate(655, 690 + 420 * up); rough(c, fur([(-330, 420), (-330, 120), (-250, -40), (-150, -120), (-122, -180), (-76, -150), (0, -166), (76, -150), (122, -180), (150, -120), (250, -40), (350, 110), (370, 420)], 15, 3, 12)); c.set_source_rgba(*rgba('#0b0d13')); c.fill_preserve(); stroke(c, w=5)
    def trees(c): [pine(c, x, y, h) for x, y, h in ((60, 1060, 560), (205, 1030, 430), (985, 1050, 600), (1085, 1100, 700), (330, 1010, 300))]
    def house(c):
        c.translate(600, 1180); c.rectangle(-240, -110, 480, 250); c.set_source_rgba(*rgba('#5b4431')); c.fill_preserve(); stroke(c, w=8)
        for i in range(-5, 6): c.move_to(i * 44, -110); c.line_to(i * 44, 140); stroke(c, w=4)
        r = random.Random(6)
        for _ in range(90): x, y = r.uniform(-232, 232), r.uniform(-104, 90); c.move_to(x, y); c.line_to(x + r.uniform(-2, 2), y + r.uniform(16, 44)); stroke(c, r.choice(('#2f2118', '#8a6a4a')), 2, .7)
        c.rectangle(-170, -60, 130, 100); c.set_source_rgba(*rgba('#f6c25e' if alive else '#0d0d12')); c.fill_preserve(); stroke(c, w=9); c.move_to(-105, -60); c.line_to(-105, 40); c.move_to(-170, -10); c.line_to(-40, -10); stroke(c, w=6)
        c.rectangle(60, -50, 110, 190); c.set_source_rgba(*rgba('#33241a')); c.fill_preserve(); stroke(c, w=8)
        part(c, [(-320, -90), (-210, -210), (0, -270), (210, -210), (320, -90), (0, -112)], '#7a6746', '#4a3c29', '#a58a58', 24, 8)
        smooth(c, [(-318, -100), (-215, -222), (0, -286), (215, -222), (318, -100), (255, -138), (180, -132), (110, -196), (0, -206), (-90, -176), (-170, -150), (-250, -120)]); c.set_source_rgba(*rgba('#c3ccd0')); c.fill_preserve(); stroke(c, w=6)
        for i in range(23): x = -300 + i * 27; y = -98 - 30 * math.cos(x / 190); d = r.uniform(12, 52); rough(c, [(x - 6, y), (x + 6, y), (x + 1, y + d)]); c.set_source_rgba(*rgba('#cfe0ee')); c.fill_preserve(); stroke(c, '#3d5068', 2)   # icicles
        if alive: [(ellipse(c, 120 + 22 * i + 16 * math.sin(K.t * 1.3 + i), -290 - i * 62 - (K.t * 40) % 62, 24 + i * 11, 20 + i * 9), fill(c, '#a9b4c4', .30 - i * .035)) for i in range(8)]
    def ground(c):
        smooth(c, [(-80, 1290), (200, 1250), (540, 1325), (860, 1275), (1160, 1320), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#aab7bf')); c.fill_preserve(); stroke(c, w=7); drifts(c, 1330, 1960); [grass(c, x, y, 8, 70, x) for x, y in ((120, 1330), (930, 1340), (1010, 1420), (860, 1560), (60, 1640))]
        for i in range(9 if beast_ else 0):                                    # tracks leading to the door
            x, y, s = 150 + i * 62 + 24 * (i % 2), 1800 - i * 50, 1.5 - i * .12; ellipse(c, x, y, 30 * s, 17 * s); fill(c, '#3f4c5a')
            for k in range(4): ellipse(c, x - 21 * s + k * 14 * s, y - 22 * s, 5 * s, 8 * s); fill(c, '#3f4c5a')
    img = lit(paint(sky, hills, *([beast] if beast_ else []), trees, house, ground, rim='#b9d2f5'), ([(495, 1170, 520, WARM, 1.5 * fl())] if alive else []) + [(430, 330, 1500, COLD, .55)], (.22, .25, .33) if alive else (.15, .17, .24))
    if not beast_ or (beast_ == 'rise' and K.t < 1.35): return over_snow(img, 190)
    def eyes(c):
        for q in (-1, 1): ellipse(c, 655 + q * 52, 628, 11, 8 * (1 - shut(2.1)) + .5); fill(c, '#f2b04a')
    img = np.maximum(img, paint(eyes, near=[.7])); img = shine(shine(img, 603, 628, 60, near=.7), 707, 628, 60, near=.7)
    return over_snow(img, 190)


def child():
    def me(c): c.translate(470, 830); c.scale(2.75, 2.75); c.translate(*shake(.8)); person(c, CHILD, 'terror', look=(.35 * math.sin(K.t * 2.2), -.25), blink=shut(1.3))
    def mum(c): c.translate(850, 470); c.scale(2.0, 2.0); c.rotate(.08); person(c, MOTHER, 'scared', look=(-.9, .1), blink=shut(.8, 2.4))
    return lit(paint(planks, mum, me, rim='#ffb56b'), [(150, 1080, 1250, WARM, 1.45 * fl())], (.10, .09, .11))


def window():
    SMASH = cue('breaks', 1.35)                                                 # the claws come in with this word
    hole = [(300, 560), (760, 540), (800, 760), (790, 1060), (560, 1090), (310, 1070), (280, 800)]
    def dusk(c): smooth(c, hole); fill(c, '#1b2740')
    def claw(c):
        c.rectangle(285, 535, 530, 1100); c.clip(); k = ease((K.t - SMASH) / .16); c.translate(560, 905 - 900 * (1 - k) + 12 * math.sin(K.t * 9) * k); c.rotate(.10 + .03 * math.sin(K.t * 7)); paw(c, 2.15)
    def scars(c):
        if K.t < SMASH + .15: return
        #                                                            # wood torn by the claws
        for i in range(5):
            x = 380 + i * 96; smooth(c, [(x - 9, 1215), (x + 9, 1215), (x + 2, 1330 + 50 * (i % 2)), (x - 22, 1480 + 40 * (i % 3))]); fill(c, '#0d0807')
            smooth(c, [(x + 10, 1220), (x + 5, 1330), (x - 18, 1470)], False); stroke(c, '#a8794a', 4)
    def frame_(c):
        for x, y, w, h in ((230, 480, 640, 62), (230, 1085, 640, 62), (222, 480, 62, 667), (812, 480, 62, 667)): c.rectangle(x, y, w, h); c.set_source_rgba(*rgba('#7b5b3d')); c.fill_preserve(); stroke(c, w=8)
    def bits(c):
        if K.t < SMASH + .02: return
        r = random.Random(12); far = 1 - math.exp(-(K.t - SMASH) * 7)
        for _ in range(26):                                                    # broken paper and wood flying in
            a = r.uniform(0, 6.28); d = r.uniform(330, 690) * (.35 + .65 * far) + 30 * (K.t - SMASH); x, y = 550 + d * math.cos(a), 880 + d * 1.15 * math.sin(a) + 90 * (K.t - SMASH) ** 2; s = r.uniform(14, 50)
            rough(c, [(x + s * r.uniform(.5, 1) * math.cos(a + k), y + s * r.uniform(.5, 1) * math.sin(a + k)) for k in (0, 1.9, 3.6, 5)]); c.set_source_rgba(*rgba(r.choice(['#cdbf9b', '#7b5b3d', '#b9ab88']))); c.fill_preserve(); stroke(c, w=5)
    def lamp(c):
        c.move_to(905, 0); c.line_to(905, 250); stroke(c, w=7); part(c, [(855, 250), (955, 250), (975, 380), (835, 380)], '#e8b457', '#a8742e', '#ffe29a', 10); ellipse(c, 905, 322, 20, 34); fill(c, '#fff0c0')
    img = lit(paint(planks, dusk, frame_, claw, scars, bits, lamp, rim='#b9d2f5'), [(905, 330, 900, WARM, 1.35), (480, 760, 760, COLD, .6)], (.13, .11, .13))
    return over_snow(img, 70, seed=4, big=1.3)


def dark():
    w = cue("doesn't", .6); t = K.t - w                                         # almost black, until this word
    def room_(c): planks(c, base=('#31241c', '#2b2019', '#362920'))
    def beast(c): c.translate(540, 760); k = 1.35 + .5 * ease(t / .25); c.scale(k, k); c.translate(*shake(1.6)); bear(c, .0 + 1.0 * ease(t / .22) - .06 * math.sin(K.t * 11))
    img = lit(paint(room_, beast, rim='#ff7a3a'), [(540, 1650, 1600, (1.0, .34, .15), 1.75 * (.22 + .78 * ease(t / .1))), (150, 420, 900, COLD, .30)], (.07, .06, .08))
    k = 1.35 + .5 * ease(t / .25)
    for q in (-1, 1): img = shine(img, 540 + q * 88 * k, 758 - 46 * k, 62 * k, '#ff9933', .55)
    def sparks(c):
        r = random.Random(6)
        for _ in range(46): ellipse(c, r.uniform(0, W) + 30 * math.sin(K.t * 3 + _), 700 + (r.uniform(200, H) - K.t * r.uniform(150, 420)) % 1220, r.uniform(2, 6), r.uniform(2, 6)); fill(c, '#ff9a3c', r.uniform(.5, 1))
    return over(img, drawn(sparks))


def tally():
    def marks(c):
        planks(c, n=7, base=('#6a4e38', '#604632', '#73563e'), seed=5); r = random.Random(3)
        for i in range(int(2 + 100 * ease(K.t / 1.7))):
            g, k = divmod(i, 5); row, col = divmod(g, 5); x, y = 105 + col * 168, 235 + row * 205
            if k < 4: a, b = (x + k * 27 + r.uniform(-4, 4), y + r.uniform(-7, 7)), (x + k * 27 + r.uniform(-6, 6), y + 118 + r.uniform(-8, 8))
            else: a, b = (x - 18, y + 102), (x + 100, y + 14)
            for w, col_ in ((13, INK), (6, '#d9bd86')): c.move_to(a[0], a[1]); c.line_to(b[0], b[1]); stroke(c, col_, w)
    def old_hand(c):
        c.translate(345 + 9 * math.sin(K.t * 20) * (K.t < 1.7), 1190 + 26 * math.sin(K.t * 27) * (K.t < 1.7)); c.scale(1.5, 1.5); c.rotate(-.5)
        part(c, [(60, 60), (150, 40), (420, 330), (330, 430), (90, 170)], '#3c3a3f', '#232226', '#5c5148', 18, 7)
        part(c, [(-24, -6), (40, -44), (116, -2), (150, 64), (100, 120), (30, 90)], '#836648', '#513a2a', '#b98b5c', 16, 6)
        part(c, [(-118, -84), (-104, -98), (-14, -12), (-32, 10)], '#a9adb0', '#5c6064', '#dfe3e6', 6, 5); part(c, [(-36, 6), (-12, -18), (64, 46), (40, 72)], '#5a3823', '#38220f', '#85583a', 6, 5)
        for i in range(4): part(c, [(-16 + i * 22, 4 + i * 12), (4 + i * 22, -20 + i * 12), (40 + i * 20, 20 + i * 14), (20 + i * 20, 52 + i * 12)], '#836648', '#513a2a', '#b98b5c', 6, 5)
        for i in range(3): smooth(c, [(74 + i * 16, 12 + i * 12), (92 + i * 14, 30 + i * 12), (98 + i * 12, 54 + i * 10)], False); stroke(c, w=3)
    return lit(paint(marks, old_hand, rim='#ffb56b'), [(960, 1000, 1350, WARM, 1.4)], (.10, .09, .11))


def alone():
    def me(c): c.translate(540, 820 + 4 * math.sin(K.t * 2)); c.scale(3.2, 3.2); person(c, CHILD, 'calm', look=(.5 * ease((K.t - .7) / .2), 0), blink=shut(.65, 1.9))
    return lit(paint(planks, me, rim='#ffb56b'), [(160, 1000, 1200, WARM, 1.4 * fl())], (.10, .09, .11))


def corn():
    hit = cue('steals', .9) - .15
    def dusk(c): c.set_source_rgba(*rgba('#202c42')); c.paint(); [pine(c, x, 1500, h, '#131b22') for x, h in ((140, 900), (420, 700), (960, 980))]
    def cobs(c):
        for i, x in enumerate((130, 290, 450, 610, 770, 930)):
            if i > 2 and K.t > hit + .5: continue                                        # these ones are gone
            c.save(); c.translate(x, 330); c.rotate(.05 * math.sin(K.t * 2 + i) + .25 * math.sin(K.t * 9 + i) * math.exp(-abs(K.t - hit - .6) * 3)); c.move_to(0, -130); c.line_to(0, 70); stroke(c, '#8a744a', 8)
            part(c, [(-50, 60), (0, 20), (50, 60), (58, 250), (34, 470), (0, 520), (-34, 470), (-58, 250)], '#c6922f', '#7c5418', '#edc763', 16, 7)
            for a in range(-2, 3): smooth(c, [(a * 20, 60), (a * 23, 250), (a * 12, 480)], False); stroke(c, '#6d4813', 3.5)
            for y in range(90, 470, 34): smooth(c, [(-50, y), (0, y + 12), (50, y)], False); stroke(c, '#6d4813', 3.5)
            for q in (-1, 1): part(c, [(0, 10), (q * 54, 34), (q * 96, 190), (q * 60, 130), (q * 20, 90)], '#8f8453', '#554d2e', '#b8ad78', 8, 6)
            c.restore()
    def beam(c): c.rectangle(-40, 130, 1160, 105); c.set_source_rgba(*rgba('#5b4431')); c.fill_preserve(); stroke(c, w=9); [(smooth(c, [(-40, y), (400, y + 9), (1120, y - 4)], False), stroke(c, '#2c1e15', 4)) for y in (165, 200)]
    def arm(c): k = ease((K.t - hit) / .35) * (1 - ease((K.t - hit - .6) / .6)); c.translate(1420 - 700 * k, 560 + 130 * ease((K.t - hit - .6) / .5)); c.rotate(1.25); paw(c, 2.0)
    return lit(paint(dusk, cobs, beam, arm, rim='#ffb56b'), [(120, 500, 1150, WARM, 1.25 * fl()), (900, 300, 900, COLD, .7)], (.14, .15, .20))


def tracks():
    def ground(c):
        c.set_source_rgba(*rgba('#a9b6be')); c.paint(); r = random.Random(4)
        for _ in range(60): x, y = r.uniform(0, W), r.uniform(0, H); smooth(c, [(x, y), (x + 60, y - 10), (x + 130, y + 3)], False); stroke(c, '#7d8b96', 4, .6)
        drifts(c, 0, H, 5); [grass(c, x, y, 9, 110, x) for x, y in ((930, 620), (1000, 1290), (110, 1330))]
    def pr(c, x, y, s, rot):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
        for k, col in ((1.09, '#d5dde0'), (1, '#39475a')):
            smooth(c, [(-150 * k, 30), (-120 * k, -70 * k), (0, -100 * k), (120 * k, -70 * k), (150 * k, 30), (100 * k, 190 * k), (0, 240 * k), (-100 * k, 190 * k)]); fill(c, col)
            for i in range(-2, 3):
                ellipse(c, i * 68, -152 - 26 * (2 - abs(i)), 33 * k, 46 * k); fill(c, col)
                smooth(c, [(i * 72 - 10, -225 - 26 * (2 - abs(i))), (i * 76, -300 - 26 * (2 - abs(i))), (i * 72 + 10, -225 - 26 * (2 - abs(i)))]); fill(c, col)
        c.restore()
    def prints(c): pr(c, 560, 830, 1.75, .10); pr(c, 300, 60, 1.0, -.05); pr(c, 760, -120, .9, .12)
    def boot(c):                                                                 # a child's straw boot beside it
        k = ease((K.t - .25) / .5); c.translate(575, 905 - 420 * (1 - k)); c.rotate(-.08); ellipse(c, 16, -60, 92, 250); fill(c, '#0c1118', .5 * k)
        part(c, [(-62, -330), (62, -330), (66, -60), (88, 40), (62, 120), (0, 140), (-62, 120), (-84, 40), (-66, -60)], '#a58a55', '#5f4c2d', '#d0b477', 18, 8)
        for y in range(-290, 110, 42): smooth(c, [(-68, y), (0, y + 15), (68, y)], False); stroke(c, '#4c3b22', 5)
    return lit(paint(ground, prints, boot, rim='#ffb56b'), [(210, 820, 1050, WARM, 1.0 * fl()), (900, 300, 1100, COLD, .6)], (.18, .21, .28))


def logs():
    def sky(c): c.set_source_rgba(*rgba('#8a98a6')); c.paint(); [pine(c, x, 1000, h, '#4a5963') for x, h in ((90, 560), (240, 460), (400, 520), (560, 440), (720, 540), (880, 480), (1020, 600))]
    def hill(c): smooth(c, [(-80, 1010), (300, 960), (700, 1000), (1160, 930), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#c0cacf')); c.fill_preserve(); stroke(c, w=6); drifts(c, 1040, 1960, 7); [grass(c, x, y, 8, 80, x) for x, y in ((430, 1180), (700, 1300), (560, 1560))]
    def men(c):
        c.translate(60 - 34 * K.t, 0)
        part(c, [(210, 770), (890, 735), (895, 800), (212, 836)], '#5a4331', '#33251a', '#8a6a48', 10, 7)
        for i, x in enumerate((300, 480, 660, 820)):
            b = 6 * abs(math.sin(K.t * 5 + i)); st = 26 * math.sin(K.t * 5 + i)
            for q in (-1, 1): c.move_to(x, 950 - b); c.line_to(x + q * st, 1040); stroke(c, '#1a1c22', 26)
            part(c, [(x - 42, 830 - b), (x + 42, 830 - b), (x + 58, 970 - b), (x - 58, 970 - b)], '#5f5036', '#2c2519', '#93805a', 9, 6); strands(c, [(x - 42, 830 - b), (x + 42, 830 - b), (x + 58, 970 - b), (x - 58, 970 - b)], 110, lambda x_, y_: math.pi / 2, lambda x_, y_, r: r.choice(('#9a8252', '#6b5733', '#2e2415')), i, (18, 40), (1.5, 3))
            part(c, [(x - 30, 800 - b), (x, 760 - b), (x + 30, 800 - b), (x + 24, 832 - b), (x - 24, 832 - b)], '#57452f', '#2b2219', '#8a7350', 7, 6)
    def near(c): pine(c, 60, 1750, 1350, '#1c262c'); pine(c, 1050, 1830, 1250, '#1c262c')
    return over_snow(lit(paint(sky, hill, men, near, rim='#b9d2f5'), [(540, 500, 1700, (.80, .88, 1.0), 1.0)], (.22, .24, .30)), 170, seed=3)


def door():
    def day(c): c.set_source_rgba(*rgba('#b9c6cd')); c.paint(); [pine(c, x, 1200, h, '#5a6972') for x, h in ((330, 620), (560, 500), (760, 660))]; c.rectangle(0, 1160, W, 800); fill(c, '#d2dadd')
    def beast(c):
        k = ease(K.t / 1.5); c.translate(545, 1000 - 90 * k + 7 * math.sin(K.t * 7)); c.scale(.72 + .42 * k, .72 + .42 * k)
        c.translate(0, 120); c.scale(.78, .78); bear(c, .12 + .3 * ease((K.t - cue('house', 1.5)) / .3), col='#2c2019', light='#5a4130')
    def wall(c):
        c.save(); c.set_fill_rule(1); c.rectangle(-200, -200, 1480, 2400); c.rectangle(270, 470, 540, 830); c.clip(); planks(c, -200, 2200, base=('#3a2a20', '#33251c', '#402f24')); c.restore()
        c.rectangle(270, 470, 540, 830); stroke(c, '#6a4e36', 44); c.rectangle(248, 448, 584, 874); stroke(c, w=8); c.rectangle(292, 492, 496, 786); stroke(c, w=8)
    def floor(c): c.rectangle(-200, 1310, 1480, 900); c.set_source_rgba(*rgba('#4a3626')); c.fill_preserve(); stroke(c, w=8); [(c.move_to(540 + x, 1310), c.line_to(540 + x * 3, 2100), stroke(c, w=5)) for x in range(-500, 501, 125)]
    return over_snow(lit(paint(day, beast, wall, floor, rim='#b9d2f5'), [(540, 760, 720, (.86, .92, 1.0), 1.15)], (.10, .10, .14)), 30, seed=8)


def sandals():
    def floor(c):
        for i in range(8): c.rectangle(-60, i * 250, 1200, 251); c.set_source_rgba(*rgba(('#5a4331', '#523c2c', '#624a36')[i % 3])); c.fill_preserve(); stroke(c, w=7)
    def one(c, x, y, s, rot):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); ellipse(c, 14, 20, 90, 205); fill(c, '#1a110c', .6)
        part(c, [(-58, -190), (0, -210), (58, -190), (78, -60), (62, 100), (66, 180), (0, 205), (-66, 180), (-62, 100), (-78, -60)], '#b39a62', '#6b5733', '#d9c489', 16, 8)
        for yy in range(-165, 185, 30): smooth(c, [(-64, yy), (0, yy + 12), (64, yy)], False); stroke(c, '#5d4a2a', 4)
        smooth(c, [(-66, 20), (-30, -70), (0, -120), (30, -70), (66, 20)], False); stroke(c, w=24); smooth(c, [(-66, 20), (-30, -70), (0, -120), (30, -70), (66, 20)], False); stroke(c, '#8c2f26', 13); c.restore()
    def pairs(c): one(c, 300, 820, 1.35, -.06); one(c, 520, 815, 1.35, .05); one(c, 745, 960, .78, -.05); one(c, 875, 950, .78, .16)
    return lit(paint(floor, pairs, rim='#ffb56b'), [(330, 560, 980, WARM, 1.35 * fl() * (1 - .55 * ease((K.t - .8) / 2)))], (.09, .09, .13))


def vigil():
    def table(c): c.rectangle(210, 830, 660, 46); c.set_source_rgba(*rgba('#6a4e38')); c.fill_preserve(); stroke(c, w=8); c.rectangle(250, 876, 580, 210); c.set_source_rgba(*rgba('#d8d0bb')); c.fill_preserve(); stroke(c, w=8); [candle(c, x, 830, h) for x, h in ((330, 130), (750, 130))]; [(smooth(c, [(540, 830), (540 + q * 30, 730), (540 + q * 74, 660)], False), stroke(c, '#5d6b46', 8), ellipse(c, 540 + q * 74, 650, 26, 30), fill(c, '#dfd8c4')) for q in (-1, 0, 1)]
    def folk(c):
        for i, (x, y, s) in enumerate(((120, 1120, .95), (330, 1090, .85), (540, 1075, .8), (760, 1090, .85), (970, 1120, .95), (20, 1400, 1.35), (350, 1440, 1.3), (720, 1440, 1.3), (1060, 1400, 1.35))):
            c.save(); c.translate(x, y + 4 * math.sin(K.t * 1.7 + i)); c.scale(s, s); part(c, [(-60, -10), (-150, 70), (-180, 700), (180, 700), (150, 70), (60, -10)], ('#3d3236', '#323842', '#40352c')[i % 3], '#1a171b', '#8b6841', 9, 8); ellipse(c, 0, -62, 72, 82); c.set_source_rgba(*rgba('#1b1617')); c.fill_preserve(); stroke(c, w=7); strands(c, [(-70, -62), (-50, -120), (0, -142), (50, -120), (70, -62), (50, 0), (0, 18), (-50, 0)], 130, lambda x_, y_: math.atan2(y_ + 110, x_ + .1), lambda x_, y_, r: r.choice(('#5a4a44', '#3a2f2c', '#0c090a')), i, (20, 44), (1.5, 3)); [(smooth(c, [(q * 40, 30), (q * (70 + 20 * j), 300), (q * (60 + 26 * j), 690)], False), stroke(c, '#121014', 5, .6)) for q in (-1, 1) for j in range(3)]
            if i % 2: ellipse(c, 0, -150, 32, 27); c.set_source_rgba(*rgba('#1b1617')); c.fill_preserve(); stroke(c, w=7)
            c.restore()
    return lit(paint(planks, table, folk, rim='#ffb56b'), [(540, 740, 860, WARM, 1.5 * fl())], (.09, .09, .12))


def beams():
    def roof(c): planks(c, n=7, base=('#3b2b20', '#35261c', '#403025'))
    def people(c):
        c.rectangle(-200, -200, 1500, 1180); c.clip()
        for i, (x, s, sp, m) in enumerate(((210, 1.35, HUNTERLESS, 'terror'), (560, 1.5, MOTHER, 'terror'), (900, 1.3, FATHER, 'terror'))): c.save(); c.translate(x + 2 * math.sin(K.t * 41 + i), 735 + 2 * math.cos(K.t * 37 + i * 2)); c.scale(s, s); c.rotate((-.08, .03, .1)[i]); person(c, sp, m, look=(.1 * (i - 1), .95), blink=shut(.9 + .3 * i)); c.restore()
    def beam(c):
        part(c, [(-120, 880), (1200, 850), (1200, 1040), (-120, 1070)], '#5b4431', '#31231a', '#a8764a', 20, 10)
        for y in (915, 960, 1005): smooth(c, [(-100, y), (400, y - 16), (1180, y - 26)], False); stroke(c, '#2c1e15', 4)
        for x in (110, 320, 455, 670, 810, 995):
            for i in range(4): part(c, [(x - 42 + i * 22, 862), (x - 22 + i * 22, 858), (x - 20 + i * 22, 925), (x - 31 + i * 22, 936), (x - 42 + i * 22, 925)], '#8f7558', '#5b4535', '#c39a68', 5, 5)
    def shadow(c): c.translate(540, 1560 - 40 * math.sin(K.t * 2)); c.scale(1.5, 1.5); rough(c, fur([(-330, 620), (-330, 120), (-250, -40), (-150, -120), (-122, -180), (-76, -150), (0, -166), (76, -150), (122, -180), (150, -120), (250, -40), (350, 110), (370, 620)], 15, 3, 12)); fill(c, '#110b0a'); strands(c, [(-330, 620), (-330, 120), (-250, -40), (-122, -170), (0, -160), (122, -170), (250, -40), (350, 110), (370, 620)], 620, lambda x, y: math.pi / 2 - x * .002, lambda x, y, r: r.choice(('#4a3020', '#2c1c14', '#6a4329')), 3, (22, 46), (1.6, 3.2))
    return lit(paint(roof, people, beam, shadow, rim='#ff8a4a'), [(540, 1500, 1250, (1.0, .36, .16), 1.55 * fl()), (540, 500, 800, WARM, .35)], (.10, .08, .10))


def slit():
    def me(c): c.translate(540 + 2 * math.sin(K.t * 47), 850); c.scale(4.1, 4.1); person(c, CHILD, 'terror', look=(-.8 + 1.6 * ease((K.t - .9) / .5), .05), blink=shut(.75))
    def cover(c): c.save(); c.set_fill_rule(1); c.rectangle(-200, -200, 1480, 2400); rough(c, [(-210, 705), (400, 690), (1290, 712), (1290, 985), (560, 1005), (-210, 980)]); c.clip(); c.rotate(math.pi / 2); c.translate(-300, -1180); [(planks(c, -300, 1600, 9, ('#3c2c21', '#35271d', '#443226')), c.translate(1080, 0)) for _ in range(3)]; c.restore(); [(smooth(c, p, False), stroke(c, w=12)) for p in ([(-210, 705), (400, 690), (1290, 712)], [(-210, 980), (560, 1005), (1290, 985)])]
    return lit(paint(me, cover, rim='#ffb56b'), [(540, 850, 800, (1.0, .50, .24), 1.25 * fl())], (.05, .05, .08))


def behind():
    def beast(c): c.translate(560, 560 + 10 * math.sin(K.t * 2.4)); k = 1.75 + .12 * ease(K.t / 2.5); c.scale(k, k); bear(c, .30 + .10 * math.sin(K.t * 2.4))
    def me(c): c.translate(540 + 1.5 * math.sin(K.t * 47), 1090); c.scale(2.0, 2.0); person(c, CHILD, 'terror', look=(.95 * ease((K.t - .8) / .3), -.5), blink=shut(.75))
    img = lit(paint(lambda c: (c.set_source_rgba(*rgba('#0b090c')), c.paint()), beast, me, rim='#ffb56b'), [(540, 1700, 1050, (1.0, .42, .18), 1.35 * fl()), (560, 420, 700, (1, .3, .15), .45)], (.05, .05, .07)); on = ease((K.t - .5) / .5) * (1 - shut(1.9))
    for q in (-1, 1): img = shine(img, 560 + q * 165, 475, 120, '#ff9933', .6 * on, .9)
    return img


def stone():
    sky = night((800, 300, 95), 120, '#16233f', '#6f8fba', 9, .7) * 1.4
    def back(c): [pine(c, x, 1130, h, '#18222a') for x, h in ((80, 820), (250, 640), (830, 680), (1000, 900))]
    def ground(c): smooth(c, [(-80, 1160), (400, 1090), (700, 1110), (1160, 1150), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#a7b4bc')); c.fill_preserve(); stroke(c, w=7); drifts(c, 1170, 1960, 4); [grass(c, x, y, 8, 80, x) for x, y in ((200, 1190), (900, 1180), (960, 1400))]
    def rock(c):
        part(c, [(330, 1170), (350, 640), (420, 480), (560, 440), (680, 500), (740, 680), (760, 1170)], '#70757a', '#3b3f46', '#a4a7a3', 34, 9); r = random.Random(2); [(ellipse(c, r.uniform(365, 735), r.uniform(560, 1140), r.uniform(3, 15), r.uniform(2, 9)), fill(c, r.choice(('#585d63', '#8d928f', '#4a5a48')), .55)) for _ in range(120)]; part(c, [(250, 1260), (270, 1150), (820, 1150), (850, 1260)], '#5d6268', '#33373e', '#8c908e', 18, 9)
        smooth(c, [(640, 560), (612, 660), (650, 730), (622, 840)], False); stroke(c, '#33373e', 7); smooth(c, [(470, 1000), (500, 1060), (478, 1130)], False); stroke(c, '#33373e', 5)
        smooth(c, [(400, 520), (440, 440), (560, 400), (680, 458), (712, 540), (600, 486), (480, 490)]); c.set_source_rgba(*rgba('#cfd8dc')); c.fill_preserve(); stroke(c, w=7); candle(c, 310, 1320, 90); candle(c, 790, 1330, 70)
    return over_snow(lit(paint(sky, back, ground, rock, rim='#b9d2f5'), [(330, 1200, 560, WARM, 1.1 * fl()), (790, 1220, 480, WARM, .9 * fl()), (540, 400, 1200, COLD, .5)], (.19, .22, .30)), 130, seed=5)


def lens(roll=0.0):
    """The same cameraman, for the scenes built with Cam (rich.py)."""
    x, y, z, r = K.cam; return Cam(x, y, z, roll + r)


def hunter():
    cam = lens(-.02); img = night((215, 285, 118), clouds=.8)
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
        c.translate(520, 800); c.scale(2.3, 2.3); person(c, HUNTER, 'grim', look=(-.6 + .6 * ease((K.t - 1.2) / .3), .1), blink=shut(1.15, 2.9)); r = random.Random(3)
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
        smooth(c, [(-70, 22), (-60, 46), (-66, 64)], False); stroke(c, '#b07c62', 3)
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
    img = light(img, [(200, 420, 1500, '#cfe0ff', .78), (1000, 1250, 900, '#ffab5c', .50)], (.40, .43, .52)); u = (K.t * .55) % 1; q = math.sin(math.pi * u); img = glow(glow(img, 480 - 60 * u, 1070 - 50 * u, 130 + 150 * u, '#b9c9dc', .34 * q), 410 - 90 * u, 1030 - 70 * u, 90 + 120 * u, '#cad7e6', .26 * q)
    img = over(img, drawn(lambda c: flakes(c, 190, K.t))); b = drawn(lambda c: bokeh(c, 11, K.t)); return develop(over(img, (soft(b[0], 7), soft(b[1], 7).reshape(H, W, 1))))


def ridge(fires=False):
    """Over the hunter's shoulder. fires=True: the shot at .4 s, and the bear goes down."""
    down = ease((K.t - .55) / .7) if fires else 0
    cam = lens(.015); mx, my, mr = 640, 520, 290; img = night((mx, my, mr), clouds=.75, seed=6)
    def far(c): r = random.Random(4); [fir(c, -700 + i * 190, 1130 + r.uniform(-20, 20), r.uniform(430, 720) * (1.25 if abs(i * 190 - 1240) > 420 else .55), i) for i in range(14)]
    img = over(img, wrap(cam.layer(far, .6, 3), (.2, -1), k=.35)); img = mist(img, 800, 1230, '#7f9fcc', .8, 5)
    def hill(c):
        moonsnow(c, 1030, 7); r = random.Random(1)
        for i in range(9): x, y = 1010 - i * 20 + (i % 2) * 54, 1110 + i * 58; s = .6 + i * .10; ellipse(c, x, y, 30 * s, 17 * s); fill(c, '#47607f', .9); [(ellipse(c, x - 20 * s + j * 13 * s, y - 20 * s, 5 * s, 6 * s), fill(c, '#47607f', .9)) for j in range(4)]   # its tracks
    img = over(img, cam.layer(hill))
    sh = cam.layer(lambda c: (c.translate(600, 1064), c.transform(__import__('cairocffi').Matrix(.80, 0, -.42, -.55, 0, 0)), c.translate(0, -60 * down), c.rotate(-.34 * down), side_bear(c)), 0, 7); img = img * (1 - .72 * sh[1] * np.array([1, .86, .66], np.float32))   # moon shadow towards us
    img = over(img, wrap(cam.layer(lambda c: (c.translate(600 - 10 * down, 1064 + 190 * down), c.rotate(-.10 * down), c.scale(.80, .80), c.translate(0, 3 * math.sin(K.t * 2.2) * (1 - down)), side_bear(c, down))), (.25, -1), '#d5e5ff', 1.0, 8, .35, 70))
    if down:                                                                    # it sinks into the snow, which bursts up
        def heap(c):
            r = random.Random(5); smooth(c, [(-60, 1190), (120, 1104), (330, 1118), (560, 1092), (800, 1112), (1010, 1098), (1140, 1180), (1000, 1290), (500, 1320), (60, 1290)]); fill(c, '#7f95b1', down); drifts(c, 1120, 1290, 6) if down > .9 else None
            for i in range(90): a = r.uniform(3.3, 6.1); v = r.uniform(200, 900); u = max(0, K.t - .95); ellipse(c, r.uniform(60, 1000) + 90 * math.cos(a) * u, 1120 + v * u * math.sin(a) + 900 * u * u, r.uniform(4, 15), r.uniform(4, 12)); fill(c, '#dce7f2', .85 * down)
        h_ = cam.layer(heap); img = over(img, (soft(h_[0], 2), soft(h_[1], 2).reshape(H, W, 1)))
    def tufts(c): r = random.Random(8); [grass(c, r.uniform(0, 1080), y, 9, 60 + (y - 1040) * .16, int(y), '#6b6448') for y in range(1086, 1600, 46)]
    img = over(img, wrap(cam.layer(tufts), (.2, -1), k=.5)); img = light(img, [(mx, my + 250, 1250, '#dbe8ff', .85)], (.50, .55, .68))
    bx, by = cam.at(206, 700); img = glow(img, bx, by, 70 * cam.scale(), '#ffb13a', .38 * (1 - down))
    for i, (x, y, s) in enumerate(((60, 745, 80), (10, 690, 110), (70, 640, 120))): X, Y = cam.at(x - 20 * math.sin(K.t * 2 + i), y); img = glow(img, X, Y, s * cam.scale(), '#c4d5ea', (.20 + .14 * math.sin(K.t * 2.4 - i)) * (1 - down))                                  # its breath
    img = mist(img, 1000, 1330, '#9db8dc', .34, 9); img = over(img, drawn(lambda c: flakes(c, 210, K.t)))
    def man(c):                                                                 # the hunter, from behind, close to the lens
        cp = [(560, 1600), (650, 1510), (800, 1470), (960, 1500), (1070, 1590), (1160, 1990), (420, 1990)]; part(c, cp, '#57482f', '#2c2418', '#9a8252', 20, 8); strands(c, cp, 900, lambda x, y: math.pi / 2 - (x - 800) * .002, lambda x, y, r: r.choice(('#8f7748', '#5f4e30', '#2e2415')), 2, (40, 90), (2, 4))
        h = fur([(680, 1500), (668, 1400), (720, 1300), (800, 1276), (884, 1300), (934, 1400), (922, 1500), (800, 1530)], 16, 3, 8); rough(c, h); c.set_source_rgba(*rgba('#4b3a2c')); c.fill_preserve(); stroke(c, w=8); strands(c, h, 620, lambda x, y: math.pi / 2 - (x - 800) * .006, lambda x, y, r: r.choice(('#93754e', '#5d4630', '#21170f')), 4, (22, 46), (2, 4)); smooth(c, [(702, 1330), (760, 1276), (830, 1268), (900, 1310), (840, 1300), (760, 1306)]); fill(c, '#d5e0ec')
        for w, col in ((30, INK), (18, '#5b6168')): c.move_to(640, 1560); c.line_to(372, 1196); stroke(c, col, w)
        c.move_to(634, 1552); c.line_to(370, 1192); stroke(c, '#b4c8dd', 4); part(c, [(600, 1620), (560, 1540), (590, 1500), (720, 1560), (760, 1680)], '#57482f', '#2c2418', '#9a8252', 12, 8); [part(c, [(548 + i * 17, 1490 - i * -13), (566 + i * 17, 1470 + i * 13), (592 + i * 17, 1492 + i * 13), (584 + i * 17, 1520 + i * 13), (560 + i * 17, 1516 + i * 13)], '#836648', '#513a2a', '#c39a68', 5, 5) for i in range(4)]
    img = over(img, wrap(cam.layer(man, 0, 2.6), (-.2, -1), '#a9c6f2', .55, 9, .3, 50) )
    b = drawn(lambda c: bokeh(c, 9, K.t)); img = over(img, (soft(b[0], 7), soft(b[1], 7).reshape(H, W, 1)))
    if fires and K.t > .4:                                                      # the flash from the barrel
        f = math.exp(-(K.t - .4) * 7); X, Y = cam.at(371, 1190); img = glow(glow(img, X, Y, 900, '#ffd08a', .9 * f), X, Y, 260, '#fff6dc', f)
        for i in range(5): img = glow(img, X - 16 * i - 60 * (K.t - .4), Y - 46 * i - 90 * (K.t - .4), 70 + 110 * (K.t - .4) + 14 * i, '#c9d3de', .36 * math.exp(-(K.t - .4) * 1.1))   # gun smoke
    return develop(img)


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
    d = drawn(lambda c: [(ellipse(c, random.Random(i).uniform(0, W), (random.Random(i + 99).uniform(0, H) + t * 30) % H, 2.5, 2.5), fill(c, '#e6d6b8', .35)) for i in range(70)]); return develop(over(img, d))


def walk():
    """One long camera move: the slippers, the trail, the two of them. He waits, goes, slows at the fire, and stops."""
    T = K.secs; a, b_ = glide((K.t - .12 * T) / (.44 * T)), glide((K.t - .50 * T) / (.34 * T)); j = math.sin(K.t * 1.7) + .6 * math.sin(K.t * 2.9)
    return house(Cam(700 - 10 * a + 80 * b_ + 3 * j, 3520 - 1190 * a - 1530 * b_ + 3 * math.sin(K.t * 2.1), (1.06 + .05 * glide(K.t / (.2 * T))) * (1 - a) + .86 * a * (1 - b_) + 1.04 * a * b_ + .0, .05 - .15 * a + .15 * b_), K.t)


def watch():
    """You watch the fire. Behind you, something comes to the window."""
    w = cue('window', 1.9)
    def outside(c): c.rectangle(560, 300, 420, 470); fill(c, '#22365a'); [fir(c, x, 800, h, x, '#14202c', '#20313f', '#8ea3bd') for x, h in ((610, 330), (760, 260), (930, 380))]; flakes_(c)
    def flakes_(c):
        r = random.Random(4)
        for _ in range(40): ellipse(c, 560 + r.uniform(0, 420), 300 + (r.uniform(0, 470) + K.t * 130) % 470, 4, 4); fill(c, '#dfe8f0', .8)
    def beast(c):
        c.rectangle(560, 300, 420, 470); c.clip(); k = ease((K.t - w + .15) / .8); c.translate(1190 - 415 * k, 610); c.scale(.62, .62); bear(c, .05, col='#2a2422', light='#4d4038')
    def wall(c):
        c.save(); c.set_fill_rule(1); c.rectangle(-200, -200, 1480, 2400); c.rectangle(560, 300, 420, 470); c.clip(); planks(c, -100, 2100); c.restore()
        for x, y, a, b_ in ((530, 270, 480, 40), (530, 760, 480, 46), (530, 270, 38, 530), (972, 270, 38, 530), (758, 300, 20, 470), (560, 525, 420, 18)): c.rectangle(x, y, a, b_); c.set_source_rgba(*rgba('#7b5b3d')); c.fill_preserve(); stroke(c, w=6)
        for i in range(30): ellipse(c, 575 + i * 13.5, 764 - 9 * abs(math.sin(i * 1.3)), 15, 9); fill(c, '#c3d2e2')
    def me(c): c.translate(360, 940 + 4 * math.sin(K.t * 2)); c.scale(2.5, 2.5); person(c, CHILD, 'scared', look=(-.15, .75), blink=shut(.9, 2.3))
    img = lit(paint(outside, beast, wall, me, near=[.6, .7, .8, 1], rim='#ff9a4a', blur={0: 1.2}), [(330, 1650, 1300, (1.0, .50, .20), 1.7 * fl()), (770, 530, 430, COLD, 1.0)], (.10, .10, .14)); on = ease((K.t - w - .2) / .4)
    for q in (-1, 1): img = shine(img, 775 + q * 55, 582, 46, '#ffae3a', .5 * on, .7)
    return img


HUNTERLESS = spec(style='crop', width=1.02, length=1.1, top='#4a4238', top_dark='#29241f', trim='#857250', brow=1.3)
FATHER = spec(style='crop', width=1.06, length=1.05, top='#37434e', top_dark='#20272e', trim='#84785c', beard='#211b1a', brow=1.4, skin='#876c50')

# picture, spoken line, seconds (used only until there is a voice), effects
#   line:    stars = amber words, / = next caption. Numbers may stay as digits. Odd spelling for the voice: {shown|spoken}
#   cam=:   how the camera behaves (see "The camera" in START_HERE). Nothing written = a slow creep
#   effects: name@moment. The moment is seconds (roar@.4), or a word (roar@breaks), or a word and a bit (roar@breaks+.1)
STORY = [
    (alone, 'You are *seven.*', 1.9, 'dread=.5 cam=creep:540,960,1.25'),
    (lambda: village(False), 'Your village is / about *fifteen* houses.', 2.6, 'wind cam=reveal:490,1180,2.6'),
    (fire, 'And everyone knows / *one rule.* / Bears *fear* fire.', 3.6, 'fire cam=creep:540,960,1.3'),
    (corn, 'So when something / steals the *corn,* / nobody runs.', 3.3, 'swipe@steals cam=creep:620,620,1.18'),
    (tracks, 'You put your *foot* / inside its track. / It *disappears.*', 3.4, 'hit@disappears cam=reveal:575,930,2.4'),
    (logs, 'December *ninth.* / Most of the men / are *away,* / cutting logs.', 3.4, 'wind cam=panleft:540,900,1.3'),
    (door, 'And it walks / into a *house.*', 2.5, 'hit@house growl@.3 dread=.8 cam=creep:540,860,1.35'),
    (walk, 'A woman / and a *little boy* / do not survive.', 6.2, 'dread=.6 heart@1.5 hold=2.4 cam=still'),
    (vigil, 'The next night, / neighbors *sit* / with the dead.', 3.1, 'cam=reveal:540,800,1.8'),
    (dark, 'And the bear / *comes back.*', 2.8, "hush@comes bighit@comes roar@comes+.03 hold=1.2 dread=1 cam=snap:540,930,1.14"),
    (beams, 'The lamp goes *out.* / People *climb* / into the roof.', 3.5, 'growl@.4 dread=1.1 cam=up:540,800,1.25'),
    (child, 'You are hiding / in *another* house. / Ten of you. / Mostly *children.*', 4.2, 'heart dread=.8 cam=reveal:470,930,1.4'),
    (fire, 'But you have a *fire.* / And you have / the *rule.*', 3.2, 'fire dread=.5 cam=creep:540,960,1.35'),
    (watch, 'So you watch the fire. / Nobody watches / the *window.*', 4.4, 'fire growl@window+.5 hold=1.5 dread=.7 cam=creep:740,660,1.5'),
    (window, 'It *breaks.*', 2.5, 'hush@breaks crash@breaks roar@breaks+.15 heart hold=1.3 dread=1.2 cam=snap:560,860,1.3'),
    (lambda: fire(True), 'The fire is *scattered.* / Then... *dark.*', 2.6, 'swipe@.2 heart cam=still'),
    (slit, "You don't *move.*", 1.9, 'heart dread=1.2 cam=creep:540,850,1.3'),
    (behind, "You hear *breathing.* / It isn't *yours.*", 3.3, 'breath@.2 heart hold=.5 cam=creep:540,880,1.15'),
    (candles, 'In two days, / *seven* people / are gone.', 3.3, 'dread=.5 cam=creep:540,900,1.1'),
    (hunter, 'Then an / *old hunter* comes. / He is *fifty-seven.*', 3.6, 'hit wind cam=reveal:590,800,1.9'),
    (ridge, 'December *fourteenth.* / He gets *close.*', 2.9, 'wind heart dread=.9 cam=reveal:330,760,1.8'),
    (lambda: ridge(True), '', 2.2, 'hush@.4 shot@.4 dread=.3 cam=still'),
    (lambda: village(False, False), 'The bear is *dead.* / But one by one, / the families *leave.*', 3.7, 'wind cam=reveal:490,1180,2.4'),
    (tally, 'One village boy / grew up / to *hunt bears.* / He counted / *one hundred / and two.*', 4.3, 'scratch cam=reveal:420,1150,1.7'),
    (stone, 'Then he *stopped.* / And raised a stone / for the *dead.*', 3.7, 'wind cam=reveal:550,1240,1.9'),
    (last_eyes, 'This *really* happened. / Search for / *Sankebetsu, 1915.*', 4.6, 'breath@.6 hold=.8 dread=.8 cam=still'),
]
