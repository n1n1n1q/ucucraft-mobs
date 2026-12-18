"""Endermen of every climate, and everyday clothes for the ordinary mobs."""
from mobs_g import *
from bodies import ENDER_FACE
from mobs_b import BAMBOO, DUNE, JUNGLE, WRAP
from mobs_c import GHOST, NET, PALEMOSS, PALEWOOD
from mobs_d import BLOOD, CRIMSON, CRUST, STARS, UMBRA, VOID
from mobs_g import SCULK, SOUL

# ------------------------------------------------------------ Endermen
SEASKIN_ = M('#5f93a0'); FROSTBONE_ = M(gradient('#6d8aa3', '#8ea9bd', '#b1c7d5', '#d2e1e9', '#eef5f8'), 'bone')
ENDER = M(gradient('#0b0b10', '#15151c', '#20202a', '#2d2d39', '#3e3e4c'), 'skin', .9); SHOULDER = 36


def limb_shell(m, mat, length, part='arm', low=False, jag=2.4, inflate=.4, holes=0., name='growth'):
    """Cover the top, or with `low` the bottom, of the long arms or legs."""
    h = 30 if part == 'arm' else 27
    for s, k in (('r', 1), ('l', -1)):
        x, y = (5 * k, 8) if part == 'arm' else (2 * k, 0)
        n = 14
        shell(m, f'{part}_{s}', (x - 1, y if low else y + h - n, -1), (2, n, 2), mat, length, jag, inflate, .3, top=not low, holes=holes, up=low, name=name)


def crest(m, mat, length=3, jag=2, inflate=.5, holes=0., name='crest'):
    """Growth over the skull that leaves the eyes open."""
    def cut(b): b.front[3:6] = 0
    shell(m, 'skull', (-4, 38, -4), (8, 8, 8), mat, length, jag, inflate, .4, holes=holes, cut=cut, name=name)


def cowl(m, mat, length=7):
    """A hood wide enough for eyes that reach the edges of the face."""
    def cut(b): b.front[2:] = 0; b.front[1] = step(b.front[1], mat.ramp, -2)
    shell(m, 'skull', (-4, 38, -4), (8, 8, 8), mat, length, 1.2, .6, cut=cut, name='hood')


@mob('Moss Strider', arms=5)
def _(m):
    bark = M(gradient('#17140f', '#241f17', '#332c20', '#463d2c', '#5f543c'), 'bark', .9); enderman(m, bark, '#b6f05a', '#f2ffc0')
    crest(m, MOSS, 3, 2.4); robe(m, DARKMOSS, 5, 3); limb_shell(m, MOSS, 6); limb_shell(m, DARKMOSS, 6, 'leg', low=True)
    for at, s, c in (((3.4, 37.6, 1), 5, '#b0402f'), ((-3.6, 37.4, -.4), 4, '#b98b5a')): toadstool(m, 'body', at, M(c, 'leaf'), MUSHSTEM, s)
    vines(m, 'arm_r', LEAF, [(5, 30, -1.4, 10), (5.6, 24, 1.3, -20)], 8, 3); vines(m, 'arm_l', LEAF, [(-5, 28, -1.4, -10)], 9, 3); vines(m, 'body', LEAF, [(-2, 30, 2.8, 0), (2.4, 28, 2.8, 8)], 9, 4)
    tuft(m, 'skull', (1.6, 46, 1), GRASS, 5, 4); flower(m, 'skull', (-2, 46, -1.6), 'daisy', '#f2efe4', h=6)


@mob('Dune Strider', arms=6)
def _(m):
    sun = M(gradient('#2a2018', '#3f3124', '#584633', '#776147', '#9c8260'), 'skin'); enderman(m, sun, '#57dcd0', '#e2fffa', hands=DUNE)
    cowl(m, WRAP); b = box(m.rng, M('#b5583a', 'cloth'), 8, 2, 8); m.cube('hi_head', (-4, 37.4, -4), (8, 2, 8), b, inflate=.75, name='neckerchief')
    robe(m, WRAP, 9, 2.6, sleeve=5); limb_shell(m, WRAP, 8, 'leg', holes=.12); n = m.loose('cloth_tail', (0, 36, 2.6), 'body', (7, 0, 3), walk=2.4, rot=(-6, 0, 0)); m.plane(n, (-4, 18, 2.6), (8, 18), hanging(m.rng, M('#b5583a', 'cloth'), 8, 18, 2.4), name='cloth')
    for x, y in ((-2.6, 28.4), (0, 27.8), (2.6, 28.4)): block(m, 'body', (x, y, -2.7), (1.4, 1.4, .5), GOLD, name='coin', edge=0)
    b = box(m.rng, LEATHER, 8, 1, 4); m.cube('body', (-4, 29.4, -2), (8, 1, 4), b, inflate=.55, name='belt')


@mob('Frost Strider', arms=3)
def _(m):
    rime = M(gradient('#121c30', '#1c2c48', '#2a4163', '#3f5f87', '#6288b0'), 'skin'); enderman(m, rime, '#8fe6ff', '#ffffff', hands=ICE)
    crest(m, SNOW, 2.4, 2); robe(m, FROSTED, 4, 3.4); limb_shell(m, FROSTED, 4)
    crystals(m, 'body', (3.6, 36.6, 1), ICE, 3, 7, 1.8, glow=5); crystals(m, 'body', (-3.6, 36.6, .6), ICE, 3, 5, 1.6, glow=5); crystals(m, 'skull', (0, 45.6, 1.6), ICE, 4, 5, 2.4, glow=5)
    icicles(m, 'arm_r', ICE, [(5, 26, -1, 4), (5.6, 18, .6, 5)]); icicles(m, 'arm_l', ICE, [(-5, 24, -.8, 5), (-5.4, 16, .6, 4)]); icicles(m, 'body', ICE, [(-2.6, 30, -2.4, 4), (.4, 31, -2.5, 3), (2.8, 30, -2.4, 4)])


