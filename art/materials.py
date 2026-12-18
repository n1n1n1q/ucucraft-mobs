"""Mob drop materials for UcucraftItems (docs/DROPS.md): habitat, cave and event materials, creature parts,
elemental essences and sea trophies.

Registered into items.ITEMS, so `python art/items.py <pack>` exports them with the rest. Every one is a small
prop shown like the weather gems: a lump, a crystal, a hide, a feather, a fang or a stoppered vial.
"""
import math

from items import item, root, GLASS  # noqa: F401
from kit import *  # noqa: F401,F403


def g(*colors):
    return gradient(*colors)


WAX = M(g('#a8741c', '#c98f26', '#e3ad3c', '#f2c85e', '#fbe39a'), 'smooth')
GALL = M(g('#5b3a1f', '#7a5230', '#9a6c40', '#b88a56', '#d2a874'), 'rough')
TERRA = M(g('#7a3b22', '#97502f', '#b0663c', '#c77f4f', '#dc9a68'), 'stone')
TAR = M(g('#0d0b0a', '#1a1613', '#2a231d', '#3d3329', '#5a4b3b'), 'smooth', 1.4)
VANE = M(g('#8c949c', '#a9b2ba', '#c5ccd2', '#dfe4e8', '#f4f7f9'), 'fur')
PEAT = M(g('#1f150e', '#2e2016', '#3f2d1f', '#52402c', '#6a553b'), 'rough', accent=M('#7d6a3c', 'fur'), density=.18, size=1.2)
RIME = M(g('#5d8fc8', '#7fb0e0', '#a6cff2', '#cde7fb', '#f0faff'), 'crystal', 1.2)
PITCH = M(g('#3a1a06', '#5e2c0a', '#86440f', '#ad6418', '#d08a2a'), 'smooth', 1.3)
IVORY = M(g('#b9ab88', '#cdc1a0', '#ddd4b8', '#ebe5cf', '#f7f3e5'), 'bone')
OCHRE = M(g('#7d2f14', '#a3461c', '#c46226', '#dc8236', '#efa956'), 'stone')
SILK = M(g('#c9c2ad', '#dad4c1', '#e8e3d4', '#f2efe5', '#fbfaf5'), 'web')
AMETHYST = M(g('#4a2f7a', '#6b469f', '#9468c6', '#c19ae6', '#ecd6ff'), 'crystal', 1.2)
SALTPETER = M(g('#b8b4aa', '#cfccc4', '#e2e0da', '#f0efeb', '#fcfcfa'), 'crystal')
PEARL = M(g('#c9bfa6', '#ddd4be', '#ece6d6', '#f6f2e8', '#fffdf8'), 'smooth')
SPORE = ['#3fbf9a', '#7af0c4', '#d8fff0']
SULFUR = M(g('#9a8a12', '#bfae1c', '#dccb2e', '#efe259', '#fbf39a'), 'crystal', 1.2)
ICHOR = ['#03161b', '#0a3f47', '#27c9c4']
GARNET = M(g('#3d0612', '#62091d', '#8f1229', '#bd2a3f', '#e8616e'), 'crystal', 1.2)
SEAGLASS = M(g('#3f8f86', '#5aaba0', '#7dc6ba', '#a6ddd2', '#d2f2ec'), 'smooth')
SUNSALT = M(g('#c9b27a', '#ddc996', '#ece0b6', '#f6efd6', '#fffbef'), 'crystal')
QUARTZ = M(g('#a9a39b', '#c4bfb8', '#dbd8d2', '#ecebe7', '#fbfaf8'), 'crystal')
SALAMANDER = M(g('#8a2f12', '#b4481c', '#d86a2a', '#f08f3e', '#fbb86a'), 'scale', accent=M('#2a1a12'), density=.10, size=1.4)
NEWT = M(g('#2f4a24', '#46652f', '#5f823b', '#7c9e4c', '#a0bd6a'), 'skin', accent=M('#e0a02c'), density=.08, size=1.2)
GOLEMSTONE = M(g('#3e3d44', '#55545c', '#6d6c74', '#86858c', '#a3a2a8'), 'stone')
CORE = ['#c2410c', '#fb923c', '#ffe3a3']
SAC = M(g('#6b4a5f', '#87607a', '#a37a94', '#bf97ae', '#dbb8cb'), 'skin', accent=M('#e8e0b8'), density=.14, size=1)
FANG = M(g('#3b4a1c', '#55682a', '#71873a', '#90a552', '#b3c477'), 'bone')
CHITIN = M(g('#3a2412', '#52341b', '#6c4625', '#875b31', '#a57643'), 'shell', 1.2)
PLATE = M(g('#7a5a32', '#95713f', '#b08b52', '#c8a66b', '#e0c48c'), 'scale')
STINGER = M(g('#141210', '#24201b', '#3a332a', '#5a5040', '#7d715a'), 'smooth', 1.3)
WASPBAND = M(g('#9c6a0a', '#c48a12', '#e0aa22', '#f2c84a', '#fbe38a'), 'smooth')
IMPHORN = M(g('#2a0a0a', '#45120f', '#661c15', '#8a2a1c', '#b04028'), 'bone')
PLUME = M(g('#4a3220', '#634530', '#7f5b3f', '#9c7652', '#bc976c'), 'fur', accent=M('#e8dcc4', 'fur'), density=.2, size=1.1)
GOLDRIM = M(g('#8a6414', '#b3841c', '#d9a62c', '#efc650', '#fbe48e'), 'metal')
RIBBON = M('#a23b35', 'cloth')
TOOTH = M(g('#b4aa92', '#cbc3ad', '#ddd7c5', '#ece8db', '#f9f7f0'), 'bone')
AMBERGRIS = M(g('#6b665c', '#837e72', '#9c978a', '#b5b1a4', '#cfccc1'), 'stone', accent=M('#d9cfa6'), density=.16, size=1.3)
SERPENT = M(g('#0f4a4a', '#16686a', '#22888a', '#38a8a3', '#d9b04a'), 'scale', 1.2)
CORK = M('#8a6a44', 'bark')


