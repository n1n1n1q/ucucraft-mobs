"""Creatures that are not a vanilla mob in disguise: mimics, snapping plants, antlions, borers, wasps, imps, harpies and skulls."""
from beasts2 import *
from mobs_b import DEEPICE, KELP, lava_cracks
from mobs_c import AMETHYST, HULL, SMOOTHB
from mobs_g import EMBER, GLOWB
from mobs_i import SOOT


# ------------------------------------------------------------ Mimics
@mob('Hungry Chest')
def _(m):
    mimic(m, M(gradient('#5a3a1c', '#7c5328', '#a06f38', '#be8d4e', '#d8ac6c'), 'plank'), DARKIRON)


@mob('Frozen Strongbox')
def _(m):
    mimic(m, M(gradient('#4a5f7c', '#637c9c', '#829cba', '#a6bed4', '#cadcea'), 'plank'), IRON, eye='#7fe8ff', lock=ICE, tooth=ICE, tongue=M(gradient('#3a5a9c', '#5a82c4', '#86b0e4', '#bcdcf8'), 'skin'))
    shell(m, 'hi_head', (-7, 9, -7), (14, 5, 14), SNOW, 1.4, 1.4, .4, .4, name='snow'); icicles(m, 'hi_head', ICE, ((-6, 9.6, -7.6, 4), (-3.6, 9.6, -7.6, 2), (6, 9.6, -7.6, 3), (7.6, 9.6, 0, 4), (-7.6, 9.6, 2, 3)))


@mob('Sunken Coffer')
def _(m):
    mimic(m, M(gradient('#2c3a36', '#3e524a', '#557062', '#718d78', '#95ad92'), 'plank'), PATINA, eye='#8affd0', lock=BRASS)
    barnacles(m, 'body', ((5.4, 3, -7.4), (-4.6, 5, -7.4), (7.4, 4, 2), (-7.4, 2, -3))); coral(m, 'hi_head', (3.4, 14, 2), 'fan', '#f2758c') if 'fan' in CORALS else None; vines(m, 'hi_head', KELP, [(-5, 12, -7.6, 0), (7.6, 12, 4, 90)], 9, 3)


@mob('Grave Coffer')
def _(m):
    mimic(m, SOOT.but(kind='plank'), M(gradient('#5a1c22', '#822a30', '#ad3c3e', '#d25a52'), 'metal'), eye='#ff5a3a', lock=OLDBONE)
    block(m, 'hi_head', (0, 11, -7.6), (4, 3.4, 1), OLDBONE, name='skull', edge=0); m.plane('hi_head', (-2, 11, -8.16), (4, 3), sprite("....\nk..k\n.kk.", dict(k='#17121c')), name='skull')


# ------------------------------------------------------------ Snapping plants
@mob('Snapjaw Vine')
def _(m):
    snapper(m, M(gradient('#2f5a1f', '#447a2c', '#5f9c3c', '#86bd56', '#b6da80'), 'skin'), M(gradient('#8a1f3c', '#b93454', '#df5a74', '#f78f9c', '#ffd0c8'), 'skin'), M('#55803a', 'plank'), LEAF, M('#f2e8b8', 'bone'), eye='#ffe24a')


@mob('Glowmaw Lily')
def _(m):
    snapper(m, M(gradient('#8a3a6c', '#b4568c', '#d67fae', '#f0abc9', '#ffd6e4'), 'skin'), M(gradient('#c4641c', '#ee902c', '#ffbb4c', '#ffe08a', '#fff6c8'), 'smooth'), M('#4f7a36', 'plank'), M('#6a9a3c', 'leaf'), M('#ffe9b0', 'bone'), petals=M(gradient('#c2568e', '#e07fb0', '#f6adcd', '#ffdcea'), 'leaf'))
    for x, z in ((-3, -8), (0, -5), (3, -8), (-2, -2), (2.6, -2)): block(m, 'jaw', (x, 25.8, z), (1.6, 1, 1.6), M(GLOWB, 'smooth'), glow=13, name='nectar', edge=0)


@mob('Bloodthorn')
def _(m):
    snapper(m, M(gradient('#3a0f18', '#571822', '#7a2430', '#a03842', '#c65a5c'), 'skin'), M(gradient('#16080c', '#2a0e14', '#4a1820', '#8a2a34', '#e05a50'), 'skin'), M('#3f2226', 'bark'), M(gradient('#2a1016', '#431a20', '#5f262c', '#843a3c'), 'leaf'), OLDBONE, eye='#ff6a3a', petals=M(gradient('#4a0f18', '#701a24', '#982a32', '#c04a48'), 'leaf'))


