"""Flags, the old world map and the spinning wheel, drawn in the same ink style as the boy.

wheel(c, x, y, r, turn, countries, glow): turn = how far it has spun (in radians).
Wedge 0 is under the pointer when turn is 0.
"""
import json, math, os
import cairocffi as cairo
from character import HERE, INK, rgba, fill, stroke, ellipse, smooth

RED, BLUE, GREEN, GOLD, CREAM, BLACK = '#96302a', '#2c4268', '#3c6a45', '#c0923a', '#dcd0ae', '#1b181a'


def star(c, x, y, r, col, turn=0):
    for i in range(10):
        q = r if i % 2 == 0 else r * .4
        a = -math.pi / 2 + turn + i * math.pi / 5
        (c.line_to if i else c.move_to)(x + q * math.cos(a), y + q * math.sin(a))
    c.close_path(); fill(c, col)


def flag(c, name, x, y, w, h, line=4):
    """Simple, muted versions of real flags."""
    def box(a, b, cw, ch, col): c.rectangle(x + a * w, y + b * h, cw * w, ch * h); fill(c, col)
    def tall(*cols): [box(i / len(cols), 0, 1 / len(cols) + .004, 1, k) for i, k in enumerate(cols)]
    def wide(*cols): [box(0, i / len(cols), 1, 1 / len(cols) + .004, k) for i, k in enumerate(cols)]
    c.save(); c.rectangle(x, y, w, h); c.clip()
    if name == 'NIGERIA': tall(GREEN, CREAM, GREEN)
    elif name == 'FRANCE': tall(BLUE, CREAM, RED)
    elif name == 'ITALY': tall(GREEN, CREAM, RED)
    elif name == 'PERU': tall(RED, CREAM, RED)
    elif name == 'GERMANY': wide(BLACK, RED, GOLD)
    elif name == 'JAPAN': wide(CREAM); ellipse(c, x + w / 2, y + h / 2, h * .3, h * .3); fill(c, RED)
    elif name == 'VIETNAM': wide(RED); star(c, x + w / 2, y + h / 2, h * .34, GOLD)
    elif name == 'GHANA': wide(RED, GOLD, GREEN); star(c, x + w / 2, y + h / 2, h * .17, BLACK)
    elif name == 'ENGLAND': wide(CREAM); box(.42, 0, .16, 1, RED); box(0, .37, 1, .26, RED)
    elif name == 'CHINA':
        wide(RED); star(c, x + w * .18, y + h * .28, h * .2, GOLD)
        for a, b in ((.36, .12), (.43, .24), (.43, .4), (.36, .52)): star(c, x + w * a, y + h * b, h * .07, GOLD, .4)
    elif name == 'USA':
        for i in range(13): box(0, i / 13, 1, 1 / 13 + .004, RED if i % 2 == 0 else CREAM)
        box(0, 0, .42, 7 / 13, BLUE)
        for j in range(4):
            for i in range(5): star(c, x + w * (.05 + .08 * i), y + h * (.08 + .125 * j), h * .035, CREAM)
    elif name == 'SOUTH AFRICA':
        box(0, 0, 1, .5, RED); box(0, .5, 1, .5, BLUE)
        def y_shape(t, col):
            c.move_to(x - w * .1, y - h * .07); c.line_to(x + w * .42, y + h / 2); c.line_to(x + w * 1.1, y + h / 2)
            c.move_to(x + w * .42, y + h / 2); c.line_to(x - w * .1, y + h * 1.07); stroke(c, col, t * h)
        y_shape(.34, CREAM); y_shape(.2, GREEN)
        for s, k in ((.30, GOLD), (.22, BLACK)):
            c.move_to(x - 2, y + h * (.5 - s)); c.line_to(x + w * s * 1.0, y + h / 2); c.line_to(x - 2, y + h * (.5 + s)); c.close_path(); fill(c, k)
    else:                                                                       # every other country: a real flag, aged a little
        from world import find
        im = cairo.ImageSurface.create_from_png(f'{HERE}/flags/{find(name)}.png')
        c.save(); c.translate(x, y); c.scale(w / im.get_width(), h / im.get_height()); c.set_source_surface(im); c.paint(); c.restore()
        c.rectangle(x, y, w, h); fill(c, '#6b4a26', .30)
    c.restore()
    if line: c.rectangle(x, y, w, h); stroke(c, w=line)


WEDGES = ['FRANCE', 'NIGERIA', 'JAPAN', 'USA', 'GERMANY', 'PERU', 'CHINA', 'ITALY', 'GHANA', 'ENGLAND', 'VIETNAM', 'SOUTH AFRICA']


def wheel_base(c, r):
    """The stand, which does not turn. It reaches down to the floor."""
    for s in (-1, 1):
        pts = [(s * r * .10, 0), (s * r * .30, 0), (s * r * .80, r * 1.22), (s * r * 1.55, r * 3.2), (s * r * 1.2, r * 3.2), (s * r * .52, r * 1.22)]
        smooth(c, pts); fill(c, '#3a2318'); smooth(c, pts); stroke(c, w=7)


