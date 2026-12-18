"""Crops for UcucraftFarming: four growth stages each, their seeds, produce and the dishes cooked from them.

Registered into items.ITEMS, so `python art/items.py <pack>` exports them with the rest. Stages are block
models shown by an item display (crop_<id>_<stage>); seeds, produce and dishes are items.
Annual crops stand on a hash of four cutout planes, like vanilla wheat; perennials are leafy bushes.
"""
import numpy as np

from items import item, root, rig  # noqa: F401
from kit import *  # noqa: F401,F403
from paint import rgb, shift

GREEN, DARKGREEN, GOLD = '#5f9a3a', '#3f6f2a', '#d9b64a'


def put(img, y, x, c):
    if 0 <= y < img.shape[0] and 0 <= x < img.shape[1]:
        img[y, x, :3] = np.clip(c, 0, 255)
        img[y, x, 3] = 255


def stalks(rng, w, h, stem, leaf, count=5, heads=None, head=2, fruit=None, fruits=0, leafy=.5, broad=1, flowers=None):
    """Cutout picture of a few stalks with leaves, optional grain heads, fruit and flowers."""
    img = np.zeros((h, w, 4), np.uint8)
    s, l = rgb(stem), rgb(leaf)
    tops = []
    for i in range(count):
        x = int(round((i + .5) * w / count + rng.uniform(-1, 1)))
        top = int(rng.integers(0, max(1, h // 5)))
        cx = x
        for y in range(h - 1, top - 1, -1):
            if rng.random() < .16:
                cx += int(rng.choice([-1, 1]))
            cx = int(np.clip(cx, 0, w - 1))
            put(img, y, cx, shift(s, rng.uniform(-.05, .05)))
            if y < h - 1 and y > top + 1 and rng.random() < leafy:
                d = int(rng.choice([-1, 1]))
                for k in range(1, int(rng.integers(1, 3 + broad)) + 1):
                    put(img, y - k // 2, cx + d * k, shift(l, -.03 * k + rng.uniform(-.04, .04)))
                    if broad > 1:
                        put(img, y - k // 2 + 1, cx + d * k, shift(l, -.08))
        tops.append((top, cx))
        if heads:
            for k in range(head):
                put(img, top + k, cx, shift(rgb(heads), .06 - .05 * k))
                if k % 2 == 0:
                    put(img, top + k, cx + 1, shift(rgb(heads), -.06))
        if flowers:
            put(img, top, cx, rgb(flowers))
            put(img, top, cx - 1, shift(rgb(flowers), -.1))
            put(img, top - 1, cx, shift(rgb(flowers), .1))
    for _ in range(fruits):
        y, x = int(rng.integers(h // 4, max(h // 4 + 1, h * 3 // 4))), int(rng.integers(1, w - 2))
        c = rgb(fruit)
        for dy, dx, k in ((0, 0, .08), (0, 1, 0), (1, 0, -.04), (1, 1, -.12)):
            put(img, y + dy, x + dx, shift(c, k))
    return img


def hash_planes(m, bone, img):
    """Four planes in a # like vanilla crops: two facing along x, two along z."""
    h, w = img.shape[:2]
    for z in (-4, 4):
        m.plane(bone, (-w / 2, 0, z), (w, h), img, axis='z', name='crop')
    for x in (-4, 4):
        m.plane(bone, (x, 0, -w / 2), (w, h), img[:, ::-1], axis='x', name='crop')


def bush(m, bone, size, mat, holes=.18, fruit=None, fruits=0, fruit_size=1, at=(0, 0, 0), name='bush'):
    w, h = size
    b = box(m.rng, mat, w, h, w)
    for v in (b.side, b.top):
        vh, vw = v.shape[:2]
        mask = m.rng.random((vh, vw)) < holes
        v[mask] = 0
    x0, y0, z0 = at
    m.cube(bone, (x0 - w / 2, y0, z0 - w / 2), (w, h, w), b, name=name)
    for _ in range(fruits):
        side = int(m.rng.integers(4))
        u = float(m.rng.uniform(-w / 2 + .5, w / 2 - .5))
        y = float(m.rng.uniform(y0 + h * .3, y0 + h - fruit_size))
        e = w / 2 + .2
        x, z = [(e, u), (-e, u), (u, e), (u, -e)][side]
        block(m, bone, (x0 + x, y, z0 + z), (fruit_size, fruit_size, fruit_size), M([shift(fruit, -.1), rgb(fruit), shift(fruit, .12)], 'smooth'), name='fruit', edge=0)
    if fruits:
        for _ in range(max(1, fruits // 3)):
            u, v = m.rng.uniform(-w / 2 + 1, w / 2 - 1, 2)
            block(m, bone, (x0 + u, y0 + h, z0 + v), (fruit_size, fruit_size, fruit_size), M([rgb(fruit), shift(fruit, .1)], 'smooth'), name='fruit', edge=0)


def leafmat(colour, kind='leaf'):
    return M(gradient(shift(colour, -.22), shift(colour, -.1), colour, shift(colour, .1), shift(colour, .2)), kind, .9)


# ------------------------------------------------------------------ the twelve crops
# Per crop: how each stage is drawn, the seed colour, and the produce.
ANNUAL = {
    #        final h, stalks, stem, leaf, ripe stem, ripe leaf, heads, fruit, fruits, extra
    'rice': (13, 7, '#6f9a3a', '#8dbb4a', '#b8a24a', '#cdb85a', '#e8d488', None, 0, dict(leafy=.6, head=3)),
    'corn': (26, 3, '#6a9a3a', '#7fb04a', '#8a9a4a', '#a3a85a', '#e8c25a', None, 0, dict(leafy=.7, broad=2, head=3)),
    'tomato': (12, 5, '#4f7d3a', '#5f9a3a', '#4f7d3a', '#5f9a3a', None, '#d8342c', 7, dict(leafy=.8, broad=2)),
    'chili': (10, 5, '#4f7d3a', '#66a040', '#4f7d3a', '#66a040', None, '#c8261e', 6, dict(leafy=.8, broad=2)),
    'barley': (12, 7, '#7a9a3e', '#93b552', '#c9a64a', '#d9bb62', '#e8cf7a', None, 0, dict(leafy=.4, head=4)),
    'flax': (12, 7, '#5d8a3a', '#79a64a', '#a08a52', '#b59f66', None, None, 0, dict(leafy=.4)),
}
LETTUCE = '#7cc048'
BUSHES = {
    #               leaf colour, size per stage, fruit, fruits at ripe, fruit size
    'tea': ('#3f7a35', (4, 7, 10, 10), '#b8e06a', 10, 1),
    'coffee': ('#2f6a35', (4, 7, 10, 11), '#b8231c', 14, 1),
    'cranberries': ('#4a6e3a', (3, 5, 7, 7), '#c41e3a', 10, 1),
    'cloudberries': ('#5c8a3e', (3, 4, 6, 6), '#f0a030', 7, 1.4),
}
STAGE = (.25, .5, .85, 1.)
SEED_COLOUR = {'rice': '#e6dcc0', 'corn': '#e8c25a', 'tomato': '#e8d6a0', 'chili': '#f0e0a8', 'barley': '#c9a64a',
               'flax': '#8a5a2e', 'lettuce': '#3a3a30', 'tea': '#6a4a2a', 'coffee': '#8a5a3a', 'grapes': '#5a3a4a',
               'cranberries': '#8a2a2a', 'cloudberries': '#d08a3a'}
CROPS = list(ANNUAL) + ['lettuce', 'grapes'] + list(BUSHES)


def annual(id, stage):
    h, n, stem, leaf, rstem, rleaf, heads, fruit, fruits, extra = ANNUAL[id]

    def draw(m):
        b = root(m)
        ripe = stage == 3
        height = max(3, int(round(h * STAGE[stage])))
        kw = dict(extra)
        top = heads if ripe or (stage == 2 and id == 'corn') else None
        if id == 'flax' and ripe:
            top, kw['head'] = '#a07a46', 1
        img = stalks(m.rng, 16, height, rstem if ripe else stem, rleaf if ripe else leaf, n, heads=top,
                     fruit=fruit, fruits=fruits if ripe else (fruits // 3 if stage == 2 and fruit else 0),
                     flowers='#6f8fe0' if id == 'flax' and stage == 2 else None, **kw)
        if stage == 2 and fruit:  # unripe fruit is green
            img[(img[..., 0] > 150) & (img[..., 1] < 90)] = (*rgb('#7aa84a'), 255)
        hash_planes(m, b, img)
        if ripe and id == 'corn':
            for x, z, a in ((4.8, -1, 0), (-4.8, 1.4, 180), (1.2, 4.8, 90)):
                block(m, b, (x, 11, z), (2, 5, 2), M(['#d9a83a', '#e8c25a', '#f2d77a'], 'smooth'), name='cob', rot=(0, a, 12), origin=(x, 11, z))
                block(m, b, (x, 10.4, z), (2.4, 3, 2.4), leafmat('#9cb85a'), name='husk', rot=(0, a, 12), origin=(x, 11, z))
        if ripe and id in ('tomato', 'chili'):
            for _ in range(5):
                x, y, z = m.rng.uniform(-4.5, 4.5), m.rng.uniform(3, height - 3), float(m.rng.choice([-4.6, 4.6]))
                if m.rng.random() < .5:
                    x, z = z, x
                size = (1.6, 1.6, 1.6) if id == 'tomato' else (1, 2.4, 1)
                block(m, b, (x, y, z), size, M([shift(fruit, -.1), rgb(fruit), shift(fruit, .15)], 'smooth'), name='fruit', edge=0)
    return draw


def lettuce(stage):
    def draw(m):
        b = root(m)
        mat = leafmat(LETTUCE)
        size = (3, 5, 7, 8)[stage]
        h = (2, 3, 4, 5)[stage]
        block(m, b, (0, 0, 0), (size, h, size), mat, name='head')
        if stage >= 2:
            for a in (0, 90, 180, 270):
                block(m, b, (0, 0, 0), (size + 2, 1.2, 2), leafmat('#5f9a3a'), rot=(0, a + 20, -18), origin=(0, 0, 0), name='leaf')
        if stage == 3:
            block(m, b, (0, h, 0), (size - 3, 1, size - 3), leafmat('#b8e07a'), name='heart')
    return draw


def grapes(stage):
    def draw(m):
        b = root(m)
        for x in (-6, 6):
            block(m, b, (x, 0, 0), (1.2, 14, 1.2), OAK, name='post')
        block(m, b, (0, 13, 0), (13.4, 1, 1), OAK, name='wire')
        if stage >= 1:
            w = (0, 8, 13, 13)[stage]
            vine = box(m.rng, leafmat('#4f8a3a'), w, 4, 5)
            for v in (vine.side, vine.top, vine.bottom):
                v[m.rng.random(v.shape[:2]) < .2] = 0
            m.cube(b, (-w / 2, 11, -2.5), (w, 4, 5), vine, name='vine')
        if stage == 3:
            for x in (-4, 0, 4):
                for k, (dy, dx) in enumerate(((0, 0), (-1.2, -.6), (-1.2, .6), (-2.4, 0), (-3.4, 0))):
                    block(m, b, (x + dx, 9.6 + dy, -2.8), (1.2, 1.2, 1.2), M(['#3a1f4a', '#55306a', '#6f4a8a'], 'smooth'), name='grape', edge=0)
        block(m, b, (0, 0, 0), (2, 6 if stage else 3, 2), DARKOAK if stage else leafmat('#5f9a3a'), name='trunk')
    return draw


def perennial(id, stage):
    colour, sizes, fruit, count, fs = BUSHES[id]

    def draw(m):
        b = root(m)
        size = sizes[stage]
        h = max(2, size - (2 if id in ('cranberries', 'cloudberries') else 0))
        tip = '#9ad85a' if id == 'tea' and stage == 3 else None
        green = stage == 2 and id == 'coffee'
        bush(m, b, (size, h), leafmat(colour), fruit='#6f9a3a' if green else fruit,
             fruits=count if stage == 3 and id != 'tea' else (count // 3 if green else 0), fruit_size=fs)
        if stage == 2 and id == 'coffee':
            for _ in range(5):
                u, y = m.rng.uniform(-size / 2, size / 2), m.rng.uniform(2, h - 1)
                block(m, b, (u, y, size / 2 + .2), (1, 1, 1), M(['#f4f2e8', '#ffffff'], 'smooth'), name='blossom', edge=0)
        if tip:
            for _ in range(9):
                u, v = m.rng.uniform(-size / 2 + 1, size / 2 - 1, 2)
                block(m, b, (u, h, v), (1, 1.4, 1), M([tip, shift(tip, .12)], 'smooth'), name='tip', edge=0)
        if id in ('tea', 'coffee'):
            block(m, b, (0, 0, 0), (1.4, 2, 1.4), DARKOAK, name='stem')
    return draw


for crop in CROPS:
    for stage in range(4):
        if crop in ANNUAL:
            fn = annual(crop, stage)
        elif crop == 'lettuce':
            fn = lettuce(stage)
        elif crop == 'grapes':
            fn = grapes(stage)
        else:
            fn = perennial(crop, stage)
        item(f'crop_{crop}_{stage}', 'crop')(fn)


# ------------------------------------------------------------------ seeds, produce and dishes
POUCH = M(gradient('#8a7652', '#a08a62', '#b8a276', '#cdb88c', '#dfcca2'), 'cloth')


def seeds(crop):
    def draw(m):
        b = root(m)
        block(m, b, (0, 0, 0), (5, 4.4, 4), POUCH, name='pouch')
        block(m, b, (0, 4.4, 0), (3, 1, 2.6), POUCH, name='neck')
        block(m, b, (0, 4.2, 0), (3.4, .6, 3), ROPE, name='tie', edge=0)
        c = SEED_COLOUR[crop]
        for x, z in ((-.6, -.4), (.5, .3), (0, -.9), (.8, -.6)):
            block(m, b, (x, 5.4, z), (.8, .7, .8), M([shift(c, -.1), rgb(c), shift(c, .1)], 'smooth'), name='seed', edge=0)
    return draw


for crop in CROPS:
    item(f'{crop}_seeds', 'gem')(seeds(crop))


def smooth(c):
    return M([shift(c, -.14), shift(c, -.05), rgb(c), shift(c, .08), shift(c, .16)], 'smooth')


@item('rice', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (6, 2, 5), smooth('#efe6cf'), name='heap')
    block(m, b, (0, 2, 0), (4, 1.4, 3.4), smooth('#f6efdc'), name='heap')


@item('tea_leaves', 'gem')
def _(m):
    b = root(m)
    for a, x in ((20, -1.4), (-15, 1.2), (60, 0)):
        img = stalks(m.rng, 5, 7, '#3f6a2a', '#5f9a3a', 1, leafy=.9, broad=2)
        card(m, b, (x, 0, 0), img, yaw=a)


@item('coffee_beans', 'gem')
def _(m):
    b = root(m)
    for x, y, z in ((0, 0, 0), (1.6, 0, .6), (-1.4, 0, .8), (.4, 1.2, .4), (-.6, 0, -1.4), (1, .6, -1.2)):
        block(m, b, (x, y, z), (1.6, 1.1, 1.2), smooth('#4a2c1a'), name='bean', rot=(0, 30 * x, 0), origin=(x, y, z))


@item('grapes', 'gem')
def _(m):
    b = root(m)
    rows = ((0, 3), (1.6, 3), (3.2, 2), (4.8, 2), (6.2, 1))
    for y, n in rows:
        for i in range(n):
            x = (i - (n - 1) / 2) * 1.8
            block(m, b, (x, 7 - y - 1.6, (i % 2) * .6), (1.7, 1.7, 1.7), smooth('#55306a'), name='grape', edge=0)
    block(m, b, (0, 7, 0), (.6, 2, .6), OAK, name='stem', edge=0)


@item('chili', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (1.6, 3.4, 1.6), smooth('#c8261e'), name='pepper', rot=(0, 0, 12), origin=(0, 0, 0))
    block(m, b, (-.5, 3, 0), (1.8, 2.6, 1.8), smooth('#d8342c'), name='pepper')
    block(m, b, (-.5, 5.6, 0), (2.2, .6, 2.2), leafmat('#4f7d3a'), name='calyx')
    block(m, b, (-.5, 6.2, 0), (.6, 1.2, .6), leafmat('#4f7d3a'), name='stalk', edge=0)


@item('corn', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (3, 9, 3), smooth('#e8c25a'), name='cob')
    for a in (0, 120, 240):
        block(m, b, (0, -1, 0), (3.6, 7, .6), leafmat('#9cb85a'), name='husk', rot=(0, a, 10), origin=(0, 0, 0))


@item('tomato', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (5, 4.4, 5), smooth('#d8342c'), name='tomato')
    block(m, b, (0, 4.4, 0), (3, .6, 3), leafmat('#4f7d3a'), name='calyx')
    block(m, b, (0, 5, 0), (.6, 1, .6), leafmat('#4f7d3a'), name='stem', edge=0)


@item('lettuce', 'gem')
def _(m):
    lettuce(3)(m)


@item('barley', 'gem')
def _(m):
    b = root(m)
    img = stalks(m.rng, 7, 12, '#c9a64a', '#d9bb62', 4, heads='#e8cf7a', head=4, leafy=.2)
    card(m, b, (0, 0, 0), img, yaw=45, cross=True)
    block(m, b, (0, 3, 0), (2.4, .8, 2.4), ROPE, name='tie', edge=0)


@item('flax', 'gem')
def _(m):
    b = root(m)
    img = stalks(m.rng, 7, 12, '#a08a52', '#b59f66', 5, heads='#8a6a3a', head=1, leafy=.2)
    card(m, b, (0, 0, 0), img, yaw=45, cross=True)
    block(m, b, (0, 4, 0), (2.4, .8, 2.4), ROPE, name='tie', edge=0)


@item('cranberries', 'gem')
def _(m):
    b = root(m)
    for x, y, z in ((0, 0, 0), (1.5, 0, .4), (-1.4, 0, .6), (.3, 1.3, .2), (-.4, 0, -1.4), (1.2, 0, -1.2), (-.6, 1.2, -.5)):
        block(m, b, (x, y, z), (1.4, 1.4, 1.4), smooth('#c41e3a'), name='berry', edge=0)


@item('cloudberries', 'gem')
def _(m):
    b = root(m)
    for x, z in ((0, 0), (2.6, .6), (-2.2, 1)):
        block(m, b, (x, 0, z), (2.4, 2.4, 2.4), smooth('#f0a030'), name='berry', edge=0)
        block(m, b, (x, 2.4, z), (1, .5, 1), leafmat('#5c8a3e'), name='calyx', edge=0)


BOWL = M(gradient('#5a3e26', '#6d5233', '#83653f', '#9a7a4e', '#b08f5e'), 'plank')
CUP = M(gradient('#c9c3b6', '#dcd7cc', '#ebe8e0', '#f5f3ee', '#ffffff'), 'smooth')


def bowl(m, fill, top=None, bits=()):
    b = root(m)
    block(m, b, (0, 0, 0), (5, 1, 5), BOWL, name='bowl')
    block(m, b, (0, 1, 0), (7, 2.4, 7), BOWL, name='bowl')
    block(m, b, (0, 3.1, 0), (6, .6, 6), smooth(fill), name='food')
    for i, c in enumerate(bits):
        for _ in range(3):
            u, v = m.rng.uniform(-2.2, 2.2, 2)
            block(m, b, (u, 3.6, v), (1, .6, 1), smooth(c), name='bit', edge=0)
    if top:
        block(m, b, (0, 3.6, 0), (3, .8, 3), smooth(top), name='food')


def cup(m, body, drink, ice=False):
    b = root(m)
    block(m, b, (0, 0, 0), (4, 5, 4), body, name='cup')
    block(m, b, (0, 4.7, 0), (3.2, .4, 3.2), smooth(drink), name='drink')
    if body is CUP:
        block(m, b, (2.6, 1.4, 0), (1, 2.4, .8), body, name='handle')
    if ice:
        for u, v in ((-.6, -.4), (.7, .5)):
            block(m, b, (u, 4.9, v), (1.2, 1, 1.2), M(['#dff3ff', '#ffffff'], 'ice'), name='ice', edge=0)
    else:
        for i in range(3):
            block(m, b, (-.5 + i * .5, 6 + i * 1.2, 0), (.6, .8, .6), M(['#ffffff', '#ffffff'], 'smooth'), name='steam', edge=0)


GLASS_CUP = M(gradient('#9ac2cc', '#b4d6de', '#cde6ec', '#e2f2f5', '#f4fbfc'), 'ice')

item('rice_bowl', 'gem')(lambda m: bowl(m, '#f4eedc', top='#f8f3e6', bits=('#5f9a3a',)))
item('chili_stew', 'gem')(lambda m: bowl(m, '#a3361e', bits=('#e8c25a', '#d8342c')))
item('garden_salad', 'gem')(lambda m: bowl(m, '#7cc048', bits=('#d8342c', '#c41e3a')))
item('hot_tea', 'gem')(lambda m: cup(m, CUP, '#9a5a24'))
item('coffee', 'gem')(lambda m: cup(m, CUP, '#3a2416'))
item('iced_tea', 'gem')(lambda m: cup(m, GLASS_CUP, '#c07a2a', ice=True))


@item('roasted_corn', 'gem')
def _(m):
    b = root(m)
    cob = box(m.rng, smooth('#d49a3a'), 3, 9, 3)
    for v in (cob.side, cob.top):
        v[m.rng.random(v.shape[:2]) < .25, :3] = (90, 56, 24)
    m.cube(b, (-1.5, 0, -1.5), (3, 9, 3), cob, name='cob')
    block(m, b, (0, -1.4, 0), (1, 2, 1), OAK, name='stick', edge=0)