def curve(m, b, mat, start, segments, bend, size, taper=.85, name='seg', glow=0):
    """A horn, tusk or fang: blocks chained along an arc in the XY plane, thinning as they go."""
    x, y, z = start
    angle = 0.
    w, h, d = size
    for i in range(segments):
        block(m, b, (x, y, z), (w, h, d), mat, rot=(0, 0, -angle), origin=(x, y, z), name=name, edge=0,
              glow=glow if i == segments - 1 else 0)
        x += math.sin(math.radians(angle)) * h * .9
        y += math.cos(math.radians(angle)) * h * .9
        angle += bend
        w, d = max(.6, w * taper), max(.6, d * taper)


def vial(m, liquid, glow):
    """A stoppered glass vial with a glowing fill, for the essences and sculk ichor."""
    b = root(m)
    block(m, b, (0, 0, 0), (4, 5, 4), M(liquid, 'smooth', 1.2), name='fill', glow=glow, edge=0)
    block(m, b, (-1.3, 1, -2.05), (.6, 3, .2), M('#ffffff', 'smooth'), name='glint', edge=0)
    block(m, b, (0, 5, 0), (4.4, 1, 4.4), GLASS, name='shoulder', edge=0)
    block(m, b, (0, 6, 0), (2, 2, 2), GLASS, name='neck', edge=0)
    block(m, b, (0, 8, 0), (2.4, 1.4, 2.4), CORK, name='cork')


def hide(m, mat, edge_mat=None):
    """A folded hide: two stacked sheets with a turned-up corner."""
    b = root(m)
    block(m, b, (0, 0, 0), (10, 1, 8), mat, name='sheet')
    block(m, b, (.4, 1, -.4), (9, 1, 7), mat, name='sheet')
    block(m, b, (3.6, 1.6, 2.6), (3, 1, 3), edge_mat or mat, rot=(0, 0, -35), origin=(3.6, 1.6, 2.6), name='corner')


def feather(m, vane, shaft, tip=None, glow=0, length=13):
    b = root(m)
    lean = (0, 0, -18)
    block(m, b, (0, 0, 0), (.6, length, .6), shaft, rot=lean, origin=(0, 0, 0), name='shaft', edge=0)
    for i in range(5):
        y = 3 + i * (length - 4) / 5
        w = 4.4 - abs(i - 2) * .7
        block(m, b, (.3, y, 0), (w, 2.4, .5), vane, rot=lean, origin=(0, 0, 0), name='vane', edge=0)
    if tip:
        block(m, b, (0, length - 1, 0), (2, 2, .5), tip, rot=lean, origin=(0, 0, 0), name='tip', glow=glow, edge=0)


