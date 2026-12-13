"""Creatures that are not a vanilla mob in disguise: newtfolk, tortoises, golems and sporelings."""
from beasts import *
from mobs_a import lily
from mobs_b import DEEPICE, lava_cracks, snowcap
from mobs_c import AMETHYST, CALCITE, DEEPSLATE
from mobs_g import EMBER, GLOWB, LAMP, ore, torch

REED = M('#8a9a4a', 'plank'); SINEW = M('#d9c79a', 'wrap'); SOOT = M(gradient('#17141a', '#25212a', '#37313b', '#4d4550', '#6a5f69'), 'rough')


def wet(*colors):
    return M(gradient(*colors), 'skin', 1.1)


def loincloth(m, mat, rope=SINEW):
    block(m, 'body', (0, 8.6, .4), (9.6, 1.6, 6.8), rope, name='belt', edge=0)
    for z, n in ((-2.9, 'flap_f'), (4.1, 'flap_b')): m.loose(n, (0, 9, z), 'body', (7, 0, 0)); m.plane(n, (-2.5, 3, z), (5, 6), hanging(m.rng, mat, 5, 6, 1.2), name='loincloth')


def beads(m, *colors, y=17):
    for i, x in enumerate((-3.6, -2.2, -.7, .8, 2.3, 3.7)): block(m, 'body', (x, y - 1.5 * (1 - (x / 4) ** 2), -3.1), (1.3, 1.3, 1), M([shift(colors[i % len(colors)], -.1), colors[i % len(colors)]], 'smooth'), name='bead', edge=0)


# ------------------------------------------------------------ Newtfolk
@mob('Newt Stalker')
def _(m):
    newt(m, wet('#4a4036', '#655748', '#82705c', '#9f8b73', '#b9a68c'), M(gradient('#b58a52', '#d6ae6f', '#ecd093', '#f8e6b8'), 'skin'), M(gradient('#8a2f2a', '#b84a38', '#df7550', '#f5a878'), 'skin'), '#ffc933', spots=M(gradient('#2c2622', '#3d342d', '#50443a'), 'skin'), tailfin=M(gradient('#7a5a3c', '#a5764c', '#cf9c68'), 'skin'))
    loincloth(m, HEMP); block(m, 'body', (4.6, 5.6, 1), (2, 5, 3), LEATHER, name='pouch', edge=0)


@mob('Newt Spearfisher', arm_r=34, arm_l=20)
def _(m):
    newt(m, wet('#1f4d4a', '#2d6b62', '#42897a', '#62a692', '#8ac2ab'), M(gradient('#c9b27c', '#e6d3a0', '#f6ebc8'), 'skin'), M(gradient('#a83a5a', '#d35c74', '#f28c96', '#ffc0bd'), 'skin'), '#ffe24a', spots=M(gradient('#14383a', '#1d4a49', '#295e59'), 'skin'), tailfin=M(gradient('#2f7a6c', '#4da28c', '#82c9ad'), 'skin'))
    loincloth(m, M('#7c5a3a', 'cloth')); beads(m, '#f2e6c8', '#c9564a')
    # Spear of cave reed with a flaked stone head, two barbs and a feather.
    block(m, 'arm_r', (6, 6.4, -4), (1.2, 1.2, 26), REED, name='shaft', edge=0); block(m, 'arm_r', (6, 6.2, -16.4), (2, 1.8, 2), SINEW, name='binding', edge=0); block(m, 'arm_r', (6, 5.6, -19), (2.6, 2.8, 4), STONE, name='point', edge=0); block(m, 'arm_r', (6, 6.2, -22), (1.2, 1.6, 3), STONE.but(colors=[shift(c, .12) for c in STONE.ramp]), name='point', edge=0)
    for k in (1, -1): block(m, 'arm_r', (6 + 1.6 * k, 6.4, -17.4), (1, 1, 2), BONE, rot=(0, -22.5 * k, 0), name='barb', edge=0)
    block(m, 'body', (-2, 12, 4), (6, 7, 3), WICKER, rot=(0, 0, 12), name='creel'); block(m, 'body', (-3, 18.4, 4.4), (2, 4, 1), M('#7fb0c4', 'shell'), rot=(0, 0, 18), name='fish', edge=0)


