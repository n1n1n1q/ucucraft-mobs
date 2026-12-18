"""Wreckers, Palehollow, Geodehaven, Mooshroom and the sandstorm pool."""
from kit import *
from mobs_a import SILT, bees, drowned, lily, quiver, rose
from mobs_b import (BAMBOO, DEEPICE, DUNE, GOLD_HEX, KELP, NAVY, OCHRE, RUSTIRON, SANDSTONE, SEALHIDE, SEASKIN, TERRA, TURQ,
                    WRAP, crab, flat_mat, frond, lava_cracks, snowcap, stray_rags, trap)

# ------------------------------------------------------------ Wreckers: salvage, reefs, rigging
DRIFT = M('#8a7a62', 'plank'); HULL = M('#6a4a30', 'plank', 1.1); NET = M('#b7a477', 'web'); TAR = M(gradient('#1d1a1c', '#302a2a', '#463c38', '#62544c'), 'plank')


def net(m, bone, at, w, h, yaw=0, hang=True):
    img = np.zeros((h, w, 4), np.uint8)
    jj, ii = np.mgrid[0:h, 0:w]
    img[((ii + jj) % 4 == 0) | ((ii - jj) % 4 == 0)] = [*rgb('#b9a576').astype(int), 255]
    img[np.arange(h)[:, None] > fringe(m.rng, w, h - 1, 1.6, .3)] = 0
    card(m, bone, at, img, yaw, hang=hang, name='net')


@mob('Bilge Keeper', arm_l=32)
def _(m):
    drowned(m, M('#6a9484'), M('#5a6b78', 'cloth'), None, eye='#87ffe5', sleeve=8, hem=9)
    brim(m, M('#7a5a3c', 'cloth'), M('#b08549', 'cloth'), 12, (8, 3, 8), 6, tilt=0); coat(m, M('#7c5b3f', 'cloth'), 11, skirt=6); belt(m, TAR, '#b08549')
    n = m.loose('bucket', (-6, 12, 0), 'arm_l', (9, 0, 7)); b = box(m.rng, HULL, 5, 5, 5); b.side[1] = b.side[4] = [*IRON.ramp[2].astype(int), 255]; b.top[1:4, 1:4] = [*rgb('#3f8a8c').astype(int), 255]
    m.cube(n, (-8.5, 4, -2.5), (5, 5, 5), b, name='bucket'); block(m, n, (-6, 9, 0), (.6, 3, 4), IRON, name='handle', edge=0)
    card(m, 'hi_head', (0, 26, -4.6), hanging(m.rng, KELP, 8, 6), 0, hang=True, name='beard'); barnacles(m, 'body', [(3, 20, -2.8), (-4.8, 22, 0)]); net(m, 'body', (0, 23, 3), 9, 11)


@mob('Ballast Diver', arm_r=34, arm_l=34)
def _(m):
    drowned(m, M('#567f86'), M('#8a6f4c', 'cloth'), None, eye='#87ffe5', hem=12, sleeve=11)
    cairn(m, 'hi_head', (0, 31.8, 0), [STONE, DARKSTONE, SLATE], ((7, 3, 7), (5, 2, 6), (4, 2, 3)))
    for s, x in (('r', 6), ('l', -6)):
        block(m, 'arm_' + s, (x, 8, 0), (5, 5, 5), DARKSTONE, name='ballast'); block(m, 'arm_' + s, (x, 9.6, 0), (5, 1, 5), ROPE, inflate=.2, name='rope')
        block(m, 'leg_' + s, (2 if s == 'r' else -2, -.0, 0), (5, 3, 6), DARKIRON, name='boot')
    belt(m, DARKIRON, '#b9bec6', 13); belt(m, DARKIRON, '#b9bec6', 17); straps(m, ROPE, cross=True); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), KELP, 1.6, 1.6, .3, .5, name='algae')
    for x in (-3, 0, 3):
        block(m, 'body', (x, 15, -3), (2, 2, 1), DARKIRON, name='weight')


@mob('Reef Breaker', reach=74)
def _(m):
    drowned(m, M('#4f8f94'), M('#2f5563', 'cloth'), None, eye='#ffe0a0', hem=7, sleeve=3)
    horns(m, M('#c9765a', 'bone'), M('#f3c7a0', 'bone'), 'ox', y=5); pauldrons(m, M('#d46a5a', 'rough', 1.2), (6, 4, 6), 21.4)
    for bone, at, k, c, a in (('hi_head', (-1, 31.6, 1), 'branch', '#f0637e', 30), ('hi_head', (2, 31.6, -1), 'tube', '#a565d8', 70), ('arm_r', (7, 25, 0), 'fan', '#f7a63c', 10), ('arm_l', (-7, 25, 0), 'horn', '#f2d64a', 50), ('body', (2, 20, 2.4), 'branch', '#4f8ff0', 0), ('body', (-3, 14, 2.4), 'fan', '#f0637e', 0)):
        coral(m, bone, at, k, c, a, rot=(45, 0, 0) if bone == 'body' else None, cross=bone != 'body')
    for s, x in (('r', 6), ('l', -6)):
        block(m, 'arm_' + s, (x, 9.4, 0), (6, 5, 6), M('#b8604f', 'rough', 1.3, accent=M('#f3a07a', 'rough'), density=.2), name='fist')
    barnacles(m, 'body', [(2, 17, -2.8), (-2, 20, -2.8), (3, 13.6, -2.8)])


@mob('Bell Diver', arm_r=24, arm_l=24)
def _(m):
    drowned(m, M('#54787c'), M('#a07a4c', 'cloth'), None, eye='#87ffe5', hem=12, sleeve=12); bell_helm(m, M(gradient('#6b4420', '#9a6a2e', '#c49443', '#e2bd6a', '#f6e2a6'), 'metal', 1.1), '#87ffe5', glow=9)
    chestplate(m, BRASS, 4); boots(m, DARKIRON, 4, .6); gloves(m, DARKLEATHER, 3); belt(m, DARKIRON, '#e2bd6a')
    for x in (-2.2, 2.2):
        block(m, 'body', (x, 14, 4), (3, 9, 3), M('#5f8a78', 'metal'), name='tank'); block(m, 'body', (x, 23, 4), (1, 2, 1), BRASS, name='valve', edge=0)
    n = m.loose('hose', (0, 33, 3), 'hi_head', (3, 0, 3)); block(m, n, (0, 30, 5), (1, 4, 1), TAR, name='hose', edge=0); barnacles(m, 'hi_head', [(-4.8, 30, 1), (3, 33, 3)])


