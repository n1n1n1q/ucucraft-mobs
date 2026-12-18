"""Heartland, Westwood, Silverbirch, Stormcrown and Blackmere."""
from kit import *

# ------------------------------------------------------------ Heartland: wheat, orchards, honey
@mob('Harvest Warden', arm_l=30, reach=62)
def _(m):
    zombie(m, M('#86984f'), LINEN, M('#6a5537', 'cloth'), shoe=LEATHER, sleeve=8)
    brim(m, STRAW, RED, width=14, crown=(8, 4, 8), y=6)
    coat(m, M('#7d5a36', 'cloth'), 8, skirt=0)
    belt(m, DARKLEATHER, pouch=WICKER)
    # A sheaf strapped across the shoulders.
    for x, r in ((-3, 22.5), (0, 0), (3, -22.5)):
        flower(m, 'body', (x, 20, 3.1), 'wheat', '#e7c25a', '#b08d3f', yaw=0, cross=False)
        flower(m, 'body', (x * 1.6, 18, 3.6), 'wheat', '#d8ab45', '#a58238', yaw=0, cross=False)
    block(m, 'body', (0, 17, 3.4), (9, 2, 2), STRAW, name='sheaf')
    tuft(m, 'body', (0, 18.5, 3.6), STRAW, 8, 7, 0)


@mob('Apiary Lookout')
def _(m):
    skeleton(m, M('#d9c391', 'bone'), wear=M('#cfb27a', 'cloth'), glow='#ffc23c', pupil='#fff0a8', bowmat=M('#a06a2c', 'plank'))
    comb = M(gradient('#8f5312', '#c67d1c', '#e8a52c', '#f7c650', '#ffe28a'), 'scale', 1.2)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), comb, 3, 1.6, .45, .5, name='honey')
    block(m, 'hi_head', (1.5, 32.2, .5), (6, 3, 6), comb, name='comb'); block(m, 'hi_head', (2, 35.2, 1), (4, 2, 4), comb, name='comb')
    block(m, 'hi_head', (-3.6, 31, 2), (3, 4, 3), comb, name='comb')
    mantle(m, M('#c99a4e', 'cloth'), 5)
    lantern(m, 'body', (-4.6, 14, -3), WICKER, '#ffc94a', 1, (3, 4, 3), 11, name='smoker')
    bees(m, 'hi_head', [(-6, 34, -3), (7, 30, 3), (3, 39, -2)])


def bees(m, parent, places, color='#f6c33c', glow=0):
    for i, at in enumerate(places):
        n = f'bee{i}'
        m.bone(n, at, parent); m.sway(n, (1.2, 1.5, 1.2), 'position', beats=2 + i, phase=i * .31, walk=1)
        b = flat(2, 1, 1, color); b.right[:] = b.left[:] = [*rgb(color).astype(int), 255]
        b.front[:, 1:] = b.back[:, :1] = b.top[:, 1:] = [59, 42, 26, 255]
        m.cube(n, (at[0] - 1, at[1], at[2] - .5), (2, 1, 1), b, name='bee', glow=glow)


@mob('Scarecrow Drifter', arm_r=8, arm_l=8)
def _(m):
    sack = M('#c9a468', 'cloth', .8)
    zombie(m, sack, M('#8e4a38', 'cloth', accent=M('#4d6a74', 'cloth'), density=.2, size=3.5), M('#4d5568', 'cloth', accent=M('#7a6a45', 'cloth'), density=.15, size=3), sleeve=10, hem=10,
           face='........\n' * 8, eye='#2a1d14', pale=False)
    f = m.cubes[0].box.front
    stamp(f, "k.k..k.k\n.k....k.\nk.k..k.k\n........\n.kkkkkk.\n.k.k.k..", dict(k='#33231a'), 0, 1)
    brim(m, M('#5d4a36', 'cloth'), M('#a23b35', 'cloth'), 12, (6, 4, 6), 6.6)
    for x, k in ((9, 1), (-9, -1)):
        tuft(m, 'arm_r' if k > 0 else 'arm_l', (6 * k, 9, 0), STRAW, 5, 4, 0)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), STRAW, 1.4, .8, .7, .4, top=False, name='straw')
    for s in 'rl':
        x = 2 if s == 'r' else -2
        shell(m, 'leg_' + s, (x - 2, 0, -2), (4, 3, 4), STRAW, 2, .8, .3, .4, up=True, top=False, name='straw')
    block(m, 'body', (0, 20.5, 2.8), (20, 2, 1), OAK, name='pole')


@mob('Orchard Skitter')
def _(m):
    bark = M('#7a5a38', 'bark')
    spider(m, bark, back=bark, leg=M('#6b4d2f', 'bark'), eye='#ff9d2e', eye2='#ffd97a', knee=M('#94703f', 'bark'))
    shell(m, 'rear', (-5, 5, 3), (10, 8, 12), LEAF, 3.5, 1.6, .5, .4, name='leaves')
    for x, y, z, c in ((-2.5, 13, 6, '#d23c2c'), (2, 13, 9, '#e2622c'), (-1, 13, 12, '#d23c2c')):
        block(m, 'rear', (x, y, z), (3, 3, 3), M(c, 'smooth', 1.4), name='apple')
        block(m, 'rear', (x, y + 3, z), (1, 1, 1), OAK, name='stalk')
    for x, z in ((3.5, 5), (-3.5, 10), (3, 13)):
        tuft(m, 'rear', (x, 12.6, z), LEAF, 6, 5)
    flower(m, 'hi_head', (2, 13, -6), 'daisy', '#fbe9ee', core='#f0a8b8')


