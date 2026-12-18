"""Contact sheet of selected designs. usage: sheet.py OUT.png [slug|module ...] [--pose walk:.25] [--back]"""
import importlib
import sys
import zlib

import numpy as np

sys.path.append(__file__.replace('art/sheet.py', 'tools').replace('sheet.py', '../tools'))
import build_pack
import render
import fauna_coats
from kit import DESIGNS, Rig, finish

ROSTER = {mob.slug: mob for mob in build_pack.roster()}


def build(slug):
    fn, motion = DESIGNS[slug]
    base = ROSTER[slug.partition('__')[0]]
    m = Rig('sea_' + slug, np.random.default_rng(zlib.crc32(slug.encode())))
    fn(m)
    finish(m, **{'spawn': base.spawn, 'moves': base.moves, 'build': base.build, **motion})
    return m


def model(name):
    from morphs import recolour
    slug, _, colour = name.partition('__')
    if name in DESIGNS:
        return build(name).bbmodel()
    rig = build(slug)
    data = rig.bbmodel()
    return recolour(rig, data, colour) if colour else data


if __name__ == '__main__':
    args = sys.argv[2:]
    pose, views, names = [('idle', 0)], ((28, 12),), []
    cell, columns = (230, 290), 6
    while args:
        a = args.pop(0)
        if a == '--pose':
            pose = [(p.split(':')[0], float(p.split(':')[1])) for p in args.pop(0).split(',')]
        elif a == '--back':
            views = ((28, 12), (205, 16))
        elif a == '--behind':
            views = ((208, 16),)
        elif a == '--turn':
            views = ((0, 4), (28, 12), (90, 6), (205, 16)); columns = 4
        elif a == '--above':
            views = ((32, 30), (90, 4), (205, 50)); columns = 3
        elif a == '--cell':
            cell = tuple(map(int, args.pop(0).split('x')))
        elif a == '--cols':
            columns = int(args.pop(0))
        elif a.startswith(('mobs_', 'fauna')):
            importlib.import_module(a); names += [d for d, v in DESIGNS.items() if v[0].__module__ == a]
        else:
            if a not in DESIGNS:
                import glob
                for f in sorted(glob.glob(__file__.replace('sheet.py', 'mobs_*.py'))):
                    importlib.import_module(f.split('/')[-1][:-3])
            names.append(a)
    print(render.contact([(n, model(n)) for n in names], sys.argv[1], columns, cell, views, pose), len(names))
