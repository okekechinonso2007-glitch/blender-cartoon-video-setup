"""TEMPLATE. Copy this folder, rename it, then replace everything below with the new true story.

These five scenes are only here to show how scenes are written. They are not a real story: never publish them.
"""
import math, random
import numpy as np
from character import INK, ellipse, fill, part, rgba, smooth, stroke
from folk import figure, fur, person, rough, spec
from scene import drawn, over, pool
from rich import drifts, fir, grass, night, strands
from sets import COLD, H, K, RED, W, WARM, shine, candle, candles, cue, ease, fire, fl, last_eyes, lit, over_snow, paint, pine, planks, shake, shut

SPOT = {'country': 'USA', 'state': 'New Hampshire', 'town': 'Manchester', 'year': '1899'}

# ---- the cast: invent new people for every story, and always draw them from here so they never change ----
WIDOW = spec(style='long', wear='robe', top='#3a3f4a', top_dark='#20232b', trim='#7b7466', length=1.08)
KEEPER = spec(style='crop', wear='coat', hat='brim', old=1, beard='#8b8376', top='#4a3b31', top_dark='#291f1a', trim='#8a6f45', scar=False)
BOY = spec(style='crop', wear='shirt', hat='cap', width=.95, length=.9, top='#5a5f55', top_dark='#31352f', trim='#6a4a30')


def face():
    """A close face. look follows time, shut() blinks, fl() makes the lamp flicker."""
    def me(c): c.translate(540, 820 + 4 * math.sin(K.t * 2)); c.scale(3.1, 3.1); person(c, WIDOW, 'scared', look=(ease((K.t - .6) / .2), 0), blink=shut(.5, 1.8))
    return lit(paint(planks, me, rim='#ffb56b'), [(160, 1000, 1200, WARM, 1.4 * fl())], (.10, .09, .11))


def street():
    """A wide shot with whole people: a moon, a street, a small lamp."""
    sky = night((770, 330, 110), 120, '#16233f', '#6f8fba', 5, .8) * 1.4          # a finished sky goes first in paint
    def houses(c):
        r = random.Random(3)
        for i in range(6):
            x, h = i * 200 - 60, r.uniform(420, 760); c.rectangle(x, 1180 - h, 205, h + 40); c.set_source_rgba(*rgba(('#3b3433', '#343640', '#40382f')[i % 3])); c.fill_preserve(); stroke(c, w=8)
            part(c, [(x - 20, 1180 - h), (x + 102, 1060 - h), (x + 225, 1180 - h)], '#2a2628', '#161416', '#5a5050', 9, 7)
            for j in range(2): c.rectangle(x + 40 + j * 80, 1250 - h, 46, 74); c.set_source_rgba(*rgba('#f0bb58' if (i, j) == (1, 0) else '#15151b')); c.fill_preserve(); stroke(c, w=6)
    def ground(c): c.rectangle(-100, 1210, 1300, 900); c.set_source_rgba(*rgba('#4b4a4c')); c.fill_preserve(); stroke(c, w=8)
    def two(c):
        c.save(); c.translate(420 + 40 * K.t, 820); c.scale(.62, .62); figure(c, KEEPER, 'grim', step=K.t * 6); c.restore()
        c.save(); c.translate(690 + 40 * K.t, 965); c.scale(.46, .46); figure(c, BOY, 'scared', step=K.t * 7, look=(-.7, -.3)); c.restore()
    return lit(paint(sky, houses, ground, two, rim='#b9d2f5'), [(540, 900, 800, WARM, 1.1 * fl()), (770, 380, 900, COLD, .8)], (.16, .18, .25))


def knock():
    """Something happens exactly on a spoken word: cue('opens')."""
    k = ease((K.t - cue('opens', 1.2)) / .35)
    def black(c): c.rectangle(260, 430, 560, 900); fill(c, '#050507')
    def door_(c): c.rectangle(260, 430, 560 * (1 - .8 * k), 900); c.set_source_rgba(*rgba('#5b3f2c')); c.fill_preserve(); stroke(c, w=12); ellipse(c, 260 + 490 * (1 - .8 * k), 900, 17, 17); c.set_source_rgba(*rgba('#a8874a')); c.fill_preserve(); stroke(c, w=6)
    return lit(paint(planks, black, door_, rim='#ffb56b'), [(200, 700, 1000, WARM, 1.2 * fl() * (1 - .6 * k))], (.09, .09, .13))


STORY = [
    (face, 'This is a *face.*', 2.0, 'dread=.5 cam=creep:540,960,1.25'),
    (street, 'This is a / *street* at night.', 2.6, 'wind cam=reveal:490,900,2'),
    (knock, 'Then the door / *opens.*', 2.6, 'hush@opens crash@opens heart hold=.8 cam=snap:540,880,1.3'),
    (lambda: candles(4), '*Four* candles / go out.', 2.8, 'dread=.6'),
    (last_eyes, 'Search for / *your topic, 1899.*', 3.4, 'breath@.4 hold=.8 cam=still'),
]
