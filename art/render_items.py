"""Render item sprites: python render_items.py OUT_DIR [size] [samples] [id ...]"""
import sys

from items import ITEMS
from lib import *


def lights(c, s):
    k = s * s / 4
    light('AREA', c + Vector((-1.1, -1.5, 2.2)) * s, 260 * k, '#fff0d8', s * 0.9, c)
    light('AREA', c + Vector((1.9, -0.8, 0.6)) * s, 70 * k, '#cfe0ff', s * 1.2, c)
    light('AREA', c + Vector((1.0, 1.8, 1.6)) * s, 200 * k, '#bcd8ff', s * 0.8, c)


def main():
    out = sys.argv[1]
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 256
    spp = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    for name in sys.argv[4:] or ITEMS:
        reset(7)
        ITEMS[name]()
        c, s = fit_camera(*{'schnee': (0, 80, 1.0), 'krone': (0, 24)}.get(name, ()))  # schnee: board tile, seen from above
        world('#eef4ff', '#b9a8a0', 0.75)
        lights(c, s)
        setup(size, size, spp)
        render(f'{out}/{name}.png')


main()