@mob('Newt Mystic', arm_r=40, arm_l=26)
def _(m):
    newt(m, wet('#3a2f5c', '#54427a', '#71589a', '#9375b8', '#b79ad2'), M(gradient('#c9b8d8', '#e2d5ea', '#f5eefa'), 'skin'), M(gradient('#1f8f8a', '#37bdae', '#6fe6cc', '#c0fff0'), 'skin'), '#7dffe0', spots=M(gradient('#57d6c0', '#8af2dc', '#c5fff2'), 'smooth'), tailfin=M(gradient('#4a5fa5', '#6b8ccf', '#9fc0ec'), 'skin'))
    for c in [c for c in m.cubes if c.name == 'frill']: c.glow = 5
    mantle(m, M('#59703c', 'moss'), 4, 1.6, .7) if 'head' not in m.bones else None; loincloth(m, M('#59703c', 'moss')); beads(m, '#8affea', '#e9d48a', y=15)
    # Root staff that holds a drop of cave light.
    block(m, 'arm_r', (6, 6.4, -3), (1.4, 1.4, 24), DARKOAK, name='staff', edge=0)
    for y, z, h in ((8, -15.6, 4), (3.4, -15.6, 3)): block(m, 'arm_r', (6, y, z), (1.2, h, 1.4), DARKOAK, name='fork', edge=0)
    block(m, 'arm_r', (6, 5, -18.4), (4, 4, 4), M(['#4fe0c8', '#9afce6', '#eafffa'], 'crystal'), glow=13, name='orb', edge=0); m.loose('charm', (6, 6, -12), 'arm_r', (0, 0, 14)); m.plane('charm', (4.5, 1.4, -12), (3, 5), sprite("sss\n.b.\nbgb\n.b.\nf.f", dict(s='#8a6a44', b='#f2e6c8', g='#8affea', f='#c9564a')), name='charm')


@mob('Mossgill Newt')
def _(m):
    newt(m, wet('#33592a', '#4a7a36', '#669a48', '#8cba63', '#b5d688'), M(gradient('#d9b96a', '#efd78f', '#fbeebf'), 'skin'), M(gradient('#d0568a', '#ee86ac', '#ffb9cd', '#ffe3ea'), 'skin'), '#ff9d2e', spots=MOSS, tailfin=LEAF)
    shell(m, 'body', (-4.5, 7.6, -2.6), (9, 11, 6), MOSS, 3.2, 2.2, .45, .4, name='moss'); flower(m, 'hi_head', (-2.4, 23, -2.6), 'orchid', '#ff9ccb', yaw=30); tuft(m, 'hi_head', (1.6, 23, -1), GRASS, 5, 3)
    for x, z in ((2.4, 4), (-2.6, 4.4)): vines(m, 'body', LEAF, [(x, 17, z, 0)], 7, 3)


@mob('Rimegill Newt')
def _(m):
    newt(m, wet('#4d7fb0', '#6a9fcc', '#8fbfe2', '#b8dcf2', '#def2fc'), M(gradient('#c6d8ea', '#e2eef8', '#fbfeff'), 'skin'), M(gradient('#4f86d6', '#7db2f0', '#b4dcff', '#eafaff'), 'ice'), '#c9f7ff', spots=M(gradient('#3a639a', '#4a7ab2', '#5f92c8'), 'skin'), tailfin=ICE)
    icicles(m, 'arm_r', ICE, ((5, 9, 1, 3), (7, 10, 1, 4))); icicles(m, 'arm_l', ICE, ((-5, 9, 1, 4), (-7, 10, 1, 3))); crystals(m, 'body', (0, 15.6, 3.4), ICE, 3, 6, 2.4, glow=4, lean=(20, 0, 0)); shell(m, 'hi_head', (-5.5, 19, -7), (11, 4, 8), SNOW, 1.2, 1.2, .3, .3, name='rime')


