"""Glacier, Snowpine, Shiverfjord, Dunesea, Aurum and Verdhollow."""
from kit import *
from mobs_a import AMBER, drowned, lily, quiver, rose

# ------------------------------------------------------------ Glacier
FROSTBONE = M(gradient('#6d8aa3', '#8ea9bd', '#b1c7d5', '#d2e1e9', '#eef5f8'), 'bone')
DEEPICE = M(gradient('#25508f', '#3a70b3', '#5a95d2', '#85bbe9', '#b8ddf7', '#e6f6ff'), 'crystal', 1.1)
FROSTSKIN = M('#7fa3ad')
PARKA = M('#8c5f3e', 'cloth'); FURTRIM = M('#e9e2d4', 'fur')


def stray_rags(m, mat, legs=True):
    """Torn strips over an open ribcage, the way strays wear theirs."""
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), mat, 9, 3, .3, .35, name='rags')
    for s, x in (('r', 4), ('l', -6)):
        shell(m, 'arm_' + s, (x, 12, -1), (2, 12, 2), mat, 6, 2.5, .3, .4, name='rags')
        if legs:
            shell(m, 'leg_' + s, (1 if s == 'r' else -3, 0, -1), (2, 12, 2), mat, 7, 2.5, .3, .4, name='rags')


def snowcap(m, size=3, inflate=.5, jag=1.4):
    x, y, z = head_at(m)
    c = shell(m, m.head, (x - 4, y, z - 4), (8, 8, 8), SNOW, size, jag, inflate, .4, name='snow')
    return c


@mob('Rime Lantern')
def _(m):
    skeleton(m, FROSTBONE, glow='#bff3ff', pupil='#ffffff', bowmat=DEEPICE)
    stray_rags(m, M('#4a6f8c', 'cloth')); hood(m, M('#426583', 'cloth'), 8, peak=True); snowcap(m, 1.4, .8)
    block(m, 'body', (-7.4, 12, 2.4), (1, 25, 1), M('#5b6f86', 'bark'), name='crook', edge=0); block(m, 'body', (-7.4, 36, -1), (1, 1, 7), M('#5b6f86', 'bark'), name='crook', edge=0)
    lantern(m, 'body', (-7.4, 36, -4), DEEPICE, '#9feaff', 2, level=15)
    icicles(m, 'body', ICE, [(-7.4, 36, 0, 4), (-7.4, 36, 2, 3)])
    mantle(m, SNOW, 2, 1.6, .75)


@mob('Snowbound Porter', reach=60)
def _(m):
    zombie(m, FROSTSKIN, PARKA, M('#4d5a66', 'cloth'), shoe=DARKLEATHER, sleeve=10)
    hood(m, PARKA, 8); coat(m, PARKA, 11, trim='#efe7d8', opening=False); gloves(m, M('#5a4030', 'cloth')); snowcap(m, 1.6, .85)
    ring = drape(m.rng, FURTRIM, 8, 8, 2, 8, 0, 0, top=True); ring.front[1:7, 1:7] = 0; ring.back[:] = 0
    m.cube('hi_head', (-4, 24, -5.2), (8, 8, 2), ring, inflate=.75, name='ruff')
    pack(m, M('#4c6b86', 'cloth'), LEATHER, (10, 13, 6), 12, roll=RED)
    block(m, 'body', (0, 28, 5), (11, 2, 5), SNOW, name='snow'); block(m, 'body', (6.2, 14, 5), (2, 5, 4), BROWN, name='pouch')
    for k in (1, -1):
        m.plane('body', (5.3 * k, 13, 8.6), (4, 14), snowshoe(m), name='snowshoe', rot=(0, 0, 0))


def snowshoe(m):
    img = np.zeros((14, 4, 4), np.uint8)
    img[:] = [*rgb('#8a6238').astype(int), 255]
    img[2:12, 1:3] = 0; img[(4, 7, 10), 1:3] = [*rgb('#d9c39a').astype(int), 255]; img[0, (0, 3)] = img[-1, (0, 3)] = 0
    return img


@mob('Frostglass Archer')
def _(m):
    glass = M(gradient('#3d79b8', '#64a3d8', '#93caee', '#c3e7fa', '#eefaff'), 'crystal', 1.1)
    skeleton(m, glass, glow='#ffffff', eye='#16365e', bowmat=DEEPICE, grip=SNOW, limbs=glass)
    crystals(m, 'hi_head', (0, 31.5, 1), DEEPICE, 5, 7, 3, glow=4)
    for x, r in ((5.5, -22.5), (-5.5, 22.5)):
        crystals(m, 'body', (x, 23, 0), glass, 3, 4, 1.4, lean=(0, 0, r))
    stray_rags(m, M('#b8d8ea', 'cloth'), False); snowcap(m, 1.5, .4)
    icicles(m, 'body', ICE, [(x, 12.4, z, n) for x, z, n in ((-3, -1.6, 4), (-1, -1.7, 3), (1.4, -1.7, 5), (3, -1.5, 3), (2, 1.6, 4), (-2, 1.6, 5))])


@mob('Blue Ice Scuttler')
def _(m):
    ice = M(gradient('#1f4687', '#2f64ad', '#4d8bd0', '#78b3e8', '#b4dcf8'), 'ice', 1.1)
    spider(m, ice, back=ice, leg=M(gradient('#2b5a9c', '#4583c4', '#71aee2', '#a9d6f5'), 'crystal'), eye='#dffaff', eye2='#ffffff', knee=SNOW, fang='#e6f6ff')
    crystals(m, 'rear', (0, 12.6, 9), DEEPICE, 6, 8, 4, glow=5); crystals(m, 'rear', (2.5, 12.6, 5), ICE, 3, 4, 2)
    shell(m, 'rear', (-5, 5, 3), (10, 8, 12), SNOW, 2, 1.5, .4, .4, name='snow'); snowcap(m, 1.6, .4)
    for n in '1234':
        for s in 'rl':
            k = 1 if s == 'r' else -1
            spikes(m, 'leg_' + s + n, ICE, [(12 * k, 9.8, {'1': -1, '2': 0, '3': 1, '4': 2}[n], 0, -22.5 * k)], (1, 3, 1))


