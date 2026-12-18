"""Season pools: spring, summer, autumn and winter versions of the common mobs.

Weather's calendar picks the pool. They are ordinary bodies painted for the time of year, like the
regional variants, with one bolder piece each: blossom, sun hats, fallen leaves, snow and holiday cloth.
"""
from mobs_h import *

PETAL = M(gradient('#c4577a', '#dd7d9a', '#ef9fb6', '#f8c3d2', '#fde4ec'), 'leaf')
SPROUT = M(gradient('#3f6f2a', '#568d39', '#71ab4b', '#93c866', '#bfe39a'), 'leaf', .9)
DEW = M(gradient('#5e8f9e', '#7fb0bd', '#a6d0da', '#cfe9ee', '#f0fbfd'), 'ice')
SUNBONE = M(gradient('#c9b68f', '#dccaa3', '#ebdcb8', '#f5ead0', '#fdf8ea'), 'bone')
TAN_SKIN = M(gradient('#6f8a3c', '#83a04a', '#98b55a', '#b0c96f', '#c9dc8c'))
MELONRIND = M(gradient('#24461c', '#2f5a22', '#3d722b', '#4f8c36', '#6aa848'), 'leaf', .9)
AUTUMN = M(gradient('#6b2414', '#97391a', '#c45a22', '#e0862e', '#f2b14a'), 'leaf', 1.1)
RUSSET = M(gradient('#4a2a14', '#6a3c1c', '#8c5426', '#ae7036', '#cf9452'), 'leaf')
GOURD = M(gradient('#8a3a0c', '#b4520f', '#d66d16', '#ee8d24', '#fbb04a'), 'smooth', 1.1)
YULE = M(gradient('#5e1414', '#821c1c', '#a52626', '#c43a34', '#de5a4e'), 'cloth')
FIR = M(gradient('#163a24', '#1f4d2f', '#2a623b', '#387a4a', '#4c935c'), 'leaf', .9)
SNOWBODY = M(gradient('#b6cbe0', '#cfdeec', '#e4eef6', '#f2f7fb', '#ffffff'), 'snow')


def petals(m, bone, places, colour='#f4b8c8'):
    for i, (x, y, z) in enumerate(places):
        flower(m, bone, (x, y, z), ('daisy', 'tulip', 'poppy')[i % 3], colour if i % 2 == 0 else '#fbe7a0')


def leaves(m, bone, places, mats=(AUTUMN, RUSSET)):
    for i, at in enumerate(places): card(m, bone, at, mats[i % len(mats)].paint(m.rng, 4, 4), yaw=30 + 40 * i, name='leaf')


def christmas_hat(m, tilt=-14):
    """A red cap with a white band, flopping to one side with a bobble."""
    x, y, z = head_at(m); band = M(gradient('#d9e2ea', '#eef3f7', '#ffffff'), 'fur')
    block(m, m.head, (x, y + 8.6, z), (9.4, 2.2, 9.4), band, name='hat_band')
    block(m, m.head, (x, y + 10.6, z), (8, 2.4, 8), YULE, name='hat')
    block(m, m.head, (x + .8, y + 12.6, z + .4), (6, 2.2, 6), YULE, rot=(0, 0, tilt), name='hat')
    n = m.loose('hat_tip', (x + 2.6, y + 13.6, z + .6), m.head, (6, 0, 9))
    block(m, n, (x + 4.2, y + 13.4, z + .6), (3.4, 2.4, 3.4), YULE, rot=(0, 0, tilt * 2.4), name='hat')
    block(m, n, (x + 5.8, y + 12.2, z + .6), (2.6, 2.6, 2.6), band, name='bobble')


def lights(m, bone, places, level=8):
    """Glass baubles that glow faintly, in festive colours."""
    for i, at in enumerate(places):
        c = ('#ff4a3d', '#ffd23f', '#4ad66d', '#4aa8ff')[i % 4]
        block(m, bone, at, (1.2, 1.2, 1.2), M([c, c], 'smooth'), name='bulb', edge=0, glow=level)