@mob('Kelp Entangler')
def _(m):
    drowned(m, M('#4f7f64'), M('#3a5c3c', 'cloth'), KELP, eye='#eaff8a', growth=True)
    strand = M(gradient('#2f4a1f', '#45682a', '#658c36', '#93b34a', '#c8d46c'), 'strata', 1.2)
    vines(m, 'hi_head', strand, [(4.8, 31, 0, 90), (-4.8, 31, 1, 90), (2, 31, 4.8, 0), (-3, 31, 4.8, 0), (4.8, 30, -3, 80), (-4.8, 30, -3, 100)], 15, 3, amp=(7, 0, 5))
    for i, (x, z, a) in enumerate(((-2, 0, 0), (1.5, 1, 60), (0, -2, 110))):
        n = m.loose(f'kelp{i}', (x, 32, z), 'hi_head', (7, 0, 7), beats=1, phase=i * .3); card(m, n, (x, 31.6, z), rising(m.rng, strand, 4, 10, 2), a, cross=True, name='kelp')
    for s, x in (('r', 6), ('l', -6)):
        n = m.loose('lash_' + s, (x, 12, 0), 'arm_' + s, (9, 0, 9)); card(m, n, (x, 12, 0), hanging(m.rng, strand, 5, 9, 2), 20, hang=True, cross=True, name='lash')
    flower(m, 'hi_head', (2.6, 30, -4.4), 'bulb', '#d6f08a', yaw=0, cross=False, h=4)


@mob('Moray Corsair', arm_r=28)
def _(m):
    drowned(m, M('#6a9a94'), M('#e4dcc4', 'cloth', accent=RED, density=.0), None, eye='#ffe24a', sleeve=8, hem=8, pants=M('#7a2f36', 'cloth'))
    tri = M('#2c2a38', 'cloth'); b = box(m.rng, tri, 12, 3, 12); b.top[2:10, 2:10] = tri.paint(m.rng, 8, 8, True, -.2)
    m.cube('hi_head', (-6, 30.4, -6), (12, 3, 12), b, name='tricorn', rot=(0, 45, 0)); block(m, 'hi_head', (0, 31.6, 0), (8, 4, 8), tri, name='tricorn'); block(m, 'hi_head', (0, 32, -4.4), (3, 3, 1), BONE, name='emblem')
    coat(m, M('#6d2836', 'cloth'), 11, skirt=9, trim=GOLD_HEX); belt(m, TAR, GOLD_HEX); straps(m, LEATHER)
    eel = M(gradient('#4a5a1f', '#6f8430', '#9fae45', '#d3cf72'), 'scale', 1.3)
    e = m.loose('eel', (0, 23, 3), 'body', (3, 7, 3)); block(m, e, (4, 23.6, 1), (3, 3, 8), eel, name='eel'); block(m, e, (0, 23.8, 4), (8, 3, 3), eel, name='eel'); block(m, e, (4.6, 24, -5), (3, 3, 5), eel, name='eel'); block(m, e, (4.6, 24, -8), (2, 1, 2), eel, name='jaw', edge=0)
    for k in (1, -1):
        block(m, e, (4.6 + 1.5 * k, 25.6, -6), (.4, 1, 1), M(['#ffe24a', '#fff7c0'], 'smooth'), glow=12, name='eye', edge=0)
    block(m, 'arm_r', (6, 11.5, -1.5), (1, 1, 4), DARKLEATHER, name='hilt', edge=0); block(m, 'arm_r', (6, 10.6, -4), (3, 3, 1), GOLD, name='guard'); block(m, 'arm_r', (6, 11, -10.5), (1, 2, 12), IRON, name='blade', edge=0)


# ------------------------------------------------------------ Palehollow: ashen wood, resin, ghosts
PALEWOOD = M(gradient('#6f6a6c', '#8d888a', '#adA8a9', '#cbc7c6', '#e6e3e0'), 'bark', .9); PALEMOSS = M(gradient('#8a8f88', '#a6aba2', '#c2c6bb', '#dee0d5'), 'moss'); RESIN = M(gradient('#a83c0c', '#d95f12', '#f88a24', '#ffb552', '#ffe0a0'), 'smooth', 1.6)
GHOST = M(gradient('#8b93a0', '#acb3bd', '#cbd0d6', '#e6e8ea', '#fafafa'), 'cloth')


@mob('Ashen Ranger')
def _(m):
    skeleton(m, M('#b5b2ae', 'bone'), wear=M('#6b6a6e', 'cloth'), glow='#ff9e3d', pupil='#ffe0a8', bowmat=PALEWOOD)
    ash = M('#75757a', 'cloth'); hood(m, ash, 8, peak=True); mantle(m, ash, 6, 2.2); cape(m, ash, 16, jag=2.8); shell(m, 'body', (-4, 12, -2), (8, 12, 4), PALEMOSS, 3, 2, .75, .4, name='moss')
    vines(m, 'body', PALEMOSS, [(3.4, 20, 3.6, 0), (-3, 18, 3.6, 0)], 8, 3); quiver(m, PALEWOOD, '#ff9e3d')
    for x, y in ((-2.4, 17), (1.6, 14.6)):
        block(m, 'body', (x, y, -2.8), (1, 1, 1), M(['#ff7a1f', '#ffd057'], 'smooth'), glow=13, name='ember', edge=0)