@mob('Hoarfrost Creeper')
def _(m):
    fluff = M(gradient('#a8bfd6', '#c3d6e6', '#dde9f2', '#f0f6fa', '#ffffff'), 'fur', 1.1)
    creeper(m, fluff, feet=ICE, eye='#4a6488', glow='#5fa8e8', pupil='#8fd0ff')
    horns(m, DEEPICE, ICE, 'ram', y=4.6, spread=4.8)
    for bone, at, size, n in (('hi_head', (-4, 18, -4), (8, 8, 8), 7), ('body', (-4, 6, -2), (8, 12, 4), 10)):
        shell(m, bone, at, size, fluff, n, 2, .7, .6, name='fleece')
    for b, x, z in (('leg_rf', 0, -6), ('leg_lf', -4, -6), ('leg_rb', 0, 2), ('leg_lb', -4, 2)):
        shell(m, b, (x, 0, z), (4, 6, 4), fluff, 3, 1.3, .55, .5, name='fleece')
    icicles(m, 'hi_head', ICE, [(-2.6, 18.2, -3.6, 3), (2.8, 18.2, -3.8, 4), (3.8, 18.2, 2, 3), (-3.8, 18.2, 1, 4)])
    tuft(m, 'hi_head', (0, 26, 0), SNOW, 6, 3)


@mob('Whiteout Watcher')
def _(m):
    skeleton(m, FROSTBONE, glow='#7fd4ff', wear=M('#e8eef2', 'cloth'), bowmat=M('#cfe0ea', 'bone'))
    white = M(gradient('#b4c6d4', '#cfdce6', '#e5edf2', '#f6fafc'), 'cloth')
    hood(m, white, 8, opening=(1, 7, 3), peak=True); mantle(m, white, 8, 2.4); cape(m, white, 17, jag=2.6)
    b = Box(8, 3, 1); b.front[:] = M('#9c7a4e', 'plank').paint(m.rng, 3, 8); b.front[1, 1:3] = b.front[1, 5:7] = [20, 34, 54, 255]
    m.cube('hi_head', (-4, 27, -5), (8, 3, 1), b, name='slit_goggles'); card(m, 'hi_head', (3, 30, 5.5), hanging(m.rng, M('#4f86ad', 'cloth'), 3, 9), 0, hang=True, name='scarf')
    tail(m, white, 10)


# ------------------------------------------------------------ Snowpine
NEEDLE = M(gradient('#1f3a30', '#2d5040', '#3d6a50', '#558565', '#7ba487'), 'fur'); SNOWNEEDLE = M(NEEDLE.ramp, 'fur', accent=SNOW, density=.22)
PITCH = M(gradient('#15100f', '#241a17', '#382823', '#5a4030', '#95683c'), 'smooth', 1.8)


def bough(m, bone, at, w=9, h=5, yaw=0, tilt=-45, mat=None):
    """Needled branch sloping away from the body."""
    img = hanging(m.rng, mat or SNOWNEEDLE, w, h, 1.8, .5)
    x, y, z = at
    m.plane(bone, (x - w / 2, y - h, z), (w, h), img, rot=(tilt, yaw, 0), origin=at, name='bough')


@mob('Pinecone Sentry')
def _(m):
    cone = M(gradient('#4a2f1e', '#6a4529', '#8d6138', '#b38450', '#d7ad78'), 'scale', 1.3)
    skeleton(m, M('#b3a488', 'bone'), wear=NEEDLE, glow='#ffac53', pupil='#ffe0ae', bowmat=SPRUCE)
    for y, s in ((31, 9), (33, 7), (35, 5), (37, 3)):
        block(m, 'hi_head', (0, y, 0), (s, 2, s), cone, rot=(0, 22.5 if s in (7, 3) else 0, 0), name='cone')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), cone, 2, 1, .5, 0, name='scales')
    pauldrons(m, cone, (5, 3, 5)); chestplate(m, cone, 7)
    for yaw in (0, 90, 180, 270):
        bough(m, 'hi_head', (0, 32, 0), 10, 6, yaw + 45)


@mob('Pitchwood Trapper', arm_l=36)
def _(m):
    zombie(m, M('#7f8f78'), M('#8a4436', 'cloth', accent=M('#3c2f30', 'cloth'), density=.3, size=2.2), M('#4c3b2c', 'cloth'), shoe=DARKLEATHER, sleeve=9, glow='#ffac53')
    fur = M('#7b5738', 'fur')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), fur, 3, .6, .6, 0, name='hat')
    for k in (1, -1):
        block(m, 'hi_head', (5 * k, 24.5, .5), (1, 6, 4), fur, name='earflap')
    block(m, 'hi_head', (0, 29, -5), (6, 3, 1), M('#a3805a', 'fur'), name='flap'); n = m.loose('tail', (0, 30, 4.6), 'hi_head', (8, 10, 0))
    block(m, n, (0, 21, 5.6), (3, 9, 3), M(gradient('#4c3424', '#7b5738', '#a07a52'), 'strata', 1.4), name='raccoon_tail')
    coat(m, M('#6b4c33', 'cloth'), 8, trim='#b79468'); belt(m, DARKLEATHER, pouch=LEATHER)
    jaw = trap(m, 'arm_l', (-6, 8, 0)); bough(m, 'body', (0, 23, 3), 9, 7, 180, -22.5, NEEDLE)


def trap(m, bone, at):
    x, y, z = at
    b = Box(6, 2, 6)
    for view in (b.front, b.back, b.right, b.left):
        view[1] = [*DARKIRON.ramp[2], 255]; view[0, ::2] = [*IRON.ramp[4], 255]
    m.cube(bone, (x - 3, y, z - 3), (6, 2, 6), b, name='trap')
    block(m, bone, (x, y, z), (3, 1, 3), DARKIRON, name='plate', edge=0); block(m, bone, (x, y + 1, z), (1, 4, 1), IRON, name='chain', edge=0)


@mob('Needleglen Tick')
def _(m):
    spider(m, M('#4f4436', 'fur'), back=NEEDLE, leg=M('#3f352b', 'fur'), eye='#ffac53', eye2='#ffe6b8', knee=NEEDLE, size=(12, 9, 12))
    shell(m, 'rear', (-6, 5, 3), (12, 9, 12), SNOWNEEDLE, 4, 1.8, .5, .4, name='needles')
    for z, yaw in ((5, 0), (8, 0), (11, 0)):
        for k in (1, -1):
            bough(m, 'rear', (1 * k, 15.6 - abs(z - 8) * .2, z), 6, 8, 90 * k, -50)
    antlers(m, SPRUCE, SPRUCE, spread=2.6, reach=5, tines=2, y=7)
    spikes(m, 'rear', SPRUCE, [(0, 13.6, 8, 0, 0)], (1, 5, 1)); bough(m, 'rear', (0, 18, 8), 5, 4, 0); bough(m, 'rear', (0, 18, 8), 5, 4, 180); snowcap(m, 1.4, .35)


@mob('Pitch Creeper')
def _(m):
    creeper(m, SPRUCE, feet=PITCH, glow='#ff9a3a', pupil='#ffd79a', face=JACK_CREEPER)
    for bone, at, size, n in (('hi_head', (-4, 18, -4), (8, 8, 8), 3), ('body', (-4, 6, -2), (8, 12, 4), 4)):
        shell(m, bone, at, size, PITCH, n, 2.4, .45, .55, name='pitch')
    for yaw in (20, 110, 200, 290):
        bough(m, 'hi_head', (0, 33, 0), 7, 8, yaw, -42); bough(m, 'hi_head', (0, 29.4, 0), 11, 9, yaw + 45, -50)
    block(m, 'hi_head', (0, 25.5, 0), (2, 8, 2), SPRUCE, name='trunk'); block(m, 'hi_head', (0, 33, 0), (1, 3, 1), NEEDLE, name='tip', edge=0)