# ------------------------------------------------------------ Antlions
@mob('Pitjaw Antlion')
def _(m):
    antlion(m, M(gradient('#8a6330', '#ab7f42', '#c99e5a', '#e2bf7e', '#f3dda8'), 'shell'), M('#d9bf8c'), M(gradient('#6a4422', '#8a5c30', '#ab7a46'), 'shell'), M(gradient('#4a2a18', '#6a3f22', '#8f5a30', '#b87f48'), 'bone'), bands=M(gradient('#5f3a1c', '#7c4f28', '#9a6a3a'), 'shell'))


@mob('Glass Antlion')
def _(m):
    glass = M(gradient('#3f8f96', '#63b4b6', '#93d6d2', '#c8f2ea', '#f2fffa'), 'crystal')
    antlion(m, M(gradient('#a0683a', '#c28a50', '#dcab6c', '#f0cd92', '#fbe8bc'), 'shell'), M('#f2dcae'), M(gradient('#7c5030', '#9f6c42', '#c08c5a'), 'shell'), glass, eye='#8affe8', bands=glass)
    crystals(m, 'rear', (0, 11.6, 9), glass, 4, 6, 2.6, glow=4)


@mob('Faultline Antlion')
def _(m):
    antlion(m, M(gradient('#3a3230', '#504643', '#6a5f59', '#887c72', '#a89c8e'), 'stone'), M('#7a6652'), M(gradient('#2c2624', '#413836', '#5a4f4a'), 'stone'), BASALT, eye='#ffb13d', bands=M(gradient('#231e1d', '#342d2b', '#4a413e'), 'stone')); lava_cracks(m, ('abdomen', 'thorax'))


# ------------------------------------------------------------ Borers
@mob('Dune Borer')
def _(m):
    borer(m, M(gradient('#8a6238', '#ab8049', '#c99f62', '#e0be86', '#f0d9ae'), 'skin', 1.2), M(gradient('#6a4526', '#875c34', '#a67846', '#c2965e'), 'shell'), M('#ecd6a8'), GUM, BONE)


# ------------------------------------------------------------ Wasps
GLASSY = M(gradient('#a9c4cc', '#c8dde2', '#e0eff2', '#f5fcfd'), 'smooth')


@mob('Amber Wasp')
def _(m):
    wasp(m, M(gradient('#7a4a18', '#a56a24', '#cf9036', '#ecb654', '#fbd98a'), 'fur'), M(gradient('#c97c14', '#eda224', '#ffc849', '#ffe68a'), 'smooth'), M(gradient('#1c1413', '#2b201d', '#3e2f2a', '#544139'), 'smooth'), GLASSY, eye='#5a1c14')


@mob('Orchid Hornet')
def _(m):
    wasp(m, M(gradient('#1f5a3a', '#2c7a4c', '#409c62', '#66bd80', '#9cdcaa'), 'fur'), M(gradient('#c2407c', '#e2629a', '#f78fba', '#ffc6dc'), 'smooth'), M(gradient('#10241c', '#1a362a', '#284c3b', '#3a664f'), 'smooth'), M(gradient('#e0a9c4', '#f0c8da', '#fbe2ec', '#fff5f9'), 'smooth'), eye='#f2d13a', sting=M('#e9f5d8', 'bone'))


# ------------------------------------------------------------ Imps
@mob('Cinder Imp')
def _(m):
    imp(m, M(gradient('#6a1a14', '#8f2a1c', '#b84028', '#dc613c', '#f48e5e'), 'skin'), M('#e8a06a'), M(gradient('#33161a', '#4c2024', '#6c2e2e', '#943f38'), 'skin'), DARKHORN, '#ffe24a', flame=EMBER)


@mob('Umbral Imp')
def _(m):
    imp(m, M(gradient('#1c1830', '#2b2546', '#3e3662', '#564c80', '#7468a0'), 'skin'), M('#6f64a0'), M(gradient('#120f20', '#1d1832', '#2c2548', '#41376a'), 'skin'), GOLD, '#ffc24a', flame=['#7a4ae0', '#b08aff', '#f0e4ff'])


# ------------------------------------------------------------ Harpies
@mob('Cliff Harpy')
def _(m):
    harpy(m, M(gradient('#3f4a5c', '#566377', '#728095', '#94a1b3', '#bac4d1'), 'fur'), M(gradient('#c4bda8', '#ddd7c4', '#f0ece0', '#fdfbf5'), 'fur'), M(gradient('#4a566a', '#637086', '#8290a5', '#a7b3c4', '#ccd5e0'), 'cloth'), M(gradient('#1f2632', '#2d3645', '#3f4a5c'), 'cloth'), M('#e0a13c', 'smooth'), '#ffd23a', sash=ROPE)
    block(m, 'body', (0, 19.4, -4.4), (2, 2, 1), M('#7fe0ff', 'crystal'), glow=8, name='charm', edge=0)