@mob('Resin Gatherer', arm_l=30)
def _(m):
    zombie(m, M('#a9a9a2'), M('#8f8a86', 'cloth'), M('#5d5a5f', 'cloth'), shoe=PALEWOOD, glow='#ff9e3d', sleeve=8)
    brim(m, PALEWOOD, M('#ff9e3d', 'cloth'), 12, (8, 2, 8), 6.4); shell(m, 'body', (-4, 12, -2), (8, 12, 4), RESIN, 3, 2.4, .5, .5, name='resin')
    for s, x in (('r', 4), ('l', -8)):
        shell(m, 'arm_' + s, (x, 12, -2), (4, 12, 4), RESIN, 4, 2, .3, .4, up=True, name='resin')
    n = m.loose('pail', (-6, 12, 0), 'arm_l', (9, 0, 7)); block(m, n, (-6, 5, 0), (5, 5, 5), PALEWOOD, name='pail'); block(m, n, (-6, 9.6, 0), (4, 1, 4), RESIN, glow=8, name='resin'); block(m, n, (-6, 10, 0), (.6, 2, 4), IRON, name='handle', edge=0)
    crystals(m, 'body', (0, 18, 3), RESIN, 5, 6, 3, glow=6, lean=(45, 0, 0), thick=3)


@mob('Ghost Moth')
def _(m):
    spider(m, M(gradient('#8f8b92', '#b1adb3', '#d0cdd0', '#ecebea', '#ffffff'), 'fur'), leg=M('#8a858c', 'fur'), eye='#ff9e3d', eye2='#ffe0a0', knee=PALEMOSS, fang='#eceae6')
    wings(m, M(gradient('#8d8a96', '#b5b2bd', '#d9d7dc', '#f7f6f5'), 'smooth', 1.1), at=(0, 12.5, 2), w=18, h=18, shape='moth', eye=('#6b6572', '#ff9e3d', '#fff0c8'), amp=18, y_rot=14, beats=2)
    moth_wings(m, 30, 24, 3)
    shell(m, 'hi_head', (-4, 5, -11), (8, 8, 8), SNOW, 4, 1.5, .6, .5, name='fluff')
    for k in (1, -1):
        feathers(m, 'hi_head', (2.4 * k, 12.6, -9), '#f4f2ee', 1, 7); m.cubes[-1].rot = (22.5, 0, -20 * k)


@mob('Hushwood Creeper')
def _(m):
    creeper(m, PALEWOOD, feet=PALEMOSS, eye='#2a2428', glow='#ff9e3d', pupil='#ffc27a', face=SAD_CREEPER); antlers(m, PALEWOOD, PALEWOOD, spread=2.6, reach=6, tines=3, y=7.4, moss=PALEMOSS)
    shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), PALEMOSS, 2, 1.6, .4, .5, name='moss'); shell(m, 'body', (-4, 6, -2), (8, 12, 4), PALEMOSS, 3, 2.6, .4, .5, name='moss')
    vines(m, 'hi_head', PALEMOSS, [(4.6, 20, 0, 90), (-4.6, 20, 1, 90), (0, 20, 4.6, 0)], 9, 4)
    heart = [c for c in m.cubes if c.name == 'torso'][0].box; stamp(heart.front, "kkkk\nkook\nkyok\nkook\nkkkk", dict(k='#3a3236', o='#f07a20', y='#ffd27a'), 2, 4); m.plane('body', (-1, 10, -2.06), (2, 3), sprite("oo\nyo\noo", dict(o='#f07a20', y='#ffd27a')), glow=13, name='heart')


@mob('Wax Mourner', arm_l=44, arm_r=44)
def _(m):
    wax = M(gradient('#b9a98e', '#d5c7ab', '#ebe0c8', '#f9f2e0', '#fffdf3'), 'smooth', 1.2); zombie(m, wax, M('#4b4650', 'cloth'), M('#35313a', 'cloth'), face=DEEP_FACE, eye='#3a2c28', glow='#ff9e3d', pupil='#ffb866', sleeve=8)
    hood(m, M('#4b4650', 'cloth'), 8); mantle(m, M('#4b4650', 'cloth'), 6); coat(m, M('#3c3842', 'cloth'), 12, skirt=10, opening=False)
    def candle(bone, at, h):
        x, y, z = at; b = box(m.rng, wax, 2, h, 2, edge=0); m.cube(bone, (x - 1, y, z - 1), (2, h, 2), b, name='candle'); block(m, bone, (x, y + h, z), (1, 2, 1), M(['#ff9e3d', '#ffe08a', '#fffbe0'], 'smooth'), glow=15, name='flame', edge=0)
    for at, h in (((0, 33, 0), 5), ((-3, 32.6, -1.6), 3), ((2.8, 32.6, 1.6), 4), ((1.6, 32.6, -3), 2), ((-2, 32.6, 2.8), 2)):
        candle('hi_head', at, h)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), wax, 1.6, 2, .85, .6, name='drips'); candle('arm_r', (7, 23, 0), 3); candle('arm_l', (-7, 23, 1), 2)


@mob('Knotted Archer')
def _(m):
    skeleton(m, PALEWOOD, face=DEEP_FACE, wear=None, glow='#ff9e3d', eye='#2b2428', bowmat=PALEWOOD, grip=PALEMOSS); bandages(m, ROPE, holes=.55); stray_rags(m, M('#8c8a84', 'cloth'), False)
    for bone, at, s in (('hi_head', (2.6, 31.6, 1), 4), ('body', (-3.6, 20, 1.4), 4), ('arm_r', (5, 17, 0), 3), ('leg_l', (-2, 5, 0), 3), ('arm_l', (-5, 20, 0), 3)):
        block(m, bone, at, (s, s - 1, s), ROPE, name='knot')
    vines(m, 'hi_head', ROPE, [(4.7, 30, 0, 90), (-4.7, 29, 1, 90), (0, 30, 4.7, 0)], 8, 2); spikes(m, 'hi_head', PALEWOOD, [(-2, 31.6, -1, 0, 22.5), (0, 31.6, 2, 22.5, 0)], (1, 5, 1))