@mob('Thistle Creeper')
def _(m):
    creeper(m, M(gradient('#39592f', '#4c733a', '#608c46', '#78a556', '#98bf6c'), 'fur', 1.1), feet=M('#6b4f34', 'bark'), glow='#d27cf0', pupil='#b457d8')
    for x, z, c in ((-2, -1, '#b25fd6'), (2, 1, '#c77ae6'), (0, 3, '#9a49c2')):
        flower(m, 'hi_head', (x, 25.6, z), 'thistle', c, '#4f7a3a')
    tuft(m, 'hi_head', (-1, 26, 1), GRASS, 8, 4)
    shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), GRASS, 2, 1.2, .3, .4, name='grass')
    shell(m, 'body', (-4, 6, -2), (8, 12, 4), LEAF, 3, 2, .4, .4, name='leaves')
    P = [(4, 15, 0, 0, -45), (-4, 12, 0, 0, 45), (4, 9.5, 1, 0, -45), (-4, 16.5, -1, 0, 45), (1.5, 13, -2, -45, 0), (-2, 9, -2, -45, 0), (2, 15, 2, 45, 0), (-1, 10, 2, 45, 0)]
    spikes(m, 'body', M('#d9dca6', 'bone'), P, (1, 2, 1))


@mob('Firefly Creeper')
def _(m):
    night = M(gradient('#22352e', '#2e4a3a', '#3d6046', '#527a50', '#6f955b'), 'moss')
    creeper(m, night, feet=M('#4a3a2a', 'bark'), glow='#ffe45c', pupil='#fff6b0')
    brim(m, M('#3f5a35', 'leaf'), None, 14, (9, 2, 9), 6.8)
    for x, z in ((-5, -4), (5, 3), (4, -5)):
        flower(m, 'hi_head', (x, 25.6, z), 'firefly', '#5f8a40', core='#fff08a')
    vines(m, 'hi_head', LEAF, [(6, 25, 0, 90), (-6, 25, 2, 90), (0, 25, 6, 0)], 6, 5)
    jar = M('#cfe4d8', 'smooth')
    for i, at in enumerate(((-6, 20, -4), (7, 16, 2), (-5, 11, 5), (6, 27, -5), (2, 31, 4))):
        n = f'fly{i}'; m.bone(n, at, 'body'); m.sway(n, (2, 1.6, 2), 'position', beats=1 + i % 3, phase=i * .21, walk=1)
        block(m, n, at, (1, 1, 1), M(['#ffe86b', '#fff7bd'], 'smooth'), glow=15, name='firefly', edge=0)


# ------------------------------------------------------------ Westwood: old oaks, deep moss
@mob('Hollow Oak', reach=70)
def _(m):
    bark = M('#6a5136', 'bark', 1.1)
    zombie(m, bark, bark, bark, sleeve=0, hem=0, collar=False, pale=False, glow='#c8f06a', pupil='#f0ffc0',
           face=WOOD_FACE)
    b = [c for c in m.cubes if c.name == 'torso'][0].box
    stamp(b.front, "..kkkk..\n.kkddkk.\n.kddddk.\n.kddddk.\n.kkddkk.\n..kkkk..", dict(k=bark.ramp[0], d='#1d140c'), 0, 3)
    antlers(m, bark, M('#86693f', 'bark'), spread=3, reach=6, tines=2, y=7)
    for s in 'rl':
        k = 1 if s == 'r' else -1
        shell(m, 'arm_' + s, (4 if k > 0 else -8, 12, -2), (4, 12, 4), MOSS, 3, 1.6, .4, .4, name='moss')
        block(m, 'arm_' + s, (6 * k, 9.5, 0), (5, 4, 5), bark, name='fist')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), MOSS, 1.6, 1.2, .35, .4, name='moss')
    for x, z in ((-6, 0), (6, 1), (-4, 3), (4.5, -1)):
        tuft(m, 'hi_head', (x, 33 + abs(x) * .5, z), LEAF, 7, 6, 20)
    toadstool(m, 'body', (3, 20, -2.6), M('#c8793a'), MUSHSTEM, 3, 0, None); toadstool(m, 'body', (-4.4, 16, 0), M('#c8793a'), MUSHSTEM, 4, 0, None, cap_h=1)


