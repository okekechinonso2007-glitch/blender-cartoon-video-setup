"""The World Keeper: draws the boy in code, so he looks the same in every video.

Make the character picture:  python3 character.py
Everything is measured from the middle of his head (0, 0). His head is about 200 wide.
"""
import json, math, os, random
import cairocffi as cairo

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- His colours. Change a colour here and it changes everywhere. ----
INK = '#0d0a0c'
SKIN, SKIN_DARK, SKIN_LIT = '#7a4a2e', '#4e2c1e', '#a86a3c'
HAIR, HAIR_LIT = '#171216', '#4a3530'
HOODIE, HOODIE_DARK, HOODIE_LIT = '#262326', '#161417', '#4f423a'
TROUSERS, TROUSERS_DARK = '#232228', '#151419'
EYE, IRIS, TEETH, MOUTH = '#efe3bd', '#5b3517', '#e6d7a4', '#2a0d10'
WHITE, GLASSES = '#e9e2d0', '#15110f'

# ---- His moods: (left brow tilt, right brow tilt, brow height, eye open, pupil size, mouth) ----
MOODS = {
    'calm':     (0.00, 0.00, 0, 1.00, 1.00, 'small'),
    'curious':  (-.30, 0.14, -6, .95, 1.05, 'smirk'),
    'creepy':   (0.34, 0.34, 9, .80, .62, 'grin'),
    'scared':   (-.30, -.30, -5, 1.14, .50, 'scream'),
}


def rgba(h, a=1.0):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (a,)


def smooth(c, pts, closed=True):
    """A soft hand-drawn curve through a list of points."""
    n = len(pts)
    get = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    c.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        a, b, d, e = get(i - 1), get(i), get(i + 1), get(i + 2)
        c.curve_to(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6,
                   d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
    if closed:
        c.close_path()


def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry)
    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def fill(c, col, a=1.0):
    c.set_source_rgba(*rgba(col, a)); c.fill()


def stroke(c, col=INK, w=5, a=1.0):
    c.set_line_width(w); c.set_source_rgba(*rgba(col, a)); c.stroke()


def part(c, pts, col, dark, lit, shift=16, w=6):
    """One body part: flat colour, shadow on the right, lamp light on the left edge, ink line."""
    c.save()
    smooth(c, pts); c.clip()
    c.set_source_rgba(*rgba(dark)); c.paint()
    c.save(); c.translate(-shift, -shift * .3); smooth(c, pts); fill(c, col); c.restore()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(-2000, -2000, 4000, 4000)
    c.save(); c.translate(7, 3); smooth(c, pts); c.restore(); fill(c, lit)
    c.restore()
    smooth(c, pts); stroke(c, w=w)


def globe(c, x, y, r):
    """The white world logo on his hoodie, showing Africa and Europe."""
    lands = json.load(open(os.path.join(HERE, 'globe_logo.json')))
    c.save(); c.translate(x, y)
    ellipse(c, 0, 0, r, r); c.clip_preserve(); fill(c, '#1b1a20')
    for ring in lands:
        for i, (px, py) in enumerate(ring):
            (c.line_to if i else c.move_to)(px * r, py * r)
        c.close_path(); c.set_source_rgba(*rgba(WHITE)); c.fill_preserve(); stroke(c, WHITE, .8)
    c.restore()
    ellipse(c, x, y, r, r); stroke(c, WHITE, 3.5)


def mirror(pts):
    return [(-x, y) for x, y in pts]


def body(c):
    leg = [(-62, 318), (-4, 322), (-6, 420), (-12, 540), (-70, 540), (-72, 430)]
    shoe = [(-82, 566), (-74, 540), (-44, 530), (-12, 540), (-8, 568), (-44, 574)]
    for m in (lambda p: p, mirror):
        part(c, m(shoe), '#26242a', '#151318', '#4b4340', 10)
        smooth(c, m([(-84, 562), (-44, 566), (-7, 562), (-7, 576), (-44, 580), (-86, 576)])); fill(c, WHITE)
        smooth(c, m([(-84, 562), (-44, 566), (-7, 562), (-7, 576), (-44, 580), (-86, 576)])); stroke(c, w=4)
        part(c, m(leg), TROUSERS, TROUSERS_DARK, '#403a38', 14)
        # cargo pocket and folds
        smooth(c, m([(-72, 405), (-44, 408), (-45, 452), (-72, 450)])); stroke(c, w=3.5)
        for yy in (500, 516):
            smooth(c, m([(-64, yy), (-40, yy + 7), (-20, yy)]), False); stroke(c, w=3)
    hand = [(-118, 306), (-96, 302), (-88, 326), (-98, 350), (-114, 348), (-122, 328)]
    arm = [(-62, 138), (-92, 168), (-112, 240), (-126, 308), (-86, 318), (-74, 262), (-58, 210)]
    part(c, hand, SKIN, SKIN_DARK, SKIN_LIT, 8, 5)
    part(c, mirror(hand), SKIN, SKIN_DARK, SKIN_LIT, 8, 5)
    part(c, arm, HOODIE, HOODIE_DARK, HOODIE_LIT, 10)
    part(c, mirror(arm), HOODIE, HOODIE_DARK, HOODIE_LIT, 10)
    torso(c)