# ------------------------------------------------------------------ habitat materials
@item('beeswax', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (8, 3, 6), WAX, name='cake')
    block(m, b, (.4, 3, -.2), (6.4, 1, 4.6), WAX.but(colors=g('#d9a23a', '#ecc25a', '#f7da86', '#fff0bf')), name='top')
    block(m, b, (3.4, 1.2, -3), (1, 2, 1), WAX, name='drip', edge=0)


@item('oak_gall', 'gem')
def _(m):
    b = root(m)
    for size in ((6, 5, 6), (5, 6, 5), (7, 3, 4)):
        block(m, b, (0, (6 - size[1]) / 2, 0), size, GALL, name='gall')
    for x, y in ((-2, 3), (1, 4.6), (2.4, 2)):
        block(m, b, (x, y, -3.1), (1, 1, .4), M('#2a1a0e'), name='hole', edge=0)
    block(m, b, (0, 6, 0), (.6, 3, .6), OAK, rot=(0, 0, 20), origin=(0, 6, 0), name='twig', edge=0)


@item('birch_tar', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (6, 5, 6), TERRA, name='pot')
    block(m, b, (0, 5, 0), (5, 1, 5), TERRA, name='rim')
    block(m, b, (0, 5.2, 0), (4, 1, 4), TAR, name='tar', edge=0)
    block(m, b, (2.6, 3.4, -2.8), (1, 2.4, .6), TAR, name='drip', edge=0)


@item('gale_feather', 'gem')
def _(m):
    feather(m, VANE, M('#e8eef2', 'smooth'), M(['#7fe3ff', '#d8f8ff'], 'smooth'), glow=8)


@item('peat_brick', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (9, 3.4, 5), PEAT, name='brick')
    block(m, b, (1, 3.4, .4), (7, 1, 3.6), PEAT, name='brick')


@item('rime_crystal', 'gem')
def _(m):
    crystals(m, root(m), (0, 0, 0), RIME, count=4, size=8, spread=1.8, glow=4, thick=2)


@item('pine_pitch', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (6, 4, 5), PITCH, name='lump', glow=2)
    block(m, b, (-.6, 4, .2), (4, 2.4, 3.4), PITCH, name='lump', glow=2)
    block(m, b, (-2.4, 1, -2.6), (1, 2.6, 1), PITCH, name='drip', glow=2, edge=0)
    block(m, b, (2, 6, 0), (.6, 4, .6), SPRUCE, rot=(0, 0, -40), origin=(2, 6, 0), name='splinter', edge=0)


@item('tusk_ivory', 'gem')
def _(m):
    curve(m, root(m), IVORY, (-3, 0, 0), 6, 14, (3, 2.6, 3), taper=.86, name='tusk')


@item('ochre', 'gem')
def _(m):
    b = root(m)
    block(m, b, (-1, 0, 0), (6, 4, 5), OCHRE, name='chunk')
    block(m, b, (-.4, 4, .2), (4, 2, 3.4), OCHRE, name='chunk')
    block(m, b, (3.4, 0, 1), (3, 1, 3), OCHRE.but(kind='sand'), name='powder', edge=0)


@item('silk_cocoon', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 1, 0), (4, 8, 4), SILK, name='cocoon')
    block(m, b, (0, 0, 0), (3, 10, 3), SILK, name='cocoon')
    block(m, b, (0, 10, 0), (.4, 3, .4), SILK, name='thread', edge=0)


@item('brass_fitting', 'gem')
def _(m):
    b = root(m)
    for x, z, w, d in ((0, -3, 8, 2), (0, 3, 8, 2), (-3, 0, 2, 4), (3, 0, 2, 4)):
        block(m, b, (x, 0, z), (w, 2.4, d), BRASS, name='flange')
    for x, z in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        block(m, b, (x, 2.4, z), (1.2, .8, 1.2), DARKIRON, name='bolt', edge=0)


@item('geode_core', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (8, 3, 8), STONE, name='shell')
    for x, z, w, d in ((0, -3.4, 8, 1.2), (0, 3.4, 8, 1.2), (-3.4, 0, 1.2, 8), (3.4, 0, 1.2, 8)):
        block(m, b, (x, 3, z), (w, 2, d), STONE, name='wall')
    crystals(m, b, (0, 3, 0), AMETHYST, count=4, size=5, spread=1.6, glow=6, thick=2)


# ------------------------------------------------------------------ cave materials
@item('saltpeter', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (8, 3, 6), DARKSTONE, name='rock')
    crystals(m, b, (0, 3, 0), SALTPETER, count=5, size=4, spread=2.2, thick=1)


