"""People and animals for the stories, in the same ink look as the boy but never the boy himself.

person(c, spec, mood, look): head and shoulders, head about 200 wide round (0, 0).
bear(c, open_, glow): a bear's head, about 400 wide.
"""
import math, random
from character import INK, EYE, MOUTH, TEETH, ellipse, fill, part, rgba, smooth, stroke


def spec(**k):
    """What a person looks like. Change any of these to make someone new."""
    # style: bowl bun crop long None   wear: kimono straw coat shirt robe   hat: fur brim cap scarf None   old: 0 or 1   beard: a colour or None
    d = dict(skin='#8f7558', dark='#5b4535', lit='#c39a68', hair='#1c1718', style='bowl', top='#3b4650', top_dark='#242b33', trim='#8b7a5c',
             width=1.0, length=1.0, old=0, beard=None, brow=1.0, iris='#3a2415', wear='kimono', hat=None, scar=False)
    d.update(k); return d


def fur(pts, size=14, seed=1, n=9):
    """Turns a smooth outline into ragged fur."""
    r = random.Random(seed); out = []; cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        for i in range(n):
            t = i / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; d = math.hypot(x - cx, y - cy) or 1
            k = (size * r.uniform(.5, 1.3)) if i % 2 else -size * .25
            out.append((x + (x - cx) / d * k, y + (y - cy) / d * k))
    return out


def rough(c, pts):
    for i, p in enumerate(pts): (c.line_to if i else c.move_to)(*p)
    c.close_path()


def hair_lines(c, pts, col='#4a3d38', n=44, seed=2):
    """Fine strands inside a hair shape."""
    c.save(); smooth(c, pts); c.clip(); r = random.Random(seed); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for i in range(n):
        x = min(xs) + (max(xs) - min(xs)) * (i + .5) / n; m = (min(xs) + max(xs)) / 2
        smooth(c, [(m + (x - m) * .35, min(ys) - 4), (m + (x - m) * .85, (min(ys) + max(ys)) / 2 - 20), (x + r.uniform(-4, 4), max(ys) + 6)], False); stroke(c, col if i % 3 else '#6b5a52', r.uniform(1, 2.6), .8)
    c.restore()