@mob('Pale Strider', arms=3)
def _(m):
    enderman(m, PALEWOOD, '#ff9a3c', '#ffe9b8', hands=M(gradient('#4a474a', '#656164', '#848083', '#a5a1a3'), 'bark')); crest(m, PALEMOSS, 4, 3); robe(m, PALEMOSS, 6, 3.6); limb_shell(m, PALEMOSS, 5)
    vines(m, 'arm_r', PALEMOSS, [(5, 27, -1.5, 0), (5, 22, 1.4, 20)], 10, 4); vines(m, 'arm_l', PALEMOSS, [(-5, 29, -1.5, 0), (-5, 20, 1.4, -20)], 10, 4); vines(m, 'body', PALEMOSS, [(-2, 33, 2.9, 0), (2, 31, 2.9, 0)], 12, 4)
    for k in (1, -1):  # Dry branches for horns.
        a = (2.6 * k, 45.6, 0); block(m, 'skull', a, (1, 6, 1), PALEWOOD, rot=(0, 0, -30 * k), origin=a, name='branch', edge=0); e = (5 * k, 49.8, 0); block(m, 'skull', e, (1, 4, 1), PALEWOOD, rot=(0, 0, 12 * k), origin=e, name='branch', edge=0)
        block(m, 'skull', (3.8 * k, 47.6, -.4), (1, 3, 1), PALEWOOD, rot=(-35, 0, 0), origin=(3.8 * k, 47.6, 0), name='branch', edge=0)


@mob('Salt Strider', arms=4)
def _(m):
    enderman(m, M(gradient('#10202a', '#1a3340', '#274a58', '#3c6875', '#5f929a'), 'skin'), '#ffe27a', '#fffbe0', hands=M('#cfc6b2', 'rough')); crest(m, KELP, 2.4, 3)
    robe(m, NET, 10, 2, holes=.2); limb_shell(m, KELP, 5, holes=.1); barnacles(m, 'body', [(-3, 37.8, .6), (2.8, 38, -.8), (3, 33, -2.6)]); barnacles(m, 'skull', [(-2.4, 46, 1.4), (1.6, 46, 2)])
    vines(m, 'arm_l', KELP, [(-5, 27, -1.4, 0), (-5.4, 19, 1.4, 30)], 9, 3); vines(m, 'body', KELP, [(-2.6, 30, -2.8, 0), (2, 29, 2.8, 0)], 9, 3)
    coral(m, 'body', (-4, 37.6, .4), 'branch', '#d9606a', 30); coral(m, 'skull', (2.4, 46, 0), 'fan', '#e7a04a', 20)
    n = m.loose('float', (5, 26, 0), 'arm_r', (12, 0, 9)); block(m, n, (5, 20, 0), (.6, 6, .6), ROPE, name='rope', edge=0); block(m, n, (5, 17, 0), (4, 4, 4), M('#b5402f', 'plank'), name='float'); block(m, n, (5, 18.4, 0), (4.3, 1, 4.3), M('#efe6d2', 'plank'), name='float', edge=0)


@mob('Orchid Strider', arms=8)
def _(m):
    enderman(m, M(gradient('#0f2019', '#173226', '#234a35', '#336a48', '#4f9562'), 'plank', .8), '#ff7ad9', '#ffe6fa'); robe(m, JUNGLE, 6, 3.4); limb_shell(m, JUNGLE, 5); limb_shell(m, JUNGLE, 5, 'leg', low=True)
    crest(m, JUNGLE, 2, 2.4)
    for i in range(7):  # A ruff of broad leaves frames the head.
        a = 180 + (i - 3) * 38; card(m, 'body', (3.4 * math.sin(math.radians(a)), 37.2, 2.6 * math.cos(math.radians(a)) + .4), rising(m.rng, LEAF, 5, 7, 1), rot=(-38, a + 180, 0), name='leaf')
    for at, c, y in (((2, 45.8, 1), '#e05ac0', 20), ((-2.2, 45.8, -.6), '#f2b23c', 60), ((-.4, 45.8, 2.6), '#e05ac0', 0)): flower(m, 'skull', at, 'orchid', c, yaw=y)
    vines(m, 'arm_r', LEAF, [(5, 25, -1.4, 0)], 10, 3); vines(m, 'arm_l', LEAF, [(-5, 22, -1.4, 0)], 10, 3); flower(m, 'arm_l', (-5, 31, -1), 'orchid', '#f2b23c', h=5); flower(m, 'arm_r', (5.6, 33, 0), 'orchid', '#e05ac0', h=5)


@mob('Geode Strider', arms=4)
def _(m):
    enderman(m, M(gradient('#1d1a26', '#2c2838', '#3f394e', '#575067', '#777086'), 'stone'), '#d9a0ff', '#ffffff', hands=AMETHYST); robe(m, CALCITE, 5, 3.4); crest(m, CALCITE, 2, 2)
    b = box(m.rng, AMETHYST, 4, 6, 1); m.cube('body', (-2, 29.6, -2.7), (4, 6, 1), b, glow=8, name='heart')
    crystals(m, 'body', (0, 37, 2.6), AMETHYST, 5, 9, 2.8, glow=8, lean=(22.5, 0, 0)); crystals(m, 'arm_r', (5, 37, 0), AMETHYST, 3, 4, 1.6, glow=6); crystals(m, 'arm_l', (-5, 37, 0), AMETHYST, 3, 4, 1.6, glow=6); crystals(m, 'skull', (1.4, 46, .6), AMETHYST, 4, 4, 2, glow=8)