@item('cave_pearl', 'gem')
def _(m):
    b = root(m)
    for size in ((5, 3, 5), (4, 5, 4), (3, 6, 3)):
        block(m, b, (0, (6 - size[1]) / 2, 0), size, PEARL, name='pearl', edge=0)
    block(m, b, (-1, 4.6, -2.2), (1, 1, .4), M('#ffffff', 'smooth'), name='sheen', glow=6, edge=0)


@item('lumen_spores', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (7, 1.6, 6), DARKSTONE, name='rock')
    for x, y, z, s in ((-2, 1.6, -1, 1.6), (1.6, 1.6, 1.4, 1.4), (.4, 1.6, -1.8, 1.2), (2.4, 1.6, -1, 1), (-1, 1.6, 1.8, 1.2),
                       (-.6, 4.4, 0, 1), (1.2, 6, .6, .8), (-1.8, 5.4, -.6, .8)):
        block(m, b, (x, y, z), (s, s, s), M(SPORE, 'smooth'), name='spore', glow=12, edge=0)


@item('sulfur', 'gem')
def _(m):
    crystals(m, root(m), (0, 0, 0), SULFUR, count=5, size=6, spread=2, glow=2, thick=2)


@item('sculk_ichor', 'gem')
def _(m):
    vial(m, ICHOR, 12)


# ------------------------------------------------------------------ event materials
@item('blood_garnet', 'gem')
def _(m):
    crystals(m, root(m), (0, 0, 0), GARNET, count=3, size=7, spread=1.8, glow=5, thick=2, lean=(0, 0, 8))


@item('sea_glass', 'gem')
def _(m):
    b = root(m)
    block(m, b, (-1.4, 0, 0), (5, 2.4, 4), SEAGLASS, name='pebble', edge=0)
    block(m, b, (2, 0, 1.4), (3.4, 2.2, 3), SEAGLASS.but(colors=g('#4a7f99', '#6a9fb8', '#92c0d4', '#c4e0ec')), name='pebble', edge=0)
    block(m, b, (.4, 2.4, -.4), (3, 2, 2.6), SEAGLASS, rot=(0, 25, 0), origin=(.4, 2.4, -.4), name='pebble', edge=0)


@item('sun_salt', 'gem')
def _(m):
    b = root(m)
    for x, y, z, s in ((0, 0, 0, 3), (2.6, 0, 1, 2.4), (-2.4, 0, .6, 2.6), (.6, 3, .2, 2.2), (-1, 0, -2.4, 2), (1.4, 2.4, -1.6, 1.6)):
        block(m, b, (x, y, z), (s, s, s), SUNSALT, rot=(0, (x * 37) % 45, 0), origin=(x, y, z), name='cube', edge=0)


@item('fault_crystal', 'gem')
def _(m):
    b = root(m)
    crystals(m, b, (0, 0, 0), QUARTZ, count=3, size=8, spread=1.6, thick=2)
    block(m, b, (0, 1, -1.05), (.4, 6, .2), M('#3a2f28'), rot=(0, 0, 12), origin=(0, 1, -1), name='fault', edge=0)


# ------------------------------------------------------------------ creature parts
@item('salamander_skin', 'gem')
def _(m):
    hide(m, SALAMANDER)


@item('newt_hide', 'gem')
def _(m):
    hide(m, NEWT)


@item('golem_core', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (7, 7, 7), GOLEMSTONE, name='core')
    for x, y, z, w, h, d in ((0, 3, -3.55, 5, 1, .2), (0, 1, -3.55, 1, 5, .2), (-3.55, 3, 0, .2, 1, 5), (0, 7.05, 0, 5, .2, 1)):
        block(m, b, (x, y, z), (w, h, d), M(CORE, 'smooth'), name='seam', glow=11, edge=0)


@item('spore_sac', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (6, 5, 6), SAC, name='sac')
    block(m, b, (0, 5, 0), (4, 2, 4), SAC, name='sac')
    block(m, b, (0, 7, 0), (1.6, 1.4, 1.6), M('#6b5a3a', 'bark'), name='stem')


@item('vine_fang', 'gem')
def _(m):
    curve(m, root(m), FANG, (-2, 0, 0), 5, 16, (2.4, 3, 2.4), taper=.78, name='fang')