def person(c, s, mood='scared', look=(0, 0), talk=0.0, blink=0.0):
    w, l = s['width'], s['length']; P = lambda pts: [(x * w, y * l if y > 0 else y) for x, y in pts]; M = lambda pts: [(-x, y) for x, y in pts]
    # clothes
    if s['wear'] == 'straw':
        cape = [(-60, 118), (-150, 165), (-225, 330), (-250, 620), (250, 620), (225, 330), (150, 165), (60, 118)]
        part(c, cape, '#86704a', '#4d3e29', '#b3935a', 26); c.save(); smooth(c, cape); c.clip(); r = random.Random(5)
        for i in range(70):
            x = -250 + i * 7.3; smooth(c, [(x * .35, 110), (x * .8, 300), (x + r.uniform(-9, 9), 640)], False); stroke(c, '#3a2d1c', r.uniform(2, 4), .8)
        for y in (215, 345): smooth(c, [(-250, y + 50), (0, y), (250, y + 50)], False); stroke(c, INK, 6)
        c.restore()
    else:
        part(c, [(-44, 118), (-118, 152), (-166, 250), (-182, 620), (182, 620), (166, 250), (118, 152), (44, 118)], s['top'], s['top_dark'], s['trim'], 24)
        for q in (-1, 1): smooth(c, [(q * 104, 250), (q * 112, 400), (q * 108, 620)], False); stroke(c, w=4.5)
        r = random.Random(9); c.save(); smooth(c, [(-44, 118), (-118, 152), (-166, 250), (-182, 620), (182, 620), (166, 250), (118, 152), (44, 118)]); c.clip()
        for i in range(-4, 5):
            for j in range(5):                                                  # small woven pattern
                x, y = i * 44 + (j % 2) * 22, 220 + j * 62; c.move_to(x - 7, y); c.line_to(x + 7, y); c.move_to(x, y - 7); c.line_to(x, y + 7)
        stroke(c, s['trim'], 3, .45); c.restore()
    part(c, [(-32 * w, 78 * l), (32 * w, 78 * l), (38, 150), (0, 182), (-38, 150)], s['dark'], '#33261f', s['dark'], 6, 5)
    if s['wear'] == 'kimono':                                                   # two collar bands crossing, tucked into a belt
        c.save(); smooth(c, [(-44, 118), (-118, 152), (-166, 250), (-182, 620), (182, 620), (166, 250), (118, 152), (44, 118)]); c.clip()
        def band(q):
            pts = [(q * 34, 96), (q * 66, 104), (q * -66, 440), (q * -106, 440)]
            rough(c, pts); c.set_source_rgba(*rgba(s['trim'] if q < 0 else s['dark'])); c.fill_preserve(); stroke(c, w=5)
            c.move_to(q * 50, 100); c.line_to(q * -86, 440); stroke(c, INK, 2.5, .7)
        rough(c, [(-34, 120), (34, 120), (0, 196)]); fill(c, s['dark']); band(1); band(-1)
        c.rectangle(-200, 372, 400, 92); c.set_source_rgba(*rgba(s['top_dark'])); c.fill_preserve(); stroke(c, w=6)
        c.move_to(-200, 418); c.line_to(200, 418); stroke(c, s['trim'], 4, .7); c.restore()
    if s['wear'] in ('coat', 'shirt'):                                          # western clothes, about 1800 to 1950
        rough(c, [(-40, 118), (40, 118), (20, 300 if s['wear'] == 'coat' else 190), (-20, 300 if s['wear'] == 'coat' else 190)]); fill(c, '#a89c80')
        for q in (-1, 1): part(c, [(q * 34, 92), (q * 50, 112), (q * 40, 176), (q * 4, 150)], '#b8ac8e', '#7d735c', '#d8cdae', 5, 5)
        if s['wear'] == 'coat':
            for q in (-1, 1): part(c, [(q * 48, 112), (q * 104, 160), (q * 74, 206), (q * 92, 226), (q * 8, 344), (q * 26, 210)], s['top_dark'], '#15171b', s['top'], 7, 5)
            c.move_to(6, 344); c.line_to(6, 620); stroke(c, w=5); [(ellipse(c, 26, y, 9, 9), fill(c, s['trim']), ellipse(c, 26, y, 9, 9), stroke(c, w=3.5)) for y in (380, 450, 520, 590)]
        else:
            c.move_to(0, 190); c.line_to(0, 620); stroke(c, w=4)
            for q in (-1, 1): smooth(c, [(q * 84, 138), (q * 92, 300), (q * 78, 620)], False); stroke(c, INK, 27); smooth(c, [(q * 84, 138), (q * 92, 300), (q * 78, 620)], False); stroke(c, s['trim'], 17)
    if s['wear'] == 'robe':                                                     # a plain long robe or dress with a simple neck
        smooth(c, [(-58, 120), (0, 196), (58, 120)], False); stroke(c, INK, 24); smooth(c, [(-58, 120), (0, 196), (58, 120)], False); stroke(c, s['trim'], 14)
        for x in (-70, -24, 30, 76): smooth(c, [(x * .8, 290), (x, 440), (x * 1.2, 620)], False); stroke(c, INK, 3.5, .7)
    # head
    for q in (-1, 1): part(c, [(q * 90 * w, -6), (q * 110 * w, -12), (q * 113 * w, 16), (q * 100 * w, 42), (q * 86 * w, 36)], s['skin'], s['dark'], s['lit'], 6, 5)
    jaw = 44 if s['old'] else 34
    face = P([(0, -112), (-64, -96), (-96, -40), (-93, 22), (-76, 72), (-jaw, 112), (0, 120), (jaw, 112), (76, 72), (93, 22), (96, -40), (64, -96)])
    part(c, face, s['skin'], s['dark'], s['lit'], 24)
    c.save(); smooth(c, face); c.clip()
    for q in (-1, 1):                                                            # hollow cheeks
        smooth(c, [(q * 92 * w, 30), (q * 60 * w, 48), (q * 50 * w, 84 * l), (q * 74 * w, 92 * l)]); fill(c, s['dark'], .55)
        if s['old']:
            for i in range(5): c.move_to(q * (88 - i * 7) * w, 40 + i * 9); c.line_to(q * (66 - i * 6) * w, 50 + i * 11); stroke(c, INK, 2.5, .6)
    c.restore()
    r = random.Random(11)                                                       # skin: pores and fine lines
    for _ in range(26): x, y = r.uniform(-70, 70) * w, r.uniform(30, 82) * l; ellipse(c, x, y, r.uniform(.8, 1.7), r.uniform(.8, 1.5)); fill(c, s['dark'], .6)
    lid = {'scared': 1.12, 'terror': 1.3, 'grim': .62, 'sad': .8, 'calm': .9}[mood]; pup = {'scared': .8, 'terror': .42, 'grim': .8, 'sad': 1, 'calm': 1}[mood]
    for q in (-1, 1):
        ex, ey, rx, ry = q * 41 * w, 0, 29, 29 * lid * (1 - blink)
        smooth(c, [(ex - 41, -6), (ex, -42 - 6 * lid), (ex + 41, -6), (ex + 30, 38), (ex, 48), (ex - 30, 38)]); fill(c, '#2b1b18', .66)
        if s['scar'] and q > 0:                                                  # on the skin above and below; the eye itself covers it
            smooth(c, [(ex + 9, -66), (ex + 15, -20), (ex + 14, 20), (ex + 5, 70)], False); stroke(c, '#5a2f26', 11, .8); smooth(c, [(ex + 9, -66), (ex + 15, -20), (ex + 14, 20), (ex + 5, 70)], False); stroke(c, '#c08a72', 7)
            smooth(c, [(ex + 7, -64), (ex + 13, -20), (ex + 12, 20), (ex + 3, 68)], False); stroke(c, '#e0a98e', 2, .8); [(c.move_to(ex + 2, y), c.line_to(ex + 23, y - 5), stroke(c, INK, 3)) for y in (-54, 46, 58)]
        if ry > 3:
            c.save(); ellipse(c, ex, ey, rx, ry); c.clip(); c.set_source_rgba(*rgba(EYE)); c.paint(); ellipse(c, ex, ey - ry * .95, rx + 8, ry * .6); fill(c, '#8d7a55', .55)
            px, py = ex + look[0] * 12, ey + look[1] * 11
            if mood == 'terror':
                for i in range(6):
                    a = i * 1.05 + .3; c.move_to(ex + 30 * math.cos(a), ey + 34 * math.sin(a)); c.line_to(ex + 19 * math.cos(a + .2), ey + 21 * math.sin(a + .2)); stroke(c, '#8b2c22', 2)
            ellipse(c, px, py, 14 * pup + 2, 14 * pup + 2); fill(c, s['iris']); ellipse(c, px, py, 8.5 * pup, 8.5 * pup); fill(c, INK); ellipse(c, px - 5 * pup, py - 5 * pup, 3.4, 3.4); fill(c, '#fff6da')
            c.restore(); ellipse(c, ex, ey, rx, ry); stroke(c, w=4.5)
        else: smooth(c, [(ex - rx, ey), (ex, ey + 7), (ex + rx, ey)], False); stroke(c, w=6)
        smooth(c, [(ex - 24, 40), (ex, 47), (ex + 24, 40)], False); stroke(c, INK, 3, .7)
        tilt = {'grim': .34, 'scared': -.30, 'terror': -.36, 'sad': -.26, 'calm': 0}[mood] * -q; b = s['brow']
        c.save(); c.translate(ex, -46 - 9 * (lid > 1)); c.rotate(tilt); smooth(c, [(-29, 4 * b), (-6, -7 * b), (28, -2), (29, 5 * b), (-4, 4 * b)]); fill(c, s['beard'] or INK); c.restore()
    smooth(c, [(-4, 8), (-10, 44), (-15, 56 * l), (0, 64 * l), (15, 56 * l)], False); stroke(c, w=5)
    if s['old']:
        for y in (-74, -86): smooth(c, [(-40, y + 4), (0, y), (40, y + 4)], False); stroke(c, INK, 3, .7)
        for q in (-1, 1): smooth(c, [(q * 24, 60 * l), (q * 38, 80 * l), (q * 34, 100 * l)], False); stroke(c, INK, 3.5, .8)
    y = 88 * l
    if mood in ('scared', 'terror') or talk > .1:
        h = {'terror': 44, 'scared': 17}.get(mood, 24 * talk); ww = 25 if mood == 'terror' else 21; y -= h * .3
        pts = [(-ww, y + h * .4), (-ww * .6, y - 3), (ww * .6, y - 3), (ww, y + h * .4), (ww * .6, y + h * .9), (-ww * .6, y + h * .9)]
        c.save(); smooth(c, pts); c.clip(); c.set_source_rgba(*rgba(MOUTH)); c.paint()
        for i in range(-2, 2): c.rectangle(i * 12 + 1, y - 8, 10.5, 15 + (i % 2) * 3); c.set_source_rgba(*rgba(TEETH)); c.fill_preserve(); stroke(c, INK, 2.5)
        c.restore(); smooth(c, pts); stroke(c, w=5)
    else: smooth(c, [(-23, y + 3), (0, y - (4 if mood != 'calm' else 0)), (23, y + 4)], False); stroke(c, w=5.5)
    if s['beard']:
        bd = fur(P([(-88, 40), (-62, 76), (-26, 80), (0, 76), (26, 80), (62, 76), (88, 40), (80, 110), (40, 176), (0, 196), (-40, 176), (-80, 110)]), 9, 4, 7)
        rough(c, bd); c.set_source_rgba(*rgba(s['beard'])); c.fill_preserve(); stroke(c, w=5)
        for i in range(-5, 6): smooth(c, [(i * 13, 104 * l), (i * 12, 140 * l), (i * 7, 176 * l)], False); stroke(c, '#4c443c', 3, .8)
        smooth(c, [(-26, 97 * l), (0, 90 * l), (26, 98 * l)], False); stroke(c, INK, 7)
    _hair(c, s, w)


