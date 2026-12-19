"""War band leaders and menders: a leader with a horn, drum or bell for each land that had none, and
menders who heal the band. Leaders carry their land's standard on their back."""
from kit import *
from mobs_a import LILY, PEAT, REED, drowned
from mobs_b import BAMBOO, DEEPICE, FROSTBONE, JUNGLE, KELP, PARKA, SEASKIN, snowcap, stray_rags
from mobs_g import helmet
from mobs_c import AMETHYST, PALEMOSS, PALEWOOD, RESIN, STORMSAND, SUNCLOTH


def standard(m, cloth, pole, emblem=None, colors=None, x=-4.5, top=46, w=8, h=12, finial=None, fork=False):
    """A banner on a pole strapped to the back, swaying as the bearer walks."""
    block(m, 'body', (x, 12, 3.2), (1, top - 12, 1), pole, name='pole', edge=0)
    n = m.loose('standard', (x, top, 3.2), 'body', (3, 6, 0), beats=2)
    art = cloth.paint(m.rng, h, w)
    if emblem:
        stamp(art, emblem, colors, (w - len(emblem.split('\n')[0])) // 2, 2)
    hem = fringe(m.rng, w, h - 2, 1.6, .2)
    art[np.arange(h)[:, None] >= hem] = 0
    if fork:
        art[h - 3:, w // 2 - 1:w // 2 + 1] = 0
    m.plane(n, (x, top - h - 1, 3.6), (w, h), art, axis='x', name='banner')
    block(m, n, (x, top - 1.6, 3.6 + w / 2), (1, 1, w), pole, name='crossbar', edge=0)
    if finial is not None:
        block(m, 'body', (x, top, 3.2), (2, 2, 2), finial, name='finial')


def warhorn(m, arm, mat, band, x):
    """A horn held in the hand, mouth down, so it points at the sky when the arm goes up."""
    block(m, arm, (x, 6.5, 0), (1.4, 5, 1.4), mat, name='horn', edge=0)
    block(m, arm, (x, 4.4, 0), (3, 2.2, 3), mat, name='horn')
    block(m, arm, (x, 9.4, 0), (1.8, .8, 1.8), band, inflate=.1, name='band', edge=0)


def handbell(m, arm, mat, x):
    block(m, arm, (x, 8.4, 0), (1, 2.4, 1), DARKOAK, name='handle', edge=0)
    block(m, arm, (x, 5, 0), (3.4, 3.4, 3.4), mat, name='bell')
    block(m, arm, (x, 4.4, 0), (1, 1, 1), DARKIRON, name='clapper', edge=0)


def pot(m, cloth, liquid, glow=8, size=(5, 4, 5), handle=True):
    """Something to heal with, held in the left hand."""
    n = m.loose('remedy', (-6, 12, 0), 'arm_l', (8, 0, 6))
    w, h, d = size
    block(m, n, (-6, 5, 0), size, cloth, name='pot')
    block(m, n, (-6, 5 + h - .4, 0), (w - 1, 1, d - 1), liquid, glow=glow, name='remedy')
    if handle:
        block(m, n, (-6, 5 + h, 0), (.6, 2, d - 1), IRON, name='handle', edge=0)
    return n


# ------------------------------------------------------------ leaders
@mob('Harvest Reeve', arm_r=24)
def _(m):
    zombie(m, M('#8a9a55'), M('#7d5a36', 'cloth'), M('#5a4630', 'cloth'), shoe=LEATHER, sleeve=8, glow='#fff5aa', pupil='#fffbe0')
    brim(m, STRAW, RED, 13, (8, 4, 8), 6.4)
    coat(m, M('#6f7d3f', 'cloth'), 10, skirt=6, trim='#ebbe59')
    belt(m, DARKLEATHER, pouch=WICKER)
    standard(m, M('#c9973f', 'cloth'), OAK, "..y..\n.yyy.\nyyyyy\n..o..\n..o..", dict(y='#fff0a0', o='#6d5233'), finial=STRAW)
    warhorn(m, 'arm_r', HORN, BRASS, 6)


@mob('Barkhorn Warden')
def _(m):
    skeleton(m, M('#ddd6c4', 'bone'), wear=M('#e2dbc4', 'cloth'), glow='#ffb940', pupil='#fff0c0', bowmat=BIRCH)
    hood(m, M('#53554b', 'cloth'), 7, peak=True)
    mantle(m, BIRCH, 4, 1.2)
    standard(m, M('#ece6d6', 'cloth'), BIRCH, "k...k\n.k.k.\n..k..\n.k...\nk....", dict(k='#2f2c2a'), fork=True)
    warhorn(m, 'arm_l', BIRCH, M('#ffb940', 'metal'), -5)


@mob('Mire Chieftain', arm_r=20)
def _(m):
    zombie(m, M('#7c8a52', accent=PEAT, density=.18), M('#504c32', 'cloth'), M('#3e3a26', 'cloth'), shoe=PEAT, sleeve=6, glow='#c4f397', pupil='#eaffd0')
    crown(m, M('#8b9a4e', 'plank'), '#c4f397', 7, 7.2, 4, .7)
    for x in (-3, 0, 3):
        tuft(m, 'hi_head', (x, 35, 0), REED, 4, 6, 0)
    cape(m, M('#41592c', 'moss'), 16, jag=2.2)
    mantle(m, LILY, 4, 2)
    standard(m, M('#504c32', 'cloth'), DARKOAK, ".g.g.\nggggg\n.ggg.\n..g..", dict(g='#78ad56'))
    warhorn(m, 'arm_r', OLDBONE, M('#c4f397', 'smooth'), 6)


@mob('Rime Jarl')
def _(m):
    skeleton(m, FROSTBONE, glow='#e7ffff', pupil='#ffffff', bowmat=DEEPICE)
    stray_rags(m, M('#5584af', 'cloth'))
    helmet(m, IRON, lamp=False)
    horns(m, HORN, BONE, 'ox', y=5, spread=5)
    mantle(m, SNOW, 5, 1.6, .8)
    cape(m, M('#5584af', 'cloth'), 15, trim='#c1edfc')
    standard(m, M('#c1edfc', 'cloth'), M('#5b6f86', 'bark'), "..w..\nw.w.w\n.www.\nw.w.w\n..w..", dict(w='#5584af'))
    warhorn(m, 'arm_l', ICE, IRON, -5)
    snowcap(m, 1.2, .6)


@mob('Elkhorn Chief', arm_r=24)
def _(m):
    zombie(m, M('#8a9a8a'), PARKA, M('#4b3a2c', 'cloth'), shoe=DARKLEATHER, sleeve=9, glow='#ffd480')
    antlers(m, HORN, BONE, 4, 7, 3, moss=MOSS)
    hood(m, M('#7a5a3e', 'fur'), 6)
    mantle(m, M('#b8a080', 'fur'), 5, 2)
    standard(m, M('#2f4a3a', 'cloth'), SPRUCE, "..g..\n.ggg.\nggggg\n.ggg.\nggggg\n..b..", dict(g='#8fbf7a', b='#4e3826'))
    warhorn(m, 'arm_r', HORN, DARKIRON, 6)


@mob('Caravan Master', arm_r=24)
def _(m):
    zombie(m, M('#b89a66'), SUNCLOTH, M('#7a5a3c', 'cloth'), shoe=LEATHER, sleeve=10, glow='#ffd27a')
    shell(m, 'hi_head', (-4, 29.4, -4), (8, 3.6, 8), M('#e8d6a8', 'cloth'), 3.6, 0, .9, .3, name='turban')
    block(m, 'hi_head', (0, 31, -4.6), (2, 2, 1), M('#3fa0a0', 'smooth', 1.3), name='gem')
    coat(m, M('#a0522d', 'cloth'), 12, skirt=10, trim='#e6b53c')
    belt(m, M('#3fa0a0', 'cloth'), pouch=LEATHER)
    standard(m, M('#3f7a8a', 'cloth'), OAK, "..y..\n.yyy.\nyyyyy\n.....\n.y.y.", dict(y='#e6b53c'), finial=GOLD)
    handbell(m, 'arm_r', BRASS, 6)


@mob('Mesa Standardbearer')
def _(m):
    skeleton(m, M('#d6b48c', 'bone'), wear=M('#a0502d', 'cloth'), glow='#ffcf5c', pupil='#fff0c0', bowmat=M('#7a4a2c', 'plank'))
    brim(m, M('#7a4a2c', 'cloth'), M('#e6b53c', 'cloth'), 12, (8, 3, 8), 6.4, droop=False)
    chestplate(m, COPPER, 6, emblem=".y.\nyyy\n.y.", colors=dict(y='#e6b53c'))
    standard(m, M('#b04a2a', 'cloth'), M('#7a4a2c', 'plank'), "yyyyy\n.....\nyyyyy\n.....\nyyyyy", dict(y='#e6b53c'), top=50, h=16, w=6, fork=True, finial=COPPER)
    warhorn(m, 'arm_l', COPPER, BRASS, -5)


@mob('Canopy Drummer', arm_r=30, arm_l=30)
def _(m):
    zombie(m, M('#6a9a4a'), M('#7a3a2c', 'cloth'), M('#4a3a26', 'cloth'), shoe=LEAF, sleeve=4, glow='#dcf071')
    for k, c in ((-1, '#e2402c'), (0, '#3a8fd8'), (1, '#f2c32c')):
        feathers(m, 'hi_head', (k * 2.4, 32, 1), c, 1, 8, tip='#ffffff', fan=0, tilt=-10 * k)
    mantle(m, LEAF, 4, 2)
    # A hand drum on a strap, struck with a stick.
    n = m.loose('drum', (0, 13, -3.6), 'body', (3, 0, 2))
    block(m, n, (0, 9.4, -5.6), (7, 6, 5), M('#8a5a30', 'plank'), name='drum')
    block(m, n, (0, 15.4, -5.6), (6, .6, 4), M('#e8d6b0', 'cloth'), name='skin', edge=0)
    block(m, 'arm_r', (6, 5, -1), (1, 6, 1), BAMBOO, name='stick', edge=0)
    standard(m, M('#2f6a3a', 'cloth'), BAMBOO, ".r.r.\nrrrrr\n.rrr.\n..r..", dict(r='#e2402c'))


@mob('Pale Bellringer')
def _(m):
    skeleton(m, M('#c8c4bc', 'bone'), wear=M('#8f8a86', 'cloth'), glow='#ff9e3d', pupil='#ffe0a0', bowmat=PALEWOOD)
    hood(m, M('#6a6670', 'cloth'), 8, peak=True)
    mantle(m, PALEMOSS, 3, 1.4)
    standard(m, M('#d0cdd0', 'cloth'), PALEWOOD, "o...o\noo.oo\n.ooo.\noo.oo\no...o", dict(o='#8d8a96'))
    handbell(m, 'arm_l', M('#c8b89a', 'metal'), -5)


@mob('Shard Foreman', arm_r=24)
def _(m):
    zombie(m, M('#8c8496'), M('#5a4a6a', 'cloth'), M('#3c3448', 'cloth'), shoe=DARKLEATHER, sleeve=6, glow='#d7a8ff', belt=LEATHER)
    helmet(m, IRON, lamp=True)
    pauldrons(m, DARKSTONE, (5, 2, 5), 22.4)
    for x in (6.4, -6.4):
        crystals(m, 'body', (x, 24.4, 0), AMETHYST, 3, 4, 1.6, glow=5)
    standard(m, M('#3c3448', 'cloth'), DARKIRON, "..p..\n.ppp.\nppppp\n.ppp.\n..p..", dict(p='#b98aff'))
    warhorn(m, 'arm_r', AMETHYST, IRON, 6)


@mob('Conch Bosun', arm_r=24)
def _(m):
    drowned(m, SEASKIN, M('#3e5a6a', 'cloth'), KELP, eye='#8ff0e0', sleeve=8, hem=10)
    b = box(m.rng, M('#2a2a34', 'cloth'), 12, 3, 6)
    m.cube('hi_head', (-6, 31, -3), (12, 3, 6), b, name='tricorn')
    coat(m, M('#4a3a2c', 'cloth'), 11, skirt=8, trim='#c9a24a')
    barnacles(m, 'body', [(3, 20, -2.4), (-3, 15, 2.4), (2, 13, -2.4)])
    standard(m, M('#22303a', 'cloth'), M('#6a5a48', 'bark'), "wwwww\nw.w.w\nwwwww\n..w..\n.www.", dict(w='#e8e0cc'))
    shell_c = M(gradient('#c46a6a', '#e08a7a', '#f2b2a0', '#fbe0d0'), 'smooth', 1.4)
    block(m, 'arm_r', (6, 6, 0), (1.6, 4.6, 1.6), shell_c, name='conch', edge=0)
    block(m, 'arm_r', (6, 3.6, 0), (3.4, 2.6, 3.4), shell_c, name='conch')


# ------------------------------------------------------------ menders
@mob('Hedge Witch', arm_l=30)
def _(m):
    zombie(m, M('#6e8a5a'), M('#3c4a2c', 'cloth'), M('#2c3422', 'cloth'), shoe=DARKLEATHER, sleeve=10, glow='#b8ff7a', pupil='#eaffd0')
    hood(m, M('#2f3f24', 'cloth'), 9, peak=True)
    mantle(m, MOSS, 4, 1.8)
    for at, c in (((3, 23.6, 2), '#b0402f'), ((-3.4, 23.4, 1), '#d7c3a0')):
        toadstool(m, 'body', at, M(c, 'leaf'), MUSHSTEM, 3)
    n = pot(m, M('#5a5a5e', 'stone'), M('#7aff6a', 'smooth', 1.4), 10, (5, 3, 5), handle=False)
    tuft(m, n, (-6, 8.6, 0), GRASS, 4, 3)
    vines(m, 'body', LEAF, [(3, 14, -2.6, 0), (-3, 13, 2.6, 0)], 6, 3)


@mob('Leech Doctor', arm_l=30)
def _(m):
    zombie(m, M('#7c8a62'), M('#5a5a3a', 'cloth'), M('#3e3a26', 'cloth'), shoe=PEAT, sleeve=8, glow='#d8f08a')
    brim(m, M('#2e2c22', 'cloth'), M('#6c8a3c', 'cloth'), 14, (8, 4, 8), 6.4)
    coat(m, M('#c9c0a0', 'cloth'), 10, skirt=4)
    n = pot(m, M(gradient('#4a6a5a', '#6a9a8a', '#a0d0c0', '#d8f4ec'), 'smooth', 1.6), M('#3a1a1a', 'smooth'), 0, (4, 5, 4), handle=False)
    for y in (6.4, 8.2):
        block(m, n, (-6, y, -2.1), (2, 1, .4), M('#2a0e0e', 'smooth'), name='leech', edge=0)
    block(m, n, (-6, 10, 0), (3, 1, 3), OAK, name='cork')


@mob('Oasis Tender', arm_l=30)
def _(m):
    zombie(m, M('#b89a66'), M('#e8d6a8', 'cloth'), M('#7a5a3c', 'cloth'), shoe=LEATHER, sleeve=10, glow='#9feaff')
    hood(m, M('#3fa0a0', 'cloth'), 7)
    mantle(m, M('#e8d6a8', 'cloth'), 4, 1.4)
    pot(m, M('#a0522d', 'plank'), M('#7fd8ff', 'smooth', 1.4), 9, (5, 5, 5), handle=False)
    for x, r in ((3, 20), (-3, -20)):
        flower(m, 'body', (x, 20, 3.1), 'wheat', '#6aa04a', '#4a7a3a', yaw=0, cross=False)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), STORMSAND, 2, 1.6, .8, .3, up=True, top=False, name='sand')