# ------------------------------------------------------------ Geodehaven
AMETHYST = M(gradient('#4a2f7a', '#6b469f', '#9468c6', '#c19ae6', '#ecd6ff'), 'crystal', 1.2); CALCITE = M(gradient('#b5b3b0', '#cfceca', '#e4e3df', '#f5f4f1'), 'stone'); DEEPSLATE = M(gradient('#26262d', '#36363f', '#4a4a54', '#62626c'), 'strata')
SMOOTHB = M(gradient('#332f3a', '#46414e', '#5b5564', '#777080'), 'stone')


def geode(m, bone, at, size, level=7):
    """Dark rind cut open on a glowing crystal lining."""
    x, y, z = at; w, h, d = size
    b = box(m.rng, SMOOTHB, *size); face = b.back if z > 0 else b.front
    face[1:-1, 1:-1] = CALCITE.paint(m.rng, h - 2, w - 2); face[2:-2, 2:-2] = AMETHYST.paint(m.rng, h - 4, w - 4)
    m.cube(bone, (x - w / 2, y, z - d / 2), size, b, name='geode'); side = 1 if z > 0 else -1
    crystals(m, bone, (x, y + h / 2 - .6, z + side * d / 2 - side * .6), AMETHYST, 4, 3, 1.2, glow=level, lean=(45 * side, 0, 0), thick=1)


@mob('Geode Listener')
def _(m):
    skeleton(m, CALCITE, wear=M('#5c4a72', 'cloth'), glow='#e3b8ff', pupil='#ffffff', bowmat=AMETHYST, grip=DARKIRON); crystals(m, 'hi_head', (1, 31.5, 1), AMETHYST, 5, 7, 2.6, glow=7)
    for k in (1, -1):
        b = box(m.rng, SMOOTHB, 2, 5, 5); v = b.right if k > 0 else b.left; v[1:4, 1:4] = AMETHYST.paint(m.rng, 3, 3); m.cube('hi_head', (4 if k > 0 else -6, 25.5, -2.5), (2, 5, 5), b, name='ear'); crystals(m, 'hi_head', (6 * k, 27, 0), AMETHYST, 1, 2, 1, glow=8, lean=(0, 0, -45 * k), thick=1)
    mantle(m, M('#4d3f66', 'cloth'), 6, 2); tail(m, M('#4d3f66', 'cloth'), 9); pauldrons(m, SMOOTHB, (4, 3, 5))


@mob('Calcite Delver', arm_r=36)
def _(m):
    zombie(m, M('#b3aeb4'), M('#8d86a0', 'cloth'), M('#524b5f', 'cloth'), shoe=SMOOTHB, sleeve=8, glow='#e3b8ff'); b = block(m, 'hi_head', (0, 30, 0), (9, 3, 9), CALCITE, name='helmet'); block(m, 'hi_head', (0, 33, 0), (6, 1, 6), CALCITE, name='helmet'); block(m, 'hi_head', (0, 30.4, -5), (2, 2, 1), AMETHYST, glow=14, name='lamp', edge=0)
    pack(m, SMOOTHB, LEATHER, (9, 9, 5), 13); crystals(m, 'body', (0, 21.6, 5), AMETHYST, 6, 6, 3, glow=6); pauldrons(m, CALCITE, (5, 3, 5)); gloves(m, DARKLEATHER); pickaxe(m, head=AMETHYST)


@mob('Glowmite')
def _(m):
    spider(m, SMOOTHB, back=SMOOTHB, leg=DEEPSLATE, eye='#f2d6ff', eye2='#ffffff', knee=AMETHYST); lamp = M(gradient('#8a4fd0', '#b478ee', '#dcaeff', '#fbeaff'), 'smooth', 1.5)
    block(m, 'rear', (0, 6, 12.4), (8, 6, 6), lamp, glow=12, name='lamp'); b = [c for c in m.cubes if c.name == 'abdomen'][0]; crystals(m, 'rear', (0, 12.8, 7), AMETHYST, 5, 5, 3, glow=8)
    for x in (-3, 3):
        for z in (5, 8, 11):
            m.plane('rear', (5.06 if x > 0 else -5.06, 8, z - 1), (2, 2), lamp.paint(m.rng, 2, 2), axis='x', glow=12, name='spot')


@mob('Shard Creeper')
def _(m):
    creeper(m, SMOOTHB, feet=CALCITE, glow='#e3b8ff', pupil='#ffffff', legs=SMOOTHB); crystals(m, 'hi_head', (0, 25.5, 0), AMETHYST, 6, 8, 3.2, glow=7)
    b = [c for c in m.cubes if c.name == 'torso'][0].box; b.front[2:9, 1:7] = CALCITE.paint(m.rng, 7, 6); b.front[3:8, 2:6] = AMETHYST.paint(m.rng, 5, 4); m.plane('body', (-2, 10, -2.05), (4, 5), AMETHYST.paint(m.rng, 5, 4), glow=8, name='lining')
    for at, l in (((3.6, 15, 1), (0, 0, -45)), ((-3.6, 13, 1), (0, 0, 45)), ((1, 15, 2), (45, 0, 0)), ((-1.5, 10, 2), (45, 0, 0))):
        crystals(m, 'body', at, AMETHYST, 3, 4, 1.3, glow=6, lean=l)


@mob('Basalt Mason', arm_r=22)
def _(m):
    zombie(m, M('#7d7886'), SMOOTHB, M('#3a3542', 'cloth'), shoe=BASALT, glow='#ffce7a', sleeve=6, face=GOLEM_FACE); apron = LEATHER; a = apron.paint(m.rng, 11, 6); m.plane('body', (-3, 11, -2.5), (6, 11), a, name='apron')
    cairn(m, 'hi_head', (0, 31.8, 0), [BASALT, SMOOTHB], ((8, 2, 8), (6, 3, 6)), .3); pauldrons(m, BASALT, (6, 4, 6)); belt(m, DARKLEATHER, pouch=LEATHER)
    block(m, 'arm_r', (6, 11.4, -4), (1, 1, 10), OAK, name='haft', edge=0); block(m, 'arm_r', (6, 9, -10.5), (4, 6, 4), BASALT, name='maul'); block(m, 'arm_r', (6, 9.4, -10.5), (4, 1, 4), IRON, inflate=.2, name='band')