# ------------------------------------------------------------ Spring: blossom, rain and new growth
@mob('Blossom Gardener', arm_r=34)
def _(m):
    zombie(m, SKIN, M('#d9cba6', 'cloth'), M('#5d7a4a', 'cloth'), shoe=DARKLEATHER, sleeve=7); apron(m, M('#7ea05a', 'cloth'))
    brim(m, STRAW, M('#dd7d9a', 'cloth'), 12, (8, 3, 8), 6.6, frayed=False)
    petals(m, 'hi_head', [(3.6, 33.6, -2), (-3.4, 33.4, 1.6), (.6, 33.8, 3.4)])
    block(m, 'arm_r', (6, 11.4, -4), (1, 1, 6), OAK, name='trowel', edge=0); block(m, 'arm_r', (6, 11.4, -8), (2, .6, 3), IRON, name='trowel')
    tuft(m, 'body', (2.4, 13, -2.6), SPROUT, 4, 3, 0)


@mob('Petal Archer')
def _(m):
    skeleton(m, BONE, wear=M('#7ea05a', 'cloth')); mantle(m, SPROUT, 4, 2.2)
    for i, x in enumerate((-3, -1, 1, 3)): flower(m, 'hi_head', (x, 32.2, -1.6 + abs(x) * .5), ('daisy', 'tulip', 'poppy', 'daisy')[i], ('#f4b8c8', '#fbe7a0', '#dd7d9a', '#ffffff')[i], h=5)
    vines(m, 'body', SPROUT, [(-2.4, 22, 2.6, 0)], 7, 3); quiver(m, WICKER, '#f4b8c8')


@mob('Bloom Creeper')
def _(m):
    creeper(m, SPROUT)
    for at, kind, c in (((1.6, 26, -1), 'tulip', '#dd7d9a'), ((-2.2, 26, .4), 'daisy', '#ffffff'), ((.4, 26, 2.6), 'poppy', '#f08aa4'), ((-1, 26, -2.6), 'tulip', '#fbe7a0')): flower(m, 'hi_head', at, kind, c)
    shell(m, 'body', (-4, 6, -2), (8, 12, 4), PETAL, 2, 2.2, .3, .3, name='blossom')


@mob('Dew Weaver')
def _(m):
    spider(m, M(gradient('#2c4a3a', '#3b5f4b', '#4f7a60', '#679679', '#86b496'), 'fur'), leg=SPROUT, eye='#c4201c', knee=DEW)
    web(m, 'rear', (0, 13.2, 9), 9, 11, color='#dff3f6', axis='y')
    for at in ((-2, 12.6, 5), (2.2, 12.6, 7.4), (0, 12.6, 9.6)): block(m, 'rear', at, (1, 1, 1), DEW, name='dew', edge=0)


@mob('Rainpool Wader')
def _(m):
    drowned(m, SEASKIN_, M('#e0c04a', 'cloth'), None, pants=M('#3f6a5c', 'cloth'), growth=False)
    yellow = M(gradient('#a87a12', '#cfa01e', '#eec23a', '#f9dc6c'), 'smooth', .9); shirt(m, yellow, 11, 10); brim(m, yellow, None, 11, (8, 2, 8), 6.6, frayed=False)
    boots(m, M('#3f7a5c', 'smooth'), 5); flower(m, 'hi_head', (3, 32.4, 2), 'tulip', '#dd7d9a', h=4)


# ------------------------------------------------------------ Summer: sun, sand and long evenings
@mob('Sunburnt Beachcomber')
def _(m):
    zombie(m, TAN_SKIN, M('#f2e6c4', 'cloth'), M('#e0703a', 'cloth'), hem=5, sleeve=3)
    shirt(m, APRON, 11, 3, stripes('#3f8fb5', 2)); glasses(m, '#2b2a30', '#2f3a48')
    hat = M(gradient('#8f7434', '#b89a4c', '#d9bd6c', '#eed792'), 'fur')
    for i, (w, h) in enumerate(((13, 1), (9, 1.4), (6, 1.2))): block(m, 'hi_head', (0, 30.8 + i * 1.1, 0), (w, h, w), hat, name='hat')
    block(m, 'hi_head', (0, 31.6, 0), (9.2, .8, 9.2), M('#3f8fb5', 'cloth'), name='hat_band', edge=0)


