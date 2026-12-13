"""The Black Sails: a drowned crew in red, bone, tarred wood and tarnished gold, with the vermin that live aboard."""
from creatures import *
from mobs_a import drowned
from mobs_b import GOLD_HEX, KELP, crab
from mobs_c import HULL, TAR, net

BLACK = M(gradient('#14131b', '#201f2a', '#2e2c3a', '#413e4e', '#5a5567'), 'cloth')
SCARLET = M(gradient('#4f1720', '#75212a', '#9c3034', '#c04a42', '#d97058'), 'cloth')
PLUM = M(gradient('#2a1524', '#432035', '#5f2d46', '#7f4059', '#a05f72'), 'cloth')
SAIL = M(gradient('#8f8468', '#b3a683', '#d1c6a2', '#e6ddbf', '#f5efd9'), 'cloth')
NAVY = M(gradient('#161d30', '#222d47', '#314161', '#475b80', '#64799c'), 'cloth')
SOOT = M(gradient('#1c1a1d', '#2c292b', '#413c3b', '#5c5450'), 'cloth')
BRONZE = M(gradient('#4a2f1a', '#74491f', '#a06c2c', '#c9943f', '#ecc668'), 'metal', 1.1)
GUNMETAL = M(gradient('#17181e', '#25272f', '#383b45', '#52565f', '#767b84'), 'metal', 1.2)
STEEL = M(gradient('#5f6a75', '#86919b', '#adb7bf', '#d3dade', '#f2f5f5'), 'metal', 1.1)
WOODEN = M(gradient('#3f2a1a', '#5c3f26', '#7c5835', '#9d7548', '#bb9460'), 'plank')

SKULL = """
.bbb.
bbbbb
bkbkb
bbbbb
.bkb."""


def stripes(m, one, two, bones=('body', 'arm_r', 'arm_l'), period=4, wide=2, skip=0):
    """Hoops around a shirt, following the cloth's own light."""
    for c in m.cubes:
        if c.bone in bones and c.name in ('torso', 'arm'):
            h = c.box.side.shape[0]
            for y in range(skip, h):
                row = c.box.side[y]
                cloth = np.abs(row[:, None, :3].astype(int) - one.ramp[None].astype(int)).sum(-1).min(1) < 6
                if (y - skip) % period >= period - wide:
                    row[cloth, :3] = two.paint(m.rng, 1, row.shape[0], bias=.12 - .3 * y / h)[0, cloth, :3]


def tricorn(m, felt, lace=None, emblem=True, y=6.2, plume=None, size=12):
    """A cocked hat: low crown, three brims turned up to points at the front and both sides."""
    x, y0, z = head_at(m)
    y = y0 + y
    block(m, m.head, (x, y, z), (size - 2, 1, size - 2), felt, name='brim')
    block(m, m.head, (x, y + .8, z), (8, 3, 8), felt, inflate=.2, name='crown')
    def wall(w, h):
        b = box(m.rng, felt, w, h, 1)
        for view in (b.front, b.back):
            for i in range(w):
                up = h - 1 if abs(i - (w - 1) / 2) < w * .22 else h - 2
                view[:max(0, h - 1 - up), i] = 0
        if lace is not None:
            for view in (b.front, b.back):
                for i in range(w):
                    col = np.flatnonzero(view[:, i, 3])
                    view[col[0], i, :3] = lace.ramp[2 + i % 3]
            b.top[:] = lace.paint(m.rng, b.d, b.w, True)
        return b
    h = 4
    half = size / 2
    # Two long brims meet at a point over the brow; the third closes the back.
    for k in (1, -1):
        o = (x, y + .5, z - half + .2)
        m.cube(m.head, (x if k > 0 else x - size + .6, y + .4, z - half), (size - .6, h, 1), _sized(wall, size - .6, h), rot=(0, -45 * k, 0), origin=o, name='cocked')
    m.cube(m.head, (x - 5.4, y + .4, z + 3.4), (10.8, 3, 1), _sized(wall, 10.8, 3), name='cocked')
    if emblem:
        # A carved bone badge pinned where the two front brims meet.
        bone_ = box(m.rng, M('#e9e2cc', 'bone'), 5, 5, 1, edge=0); stamp(bone_.front, "_bbb_\nbbbbb\nbkbkb\nbbbbb\n_bkb_", dict(b='#e9e2cc', k='#191820')); bone_.back[:] = bone_.front[:, ::-1]
        bone_.top[:, (0, -1)] = 0; bone_.bottom[:, (0, -1)] = 0; bone_.right[(0, -1), :] = bone_.left[(0, -1), :] = 0
        m.cube(m.head, (x - 2.5, y - .2, z - half - 1.1), (5, 5, 1), bone_, name='emblem')
    if plume is not None:
        n = m.loose('plume', (x - 3.4, y + 2.4, z + 2), m.head, (6, 0, 5)); card(m, n, (x - 3.4, y + 2, z + 2), rising(m.rng, plume, 5, 10, 1), 70, cross=True, name='plume')


