"""Sample story: Tomamae, Hokkaido, Japan, 1915. Every scene is a moving drawing.
"""
import math, random
import numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import bear, fur, paw, person, rough, spec
from scene import drawn, over, pool
from sets import COLD, H, K, RED, W, WARM, candle, candles, cue, ease, fire, fl, last_eyes, lit, over_snow, paint, pine, planks, shake, shut
import stage

# where it happened: this fills the wheel, the map and the words in the opening
SPOT = {'country': 'Japan', 'state': 'Hokkaido', 'town': 'Tomamae', 'year': '1915', 'lat': 44.31, 'lon': 141.66}

# ---- the cast: always drawn from these, so they never change ----
CHILD = spec(style='bowl', width=.97, length=.92, top='#41525c', top_dark='#27323a', trim='#93805c')
MOTHER = spec(style='bun', width=.92, length=1.1, top='#5d3a38', top_dark='#382324', trim='#9a8a68', skin='#9a8062')
HUNTER = spec(style=None, hat='fur', old=1, width=1.0, length=1.12, beard='#8d8577', wear='straw', scar=True, skin='#836648', dark='#513a2a', brow=1.5)


def village(beast_=True, alive=True):
    def sky(c):
        c.set_source_rgba(*rgba('#26324a')); c.paint(); r = random.Random(2)
        for _ in range(70): ellipse(c, r.uniform(0, W), r.uniform(0, 620), r.uniform(1.5, 3.5), r.uniform(1.5, 3.5)); fill(c, '#dfe2d8', .8)
        smooth(c, [(-60, 900), (180, 690), (420, 760), (700, 610), (1140, 780), (1140, 1200), (-60, 1200)]); c.set_source_rgba(*rgba('#1d2738')); c.fill_preserve(); stroke(c, w=6)
    def beast(c):                                                              # the hill behind the house is not a hill
        up = 1 - ease((K.t - .3) / 1.1) if beast_ == 'rise' else 0; c.translate(655, 690 + 420 * up); rough(c, fur([(-330, 420), (-330, 120), (-250, -40), (-150, -120), (-122, -180), (-76, -150), (0, -166), (76, -150), (122, -180), (150, -120), (250, -40), (350, 110), (370, 420)], 15, 3, 12)); c.set_source_rgba(*rgba('#0b0d13')); c.fill_preserve(); stroke(c, w=5)
    def trees(c): [pine(c, x, y, h) for x, y, h in ((60, 1060, 560), (205, 1030, 430), (985, 1050, 600), (1085, 1100, 700), (330, 1010, 300))]
    def house(c):
        c.translate(600, 1180); c.rectangle(-240, -110, 480, 250); c.set_source_rgba(*rgba('#5b4431')); c.fill_preserve(); stroke(c, w=8)
        for i in range(-5, 6): c.move_to(i * 44, -110); c.line_to(i * 44, 140); stroke(c, w=4)
        c.rectangle(-170, -60, 130, 100); c.set_source_rgba(*rgba('#f6c25e' if alive else '#0d0d12')); c.fill_preserve(); stroke(c, w=9); c.move_to(-105, -60); c.line_to(-105, 40); c.move_to(-170, -10); c.line_to(-40, -10); stroke(c, w=6)
        c.rectangle(60, -50, 110, 190); c.set_source_rgba(*rgba('#33241a')); c.fill_preserve(); stroke(c, w=8)
        part(c, [(-320, -90), (-210, -210), (0, -270), (210, -210), (320, -90), (0, -112)], '#7a6746', '#4a3c29', '#a58a58', 24, 8)
        smooth(c, [(-318, -100), (-215, -222), (0, -286), (215, -222), (318, -100), (255, -138), (180, -132), (110, -196), (0, -206), (-90, -176), (-170, -150), (-250, -120)]); c.set_source_rgba(*rgba('#c3ccd0')); c.fill_preserve(); stroke(c, w=6)
    def ground(c):
        smooth(c, [(-80, 1290), (200, 1250), (540, 1325), (860, 1275), (1160, 1320), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#aab7bf')); c.fill_preserve(); stroke(c, w=7)
        for i in range(9 if beast_ else 0):                                    # tracks leading to the door
            x, y, s = 150 + i * 62 + 24 * (i % 2), 1800 - i * 50, 1.5 - i * .12; ellipse(c, x, y, 30 * s, 17 * s); fill(c, '#3f4c5a')
            for k in range(4): ellipse(c, x - 21 * s + k * 14 * s, y - 22 * s, 5 * s, 8 * s); fill(c, '#3f4c5a')
    img = lit(paint(sky, *([beast] if beast_ else []), trees, house, ground), ([(495, 1170, 520, WARM, 1.5 * fl())] if alive else []) + [(430, 330, 1500, COLD, .55)], (.22, .25, .33) if alive else (.15, .17, .24))
    if not beast_ or (beast_ == 'rise' and K.t < 1.35): return over_snow(img, 190)
    def eyes(c):
        for q in (-1, 1): ellipse(c, 655 + q * 52, 628, 11, 8 * (1 - shut(2.1)) + .5); fill(c, '#f2b04a')
    img = np.maximum(img, paint(eyes)); img = 1 - (1 - img) * (1 - .35 * (pool(603, 628, 60) + pool(707, 628, 60)) * np.array(WARM, np.float32))
    return over_snow(img, 190)


def child():
    def me(c): c.translate(470, 830); c.scale(2.75, 2.75); c.translate(*shake(.8)); person(c, CHILD, 'terror', look=(.35 * math.sin(K.t * 2.2), -.25), blink=shut(1.3))
    def mum(c): c.translate(850, 470); c.scale(2.0, 2.0); c.rotate(.08); person(c, MOTHER, 'scared', look=(-.9, .1), blink=shut(.8, 2.4))
    return lit(paint(planks, mum, me), [(150, 1080, 1250, WARM, 1.45 * fl())], (.10, .09, .11))


def window():
    SMASH = cue('breaks', 1.35)                                                 # the claws come in with this word
    hole = [(300, 560), (760, 540), (800, 760), (790, 1060), (560, 1090), (310, 1070), (280, 800)]
    def night(c): smooth(c, hole); fill(c, '#1b2740')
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
    img = lit(paint(planks, night, frame_, claw, scars, bits, lamp), [(905, 330, 900, WARM, 1.35), (480, 760, 760, COLD, .6)], (.13, .11, .13))
    return over_snow(img, 70, seed=4, big=1.3)


def dark():
    w = cue("doesn't", .6); t = K.t - w                                         # almost black, until this word
    def room_(c): planks(c, base=('#31241c', '#2b2019', '#362920'))
    def beast(c): c.translate(540, 760); k = 1.35 + .5 * ease(t / .25); c.scale(k, k); c.translate(*shake(1.6)); bear(c, .0 + 1.0 * ease(t / .22) - .06 * math.sin(K.t * 11))
    img = lit(paint(room_, beast), [(540, 1650, 1600, (1.0, .34, .15), 1.75 * (.22 + .78 * ease(t / .1))), (150, 420, 900, COLD, .30)], (.07, .06, .08))
    g = np.array([1, .6, .2], np.float32)
    k = 1.35 + .5 * ease(t / .25)
    for q in (-1, 1): img = 1 - (1 - img) * (1 - .55 * pool(540 + q * 88 * k, 758 - 46 * k, 57 * k) * g)
    def sparks(c):
        r = random.Random(6)
        for _ in range(46): ellipse(c, r.uniform(0, W) + 30 * math.sin(K.t * 3 + _), 700 + (r.uniform(200, H) - K.t * r.uniform(150, 420)) % 1220, r.uniform(2, 6), r.uniform(2, 6)); fill(c, '#ff9a3c', r.uniform(.5, 1))
    return over(img, drawn(sparks))


def hunter():
    def back(c):
        c.set_source_rgba(*rgba('#56657a')); c.paint(); smooth(c, [(-60, 980), (300, 820), (700, 900), (1140, 760), (1140, 2000), (-60, 2000)]); c.set_source_rgba(*rgba('#a4b0b8')); c.fill_preserve(); stroke(c, w=6)
        for x, y, h in ((70, 1050, 820), (260, 960, 560), (860, 930, 620), (1030, 1030, 900)): pine(c, x, y, h, '#222d33')
    def man(c):
        c.save(); c.translate(530, 760); c.scale(2.35, 2.35); person(c, HUNTER, 'grim', look=(-.5 + .5 * ease((K.t - 1.2) / .3), .1), blink=shut(1.15)); c.restore()
    def gun(c):
        c.translate(905, 1330); c.rotate(.07); c.rectangle(-18, -900, 26, 760); c.set_source_rgba(*rgba('#4a4d52')); c.fill_preserve(); stroke(c, w=7)
        part(c, [(-34, -330), (22, -330), (34, 60), (64, 520), (-52, 520), (-38, 60)], '#70462a', '#43291a', '#a06c3e', 14, 8)
        for i in range(4): part(c, [(-62, -40 + i * 44), (30, -48 + i * 44), (50, -28 + i * 44), (30, -6 + i * 44), (-60, 0 + i * 44)], HUNTER['skin'], HUNTER['dark'], HUNTER['lit'], 7, 6)
    img = lit(paint(back, man, gun), [(60, 380, 1750, (.80, .88, 1.0), 1.0), (980, 1200, 700, WARM, .25)], (.20, .22, .28))
    return over_snow(img, 230, seed=9, big=1.25)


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
    return lit(paint(marks, old_hand), [(960, 1000, 1350, WARM, 1.4)], (.10, .09, .11))


def alone():
    def me(c): c.translate(540, 820 + 4 * math.sin(K.t * 2)); c.scale(3.2, 3.2); person(c, CHILD, 'calm', look=(.5 * ease((K.t - .7) / .2), 0), blink=shut(.65, 1.9))
    return lit(paint(planks, me), [(160, 1000, 1200, WARM, 1.4 * fl())], (.10, .09, .11))


def corn():
    def night(c): c.set_source_rgba(*rgba('#202c42')); c.paint(); [pine(c, x, 1500, h, '#131b22') for x, h in ((140, 900), (420, 700), (960, 980))]
    def cobs(c):
        for i, x in enumerate((130, 290, 450, 610, 770, 930)):
            if i > 2 and K.t > .9: continue                                        # these ones are gone
            c.save(); c.translate(x, 330); c.rotate(.05 * math.sin(K.t * 2 + i) + .25 * math.sin(K.t * 9 + i) * math.exp(-abs(K.t - 1.1) * 3)); c.move_to(0, -130); c.line_to(0, 70); stroke(c, '#8a744a', 8)
            part(c, [(-50, 60), (0, 20), (50, 60), (58, 250), (34, 470), (0, 520), (-34, 470), (-58, 250)], '#c6922f', '#7c5418', '#edc763', 16, 7)
            for a in range(-2, 3): smooth(c, [(a * 20, 60), (a * 23, 250), (a * 12, 480)], False); stroke(c, '#6d4813', 3.5)
            for y in range(90, 470, 34): smooth(c, [(-50, y), (0, y + 12), (50, y)], False); stroke(c, '#6d4813', 3.5)
            for q in (-1, 1): part(c, [(0, 10), (q * 54, 34), (q * 96, 190), (q * 60, 130), (q * 20, 90)], '#8f8453', '#554d2e', '#b8ad78', 8, 6)
            c.restore()
    def beam(c): c.rectangle(-40, 130, 1160, 105); c.set_source_rgba(*rgba('#5b4431')); c.fill_preserve(); stroke(c, w=9); [(smooth(c, [(-40, y), (400, y + 9), (1120, y - 4)], False), stroke(c, '#2c1e15', 4)) for y in (165, 200)]
    def arm(c): k = ease((K.t - .35) / .4) * (1 - ease((K.t - 1.0) / .5)); c.translate(1420 - 700 * k, 560 + 130 * ease((K.t - 1) / .5)); c.rotate(1.25); paw(c, 2.0)
    return lit(paint(night, cobs, beam, arm), [(120, 500, 1150, WARM, 1.25 * fl()), (900, 300, 900, COLD, .7)], (.14, .15, .20))


def tracks():
    def ground(c):
        c.set_source_rgba(*rgba('#a9b6be')); c.paint(); r = random.Random(4)
        for _ in range(60): x, y = r.uniform(0, W), r.uniform(0, H); smooth(c, [(x, y), (x + 60, y - 10), (x + 130, y + 3)], False); stroke(c, '#7d8b96', 4, .6)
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
        c.translate(270, 1190 - 330 * (1 - ease(K.t / .5))); c.rotate(-.12)
        part(c, [(-62, -330), (62, -330), (66, -60), (88, 40), (62, 120), (0, 140), (-62, 120), (-84, 40), (-66, -60)], '#a58a55', '#5f4c2d', '#d0b477', 18, 8)
        for y in range(-290, 110, 42): smooth(c, [(-68, y), (0, y + 15), (68, y)], False); stroke(c, '#4c3b22', 5)
    return lit(paint(ground, prints, boot), [(210, 820, 1050, WARM, 1.0 * fl()), (900, 300, 1100, COLD, .6)], (.18, .21, .28))


def logs():
    def sky(c): c.set_source_rgba(*rgba('#8a98a6')); c.paint(); [pine(c, x, 1000, h, '#4a5963') for x, h in ((90, 560), (240, 460), (400, 520), (560, 440), (720, 540), (880, 480), (1020, 600))]
    def hill(c): smooth(c, [(-80, 1010), (300, 960), (700, 1000), (1160, 930), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#c0cacf')); c.fill_preserve(); stroke(c, w=6)
    def men(c):
        c.translate(60 - 34 * K.t, 0)
        part(c, [(210, 770), (890, 735), (895, 800), (212, 836)], '#5a4331', '#33251a', '#8a6a48', 10, 7)
        for i, x in enumerate((300, 480, 660, 820)):
            b = 6 * abs(math.sin(K.t * 5 + i)); st = 26 * math.sin(K.t * 5 + i)
            for q in (-1, 1): c.move_to(x, 950 - b); c.line_to(x + q * st, 1040); stroke(c, '#1a1c22', 26)
            part(c, [(x - 42, 830 - b), (x + 42, 830 - b), (x + 58, 970 - b), (x - 58, 970 - b)], '#3b3630', '#1d1b1b', '#6c6255', 9, 6)
            part(c, [(x - 30, 800 - b), (x, 760 - b), (x + 30, 800 - b), (x + 24, 832 - b), (x - 24, 832 - b)], '#57452f', '#2b2219', '#8a7350', 7, 6)
    def near(c): pine(c, 60, 1750, 1350, '#1c262c'); pine(c, 1050, 1830, 1250, '#1c262c')
    return over_snow(lit(paint(sky, hill, men, near), [(540, 500, 1700, (.80, .88, 1.0), 1.0)], (.22, .24, .30)), 170, seed=3)


def door():
    def day(c): c.set_source_rgba(*rgba('#b9c6cd')); c.paint(); [pine(c, x, 1200, h, '#5a6972') for x, h in ((330, 620), (560, 500), (760, 660))]; c.rectangle(0, 1160, W, 800); fill(c, '#d2dadd')
    def beast(c):
        k = ease(K.t / 1.5); c.translate(545, 1000 - 90 * k + 7 * math.sin(K.t * 7)); c.scale(.72 + .42 * k, .72 + .42 * k)
        rough(c, fur([(-330, 620), (-330, 120), (-250, -40), (-150, -120), (-122, -180), (-76, -150), (0, -166), (76, -150), (122, -180), (150, -120), (250, -40), (350, 110), (370, 620)], 15, 3, 12)); c.set_source_rgba(*rgba('#0b0b0f')); c.fill_preserve(); stroke(c, w=5)
        for q in (-1, 1): ellipse(c, q * 54, -66, 13, 10 * (1 - shut(1.2)) + .5); fill(c, '#f2b04a')
    def wall(c):
        c.save(); c.set_fill_rule(1); c.rectangle(-200, -200, 1480, 2400); c.rectangle(270, 470, 540, 830); c.clip(); planks(c, -200, 2200, base=('#3a2a20', '#33251c', '#402f24')); c.restore()
        c.rectangle(270, 470, 540, 830); stroke(c, '#6a4e36', 44); c.rectangle(248, 448, 584, 874); stroke(c, w=8); c.rectangle(292, 492, 496, 786); stroke(c, w=8)
    def floor(c): c.rectangle(-200, 1310, 1480, 900); c.set_source_rgba(*rgba('#4a3626')); c.fill_preserve(); stroke(c, w=8); [(c.move_to(540 + x, 1310), c.line_to(540 + x * 3, 2100), stroke(c, w=5)) for x in range(-500, 501, 125)]
    return over_snow(lit(paint(day, beast, wall, floor), [(540, 900, 720, (.86, .92, 1.0), 1.25)], (.10, .10, .14)), 30, seed=8)


def sandals():
    def floor(c):
        for i in range(8): c.rectangle(-60, i * 250, 1200, 251); c.set_source_rgba(*rgba(('#5a4331', '#523c2c', '#624a36')[i % 3])); c.fill_preserve(); stroke(c, w=7)
    def one(c, x, y, s, rot):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); ellipse(c, 14, 20, 90, 205); fill(c, '#1a110c', .6)
        part(c, [(-58, -190), (0, -210), (58, -190), (78, -60), (62, 100), (66, 180), (0, 205), (-66, 180), (-62, 100), (-78, -60)], '#b39a62', '#6b5733', '#d9c489', 16, 8)
        for yy in range(-165, 185, 30): smooth(c, [(-64, yy), (0, yy + 12), (64, yy)], False); stroke(c, '#5d4a2a', 4)
        smooth(c, [(-66, 20), (-30, -70), (0, -120), (30, -70), (66, 20)], False); stroke(c, w=24); smooth(c, [(-66, 20), (-30, -70), (0, -120), (30, -70), (66, 20)], False); stroke(c, '#8c2f26', 13); c.restore()
    def pairs(c): one(c, 300, 820, 1.35, -.06); one(c, 520, 815, 1.35, .05); one(c, 745, 960, .78, -.05); one(c, 875, 950, .78, .16)
    return lit(paint(floor, pairs), [(330, 560, 980, WARM, 1.35 * fl() * (1 - .55 * ease((K.t - .8) / 2)))], (.09, .09, .13))


def vigil():
    def table(c): c.rectangle(210, 830, 660, 46); c.set_source_rgba(*rgba('#6a4e38')); c.fill_preserve(); stroke(c, w=8); c.rectangle(250, 876, 580, 210); c.set_source_rgba(*rgba('#d8d0bb')); c.fill_preserve(); stroke(c, w=8); [candle(c, x, 830, h) for x, h in ((330, 130), (750, 130))]; [(smooth(c, [(540, 830), (540 + q * 30, 730), (540 + q * 74, 660)], False), stroke(c, '#5d6b46', 8), ellipse(c, 540 + q * 74, 650, 26, 30), fill(c, '#dfd8c4')) for q in (-1, 0, 1)]
    def folk(c):
        for i, (x, y, s) in enumerate(((120, 1120, .95), (330, 1090, .85), (540, 1075, .8), (760, 1090, .85), (970, 1120, .95), (20, 1400, 1.35), (350, 1440, 1.3), (720, 1440, 1.3), (1060, 1400, 1.35))):
            c.save(); c.translate(x, y + 4 * math.sin(K.t * 1.7 + i)); c.scale(s, s); part(c, [(-60, -10), (-150, 70), (-180, 700), (180, 700), (150, 70), (60, -10)], ('#3d3236', '#323842', '#40352c')[i % 3], '#1a171b', '#8b6841', 9, 8); ellipse(c, 0, -62, 72, 82); c.set_source_rgba(*rgba('#1b1617')); c.fill_preserve(); stroke(c, w=7)
            if i % 2: ellipse(c, 0, -150, 32, 27); c.set_source_rgba(*rgba('#1b1617')); c.fill_preserve(); stroke(c, w=7)
            c.restore()
    return lit(paint(planks, table, folk), [(540, 740, 860, WARM, 1.5 * fl())], (.09, .09, .12))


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
    def shadow(c): c.translate(540, 1560 - 40 * math.sin(K.t * 2)); c.scale(1.5, 1.5); rough(c, fur([(-330, 620), (-330, 120), (-250, -40), (-150, -120), (-122, -180), (-76, -150), (0, -166), (76, -150), (122, -180), (150, -120), (250, -40), (350, 110), (370, 620)], 15, 3, 12)); fill(c, '#070507')
    return lit(paint(roof, people, beam, shadow), [(540, 1500, 1250, (1.0, .36, .16), 1.55 * fl()), (540, 500, 800, WARM, .35)], (.10, .08, .10))


def slit():
    def me(c): c.translate(540 + 2 * math.sin(K.t * 47), 850); c.scale(4.1, 4.1); person(c, CHILD, 'terror', look=(-.8 + 1.6 * ease((K.t - .9) / .5), .05), blink=shut(.75))
    def cover(c): c.save(); c.set_fill_rule(1); c.rectangle(-200, -200, 1480, 2400); rough(c, [(-210, 705), (400, 690), (1290, 712), (1290, 985), (560, 1005), (-210, 980)]); c.clip(); c.rotate(math.pi / 2); c.translate(-300, -1180); [(planks(c, -300, 1600, 9, ('#3c2c21', '#35271d', '#443226')), c.translate(1080, 0)) for _ in range(3)]; c.restore(); [(smooth(c, p, False), stroke(c, w=12)) for p in ([(-210, 705), (400, 690), (1290, 712)], [(-210, 980), (560, 1005), (1290, 985)])]
    return lit(paint(me, cover), [(540, 850, 800, (1.0, .50, .24), 1.25 * fl())], (.05, .05, .08))


def behind():
    def beast(c): c.translate(560, 560 + 10 * math.sin(K.t * 2.4)); k = 1.75 + .12 * ease(K.t / 2.5); c.scale(k, k); bear(c, .30 + .10 * math.sin(K.t * 2.4))
    def me(c): c.translate(540 + 1.5 * math.sin(K.t * 47), 1190); c.scale(2.15, 2.15); person(c, CHILD, 'terror', look=(.95 * ease((K.t - .8) / .3), -.5), blink=shut(.75))
    img = lit(paint(lambda c: (c.set_source_rgba(*rgba('#0b090c')), c.paint()), beast, me), [(540, 1700, 1050, (1.0, .42, .18), 1.35 * fl()), (560, 420, 700, (1, .3, .15), .45)], (.05, .05, .07)); on = ease((K.t - .5) / .5) * (1 - shut(1.9)); g = np.array([1, .6, .2], np.float32)
    for q in (-1, 1): img = 1 - (1 - img) * (1 - .6 * on * pool(560 + q * 165, 475, 115) * g)
    return img


def ridge(fires=False):
    def sky(c): c.set_source_rgba(*rgba('#33435c')); c.paint(); ellipse(c, 620, 560, 250, 250); fill(c, '#c9d2d2'); [(ellipse(c, x, y, r, r * .8), fill(c, '#a9b5ba')) for x, y, r in ((540, 500, 46), (690, 640, 60), (720, 470, 28))]
    def hill(c): smooth(c, [(-80, 1050), (300, 930), (620, 850), (900, 900), (1160, 980), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#8797a5')); c.fill_preserve(); stroke(c, w=7); [pine(c, x, y, h, '#111820') for x, y, h in ((90, 1060, 620), (1010, 980, 560))]
    def beast(c):
        down = ease((K.t - .55) / .5) if fires else 0; c.translate(620 + 40 * down, 850 + 150 * down); c.rotate(.5 * down); c.scale(.9, .9)
        rough(c, fur([(-235, 20), (-250, -130), (-180, -250), (-40, -290), (70, -270), (130, -330), (160, -372), (190, -345), (250, -330), (330, -250), (322, -220), (240, -205), (220, -130), (215, 20), (150, 20), (130, -80), (-90, -80), (-120, 20)], 12, 3, 8)); c.set_source_rgba(*rgba('#07080c')); c.fill_preserve(); stroke(c, w=5)
        if not down: ellipse(c, 235, -285, 8, 7); fill(c, '#f2b04a')
    def man(c):
        smooth(c, [(-80, 1330), (300, 1270), (700, 1330), (1160, 1290), (1160, 2100), (-80, 2100)]); c.set_source_rgba(*rgba('#a4b2bb')); c.fill_preserve(); stroke(c, w=8)
        c.translate(240, 1330); part(c, [(-190, 40), (-170, -120), (-60, -230), (50, -210), (110, -60), (130, 40)], '#5f5036', '#2c2519', '#93805a', 14, 8); rough(c, fur([(-50, -230), (-66, -320), (0, -372), (70, -330), (62, -236), (0, -210)], 9, 4, 6)); c.set_source_rgba(*rgba('#43342a')); c.fill_preserve(); stroke(c, w=7)
        c.move_to(20, -215); c.line_to(300, -345); stroke(c, INK, 26); c.move_to(20, -215); c.line_to(300, -345); stroke(c, '#5a5f66', 12); c.move_to(-50, -170); c.line_to(40, -222); stroke(c, INK, 44); c.move_to(-50, -170); c.line_to(40, -222); stroke(c, '#70462a', 28)
    img = over_snow(lit(paint(sky, hill, beast, man), [(620, 560, 1250, (.75, .86, 1.0), 1.05)], (.20, .23, .31)), 210, seed=9)
    if fires and K.t > .4:
        f = math.exp(-(K.t - .4) * 7); g = np.array([1, .75, .4], np.float32); img = 1 - (1 - img) * (1 - np.clip(1.5 * f * pool(560, 965, 620) ** .5, 0, 1) * g); img = img + .5 * f * f
    return img


def stone():
    def back(c): c.set_source_rgba(*rgba('#35435a')); c.paint(); [pine(c, x, 1130, h, '#18222a') for x, h in ((80, 820), (250, 640), (830, 680), (1000, 900))]
    def ground(c): smooth(c, [(-80, 1160), (400, 1090), (700, 1110), (1160, 1150), (1160, 2000), (-80, 2000)]); c.set_source_rgba(*rgba('#a7b4bc')); c.fill_preserve(); stroke(c, w=7)
    def rock(c):
        part(c, [(330, 1170), (350, 640), (420, 480), (560, 440), (680, 500), (740, 680), (760, 1170)], '#70757a', '#3b3f46', '#a4a7a3', 34, 9); part(c, [(250, 1260), (270, 1150), (820, 1150), (850, 1260)], '#5d6268', '#33373e', '#8c908e', 18, 9)
        smooth(c, [(640, 560), (612, 660), (650, 730), (622, 840)], False); stroke(c, '#33373e', 7); smooth(c, [(470, 1000), (500, 1060), (478, 1130)], False); stroke(c, '#33373e', 5)
        smooth(c, [(400, 520), (440, 440), (560, 400), (680, 458), (712, 540), (600, 486), (480, 490)]); c.set_source_rgba(*rgba('#cfd8dc')); c.fill_preserve(); stroke(c, w=7); candle(c, 310, 1320, 90); candle(c, 790, 1330, 70)
    return over_snow(lit(paint(back, ground, rock), [(330, 1200, 560, WARM, 1.1 * fl()), (790, 1220, 480, WARM, .9 * fl()), (540, 400, 1200, COLD, .5)], (.19, .22, .30)), 130, seed=5)


HUNTERLESS = spec(style='crop', width=1.02, length=1.1, top='#4a4238', top_dark='#29241f', trim='#857250', brow=1.3)
FATHER = spec(style='crop', width=1.06, length=1.05, top='#37434e', top_dark='#20272e', trim='#84785c', beard='#211b1a', brow=1.4, skin='#876c50')

# picture, spoken line, seconds (used only until there is a voice), effects
#   line:    stars = amber words, / = next caption. Numbers may stay as digits. Odd spelling for the voice: {shown|spoken}
#   effects: name@moment. The moment is seconds (roar@.4), or a word (roar@breaks), or a word and a bit (roar@breaks+.1)
STORY = [
    (alone, 'You are *seven.*', 1.9, 'dread=.5'),
    (lambda: village(False), 'Your village is / about *fifteen* houses. / Then... *forest.*', 3.3, 'wind'),
    (lambda: village('rise'), 'In November, / something / *comes out.*', 3.0, 'growl@1.1'),
    (corn, 'It steals the corn / before *dawn.*', 2.4, 'swipe@.4'),
    (tracks, 'It leaves *tracks.* / You put / your *foot* / beside one.', 3.2, ''),
    (logs, 'December *ninth.* / Most of the men / are *away,* / cutting logs.', 3.4, 'wind'),
    (door, 'And it walks / into a *house.*', 2.5, 'hit growl@.3 dread=.8'),
    (sandals, 'A woman / and a *little boy* / do not survive.', 3.4, 'dread=.6'),
    (vigil, 'The next night, / neighbors *sit* / with the dead.', 3.1, ''),
    (fire, 'Everyone knows / bears *fear* fire.', 2.9, 'fire'),
    (dark, "This one *doesn't.*", 2.4, "hush@doesn't bighit@doesn't roar@doesn't+.03 hold=1.1 dread=1"),
    (beams, 'The lamp goes *out.* / People *climb* / into the roof.', 3.5, 'growl@.4 dread=1.1'),
    (child, 'You are hiding / in *another* house. / Ten of you. / Mostly *children.*', 4.2, 'heart'),
    (window, 'Minutes later... / the window *breaks.*', 2.9, 'crash@breaks roar@breaks+.15 heart hold=1.1'),
    (lambda: fire(True), 'The fire is *scattered.* / Then... *dark.*', 2.6, 'swipe@.2 heart'),
    (slit, "You don't *move.*", 1.9, 'heart dread=1.2'),
    (behind, "You hear *breathing.* / It isn't *yours.*", 3.3, 'breath@.2 heart hold=.5'),
    (candles, 'In two days, / *seven* people / are gone.', 3.3, 'dread=.5'),
    (hunter, 'Then an / *old hunter* comes. / He is *fifty-seven.*', 3.3, 'hit wind'),
    (ridge, 'December *fourteenth.* / He gets *close.*', 2.9, 'wind heart dread=.9'),
    (lambda: ridge(True), '', 2.0, 'hush@.4 shot@.4 dread=.3'),
    (lambda: village(False, False), 'The bear is *dead.* / But one by one, / the families *leave.*', 3.7, 'wind'),
    (tally, 'One village boy / grew up / to *hunt bears.* / He counted / *one hundred / and two.*', 4.3, 'scratch'),
    (stone, 'Then he *stopped.* / And raised a stone / for the *dead.*', 3.7, 'wind'),
    (last_eyes, 'This *really* happened. / Search for / *Sankebetsu, 1915.*', 4.6, 'breath@.6 hold=.8 dread=.8'),
]