@mob('Brinegill Newt')
def _(m):
    newt(m, wet('#8a7a1f', '#b09a2c', '#d2bd45', '#eadb70', '#f8f0a8'), M(gradient('#e2d8b0', '#f3ecd0', '#fffbea'), 'skin'), M(gradient('#8a3a1c', '#c25a28', '#ef8840', '#ffc078'), 'skin'), '#b7ff4a', spots=M(gradient('#3a3524', '#4d462c', '#645a36'), 'skin'), tailfin=M(gradient('#a0642c', '#cf8a3e', '#f0b763'), 'skin'))
    for x, y, z, s in ((-3, 18, 2, 3), (2.6, 17.6, 2.4, 4), (0, 14, 3.8, 3)): block(m, 'body', (x, y - 1, z), (s, 2, s), M(gradient('#8fbf2a', '#bfe84a', '#eaffa0'), 'smooth'), glow=7, name='gland', edge=0)
    loincloth(m, M('#5d5138', 'cloth'))


@mob('Gloomgill Newt')
def _(m):
    newt(m, wet('#12161f', '#1c2430', '#2a3645', '#3c4c5e', '#556a7c'), M(gradient('#2c4a58', '#3f6674', '#5a8894'), 'skin'), M(gradient('#12a5a8', '#2fd8d2', '#86fff0', '#e0fffb'), 'smooth'), '#8afff4', spots=M(gradient('#16797e', '#23a8a6', '#4fe0d4'), 'smooth'), tailfin=M(gradient('#145a66', '#1f8890', '#42c4c0'), 'skin'))
    for c in [c for c in m.cubes if c.name == 'frill']: c.glow = 9
    for x, y in ((-2.6, 13), (2.6, 13), (-1.6, 10), (1.6, 10)): block(m, 'body', (x, y, -2.9), (1.6, 1.6, .6), M(['#2fd8d2', '#b8fff6'], 'smooth'), glow=9, name='spot', edge=0)


@mob('Marsh Newt', arm_l=64)
def _(m):
    newt(m, wet('#3c4a26', '#546436', '#70804a', '#919e64', '#b4bd86'), M(gradient('#cf7a35', '#ee9c4e', '#ffc684'), 'skin'), M(gradient('#6a7a34', '#8fa24a', '#bccb74'), 'skin'), '#ffd94a', spots=M(gradient('#262f1a', '#333e22', '#444f2c'), 'skin'), tailfin=M(gradient('#5a6a30', '#7f9144', '#aebd68'), 'skin'))
    lily(m, 'hi_head', (0, 23.2, -2.6), 10) if False else None; block(m, 'hi_head', (-.6, 23, -2.6), (9, 1, 8), LEAF, rot=(0, 22.5, 0), name='lily', edge=0); flower(m, 'hi_head', (2, 24, -2), 'daisy', '#f6f0ff', yaw=45)
    n = m.loose('lantern', (-6, 7, -1.4), 'arm_l', (8, 0, 8), rot=(-64, 0, 0)); block(m, n, (-6, 1.6, -1.4), (3.4, 4, 3.4), M(['#9ad24a', '#d8ff7a', '#f8ffd0'], 'smooth'), glow=12, name='jar', edge=0); block(m, n, (-6, 5.4, -1.4), (2.6, 1.2, 2.6), OAK, name='cork', edge=0)


# ------------------------------------------------------------ Tortoises
@mob('Mossback Tortoise')
def _(m):
    tortoise(m, M(gradient('#4a3a22', '#66512e', '#85693c', '#a68850', '#c7aa70'), 'shell'), '#3a2c1a', M('#7d8a4a'), M('#d9c38a', 'plank'))
    for at, s in (((0, 8.6, 0), (15.6, 1.2, 16.6)), ((0, 12.6, 0), (10.8, 1.2, 11.8))): shell(m, 'body', (at[0] - s[0] / 2, at[1] - 1, at[2] - s[2] / 2), (round(s[0]), 2, round(s[2])), MOSS, 1.2, 1., .2, .4, top=False, name='moss')
    block(m, 'body', (0, 14.6, 0), (9, 1, 10), MOSS, name='moss'); tuft(m, 'body', (3, 15.4, 2), GRASS, 6, 5); flower(m, 'body', (-2.4, 15.4, -2), 'orchid', '#f49ac0'); toadstool(m, 'body', (2, 15.4, -3), M('#c9503a', 'smooth'), MUSHSTEM); vines(m, 'body', LEAF, [(9.2, 9, 3, 90), (-9.2, 9, -3, 90)], 6, 5)