@mob('Elkhide Walker', reach=72)
def _(m):
    hide = M('#7a5a3e', 'fur'); light = M('#b99a72', 'fur')
    zombie(m, M('#7e8a7c'), hide, M('#54402f', 'cloth'), shoe=hide, sleeve=9, glow='#ffc27a')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), hide, 5, .8, .6, .2, name='pelt')
    block(m, 'hi_head', (0, 28.4, -6.6), (5, 4, 5), light, name='muzzle'); block(m, 'hi_head', (0, 30, -9.3), (3, 2, 1), M('#2a1f1c', 'smooth'), name='nose', edge=0)
    for k in (1, -1):
        block(m, 'hi_head', (5.4 * k, 29.6, 1), (3, 2, 1), hide, rot=(0, 0, 22.5 * k), name='ear', edge=0); m.plane('hi_head', (2.6 * k - .5, 31.2, -4.72), (1, 1), np.array([[[20, 16, 18, 255]]], np.uint8), name='eye')
    antlers(m, M('#a58a63', 'bone'), M('#d8c7a0', 'bone'), spread=3, reach=8, tines=3, y=8)
    mantle(m, light, 5, 1.8, .8); cape(m, hide, 16, jag=1.8); belt(m, DARKLEATHER, '#d8c7a0')
    for x in (-2, 0, 2):
        block(m, 'body', (x, 17, -3.2), (1, 2, 1), M('#ece2c6', 'bone'), name='tooth', edge=0)


@mob('Snowshoe Hunter')
def _(m):
    skeleton(m, M('#c9c4b4', 'bone'), wear=M('#3f5d66', 'cloth'), bowmat=SPRUCE, grip=RED)
    visor(m, M('#8c6a44', 'plank'), '#ffac53', 2.6, 10, DARKLEATHER, 3); snowcap(m, 2, .5)
    for s, x in (('r', 2), ('l', -2)):
        img = np.zeros((11, 6, 4), np.uint8); img[:] = [*rgb('#8a6238').astype(int), 255]
        img[1:10, 1:5] = 0; img[2:9:2, 1:5] = [*rgb('#d9c39a').astype(int), 255]; img[4:7, 2:4] = [*rgb('#5a4030').astype(int), 255]; img[0, (0, 5)] = img[-1, (0, 5)] = 0
        m.plane('leg_' + s, (x - 3, .2, -6), (6, 11), img, axis='y', name='snowshoe')
    coat(m, M('#4f7480', 'cloth'), 10, trim='#eef2f2', skirt=6); mantle(m, FURTRIM, 2, 1.2, .8); quiver(m, SPRUCE, '#c34a3a')


# ------------------------------------------------------------ Shiverfjord
NAVY = M('#2f4a6d', 'cloth'); SEASKIN = M('#5f93a0'); KELP = M('#4a6b3a', 'moss'); OILSKIN = M('#c9a13c', 'cloth'); RUSTIRON = M('#7d5a4a', 'metal', accent=M('#b06a3c', 'metal'), density=.25)
SEALHIDE = M(gradient('#33424f', '#465b6b', '#5e7787', '#7f99a6', '#a9bfc8'), 'smooth', 1.3)


@mob('Ice Keel Diver')
def _(m):
    drowned(m, SEASKIN, NAVY, KELP, eye='#d9fbff')
    crystals(m, 'hi_head', (0, 31, 0), DEEPICE, 5, 6, 3, glow=3)
    for y, z, s in ((20, 2.6, 5), (16, 2.6, 4), (13, 2.6, 3)):
        block(m, 'body', (0, y, z + 1), (1, 3, s), ICE, rot=(-22.5, 0, 0), origin=(0, y, z), name='keel')
    for s in 'rl':
        k = 1 if s == 'r' else -1
        shell(m, 'arm_' + s, (4 if k > 0 else -8, 12, -2), (4, 12, 4), ICE, 4, 1.8, .45, .4, up=True, name='ice')
    snowcap(m, 1.2, .5); icicles(m, 'body', ICE, [(-3, 12, -2.3, 4), (2.6, 12, -2.3, 3), (3.4, 12, 2, 5)])


@mob('Barnacled Pilot')
def _(m):
    drowned(m, M('#6b948f'), NAVY, None, eye='#ffe9a0', hem=9, sleeve=8)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), NAVY, 2, .3, .5, 0, name='cap'); block(m, 'hi_head', (0, 30.4, 0), (10, 3, 10), M('#e8e4d6', 'cloth'), name='cap_top')
    block(m, 'hi_head', (0, 29.8, -6), (8, 1, 3), DARKLEATHER, name='peak'); block(m, 'hi_head', (0, 30.6, -5.2), (2, 2, 1), GOLD, name='badge', edge=0)
    coat(m, NAVY, 11, skirt=8, trim='#d0a84e')
    for y in (15, 17.5, 20):
        for x in (-1.6, 1.6):
            block(m, 'body', (x, y, -2.6), (1, 1, .6), GOLD, name='button', edge=0)
    barnacles(m, 'hi_head', [(-4.6, 26, 1), (4.6, 28, 2), (-2, 33.2, 3), (3, 33.2, -2)]); barnacles(m, 'arm_r', [(8, 20, 0), (7, 23.6, 1)]); barnacles(m, 'body', [(-3, 21, 2.6), (2, 18, 2.8)])
    beard = KELP; card(m, 'hi_head', (0, 26, -4.6), hanging(m.rng, beard, 6, 6), 0, hang=True, name='beard')


@mob('Tuskfin', reach=66)
def _(m):
    drowned(m, SEALHIDE, SEALHIDE, None, eye='#ffffff', collar=False, hem=0, sleeve=0, pale=False)
    block(m, 'hi_head', (0, 24, -5.4), (7, 3, 3), M('#b7a892', 'smooth', 1.2), name='muzzle')
    for k in (1, -1):
        block(m, 'hi_head', (2.2 * k, 19, -6), (1, 7, 1), BONE, rot=(8 * 0, 0, 0), name='tusk', edge=0)
        fin(m, 'arm_r' if k > 0 else 'arm_l', (8 * k, 13, -2), SEALHIDE, 5, 8, axis='x', rot=(0, 0, 0))
        card(m, 'hi_head', (3 * k, 26, -6.4), sprite("w.w\n.w.\nw.w", dict(w='#efe8d8')), 0, name='whiskers')
    fin(m, 'hi_head', (0, 31.5, -3), M('#4f7f92', 'fur'), 9, 5, axis='x', ray='#a5d4de'); fin(m, 'body', (0, 13, 2), M('#4f7f92', 'fur'), 5, 10, axis='x', ray='#a5d4de')
    harness = LEATHER; straps(m, harness, '#cfc6b2'); belt(m, harness, '#cfc6b2')