@mob('Sunbleached Archer')
def _(m):
    skeleton(m, SUNBONE, wear=M('#e8dcb4', 'cloth'), bowmat=M('#b08a4c', 'plank'))
    b = box(m.rng, M('#f0ebdd', 'cloth'), 8, 3, 8); m.cube('hi_head', (-4, 29.6, -4), (8, 3, 8), b, inflate=.5, name='keffiyeh')
    n = m.loose('cloth_back', (0, 29, 4.4), 'hi_head', (6, 0, 3)); m.plane(n, (-4, 23, 4.6), (8, 7), hanging(m.rng, M('#f0ebdd', 'cloth'), 8, 7), name='cloth')
    block(m, 'hi_head', (0, 31.4, 0), (8.8, .8, 8.8), M('#3f3b36', 'cloth'), name='cord', edge=0); quiver(m, M('#b08a4c', 'plank'))


@mob('Melon Creeper')
def _(m):
    creeper(m, MELONRIND)
    for cube in m.cubes:
        if cube.name in ('head', 'torso'):
            for view in (cube.box.side, cube.box.top):
                view[:, 1::3, :3] = rgb('#1a3414')
    block(m, 'hi_head', (0, 26.4, 0), (1, 2, 1), OAK, name='stalk', edge=0); card(m, 'hi_head', (1.4, 27, 0), LEAF.paint(m.rng, 4, 3), yaw=20, name='leaf')


@mob('Firefly Weaver')
def _(m):
    spider(m, M(gradient('#1c1a14', '#2a2619', '#3a3420', '#4f472a', '#6a5f37'), 'fur'), eye='#c4201c', knee=M('#d9b23a', 'fur'))
    b = [c for c in m.cubes if c.name == 'abdomen'][0].box
    b.back[:, :, :3] = rgb('#f0e05a'); b.top[-3:, :, :3] = rgb('#f0e05a')
    block(m, 'rear', (0, 9.6, 12.4), (4, 3, .6), M(['#e8d84a', '#fff7a0'], 'smooth'), name='lamp', edge=0, glow=9)


@mob('Heatstroke Wanderer')
def _(m):
    zombie(m, TAN, M('#c8a46a', 'cloth'), M('#7a6844', 'cloth'), shoe=DARKLEATHER, sleeve=6)
    hood(m, M('#e8d6a8', 'wrap'), 6, jag=.8); b = box(m.rng, M('#c2552f', 'cloth'), 8, 2, 4); m.cube('body', (-4, 13, -2), (8, 2, 4), b, inflate=.45, name='sash')
    b = box(m.rng, M('#c2552f', 'cloth'), 8, 2, 8); m.cube('hi_head', (-4, 29.4, -4), (8, 2, 8), b, inflate=.7, name='headwrap')
    n = m.loose('wrap_tail', (2, 30, 4.6), 'hi_head', (7, 0, 4)); m.plane(n, (.6, 24, 4.8), (3, 6), hanging(m.rng, M('#c2552f', 'cloth'), 3, 6), name='cloth')
    block(m, 'body', (-5, 14, 0), (2, 5, 4), LEATHER, name='waterskin'); block(m, 'body', (-5, 17, 0), (1, 1, 1), DARKLEATHER, name='stopper', edge=0)


# ------------------------------------------------------------ Autumn: fallen leaves, gourds and smoke
@mob('Leafpile Shambler')
def _(m):
    zombie(m, SKIN, M('#7a5a36', 'cloth'), M('#4d4030', 'cloth'), sleeve=8)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), AUTUMN, 3, 2.6, .5, .6, name='leaves'); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), RUSSET, 2.6, 2.4, .45, .5, name='leaves')
    leaves(m, 'hi_head', [(2.4, 33, 1), (-2.6, 33.2, -1), (.4, 33.6, 2.6)]); leaves(m, 'body', [(3, 20, -2.6), (-3, 16, 2.6)])


@mob('Jack Lantern Archer')
def _(m):
    skeleton(m, OLDBONE, wear=M('#4d3a2a', 'cloth')); x, y, z = head_at(m)
    b = box(m.rng, GOURD, 9, 9, 9); stamp(b.front, ".........\n.k.....k.\n.kk...kk.\n.........\n..k.k.k..\n..kkkkk..\n...k.k...", dict(k='#ffcf4a'), 0, 1)
    m.cube(m.head, (x - 4.5, y - .5, z - 4.5), (9, 9, 9), b, name='pumpkin', glow=12)
    block(m, m.head, (x, y + 9, z), (1.4, 2, 1.4), OAK, name='stalk', edge=0); cape(m, M('#3b2a20', 'cloth'), 12, trim='#c45a22'); quiver(m, DARKLEATHER)