@mob('Bracket Cap')
def _(m):
    skeleton(m, M('#a9a27c', 'bone', accent=M('#7c8a4c', 'moss'), density=.2), wear=DARKMOSS, glow='#e7f0a0', bowmat=OAK)
    fungus = M(gradient('#7a3d1e', '#a5592a', '#c97a38', '#dea05a', '#efc98e'), 'shell', 1.2)
    cap(m, fungus, GILL, size=12, h=2, spots=None)
    for at, s in (((4.5, 25, 1), 4), ((-5, 28, -1), 4), ((-4.6, 24.5, 2.5), 3)):
        toadstool(m, 'hi_head', at, fungus, MUSHSTEM, s, 0, None, cap_h=1)
    for at, s in (((4, 19, 0), 5), ((-4, 16, 1), 5), ((2, 21, 2.6), 4)):
        toadstool(m, 'body', at, fungus, MUSHSTEM, s, 0, None, cap_h=1)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), MOSS, 2, 1.8, .3, .4, name='moss')


@mob('Leafblind Scout')
def _(m):
    skeleton(m, M('#bdb391', 'bone'), wear=FOREST, glow='#b8e36a', bowmat=OAK, grip=LEATHER)
    cloak = M(gradient('#2f4224', '#3f5a2c', '#527436', '#698f43', '#86a955'), 'leaf', .9)
    hood(m, cloak, 8, 1.2, peak=True); mantle(m, cloak, 6, 2); cape(m, cloak, 15, jag=2.5)
    mask(m, M('#7b9a44', 'leaf'), "..k..k..\n.kk..kk.\n...kk...", dict(k='#3a4f22'), (6, 4), 3, -.2)
    for x, y, z, r in ((-4, 22, -3, 30), (4, 23, 0, -40), (3, 33, 2, 10), (-3, 33, 1, 60)):
        tuft(m, 'body' if y < 24 else 'hi_head', (x, y, z), LEAF, 5, 4, r)
    quiver(m)


def quiver(m, mat=None, fletch='#e6e2d6', y=15):
    mat = mat or LEATHER
    block(m, 'body', (2, y, 3.4), (3, 8, 3), mat, rot=(0, 0, 22.5), name='quiver')
    for i, x in enumerate((-1.6, -.6, .4)):
        block(m, 'body', (x, y + 8, 3 + i * .4), (1, 3, 1), M([shift(fletch, -.15), fletch], 'smooth'), rot=(0, 0, 22.5), name='arrow', edge=0)


@mob('Mossback Weaver')
def _(m):
    spider(m, M('#57503a', 'fur'), back=M('#5d6238', 'moss'), leg=M('#4b4331', 'fur'), eye='#d7ef62', eye2='#f4ffb8', knee=MOSS)
    shell(m, 'rear', (-5, 5, 3), (10, 8, 12), MOSS, 4.5, 2, .6, .5, name='moss')
    shell(m, 'hi_head', (-4, 5, -11), (8, 8, 8), MOSS, 2, 1.2, .4, .4, name='moss')
    block(m, 'rear', (0, 13, 9), (7, 2, 8), MOSS, name='hummock')
    for x, z in ((-3, 5), (3, 8), (-2, 12), (2.5, 13)):
        tuft(m, 'rear', (x, 14 if abs(x) < 3 else 13, z), GRASS, 6, 5, 20 + z * 7)
    toadstool(m, 'rear', (2, 14.8, 7), M('#b3382e'), MUSHSTEM, 4, 2); toadstool(m, 'rear', (-2, 14.6, 10), M('#b3382e'), MUSHSTEM, 3, 1)
    flower(m, 'rear', (-3, 14, 8), 'bell', '#e8edf5')


@mob('Puffball Creeper')
def _(m):
    stalk = M('#cdbfa4', 'bone', accent=M('#a58d6c'), density=.1)
    creeper(m, stalk, feet=M('#6f5a42', 'moss'), eye='#3a2b22', girth=0, head=M('#d8ccb2', 'bone'))
    cap(m, M(gradient('#a98d6c', '#c9b08a', '#e0cba6', '#eedfc2', '#faf2de'), 'smooth', 1.1), GILL, at=(0, 24.5, 0), size=14, h=4, spots='#8f7458')
    for at, s in (((2.6, 6, -4), 3), ((-3, 6, 4), 4), ((-2, 6, -5), 3)):
        block(m, 'leg_rf' if at[0] > 0 else ('leg_lb' if at[2] > 0 else 'leg_lf'), at, (s, s, s), M('#eadfc6', 'smooth', 1.2), name='puffball')
    for x, y, z in ((4.6, 12, 0), (-4.8, 9, 1)):
        block(m, 'body', (x, y, z), (3, 3, 3), M('#e6d8ba', 'smooth', 1.2), name='puffball')
    shell(m, 'body', (-4, 6, -2), (8, 12, 4), M('#efe6d2', 'cloth'), 3, 1.5, .8, .3, top=False, name='veil')