@mob('Floe Admiral', arm_r=30)
def _(m):
    drowned(m, M('#86aeb8'), M('#2b3d63', 'cloth'), None, eye='#bff3ff', sleeve=9, hem=10)
    coat(m, M('#33497a', 'cloth'), 12, skirt=9, trim='#e0b84e'); pauldrons(m, GOLD, (5, 1, 5), 23.4); mantle(m, SNOW, 1.4, 1, .8)
    b = box(m.rng, M('#22304f', 'cloth'), 14, 4, 5); b.front[0] = b.back[0] = [*rgb('#e0b84e').astype(int), 255]
    for view in (b.front, b.back): view[:2, (0, 1, -1, -2)] = 0; view[0, 2:4] = view[0, -4:-2] = 0
    m.cube('hi_head', (-7, 31, -2.5), (14, 4, 5), b, name='bicorne'); crystals(m, 'hi_head', (0, 34.5, 0), ICE, 4, 4, 2.4, glow=3); snowcap(m, .9, .45)
    card(m, 'hi_head', (0, 26, -4.5), hanging(m.rng, SNOW, 8, 7), 0, hang=True, name='beard')
    # Cutlass
    block(m, 'arm_r', (6, 11.5, -1.5), (1, 1, 4), DARKLEATHER, name='hilt', edge=0); block(m, 'arm_r', (6, 10.6, -4), (3, 3, 1), GOLD, name='guard'); block(m, 'arm_r', (6, 11, -10.5), (1, 2, 12), ICE, name='blade', edge=0)


@mob('Anchor Bearer', arm_r=20, arm_l=20, lean=0)
def _(m):
    drowned(m, SEASKIN, M('#6d5a48', 'cloth'), KELP, eye='#8ff0e0', hem=9)
    # An iron anchor lashed across the back.
    block(m, 'body', (0, 8, 4), (2, 22, 2), RUSTIRON, name='shank'); block(m, 'body', (0, 27, 4), (10, 2, 2), RUSTIRON, name='stock'); block(m, 'body', (0, 30, 4), (4, 3, 1), RUSTIRON, name='ring')
    for k in (1, -1):
        block(m, 'body', (3.4 * k, 7.4, 4), (6, 2, 2), RUSTIRON, rot=(0, 0, 22.5 * k), name='arm'); block(m, 'body', (7 * k, 9.4, 4), (3, 4, 2), RUSTIRON, rot=(0, 0, -22.5 * k * 0), name='fluke')
    chain = M('#7d838b', 'metal')
    for i, (x, y) in enumerate(((-4, 22), (-2, 20), (0, 18), (2, 16), (4, 14))):
        block(m, 'body', (x, y, -2.8), (2, 2, 1), chain, name='link', edge=0)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), RED, 2, .4, .5, 0, name='bandana'); barnacles(m, 'body', [(1.4, 20, 5.2), (-1, 13, 5.2), (4, 28.6, 4)])
    vines(m, 'body', KELP, [(-4, 27, 4.6, 0), (4, 27, 5.2, 0)], 8, 3)


@mob('Deepwater Flare', arm_l=74)
def _(m):
    drowned(m, M('#3f6478'), OILSKIN, None, eye='#ffd98a', hem=10, sleeve=9, pants=M('#6b5a30', 'cloth'))
    brim(m, OILSKIN, None, 12, (8, 3, 8), 5.6, frayed=False); coat(m, OILSKIN, 12, skirt=7, opening=False); boots(m, M('#31353f', 'smooth'), 5)
    # Flare held high: the hand end of the left arm points forward in the resting pose.
    block(m, 'arm_l', (-6, 11.6, -3.5), (2, 2, 7), RED, name='flare', edge=0); block(m, 'arm_l', (-6, 11, -8), (3, 3, 2), M(['#ff9a3c', '#ffd98a', '#fffbe0'], 'flame'), glow=15, name='spark', edge=0)
    f = m.loose('fire', (-6, 12, -9), 'arm_l', (14, 14, 0), beats=3); card(m, f, (-6, 12, -9), rising(m.rng, M(['#ff7a2c', '#ffc04a', '#fff4b0'], 'flame'), 5, 6), 0, cross=False, rot=(-90, 0, 0), glow=15, name='flame'); card(m, f, (-6, 12, -9), rising(m.rng, M(['#ff7a2c', '#ffc04a', '#fff4b0'], 'flame'), 5, 6), 0, rot=(-90, 90, 0), glow=15, name='flame')
    card(m, 'hi_head', (0, 26, -4.5), hanging(m.rng, KELP, 6, 5), 0, hang=True, name='beard')


# ------------------------------------------------------------ Dunesea
DUNE = M('#d9b777', 'sand', 1.1); SANDSTONE = M('#d8bd86', 'strata', .9); REDSAND = M('#c07a45', 'sand'); TURQ = '#4fc9c0'
WRAP = M('#dcc9a0', 'wrap'); DESERTCLOTH = M('#8a5a3c', 'cloth'); CACTUS = M(gradient('#2f5a2a', '#447a35', '#5d9a43', '#84b95c'), 'plank', 1.3)


@mob('Dune Scribe')
def _(m):
    zombie(m, TAN, M('#e3cf9f', 'cloth'), M('#b98d52', 'cloth'), face=MASK_FACE, eye='#22160f', glow='#76ffe7', pupil='#d4fff6', sleeve=10, hem=11)
    hood(m, M('#3f7f8c', 'cloth'), 8); mantle(m, M('#3f7f8c', 'cloth'), 4); coat(m, M('#e3cf9f', 'cloth'), 12, skirt=10, trim=TURQ); belt(m, M('#3f7f8c', 'cloth'), GOLD_HEX)
    paper = M('#efe2bd', 'smooth')
    for x, y, r in ((-2.4, 16, 22.5), (.4, 17, 0), (3, 16, -22.5)):
        s = box(m.rng, paper, 2, 9, 2, edge=0); s.top[:] = s.bottom[:] = [*rgb('#a8884f').astype(int), 255]; s.side[4] = [*rgb('#a23b35').astype(int), 255]
        m.cube('body', (x - 1, y, 3), (2, 9, 2), s, rot=(0, 0, r), name='scroll')
    tablet = box(m.rng, SANDSTONE, 5, 7, 1); stamp(tablet.front, "k.kk.\n.....\nkk.k.\n.....\n.k.kk\n.....\nkk..k", dict(k='#7a5a34')); m.cube('arm_l', (-8.5, 10, -3.2), (5, 7, 1), tablet, rot=(-90, 0, 0), origin=(-6, 12, -2.6), name='tablet')