def _sized(wall, w, h):
    return wall(math.ceil(w - 1e-6), h)


def bandana(m, cloth, dots=None, knot=True):
    """Tied low over the brow, with loose ends behind."""
    x, y, z = head_at(m)
    shell(m, m.head, (x - 4, y, z - 4), (8, 8, 8), cloth, 2.6, .5, .42, 0, name='bandana')
    if dots is not None:
        c = m.cubes[-1].box
        for view in (c.side[:2], c.top):
            view[(np.add.outer(np.arange(view.shape[0]), np.arange(view.shape[1])) % 4 == 0) & (view[..., 3] > 0), :3] = rgb(dots)
    if knot:
        block(m, m.head, (x, y + 4.8, z + 5), (3, 2, 2), cloth, name='knot')
        for i, dx in enumerate((-1.1, 1.1)):
            n = m.loose(f'tail{i}', (x + dx, y + 5.4, z + 5.4), m.head, (9, 0, 5), phase=i * .25); card(m, n, (x + dx, y + 5.4, z + 5.4), hanging(m.rng, cloth, 3, 7, 1), 10 if dx > 0 else -10, hang=True, name='tail')


def patch(m, side=1, strap=TAR):
    """Eye patch with a strap right round the head."""
    x, y, z = head_at(m)
    b = Box(8, 8, 8)
    b.side[3, :] = [*strap.ramp[1].astype(int), 255]
    cols = slice(1, 3) if side > 0 else slice(5, 7)
    b.front[3:5, cols] = [*rgb('#15141b').astype(int), 255]
    m.cube(m.head, (x - 4, y, z - 4), (8, 8, 8), b, inflate=.3, name='patch')


def cutlass(m, bone='arm_r', x=6, length=12, guard=BRONZE, blade=STEEL, broad=2):
    """Held fist-up: grip through the hand, a curved blade that rises at its tip."""
    block(m, bone, (x, 11.6, -1), (1, 1, 5), DARKLEATHER, name='grip', edge=0)
    block(m, bone, (x, 10.4, -3.6), (3, 4, 1), guard, name='guard'); block(m, bone, (x, 9.9, -1), (1, 1, 5), guard, name='guard', edge=0)
    n = length - 4
    b = box(m.rng, blade, 1, broad, n, edge=0); b.side[-1, :, :3] = blade.ramp[-1]; b.bottom[:, :, :3] = blade.ramp[-1]
    block(m, bone, (x, 11.2, -4 - n / 2), (1, broad, n), blade, art=b, name='blade')
    t = (x, 11.2, -4 - n)
    b = box(m.rng, blade, 1, broad, 5, edge=0); b.side[-1, :, :3] = blade.ramp[-1]
    m.cube(bone, (x - .5, 11.2, -9 - n + .3), (1, broad, 5), b, rot=(22.5, 0, 0), origin=t, name='blade')


def gold_teeth(m):
    """A single gold tooth catches the light."""
    for c in m.cubes:
        if c.bone == m.head and c.name in ('head', 'skull'):
            c.box.front[6, 5, :3] = rgb('#f2c84b')


def keg(m, bone, at, size, hoop=IRON, rot=(0, 0, 0), face=True, along='y'):
    """Coopered barrel with iron hoops."""
    w, h, d = size
    b = box(m.rng, WOODEN, w, h, d)
    for y in (1, h - 2):
        if along == 'y':
            b.side[y, :, :3] = hoop.paint(m.rng, 1, b.side.shape[1])[0, :, :3]
    if along == 'y':
        for view in (b.top, b.bottom):
            view[0, :, :3] = view[-1, :, :3] = hoop.ramp[2]; view[:, 0, :3] = view[:, -1, :3] = hoop.ramp[2]
    x, y, z = at
    return m.cube(bone, (x - w / 2, y, z - d / 2), size, b, rot=rot, origin=at, name='keg')


# ------------------------------------------------------------ the crew
@mob('Deckhand', arm_r=30, arm_l=74, blade=True, leap=True, cycle=.9)
def _(m):
    skin = M('#8fae86'); zombie(m, skin, SAIL, NAVY, eye='#1b2420', glow='#ffd27a', sleeve=8, hem=8, jag=2.2)
    stripes(m, SAIL, SCARLET); bandana(m, SCARLET, '#f1e3c4'); patch(m, 1); gold_teeth(m)
    sash = M(gradient('#8a5a1f', '#b57f2c', '#dba544', '#f2cf77'), 'cloth'); b = box(m.rng, sash, 8, 2, 4); m.cube('body', (-4, 12.6, -2), (8, 2, 4), b, inflate=.5, name='sash')
    n = m.loose('sash_end', (3.4, 13.4, -2.7), 'body', (8, 0, 4)); card(m, n, (3.4, 13.6, -2.7), hanging(m.rng, sash, 3, 8, 1), 0, hang=True, name='sash')
    cutlass(m); block(m, 'leg_l', (-2, 0, 0), (2.4, 6.4, 2.4), WOODEN, name='peg', edge=0)
    # The left shin is a peg, so take the painted foot away below the knee.
    for c in m.cubes:
        if c.bone == 'leg_l' and c.name == 'leg': c.box.side[6:] = 0; c.box.bottom[:] = 0
    b = Box(4, 2, 4); b.side[:] = IRON.paint(m.rng, 2, 16); b.top[:] = b.bottom[:] = IRON.paint(m.rng, 4, 4, True); m.cube('leg_l', (-4, 5.4, -2), (4, 2, 4), b, inflate=.2, name='cup')