@mob('Briar Regent', arm_l=40, reach=66)
def _(m):
    zombie(m, M('#6e7f52'), M('#5b2f3c', 'cloth'), M('#3c2c30', 'cloth'), glow='#ff6a78', pupil='#ffc2c2', sleeve=7)
    briar = M('#5a4a30', 'bark')
    crown(m, briar, None, 5, 7.2, 4, .8)
    P = [(x, 24 + 11.5, z, rx, rz) for x, z, rx, rz in ((-4.6, -4.6, -22.5, 0), (4.6, -4.6, -22.5, 0), (0, -5, -22.5, 0), (4.8, 2, 0, -22.5), (-4.8, 2, 0, 22.5))]
    spikes(m, 'hi_head', M('#8a7a4e', 'bone'), P, (1, 3, 1))
    for x, z, c in ((-4, -5, '#c9314b'), (4.4, -4.6, '#e0485f'), (5, 3, '#c9314b'), (-5, 3, '#e0485f')):
        rose(m, 'hi_head', (x, 32.4, z), c)
    mantle(m, M('#4a6b34', 'leaf'), 4, 2); cape(m, M('#6d2a3c', 'cloth'), 16, trim='#b79a4c', jag=2)
    vines(m, 'body', M('#4f7a36', 'leaf'), [(4, 15, -2.6, 0), (-4, 14, -2.6, 0)], 7, 3)
    rose(m, 'body', (2.5, 20, -3), '#c9314b')


def rose(m, bone, at, color):
    b = box(m.rng, M(color, 'smooth', 1.4), 3, 2, 3)
    c = M(color).ramp
    stamp(b.top, "lml\nmdm\nlml", dict(l=c[4], m=c[2], d=c[0]))
    m.cube(bone, (at[0] - 1.5, at[1], at[2] - 1.5), (3, 2, 3), b, name='rose')
    block(m, bone, (at[0], at[1] - .6, at[2]), (2, 1, 2), LEAF, name='sepal', edge=0)


# ------------------------------------------------------------ Silverbirch: white bark, amber leaves
AMBER = M(gradient('#a3561a', '#cc7a22', '#e89c2d', '#f7bd48', '#ffdb77'), 'leaf')


@mob('Paperbark Walker', reach=74)
def _(m):
    zombie(m, BIRCH, BIRCH, BIRCH, sleeve=0, hem=0, collar=False, pale=False, face=WOOD_FACE, eye='#3b2c20', glow='#ffb940', pupil='#ffe29a')
    # Curling sheets of peeled bark over amber heartwood.
    inner = M('#c98f5a', 'bark')
    for c in m.cubes:
        if c.name in ('torso', 'leg', 'arm'):
            x = int(m.rng.integers(c.box.side.shape[1] - 4)); y = int(m.rng.integers(2, 7))
            c.box.side[y:y + 4, x:x + 2] = inner.paint(m.rng, 4, 2)
    curl = M('#efe9da', 'birch', .7)
    for bone, at, rot in (('body', (4.4, 14, -1), (0, 0, -22.5)), ('body', (-4.4, 18, 1), (0, 0, 22.5)), ('arm_r', (8.2, 15, 0), (0, 0, -22.5)), ('arm_l', (-8.2, 18, 0), (0, 0, 22.5)), ('leg_r', (4.2, 6, 0), (0, 0, -22.5))):
        m.plane(bone, (at[0], at[1], at[2] - 1.5), (3, 5), curl.paint(m.rng, 5, 3), axis='x', rot=rot, origin=at, name='peel')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), AMBER, 2, 1.4, .4, .4, name='leaves')
    for x, z, a in ((-2.5, -1, 20), (2, 1, 50), (0, 3, 80)):
        tuft(m, 'hi_head', (x, 31.8, z), AMBER, 7, 6, a)
    catkins(m, 'hi_head', [(5, 30, -1), (-5, 29, 1), (4.5, 30, 3)])


def catkins(m, bone, places, color='#e6c25a'):
    for i, (x, y, z) in enumerate(places):
        n = m.loose(f'catkin{i}', (x, y, z), bone, (8, 0, 8), phase=i * .3)
        block(m, n, (x, y - 5, z), (1, 5, 1), M(color, 'rough', 1.2), name='catkin', edge=0)


@mob('Catkin Watcher')
def _(m):
    skeleton(m, M('#d8ceb4', 'bone'), wear=M('#b98a3c', 'cloth'), glow='#ffd255', pupil='#fff3b8', bowmat=BIRCH)
    for x, z, a in ((-3, -2, 10), (2.5, -1, 60), (0, 2.5, 35)):
        tuft(m, 'hi_head', (x, 31.6, z), AMBER, 8, 7, a)
    catkins(m, 'hi_head', [(4.8, 32, -3), (-4.8, 32, -2), (5, 32, 2), (-5, 32, 3), (2, 32, 5)])
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), AMBER, 1.6, 1, .35, .5, name='leaves')
    mantle(m, AMBER, 3, 1.6); tail(m, M('#8f6a36', 'cloth'), 9)
    eyes = sprite(".o.\noyo\n.o.", dict(o='#4a3520', y='#ffd255'))
    for x, y in ((2.5, 18), (-5, 16)):
        m.plane('body', (x, y, -2.9), (3, 3), eyes, name='eyespot')