GOLD_HEX = '#e6b53c'


@mob('Kiln Keeper', arm_l=30)
def _(m):
    clay = M('#a8552f', 'strata', .8)
    zombie(m, M('#b5724a'), M('#6f3f2a', 'cloth'), M('#4c3024', 'cloth'), glow='#ffb347', pupil='#fff0b0', face=MASK_FACE, sleeve=6, shoe=clay)
    b = box(m.rng, clay, 10, 9, 10); door = "kkkkkk\nkyyyyk\nkyooyk\nkooook"; stamp(b.back, door, dict(k=clay.ramp[0], y='#ffcf57', o='#ff8a2a'), 2, 4)
    m.cube('body', (-5, 14, 2.6), (10, 9, 10), b, inflate=-.6, name='kiln'); block(m, 'body', (0, 22.2, 7.6), (6, 2, 6), clay, name='kiln'); block(m, 'body', (2, 24, 8), (3, 5, 3), BASALT, name='flue')
    m.plane('body', (-2, 15.4, 12.2), (4, 3), M(['#ff7a1f', '#ffb13d', '#ffe9a0'], 'flame').paint(m.rng, 3, 4), glow=15, name='fire')
    straps(m, DARKLEATHER, cross=True); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#c98d4d', 'cloth'), 2, .5, .5, 0, name='turban'); block(m, 'hi_head', (0, 31.4, 0), (9, 2, 9), M('#c98d4d', 'wrap'), name='turban')
    lantern(m, 'arm_l', (-6, 12, 0), clay, '#ffb347', 1); pot = block(m, 'body', (4.8, 12.6, -1), (3, 4, 3), clay, name='pot')


@mob('Cactus Sentinel')
def _(m):
    skeleton(m, M('#d9caa0', 'bone'), wear=None, glow='#ffd76a', bowmat=M('#8a6a3c', 'plank'), limbs=None)
    def ribs(size):
        b = box(m.rng, CACTUS, *size)
        speckle(m.rng, b.side, ['#e8e7b0'], .07); return b
    m.cube('body', (-4, 12, -2), (8, 12, 4), ribs((8, 12, 4)), inflate=.45, name='cactus')
    b = [c for c in m.cubes if c.name == 'cactus'][0].box; b.front[5:9, 3:6] = 0; b.front[4, 3:6] = step(b.front[4, 3:6], CACTUS.ramp, -1)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), CACTUS, 3, .6, .5, 0, name='cactus'); block(m, 'hi_head', (0, 31.4, 0), (6, 3, 6), CACTUS, art=ribs((6, 3, 6)), name='cactus')
    flower(m, 'hi_head', (1, 34, 0), 'daisy', '#f27fa6', core='#ffd76a', h=4)
    for k in (1, -1):
        m.cube('arm_r' if k > 0 else 'arm_l', (3.2 if k > 0 else -6.8, 16, -1.8), (3.6, 7, 3.6), ribs((3.6, 7, 3.6)), name='cactus')
        block(m, 'body', (6.6 * k, 23, 1.6), (3, 2, 3), CACTUS, name='branch'); block(m, 'body', (7.6 * k, 25, 1.6), (3, 5, 3), CACTUS, art=ribs((3, 5, 3)), name='branch')
    flower(m, 'body', (7.6, 30, 1.6), 'daisy', '#f5c04a', core='#b85a2a', h=4)
    spikes(m, 'body', M('#f0ecc0', 'bone'), [(2, 20, -2.4, -45, 0), (-2.6, 15, -2.4, -45, 0), (3, 14, -2.4, -45, 0), (-2, 21, 2.4, 45, 0), (1, 16, 2.4, 45, 0)], (.6, 2, .6))


@mob('Sandglass Scarab')
def _(m):
    shellm = M(gradient('#12454d', '#1c6a70', '#2b9490', '#5cc2b3', '#b1ecd9'), 'shell', 1.4)
    spider(m, M('#3e3428', 'shell'), back=shellm, leg=M('#57472f', 'shell'), eye='#76ffe7', eye2='#e3fff9', knee=GOLD, rear=False)
    for k in (1, -1):
        b = box(m.rng, shellm, 5, 7, 13); b.top[:, -1 if k > 0 else 0] = [*rgb(GOLD_HEX).astype(int), 255]; b.side[-1, :] = [*rgb('#b98d3e').astype(int), 255]
        m.cube('rear', (0 if k > 0 else -5, 6, 3), (5, 7, 13), b, inflate=.12, rot=(0, 0, -8 * 0), name='elytron')
    block(m, 'rear', (0, 4.6, 9), (8, 2, 11), M('#3e3428', 'shell'), name='belly')
    # Hourglass emblem: amber sand under glass
    g = sprite("gggggg\n.yyyy.\n..yy..\n..yy..\n.yyyy.\ngggggg", dict(g=GOLD_HEX, y='#fff0b4')); m.plane('rear', (-3, 13.2, 6), (6, 6), g, axis='y', name='hourglass', glow=8)
    horn = GOLD; block(m, 'hi_head', (0, 10.5, -12), (2, 2, 4), horn, rot=(22.5, 0, 0), name='horn'); block(m, 'hi_head', (0, 12.4, -14), (1, 4, 1), horn, rot=(-22.5, 0, 0), name='horn', edge=0)
    block(m, 'hi_head', (0, 12.6, -6.6), (8, 1, 6), shellm, name='pronotum')


@mob('Sandveil Creeper')
def _(m):
    creeper(m, SANDSTONE, feet=DUNE, eye='#4a3420', glow='#76ffe7', pupil='#d4fff6')
    crown(m, GOLD, TURQ, 4, 7.4, 3, .55); veil = M('#e9d6a8', 'cloth', .9)
    shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), veil, 7, 1.6, .5, .5, cut=lambda b: b.front.__setitem__((slice(1, 8), slice(0, 8)), 0), name='veil')
    for x, z, yaw in ((5.2, 0, 90), (-5.2, 0, 90), (0, 5.2, 0)):
        n = m.loose(f'veil{x}{z}'.replace('.', '').replace('-', 'n'), (x, 25, z), 'hi_head', (5, 0, 5)); card(m, n, (x, 25, z), hanging(m.rng, veil, 8, 14, 2), yaw, hang=True, name='veil')
    for y in (8, 11, 14):
        b = [c for c in m.cubes if c.name == 'torso'][0].box; b.side[18 - y, ::3] = [*rgb('#8a6a3e').astype(int), 255]
    shell(m, 'body', (-4, 6, -2), (8, 12, 4), DUNE, 3, 1.5, .4, .3, up=True, top=False, name='sand')