@mob('Powder Monkey', waddle=5)
def _(m):
    hide = M(gradient('#3a3230', '#53463f', '#6f5e50', '#8f7b66', '#b09c82'), 'skin', 1.2, accent=M('#2a2425'), density=.14)
    creeper(m, hide, feet=SOOT, eye='#17120f', pupil='#ffd36b', glow='#ffc04a', face=WIDE_CREEPER); bandana(m, SCARLET, '#f1e3c4')
    b = box(m.rng, WOODEN, 12, 11, 10)
    for y in (1, 2, 8, 9): b.side[y, :, :3] = IRON.paint(m.rng, 1, b.side.shape[1])[0, :, :3]
    for view in (b.top, b.bottom): view[0, :, :3] = view[-1, :, :3] = IRON.ramp[2]; view[:, 0, :3] = view[:, -1, :3] = IRON.ramp[2]
    stamp(b.front, ".bbbbb..\nbbbbbbb.\nbkkbkkb.\nbkkbkkb.\n.bbkbb..\n..bkb...", dict(b='#e9e2cc', k='#211f27'), 3, 3)
    m.cube('body', (-6, 6.4, -5), (12, 11, 10), b, name='keg')
    for x, z in ((4.6, 3.4), (-4.4, 3.2)): block(m, 'body', (x, 17.2, z), (2, 1, 2), TAR, name='bung')
    n = m.loose('fuse', (4.6, 18, 3.4), 'body', (7, 0, 9), beats=2); block(m, n, (4.6, 18, 3.4), (.8, 5, .8), ROPE, rot=(0, 0, -22.5), origin=(4.6, 18, 3.4), name='fuse', edge=0)
    block(m, n, (6.7, 22.4, 3.4), (1.6, 1.6, 1.6), M(['#ff7a2c', '#ffd36b', '#fff6cf'], 'smooth', 1.5), glow=15, name='spark', edge=0)
    img = sprite("..o..\n.oyo.\noywyo\n.oyo.\n..o..", dict(o='#ff8a2c', y='#ffd36b', w='#fffbe0')); card(m, n, (6.7, 20.8, 3.4), img, 20, cross=True, glow=15, name='spark')
    for k in (1, -1): block(m, 'body', (6.2 * k, 12, 0), (1, 4, 3), ROPE, name='lashing')


@mob('Crowsnest Marksman')
def _(m):
    skeleton(m, M('#cfc8ae', 'bone', accent=M('#7f9a86', 'moss'), density=.12), eye='#17151c', glow='#ff6a4a', wear=NAVY, bowmat=M(gradient('#2a1a14', '#4a2c1c', '#70452a', '#95653c'), 'plank'), grip=SCARLET)
    tricorn(m, BLACK, BRONZE, plume=M(gradient('#7a1f2a', '#b33238', '#e0604c', '#ffa07a'), 'fur')); coat(m, NAVY, 9, skirt=8, trim='#c9943f'); belt(m, TAR, GOLD_HEX, pouch=LEATHER)
    # Brass spyglass strapped over the good eye.
    block(m, 'hi_head', (-2, 27.2, -6), (2, 2, 4), BRONZE, name='glass', edge=0); block(m, 'hi_head', (-2, 26.7, -8.6), (3, 3, 2), BRONZE, name='glass'); block(m, 'hi_head', (-2, 27.2, -9.8), (2, 2, .4), M(['#8fe3ff', '#e8fbff'], 'smooth'), glow=11, name='lens', edge=0)
    n = m.loose('quiver', (2.5, 23, 2.6), 'body', (3, 0, 2)); block(m, n, (2.6, 14.4, 4), (4, 9, 3), DARKLEATHER, rot=(0, 0, 22.5), origin=(2.6, 19, 4), name='quiver')
    for i, (x, c) in enumerate(((4, '#e6ddbf'), (5.2, '#c04a42'), (6.2, '#e6ddbf'))): card(m, n, (x, 21.6 + i * .5, 4), sprite("ww.\n.ww\nww.\n.s.", dict(w=c, s='#7c5835')), 20, rot=(0, 20, -22.5), name='fletching')