@mob('Whitehart Ranger')
def _(m):
    skeleton(m, M('#ece6d8', 'bone'), wear=M('#7b6346', 'cloth'), glow='#ffc46b', bowmat=BIRCH, grip=LEATHER)
    antlers(m, M('#d9c9a4', 'bone'), M('#f3ead2', 'bone'), spread=3, reach=7, tines=3, y=7)
    fur = M('#f4f0e6', 'fur')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), fur, 4, 1, .45, .3, name='pelt')
    block(m, 'hi_head', (0, 27.6, -5.4), (4, 3, 3), fur, name='muzzle'); block(m, 'hi_head', (0, 29.2, -7), (2, 1, 1), M('#3a2c26', 'smooth'), name='nose', edge=0)
    for k in (1, -1):
        block(m, 'hi_head', (5 * k, 29, 1), (3, 2, 1), fur, rot=(0, 0, -22.5 * k), name='ear', edge=0)
    mantle(m, fur, 4, 1.6); cape(m, M('#a8743c', 'cloth'), 15, trim='#f0e6cc'); quiver(m)


@mob('Birch Moth')
def _(m):
    fuzz = M(gradient('#8a7c66', '#b3a68d', '#d6ccb6', '#ebe4d4', '#fbf8ef'), 'fur')
    spider(m, fuzz, back=BIRCH, leg=M('#4b4038', 'fur'), eye='#2a1a14', eye2='#ffb940', knee=BIRCH)
    wings(m, M(gradient('#8b7a5e', '#c7b999', '#e3dac3', '#f5f0e2'), 'birch', .6), at=(0, 12.5, 3), w=15, h=14, shape='moth', eye=('#4a3726', '#ffb940', '#5a2c14'), amp=14, y_rot=20, beats=3)
    moth_wings(m)
    shell(m, 'hi_head', (-4, 5, -11), (8, 8, 8), fuzz, 5, 1.4, .6, .5, name='fluff')
    for k in (1, -1):
        feathers(m, 'hi_head', (2.4 * k, 12.6, -9), '#cfae6a', 1, 7)
        m.cubes[-1].rot = (22.5, 0, 0)


@mob('Sapwell Creeper')
def _(m):
    creeper(m, BIRCH, feet=M('#6b4d33', 'bark'), eye='#2c231d', glow='#ffc04a', pupil='#ffe39a')
    sap = M(gradient('#b4610f', '#dd8a17', '#f6ae2d', '#ffd167', '#ffedb0'), 'smooth', 1.5)
    crown(m, M('#c98f3d', 'bark'), None, 6, 7.2, 3, .7)
    shell(m, 'body', (-4, 6, -2), (8, 12, 4), sap, 2.5, 2.5, .35, .5, name='sap')
    shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), sap, 1.2, 1.2, .3, .5, name='sap')
    block(m, 'body', (0, 10, -3.4), (2, 2, 2), DARKIRON, name='spile'); block(m, 'body', (0, 10.4, -5), (1, 1, 2), IRON, name='spile', edge=0)
    n = m.loose('pail', (0, 10.4, -5.6), 'body', (9, 0, 5))
    block(m, n, (0, 6.4, -5.6), (3, 4, 3), WICKER, name='pail'); block(m, n, (0, 9.6, -5.6), (2, 1, 2), sap, glow=8, name='sap', edge=0)
    for x, z in ((-3, 0), (3, 2)):
        tuft(m, 'hi_head', (x, 26, z), AMBER, 6, 6)


@mob('Charcoal Burner')
def _(m):
    soot = M('#5b5450', accent=M('#2b2828'), density=.22)
    zombie(m, soot, M('#5d4030', 'cloth'), M('#33302f', 'cloth'), shoe=DARKLEATHER, glow='#ff9a3c', pupil='#ffd08a', sleeve=8)
    hood(m, M('#3d3532', 'cloth'), 8); coat(m, M('#6e4b31', 'cloth'), 9); gloves(m, DARKLEATHER)
    b = block(m, 'body', (0, 13, 4.8), (9, 9, 5), WICKER, name='basket')
    coal = M(['#17151a', '#26232a', '#3a353d', '#544c52'], 'stone')
    for x, y, z in ((-2.4, 21.4, 4), (1.6, 21.6, 5.2), (0, 23, 4.6)):
        block(m, 'body', (x, y, z), (3, 3, 3), coal, name='coal')
    for x, z in ((2.6, 3.4), (-1, 6)):
        block(m, 'body', (x, 22, z), (1, 1, 1), M(['#ff7a1f', '#ffd057'], 'smooth'), glow=14, name='ember', edge=0)
    straps(m, DARKLEATHER, cross=True)


# ------------------------------------------------------------ Stormcrown: slate, lichen, lightning
STORM = M(gradient('#37424f', '#4b5a69', '#647686', '#8395a3', '#a7b7c2'), 'stone')


@mob('Cairn Keeper')
def _(m):
    skeleton(m, M('#a3aab0', 'bone'), wear=M('#56646f', 'cloth'), glow='#9feaff', pupil='#e5fbff', bowmat=STORM)
    cairn(m, 'hi_head', (0, 31.8, 0), [STORM, STONE, SLATE], ((8, 3, 7), (6, 2, 6), (5, 2, 4), (3, 2, 3), (2, 1, 2)))
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), LICHEN, 1, 1.2, .3, .4, name='lichen')
    pauldrons(m, STORM, (5, 3, 5)); mantle(m, M('#6d7a56', 'cloth'), 5)
    for x, y in ((1, 17), (-2, 16)):
        block(m, 'body', (x, y, -2.6), (2, 2, 1), STONE, name='charm')