@mob('Salt Mummy')
def _(m):
    zombie(m, SALT, WRAP, WRAP, face=MASK_FACE, glow='#ffb13d', pupil='#ffe9a0', eye='#2a1c14', sleeve=12, hem=12, collar=False, jag=.2)
    bandages(m, WRAP, holes=.36); saltm = M(gradient('#c9b8a8', '#e5d8cc', '#f6efe8', '#ffffff'), 'crystal')
    for at, bone in (((4.6, 22.6, 0), 'body'), ((-3, 31.6, 2), 'hi_head'), ((-4.6, 16, 1), 'body')):
        crystals(m, bone, at, saltm, 4, 3, 1.4, thick=1)
    for i, (bone, at) in enumerate((('arm_r', (6, 12.4, 2)), ('arm_l', (-6, 12.4, 2)), ('body', (2, 14, 2.6)), ('hi_head', (-3, 27, 4.6)))):
        n = m.loose(f'strip{i}', at, bone, (9, 0, 7), phase=i * .25); card(m, n, at, hanging(m.rng, WRAP, 2, 8, .6), 0, hang=True, name='strip')
    mask(m, GOLD, "bbbbbbbb\n.b.bb.b.", dict(b='#2f6f86'), (8, 2), 6, .3)


# ------------------------------------------------------------ Aurum
TERRA = M(gradient('#6b2f22', '#8f4529', '#b3623a', '#cf8a55', '#e6b98a'), 'strata', 1.3); OCHRE = M('#d09436', 'strata', 1.1); COPPERY = M(COPPER.ramp, 'metal', accent=PATINA, density=.3)


@mob('Ochre Prospector', arm_l=34)
def _(m):
    zombie(m, RUST, M('#c48a3f', 'cloth'), M('#3f5570', 'cloth'), shoe=LEATHER, sleeve=8, glow='#ffe07a')
    brim(m, M('#7a5232', 'cloth'), M('#c9a04a', 'cloth'), 12, (8, 3, 8), 6.2); block(m, 'hi_head', (0, 33, -5), (2, 2, 1), M(['#fff0a0', '#ffffff'], 'smooth'), glow=14, name='headlamp', edge=0)
    straps(m, LEATHER, cross=False); belt(m, DARKLEATHER, pouch=LEATHER); pack(m, M('#8a6a3c', 'cloth'), DARKLEATHER, (7, 8, 4), 14)
    block(m, 'body', (0, 11, 7.2), (1, 16, 1), OAK, rot=(0, 0, 22.5), name='pick', edge=0); block(m, 'body', (-3.6, 25.4, 7.2), (10, 2, 1), IRON, rot=(0, 0, 22.5), name='pick')
    lantern(m, 'arm_l', (-6, 12, 0), BRASS, '#ffd24a', 1)


@mob('Mesa Cartographer')
def _(m):
    skeleton(m, M('#dcb994', 'bone'), wear=M('#8c3f30', 'cloth'), bowmat=TERRA)
    brim(m, M('#b5653c', 'cloth'), M('#fff0c4', 'cloth'), 14, (7, 3, 7), 6.2); poncho = M(gradient('#7d2f2a', '#a3432f', '#d0813e', '#e7c27a', '#3f7f8c'), 'strata', 1.6)
    mantle(m, poncho, 8, 1.6, .7)
    for r in (22.5, -22.5):
        s = box(m.rng, M('#efe2bd', 'smooth'), 2, 13, 2, edge=0); s.side[6] = [*rgb('#a23b35').astype(int), 255]; m.cube('body', (-1, 13, 3), (2, 13, 2), s, rot=(0, 0, r), name='map')
    for x in (-3, 3):
        feathers(m, 'hi_head', (x + 1, 32, 3.6), '#c9573c', 1, 7, tip='#fff0c4')


@mob('Cinder Creeper')
def _(m):
    crust = M(gradient('#2b1a1c', '#43272a', '#633534', '#8a4a3e'), 'stone', 1.2); lava = M(['#e8501c', '#ff8a2a', '#ffc24a', '#fff0a0'], 'smooth', 1.6)
    creeper(m, crust, feet=BASALT, glow='#ffcf57', pupil='#fff5c4', eye='#ff8a2a')
    lava_cracks(m, ['torso', 'head', 'foot']); crystals(m, 'hi_head', (0, 25.6, 1), M(gradient('#8d2a1a', '#d4501f', '#ff8f2e', '#ffd25a'), 'crystal'), 5, 6, 3, glow=10); crystals(m, 'body', (3.4, 15, 2), M(gradient('#8d2a1a', '#d4501f', '#ff8f2e', '#ffd25a'), 'crystal'), 3, 3, 1.6, glow=10, lean=(22.5, 0, 0))
    crystals(m, 'body', (-3, 10, 2), M(gradient('#8d2a1a', '#d4501f', '#ff8f2e', '#ffd25a'), 'crystal'), 3, 3, 1.6, glow=10, lean=(45, 0, 0))


def lava_cracks(m, names, colors=('#ffcf57', '#e8601c'), count=3, length=9, level=14):
    """Cut glowing seams into painted cubes and mirror them on an emissive skin."""
    for cube in [c for c in m.cubes if c.name in names]:
        before = cube.box.side.copy()
        cracks(m.rng, cube.box, colors, count, length)
        changed = (before != cube.box.side).any(-1)
        if cube.bone == m.head:
            f = changed[:, cube.box.d:cube.box.d + cube.box.w]
            f[1:8, 0:8] = False; cube.box.front[1:8] = before[:, cube.box.d:cube.box.d + cube.box.w][1:8]
        glowing = Box(*cube.size); glowing.side[changed] = cube.box.side[changed]
        m.cube(cube.bone, cube.at, cube.size, glowing, inflate=cube.inflate + .03, rot=cube.rot, origin=cube.origin, glow=level, name='crack')


@mob('Terracotta Crab')
def _(m):
    crab(m, TERRA, M('#c9764a', 'shell'), '#fff47a', claws=M('#d98a55', 'shell'))
    for at, s in (((0, 12.5, 2), (9, 2, 8)), ((.6, 14.5, 2.4), (6, 2, 6)), ((0, 16.5, 2), (4, 1, 4))):
        block(m, 'rear', at, s, TERRA, name='mesa')
    tuft(m, 'rear', (2.8, 14.4, 0), M('#a3803f', 'fur'), 4, 3)