@mob('Echo Singer')
def _(m):
    sculk = M(gradient('#07141c', '#0b2530', '#0f3a48', '#14576a'), 'moss', 1.2, accent=M(['#1aa3b0', '#4fe0e0'], 'smooth'), density=.05)
    skeleton(m, M('#8f95a8', 'bone'), wear=sculk, glow='#5ff2ee', pupil='#e0ffff', bowmat=DEEPSLATE, grip=sculk); horns(m, M('#cfd4c8', 'bone'), M('#5ff2ee', 'bone'), 'spire', y=5, spread=3.6)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), sculk, 3, 2, .4, .4, name='sculk'); shell(m, 'body', (-4, 12, -2), (8, 12, 4), sculk, 5, 2.5, .4, .4, name='sculk'); cape(m, sculk, 14, jag=3)
    for k in (1, -1):
        n = m.loose(f'tendril{k}'.replace('-', 'n'), (2.4 * k, 32, 0), 'hi_head', (6, 0, 10 * k), beats=3); card(m, n, (2.4 * k, 31.6, 0), sprite("e...e\nee..e\n.e.ee\n.sse.\n..s..\n..s..", dict(e='#5ff2ee', s='#14576a')), 0, name='tendril', glow=10)


# ------------------------------------------------------------ Mooshroom
REDCAP = M(gradient('#6f1a1c', '#962526', '#bd3531', '#d9564a', '#ee8b76'), 'smooth', 1.2); BROWNCAP = M(gradient('#5f4028', '#7f5837', '#a3764c', '#c49a6c', '#dfc092'), 'smooth', 1.2)


@mob('Spotted Puffcap')
def _(m):
    hide = M('#a8383c', 'fur', accent=M('#f2e6d4', 'fur'), density=.22, size=4); cow(m, hide, M('#e0c9b8', 'smooth'), HORN)
    big = cap(m, REDCAP, GILL, at=(0, 24.8, 1), size=14, h=4, bone='body'); block(m, 'body', (0, 21.5, 1), (5, 4, 5), MUSHSTEM, name='stem')
    for at, s in (((-3.5, 22, -6), 5), ((3.5, 22, 8), 5), ((6.2, 17, 5), 4), ((-6.2, 18, 3), 3)):
        toadstool(m, 'body', at, REDCAP, MUSHSTEM, s, 2 if at[1] > 20 else 0)
    toadstool(m, 'hi_head', (0, 24, -11), REDCAP, MUSHSTEM, 5, 1); toadstool(m, 'hi_head', (2.6, 24, -10), REDCAP, MUSHSTEM, 3, 1)


@mob('Mycelium Grazer')
def _(m):
    myc = M(gradient('#5a4a5e', '#75657a', '#94859a', '#b5a8ba', '#d6ccd8'), 'moss'); cow(m, M('#8a6a52', 'fur', accent=M('#c7b49a', 'fur'), density=.2, size=4), M('#d9c2ae', 'smooth'), HORN)
    shell(m, 'body', (-6, 12, -8), (12, 10, 18), myc, 4, 2, .35, .4, name='mycelium'); shell(m, 'hi_head', (-4, 16, -14), (8, 8, 6), myc, 2, 1.2, .3, .3, name='mycelium')
    for at, s, h in (((-3, 22.3, -4), 6, 3), ((3, 22.3, 1), 7, 5), ((-2.6, 22.3, 6), 5, 2), ((2.5, 22.3, 8), 3, 1)):
        toadstool(m, 'body', at, BROWNCAP, MUSHSTEM, s, h)
    for x, z in ((0, -6), (4, -5), (-4, 1.5), (0, 8)):
        tuft(m, 'body', (x, 22, z), M('#7fae55', 'fur'), 5, 4, 15 * x)
    flower(m, 'hi_head', (-2, 24, -11), 'bell', '#e8dcf2'); toadstool(m, 'hi_head', (2, 24, -11), BROWNCAP, MUSHSTEM, 4, 1)


# ------------------------------------------------------------ Sandstorm
STORMSAND = M(gradient('#9a5e24', '#bb7a30', '#d9993f', '#efbb5e', '#fadc94'), 'sand', 1.2); AMBERGLASS = M(gradient('#a3560f', '#d17c1a', '#f2a52f', '#ffd065', '#fff0b8'), 'crystal', 1.2); SUNCLOTH = M('#b8552e', 'cloth'); INDIGO = M('#3b4a78', 'cloth')
STEEL = M('#8f8371', 'metal')


def dust(m, bone, at, radius=7, count=3, height=10, mat=None, name='dust', turns=2):
    """Slow ring of drifting grains around the feet or shoulders."""
    x, y, z = at
    m.bone(name, at, bone); m.spin(name, 'y', turns=turns)
    for i in range(count * 2):
        a = 360 / (count * 2) * i
        w = 3 + int(m.rng.integers(3)); yy = y + (i * 7 % 5) / 5 * height
        block(m, name, (x, yy, z - radius + (i % 3) * .8), (w, 1, 1), mat or STORMSAND, rot=(0, round(a / 22.5) * 22.5, 0), origin=(x, yy, z), name='grain', edge=0)


@mob('Glasswind Courier', cycle=.8)
def _(m):
    zombie(m, TAN, SUNCLOTH, M('#8a4a2c', 'cloth'), shoe=LEATHER, sleeve=9); visor(m, BRASS, '#bffff1', 2.6, 11, DARKLEATHER, 3); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#e6c68a', 'cloth'), 3, .6, .55, 0, name='turban')
    n = m.loose('scarf', (1, 25, 4), 'hi_head', (10, 8, 0), walk=2.4); card(m, n, (1, 25.4, 4.4), hanging(m.rng, M('#2fa39a', 'cloth'), 4, 14), 0, hang=True, rot=(-35, 0, 0), name='scarf'); mantle(m, M('#2fa39a', 'cloth'), 2, 1, .8)
    b = block(m, 'body', (3.4, 12, 3.6), (6, 7, 3), LEATHER, name='satchel'); straps(m, LEATHER)
    for x in (2, 4.4):
        block(m, 'body', (x, 19, 3.6), (1, 3, 1), AMBERGLASS, glow=6, name='vial', edge=0)