def torso(c):
    part(c, [(-44, 120), (-76, 146), (-78, 230), (-80, 322), (0, 334), (80, 322), (78, 230), (76, 146), (44, 120)],
         HOODIE, HOODIE_DARK, HOODIE_LIT, 20)
    smooth(c, [(-79, 308), (0, 319), (79, 308)], False); stroke(c, w=3.5)
    smooth(c, [(-46, 308), (-42, 282), (0, 275), (42, 282), (46, 308)], False); stroke(c, w=3.5)
    globe(c, 0, 232, 34)


def neck_and_hood(c):
    part(c, [(-30, 84), (30, 84), (34, 136), (0, 156), (-34, 136)], SKIN_DARK, '#3a2017', SKIN_DARK, 8, 5)
    for m in (lambda p: p, mirror):
        part(c, m([(-36, 104), (-70, 120), (-74, 146), (-34, 164), (-2, 172), (-10, 156), (-32, 136)]),
             HOODIE, HOODIE_DARK, HOODIE_LIT, 8, 5)
        smooth(c, m([(-20, 166), (-24, 178), (-22, 192)]), False); stroke(c, WHITE, 4)


def head(c, mood='calm', look=(0, 0), talk=0.0, blink=0.0, seed=7):
    """look = where his eyes point (-1 to 1), talk = mouth open 0 to 1, blink = eyes shut 0 to 1."""
    tl, tr, by, open_, pup, mouth = MOODS[mood]
    for s in (-1, 1):
        part(c, [(s * 92, -8), (s * 116, -16), (s * 120, 12), (s * 106, 38), (s * 90, 34)], SKIN, SKIN_DARK, SKIN_LIT, 6, 5)
        smooth(c, [(s * 98, 4), (s * 109, 2), (s * 104, 22)], False); stroke(c, SKIN_DARK, 4)
    face = [(0, -112), (-62, -98), (-98, -40), (-96, 20), (-74, 72), (-34, 106), (0, 113),
            (34, 106), (74, 72), (96, 20), (98, -40), (62, -98)]
    part(c, face, SKIN, SKIN_DARK, SKIN_LIT, 24)
    for s in (-1, 1):
        ex, ey, rx, ry = s * 43, 4, 31, 33 * open_ * (1 - blink)
        ellipse(c, ex, 12, 43, 45); fill(c, '#3a1f18', .62)                     # tired shadow round the eye
        if ry > 3:
            c.save(); ellipse(c, ex, ey, rx, ry); c.clip(); c.set_source_rgba(*rgba(EYE)); c.paint()
            ellipse(c, ex, ey - 32, rx + 8, 20); fill(c, '#8d7a55', .55)       # lid shadow
            px, py = ex + look[0] * 15, ey + look[1] * 13
            ellipse(c, px, py, 15 * pup + 2, 15 * pup + 2); fill(c, IRIS)
            ellipse(c, px, py, 9.5 * pup, 9.5 * pup); fill(c, INK)
            ellipse(c, px - 5 * pup, py - 6 * pup, 3.6, 3.6); fill(c, '#fff6da')
            c.restore()
            ellipse(c, ex, ey, rx, ry); stroke(c, w=4.5)
            smooth(c, [(ex - 24, 40), (ex, 48), (ex + 24, 40)], False); stroke(c, '#22110d', 3)
        else:
            smooth(c, [(ex - rx, ey), (ex, ey + 8), (ex + rx, ey)], False); stroke(c, w=6)
        tilt = (tl if s < 0 else tr) * (1 if s < 0 else -1)
        c.save(); c.translate(ex, -50 + by); c.rotate(tilt)
        smooth(c, [(-30, 3), (-8, -8), (28, -2), (30, 5), (-6, 3)]); fill(c, INK); c.restore()
        ellipse(c, ex, 8, 46, 46); stroke(c, GLASSES, 6.5)                       # glasses
        c.new_sub_path(); c.arc(ex, 8, 46, 3.35, 4.3); stroke(c, '#b98a4c', 2.5)
        c.move_to(s * 87, 2); c.line_to(s * 104, -4); stroke(c, GLASSES, 7)
    smooth(c, [(-6, 2), (0, -2), (6, 2)], False); stroke(c, GLASSES, 7)
    smooth(c, [(-9, 52), (-2, 58), (9, 52)], False); stroke(c, '#2c1510', 4.5)
    _mouth(c, mouth, talk)
    _hair(c, seed)