@mob('Sooty Gunner', arm_r=22, arm_l=70, touch=True, leap=True)
def _(m):
    skin = M('#a07a5c', accent=M('#3a302c'), density=.30, size=2.6); zombie(m, skin, SOOT, M('#6a5138', 'cloth'), shoe=TAR, eye='#ff9a3d', glow='#ff9a3d', pupil='#ffe9a0', sleeve=2, hem=10, jag=1)
    apron = M(gradient('#3a2418', '#553523', '#734a30', '#916342'), 'cloth', .9); b = Box(8, 12, 4); b.front[2:] = apron.paint(m.rng, 10, 8); b.front[2:4, (0, 1, 6, 7)] = 0; b.side[8:10] = apron.paint(m.rng, 2, 24); m.cube('body', (-4, 12, -2), (8, 12, 4), b, inflate=.5, name='apron')
    n = m.loose('apron_end', (0, 12.4, -2.6), 'body', (6, 0, 0)); card(m, n, (0, 12.6, -2.6), hanging(m.rng, apron, 8, 7, 1.2), 0, hang=True, name='apron')
    bandana(m, M(gradient('#7a6a48', '#a08c5f', '#c6b27f', '#e3d5a6'), 'cloth')); visor(m, BRONZE, '#ffb13d', 3, 9, DARKLEATHER); gloves(m, DARKLEATHER, 5, .45)
    # Linstock: a forked pole with slow match wound round it, burning at the tip.
    block(m, 'arm_r', (6, 11.4, -4), (1, 1, 22), WOODEN, name='linstock', edge=0); block(m, 'arm_r', (6, 11.1, -11), (1.6, 1.6, 5), ROPE, name='match', edge=0); block(m, 'arm_r', (6, 11.4, -16), (3, 1, 1), IRON, name='fork', edge=0)
    for k in (1, -1): block(m, 'arm_r', (6 + 1.4 * k, 11.4, -17.4), (.8, 1, 3), IRON, name='fork', edge=0)
    block(m, 'arm_r', (6, 11.2, -18), (1.4, 1.4, 2), M(['#ff5a1c', '#ffb13d', '#fff2b0'], 'smooth', 1.5), glow=15, name='ember', edge=0)
    n = m.loose('rammer', (-3, 23, 3), 'body', (2, 0, 2)); block(m, n, (-3, 8, 3.4), (1, 22, 1), WOODEN, rot=(0, 0, 22.5), origin=(-1, 17, 3.4), name='rammer', edge=0); block(m, n, (-3, 28, 3.4), (3, 4, 3), M('#b09c82', 'fur'), rot=(0, 0, 22.5), origin=(-1, 17, 3.4), name='swab')
    for x, y in ((2.4, 12.6), (-2.4, 12.6)): block(m, 'body', (x, y - 1, -3.4), (3, 3, 2), GUNMETAL, name='shot')


@mob('Chainhook Boatswain', arm_r=24, arm_l=40, reach=70, cycle=1.1, lash=True, leap=True)
def _(m):
    skin = M('#7f9a94'); zombie(m, skin, SAIL, BLACK, shoe=TAR, eye='#8ff0e0', glow='#8ff0e0', sleeve=0, hem=11)
    stripes(m, SAIL, NAVY, ('body',)); coat(m, SCARLET, 10, .8, trim='#c9943f'); pauldrons(m, GUNMETAL, (6, 3, 6), 21.6, spike=IRON)
    b = Box(8, 8, 8); beard = M(gradient('#3a2a22', '#5c4030', '#85603f', '#a98255'), 'fur'); b.side[5:] = beard.paint(m.rng, 3, 32); b.front[5, 2:6] = 0; b.back[:] = 0; m.cube('hi_head', (-4, 24, -4), (8, 8, 8), b, inflate=.35, name='beard')
    card(m, 'hi_head', (0, 25.6, -4.7), hanging(m.rng, beard, 8, 6, 1.6), 0, hang=True, name='beard'); bandana(m, BLACK, None)
    for s in 'rl': shell(m, 'arm_' + s, (4 if s == 'r' else -8, 12, -2), (4, 12, 4), M('#3d5f6e', 'web', 1.3), 7, 1, .02, .3, top=False, holes=.5, name='ink')
    belt(m, TAR, GOLD_HEX, 13); gloves(m, DARKLEATHER, 3, .4)
    # Right fist drags a length of anchor chain that ends in a boarding hook.
    n = m.bone('chain_r', (6, 12, 0), 'arm_r'); m.sway(n, (10, 0, 8), beats=1, walk=1.8)
    for i in range(2): block(m, n, (6, 9.4 - i * 2.4, 0), (3, 3, 1) if i % 2 else (1, 3, 3), GUNMETAL, name='link', edge=0)
    block(m, n, (6, 3, 0), (2, 4, 2), GUNMETAL, name='shank'); block(m, n, (6, 1.4, -1.4), (2, 2, 5), GUNMETAL, name='hook'); block(m, n, (6, 2.4, -4.6), (2, 4, 2), GUNMETAL, name='hook'); block(m, n, (6, 6, -4.9), (1, 2, 1), STEEL, name='point', edge=0)
    # Left hand is gone. An iron hook took its place.
    block(m, 'arm_l', (-6, 10.6, 0), (5, 3, 5), LEATHER, name='cuff'); block(m, 'arm_l', (-6, 8, 0), (1, 3, 1), STEEL, name='hook', edge=0); block(m, 'arm_l', (-6, 7, -1.2), (1, 1, 3.4), STEEL, name='hook', edge=0); block(m, 'arm_l', (-6, 7.4, -3), (1, 3, 1), STEEL, name='hook', edge=0)