@mob('Buried Vizier', arm_l=40)
def _(m):
    zombie(m, M('#b08a58'), M('#6a2f3a', 'cloth'), M('#4c2430', 'cloth'), face=DEEP_FACE, glow='#bffff1', sleeve=10); nemes = M(gradient('#2f4f8a', '#4a72b5', '#e6b53c', '#f7d97a'), 'strata', 1.8)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#d9a53c', 'strata', 1.1), 8, 0, .5, 0, cut=lambda b: b.front.__setitem__((slice(2, 8), slice(1, 7)), 0), name='nemes')
    for k in (1, -1):
        m.plane('hi_head', (3 if k > 0 else -6, 18, -3.6), (3, 9), nemes.paint(m.rng, 9, 3), name='lappet')
    crown(m, GOLD, TURQ, 4, 7, 3, .6); block(m, 'hi_head', (0, 31, -5.4), (1, 4, 1), GOLD, name='cobra', edge=0); mantle(m, GOLD, 3, .6, .7, 0); coat(m, M('#7c3344', 'cloth'), 12, skirt=10, trim=GOLD_HEX)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), STORMSAND, 2, 1.6, .8, .3, up=True, top=False, name='sand'); dust(m, 'root', (0, 1, 0), 7, 3, 5)


@mob('Thirstbound')
def _(m):
    dry = M('#a8835a', 'bark', .8); zombie(m, dry, M('#7a5a3c', 'cloth'), M('#5e432e', 'cloth'), face=TOOTH_FACE, eye='#1c120c', glow='#ffd27a', sleeve=3, hem=7); cracks(m.rng, m.cubes[0].box, ('#5a3d24',), 5, 6); bandages(m, M('#d6bf94', 'wrap'), holes=.62, head=True)
    for i, (x, z) in enumerate(((3.5, -2.8), (-3.4, 2.8), (0, 3))):
        n = m.loose(f'skin{i}', (x, 15, z), 'body', (9, 0, 9), phase=i * .3); block(m, n, (x, 10, z), (3, 4, 2), LEATHER, name='waterskin'); block(m, n, (x, 14, z), (1, 1, 1), ROPE, name='cork', edge=0)
    for s, x in (('r', 6), ('l', -6)):
        block(m, 'arm_' + s, (x, 13.6, 0), (5, 2, 5), DARKIRON, name='shackle'); n = m.loose('chain_' + s, (x, 13.6, 1), 'arm_' + s, (12, 0, 12)); block(m, n, (x, 9, 2), (1, 5, 1), DARKIRON, name='chain', edge=0)


@mob('Mirage Walker')
def _(m):
    veil = M(gradient('#4f9ea8', '#79bfc0', '#a9dcd4', '#d8f5ea'), 'cloth', 1.1); zombie(m, M('#8fc0b8'), veil, veil, face=DEEP_FACE, glow='#ffffff', eye='#23484f', pupil='#e6fffa', sleeve=11, hem=11)
    hood(m, veil, 8, 1.6, peak=True); mantle(m, veil, 7, 3, drip=.5); cape(m, veil, 17, jag=3.5); tail(m, veil, 10, jag=3)
    for i, (r, y) in enumerate(((7, 6), (8, 15))):
        n = f'shimmer{i}'; m.bone(n, (0, y, 0), 'root'); m.spin(n, 'y', turns=1 + i)
        for a in (0, 90, 180, 270):
            m.plane(n, (-2.5, y, -r), (5, 1), M(['#bffff1', '#ffffff'], 'smooth').paint(m.rng, 1, 5), rot=(0, a + 45 * i, 0), origin=(0, y, 0), glow=10, name='shimmer')


@mob('Dune Horncaller')
def _(m):
    skeleton(m, M('#e0c690', 'bone'), wear=SUNCLOTH, glow='#ffd27a', bowmat=M('#caa468', 'bone')); horns(m, HORN, DARKHORN, 'ram', y=5.4, spread=4.2); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#e6c68a', 'cloth'), 2, .6, .5, 0, name='wrap')
    mantle(m, SUNCLOTH, 6, 2); h = m.loose('warhorn', (-4, 20, -3), 'body', (4, 0, 4)); block(m, h, (-4.6, 15, -3.6), (2, 6, 2), HORN, rot=(0, 0, 22.5), name='horn', edge=0); block(m, h, (-7, 13, -3.6), (4, 3, 4), HORN, name='horn'); block(m, h, (-7, 13.6, -3.6), (4, 1, 4), GOLD, inflate=.15, name='band'); tail(m, SUNCLOTH, 9); feathers(m, 'hi_head', (0, 32, 3), '#d9993f', 3, 7)


@mob('Amber Signal')
def _(m):
    skeleton(m, M('#d9bd88', 'bone'), wear=M('#8a5a2c', 'cloth'), glow='#ffc84a', pupil='#fff5c8', bowmat=AMBERGLASS, grip=BRASS); cloak = M('#a8632c', 'cloth'); hood(m, cloak, 8); mantle(m, cloak, 5); cape(m, cloak, 14, jag=2)
    block(m, 'body', (0, 12, 3.4), (1, 32, 1), OAK, name='mast', edge=0); block(m, 'body', (0, 43, 1), (1, 1, 6), OAK, name='mast', edge=0); lantern(m, 'body', (0, 43, -1.4), BRASS, '#ffb52e', 1, (5, 6, 5), 15)
    f = m.loose('pennant', (0, 40, 4), 'body', (0, 14, 0), beats=2); m.plane(f, (0, 35, 4), (8, 5), hanging(m.rng, M('#d9532c', 'cloth'), 8, 5), axis='x', name='pennant'); crystals(m, 'body', (3, 14, 2.6), AMBERGLASS, 3, 4, 1.4, glow=8, lean=(45, 0, 0))