@mob('Gourd Creeper')
def _(m):
    creeper(m, GOURD)
    for cube in m.cubes:
        if cube.name in ('head', 'torso'):
            for view in (cube.box.side,):
                view[:, ::4, :3] = (view[:, ::4, :3] * .78).astype(np.uint8)
    block(m, 'hi_head', (0, 26.6, 0), (1.6, 2.4, 1.6), OAK, name='stalk', edge=0); vines(m, 'hi_head', LEAF, [(1.4, 26, 1, 20)], 5, 3)


@mob('Leaf Litter Spider')
def _(m):
    spider(m, RUSSET, leg=M(gradient('#3a2414', '#4f321c', '#6a4426'), 'fur'), eye='#c4201c', knee=AUTUMN)
    leaves(m, 'rear', [(-2, 13, 6), (2, 13, 8), (0, 13.4, 10)])


@mob('Chanterelle Picker')
def _(m):
    skeleton(m, M('#b9bba0', 'bone'), wear=M('#5d4a36', 'cloth')); hood(m, M('#7a5a36', 'cloth'), 6, peak=True)
    block(m, 'body', (-5, 12, 0), (3, 4, 5), WICKER, name='basket')
    for at in ((-5, 14.6, -1.2), (-5.2, 14.8, 1)): toadstool(m, 'body', at, M('#e8a63c', 'smooth'), MUSHSTEM, 2, 1, spots='#f2c46a')
    quiver(m)


# ------------------------------------------------------------ Winter: snow, scarves and the holidays
@mob('Snowman Shambler')
def _(m):
    zombie(m, SNOWBODY, SNOWBODY, SNOWBODY, face="........\n........\n.kk..kk.\n.kk..kk.\n........\n.k.kk.k.\n..k..k..\n........", eye='#1d1d23', pale=False)
    block(m, 'hi_head', (0, 27.6, -4.8), (1.2, 1.2, 3), M(['#d9641c', '#f08a2e'], 'smooth'), name='carrot', edge=0)
    scarf(m, YULE, '#ffffff', 8)
    for y in (14, 17, 20): block(m, 'body', (0, y, -2.4), (1.4, 1.4, .5), COAL, name='coal', edge=0)
    beanie(m, M('#2f4a6e', 'cloth'), SNOW, SNOW)


@mob('Frostbitten Caroler', arm_l=40)
def _(m):
    skeleton(m, FROSTBONE_, wear=M('#7f93a3', 'cloth')); coat(m, FIR, 9, trim='#f2f7fb'); scarf(m, YULE, '#f0e2c4', 8)
    x, y, z = head_at(m)
    for k in (1, -1): block(m, m.head, (x + 4.6 * k, y + 4, z), (1.6, 3, 3), M('#f2eee6', 'fur'), name='earmuff')
    block(m, m.head, (x, y + 8.6, z), (9.6, .8, 1), YULE, name='earmuff_band', edge=0)
    lantern(m, 'arm_l', (-6, 10, -1), BRASS, '#ffc94a', 1, (3, 4, 3), 12)


@mob('Tinsel Creeper')
def _(m):
    creeper(m, FIR); christmas_hat(m)
    lights(m, 'body', [(-3, 15, -2.4), (0, 12, -2.4), (3, 15, -2.4), (-3, 10, 2.4), (3, 10, 2.4)])
    b = [c for c in m.cubes if c.name == 'torso'][0].box; b.side[::3, :, :3] = rgb('#e6b53c')


@mob('Frost Lace Spider')
def _(m):
    spider(m, M(gradient('#5f7890', '#7e97ad', '#a2b9cb', '#c8d9e5', '#ecf4f9'), 'fur'), leg=SNOW, eye='#3fa6e8', knee=ICE)
    icicles(m, 'rear', ICE, [(-2, 11, 6, 3), (2, 11, 8, 3), (0, 11, 10, 2)]); web(m, 'rear', (0, 13.2, 9), 9, 11, color='#ffffff', axis='y')


@mob('Yule Sentinel')
def _(m):
    skeleton(m, FROSTBONE_, wear=YULE); coat(m, YULE, 10, trim='#ffffff'); christmas_hat(m)
    belt(m, DARKLEATHER, buckle='#e6b53c'); quiver(m, DARKLEATHER, '#ffffff')