@mob('Captain Blacktide', arm_r=32, arm_l=26, blade=True, leap=True, signal=True, cycle=1.15)
def _(m):
    skin = M(gradient('#22393d', '#31545a', '#467478', '#65988f', '#93bda3'), 'skin', 1.2); drowned(m, skin, SAIL, None, eye='#7dffd8', pupil='#e9fff6', sleeve=9, hem=12, pants=BLACK, shoe=TAR)
    red = M(gradient('#33101a', '#531a25', '#782632', '#9f3a3f', '#c25b50'), 'cloth'); coat(m, red, 12, .6, trim=GOLD_HEX)
    # Frock coat: deep skirts on both sides, broad cuffs, gold frogging.
    for k in (1, -1):
        n = m.loose(f'skirt_{"r" if k > 0 else "l"}', (3 * k, 13, 1), 'body', (6, 0, 2), walk=2, phase=.2 * k); art = red.paint(m.rng, 10, 4); art[-1, :, :3] = rgb(GOLD_HEX); m.plane(n, (4.5 * k, 3, -2.4), (4, 10), art, axis='x', name='skirt')
    tail(m, red, 10, 9); cape(m, M(gradient('#12151c', '#1c222d', '#2a3240', '#3d4759'), 'cloth'), 15, 10, trim=GOLD_HEX, jag=2.4)
    for s, x in (('r', 6), ('l', -6)):
        block(m, 'arm_' + s, (x, 13.4, 0), (5, 4, 5), red, inflate=.3, name='cuff'); block(m, 'arm_' + s, (x, 16.6, 0), (5, 1, 5), GOLD, inflate=.35, name='lace'); block(m, 'arm_' + s, (x + (.4 if s == 'r' else -.4), 22.6, 0), (6, 2, 6), GOLD, name='epaulette')
        n = m.loose('fringe_' + s, (x + (3 if s == 'r' else -3), 22.6, 0), 'arm_' + s, (3, 0, 6)); card(m, n, (x + (3.6 if s == 'r' else -3.6), 22.8, 0), hanging(m.rng, M(['#a87a24', '#e6b53c', '#ffe08a'], 'fur'), 6, 3, .6), 90, hang=True, name='fringe')
    for y in (14.6, 17.2, 19.8):
        for k in (1, -1): block(m, 'body', (2 * k, y, -2.5), (2, 1, .6), GOLD, name='frog', edge=0)
    belt(m, TAR, GOLD_HEX, 13); straps(m, DARKLEATHER, GOLD_HEX); tricorn(m, M(gradient('#0f0e15', '#1a1922', '#282633', '#3a3746'), 'cloth'), GOLD, size=14, plume=M(gradient('#174a48', '#2a7a70', '#57b59b', '#a8ecc8'), 'fur'))
    # A beard of living kelp that never stops moving.
    strand = M(gradient('#14301f', '#22502e', '#387a3e', '#6aa24e', '#a9cb6a'), 'strata', 1.2)
    for i, (x, l, z) in enumerate(((-3, 8, -4.5), (-1.4, 11, -4.9), (.4, 12, -5.2), (1.9, 10, -4.8), (3.2, 7, -4.4))):
        n = m.loose(f'kelp{i}', (x, 26, z), 'hi_head', (8, 0, 6), beats=1 + i % 2, phase=i * .19); card(m, n, (x, 26.2, z), hanging(m.rng, strand, 3, l, 1.2), (12, -8, 4, -14, 8)[i], hang=True, name='beard')
    barnacles(m, 'hi_head', [(-4.4, 28, 2), (4.4, 25.6, 0)]); barnacles(m, 'arm_l', [(-8.2, 19, 1)]); coral(m, 'body', (-5, 23.4, 2.4), 'branch', '#e2574c', 20)
    cutlass(m, length=16, guard=GOLD, blade=M(gradient('#2c5b5e', '#4f8f8c', '#8cc7ba', '#d6f5e4', '#ffffff'), 'metal', 1.2), broad=2)
    # Ghost light in the off hand: the lantern he lures ships with.
    lantern(m, 'arm_l', (-6, 12, 0), BRONZE, '#5ff2c4', 2, (5, 6, 5), 14)