@mob('Lichen Surveyor')
def _(m):
    zombie(m, M('#8a988a', accent=M('#b7c08f', 'moss'), density=.2), M('#5b6c7c', 'cloth'), M('#3d4754', 'cloth'), shoe=DARKLEATHER, sleeve=8)
    visor(m, BRASS, '#b4faff', 2.5, 9, DARKLEATHER, 3)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), LICHEN, 2, 1.6, .4, .4, name='lichen')
    coat(m, M('#7c8794', 'cloth'), 10, trim='#c9d2d8'); pack(m, M('#76684a', 'cloth'), LEATHER, roll=M('#5d7f8f', 'cloth'))
    # Folded tripod on the pack.
    for x, r in ((-2, 22.5), (0, 0), (2, -22.5)):
        block(m, 'body', (x * .6 + 3.5, 20, 7), (1, 11, 1), OAK, rot=(0, 0, r), name='tripod', edge=0)
    for x, z in ((-2, 1), (2.5, -1)):
        tuft(m, 'hi_head', (x, 32, z), LICHEN, 4, 3)


@mob('Crag Leaper')
def _(m):
    spider(m, M('#6d7883', 'fur'), back=STORM, leg=M('#505b67', 'fur'), eye='#8ff0ff', eye2='#e2fcff', knee=STONE)
    horns(m, M('#b7a788', 'bone'), M('#d9cdb0', 'bone'), 'ram', y=6, spread=4.6, z=0)
    for at, s in (((0, 12.8, 6), (7, 3, 5)), ((1, 12.8, 11), (6, 2, 5)), ((-.5, 15.6, 6), (4, 2, 3))):
        block(m, 'rear', at, s, STORM, rot=(0, 22.5 if s[0] == 6 else 0, 0), name='crag')
    shell(m, 'hi_head', (-4, 5, -11), (8, 8, 8), M('#cfd5d6', 'fur'), 3, 1.6, .5, .5, name='wool')
    for x, z in ((3.5, 4.5), (-3.6, 9)):
        tuft(m, 'rear', (x, 13, z), LICHEN, 4, 3)


@mob('Squall Creeper')
def _(m):
    cloud = M(gradient('#4a5868', '#64758a', '#8496a8', '#aab9c6', '#d3dde4'), 'snow', 1.3)
    creeper(m, cloud, feet=M('#3b4655', 'cloth'), glow='#a8f6ff', pupil='#f2ffff', girth=0)
    for at, s in (((0, 25.6, 0), (11, 3, 10)), ((2, 28.4, 1), (8, 3, 7)), ((-3, 28, -1), (5, 2, 5))):
        block(m, 'hi_head', at, s, cloud, name='cloud')
    bolt = sprite("...yy\n..yy.\n.yyy.\nyyyy.\n..yy.\n.yy..\n.y...\ny....", dict(y='#eaffff'))
    bolt[2:5, 1:3, :3] = rgb('#8ceeff')
    for x, y, z, a in ((6.5, 15, -1, 0), (-6.8, 11, 1, 0), (1, 14, 4.6, 0)):
        card(m, 'body', (x, y - 4, z), bolt, a, glow=15, name='bolt')
    ringy = M('#c8d8e2', 'snow')
    n = 'gale'; m.bone(n, (0, 8, 0), 'body'); m.spin(n, 'y')
    for a in (0, 90, 180, 270):
        block(m, n, (0, 8, -6.5), (5, 1, 1), ringy, rot=(0, a, 0), origin=(0, 8, 0), name='gust', edge=0)


@mob('Hailstone Creeper')
def _(m):
    hail = M(gradient('#7d93a8', '#9db2c4', '#bfd0dd', '#dce7ee', '#f5fafc'), 'stone', .9)
    creeper(m, STORM, feet=hail, glow='#c8f4ff', pupil='#ffffff', face=GLARE)
    cairn(m, 'hi_head', (0, 25.8, 0), [hail, ICE], ((8, 4, 8), (5, 3, 5), (3, 2, 3)), .6)
    for bone, at, s in (('body', (4.4, 13, 0), 4), ('body', (-4.6, 9, 1), 4), ('body', (2, 9, -2.8), 3), ('body', (-2, 15, 2.6), 4), ('leg_rf', (3, 5.6, -4), 3), ('leg_lb', (-3, 5.6, 4), 3)):
        block(m, bone, at, (s, s, s), hail, rot=(0, 22.5, 0), name='hailstone')
    shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), SNOW, 2, 1.2, .4, .4, name='rime')