@mob('Pinesap Healer', arm_l=30)
def _(m):
    zombie(m, M('#8a9a8a'), PARKA, M('#4b3a2c', 'cloth'), shoe=DARKLEATHER, sleeve=9, glow='#ffc060')
    hood(m, M('#5a4a3a', 'fur'), 7)
    mantle(m, M('#3f5a3a', 'leaf'), 4, 2)
    pot(m, SPRUCE, RESIN, 10, (5, 4, 5))
    for x in (-2, 2):
        block(m, 'body', (x, 18, -2.6), (1.6, 2.4, 1), M('#ffb040', 'smooth', 1.5), glow=6, name='vial')
    snowcap(m, 1.0, .5)


@mob('Root Shaman', arm_l=30)
def _(m):
    zombie(m, M('#5a8a4a'), M('#6a4a2c', 'cloth'), M('#3a2a1c', 'cloth'), shoe=LEAF, sleeve=6, glow='#f0ff8a')
    mask(m, JUNGLE, "........\n.kk..kk.\n.kw..wk.\n........\n..kkkk..\n...kk...", dict(k='#2a1a10', w='#f0ff8a'), (8, 6), y=1)
    for k, c in ((-1, '#e2402c'), (1, '#3a8fd8')):
        feathers(m, 'hi_head', (k * 3, 32, 0), c, 1, 7, tip='#ffffff', fan=0, tilt=-20 * k)
    mantle(m, LEAF, 5, 2.4)
    n = pot(m, M('#c9a040', 'plank'), M('#d8ff5a', 'smooth', 1.4), 10, (4, 5, 4), handle=False)
    vines(m, 'body', LEAF, [(4, 15, -2.6, 0), (-4, 14, -2.6, 0), (0, 12, 2.6, 0)], 7, 3)