@mob('Keelhauled', arm_r=72, arm_l=86, leap=True)
def _(m):
    drowned(m, M('#5d7f7c', accent=M('#8a5a5c'), density=.10), M('#8f8a74', 'cloth'), KELP, eye='#c8fff0', sleeve=3, hem=6, pants=M('#4a4c52', 'cloth'))
    stripes(m, M('#8f8a74', 'cloth'), M('#54464c', 'cloth'), ('body',))
    # Still wearing the rope and irons he was dragged under in.
    for y in (13.4, 16.2, 19): b = box(m.rng, ROPE, 8, 1, 4, edge=0); m.cube('body', (-4, y, -2), (8, 1, 4), b, inflate=.26, rot=(0, 0, 4 - (y * 10) % 9), name='rope')
    n = m.loose('rope_end', (2, 14, 2.8), 'body', (10, 0, 7)); card(m, n, (2, 14.4, 2.8), hanging(m.rng, ROPE, 2, 12, 1), 15, hang=True, name='rope')
    for s, x in (('r', 6), ('l', -6)):
        block(m, 'arm_' + s, (x, 13, 0), (5, 2, 5), GUNMETAL, name='shackle'); c = m.bone('chain_' + s, (x, 13, 0), 'arm_' + s); m.sway(c, (12, 0, 9), beats=1, phase=.3 if s == 'r' else 0)
        for i in range(3 if s == 'r' else 2): block(m, c, (x, 10.4 - i * 2.2, 0), (2.6, 2.6, .8) if i % 2 else (.8, 2.6, 2.6), GUNMETAL, name='link', edge=0)
    block(m, 'leg_r', (2, 1.2, 0), (5, 2, 5), GUNMETAL, name='shackle'); barnacles(m, 'body', [(-2.6, 20.4, -3), (2.8, 21, 2.6)]); barnacles(m, 'hi_head', [(3.6, 30.6, -2), (-2, 31.6, 2), (-4.6, 26, 1)]); barnacles(m, 'leg_l', [(-4, 6, 0)])
    # Splinters of the keel.
    for x, y, z, r in ((-3, 17, 2.6, 45), (3, 20, 2.6, 22.5), (0, 22, 2.6, 45)): block(m, 'body', (x, y, z), (1, 5, 1), HULL, rot=(r, 0, 0), origin=(x, y, z), name='splinter', edge=0)


def rat(m, fur, skin, eye):
    """Long low body on a spider's gait, with four of the legs folded away into paws."""
    m.kind, m.face = 'rat', None
    m.bone('root', (0, 0, 0)); m.bone('body', (0, 6, 0), 'root'); m.bone('hi_head', (0, 6.5, -6), 'body'); m.shadow = (12, 11)
    for n, x, z in (('rf', 2.8, -4), ('lf', -2.8, -4), ('rb', 3.2, 4.4), ('lb', -3.2, 4.4)): m.bone('leg_' + n, (x, 4, z), 'root')
    block(m, 'body', (0, 2.6, 3.4), (8, 7, 8), fur, name='rump'); block(m, 'body', (0, 3, -3.4), (6, 5, 7), fur, name='chest'); block(m, 'body', (0, 9, 2.6), (4, 1, 7), fur, name='spine')
    block(m, 'hi_head', (0, 4, -8.6), (5, 5, 6), fur, name='head'); block(m, 'hi_head', (0, 4, -13), (3, 3, 4), fur, name='snout'); block(m, 'hi_head', (0, 5.8, -15.2), (1.6, 1.4, 1), skin, name='nose', edge=0)
    block(m, 'hi_head', (0, 2.8, -14), (1.6, 1.6, .6), M('#f2e9b8', 'bone'), name='teeth', edge=0)
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; n = m.loose('ear_' + s, (2.2 * k, 8.4, -7.4), 'hi_head', (0, 0, 5 * k), beats=2, phase=.2 * k); m.plane(n, (2.2 * k - (0 if k > 0 else 4), 8, -7.4), (4, 4), sprite(".ff.\nfppf\nfppf\n.ff.", dict(f=fur.ramp[1], p=skin.ramp[3])), rot=(0, -20 * k, -14 * k), origin=(2.2 * k, 8, -7.4), name='ear')
        m.plane('hi_head', (2.56 * k, 6.6, -10.6), (2, 1), sprite("ew" if k > 0 else "we", dict(e=eye, w='#fff0d0')), axis='x', glow=13, name='eye'); m.plane('hi_head', (1.5 * k - (0 if k > 0 else 5), 4.2, -14), (5, 3), sprite("....w\n..ww.\nww...", dict(w='#b9b0a4'))[:, ::k], rot=(0, -20 * k, 0), origin=(1.5 * k, 5, -14), name='whisker')
        for f, z in (('f', -4), ('b', 4.4)):
            x = (2.8 if f == 'f' else 3.2) * k; block(m, 'leg_' + s + f, (x, 1, z), (2, 3, 2) if f == 'f' else (3, 4, 4), fur, name='thigh', edge=0); block(m, 'leg_' + s + f, (x, 0, z - 1.4), (2, 1, 4), skin, name='paw', edge=0)
    last = 'body'
    for i, (w, z) in enumerate(((2, 7), (1.6, 12), (1.2, 17), (.8, 22))):
        last = m.bone(f'tail{i}', (0, 5.4 - i * .5, z), last); m.sway(last, (2 + i, 9 + 3 * i, 0), beats=1, phase=-i * .16, walk=1.6); block(m, last, (0, 4.8 - i * .5, z + 2.5), (w, w, 5.4), skin, name='tail', edge=0)