@mob('Lamplight Strider', arms=10)
def _(m):
    enderman(m, M(gradient('#15141a', '#211f28', '#302d39', '#433f4d', '#5c5768'), 'stone'), '#ffd27a', '#fff8dc'); robe(m, M('#5b4636', 'cloth'), 11, 2.6, sleeve=8, trim='#b98d3e'); cowl(m, M('#5b4636', 'cloth'))
    b = box(m.rng, LEATHER, 8, 1, 4); m.cube('body', (-4, 28.6, -2), (8, 1, 4), b, inflate=.6, name='belt')
    lantern(m, 'arm_r', (5, 10, -.4), DARKIRON, '#ffc04a', chain=2, size=(5, 6, 5), level=14); lantern(m, 'body', (-2.8, 28.6, -3.6), DARKIRON, '#ffc04a', chain=1, size=(3, 4, 3), level=13, name='lamp')
    block(m, 'body', (0, 27, 3.8), (7, 9, 3), LEATHER, name='pack'); block(m, 'body', (0, 36, 3.8), (9, 2.4, 2.6), CANVAS, name='bedroll')


@mob('Sculk Strider', arms=4)
def _(m):
    enderman(m, SCULK, '#3ce6e0', '#e0fffb', hands=M(['#0d4450', '#1a7f8c', '#34c6c8', '#7cf2ea'], 'smooth')); robe(m, M(gradient('#04090d', '#081820', '#0c2833', '#123c48'), 'moss'), 7, 3.6)
    ribs = M(gradient('#8f9c93', '#b4beb0', '#d5dccb', '#eef0e2'), 'bone')
    for y in (27.6, 30, 32.4):
        for k in (1, -1): block(m, 'body', (2.4 * k, y, -2.6), (3.4, 1, 1), ribs, rot=(0, 0, 10 * k), name='rib', edge=0)
    block(m, 'body', (0, 28, -2.3), (3, 6, 1), M(SOUL, 'smooth'), glow=10, name='soul', edge=0)
    for k in (1, -1):
        n = m.loose(f"tendril_{'r' if k > 0 else 'l'}", (2.8 * k, 45.4, 0), 'skull', (0, 0, 9 * k), beats=3); m.plane(n, (2.8 * k if k > 0 else 2.8 * k - 8, 44.4, 0), (8, 8), sprite("......ss\n.....sss\n...ssgs.\n..sggs..\n.sgs....\nsggs....\nsss.....\nss......" if k > 0 else "ss......\nsss.....\n.sgss...\n..sggs..\n....sgs.\n....sggs\n.....sss\n......ss", dict(s='#0f3a48', g='#4fe0e0')), glow=9, name='tendril')


@mob('Ember Strider', arms=7)
def _(m):
    enderman(m, CRUST, '#ffb13d', '#fff6c8', hands=M(['#b8380f', '#f06a1c', '#ffb13d', '#fff2b0'], 'smooth', 1.4)); robe(m, M(gradient('#140f10', '#201819', '#302425', '#453536'), 'rough'), 6, 4)
    for s, k in (('r', 1), ('l', -1)):
        n = m.loose('fire_' + s, (5 * k, 37, 0), 'arm_' + s, (6, 0, 8), beats=4, phase=.3 * k); card(m, n, (5 * k, 36.6, 0), rising(m.rng, M(EMBER, 'flame'), 4, 6, 1.6), 45, cross=True, glow=15, name='flame')
    for x, y, h in ((-2, 28, 6), (1, 30, 5), (2.4, 27, 4)): block(m, 'body', (x, y, -2.3), (1, h, .6), M(EMBER, 'smooth', 1.4), glow=12, rot=(0, 0, 14 * (-1) ** y), name='crack', edge=0)
    n = m.loose('fire_head', (0, 46, 0), 'skull', (6, 0, 7), beats=4); card(m, n, (0, 45.4, .6), rising(m.rng, M(EMBER, 'flame'), 7, 8, 2), 45, cross=True, glow=15, name='flame')


@mob('Crimson Strider', arms=12)
def _(m):
    enderman(m, M(gradient('#12060a', '#210b10', '#351219', '#4f1c24', '#742c34'), 'skin'), '#ff3d3d', '#ffd0c0', hands=CRIMSON); robe(m, BLOOD, 10, 3, sleeve=6, trim='#d9a24a')
    n = m.loose('cape', (0, 37.4, 2.6), 'body', (6, 0, 2), walk=2.4, rot=(-6, 0, 0)); m.plane(n, (-5, 15, 2.6), (10, 22), hanging(m.rng, BLOOD, 10, 22, 3), name='cloth')
    for k in (1, -1): block(m, 'body', (3.2 * k, 37.2, 1), (2, 4, 4), BLOOD, rot=(0, 0, -18 * k), name='collar')
    for k in (1, -1):
        a = (3 * k, 45.4, 0); block(m, 'skull', a, (2, 4, 2), DARKHORN, rot=(0, 0, -38 * k), origin=a, name='horn', edge=0); e = (5.6 * k, 48.4, 0); block(m, 'skull', e, (1, 5, 1), M('#c9a583', 'bone'), rot=(0, 0, 16 * k), origin=e, name='horn', edge=0)
    n = m.loose('drop', (0, 35, -3), 'body', (5, 0, 5)); block(m, n, (0, 31.6, -3.2), (2, 3, 1), M(['#a81f28', '#f04a3a', '#ffb0a0'], 'smooth'), glow=8, name='gem', edge=0)


@mob('Eclipse Strider', arms=5)
def _(m):
    enderman(m, VOID, STARS[1], STARS[0]); robe(m, UMBRA, 11, 3, sleeve=9, trim=STARS[1])
    for at in ((-3, 33, -2.6), (2.6, 35, -2.6), (-1, 30, -2.6), (3, 29, -2.6), (-2.6, 35.6, -2.6)): block(m, 'body', at, (.8, .8, .4), M(STARS, 'smooth'), glow=10, name='star', edge=0)
    halo(m, M([STARS[1], '#ffd98a', STARS[0]], 'smooth'), at=(0, 42, 5), radius=8, level=14, rays=4); disc = M(gradient('#05050a', '#0b0b14', '#14142a'), 'smooth')
    block(m, 'body', (0, 37, 5), (10, 10, 1), disc, name='moon', edge=0); block(m, 'body', (0, 36, 5), (6, 12, .9), disc, name='moon', edge=0)


