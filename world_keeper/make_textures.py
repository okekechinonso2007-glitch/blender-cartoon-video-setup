"""Draws the map and flags that hang on the basement walls. Saves them in textures/."""
import os
import cairocffi as cairo
from character import HERE
from props import WEDGES, flag, world_map

out = os.path.join(HERE, 'textures'); os.makedirs(out, exist_ok=True)


def save(name, w, h, draw):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); draw(c)
    s.write_to_png(os.path.join(out, name + '.png'))


save('map', 1600, 900, lambda c: world_map(c, 1600, 900, os.path.join(HERE, 'countries.json')))
for n in WEDGES:
    save(n.replace(' ', '_'), 480, 300, lambda c: flag(c, n, 0, 0, 480, 300, 0))