@mob('Saltpan Tracker')
def _(m):
    skeleton(m, SALT, wear=M('#c9b294', 'cloth'), glow='#ffffff', bowmat=DRIFT, eye='#4a3a30'); brim(m, M('#b99a6b', 'plank'), M('#8a4a3a', 'cloth'), 14, (7, 3, 7), 6.4); mantle(m, M('#d9c7a8', 'cloth'), 7, 2.4); salt = M(gradient('#d5c7bd', '#ece2da', '#faf6f2', '#ffffff'), 'crystal')
    for bone, at in (('body', (4, 22.6, 0)), ('leg_r', (2.6, 4, -1)), ('leg_l', (-2.6, 7, 0)), ('hi_head', (-3, 29, 4))):
        crystals(m, bone, at, salt, 4, 3, 1.1, thick=1)
    pack(m, M('#a58a64', 'cloth'), LEATHER, (7, 7, 3), 14, roll=M('#8a4a3a', 'cloth')); quiver(m)


@mob('Sailback Scarab')
def _(m):
    shellm = M(gradient('#6a3a14', '#95561c', '#c07c2a', '#e2a845', '#f8d98a'), 'shell', 1.4); spider(m, M('#5a3d22', 'shell'), back=shellm, leg=M('#744d26', 'shell'), eye='#bffff1', eye2='#ffffff', knee=GOLD)
    sail = M(gradient('#a8401f', '#d0622a', '#ef9440', '#ffd07a'), 'cloth', 1.2); n = m.loose('sail', (0, 12.6, 9), 'rear', (0, 5, 4), beats=2); art = sail.paint(m.rng, 13, 14)
    for i in range(14):
        top = round(((i - 6) / 6.5) ** 2 * 7); art[:max(0, min(12, top)), i] = 0
        if i % 3 == 0:
            keep = art[:, i, 3] > 0; art[keep, i, :3] = rgb('#f8e0a8')
    m.plane(n, (0, 12.6, 2), (14, 13), art, axis='x', name='sail'); block(m, 'hi_head', (0, 12, -11), (2, 2, 5), GOLD, rot=(22.5, 0, 0), name='horn'); block(m, 'hi_head', (0, 12.6, -6.6), (9, 1, 6), shellm, name='pronotum')


@mob('Shale Crawler')
def _(m):
    shale = M(gradient('#5f4330', '#7d5a3e', '#a07a52', '#c29c6c', '#dcc094'), 'strata', 1.4); spider(m, shale, back=shale, leg=M('#6b4c35', 'strata'), eye='#ffb13d', eye2='#ffe9a0', knee=shale, size=(12, 8, 13))
    for i, (z, w, r) in enumerate(((3.6, 13, 22.5), (7.4, 14, 22.5), (11.2, 12, 22.5))):
        block(m, 'rear', (0, 12 + (i == 1) * .8, z + 1), (w, 2, 6), shale, rot=(-r * 0 + 22.5, 0, 0), name='slab')
    block(m, 'hi_head', (0, 12.4, -7), (10, 2, 7), shale, rot=(0, 0, 0), name='slab'); block(m, 'hi_head', (1, 14.4, -6), (6, 1, 5), shale, name='slab')


@mob('Sand Skimmer')
def _(m):
    skin = M(gradient('#a8793c', '#c89a55', '#e2bd7c', '#f4dcaa'), 'sand'); spider(m, skin, back=skin, leg=M('#c08d4a', 'sand'), eye='#2fa39a', eye2='#bffff1', knee=SUNCLOTH, size=(8, 6, 14)); web_ = M(gradient('#c0623a', '#df8a4c', '#f3b672', '#ffdca8'), 'smooth', 1.2)
    n = m.loose('dorsal', (0, 10.6, 8), 'rear', (0, 4, 0)); fin(m, n, (0, 10.6, 3), web_, 12, 7, sweep=.9, axis='x', ray='#b55a30')
    for k in (1, -1):
        f = m.loose('side' + ('r' if k > 0 else 'l'), (4 * k, 8, 8), 'rear', (0, 0, 10 * k), beats=2); art = web_.paint(m.rng, 10, 8)
        for j in range(10):
            art[j, max(1, 8 - abs(j - 4)):] = 0
            if j % 2 == 0: art[j, :, :3] = np.where(art[j, :, 3:] > 0, rgb('#8a3f22'), art[j, :, :3])
        m.plane(f, (4 if k > 0 else -12, 8, 4), (8, 10), art if k < 0 else art[:, ::-1], axis='y', name='fin')
    fin(m, 'rear', (0, 6, 16.6), web_, 6, 7, sweep=.8, axis='x', ray='#b55a30'); fin(m, 'hi_head', (0, 12.6, -10), web_, 6, 4, sweep=.7, axis='x', ray='#b55a30')


@mob('Lost Caravaner', arm_r=20)
def _(m):
    zombie(m, M('#a8895a'), M('#3f6f7a', 'cloth'), M('#7a5a3a', 'cloth'), shoe=LEATHER, sleeve=9, glow='#ffd27a'); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#e8dcc0', 'cloth'), 8, 1.2, .5, .2, cut=lambda b: b.front.__setitem__((slice(2, 8), slice(1, 7)), 0), name='keffiyeh'); b = Box(8, 1, 8); b.side[:] = [*rgb('#2c2430').astype(int), 255]; m.cube('hi_head', (-4, 29.6, -4), (8, 1, 8), b, inflate=.7, name='agal')
    rug = M(gradient('#7a2a2a', '#b5402f', '#e6b53c', '#2f6f86'), 'strata', 2); pack(m, M('#8a5a34', 'cloth'), LEATHER, (10, 12, 6), 12, roll=rug); block(m, 'body', (0, 27, 5), (8, 3, 5), WICKER, name='crate'); n = m.loose('pot', (6, 18, 5), 'body', (8, 0, 8)); block(m, n, (6.6, 13, 5), (3, 4, 3), COPPER, name='pot'); m2 = m.loose('gourd', (-6, 18, 5), 'body', (8, 0, 8), phase=.4); block(m, m2, (-6.6, 13, 5), (3, 4, 3), OCHRE, name='gourd'); coat(m, M('#3f6f7a', 'cloth'), 12, skirt=8, trim='#e8dcc0')
    block(m, 'arm_r', (6, 11.6, -3), (1, 1, 20), OAK, name='staff', edge=0)


