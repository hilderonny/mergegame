"""Render every area as a base picture plus one patch per finished task.

python build_scenes.py low  WORK [AREA]   quick previews of all states, used to find the changed regions
python build_scenes.py high WORK [AREA]   final base pictures and cropped states
Pictures land in WORK; pack.py turns them into the game's webp files."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 2048  # 3:4, a tablet held upright; phones show a part of it
LW, LH = 360, 480  # previews


def one(args):
    """Worker: one Blender process per picture keeps memory small."""
    from lib import bpy, project, render, reset, setup
    from scenes import AREAS
    out, area, n, w, spp = args[0], int(args[1]), int(args[2]), int(args[3]), int(args[4])
    reset(3)
    setup(w, w * H // W, spp, transparent=False)
    pins = AREAS[area](lambda k: k <= n)
    bpy.context.view_layer.update()
    if len(args) > 5:
        x0, y0, x1, y1 = map(float, args[5:9])
        r = bpy.context.scene.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
    json.dump({k: project(p) for k, p in pins.items()}, open(out[:-4] + '.json', 'w'))
    render(out)


def run(*args):
    return subprocess.Popen([sys.executable, __file__, 'one', *map(str, args)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main():
    mode, work = sys.argv[1], sys.argv[2]
    areas = [int(a) for a in sys.argv[3:]] or [1, 2, 3]
    os.makedirs(work, exist_ok=True)
    if mode == 'low':
        jobs = [(f'{work}/low{a}-{n}.png', a, n, LW, 24) for a in areas for n in range(9)]
        while jobs:
            batch, jobs = jobs[:4], jobs[4:]
            for p in [run(*j) for j in batch]:
                err = p.communicate()[1].decode()
                if 'Traceback' in err:
                    sys.exit(err)
        return
    from PIL import Image, ImageChops, ImageFilter
    for a in areas:
        for n in range(9):
            out = f'{work}/high{a}-{n}.png'
            if os.path.exists(out):
                continue
            box = [0, 0, 1, 1]
            if n:
                p, q = (Image.open(f'{work}/low{a}-{k}.png').convert('RGB').filter(ImageFilter.GaussianBlur(1.5)) for k in (n - 1, n))
                d = ImageChops.difference(p, q).convert('L').point(lambda v: 255 if v > 9 else 0).filter(ImageFilter.MinFilter(3))
                b = d.getbbox() or (0, 0, LW, LH)
                m = 8
                box = [max(0, b[0] - m) / LW, max(0, b[1] - m) / LH, min(LW, b[2] + m) / LW, min(LH, b[3] + m) / LH]
                box = [round(v * s) / s for v, s in zip(box, (W, H, W, H))]
            json.dump(box, open(f'{work}/box{a}-{n}.json', 'w'))
            p = run(out + '.tmp.png', a, n, W, 36, *box)
            err = p.communicate()[1].decode()
            if 'Traceback' in err:
                sys.exit(err)
            os.rename(out + '.tmp.png', out)
            print(out, box, flush=True)


if __name__ == '__main__':
    one(sys.argv[2:]) if sys.argv[1] == 'one' else main()