def _mouth(c, kind, talk):
    if kind == 'small' and talk < .08:
        smooth(c, [(-20, 82), (0, 79), (20, 83)], False); stroke(c, w=5); return
    if kind == 'smirk' and talk < .08:
        smooth(c, [(-22, 84), (4, 86), (30, 74)], False); stroke(c, w=5)
        smooth(c, [(28, 68), (33, 74), (31, 80)], False); stroke(c, w=3.5); return
    k = {'small': (22, 78, 20 * talk), 'smirk': (24, 78, 20 * talk),
         'grin': (54, 70, 27 + 8 * talk), 'scream': (25, 70, 34)}[kind]
    w, y, h = k
    if kind == 'grin':
        pts = [(-w, y - 9), (-w * .5, y + 2), (0, y + 5), (w * .5, y + 2), (w, y - 9), (w * .6, y + h * .75), (0, y + h), (-w * .6, y + h * .75)]
    else:
        pts = [(-w, y + h * .45), (-w * .6, y), (w * .6, y), (w, y + h * .45), (w * .6, y + h), (-w * .6, y + h)]
    c.save(); smooth(c, pts); c.clip(); c.set_source_rgba(*rgba(MOUTH)); c.paint()
    r = random.Random(4)                                                       # his uneven teeth
    step, x, i = 14, -w, 0
    while x < w:
        tw = step + r.uniform(-3, 3)
        th = (h * .55 if kind == 'grin' else h * .28) + r.uniform(-4, 4)
        top = y - 10 + (6 if kind == 'grin' else 8)
        smooth(c, [(x + 1, top), (x + tw - 1, top), (x + tw - 2.5, top + th + 5), (x + 2.5, top + th + 3 + r.uniform(-2, 3))])
        c.set_source_rgba(*rgba(TEETH)); c.fill_preserve(); stroke(c, INK, 2.5)
        x += tw; i += 1
    c.restore(); smooth(c, pts); stroke(c, w=5)
    if kind == 'grin':
        for s in (-1, 1):
            smooth(c, [(s * 52, 50), (s * 63, 60), (s * 59, 74)], False); stroke(c, '#331a14', 4)


def _hair(c, seed):
    r = random.Random(seed)
    pts, n = [], 17
    for i in range(n):                                                          # wild outside edge
        a = math.pi * (1.02 + .96 * i / (n - 1)) if n > 1 else 0
        for off, rad in ((0, 1.0), (.5, 1.17 + .13 * math.sin(math.pi * i / (n - 1)) + r.uniform(-.05, .09))):
            if i == n - 1 and off: continue
            b = a + off * math.pi * .96 / (n - 1) + (r.uniform(-.03, .09) if off else 0)
            pts.append((math.cos(b) * 109 * rad, -28 + math.sin(b) * 106 * rad))
    front = [(100, -22), (88, -52), (74, -46), (62, -76), (44, -60), (26, -84), (8, -62), (-12, -84), (-30, -60),
             (-50, -78), (-66, -50), (-82, -58), (-94, -22)]
    pts += front
    def path():
        c.move_to(*pts[0])
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            dx, dy = b[0] - a[0], b[1] - a[1]                                 # each side of a clump bulges outward
            c.curve_to(a[0] + dx * .25 + dy * .22, a[1] + dy * .25 - dx * .22, a[0] + dx * .75 + dy * .2, a[1] + dy * .75 - dx * .2, *b)
        c.close_path()
    path(); c.set_source_rgba(*rgba(HAIR)); c.fill_preserve(); stroke(c, w=6)
    c.save(); path(); c.clip()
    for _ in range(46):                                                         # curls that catch the lamp
        a, q = r.uniform(3.25, 6.1), r.uniform(.72, 1.22)
        x, y = math.cos(a) * 106 * q, -28 + math.sin(a) * 100 * q
        lit = max(.12, .75 - (x + 110) / 210)
        c.new_sub_path(); c.arc(x, y, r.uniform(7, 12), a - 1.6, a + 1.3); stroke(c, HAIR_LIT, 3.2, lit)
    c.restore()


def boy(c, mood='calm', full=True, **k):
    if full:
        body(c)
    else:
        part(c, [(-44, 120), (-112, 150), (-142, 230), (-150, 420), (150, 420), (142, 230), (112, 150), (44, 120)],
             HOODIE, HOODIE_DARK, HOODIE_LIT, 20)
        for s in (-1, 1):
            smooth(c, [(s * 84, 236), (s * 90, 290), (s * 88, 420)], False); stroke(c, w=4)
        globe(c, 0, 246, 38)
    neck_and_hood(c)
    head(c, mood, **k)