# ------------------------------------------------------------ Everyday clothes. Ordinary mobs, ordinary strength.
SKIN = M(gradient('#46682f', '#58803e', '#6b974d', '#82ad64', '#9cc27e')); SHIRT = M('#2f9391', 'cloth'); JEANS = M('#43468f', 'cloth'); SHOES = M('#5d5a5c', 'cloth')
CHARCOAL = M('#3c3f47', 'cloth'); CREAM = M('#e8dfc6', 'cloth'); APRON = M('#f0ebdd', 'cloth'); MUSTARD = M('#c8962f', 'cloth'); WINE = M('#7d2f3c', 'cloth'); PINE = M('#33594a', 'cloth'); SKY = M('#7ea4c8', 'cloth')


def pattern(cubes, fn):
    """Recolour opaque texels of a garment. fn(row, column) returns a colour or None."""
    for cube in cubes:
        side = cube.box.side
        for y in range(side.shape[0]):
            for x in range(side.shape[1]):
                tone = fn(y, x) if side[y, x, 3] else None
                if tone is not None:
                    side[y, x, :3] = mix(side[y, x, :3].astype(float), tone, .78)


def shirt(m, mat, length=10, sleeve=8, fn=None, jag=.8, opening=False):
    """A clean garment over the torso and arms, with an optional woven pattern."""
    start, slim = len(m.cubes), m.kind == 'skeleton'
    def cut(b):
        if opening: b.front[2:, 3:5] = 0
        else: b.front[0, 3:5] = 0
    shell(m, 'body', (-4, 12, -2), (8, 12, 4), mat, length, jag, .26, .1, cut=cut, name='shirt')
    for s, k in (('r', 1), ('l', -1)):
        if sleeve: shell(m, 'arm_' + s, ((4 if k > 0 else -6), 12, -1) if slim else ((4 if k > 0 else -8), 12, -2), (2, 12, 2) if slim else (4, 12, 4), mat, sleeve, jag, .26, .1, name='shirt')
    if fn: pattern(m.cubes[start:], fn)


plaid = lambda a, b: lambda y, x: a if (y % 4 == 1) != (x % 4 == 1) else b if y % 4 == 1 else None
stripes = lambda a, every=3, wide=1: lambda y, x: a if y % every < wide else None


def apron(m, mat, length=10, bib=True):
    b = box(m.rng, mat, 8, 12, 4); b.back[:] = 0; b.left[:] = b.right[:] = 0; b.top[:] = 0; b.bottom[:] = 0
    b.front[:4, :2] = b.front[:4, 6:] = 0
    if not bib: b.front[:6] = 0
    for view in (b.back, b.left, b.right): view[6] = [*mat.ramp[2], 255]
    m.cube('body', (-4, 11, -2), (8, 12, 4), b, inflate=.5, name='apron')


def scarf(m, mat, stripe=None, tail_length=7, bone='hi_head', y=None):
    x0, y0, z0 = head_at(m); y = y0 if y is None else y
    b = box(m.rng, mat, 8, 2, 8 if m.kind != 'creeper' else 8)
    if stripe: b.side[:, ::3, :3] = rgb(stripe)
    m.cube(bone, (x0 - 4, y - .8, z0 - 4), (8, 2, 8), b, inflate=.6, name='scarf')
    n = m.loose('scarf_end', (x0 + 2.4, y, z0 - 4.6), 'body', (7, 0, 5), walk=2); art = mat.paint(m.rng, tail_length, 3)
    if stripe: art[1::3, :, :3] = rgb(stripe)
    b = Box(3, tail_length, 1); b.side[:] = np.tile(art, (1, 3, 1))[:, :8]; m.cube(n, (x0 + .9, y - tail_length + .6, z0 - 5), (3, tail_length, .8), b, name='scarf')


def beanie(m, mat, band=None, bobble=None, low=3):
    x, y, z = head_at(m); b = box(m.rng, mat, 8, low, 8); b.side[:, ::2, :3] = (b.side[:, ::2, :3] * .9).astype(np.uint8)
    if band is not None: b.side[-1:, :] = band.paint(m.rng, 1, b.side.shape[1])
    m.cube(m.head, (x - 4, y + 9 - low, z - 4), (8, low, 8), b, inflate=.55, name='beanie'); block(m, m.head, (x, y + 9.4, z), (6, 1, 6), mat, name='beanie')
    if bobble is not None: block(m, m.head, (x, y + 10.2, z), (3, 2.6, 3), bobble, name='bobble')


def peaked(m, mat, peak=None, h=2):
    x, y, z = head_at(m); block(m, m.head, (x, y + 7, z), (9, h, 9), mat, name='cap'); block(m, m.head, (x, y + 7, z - 5.6), (7, .8, 3), peak or mat, name='peak', edge=0)


def glasses(m, frame='#2b2a30', glass='#bfe6ee'):
    x, y, z = head_at(m); m.plane(m.head, (x - 4, y + 2, z - 4.5), (8, 3), sprite(".fff.fff\nffgfffgf\n.fff.fff", dict(f=frame, g=glass)), name='glasses')
    for k in (1, -1): block(m, m.head, (x + 4.2 * k, y + 3, z - 2.4), (.4, .8, 4.4), M([frame, frame], 'smooth'), name='glasses', edge=0)


@mob('Plaid Zombie')
def _(m):
    zombie(m, SKIN, SHIRT, JEANS, shoe=SHOES); shirt(m, M('#a8433a', 'cloth'), 10, 9, plaid('#5c2226', '#2a1a20')); belt(m, DARKLEATHER); beanie(m, CHARCOAL)