@mob('Sirocco Pilgrim')
def _(m):
    robe = M('#7a3f5a', 'cloth'); zombie(m, M('#9a7a52'), robe, robe, face=DEEP_FACE, glow='#ffb13d', sleeve=11, hem=12); hood(m, robe, 8, peak=True); mantle(m, M('#d99a4a', 'cloth'), 4, 1.8, .8); coat(m, robe, 12, skirt=11, opening=False); halo(m, M(['#d9993f', '#ffd98a'], 'smooth'), (0, 29, 5.5), 6, 1, True, 9, 8, spin=1)
    beads = [(x, 18 - abs(x) * -.6, -3) for x in (-2.4, -1.2, 0, 1.2, 2.4)]
    for x, y, z in beads:
        block(m, 'body', (x, y, z), (1, 1, 1), M(['#2fa39a', '#8fe6da'], 'smooth'), name='bead', edge=0)
    dust(m, 'root', (0, 1, 0), 7, 3, 8)


@mob('Bellows Creeper')
def _(m):
    hide = M('#a86a3a', 'cloth', .8); creeper(m, hide, feet=STEEL, glow='#bffff1', pupil='#ffffff', legs=LEATHER); b = [c for c in m.cubes if c.name == 'torso'][0]; m.cubes.remove(b)
    for i, (y, w, d) in enumerate(((6, 8, 5), (8, 11, 8), (10, 8, 5), (12, 11, 8), (14, 8, 5), (16, 10, 7))):
        block(m, 'body', (0, y, 0), (w, 2, d), hide if i % 2 else LEATHER, name='pleat')
    block(m, 'body', (0, 11, -4.8), (3, 3, 3), BRASS, name='nozzle'); visor(m, BRASS, '#bffff1', 2.6, 12, DARKLEATHER, 3); block(m, 'hi_head', (0, 26, 0), (4, 2, 4), BRASS, name='valve'); block(m, 'hi_head', (0, 28, 0), (6, 1, 1), BRASS, name='handle', edge=0); block(m, 'hi_head', (0, 28, 0), (1, 1, 6), BRASS, name='handle', edge=0)


@mob('Hourglass Creeper')
def _(m):
    creeper(m, BRASS, feet=GOLD, glow='#ffcf5c', pupil='#fff6cc', head=DARKOAK); b = [c for c in m.cubes if c.name == 'torso'][0]; m.cubes.remove(b); glass = M(gradient('#8fd0cc', '#b5e6e0', '#dcf7f2'), 'ice', .7); sand = M(gradient('#d9993f', '#f2bd55', '#ffdf8f'), 'sand')
    for y, w in ((6, 8), (17, 8)):
        block(m, 'body', (0, y, 0), (w + 1, 1, w - 1), BRASS, name='plate')
    for y, w in ((7, 6), (9, 4), (11, 2), (13, 4), (15, 6)):
        block(m, 'body', (0, y, 0), (w, 2, max(2, w - 1)), sand if y in (7, 9, 13, 11) else glass, glow=5 if y != 15 else 0, name='sand', edge=0)
    for x in (-3.8, 3.8):
        for z in (-2.8, 2.8):
            block(m, 'body', (x, 7, z), (1, 10, 1), BRASS, name='post', edge=0)
    crown(m, GOLD, '#ffcf5c', 5, 7.2, 2, .5)


@mob('Quicksand Creeper')
def _(m):
    wet = M(gradient('#8a6230', '#a87c40', '#c79a58', '#e0ba7c'), 'smooth', 1.4); creeper(m, wet, feet=STORMSAND, face=WIDE_CREEPER, eye='#3a2614', glow='#ffcf5c', pupil='#ffb13d', belly=STORMSAND); horns(m, BONE, OLDBONE, 'back', y=5, spread=4)
    for bone, at, size, n in (('hi_head', (-4, 18, -4), (8, 8, 8), 4), ('body', (-4, 6, -2), (8, 12, 4), 5)):
        shell(m, bone, at, size, STORMSAND, n, 2.6, .5, .7, name='drip')
    block(m, 'root', (0, 0, 0), (15, 1, 15), wet, name='pool'); block(m, 'root', (0, .6, 0), (12, 1, 12), STORMSAND, name='pool'); block(m, 'body', (4.4, 11, 0), (2, 5, 2), OLDBONE, rot=(0, 0, -45), name='bone', edge=0); m.cube('hi_head', (-3, 25.6, 0), (4, 3, 4), box(m.rng, OLDBONE, 4, 3, 4), rot=(0, 22.5, 0), name='skull')


@mob('Sun Kiln Creeper')
def _(m):
    clay = M('#b5622f', 'brick', 1.1); creeper(m, clay, feet=BASALT, glow='#fff0a0', pupil='#ffffff', eye='#ff9a2e', face=JACK_CREEPER); b = [c for c in m.cubes if c.name == 'torso'][0].box; stamp(b.front, "kkkkkk\nkyoyok\nkoyyok\nkyyoyk\nkkkkkk", dict(k=BASALT.ramp[1], y='#ffd35c', o='#ff8a2a'), 1, 4); m.plane('body', (-2, 10, -2.06), (4, 3), M(['#ff8a2a', '#ffd35c', '#fff6cc'], 'flame').paint(m.rng, 3, 4), glow=15, name='fire')
    halo(m, M(['#f2a52f', '#ffe08a'], 'smooth'), (0, 24, 5), 6, 1, True, 14, 8, spin=1, rays=2); block(m, 'hi_head', (0, 26, 0), (5, 2, 5), clay, name='flue'); block(m, 'hi_head', (0, 27.4, 0), (3, 1, 3), M(['#ff8a2a', '#ffd35c'], 'smooth'), glow=14, name='fire', edge=0)