def boy_at_wheel(c, mood='creepy', tilt=0.0, **k):
    """The boy behind his desk, without arms. tilt = leaning his head, in radians."""
    part(c, [(-44, 120), (-106, 150), (-118, 230), (-114, 430), (-112, 640), (112, 640), (114, 430), (118, 230), (106, 150), (44, 120)],
         HOODIE, HOODIE_DARK, HOODIE_LIT, 22)
    globe(c, 0, 236, 40)
    neck_and_hood(c)
    c.save(); c.translate(0, 100); c.rotate(tilt); c.translate(0, -100); head(c, mood, **k); c.restore()


def sleeve(c, side, hand):
    """One arm from his shoulder to wherever the hand is. side: -1 left of the picture, 1 right."""
    x0, y0 = side * 92, 172; x2, y2 = hand
    reach = math.hypot(x2 - x0, y2 - y0); bend = max(8, 80 - reach * .18)
    x1, y1 = (x0 + x2) / 2 + side * bend, (y0 + y2) / 2
    left, right = [], []
    for i in range(7):
        t = i / 6
        x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2; y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2
        dx = (1 - t) * (x1 - x0) + t * (x2 - x1); dy = (1 - t) * (y1 - y0) + t * (y2 - y1); d = math.hypot(dx, dy) or 1
        w = 37 - 7 * t
        left.append((x - dy / d * w, y + dx / d * w)); right.append((x + dy / d * w, y - dx / d * w))
    part(c, left + right[::-1], HOODIE, HOODIE_DARK, HOODIE_LIT, 12)


def hand(c, x, y, side, s=1.0, rot=.55, grip=1.0):
    """A small hand. grip 1 = fingers curled round the rim, 0 = lying flat."""
    c.save(); c.translate(x, y); c.scale(-side * s, s); c.rotate(rot)
    part(c, [(-40, -30), (4, -40), (34, -22), (38, 12), (8, 28), (-34, 18)], SKIN, SKIN_DARK, SKIN_LIT, 8, 5)
    far = 62 + 12 * (1 - grip)
    for i in range(4):
        fy = -30 + i * 16
        part(c, [(14, fy - 8), (44, fy - 6), (far, fy + 3), (far - 6, fy + 12), (30, fy + 10), (12, fy + 8)],
             SKIN, SKIN_DARK, SKIN_LIT, 4, 4.5)
    c.restore()


def backdrop(c, x, y, w, h):
    c.save(); c.rectangle(x, y, w, h); c.clip()
    c.set_source_rgba(*rgba('#15100f')); c.paint()
    g = cairo.RadialGradient(x + w * .25, y + h * .28, 10, x + w * .35, y + h * .4, max(w, h) * .72)
    g.add_color_stop_rgba(0, *rgba('#a8642c')); g.add_color_stop_rgba(.45, *rgba('#55301c')); g.add_color_stop_rgba(1, *rgba('#15100f'))
    c.set_source(g); c.paint(); c.restore()


def vignette(c, x, y, w, h):
    """Darkness creeping in from the side away from the lamp."""
    g = cairo.RadialGradient(x + w * .36, y + h * .36, w * .3, x + w * .42, y + h * .42, max(w, h) * .74)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .02, .01, .02, .86)
    c.rectangle(x, y, w, h); c.set_source(g); c.fill()


def sheet(out):
    W, H = 1800, 1500
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*rgba('#0b0808')); c.paint()
    backdrop(c, 20, 20, 660, H - 40)
    c.save(); c.translate(350, 400); c.scale(1.72, 1.72)
    ellipse(c, 12, 578, 130, 16); fill(c, '#000000', .55); boy(c, 'calm', look=(0, 0)); c.restore()
    vignette(c, 20, 20, 660, H - 40)
    for i, (m, look) in enumerate((('calm', (0, 0)), ('curious', (.8, -.5)), ('creepy', (0, 0)), ('scared', (0, 0)))):
        x, y = 700 + (i % 2) * 545, 20 + (i // 2) * 735
        backdrop(c, x, y, 535, 725)
        c.save(); c.rectangle(x, y, 535, 725); c.clip(); c.translate(x + 267, y + 300); c.scale(1.42, 1.42)
        boy(c, m, full=False, look=look); c.restore()
        vignette(c, x, y, 535, 725)
        c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(38)
        c.move_to(x + 24, y + 54); c.set_source_rgba(*rgba(WHITE)); c.show_text(m.upper())
    s.write_to_png(out)


if __name__ == '__main__':
    sheet(os.path.join(HERE, 'character_sheet.png'))