@mob('Farmhand Zombie', arm_r=40)
def _(m):
    zombie(m, SKIN, M('#cdb98c', 'cloth'), M('#50709c', 'cloth'), shoe=DARKLEATHER, sleeve=7); brim(m, STRAW, M('#8a3f34', 'cloth'), 12, (8, 2, 8), 6.6)
    b = box(m.rng, M('#50709c', 'cloth'), 8, 7, 4); b.front[0, 2:6] = [*rgb('#3d5880').astype(int), 255]; m.cube('body', (-4, 12, -2), (8, 7, 4), b, inflate=.3, name='dungarees')
    for x in (-2.5, 2.5): block(m, 'body', (x, 18.8, -2.3), (1.2, 5.4, .6), M('#50709c', 'cloth'), name='brace', edge=0); block(m, 'body', (x, 18.8, 2.3), (1.2, 5.4, .6), M('#50709c', 'cloth'), name='brace', edge=0); block(m, 'body', (x, 18.6, -2.7), (1, 1, .3), GOLD, name='button', edge=0)
    n = m.loose('wheat', (6, 13, -2), 'arm_r', (4, 0, 4)); flower(m, n, (6, 11, -3.6), 'wheat', '#e0bd5c', stem='#b99a3e', core='#e0bd5c')


@mob('Baker Zombie', arm_l=46)
def _(m):
    zombie(m, SKIN, CREAM, M('#6d6a66', 'cloth'), shoe=DARKLEATHER, sleeve=6); apron(m, APRON); x, y, z = head_at(m)
    block(m, 'hi_head', (0, 31, 0), (8.6, 2, 8.6), APRON, name='toque'); block(m, 'hi_head', (0, 33, 0), (10, 3, 10), APRON, name='toque'); block(m, 'hi_head', (.4, 36, .2), (7, 1.4, 7), APRON, name='toque')
    crust = M(gradient('#8f5a26', '#b97c38', '#d9a258', '#efc887'), 'plank'); block(m, 'arm_l', (-6, 12, -3.4), (3, 3, 11), crust, name='loaf'); block(m, 'arm_l', (-6, 14.6, -5), (2, .8, 1), CREAM, name='loaf', edge=0); block(m, 'arm_l', (-6, 14.6, -2), (2, .8, 1), CREAM, name='loaf', edge=0)
    for p in ((-2, 17, -2.7), (1.4, 14, -2.7)): block(m, 'body', p, (2, 1.4, .2), M('#cdb98c', 'cloth'), name='flour', edge=0)


@mob('Sailor Zombie')
def _(m):
    zombie(m, SKIN, SHIRT, M('#26385c', 'cloth'), shoe=SHOES); shirt(m, APRON, 10, 9, stripes('#2f4a7c')); block(m, 'hi_head', (0, 31, 0), (8.8, 2, 8.8), APRON, name='cap'); block(m, 'hi_head', (0, 32.6, 0), (7, 1, 7), M('#26385c', 'cloth'), name='cap')
    b = box(m.rng, M('#b5402f', 'cloth'), 8, 2, 4); m.cube('body', (-4, 22, -2), (8, 2, 4), b, inflate=.6, name='neckerchief'); block(m, 'body', (0, 19.4, -2.9), (2, 3, .6), M('#b5402f', 'cloth'), name='knot', edge=0)


@mob('Smith Zombie', arm_r=36)
def _(m):
    zombie(m, SKIN, M('#6f665c', 'cloth'), M('#3b3d45', 'cloth'), shoe=DARKLEATHER, sleeve=4); apron(m, LEATHER); gloves(m, DARKLEATHER, 4); b = box(m.rng, M('#8a3f34', 'cloth'), 8, 2, 8); m.cube('hi_head', (-4, 29.6, -4), (8, 2, 8), b, inflate=.35, name='headband')
    block(m, 'arm_r', (6, 11.6, -5), (1.2, 1.2, 10), OAK, name='haft', edge=0); block(m, 'arm_r', (6, 9.8, -10), (3, 5, 3), IRON, name='hammer'); belt(m, DARKLEATHER, pouch=LEATHER)


@mob('Hooded Zombie')
def _(m):
    zombie(m, SKIN, SHIRT, M('#3e4c66', 'cloth'), shoe=SHOES); grey = M('#767b84', 'cloth'); shirt(m, grey, 10, 10); hood(m, grey, 7, jag=.6, inflate=.6, opening=(1, 7, 1))
    block(m, 'body', (0, 14, -2.5), (6, 3, .6), grey.but(colors=[shift(c, -.05) for c in grey.ramp]), name='pocket')
    for x in (-1.5, 1.5): n = m.loose(f"cord_{'r' if x > 0 else 'l'}", (x, 22.4, -2.6), 'body', (6, 0, 3)); block(m, n, (x, 18.6, -2.8), (.6, 4, .4), APRON, name='cord', edge=0)


@mob('Raincoat Zombie')
def _(m):
    zombie(m, SKIN, SHIRT, JEANS, shoe=PINE); yellow = M(gradient('#a87a12', '#cfa01e', '#eec23a', '#f9dc6c'), 'smooth', .9); shirt(m, yellow, 11, 10); tail(m, yellow, 6, jag=.6); brim(m, yellow, None, 11, (8, 2, 8), 6.6, frayed=False); boots(m, M('#3f7a5c', 'smooth'), 5)
    for y in (14, 17, 20): block(m, 'body', (0, y, -2.5), (1.2, 1.2, .4), DARKLEATHER, name='toggle', edge=0)