def _rat(m, opt):
    legs = {('leg_' + n, 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))] for n in ('rf', 'lf', 'rb', 'lb')}
    sniff = lambda t: (6 * max(0, sin(t)) * sin(6 * t), 10 * sin(t + .2), 0)
    m.anim('idle', 4, m.add_sways({**legs, ('hi_head', 'rotation'): sniff, ('body', 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))], ('body', 'position'): lambda t: (0, .2 * sin(2 * t), 0)}, 4, False)); m.anims['idle']['step'] = .1
    gait = {('leg_rf', 'rotation'): 0, ('leg_lf', 'rotation'): .12, ('leg_rb', 'rotation'): .5, ('leg_lb', 'rotation'): .62}
    m.anim('walk', .5, m.add_sways({**{k: (lambda t, p=p: (46 * sin(t + p), 0, 0)) for k, p in gait.items()}, ('body', 'rotation'): lambda t: (8 * sin(t + .1), 0, 0), ('hi_head', 'rotation'): lambda t: (-7 * sin(t + .1), 0, 0), ('body', 'position'): lambda t: (0, .9 * abs(sin(t)), 0)}, .5, True))
    m.anim('attack', .4, {('body', 'position'): ease([(0, (0, 0, 0)), (.3, (0, 1, 2)), (.55, (0, 1.6, -5)), (1, (0, 0, 0))]), ('body', 'rotation'): ease([(0, (0, 0, 0)), (.3, (10, 0, 0)), (.55, (18, 0, 0)), (1, (0, 0, 0))]), ('hi_head', 'rotation'): ease([(0, (0, 0, 0)), (.3, (24, 0, 0)), (.55, (-16, 0, 0)), (1, (0, 0, 0))])}, False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (12, 0, 10)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.4, (0, 0, 180)), (1, (0, 0, 180))]), ('root', 'position'): ease([(0, (0, 0, 0)), (.2, (0, 13, 0)), (.4, (0, 10, 0)), (1, (0, 10, 0))])}, False)


EXTRA['rat'] = _rat


@mob('Bilge Rat')
def _(m):
    rat(m, M(gradient('#302a2c', '#4a4040', '#65574d', '#85735f', '#a69378'), 'fur', 1.2), M(gradient('#7a4a4c', '#a86a66', '#cf958a', '#e9bdae'), 'strata', .8), '#ffd24a')
    shell(m, 'hi_head', (-2.5, 4, -11.6), (5, 5, 6), SCARLET, 1.4, .4, .3, 0, name='bandana'); block(m, 'body', (0, 3, -2.4), (7, 5, 1.4), DARKLEATHER, inflate=.1, name='collar'); block(m, 'body', (0, 2, -3.6), (2, 2, 1), GOLD, name='tag', edge=0)
    for i, (x, z) in enumerate(((-1.4, 3), (1.6, 1.6), (.2, 5))): block(m, 'body', (x, 9.6, z), (2, 1, 2), GOLD, rot=(0, 22.5 * i, 0), name='coin')