@mob('Gale Herald')
def _(m):
    skeleton(m, M('#c3ccd3', 'bone'), wear=M('#48607a', 'cloth'), glow='#b4faff', bowmat=M('#dfe6ea', 'bone'))
    wings(m, M(gradient('#4f6478', '#7d93a6', '#b3c3cf', '#e3ebf0'), 'fur'), at=(0, 22, 2.4), w=14, h=15, shape='feather', amp=13, y_rot=32)
    for k in (1, -1):
        feathers(m, 'hi_head', (3.9 * k, 28, 1), '#dfe8ee', 2, 7, tip='#7fb4d6', fan=25)
    chestplate(m, M('#7891a5', 'metal'), 6, emblem=".yy.\nyyyy\n.yy.", colors=dict(y='#eaffff'))
    tail(m, M('#3f5a78', 'cloth'), 10)
    horn = BRASS
    block(m, 'arm_l', (-5, 8, 0), (1, 5, 1), horn, name='horn', edge=0); block(m, 'arm_l', (-5, 6, 0), (3, 2, 3), horn, name='horn')


# ------------------------------------------------------------ Blackmere: peat, reeds and lamps
PEAT = M('#4a3b28', 'moss'); SLIME = M('#6c8a3c', 'smooth', 1.3); REED = M('#8b9a4e', 'fur')
LILY = M(gradient('#2e5a2a', '#3f7433', '#559041', '#78ad56'), 'leaf', .8)


@mob('Peat Cutter', arm_r=28)
def _(m):
    zombie(m, M('#7c8a52', accent=PEAT, density=.16), M('#6a5a3a', 'cloth'), M('#453a28', 'cloth'), shoe=PEAT, sleeve=7, glow='#d8f08a', pupil='#f4ffc8')
    hood(m, M('#5a6138', 'cloth'), 8, peak=True); mantle(m, M('#5a6138', 'cloth'), 5)
    boots(m, PEAT, 5)
    for i, (x, y, z) in enumerate(((0, 13, 4.2), (.6, 16, 4.5), (-.4, 19, 4.1))):
        block(m, 'body', (x, y, z), (8, 3, 4), PEAT, name='turf')
        if i == 2:
            tuft(m, 'body', (x, 22, z), REED, 8, 5, 10)
    straps(m, ROPE, cross=True)
    # Slane: the long cutting spade.
    block(m, 'arm_r', (6, 12, -3), (1, 1, 14), OAK, name='shaft', edge=0); block(m, 'arm_r', (6, 11.5, -11.5), (3, 1, 5), DARKIRON, name='blade', edge=0)


@mob('Rootblind Archer')
def _(m):
    skeleton(m, M('#9fa076', 'bone', accent=M('#5d7340', 'moss'), density=.28), wear=PEAT, face="........\n........\n........\n.kk..kk.\n.kk..kk.\nb..nn..b\n.mmmmmm.\n.b.b.b.b", bowmat=DARKOAK, grip=MOSS)
    root = M('#5c4630', 'bark')
    antlers(m, root, root, spread=3, reach=6, tines=3, y=7, moss=MOSS)
    b = box(m.rng, root, 8, 3, 8, edge=0); hole = noise(m.rng, 3, 32, 1.2, 2) < .34; b.side[hole] = 0
    m.cube('hi_head', (-4, 27, -4), (8, 3, 8), b, inflate=.45, name='roots')
    vines(m, 'hi_head', M('#6d5638', 'bark'), [(3, 27, -4.6, 0), (-2, 27, -4.6, 0), (4.7, 28, 1, 90), (-4.7, 28, -1, 90)], 6, 3)
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), DARKMOSS, 4, 2.5, .4, .5, name='moss')
    toadstool(m, 'body', (4.5, 22.6, 0), M('#9a6b8c'), MUSHSTEM, 4, 2); toadstool(m, 'hi_head', (-3, 32, 2), M('#9a6b8c'), MUSHSTEM, 3, 2)


@mob('Siltmask Diver')
def _(m):
    drowned(m, M('#5e7a5c'), M('#514a30', 'cloth'), SILT, eye='#e4f7a0')
    mask(m, M('#a9956b', 'bone'), "dd....dd\nd.kkkk.d\n.kggkggk\n.kggkggk\n..kkkk..\nl.k..k.l\n.l.kk.l.\n..llll..".replace('d', 'd'), dict(d='#7b6a46', k='#4a3d28', g='#c4f397', l='#c9b98c'))
    for x in (-2, 1):
        block(m, 'hi_head', (x + .5, 22, -5.6), (1, 3, 1), REED, rot=(0, 0, 0), name='reed', edge=0)
    block(m, 'hi_head', (3.4, 28, -5), (1, 9, 1), REED, name='snorkel', edge=0)
    lily(m, 'hi_head', (0, 32.2, 0), 10, True); vines(m, 'body', REED, [(4, 23, 0, 90), (-4, 23, 0, 90)], 9, 4)


SILT = M('#6a6a48', 'moss')