@mob('Frostshell Tortoise')
def _(m):
    tortoise(m, M(gradient('#3f6ea8', '#5a90c8', '#82b4e0', '#b0d8f2', '#dff4fd'), 'ice'), '#2f5488', M('#8fa6b8'), M('#dbe7ee', 'plank'), eye='#16303f', claws=GREYBONE)
    crystals(m, 'body', (0, 14, 1), ICE, 5, 9, 3.4, glow=5); crystals(m, 'body', (-5, 11, -4), ICE, 3, 5, 2, glow=5, lean=(-10, 0, 20)); crystals(m, 'body', (5, 11, 4), ICE, 3, 5, 2, glow=5, lean=(10, 0, -20))
    shell(m, 'body', (-7.5, 9, -8), (15, 4, 16), SNOW, 1, 1.2, .3, .3, name='snow'); icicles(m, 'body', ICE, tuple((x, 4.6, z, 3) for x, z in ((9, -4), (9, 2), (-9, 0), (-9, 6), (3, 10))))


@mob('Geode Tortoise')
def _(m):
    tortoise(m, M(gradient('#3b3a45', '#4f4d5b', '#686574', '#85818f', '#a5a1ac'), 'stone'), '#2a2833', M('#7a7484'), CALCITE, eye='#ffd5ff', claws=CALCITE)
    for x, y, z, r in ((0, 14.6, 0, 0), (-5.4, 11.4, 3, 24), (5.4, 11.4, -3, -24)): block(m, 'body', (x, y - 2, z), (6, 2, 6), CALCITE, rot=(0, 0, r), name='rind'); crystals(m, 'body', (x, y - .6, z), AMETHYST, 4, 6, 2, glow=8, lean=(0, 0, r))


@mob('Boulderback Tortoise')
def _(m):
    tortoise(m, M(gradient('#4b4b4d', '#626264', '#7d7d7e', '#989896', '#b3b2ad'), 'stone'), '#37373b', M('#8c7a5e'), M('#b9a582', 'plank'))
    for x, y, z, s, r in ((-3, 14, 2, (7, 5, 7), 14), (4, 14.4, -2, (5, 4, 6), -18), (-6.6, 10.6, -4, (4, 4, 6), 8), (6.4, 10.4, 5, (5, 4, 5), 22)): block(m, 'body', (x, y, z), s, STONE, rot=(0, r, r / 3), name='boulder')
    ore(m, ('boulder',), M(gradient('#8a5a2c', '#c98a4a', '#f0c08a', '#ffe6c0'), 'smooth'), 2)


# ------------------------------------------------------------ Golems
@mob('Boulder Golem')
def _(m):
    golem(m, M(gradient('#5a5f66', '#747a81', '#8f959b', '#abb0b4', '#c8cbcc'), 'stone', 1.2), M(gradient('#3f444c', '#545a62', '#6b7178', '#858b90'), 'stone', 1.1), '#8fe4ff')
    for bone, at, s in (('body', (0, 17, 0), (18, 11, 12)),): shell(m, bone, (at[0] - s[0] / 2, at[1], at[2] - s[2] / 2), s, LICHEN, 2, 2.4, .3, .4, name='lichen')
    tuft(m, 'body', (-5, 30.4, 2), GRASS, 6, 4); tuft(m, 'arm_r', (11, 27, 0), GRASS, 5, 4); flower(m, 'body', (-1, 30.4, 4), 'bulb', '#e9f4ff')