def crab(m, shellm, legm, eye, claws=None, size=(16, 6, 12)):
    """Wide carapace, stalked eyes, two pincers. Uses the spider's eight legs for gait."""
    rng = m.rng
    spider(m, legm, back=legm, leg=legm, eye=eye, rear=False, knee=shellm)
    m.cubes = [c for c in m.cubes if c.bone not in ('hi_head', 'body')]
    m.face = None
    w, h, d = size
    m.cube('rear', (-w / 2, 6.5, -4), size, box(rng, shellm, *size), name='carapace'); block(m, 'rear', (0, 5, 2), (w - 4, 2, d - 3), legm, name='belly')
    m.bones['rear']['pivot'] = (0, 8, 0)
    for k in (1, -1):
        block(m, 'hi_head', (2.6 * k, 12, -4.2), (1, 3, 1), legm, name='stalk', edge=0); block(m, 'hi_head', (2.6 * k, 15, -4.2), (2, 2, 2), M([shift(eye, -.15), eye], 'smooth'), glow=12, name='eye', edge=0); block(m, 'hi_head', (2.6 * k, 15.4, -5.1), (.8, 1, .4), flat_mat('#14121a'), name='pupil', edge=0)
        n = 'claw_' + ('r' if k > 0 else 'l'); m.bone(n, (6 * k, 8, -3), 'body', (0, -18 * k, 0)); m.sway(n, (5, 4 * k, 0), beats=1, phase=.25 * k)
        c = claws or shellm; s = 1.25 if k > 0 else 1
        block(m, n, (7 * k, 7, -5), (3, 3, 5), legm, name='arm'); bw = 6 if k > 0 else 5; block(m, n, (7.5 * k, 6, -10), (bw, 5, 6), c, name='claw')
        block(m, n, (7.5 * k + 1.4, 6.4, -14.4), (2, 4, 4), c, name='pincer', edge=0); block(m, n, (7.5 * k - 1.6, 6.8, -14), (1, 3, 3), c, name='pincer', edge=0)
    block(m, 'hi_head', (0, 7, -4.8), (5, 2, 1), legm.but(colors=[shift(c, -.08) for c in legm.ramp]), name='mouth', edge=0)


def flat_mat(color):
    return M([color, color], 'smooth')


@mob('Copper Assayer')
def _(m):
    skeleton(m, M('#c98a62', 'bone', accent=PATINA, density=.18), wear=M('#4c3a34', 'cloth'), glow='#7affd8', bowmat=COPPERY)
    visor(m, COPPER, '#7affd8', 2.6, 11, DARKLEATHER, 3); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), COPPERY, 2, .3, .5, 0, name='cap'); block(m, 'hi_head', (0, 32, 0), (3, 2, 3), PATINA, name='rod'); block(m, 'hi_head', (0, 34, 0), (1, 6, 1), COPPER, name='rod', edge=0); block(m, 'hi_head', (0, 39.4, 0), (2, 2, 2), M(['#7affd8', '#e8fff8'], 'smooth'), glow=13, name='spark', edge=0)
    chestplate(m, COPPERY, 8, emblem="kk\nkk", colors=dict(k='#7affd8')); pauldrons(m, PATINA, (4, 3, 5)); belt(m, DARKLEATHER, pouch=COPPER)


@mob('Bullhide Drifter', reach=70)
def _(m):
    hide = M('#6b3a28', 'fur'); zombie(m, RUST, hide, M('#59402c', 'cloth'), shoe=BASALT, sleeve=7, glow='#fff47a')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), hide, 4, 1, .6, .3, name='pelt'); block(m, 'hi_head', (0, 28.4, -6), (6, 4, 4), M('#d9c2a0', 'fur'), name='muzzle'); block(m, 'hi_head', (0, 29, -8.2), (4, 2, 1), M('#b5786a', 'smooth'), name='nose', edge=0)
    m.plane('hi_head', (-1.5, 26.4, -8.9), (3, 3), sprite("g.g\ng.g\nggg", dict(g=GOLD_HEX)), name='nose_ring')
    horns(m, HORN, M('#f5ead0', 'bone'), 'ox', y=5.6); mantle(m, hide, 6, 2.2, .7); cape(m, hide, 13, jag=2); belt(m, LEATHER, '#d9c2a0')


# ------------------------------------------------------------ Verdhollow
JUNGLE = M(gradient('#16402f', '#22603c', '#34834a', '#57a858', '#94cb6c'), 'leaf'); BAMBOO = M(gradient('#5d7a2a', '#7c9c38', '#a0bd4c', '#c5d871', '#e2eca3'), 'strata', .7)


def frond(m, bone, at, length=10, width=5, yaw=0, tilt=-50, mat=None, petal=False):
    img = (mat or JUNGLE).paint(m.rng, length, width)
    for j in range(length):
        half = (width / 2) * math.sin(math.pi * min(1, (j + 1.5) / (length * .8)) * .5) * (1 - max(0, j - length * .55) / (length * .6))
        for i in range(width):
            if abs(i - (width - 1) / 2) > half or (not petal and j % 2 and abs(i - (width - 1) / 2) > half - 1):
                img[j, i] = 0
    img[:, width // 2] = np.where(img[:, width // 2, 3:] > 0, [*(mat or JUNGLE).ramp[-1], 255], img[:, width // 2])
    m.plane(bone, (at[0] - width / 2, at[1] - length, at[2]), (width, length), img, rot=(tilt, yaw, 0), origin=at, name='frond')


@mob('Canopy Runner', cycle=.8)
def _(m):
    zombie(m, M('#5f9a5a'), JUNGLE, M('#5c4a2c', 'cloth'), glow='#ffea6f', sleeve=3, hem=6)
    wings(m, M(gradient('#1c5a3c', '#2f8148', '#5cab52', '#a3d46a'), 'leaf'), at=(0, 22, 2.4), w=12, h=15, shape='leaf', amp=14, y_rot=30, beats=2)
    for yaw in (30, 100, 170, 240, 310):
        frond(m, 'hi_head', (0, 32.4, 0), 9, 5, yaw, -60)
    mantle(m, JUNGLE, 3, 2); flower(m, 'hi_head', (3, 32, -2), 'orchid', '#ff8ab0', h=5); belt(m, ROPE, '#8a6a3c'); vines(m, 'body', JUNGLE, [(3, 14, -2.8, 0), (-3, 14, -2.8, 0), (3, 14, 2.8, 0), (-3, 14, 2.8, 0)], 7, 3)


@mob('Bamboo Surveyor')
def _(m):
    skeleton(m, M('#d4cf9f', 'bone'), wear=M('#7a8a3c', 'cloth'), glow='#eaff8a', bowmat=BAMBOO)
    brim(m, M('#d9bf72', 'plank'), None, 14, (9, 2, 9), 6.4); block(m, 'hi_head', (0, 33.2, 0), (5, 2, 5), M('#d9bf72', 'plank'), name='cone'); block(m, 'hi_head', (0, 35, 0), (2, 1, 2), M('#d9bf72', 'plank'), name='cone')
    for x, h, z in ((-3, 21, 3.6), (-.6, 25, 4), (2, 19, 3.6)):
        stalk = box(m.rng, BAMBOO, 2, h, 2, edge=0); stalk.side[4::6] = [*BAMBOO.ramp[0].astype(int), 255]; m.cube('body', (x - 1, 12, z - 1), (2, h, 2), stalk, name='bamboo')
        tuft(m, 'body', (x, 12 + h - 1, z), M('#7fb33f', 'leaf'), 6, 5, 25 * x)
    straps(m, ROPE, cross=True); m.plane('body', (-3.5, 14, -2.9), (7, 5), sprite("pppppp.\npbpprpp\nppbppqp\nprpbbpp\n.pppppp", dict(p='#efe2bd', b='#5b8a9a', r='#b5553c', q='#6a9a4a')), name='map')


@mob('Melon Thief')
def _(m):
    zombie(m, M('#7a9a4f'), M('#3c3a4a', 'cloth'), M('#5b4632', 'cloth'), sleeve=9, glow='#ffea6f')
    melon = M(gradient('#2d5a1f', '#4b8a2c', '#7db53c', '#b3d65a'), 'plank', 1.6); b = box(m.rng, melon, 8, 8, 8)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), melon, 4, .4, .8, 0, name='rind'); bandit = M('#2d2a38', 'cloth'); b2 = Box(8, 2, 8); b2.side[:] = bandit.paint(m.rng, 2, 32); b2.front[0, 1:3] = b2.front[0, 5:7] = 0
    pack(m, M('#8a6a45', 'cloth'), ROPE, (9, 8, 5), 12); block(m, 'body', (-1.5, 19.4, 5.4), (6, 6, 6), melon, name='melon'); slice_ = sprite("g......g\ngwrrrrwg\n.gwrrwg.\n..gggg..", dict(g='#4b8a2c', w='#e9f0b8', r='#e2483c')); slice_[1, 3] = slice_[2, 4] = [*rgb('#2a1a1a').astype(int), 255]
    m.plane('arm_l', (-10, 11, -2.8), (8, 4), slice_, rot=(-90, 0, 0), origin=(-6, 12, -2.8), name='slice'); vines(m, 'hi_head', LEAF, [(4.9, 30, 1, 90), (-2, 30, 4.9, 0)], 6, 3); block(m, 'hi_head', (1, 32.6, 0), (1, 2, 1), OAK, name='stem', edge=0); shell(m, 'body', (-4, 12, -2), (8, 12, 4), bandit, 2, .8, .6, .2, name='scarf')