def _hair(c, s, w):
    top = {'bowl': [(-103, 8), (-108, -50), (-78, -116), (0, -138), (78, -116), (108, -50), (103, 8), (86, 2), (80, -44), (40, -52), (0, -48), (-40, -54), (-80, -44), (-86, 2)],
           'bun': [(-98, -8), (-106, -60), (-72, -120), (0, -136), (72, -120), (106, -60), (98, -8), (84, -44), (46, -86), (0, -76), (-46, -88), (-84, -44)],
           'long': [(-118, 190), (-122, 40), (-108, -60), (-72, -122), (0, -140), (72, -122), (108, -60), (122, 40), (118, 190), (92, 170), (88, 20), (70, -50), (14, -96), (-50, -60), (-84, 10), (-90, 170)],
           'crop': [(-98, -20), (-102, -62), (-70, -116), (0, -130), (70, -116), (102, -62), (98, -20), (84, -60), (40, -82), (0, -80), (-40, -84), (-84, -60)]}.get(s['style'])
    if s['style'] == 'bun': part(c, [(-40, -128), (-46, -168), (0, -192), (46, -168), (40, -128)], s['hair'], '#0d0a0c', '#4a3530', 8)
    if top:
        top = [(x * w, y) for x, y in top]; part(c, top, s['hair'], '#0d0a0c', '#4a3530', 12); hair_lines(c, top)
    if s['hat'] in ('brim', 'cap'):
        col, dk, lt = s['top_dark'], '#14161a', s['top']
        part(c, [(-94 * w, -62), (-88, -150 if s['hat'] == 'cap' else -196), (0, -166 if s['hat'] == 'cap' else -206), (88, -150 if s['hat'] == 'cap' else -196), (94 * w, -62)], col, dk, lt, 18)
        if s['hat'] == 'brim': part(c, [(-176, -58), (-90, -84), (0, -88), (90, -84), (176, -58), (90, -46), (0, -42), (-90, -46)], col, dk, lt, 8); c.move_to(-92 * w, -96); c.line_to(92 * w, -96); stroke(c, s['trim'], 15)
        else: part(c, [(-100, -66), (0, -88), (100, -66), (84, -42), (0, -54), (-84, -42)], dk, '#0c0d10', col, 6)
    if s['hat'] == 'scarf':                                                     # a cloth tied round the head
        pts = [(-112, 90), (-122, -20), (-100, -110), (0, -152), (100, -110), (122, -20), (112, 90), (70, 150), (82, 60), (92, -20), (64, -84), (0, -100), (-64, -84), (-92, -20), (-82, 60), (-70, 150)]
        part(c, pts, s['top'], s['top_dark'], s['trim'], 15); [(smooth(c, [(q * 20, -146), (q * 84, -96), (q * 106, 10)], False), stroke(c, INK, 3.5, .7)) for q in (-1, 1)]
    if s['hat'] == 'fur':
        pts = fur([(-120, -34), (-112, -120), (-50, -176), (50, -176), (112, -120), (120, -34), (60, -52), (-60, -52)], 11, 3, 8)
        rough(c, pts); c.set_source_rgba(*rgba('#4b3a2c')); c.fill_preserve(); stroke(c, w=6)
        for q in (-1, 1):
            f = fur([(q * 92, -50), (q * 124, -44), (q * 128, 60), (q * 104, 84), (q * 88, 30)], 8, 6, 7); rough(c, f); c.set_source_rgba(*rgba('#5b4735')); c.fill_preserve(); stroke(c, w=5)
        r = random.Random(4)
        for _ in range(50):
            x, y = r.uniform(-100, 100), r.uniform(-165, -62); c.move_to(x, y); c.line_to(x + r.uniform(-6, 6), y + r.uniform(10, 18)); stroke(c, '#87694a' if x < 0 else '#2a1f18', 3, .8)