def wheel_disc(c, r, countries=WEDGES, glow=None):
    """The part that turns."""
    n = len(countries); step = 2 * math.pi / n
    ellipse(c, 0, 0, r * 1.09, r * 1.09); fill(c, '#70452a')
    ellipse(c, 0, 0, r * 1.09, r * 1.09); stroke(c, w=8)
    for i, name in enumerate(countries):
        c.save(); c.rotate(i * step)
        c.move_to(0, 0); c.arc(0, 0, r, -math.pi / 2 - step / 2, -math.pi / 2 + step / 2); c.close_path()
        col = '#a98d5e' if i % 2 else '#7d6140'
        if glow == i: col = '#f0cf7e'
        c.set_source_rgba(*rgba(col)); c.fill_preserve(); stroke(c, w=5)
        fw = r * .30
        flag(c, name, -fw / 2, -r * .94, fw, fw * .62, 4)
        c.select_font_face('Permanent Marker', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        size = r * .105; c.set_font_size(size); tw = c.text_extents(name)[2]
        if tw > r * .385: size *= r * .385 / tw; c.set_font_size(size)
        c.rotate(math.pi / 2); c.move_to(-r * .70, size * .36)
        c.set_source_rgba(*rgba('#1a0f0a')); c.show_text(name); c.restore()
    for i in range(n):                                                         # brass pegs that hit the pointer
        a = -math.pi / 2 + (i + .5) * step
        ellipse(c, math.cos(a) * r * 1.045, math.sin(a) * r * 1.045, r * .03, r * .03)
        c.set_source_rgba(*rgba('#c99a4b')); c.fill_preserve(); stroke(c, w=4)
    _hub(c, r * .245, 0)


def wheel_light(c, r):
    """Lamp light and shadow lying on the wheel. It stays still while the wheel turns."""
    g = cairo.RadialGradient(-r * .55, -r * .7, r * .2, -r * .1, -r * .1, r * 1.35)
    g.add_color_stop_rgba(0, 1, .7, .3, .16); g.add_color_stop_rgba(.5, 0, 0, 0, .12); g.add_color_stop_rgba(1, .02, .01, .02, .74)
    ellipse(c, 0, 0, r * 1.09, r * 1.09); c.set_source(g); c.fill()


def wheel(c, x, y, r, turn=0.0, countries=WEDGES, glow=None):
    c.save(); c.translate(x, y); wheel_base(c, r)
    c.save(); c.rotate(turn); wheel_disc(c, r, countries, glow); c.restore()
    wheel_light(c, r); c.restore()


def _hub(c, r, turn):
    """Little globe in the middle."""
    lands = json.load(open(os.path.join(HERE, 'globe_logo.json')))
    ellipse(c, 0, 0, r * 1.14, r * 1.14); c.set_source_rgba(*rgba('#a8793a')); c.fill_preserve(); stroke(c, w=6)
    c.save(); ellipse(c, 0, 0, r, r); c.clip_preserve(); fill(c, '#22343f')
    c.rotate(turn)
    for ring in lands:
        for i, (px, py) in enumerate(ring): (c.line_to if i else c.move_to)(px * r, py * r)
        c.close_path(); fill(c, '#a08c58')
    c.restore()
    c.save(); ellipse(c, 0, 0, r, r); c.clip(); c.rectangle(-r, -r, 2 * r, 2 * r); c.new_sub_path()
    c.arc(-r * .3, -r * .25, r * 1.05, 0, 2 * math.pi); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); fill(c, '#0b0808', .55); c.restore()
    ellipse(c, 0, 0, r, r); stroke(c, w=5)


def pointer(c, x, y, s=1.0, kick=0.0):
    """A bone finger that the pegs flick. kick = how far it is pushed aside."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(kick)
    pts = [(-22, -58), (0, -70), (22, -58), (15, -38), (17, -12), (10, 14), (0, 44), (-10, 14), (-17, -12), (-15, -38)]
    smooth(c, pts); c.set_source_rgba(*rgba('#d9cba0')); c.fill_preserve(); stroke(c, w=6)
    smooth(c, [(-13, -14), (0, -9), (13, -14)], False); stroke(c, w=3.5)
    ellipse(c, 0, -52, 8, 8); c.set_source_rgba(*rgba('#c99a4b')); c.fill_preserve(); stroke(c, w=4)
    c.restore()


def world_map(c, w, h, countries_json):
    """Old stained map for the wall, with pins and red string."""
    c.rectangle(0, 0, w, h); fill(c, '#b59a68')
    at = lambda lo, la: (w * (.03 + .94 * (lo + 180) / 360), h * (.05 + .9 * (84 - la) / 142))
    for rings in json.load(open(countries_json)).values():
        for ring in rings:
            for i, (lo, la) in enumerate(ring): (c.line_to if i else c.move_to)(*at(lo, max(-58, la)))
            c.close_path(); c.set_source_rgba(*rgba('#6d5836')); c.fill_preserve(); stroke(c, '#2a1c10', w * .0016)
    import random
    r = random.Random(3)
    for _ in range(9):
        ellipse(c, r.uniform(0, w), r.uniform(0, h), r.uniform(.03, .1) * w, r.uniform(.02, .07) * w); fill(c, '#3c2812', .16)
    pins = [(8, 9), (7, 48), (116, 32), (-100, 40), (-75, -10), (25, -29), (138, 37)]
    for a, b in zip(pins, pins[1:] + pins[:1]):
        c.move_to(*at(*a)); c.line_to(*at(*b)); stroke(c, '#8f1f1a', w * .005)
    for p in pins:
        ellipse(c, *at(*p), w * .011, w * .011); c.set_source_rgba(*rgba('#c43a2c')); c.fill_preserve(); stroke(c, w=w * .003)
