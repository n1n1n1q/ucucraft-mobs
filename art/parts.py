"""Accessories. Each is real geometry with its own painted texture, scaled to the mob wearing it."""
import math

import numpy as np

from core import Box
from paint import Mat, box, cover, drape, fringe, gradient, mix, noise, ramp, rgb, shift, speckle, sprite, stamp, step
from rigs import flat


def head_at(m):
    """Centre of the underside of the head."""
    return {'creeper': (0, 18, 0), 'spider': (0, 5, -7), 'cow': (0, 16, -11), 'crab': (0, 5, -7), 'enderman': (0, 38, 0), 'salamander': (0, 3, -10)}.get(m.kind, (0, 24, 0))


def block(m, bone, center, size, mat, **kw):
    """A painted cube addressed by the middle of its base."""
    x, y, z = center
    w, h, d = size
    art = kw.pop('art', None)
    b = art if art is not None else box(m.rng, mat, w, h, d, edge=kw.pop('edge', .06))
    kw.pop('edge', None)
    return m.cube(bone, (x - w / 2, y, z - d / 2), size, b, **kw)


# ---------------------------------------------------------------- clothing layers
def shell(m, bone, at, size, mat, base, jag=1.5, inflate=.5, drip=.2, top=True, holes=0., up=False, cut=None, name='layer'):
    b = drape(m.rng, mat, *size, base, jag, drip, top, holes, up)
    if cut:
        cut(b)
    c = m.cube(bone, at, size, b, inflate=inflate, name=name)
    c.layer = size == (8, 8, 8)
    return c


def hood(m, mat, length=7, jag=1.3, inflate=.55, peak=False, opening=(1, 7, 2)):
    """Cowl with a framed face opening."""
    x, y, z = head_at(m)

    def cut(b):
        a, e, t = opening
        b.front[t:, a:e] = 0
        b.front[t - 1, a:e] = step(b.front[t - 1, a:e], mat.ramp, -2)
        for c in (a - 1, e):
            b.front[t:, c] = step(b.front[t:, c], mat.ramp, -1)
    shell(m, m.head, (x - 4, y, z - 4), (8, 8, 8), mat, length, jag, inflate, cut=cut, name='hood')
    if peak:
        block(m, m.head, (x, y + 8, z + 2.2), (4, 2, 4), mat, rot=(-22.5, 0, 0), name='hood_peak')
        block(m, m.head, (x, y + 7.6, z + 5), (3, 2, 3), mat, rot=(-45, 0, 0), name='hood_peak')


def mantle(m, mat, length=4, jag=1.6, inflate=.6, drip=.3):
    """Shawl across chest and shoulders."""
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), mat, length, jag, inflate, drip, name='mantle')
    for side, x in (('r', 4), ('l', -8)):
        w = 2 if m.kind == 'skeleton' else 4
        at = ((4 if side == 'r' else -6), 12, -1) if w == 2 else (x, 12, -2)
        shell(m, 'arm_' + side, at, (w, 12, w), mat, max(1, length - 1), jag, inflate, drip, name='mantle')


def coat(m, mat, length=9, jag=1.6, skirt=0, inflate=.35, opening=True, trim=None):
    def cut(b):
        if opening:
            b.front[3:, 3:5] = 0
            for c in (2, 5):
                b.front[2:, c] = step(b.front[2:, c], mat.ramp, -1)
        if trim is not None:
            b.side[0][b.side[0, :, 3] > 0, :3] = rgb(trim)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), mat, length, jag, inflate, cut=cut, name='coat')
    if skirt:
        tail(m, mat, skirt)


def tail(m, mat, length=7, width=8, bone='coat_tail', y=13, z=2.4, amp=(5, 0, 0), jag=1.5):
    """Loose cloth panel behind the legs."""
    m.loose(bone, (0, y, z), 'body', amp, walk=2.2, rot=(-4, 0, 0))
    art = mat.paint(m.rng, length, width)
    hem = fringe(m.rng, width, length - 1, jag)
    art[np.arange(length)[:, None] >= hem] = 0
    m.plane(bone, (-width / 2, y - length, z), (width, length), art, name='cloth')