@mob('Scholar Zombie', arm_l=50)
def _(m):
    zombie(m, SKIN, APRON, M('#5d4a3a', 'cloth'), shoe=DARKLEATHER, sleeve=9, hair=M('#4d3a2a', 'fur')); tweed = M('#7a6a4c', 'cloth'); coat(m, tweed, 10, jag=.6); glasses(m)
    for x in (-1, 1): block(m, 'body', (x, 21.6, -2.6), (1.6, 1.4, .6), WINE, name='bow_tie', edge=0)
    block(m, 'arm_l', (-6, 12.4, -3), (2, 8, 6), WINE, rot=(0, 0, 0), name='book'); block(m, 'arm_l', (-6, 12.8, -3.3), (1.4, 7.2, 6), APRON, name='pages', edge=0)


@mob('Feather Cap Skeleton')
def _(m):
    skeleton(m, BONE); brim(m, PINE, M('#8a5a2c', 'cloth'), 10, (8, 2, 8), 6.8, frayed=False, tilt=0); feathers(m, 'hi_head', (3.4, 32.6, 1), '#c9503c', 2, 8); shirt(m, PINE, 7, 0, jag=1.4); quiver(m); belt(m, LEATHER)


@mob('Scarf Skeleton')
def _(m):
    skeleton(m, BONE); scarf(m, M('#a8433a', 'cloth'), '#efe6d2', 9); quiver(m)


@mob('Vest Skeleton')
def _(m):
    skeleton(m, BONE, wear=M('#6b5640', 'cloth')); shirt(m, LEATHER, 9, 0, jag=.8, opening=True); bandana = M('#3f5f8a', 'cloth'); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), bandana, 2.2, .4, .4, 0, name='bandana'); block(m, 'hi_head', (0, 29, 4.8), (3, 2, 1), bandana, name='knot', edge=0); quiver(m, DARKLEATHER); belt(m, DARKLEATHER)


@mob('Straw Hat Skeleton')
def _(m):
    skeleton(m, OLDBONE); hat = M(gradient('#8f7434', '#b89a4c', '#d9bd6c', '#eed792'), 'fur')
    for i, (w, h) in enumerate(((13, 1), (9, 1.4), (6, 1.2), (3, 1))): block(m, 'hi_head', (0, 30.8 + i * 1.1, 0), (w, h, w), hat, name='hat')
    shirt(m, HEMP, 8, 4, jag=2); quiver(m, WICKER)


@mob('Nightcap Skeleton')
def _(m):
    skeleton(m, BONE); night = M('#8aa7cf', 'cloth'); shirt(m, night, 11, 9, lambda y, x: '#f2efe4' if x % 3 == 0 else None, jag=.5); x, y, z = head_at(m)
    block(m, 'hi_head', (0, 30.6, 0), (8.8, 2, 8.8), APRON, name='nightcap'); block(m, 'hi_head', (0, 32.6, 0), (7, 2, 7), night, name='nightcap'); block(m, 'hi_head', (1.2, 34.4, .6), (5, 2, 5), night, rot=(0, 0, -15), name='nightcap')
    n = m.loose('cap_end', (3.6, 35, .8), 'hi_head', (6, 0, 10)); block(m, n, (4.8, 31, .8), (2.4, 5, 2.4), night, rot=(0, 0, 14), name='nightcap'); block(m, n, (5.6, 29, .8), (2.4, 2.4, 2.4), APRON, name='bobble')


@mob('Mossy Skeleton')
def _(m):
    skeleton(m, M('#b9bba0', 'bone')); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), MOSS, 2.4, 2.4, .35, .5, name='moss'); mantle(m, MOSS, 3, 2.6); tuft(m, 'hi_head', (2, 32, 1.6), GRASS, 4, 3); flower(m, 'hi_head', (-2, 32, -1), 'daisy', '#f2efe4', h=5); quiver(m)


CREEP = M(gradient('#2f6b2a', '#459a3c', '#5fba52', '#8ad67c', '#c0efb4'), 'leaf', .9)


@mob('Scarf Creeper')
def _(m): creeper(m, CREEP); scarf(m, M('#c9503c', 'cloth'), '#f0e2c4', 7); beanie(m, M('#c9503c', 'cloth'), APRON, APRON, 2)


@mob('Jumper Creeper')
def _(m):
    creeper(m, CREEP); wool = M('#3f5f8a', 'cloth'); b = box(m.rng, wool, 8, 9, 4)
    b.side[[2, 6], :, :3] = rgb('#efe6d2'); b.side[4, ::2, :3] = rgb('#d9a13c'); b.side[[3, 5], 1::4, :3] = rgb('#efe6d2'); b.side[-1, ::2, :3] = (b.side[-1, ::2, :3] * .85).astype(np.uint8)
    m.cube('body', (-4, 8, -2), (8, 9, 4), b, inflate=.4, name='jumper')


@mob('Flower Creeper')
def _(m):
    creeper(m, CREEP)
    for at, kind, c in (((1.4, 26, -.6), 'poppy', '#c9382e'), ((-2, 26, 1.2), 'daisy', '#f2efe4'), ((2.4, 26, 2.4), 'tulip', '#f0a03a')): flower(m, 'hi_head', at, kind, c)
    for at in ((-2.6, 26, -2.4), (.2, 26, 2.8)): tuft(m, 'hi_head', at, GRASS, 4, 3)


@mob('Capped Creeper')
def _(m):
    creeper(m, M(gradient('#4a6b1f', '#68902c', '#87b03d', '#abcf60', '#d3e99c'), 'leaf', .9)); peaked(m, M('#b5402f', 'cloth'), M('#8a2f26', 'cloth')); block(m, 'hi_head', (0, 25.4, -4.7), (3, 1.4, .3), APRON, name='badge', edge=0); block(m, 'hi_head', (0, 26.8, 0), (2, .6, 2), M('#8a2f26', 'cloth'), name='button', edge=0)