@item('antlion_mandible', 'gem')
def _(m):
    b = root(m)
    curve(m, b, CHITIN, (-3, 0, 0), 5, 20, (3, 2.6, 2), taper=.8, name='jaw')
    for i in range(3):
        block(m, b, (-1 + i * 1.6, 4 + i * 1.2, 0), (.8, 1.4, .8), TOOTH, rot=(0, 0, 60), origin=(-1 + i * 1.6, 4 + i * 1.2, 0), name='tooth', edge=0)


@item('borer_plate', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (9, 1.6, 8), PLATE, name='plate')
    for z in (-2.4, 0, 2.4):
        block(m, b, (0, 1.6, z), (8, 1, 1.2), PLATE.but(colors=g('#5e4426', '#7a5a32', '#95713f')), name='ridge', edge=0)


@item('wasp_stinger', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (3, 2, 3), WASPBAND, name='base')
    block(m, b, (0, 2, 0), (2.4, 2, 2.4), STINGER, name='band')
    block(m, b, (0, 4, 0), (1.6, 3, 1.6), WASPBAND, name='band')
    block(m, b, (0, 7, 0), (1, 4, 1), STINGER, name='point', edge=0)
    block(m, b, (0, 11, 0), (.4, 1.4, .4), STINGER, name='tip', edge=0)


@item('imp_horn', 'gem')
def _(m):
    curve(m, root(m), IMPHORN, (-2, 0, 0), 6, 15, (3, 2.2, 3), taper=.8, name='horn', glow=10)


@item('harpy_plume', 'gem')
def _(m):
    feather(m, PLUME, M('#3a2a1c', 'smooth'), length=15)


# ------------------------------------------------------------------ elemental essences
@item('gale_essence', 'gem')
def _(m):
    vial(m, ['#7fd8e8', '#c8f6ff', '#ffffff'], 10)


@item('frost_essence', 'gem')
def _(m):
    vial(m, ['#3f7fd0', '#8cc8f5', '#e6f6ff'], 9)


@item('flame_essence', 'gem')
def _(m):
    vial(m, ['#c2410c', '#ff8a2a', '#ffe08a'], 13)


@item('tide_essence', 'gem')
def _(m):
    vial(m, ['#0f5a7a', '#1fa3b8', '#9ff0e8'], 9)


@item('bloom_essence', 'gem')
def _(m):
    vial(m, ['#b8407a', '#f08ab8', '#ffe0ef'], 9)


# ------------------------------------------------------------------ champion and sea trophies
@item('herald_sigil', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 4, 0), (7, 7, 1.2), GOLDRIM, name='disc')
    block(m, b, (0, 5.4, -.7), (3, 3, .4), RIBBON, name='crest', edge=0)
    block(m, b, (-1.4, 0, 0), (1.6, 4.4, .6), RIBBON, rot=(0, 0, 12), origin=(-1.4, 4, 0), name='tail')
    block(m, b, (1.4, 0, 0), (1.6, 4.4, .6), RIBBON, rot=(0, 0, -12), origin=(1.4, 4, 0), name='tail')


@item('shark_tooth', 'gem')
def _(m):
    b = root(m)
    for i, (w, h) in enumerate(((6, 2), (4.6, 2), (3.2, 2), (2, 2), (.8, 1.6))):
        block(m, b, (0, i * 2, 0), (w, h, 1.6), TOOTH, name='tooth', edge=0)
    block(m, b, (0, -1.4, 0), (6.4, 1.4, 2), M('#c9a37a', 'bone'), name='root')


@item('ambergris', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (8, 4, 6), AMBERGRIS, name='lump')
    block(m, b, (-1, 4, .4), (5, 2.4, 4), AMBERGRIS, name='lump')
    block(m, b, (2.4, 3.2, -1), (2.4, 2, 2.4), AMBERGRIS, rot=(0, 30, 15), origin=(2.4, 3.2, -1), name='lump')


@item('serpent_scale', 'gem')
def _(m):
    b = root(m)
    block(m, b, (0, 0, 0), (8, 9, 1.4), SERPENT, rot=(-12, 0, 0), origin=(0, 0, 0), name='scale')
    block(m, b, (0, 8.6, -1.9), (5, 2, 1.4), SERPENT, rot=(-12, 0, 0), origin=(0, 0, 0), name='scale')
    block(m, b, (0, 2, -.9), (.6, 7, .4), M('#e6c25a', 'metal'), rot=(-12, 0, 0), origin=(0, 0, 0), name='keel', edge=0, glow=3)