def cape(m, mat, length=14, width=8, trim=None, jag=1.2, emblem=None, colors=None):
    m.loose('cape', (0, 23.4, 2.7), 'body', (5, 0, 1.2), walk=2.4, rot=(-7, 0, 0))
    b = Box(width, length, 1)
    b.side[:] = mat.paint(m.rng, length, b.side.shape[1])
    hem = fringe(m.rng, b.side.shape[1], length - 1, jag)
    b.side[np.arange(length)[:, None] >= hem] = 0
    b.top[:] = mat.paint(m.rng, 1, width, True, .1)
    if trim is not None:
        b.side[1, :, :3] = rgb(trim)
    if emblem:
        stamp(b.back, emblem, colors, (width - len(emblem.strip().split()[0])) // 2, 4)
    m.cube('cape', (-width / 2, 23.4 - length, 2.7), (width, length, 1), b, name='cape')


def straps(m, mat, buckle='#c8a24a', cross=False):
    b = Box(8, 12, 4)
    for y in range(12):
        x = round(y * 7 / 11)
        for c in (x, x + 1):
            for view, f in ((b.front, 1), (b.back, -1)):
                if 0 <= c < 8:
                    xx = c if f > 0 else 7 - c
                    view[y, xx] = [*mat.ramp[(2 if c == x else 3)], 255]
                    if cross:
                        view[y, 7 - xx] = [*mat.ramp[2], 255]
    b.top[:, 0:2] = [*mat.ramp[3], 255]
    b.front[5, 3:5] = [*rgb(buckle), 255]
    m.cube('body', (-4, 12, -2), (8, 12, 4), b, inflate=.28, name='strap')


def belt(m, mat, buckle='#d0a84e', y=13, pouch=None):
    b = Box(8, 2, 4)
    b.side[:] = mat.paint(m.rng, 2, 24)
    b.front[:, 3:5] = [*rgb(buckle), 255]
    m.cube('body', (-4, y, -2), (8, 2, 4), b, inflate=.4, name='belt')
    if pouch is not None:
        block(m, 'body', (3, y - 2.2, -3.1), (3, 3, 2), pouch, name='pouch')


def bandages(m, mat, arms=True, head=True, legs=True, body=True, holes=.40, inflate=.22):
    def wrap(bone, at, size, hole=holes):
        b = box(m.rng, mat, *size, edge=0)
        h, w = b.side.shape[:2]
        b.side[noise(m.rng, h, w, 2.2, 3.5) < hole] = 0
        m.cube(bone, at, size, b, inflate=inflate, name='wrap')
        return b
    s = m.kind == 'skeleton'
    if head:
        x, y, z = head_at(m)
        b = wrap(m.head, (x - 4, y, z - 4), (8, 8, 8))
        b.front[3:6, 1:3] = b.front[3:6, 5:7] = 0
    if body:
        wrap('body', (-4, 12, -2), (8, 12, 4), holes + .08)
    for side in 'rl':
        k = 1 if side == 'r' else -1
        if arms:
            wrap('arm_' + side, (4 if k > 0 else (-6 if s else -8), 12, -1 if s else -2), (2, 12, 2) if s else (4, 12, 4))
        if legs:
            wrap('leg_' + side, ((1 if k > 0 else -3) if s else (0 if k > 0 else -4), 0, -1 if s else -2), (2, 12, 2) if s else (4, 12, 4))


def pauldrons(m, mat, size=(5, 3, 6), y=21.6, spike=None, both=True):
    for side, k in (('r', 1), ('l', -1)):
        if not both and k < 0:
            continue
        x = (5 if m.kind == 'skeleton' else 6.2) * k
        block(m, 'arm_' + side, (x, y, 0), size, mat, name='pauldron', rot=(0, 0, -10 * k if False else 0))
        if spike is not None:
            block(m, 'arm_' + side, (x + k, y + size[1], 0), (1, 2, 1), spike, name='spike')


def chestplate(m, mat, h=8, inflate=.45, emblem=None, colors=None):
    b = box(m.rng, mat, 8, h, 4)
    b.front[-1, (0, 7)] = b.back[-1, (0, 7)] = 0
    if emblem:
        stamp(b.front, emblem, colors, (8 - len(emblem.strip().split()[0])) // 2, 1)
    m.cube('body', (-4, 24 - h, -2), (8, h, 4), b, inflate=inflate, name='plate')


def boots(m, mat, h=4, inflate=.3):
    for side, x in (('r', 0), ('l', -4)):
        if m.kind == 'skeleton':
            m.cube('leg_' + side, (1 if x == 0 else -3, 0, -1), (2, h, 2), box(m.rng, mat, 2, h, 2), inflate=.5, name='boot')
        else:
            m.cube('leg_' + side, (x, 0, -2), (4, h, 4), box(m.rng, mat, 4, h, 4), inflate=inflate, name='boot')


def gloves(m, mat, h=3, inflate=.3, sides='rl'):
    for side in sides:
        if m.kind == 'skeleton':
            m.cube('arm_' + side, (4 if side == 'r' else -6, 12, -1), (2, h, 2), box(m.rng, mat, 2, h, 2), inflate=.4, name='glove')
        else:
            m.cube('arm_' + side, (4 if side == 'r' else -8, 12, -2), (4, h, 4), box(m.rng, mat, 4, h, 4), inflate=inflate, name='glove')


# ---------------------------------------------------------------- headgear
def brim(m, mat, band=None, width=12, crown=(8, 3, 8), y=6.4, droop=True, tilt=0, frayed=True):
    """Field hat. The brim sags at its corners and the weave frays."""
    x, y0, z = head_at(m)
    y = y0 + y
    b = box(m.rng, mat, width, 1, width)
    if frayed:
        for _ in range(5):
            e = int(m.rng.integers(1, width - 2))
            side = int(m.rng.integers(4))
            spot = [(0, e), (width - 1, e), (e, 0), (e, width - 1)][side]
            b.top[spot] = b.bottom[spot] = 0
    for corner in ((0, 0), (0, -1), (-1, 0), (-1, -1)):
        b.top[corner] = b.bottom[corner] = 0
    for view in (b.front, b.back, b.right, b.left):
        view[:, 0] = view[:, -1] = 0
    m.cube(m.head, (x - width / 2, y, z - width / 2), (width, 1, width), b, name='brim', rot=(tilt, 0, 0), origin=(x, y, z))
    w, h, d = crown
    c = box(m.rng, mat, w, h, d)
    if band is not None:
        c.side[-1:, :] = band.paint(m.rng, 1, c.side.shape[1])
    m.cube(m.head, (x - w / 2, y + 1, z - d / 2), crown, c, inflate=.3, name='crown', rot=(tilt, 0, 0), origin=(x, y, z))


def cap(m, mat, under, at=None, size=12, h=3, dome=True, spots='#f3e9d2', bone=None, tilt=(0, 0, 0), density=.10, skirt=True):
    """Mushroom cap: stacked slabs, pale gills and irregular spots."""
    x, y, z = at or tuple(np.add(head_at(m), (0, 7, 0)))
    bone = bone or m.head
    def slab(s, hh, yy, spotty):
        b = box(m.rng, mat, s, hh, s)
        if spots and spotty:
            for view in (b.top, b.side):
                vh, vw = view.shape[:2]
                for _ in range(max(1, round(vh * vw * density / 3))):
                    j, i = int(m.rng.integers(vh)), int(m.rng.integers(vw))
                    big = m.rng.random() < .55
                    view[j, i, :3] = rgb(spots)
                    if big:
                        for dj, di in ((0, 1), (1, 0), (1, 1)):
                            if j + dj < vh and i + di < vw:
                                view[j + dj, i + di, :3] = rgb(spots) * (.9 if dj else 1)
        b.bottom[:] = under.paint(m.rng, b.d, b.w, True, -.05)
        gy, gx = np.mgrid[0:b.d, 0:b.w]
        ring = (np.maximum(abs(gx - b.w / 2 + .5), abs(gy - b.d / 2 + .5)).astype(int) % 2) == 0
        b.bottom[ring] = step(b.bottom[ring], under.ramp, -1)
        m.cube(bone, (x - s / 2, yy, z - s / 2), (s, hh, s), b, name='cap', rot=tilt, origin=(x, y, z))
        return b
    slab(size, h, y, True)
    if dome:
        slab(size - 4, max(1, h - 1), y + h, True)
    if skirt:
        pass


def toadstool(m, bone, at, mat, stem, cap_size=4, stem_h=2, spots='#f3e9d2', rot=(0, 0, 0), cap_h=2):
    x, y, z = at
    block(m, bone, at, (1 if cap_size < 5 else 2, stem_h, 1 if cap_size < 5 else 2), stem, rot=rot, origin=at, name='stem', edge=0)
    b = box(m.rng, mat, cap_size, cap_h, cap_size)
    if spots:
        for view in (b.top, b.side):
            speckle(m.rng, view, [spots], .10)
    m.cube(bone, (x - cap_size / 2, y + stem_h, z - cap_size / 2), (cap_size, cap_h, cap_size), b, rot=rot, origin=at, name='toadstool')


def antlers(m, mat, tip=None, spread=3, reach=6, tines=2, y=6.5, z=0, moss=None):
    """Swept beams with forward tines, mirrored and slightly uneven."""
    x0, y0, z0 = head_at(m)
    for k in (1, -1):
        base = (x0 + spread * k, y0 + y, z0 + z)
        block(m, m.head, (base[0], base[1], base[2]), (2, 2, 2), mat, name='burr')
        n = reach - (1 if k < 0 else 0)
        a = (base[0], base[1] + 1.4, base[2])
        block(m, m.head, a, (1, n, 1), mat, rot=(0, 0, -45 * k), origin=a, name='beam', edge=0)
        e = (a[0] + k * (n - 1) * .707, a[1] + (n - 1) * .707, a[2])
        block(m, m.head, e, (1, n - 1, 1), tip or mat, rot=(0, 0, 0), name='beam', edge=0)
        for i in range(tines):
            f = (i + 1) / (tines + .6)
            t = (a[0] + k * n * .707 * f, a[1] + n * .707 * f, a[2])
            block(m, m.head, (t[0], t[1], t[2] - .2), (1, 3 - i % 2, 1), tip or mat, rot=(-45, 0, 0), origin=t, name='tine', edge=0)
        if moss is not None:
            card(m, m.head, (e[0], e[1] + .4, e[2]), hanging(m.rng, moss, 3, 4), yaw=0, hang=True)


def horns(m, mat, tip=None, kind='ox', y=5, spread=4, z=0, size=1.):
    x0, y0, z0 = head_at(m)
    tip = tip or mat
    for k in (1, -1):
        x, yy, zz = x0 + spread * k, y0 + y, z0 + z
        if kind == 'ox':
            o = (x, yy + 1, zz)
            m.cube(m.head, (x if k > 0 else x - 4, yy, zz - 1), (4, 2, 2), box(m.rng, mat, 4, 2, 2, edge=0), name='horn')
            m.cube(m.head, (x + 2.6 * k - 1, yy + 1.2, zz - 1), (2, 3, 2), box(m.rng, mat, 2, 3, 2, edge=0), name='horn')
            m.cube(m.head, (x + 2.9 * k - .5, yy + 4, zz - .5), (1, 2, 1), box(m.rng, tip, 1, 2, 1, edge=0), name='horn')
        elif kind == 'ram':
            for (dy, dz, h, d, w) in ((0, -1, 3, 4, 2), (-2.6, 1.6, 4, 2, 2), (-3.4, -1.6, 2, 3, 2), (-2.2, -2.8, 2, 2, 1)):
                m.cube(m.head, (x if k > 0 else x - w, yy + dy, zz + dz), (w, h, d), box(m.rng, tip if w == 1 else mat, w, h, d, edge=0), name='horn')
        elif kind == 'spire':
            a = (x - k, yy + 2, zz)
            block(m, m.head, a, (2, 4, 2), mat, rot=(0, 0, -22.5 * k), origin=a, name='horn', edge=0)
            e = (a[0] + k * 1.5, a[1] + 3.4, a[2])
            block(m, m.head, e, (1, 4, 1), tip, rot=(0, 0, 0), name='horn', edge=0)
        elif kind == 'imp':
            a = (x - 1.5 * k, yy + 2.6, zz - 2)
            block(m, m.head, a, (2, 2, 2), mat, name='horn', edge=0)
            block(m, m.head, (a[0], a[1] + 2, a[2] + .4), (1, 2, 1), tip, rot=(-22.5, 0, 0), name='horn', edge=0)
        elif kind == 'back':
            a = (x - 1.5 * k, yy + 2.4, zz + 1)
            block(m, m.head, a, (2, 5, 2), mat, rot=(45, 0, 0), origin=a, name='horn', edge=0)
            e = (a[0], a[1] + 3.2, a[2] + 3.3)
            block(m, m.head, e, (1, 4, 1), tip, rot=(22.5, 0, 0), origin=e, name='horn', edge=0)


def crown(m, mat, gem=None, points=5, y=7, height=3, inflate=.6, broken=0., bone=None, at=None, size=8, glow=0):
    """Circlet with a notched rim, hollow from above."""
    x, y0, z = at or head_at(m)
    h = height + 1
    b = Box(size, h, size)
    b.side[:] = mat.paint(m.rng, h, 4 * size)
    period = max(2, round(4 * size / (points * 2)))
    for c in range(4 * size):
        cut = height if (c // period) % 2 else 0
        if broken and m.rng.random() < broken:
            cut = min(height, cut + 1)
        # Points taper at their edges.
        if cut == 0 and (c % period in (0, period - 1)) and period > 2:
            cut = 1
        b.side[:cut, c] = 0
    if gem:
        for f in range(4):
            c = f * size + size // 2
            b.side[-2:, c - 1:c + 1, :3] = rgb(gem)
            b.side[-2, c - 1, :3] = rgb(shift(gem, .16))
    m.cube(bone or m.head, (x - size / 2, y0 + y, z - size / 2), (size, h, size), b, inflate=inflate, name='crown', glow=glow)
    inner = Box(size, h, size)
    for a, c in ((inner.front, b.back), (inner.back, b.front), (inner.left, b.right), (inner.right, b.left)):
        pass
    # Inner faces, so the far rim is visible over the near one.
    for axis, at_ in (('z', (x - size / 2, y0 + y, z - size / 2 - inflate + .06)), ('z', (x - size / 2, y0 + y, z + size / 2 + inflate - .06)),
                      ('x', (x - size / 2 - inflate + .06, y0 + y, z - size / 2)), ('x', (x + size / 2 + inflate - .06, y0 + y, z - size / 2))):
        view = {0: b.front, 1: b.back[:, ::-1], 2: b.left[:, ::-1], 3: b.right}[[('z', True), ('z', False), ('x', True), ('x', False)].index((axis, at_[2] < z if axis == 'z' else at_[0] < x))]
        m.plane(bone or m.head, at_, (size, h), step(view, mat.ramp, -1), axis=axis, name='crown', glow=glow)


def halo(m, mat, at=(0, 34, 5), radius=7, thick=1, vertical=True, level=12, segments=8, gap=0, spin=1, name='halo', rays=None):
    """Emissive ring on its own slowly turning bone."""
    x, y, z = at
    parent = m.head
    m.bone(name, at, parent)
    if spin:
        m.spin(name, 'z' if vertical else 'y', turns=spin)
    side = 2 * radius * math.tan(math.pi / segments)
    L = max(1, round(side + .6))
    # Two octagon halves share 45 degree steps, which the item format can rotate natively.
    for i in range(segments):
        if i < gap:
            continue
        a = 360 / segments * i
        c = (x - L / 2, y + radius - thick / 2, z - thick / 2) if vertical else (x - L / 2, y - thick / 2, z - radius - thick / 2)
        m.cube(name, c, (L, thick, thick), box(m.rng, mat, L, thick, thick, edge=0), rot=((0, 0, a) if vertical else (0, a, 0)), origin=at, glow=level, name='ring')
        if rays and i % 2 == 0:
            c2 = (x - .5, y + radius + 1, z - .5) if vertical else (x - .5, y - .5, z - radius - rays - .5)
            m.cube(name, c2, (1, rays, 1) if vertical else (1, 1, rays), box(m.rng, mat, *((1, rays, 1) if vertical else (1, 1, rays)), edge=0), rot=((0, 0, a) if vertical else (0, a, 0)), origin=at, glow=level, name='ray')


def visor(m, frame, lens, y=3, glow=6, strap=None, h=3, snout=0):
    """Goggles with raised rims."""
    x, y0, z = head_at(m)
    if strap is not None:
        b = Box(8, 1, 8)
        b.side[:] = strap.paint(m.rng, 1, 32)
        m.cube(m.head, (x - 4, y0 + y + h / 2 - .5, z - 4), (8, 1, 8), b, inflate=.25, name='strap')
    for k in (1, -1):
        c = (x + 2 * k, y0 + y, z - 4.5)
        rim = box(m.rng, frame, 3, h, 1, edge=0)
        m.cube(m.head, (c[0] - 1.5, c[1], c[2] - .5), (3, h, 1), rim, name='goggle')
        glass = flat(1, h - 2 or 1, 0, lens)
        img = np.zeros((h, 3, 4), np.uint8)
        img[1:-1 or None, 1:2] = [*rgb(lens), 255]
        if h > 3:
            img[1, 1] = [*rgb(shift(lens, .15)), 255]
        m.plane(m.head, (c[0] - 1.5, c[1], c[2] - .54), (3, h), img, name='lens', glow=glow)
        m.cubes[-1].faces = ('north',)


def mask(m, mat, art=None, colors=None, size=(8, 8), y=0, z=-.9, snout=None, tip=None):
    """Carved face plate standing proud of the head."""
    x, y0, zz = head_at(m)
    w, h = size
    b = box(m.rng, mat, w, h, 1)
    if art:
        stamp(b.front, art, colors)
    m.cube(m.head, (x - w / 2, y0 + y, zz - 4 + z), (w, h, 1), b, name='mask')
    if snout:
        sw, sh, sd = snout
        m.cube(m.head, (x - sw / 2, y0 + y + 1, zz - 4 + z - sd), snout, box(m.rng, tip or mat, sw, sh, sd), name='snout')


def bell_helm(m, metal, glass='#8fe3e6', bolts='#e8d9a0', glow=5):
    """Diving helmet with portholes."""
    x, y, z = head_at(m)
    b = box(m.rng, metal, 8, 8, 8)
    for view in (b.front, b.right, b.left):
        stamp(view, "kkkk\nkggk\nkghk\nkkkk", dict(k=metal.ramp[0], g=glass, h=shift(glass, .12)), 2, 2)
        for j, i in ((1, 1), (1, 6), (6, 1), (6, 6)):
            view[j, i, :3] = rgb(bolts)
    m.cube(m.head, (x - 4, y, z - 4), (8, 8, 8), b, inflate=.8, name='helm')
    block(m, m.head, (x, y - .6, z), (10, 2, 10), metal, name='collar')
    block(m, m.head, (x, y + 8.7, z), (3, 1, 3), metal.but(colors=metal.ramp[::1]), name='valve')
    img = sprite("gg\ngh", dict(g=glass, h=shift(glass, .12)))
    m.plane(m.head, (x - 1.1, y + 3, z - 4.95), (2.2, 2.2), np.repeat(np.repeat(img, 1, 0), 1, 1) if False else np.pad(img, ((0, 1), (0, 1), (0, 0)), mode='edge'), name='port', glow=glow)
    m.cubes[-1].faces = ('north',)


# ---------------------------------------------------------------- growths
def hanging(rng, mat, w, h, jag=1.4, drip=.3):
    art = mat.paint(rng, h, w)
    art[np.arange(h)[:, None] >= np.clip(fringe(rng, w, h - 1.5, jag, drip), 1, h)] = 0
    return art


def rising(rng, mat, w, h, jag=1.6):
    """Blades that thin toward the top."""
    art = mat.paint(rng, h, w)
    length = np.clip(fringe(rng, w, h - 2, jag, .3, 1.), 1, h)
    art[(h - 1 - np.arange(h))[:, None] >= length] = 0
    return art


def card(m, bone, at, img, yaw=45, hang=False, cross=False, rot=None, glow=0, name='leaf'):
    """Cutout card. `at` is the middle of the bottom edge, or of the top edge when hanging."""
    h, w = img.shape[:2]
    x, y, z = at
    y = y - h if hang else y
    for a in ((yaw, yaw - 90) if cross else (yaw,)):
        m.plane(bone, (x - w / 2, y, z), (w, h), img, rot=rot or (0, a, 0), origin=at, glow=glow, name=name)


def tuft(m, bone, at, mat, w=5, h=4, yaw=45):
    card(m, bone, at, rising(m.rng, mat, w, h), yaw, cross=True, name='grass')


FLOWERS = dict(
    daisy=".w.w.\nwwyww\n.wyw.\nwwsww\n..s..\n.ls..\n..sl.\n..s..",
    poppy=".rrr.\nrrdrr\nrdddr\n.rrr.\n..s..\n.ls..\n..sl.\n..s..",
    tulip="r.r.r\nrrrrr\nrrdrr\n.rrr.\n..s..\nl.s.l\n.lsl.\n..s..",
    bell="..s..\n.ssb.\n.s.bb\nbs...\nbbs..\n..s..\n.lsl.\n..s..",
    bulb=".www.\nwwyww\n.www.\n..s..\n..s..\n.ls..\n..sl.\n..s..",
    thistle=".pppp\nppppp\n.gpg.\n.ggg.\n..g..\nl.s.l\n.lsl.\n..s..",
    orchid="p...p\npp.pp\n.pyp.\npp.pp\n..s..\n..s..\n.lsl.\n..s..",
    wheat="..w..\n.wwd.\n.dww.\n.wwd.\n.dww.\n..s..\n..s..\n.ls..",
    firefly="..y..\n.yyy.\n..y..\n..s..\n..s..\n.ls..\n..sl.\n..s..")


def flower(m, bone, at, kind, petal, stem='#4f7d3a', core='#f0c443', yaw=45, cross=True, glow=0, h=None):
    s = rgb(stem)
    colors = dict(s=s, l=shift(s, .08), g=shift(s, .03), w=petal, r=petal, p=petal, b=petal, y=core, d=shift(petal, -.14))
    img = sprite(FLOWERS[kind], colors)
    if h:
        img = np.vstack([img[:4], img[8 - (h - 4):]]) if h > 4 else img[:h]
    card(m, bone, at, img, yaw, cross=cross, name='flower', glow=glow)


def vines(m, bone, mat, places, length=6, width=4, loose=True, amp=(5, 0, 3), parent=None):
    """Hanging strands. Each entry is (x, y, z, yaw)."""
    for i, (x, y, z, yaw) in enumerate(places):
        b = bone
        if loose:
            b = m.loose(f'{bone.replace("hi_", "")}_vine{i}', (x, y, z), bone, amp, beats=1 + i % 2, phase=i * .23)
        card(m, b, (x, y, z), hanging(m.rng, mat, width, length), yaw, hang=True, name='vine')


def crystals(m, bone, at, mat, count=3, size=5, spread=2.4, glow=0, lean=(0, 0, 0), thick=2):
    """Cluster around one tall prism, each leaning away from the centre."""
    x, y, z = at
    core = box(m.rng, mat, thick, size, thick, edge=0, over=.3)
    m.cube(bone, (x - thick / 2, y, z - thick / 2), (thick, size, thick), core, rot=lean, origin=at, glow=glow, name='crystal')
    if thick > 1:
        block(m, bone, (x, y + size, z), (thick - 1, 1, thick - 1), mat, rot=lean, origin=at, glow=glow, name='crystal', edge=0)
    for i in range(count - 1):
        a = TAU_ * i / max(1, count - 1) + .5
        h = max(2, size - 2 - i % 2)
        dx, dz = math.cos(a) * spread, math.sin(a) * spread
        t = (x + dx, y - .3, z + dz)
        tilt = (0, 0, -22.5 if dx > 0 else 22.5) if abs(dx) > abs(dz) else (22.5 if dz > 0 else -22.5, 0, 0)
        w = 1 if i % 2 or thick == 1 else 2
        block(m, bone, t, (w, h, w), mat, rot=tilt, origin=t, glow=glow, name='crystal', edge=0)


TAU_ = 2 * math.pi


def spikes(m, bone, mat, places, size=(1, 4, 1), glow=0):
    """places: (x, y, z, rx, rz)"""
    for x, y, z, rx, rz in places:
        block(m, bone, (x, y, z), size, mat, rot=(rx, 0, rz), origin=(x, y, z), glow=glow, name='spike', edge=0)


def cairn(m, bone, at, mats, sizes=((7, 2, 6), (5, 2, 5), (4, 2, 3), (2, 1, 2)), jitter=.8):
    """Balanced stones, each turned a little from the one below."""
    x, y, z = at
    for i, (w, h, d) in enumerate(sizes):
        dx, dz = (m.rng.random(2) - .5) * 2 * jitter
        block(m, bone, (x + dx, y, z + dz), (w, h, d), mats[i % len(mats)], rot=(0, (22.5, -22.5, 0)[i % 3], 0), name='stone')
        y += h


def barnacles(m, bone, places, mat=None):
    mat = mat or Mat('#cfc6b2', 'bone')
    for i, (x, y, z) in enumerate(places):
        s = 2 + (i % 3 == 0)
        b = box(m.rng, mat, s, 1 + i % 2, s, edge=0)
        hole = rgb('#4d4650')
        for view in (b.top, b.bottom):
            view[s // 2, s // 2, :3] = hole
        m.cube(bone, (x - s / 2, y, z - s / 2), (s, 1 + i % 2, s), b, name='barnacle')


CORALS = dict(
    fan=".c.c.c.c.\ncccc.cccc\n.cdcccdc.\nccc.d.ccc\n.cdcdcdc.\n..ccdcc..\n...cdc...\n....d....",
    branch="c...c..c\ncc..c.cc\n.cc.ccc.\n..ccdc..\nc..cd...\ncc.cdcc.\n.cccd...\n...dd...",
    tube=".cc.....\ncddc.cc.\n.cc.cddc\n.dc..cc.\n.dc.cdc.\n.dcccdc.\n.ddcddc.\n..dddd..",
    horn="..c...c.\n..cc.cc.\nc..c.c..\ncc.ccc.c\n.ccdc.cc\n...cdcc.\n...cd...\n...dd...")


def coral(m, bone, at, kind, color, yaw=45, cross=True, rot=None, hang=False):
    img = sprite(CORALS[kind], dict(c=color, d=shift(color, -.1)))
    rnd = m.rng.random(img.shape[:2]) < .25
    img[rnd & (img[..., 3] > 0)] = [*shift(color, .09).astype(int), 255]
    card(m, bone, at, img, yaw, cross=cross, rot=rot, name='coral', hang=hang)


def fin(m, bone, at, mat, w=6, h=6, sweep=1.6, axis='x', ray=None, rot=(0, 0, 0), flip=False, glow=0, thick=0):
    """Rayed membrane: solid spines with scalloped webbing between."""
    art = mat.paint(m.rng, h, w)
    for i in range(w):
        top = round(abs(i - w * .35) * sweep * .5) + (1 if i % 4 == 1 else 0)
        art[:min(h - 1, top), i] = 0
        if i % 2 == 0:
            art[:, i] = step(art[:, i], mat.ramp, 1 if ray is None else 0)
            if ray is not None:
                keep = art[:, i, 3] > 0
                art[keep, i, :3] = mix(ray, mat.ramp[len(mat.ramp) // 2], .35)
    if flip:
        art = art[:, ::-1]
    x, y, z = at
    m.plane(bone, (x, y, z), (w, h), art, axis=axis, rot=rot, origin=at, name='fin', glow=glow)


def wings(m, mat, at=(0, 20, 2.3), w=12, h=14, shape='moth', eye=None, amp=12, y_rot=28, bone='body', beats=2, glow=0):
    """Paired cards on their own bones so they can beat."""
    x, y, z = at
    for k, side in ((1, 'r'), (-1, 'l')):
        name = 'wing_' + side
        m.bone(name, (x + k, y, z), bone, (0, -y_rot * k, 0))
        m.sway(name, (0, amp * k, 3 * k), beats=beats, walk=1.5)
        art = mat.paint(m.rng, h, w)
        jj, ii = np.mgrid[0:h, 0:w]
        u, v = ii / (w - 1), jj / (h - 1)
        if shape == 'moth':
            keep = ((v < .62) & (v > .34 - .40 * u) & (u < 1.04 - .5 * abs(v - .22))) | ((v >= .55) & (u < .78 - 1.1 * abs(v - .72)) )
        elif shape == 'bat':
            edge = .50 + .42 * u - .16 * np.abs(np.sin(u * math.pi * 3))
            keep = (v > .30 * (1 - u) ** 2 + .28 * u * u - .05) & (v < edge + .28 * (1 - u))
        elif shape == 'leaf':
            keep = np.abs(v - .42 - .18 * u) < .40 * np.sin(np.clip(u * .92 + .08, 0, 1) * math.pi) ** .7
        elif shape == 'feather':
            length = .62 + .36 * u - (ii % 2) * .07
            keep = (v > .16 * u) & (v < length * (1 - .25 * u) + .12)
        else:
            keep = np.ones((h, w), bool)
        art[~keep] = 0
        rim = keep & ~np.roll(keep, -1, 1) | keep & ~np.roll(keep, 1, 0)
        art[rim] = step(art[rim], mat.ramp, -2)
        if shape == 'bat':
            bones = keep & ((ii % max(2, w // 4) == 0) | (jj == np.argmax(keep, 0)[None]))
            art[bones] = step(art[bones], mat.ramp, 2)
        if shape == 'leaf':
            vein = keep & (np.abs(v - .42 - .18 * u) < .05)
            art[vein] = step(art[vein], mat.ramp, 2)
        if eye:
            cy, cx = round(h * .26), round(w * .56)
            spot = "odo\ndpd\nodo" if w < 12 else ".oo.\noddo\nodpo\n.oo."
            stamp(art, spot.replace('o', 'o'), dict(o=eye[0], d=eye[1], p=eye[2] if len(eye) > 2 else eye[0]), cx - 1, cy - 1)
        if k < 0:
            art = art[:, ::-1]
        m.plane(name, (x + k if k > 0 else x - 1 - w, y - h * .62, z), (w, h), art, name='wing', glow=glow)


def feathers(m, bone, at, color, count=3, h=7, tip=None, fan=22.5, tilt=-22.5):
    for i in range(count):
        a = (i - (count - 1) / 2) * fan
        img = sprite(".h.\nhdh\nhdh\nhdh\nhdh\n.d.\n.d."[:4 * h - 1], dict(h=color, d=shift(color, -.12)))
        if tip is not None:
            img[:2][img[:2, :, 3] > 0, :3] = rgb(tip)
        m.plane(bone, (at[0] - 1.5, at[1], at[2] + i * .1), (3, img.shape[0]), img, rot=(0, 0, -a), origin=at, name='feather')


# ---------------------------------------------------------------- props
def lantern(m, parent, hang, frame, light, chain=2, size=(4, 5, 4), level=13, amp=(9, 0, 6), name='lantern'):
    """Swings from its ring. The glass is emissive, the cage is not."""
    x, y, z = hang
    m.loose(name, hang, parent, amp, beats=1, walk=1.5)
    for i in range(chain):
        block(m, name, (x, y - 1 - i, z), (1, 1, 1) if i % 2 else (.6, 1, .6), frame, name='chain', edge=0)
    w, h, d = size
    top = y - chain
    block(m, name, (x, top - 1, z), (w - 2, 1, d - 2), frame, name='lid')
    cage = box(m.rng, frame, w, h, d)
    hole = (slice(1, h - 1), slice(1, w - 1))
    for view in (cage.front, cage.back):
        view[1:h - 1, 1:w - 1] = 0
    for view in (cage.left, cage.right):
        view[1:h - 1, 1:d - 1] = 0
    m.cube(name, (x - w / 2, top - 1 - h, z - d / 2), size, cage, name='cage')
    glow = Mat(gradient(shift(light, -.12), light, shift(light, .1), shift(light, .2, .5)), 'smooth', 1.5)
    block(m, name, (x, top - h, z), (w - .6, h - 2, d - .6), glow, name='flame', glow=level, edge=0)


def pack(m, cloth, strap, size=(8, 9, 4), y=14, roll=None, z=None, extra=None):
    w, h, d = size
    z = 2.3 + d / 2 if z is None else z
    b = box(m.rng, cloth, w, h, d)
    flap = cloth.but(colors=np.array([shift(c, -.06) for c in cloth.ramp]))
    b.back[:3] = flap.paint(m.rng, 3, w)
    b.back[3, 1:-1] = step(b.back[3, 1:-1], cloth.ramp, -2)
    for c in (1, w - 2):
        b.back[:, c, :3] = strap.paint(m.rng, h, 1)[:, 0, :3]
    m.cube('body', (-w / 2, y, z - d / 2), size, b, name='pack')
    if roll is not None:
        r = box(m.rng, roll, w + 2, 3, 3)
        for view in (r.left, r.right):
            stamp(view, "ddd\ndld\nddd", dict(d=roll.ramp[1], l=roll.ramp[-1]))
        m.cube('body', (-w / 2 - 1, y + h, z - 1.5), (w + 2, 3, 3), r, name='bedroll')
    straps(m, strap)


def shoulder_yoke(m, wood, rope, left, right, light=None):
    """Pole across the back with two hanging loads."""
    block(m, 'body', (0, 22.6, 3), (22, 1, 1), wood, name='yoke', edge=0)
    for k, mat in ((1, right), (-1, left)):
        n = m.loose(f"load_{'r' if k > 0 else 'l'}", (10 * k, 22.6, 3), 'body', (8, 0, 5), phase=.2 * k, walk=1.5)
        block(m, n, (10 * k, 18.6, 3), (.6, 4, .6), rope, name='rope', edge=0)
        block(m, n, (10 * k, 14.6, 3), (4, 4, 4), mat, name='load')


def plume(m, bone, at, mat, w=4, h=6, yaw=0, tilt=(0, 0, 0)):
    card(m, bone, at, rising(m.rng, mat, w, h, 1.2), yaw, rot=tilt if any(tilt) else None, name='plume')


def icicles(m, bone, mat, places, glow=0):
    """places: (x, y, z, length), hanging from y"""
    for x, y, z, n in places:
        block(m, bone, (x, y - n * .6, z), (1.2, n * .6, 1.2), mat, name='ice', edge=0, glow=glow)
        block(m, bone, (x, y - n, z), (.6, n * .4, .6), mat, name='ice', edge=0, glow=glow)


def scatter_cubes(m, bone, mat, places, size=(2, 2, 1), glow=0, name='lump'):
    for x, y, z in places:
        block(m, bone, (x, y, z), size, mat, glow=glow, name=name)


def web(m, bone, at, w=8, h=8, color='#e6e6ea', rot=(0, 0, 0), axis='z'):
    img = np.zeros((h, w, 4), np.uint8)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for j in range(h):
        for i in range(w):
            dx, dy = abs(i - cx), abs(j - cy)
            if abs(dx - dy) < .6 or dx < .6 or dy < .6 or (round(dx + dy) % 3 == 0 and m.rng.random() < .85):
                img[j, i] = [*rgb(color), 255]
    m.plane(bone, at, (w, h), img, axis=axis, rot=rot, name='web')


def moth_wings(m, lift=26, beat=20, beats=4, sweep=12):
    """Turn a pair of hanging wings into a raised V that beats up and down."""
    for s, k in (('r', 1), ('l', -1)):
        m.bones['wing_' + s]['rot'] = (-78, -sweep * k, lift * k)
        m.sways = [w for w in m.sways if w[0] != 'wing_' + s]
        m.sway('wing_' + s, (0, 0, beat * k), beats=beats, walk=1.3)


def pickaxe(m, bone='arm_r', x=6, head=None, at=(11.4, -4)):
    from kit import IRON, OAK
    head = head or IRON
    y, z = at
    block(m, bone, (x, y, z), (1, 1, 15), OAK, name='haft', edge=0); block(m, bone, (x, y - 4, z - 6.6), (1, 9, 2), head, name='pick', edge=0)
    for s in (1, -1): block(m, bone, (x, y + (4.6 if s > 0 else -5.4), z - 5.8), (1, 2, 2), head, name='pick', edge=0)