def drowned(m, skin, cloth, layer=None, eye='#8ff0e0', pupil=None, pants=None, hem=8, sleeve=4, growth=True, **kw):
    """Waterlogged zombie with a torn, algae-heavy outer layer."""
    zombie(m, skin, cloth, pants or cloth.but(colors=np.array([shift(c, -.05) for c in cloth.ramp])), glow=eye, pupil=pupil or shift(eye, .12), sleeve=sleeve, hem=hem, **kw)
    if layer is not None:
        shell(m, 'body', (-4, 12, -2), (8, 12, 4), layer, 6, 3.2, .28, .5, name='algae')
        for s, x in (('r', 4), ('l', -8)):
            shell(m, 'arm_' + s, (x, 12, -2), (4, 12, 4), layer, 2.5, 2, .28, .5, name='algae')
        if growth:
            shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), layer, 2.2, 1.8, .3, .5, name='algae')


def lily(m, bone, at, size=10, bloom=False, glow=0):
    img = LILY.paint(m.rng, size, size, True)
    jj, ii = np.mgrid[0:size, 0:size]; c = (size - 1) / 2
    img[(jj - c) ** 2 + (ii - c) ** 2 > (size / 2) ** 2 + .3] = 0
    img[(abs(ii - c) < 1) & (jj > c)] = 0
    m.plane(bone, (at[0] - size / 2, at[1], at[2] - size / 2), (size, size), img, axis='y', name='lily')
    if bloom:
        for a in (0, 45):
            card(m, bone, (at[0] + 1.5, at[1], at[2]), sprite("p.p.p\nwpwpw\n.www.", dict(p='#f2b6d0', w='#fbe6ee')), a, cross=True, name='bloom', glow=glow)


@mob('Lily Pad Lurker')
def _(m):
    frog = M(gradient('#2d4a27', '#3f6330', '#567f3c', '#77a04c', '#a0c168'), 'smooth', 1.5, accent=M('#39572c'), density=.12)
    spider(m, frog, back=frog, leg=M('#4d6a33', 'smooth', 1.2), eye='#ffd84a', eye2='#fff2a3', knee=M('#98b659'))
    lily(m, 'rear', (0, 13.3, 8), 15); lily(m, 'rear', (1, 13.8, 8), 9, True); lily(m, 'hi_head', (0, 13.2, -7), 10)
    vines(m, 'rear', REED, [(5.3, 12, 5, 90), (-5.3, 12, 9, 90), (5.3, 12, 12, 90), (0, 11, 15.2, 0)], 6, 5)
    for k in (1, -1):
        block(m, 'hi_head', (2.6 * k, 12.4, -9), (3, 2, 3), frog, name='brow')
        m.plane('hi_head', (2.6 * k - 1, 12.6, -10.55), (2, 1), sprite("yk", dict(y='#ffd84a', k='#20240f')), glow=12, name='eye'); m.cubes[-1].faces = ('north',)


@mob('Leech Creeper')
def _(m):
    hide = M(gradient('#231a1c', '#35272a', '#4b373a', '#664a4c', '#866263'), 'smooth', 1.6)
    creeper(m, hide, feet=PEAT, glow='#c4f397', pupil='#eaffd0', belly=SLIME, face=WIDE_CREEPER)
    leech = M(gradient('#1a1216', '#33202a', '#532f3c', '#7d4752'), 'shell', 1.3)
    for i, (x, y, z, a) in enumerate(((4.2, 16, -1, 0), (-4.2, 14, 1, 1), (2, 10, -2.3, 2), (-2, 18, 4.2, 2), (4.2, 24, 2, 0), (-4.2, 23, -2, 1))):
        n = m.loose(f'leech{i}', (x, y, z), 'body' if y < 18 else 'hi_head', (10, 6, 10), beats=2, phase=i * .17)
        k = 1 if x > 0 else -1
        for j, s in enumerate((2, 2, 1)):
            block(m, n, (x + (k * j * .8 if a < 2 else 0), y - 2 * j - 2, z + (0 if a < 2 else (-.6 * j if z < 0 else .6 * j))), (s, 2, s), leech, name='leech', edge=0)
    shell(m, 'body', (-4, 6, -2), (8, 12, 4), SLIME, 2.5, 2.2, .3, .5, name='slime'); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), SLIME, 1.5, 1.5, .3, .5, name='slime')
    tuft(m, 'hi_head', (-1, 26, 1), REED, 7, 6)


@mob('Fen Lamplighter')
def _(m):
    skeleton(m, M('#a4a67e', 'bone', accent=M('#6a7d46', 'moss'), density=.22), wear=M('#39402c', 'cloth'), glow='#c4f397', pupil='#f0ffd8', bowmat=DARKOAK)
    cloak = M('#3a4630', 'cloth')
    hood(m, cloak, 8, peak=True); mantle(m, cloak, 6); cape(m, cloak, 16, jag=2.6)
    block(m, 'body', (7.4, 10, 2.4), (1, 26, 1), OAK, name='pole', edge=0); block(m, 'body', (7.4, 35, -1.4), (1, 1, 8), OAK, name='pole', edge=0)
    lantern(m, 'body', (7.4, 35, -4.8), DARKIRON, '#b9f56a', 2); toadstool(m, 'body', (-4.6, 22, 0), M('#8fb84a'), MUSHSTEM, 3, 1)