@mob('Orchid Creeper')
def _(m):
    creeper(m, JUNGLE, feet=M('#5a4330', 'moss'), glow='#ffea6f', pupil='#fffbd0')
    petal = M(gradient('#a63f86', '#cf5fa6', '#ec8cc4', '#fbc0de', '#fff0f7'), 'smooth', 1.4)
    for i, yaw in enumerate(range(0, 360, 60)):
        frond(m, 'hi_head', (0, 26.6, 0), 11, 7, yaw, -112 if i % 2 else -128, petal, True)
    block(m, 'hi_head', (0, 25.6, 0), (4, 3, 4), M('#ffd24a', 'rough', 1.4), name='core'); block(m, 'hi_head', (0, 28.4, 0), (2, 2, 2), M(['#ffb02e', '#fff0a0'], 'smooth'), glow=8, name='core', edge=0)
    for x, y, z, yaw in ((4.2, 16, 0, 90), (-4.2, 14, 0, 270), (0, 12, 2.4, 180), (2, 17, -2.2, 0)):
        frond(m, 'body', (x, y, z), 9, 5, yaw + 180 if z == 0 else yaw + (180 if z else 0), -35)
    flower(m, 'body', (-2, 14, -2.8), 'orchid', '#ec8cc4', h=4, cross=False, yaw=0); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), JUNGLE, 2, 1.5, .3, .4, name='leaf')


@mob('Silkfruit Weaver')
def _(m):
    spider(m, M('#4a3550', 'fur'), back=M('#d98a3c', 'smooth', 1.4), leg=M('#3a2c44', 'fur'), eye='#ffea6f', eye2='#fffbe0', knee=M('#e0a04a', 'fur'))
    silk = M(gradient('#c9c4c9', '#e2dfe0', '#f3f1f0', '#ffffff'), 'web', .9); shell(m, 'rear', (-5, 5, 3), (10, 8, 12), silk, 3, 2.4, .4, .5, holes=.28, name='silk')
    for i, (x, y, z, c) in enumerate(((-3, 13, 5, '#e2603c'), (2.6, 13, 8, '#f0a23a'), (-2, 13, 12, '#d8486a'))):
        block(m, 'rear', (x, y, z), (4, 4, 4), M(c, 'smooth', 1.5), name='fruit'); block(m, 'rear', (x, y, z), (4, 2, 4), silk, inflate=.25, name='silk', edge=0); tuft(m, 'rear', (x, y + 4, z), JUNGLE, 4, 3)
    for k in (1, -1):
        n = m.loose(f'pod{k}'.replace('-', 'n'), (4 * k, 6, 14), 'rear', (9, 0, 9), phase=.2 * k); block(m, n, (4 * k, 3, 14), (.5, 3, .5), silk, name='thread', edge=0); block(m, n, (4 * k, .6, 14), (2, 3, 2), M('#f0a23a', 'smooth', 1.4), name='fruit')


@mob('Parrot Mask')
def _(m):
    skeleton(m, M('#ddcf9e', 'bone'), wear=M('#b5372e', 'cloth'), bowmat=M('#6a4a2a', 'plank'), grip=M('#2f7fb5', 'cloth'))
    red = M('#d23c2f', 'fur'); mask(m, red, "rrrrrrrr\nrwwrrwwr\nrwkrrkwr\nrwwrrwwr\nbrrrrrrb\nbb.rr.bb".replace('.', 'r'), dict(r='#d23c2f', w='#fbf3dc', k='#15131a', b='#2f7fb5'), (8, 6), 2); block(m, 'hi_head', (0, 26, -7), (3, 4, 3), M('#e8c24a', 'bone'), name='beak'); block(m, 'hi_head', (0, 24.6, -7.8), (2, 2, 1), M('#3a3230', 'bone'), name='beak', edge=0)
    for i, c in enumerate(('#2f7fb5', '#e8c24a', '#d23c2f', '#3f9a4a', '#2f7fb5')):
        a = (i - 2) * 20; feathers(m, 'hi_head', ((i - 2) * 1.5, 31, -2), c, 1, 7); m.cubes[-1].rot = (0, 0, -a)
    wings(m, M(gradient('#1f4f86', '#2f7fb5', '#e8c24a', '#d23c2f', '#e8604a'), 'strata', 1.5), at=(0, 22, 2.4), w=8, h=14, shape='feather', amp=9, y_rot=40); tail(m, M(gradient('#8a2620', '#d23c2f', '#e8c24a'), 'strata', 1.4), 11, 6)