def figure(c, s, mood='scared', step=0.0, **k):
    """The whole person, standing. About 1000 tall, feet at y = 905. step: make it grow with time to walk."""
    for q in (-1, 1):
        x = q * 52; f = 46 * math.sin(step) * q; lift = 26 * max(0, math.cos(step) * q)
        part(c, [(x - 46, 540), (x + 46, 540), (x + 34 + f, 860 - lift), (x - 34 + f, 860 - lift)], '#37332f', '#1c1a1a', '#5d564c', 9, 7); part(c, [(x - 38 + f, 850 - lift), (x + 36 + f, 850 - lift), (x + 54 + f, 896 - lift), (x - 46 + f, 898 - lift)], '#2a1f19', '#120d0b', '#54402f', 6, 6)
    c.save(); c.rectangle(-400, -400, 800, 1010); c.clip(); person(c, s, mood, **k); c.restore()
    c.move_to(-180, 610); c.line_to(180, 610); stroke(c, w=6)


def bear(c, open_=1.0, glow='#e8a33a', col='#3a2920', light='#6e4a30'):
    """A huge brown bear, face on."""
    r = random.Random(7)
    body = fur([(-250, -120), (-430, 60), (-520, 420), (-540, 900), (540, 900), (520, 420), (430, 60), (250, -120), (0, -190)], 26, 2, 13); rough(c, body); c.set_source_rgba(*rgba('#241914')); c.fill_preserve(); stroke(c, w=8)
    for q in (-1, 1):
        rough(c, fur([(q * 128, -190), (q * 170, -262), (q * 232, -236), (q * 226, -150), (q * 178, -112)], 12, 5, 7)); c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, w=7); ellipse(c, q * 190, -182, 26, 32); fill(c, '#120c0a')
    hd = fur([(0, -232), (-110, -214), (-196, -120), (-226, 10), (-196, 120), (-120, 190), (0, 214), (120, 190), (196, 120), (226, 10), (196, -120), (110, -214)], 20, 1, 9)
    rough(c, hd); c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, w=8)
    c.save(); rough(c, hd); c.clip()
    for _ in range(1000):
        a, d = r.uniform(0, 6.28), r.uniform(.28, 1.05); x, y = math.cos(a) * 225 * d, -8 + math.sin(a) * 220 * d; n = r.uniform(18, 38)
        c.move_to(x, y); c.line_to(x + math.cos(a) * n * .7, y + math.sin(a) * n * .7 + 8); stroke(c, r.choice((light, '#8f6a48', '#57402f')) if x < 40 and r.random() < .7 else r.choice(('#170f0c', '#2c1d15', '#4a3424')), r.uniform(1.6, 4), .8)
    c.restore()
    for q in (-1, 1):
        smooth(c, [(q * 40, -62), (q * 88, -92), (q * 136, -60), (q * 120, -18), (q * 62, -14)]); fill(c, '#0c0808')
        ellipse(c, q * 88, -46, 21, 19); fill(c, glow); ellipse(c, q * 86, -46, 7, 10); fill(c, INK); ellipse(c, q * 80, -53, 4, 4); fill(c, '#fff3cf')
        smooth(c, [(q * 30, -52), (q * 84, -88), (q * 146, -84), (q * 134, -108), (q * 74, -112)]); fill(c, '#1a110d')
    o = 92 * open_
    if o > 4:
        jaw = [(-98, 96), (-88, 132 + o), (-44, 168 + o), (0, 176 + o), (44, 168 + o), (88, 132 + o), (98, 96)]
        smooth(c, [(x * 1.14, y + 16) for x, y in jaw]); c.set_source_rgba(*rgba('#2a1c15')); c.fill_preserve(); stroke(c, w=7)
        c.save(); smooth(c, jaw); c.clip(); c.set_source_rgba(*rgba('#300c0e')); c.paint(); smooth(c, [(-52, 190 + o), (-44, 128 + o * .6), (0, 116 + o * .6), (44, 128 + o * .6), (52, 190 + o)]); fill(c, '#7c2f2e'); c.restore(); smooth(c, jaw); stroke(c, w=7)
        def tooth(x, y, w, h): smooth(c, [(x - w, y), (x + w, y), (x + w * .35, y + h * .7), (x, y + h), (x - w * .35, y + h * .7)]); c.set_source_rgba(*rgba(TEETH)); c.fill_preserve(); stroke(c, w=4)
        for q in (-1, 1): tooth(q * 62, 150 + o, 11, -58 * open_ - 10); [tooth(q * x, 168 + o, 7, -20) for x in (12, 32)]
    muz = fur([(-62, 6), (-104, 62), (-100, 112), (-46, 136), (0, 122), (46, 136), (100, 112), (104, 62), (62, 6), (0, -14)], 7, 8, 7); rough(c, muz); c.set_source_rgba(*rgba(light)); c.fill_preserve(); stroke(c, w=7)
    if o > 4:
        for q in (-1, 1): tooth(q * 70, 124, 13, 66); [tooth(q * x, 126, 8, 22) for x in (14, 34)]
    smooth(c, [(-46, 20), (0, 6), (46, 20), (34, 56), (0, 70), (-34, 56)]); c.set_source_rgba(*rgba('#120c0c')); c.fill_preserve(); stroke(c, w=5); ellipse(c, -16, 24, 12, 5); fill(c, '#8d8177', .8)
    c.move_to(0, 70); c.line_to(0, 118); stroke(c, w=6)
    for i in range(3): smooth(c, [(-34, -8 - i * 15), (0, -18 - i * 15), (34, -8 - i * 15)], False); stroke(c, INK, 5)