@mob('Broadside Hermit')
def _(m):
    coralshell = M(gradient('#4a1f2c', '#7a2f38', '#ab4640', '#d56f4e', '#f0a06a'), 'shell', 1.2); crab(m, coralshell, M('#d07a52', 'shell'), '#ffe24a', claws=coralshell, size=(12, 5, 9))
    for c in m.cubes:
        if c.name in ('stalk', 'eye', 'pupil'):  # Out to the sides, so the muzzle clears them.
            k = 1 if c.at[0] + c.size[0] / 2 > 0 else -1; c.at = (c.at[0] + 3.4 * k, c.at[1] - .4, c.at[2] - 3.6); c.origin = tuple(v + d for v, d in zip(c.origin, (3.4 * k, -.4, -3.6)))
    # An old deck gun on its carriage, worn as a shell. It points over the eyes.
    w = 8; barrel = box(m.rng, GUNMETAL, w, w, 20)
    for z in (3, 4, 12, 19):
        for v in (barrel.right, barrel.left): v[:, z] = [*BRONZE.ramp[3].astype(int), 255]
        barrel.top[z] = barrel.bottom[z] = [*BRONZE.ramp[3].astype(int), 255]
    for view in (barrel.front,): view[:] = GUNMETAL.paint(m.rng, w, w); view[2:6, 2:6] = [*rgb('#08080b').astype(int), 255]; view[1, 2:6] = view[6, 2:6] = [*BRONZE.ramp[3].astype(int), 255]; view[2:6, 1] = view[2:6, 6] = [*BRONZE.ramp[3].astype(int), 255]
    n = m.bone('gun', (0, 15, 4), 'rear'); m.cube(n, (-4, 14.4, -9), (w, w, 20), barrel, rot=(0, 0, 0), name='barrel')
    block(m, n, (0, 13.8, -9.4), (10, 9.2, 3), BRONZE, name='muzzle'); b = m.cubes[-1].box; b.front[2:8, 2:8] = [*rgb('#08080b').astype(int), 255]
    block(m, n, (0, 15.4, 12), (6, 6, 2), GUNMETAL, name='breech'); block(m, n, (0, 17, 14.2), (3, 3, 3), BRONZE, name='cascabel'); block(m, n, (0, 22.2, 7.6), (1, 2, 1), ROPE, name='fuse', edge=0); block(m, n, (0, 24, 7.6), (1.4, 1.4, 1.4), M(['#ff5a1c', '#ffb13d', '#fff2b0'], 'smooth', 1.5), glow=15, name='spark', edge=0)
    for k in (1, -1):
        block(m, 'rear', (5 * k, 11, 3.4), (2, 7, 14), WOODEN, name='cheek')
        for z in (-1.4, 8): b = box(m.rng, WOODEN, 2, 5, 5); b.right[2, 2, :3] = b.left[2, 2, :3] = IRON.ramp[-1]; m.cube('rear', (5 * k + (1 if k > 0 else -3), 9.4, z - 2.5), (2, 5, 5), b, name='truck')
    barnacles(m, n, [(3, 22.2, 2), (-2.6, 22.2, 9), (1, 22.2, -4)]); coral(m, n, (-2.6, 22.2, -2), 'branch', '#f7a63c', 30); vines(m, 'rear', KELP, [(6.4, 17, 4, 90), (-6.4, 17, 0, 90)], 8, 5)
    m.anim('shoot', .7, {(n, 'position'): ease([(0, (0, 0, 0)), (.12, (0, .6, 7)), (.3, (0, 0, 6)), (1, (0, 0, 0))]), (n, 'rotation'): ease([(0, (0, 0, 0)), (.14, (14, 0, 0)), (.5, (-3, 0, 0)), (1, (0, 0, 0))]), ('body', 'position'): ease([(0, (0, 0, 0)), (.16, (0, -1.6, 3)), (.5, (0, .3, .5)), (1, (0, 0, 0))])}, False)


@mob('Plunder Macaw', flap=40)
def _(m):
    red = M(gradient('#5f1420', '#92222b', '#c4363a', '#e8604c', '#ff9a78'), 'fur')
    bird(m, red, M(gradient('#8f1f2c', '#c4363a', '#f0b53a', '#f7d868'), 'plank', 1.3), M(gradient('#12325f', '#1f5796', '#3a8fd0', '#86d0f0'), 'plank', 1.2), M('#2c2a33', 'bone'), eye='#fff6e0', span=16, crest=M(gradient('#a12b30', '#e8604c', '#ffc061'), 'fur'), legs='#4a4650')
    m.cube('head', (-2.5, 4.4, -9.2), (5, 4, 4), (lambda b: b)(box(m.rng, M('#f4ecdc', 'smooth'), 5, 4, 4)), inflate=-.2, name='cheek'); block(m, 'head', (0, 8.2, -7.4), (6, 1, 6), BLACK, name='hat'); block(m, 'head', (0, 9, -7.2), (4, 2, 4), BLACK, name='hat'); img = sprite("b.b\nbbb\n.b.", dict(b='#e9e2cc')); m.plane('head', (-1.5, 8.6, -9.4), (3, 3), img, name='emblem'); m.cubes[-1].faces = ('north',)
    for i, (x, c) in enumerate(((-1.5, '#1f5796'), (0, '#c4363a'), (1.5, '#1f5796'))): card(m, 'tail', (x, 4.2, 10), M(gradient(shift(c, -.1), c, shift(c, .14)), 'plank').paint(m.rng, 12 - abs(i - 1) * 3, 2), 0, hang=True, rot=(-78, 6 * (i - 1), 0), name='quill')
    # It keeps hold of what it steals.
    for x in (-1.2, 1.2): block(m, 'body', (x, -.8, 4), (2, 1, 2), GOLD, rot=(0, 22.5, 0), name='coin')