@mob('Crystal Golem')
def _(m):
    golem(m, CALCITE, M(gradient('#33303c', '#464250', '#5c5766', '#757080'), 'stone'), '#ff9cf4', stature='lanky')
    crystals(m, 'body', m.on('body', (-4, 28, 3)), AMETHYST, 5, 10, 3.4, glow=9, lean=(16, 0, 14)); crystals(m, 'arm_r', m.on('arm_r', (12, 26, 0)), AMETHYST, 4, 8, 2.6, glow=9, lean=(0, 0, -20)); crystals(m, 'arm_l', m.on('arm_l', (-12, 26, 0)), AMETHYST, 3, 6, 2, glow=9, lean=(0, 0, 20)); crystals(m, 'fist_r', m.on('fist_r', (16, 8, 0)), AMETHYST, 3, 5, 1.6, glow=9, lean=(0, 0, -70))


@mob('Magma Golem')
def _(m):
    golem(m, BASALT, SOOT, '#fff0a0', stature='heaped'); lava_cracks(m, ('chest', 'forearm', 'fist', 'shoulder', 'foot', 'hump'))
    for bone, at, s in (('body', (4, 28, 2), (6, 3, 6)), ('arm_r', (12, 27, 0), (5, 2, 5)), ('arm_l', (-12, 27, 0), (4, 2, 4))): at = m.on(bone, at); block(m, bone, at, s, BASALT, name='vent'); block(m, bone, (at[0], at[1] + s[1] - .6, at[2]), (s[0] - 2, 1, s[2] - 2), M(EMBER, 'smooth'), glow=15, name='lava', edge=0)


@mob('Cave Golem')
def _(m):
    golem(m, M(gradient('#4a4a50', '#5f5f64', '#77777a', '#919191', '#aeadab'), 'rough'), DEEPSLATE, '#ffd24a', stature='squat'); ore(m, ('chest', 'shoulder', 'forearm', 'hump', 'slab'), M(gradient('#a8741c', '#dba22e', '#ffd75a', '#fff6bb'), 'smooth'), 3)
    x, y, z = m.on('body', (8.4, 24, -6.8)); n = m.loose('lantern', (x, y, z), 'body', (9, 0, 7)); block(m, n, (x, y - 3, z), (1, 4, 1), DARKIRON, name='chain', edge=0); block(m, n, (x, y - 8, z), (4, 5, 4), M(LAMP, 'smooth'), glow=14, name='lamp', edge=0); block(m, n, (x, y - 3.4, z), (5, 1, 5), DARKIRON, name='lid', edge=0); block(m, n, (x, y - 8.6, z), (5, 1, 5), DARKIRON, name='lid', edge=0)


# ------------------------------------------------------------ Sporelings
@mob('Redcap Sporeling')
def _(m):
    sporeling(m, M(gradient('#7a1c1c', '#a82a24', '#cf4030', '#ea6446', '#f89070'), 'smooth', 1.2), GILL, MUSHSTEM, '#fdf2dc', skirt=M('#efe4cc', 'cloth'))


@mob('Glowcap Sporeling')
def _(m):
    sporeling(m, M(gradient('#123a5c', '#1a5a80', '#2584a4', '#42b4c4', '#86e4de'), 'smooth', 1.2), M(gradient('#2fb8c0', '#6ff0e4', '#d0fff6'), 'smooth'), M(gradient('#5a7a8c', '#7e9fac', '#a8c6cc', '#d4e8e8'), 'bone'), '#c8fff4', glow='#b8fff4')
    for c in m.cubes:
        if c.name == 'gills': c.glow = 11


@mob('Puffcap Sporeling')
def _(m):
    sporeling(m, M(gradient('#6a4a2c', '#8a6440', '#ac8458', '#cba878', '#e6cb9e'), 'smooth', 1.2), M('#b59a74', 'plank'), M('#e2d6bd', 'bone'), '#f7ead0', skirt=MOSS)
    tuft(m, 'hi_head', (3, 18, 3), GRASS, 5, 4); toadstool(m, 'hi_head', (-4.6, 16, -4.6), M('#c9503a', 'smooth'), MUSHSTEM, 3, 2)