@mob('Mottled Creeper')
def _(m):
    creeper(m, M(gradient('#33502c', '#48703c', '#638d50', '#8bb073', '#bfd6a6'), 'leaf', .9))
    for cube in m.cubes:
        if cube.name in ('head', 'torso', 'foot'):
            for view in (cube.box.side, cube.box.top):
                field = noise(m.rng, *view.shape[:2], 2.4, 2.4); mask = (field > np.quantile(field, .68)) & (view[..., 3] > 0)
                if cube.name == 'head' and view is cube.box.side: mask[2:8, 9:15] = False
                view[mask] = M(gradient('#4a3b26', '#63502f', '#80693e'), 'leaf').paint(m.rng, *view.shape[:2])[mask]


SPI = M(gradient('#1d1815', '#2d2622', '#3e3530', '#544842', '#6e6058'), 'fur')


def banded(m, colour, rows):
    """Rings across the abdomen."""
    b = [c for c in m.cubes if c.name == 'abdomen'][0].box
    for row in rows: b.top[row, :, :3] = b.left[:, row, :3] = b.right[:, -1 - row, :3] = rgb(colour)


@mob('Garden Spider')
def _(m): spider(m, SPI, leg=SPI, knee=M('#d9b23a', 'fur'), eye='#c4201c'); banded(m, '#e0bc3e', (2, 3, 6, 9, 10))


@mob('Redback Spider')
def _(m):
    dark = M(gradient('#0f0e12', '#1a181e', '#27242c', '#38343e'), 'smooth'); spider(m, dark, leg=dark, eye='#c4201c'); b = [c for c in m.cubes if c.name == 'abdomen'][0].box
    stamp(b.top, "..rr..\n.rrrr.\n.rrrr.\n..rr..\n..rr..\n.rrrr.\n.rrrr.\n..rr..", dict(r='#c92a20'), 2, 2); stamp(b.back, "..rr..\n.rrrr.\n..rr..", dict(r='#c92a20'), 2, 1)


@mob('Brown Wolf Spider')
def _(m):
    fur = M(gradient('#4a3524', '#644a33', '#836446', '#a5835f', '#c9a983'), 'fur', 1.2); spider(m, fur, leg=fur, eye='#c4201c', knee=M('#4a3524', 'fur')); b = [c for c in m.cubes if c.name == 'abdomen'][0].box; b.top[:, 4:6, :3] = rgb('#e0c79c'); b.top[::3, 3:7, :3] = rgb('#e0c79c')


@mob('Grey Cellar Spider')
def _(m):
    fur = M(gradient('#4d5058', '#666a73', '#848891', '#a6aab1', '#cdd0d4'), 'fur'); spider(m, fur, leg=fur, eye='#c4201c', knee=M('#3d4048', 'fur')); web(m, 'rear', (0, 13.2, 9), 9, 11, axis='y')


@mob('Fisher Drowned', arm_l=30)
def _(m):
    drowned(m, SEASKIN_, M('#6f7f5c', 'cloth'), KELP, pants=M('#4a4f3c', 'cloth'), growth=False); olive = M('#8a8a58', 'cloth'); block(m, 'hi_head', (0, 31, 0), (8.6, 3, 8.6), olive, name='hat'); block(m, 'hi_head', (0, 30.4, 0), (12, 1, 12), olive, name='hat')
    for x, c in ((-2, '#e0703a'), (1.4, '#f2d24a')): block(m, 'hi_head', (x, 32, -4.6), (1, 1.6, .4), M([c, c], 'smooth'), name='fly', edge=0)
    n = m.loose('catch', (-6, 12, -2), 'arm_l', (9, 0, 8)); block(m, n, (-6, 9, -2), (.5, 3, .5), ROPE, name='line', edge=0); fish = M(gradient('#5c7c94', '#86a7ba', '#b6d0da', '#e2eef0'), 'smooth'); block(m, n, (-6, 3, -2), (2, 6, 3), fish, name='fish'); block(m, n, (-6, 1.4, -2), (1, 2, 4), fish, name='fish', edge=0)


@mob('Swimmer Drowned')
def _(m):
    drowned(m, SEASKIN_, M('#e8dfc6', 'cloth'), None, pants=M('#a8433a', 'cloth'), hem=5, sleeve=3, growth=False); shirt(m, APRON, 11, 3, stripes('#a8433a', 2)); x, y, z = head_at(m)
    glass = M(['#1d3b4a', '#2f6478', '#7cc4d0'], 'smooth'); block(m, 'hi_head', (0, 27.6, -4.4), (7, 2.8, .8), DARKLEATHER, name='goggles', edge=0)
    for k in (1, -1): block(m, 'hi_head', (2 * k, 28, -4.9), (2.4, 2, .4), glass, name='goggles', edge=0)
    b = box(m.rng, DARKLEATHER, 8, 1, 8); m.cube('hi_head', (-4, 28.4, -4), (8, 1, 8), b, inflate=.3, name='goggles')





@mob('Turbaned Husk')
def _(m):
    zombie(m, TAN, M('#8d6a44', 'cloth'), M('#6f5538', 'cloth'), sleeve=6); cloth = M('#d9c8a0', 'wrap'); block(m, 'hi_head', (0, 30, 0), (9.4, 2.4, 9.4), cloth, name='turban'); block(m, 'hi_head', (0, 32.2, 0), (8.4, 2, 8.4), cloth, name='turban'); block(m, 'hi_head', (0, 34, 0), (5, 1, 5), cloth, name='turban'); block(m, 'hi_head', (0, 31.4, -5), (1.6, 1.8, .6), M(['#1f6f7a', '#4fc9c0'], 'smooth'), name='brooch', edge=0)
    b = box(m.rng, M('#a8433a', 'cloth'), 8, 2, 4); m.cube('body', (-4, 13, -2), (8, 2, 4), b, inflate=.45, name='sash'); n = m.loose('sash_end', (3, 13.4, -2.6), 'body', (6, 0, 5)); m.plane(n, (1.5, 6.6, -2.8), (3, 7), hanging(m.rng, M('#a8433a', 'cloth'), 3, 7), name='cloth')