def paw(c, s=1.0, col='#3a2920'):
    """A bear's paw seen from the front, claws down."""
    c.save(); c.scale(s, s); r = random.Random(3)
    rough(c, fur([(-96, -420), (-104, -120), (-132, 0), (-112, 92), (0, 116), (112, 92), (132, 0), (104, -120), (96, -420)], 15, 2, 9)); c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, w=8)
    for _ in range(420):
        x, y = r.uniform(-95, 95), r.uniform(-400, 60); c.move_to(x, y); c.line_to(x + r.uniform(-5, 5), y + r.uniform(20, 42)); stroke(c, r.choice(('#7a5334', '#94704c', '#57402f')) if x < 10 else r.choice(('#170f0c', '#3a281c')), r.uniform(1.8, 4), .8)
    for i in range(5):
        x = -96 + i * 48; y = 92 + 14 * (1 - abs(i - 2) / 2)
        ellipse(c, x, y - 14, 31, 34); c.set_source_rgba(*rgba('#4a3426')); c.fill_preserve(); stroke(c, w=6)
        smooth(c, [(x - 13, y + 2), (x + 13, y + 2), (x + 13, y + 54), (x - 5, y + 112), (x - 10, y + 54)]); c.set_source_rgba(*rgba('#cbb98c')); c.fill_preserve(); stroke(c, w=5)
    c.restore()