@mob('Digger Husk')
def _(m):
    zombie(m, TAN, M('#b9a070', 'cloth'), M('#7a6844', 'cloth'), shoe=DARKLEATHER, sleeve=6, belt=LEATHER); hat = M('#a98a55', 'cloth'); brim(m, hat, DARKLEATHER, 12, (8, 3, 8), 6.6, frayed=False); straps(m, LEATHER)
    block(m, 'body', (-5, 12, 0), (2, 5, 5), LEATHER, name='satchel'); block(m, 'body', (3, 14, 3.4), (1, 12, 1), OAK, rot=(0, 0, 16), name='brush', edge=0); block(m, 'body', (1.4, 24.4, 3.4), (2, 2.4, 1.4), M('#e0c79c', 'fur'), rot=(0, 0, 16), name='brush', edge=0)


@mob('Muffled Stray')
def _(m):
    skeleton(m, FROSTBONE_, wear=M('#7f93a3', 'cloth')); shirt(m, M('#6f8494', 'cloth'), 9, 6, jag=2.2); scarf(m, M('#c9962f', 'cloth'), '#8a5f1c', 8); beanie(m, M('#4a5d75', 'cloth'), SNOW, SNOW); quiver(m)





@mob('Wader Bogged')
def _(m):
    skeleton(m, M('#8f9468', 'bone')); wader = M('#5c5a3c', 'smooth', .8); shell(m, 'body', (-4, 12, -2), (8, 12, 4), wader, 7, .5, .3, 0, top=False, up=True, name='wader')
    for s, x in (('r', 1), ('l', -3)): m.cube('leg_' + s, (x, 0, -1), (2, 12, 2), box(m.rng, wader, 2, 12, 2), inflate=.5, name='wader')
    for x in (-2.5, 2.5): block(m, 'body', (x, 18, -2.3), (1, 6, .5), LEATHER, name='brace', edge=0); block(m, 'body', (x, 18, 2.3), (1, 6, .5), LEATHER, name='brace', edge=0)
    toadstool(m, 'hi_head', (-2, 32, 1), M('#b0402f', 'leaf'), MUSHSTEM, 4); toadstool(m, 'hi_head', (2, 32, -1), M('#b98b5a', 'leaf'), MUSHSTEM, 3); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), MOSS, 1.6, 1.8, .3, .4, name='moss'); quiver(m)


@mob('Courier Enderman')
def _(m):
    enderman(m, ENDER); peak = M('#3f5f8a', 'cloth'); block(m, 'skull', (0, 45, 0), (9, 2.4, 9), peak, name='cap'); block(m, 'skull', (0, 45, -5.4), (7, .8, 3), DARKLEATHER, name='peak', edge=0); block(m, 'skull', (0, 45.6, -4.8), (2, 1.4, .4), GOLD, name='badge', edge=0)
    b = Box(8, 12, 4)
    for y in range(12):
        x = round(y * 7 / 11)
        for c in (x, min(7, x + 1)): b.front[y, c] = b.back[y, 7 - c] = [*LEATHER.ramp[2], 255]
    m.cube('body', (-4, 26, -2), (8, 12, 4), b, inflate=.3, name='strap'); n = m.loose('satchel', (4.6, 30, 0), 'body', (4, 0, 5)); block(m, n, (4.8, 21.6, 0), (3, 7, 8), LEATHER, name='satchel'); block(m, n, (5, 25.6, 0), (3.2, 3, 8.4), DARKLEATHER, name='flap'); block(m, n, (4.6, 28.4, 1), (1, 2.4, 4), APRON, rot=(8, 0, 0), name='letter', edge=0)


@mob('Gardener Enderman')
def _(m):
    enderman(m, ENDER); hat = STRAW; block(m, 'skull', (0, 46, 0), (13, 1, 13), hat, name='hat'); block(m, 'skull', (0, 47, 0), (8, 2.6, 8), hat, name='hat'); block(m, 'skull', (0, 47, 0), (8.4, 1, 8.4), M('#a8433a', 'cloth'), name='ribbon'); flower(m, 'skull', (3.4, 47.6, -3.4), 'poppy', '#c9382e', h=5)
    green = M('#4f7a4a', 'cloth'); b = box(m.rng, green, 8, 11, 4); b.back[:] = 0; b.left[:] = b.right[:] = 0; b.top[:] = b.bottom[:] = 0; b.front[:3, :2] = b.front[:3, 6:] = 0; m.cube('body', (-4, 24, -2), (8, 11, 4), b, inflate=.4, name='apron'); block(m, 'body', (0, 27, -2.8), (4, 2.6, .5), green, name='pocket', edge=0); block(m, 'body', (1, 28.6, -2.9), (.8, 3, .4), OAK, name='trowel', edge=0)


@mob('Dapper Enderman')
def _(m):
    enderman(m, ENDER); silk = M(gradient('#1d1b24', '#2b2834', '#3d3947', '#575263'), 'smooth', .8); block(m, 'skull', (0, 46, 0), (11, 1, 11), silk, name='hat'); block(m, 'skull', (0, 47, 0), (7, 6, 7), silk, name='hat'); block(m, 'skull', (0, 47, 0), (7.4, 1.4, 7.4), M('#7d4fb0', 'cloth'), name='ribbon', edge=0)
    b = box(m.rng, APRON, 4, 9, 1); m.cube('body', (-2, 28, -2.35), (4, 9, 1), b, name='shirt'); robe(m, M('#4a3a66', 'cloth'), 11, .8, sleeve=0, inflate=.45); m.cubes[-1].box.front[:, 2:6] = 0
    for k in (1, -1): block(m, 'body', (1.2 * k, 35.6, -2.9), (2, 1.8, .6), M('#7d4fb0', 'cloth'), name='bow_tie', edge=0)
