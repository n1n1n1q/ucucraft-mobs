"""Coats, faces and silhouettes of the fifteen lands."""
from fauna import *
from coat import hide as skin_of, lay, pelt, strand, tones, upright

BOTH = (-1, 1)
TUSK = M('#f5dfae', 'bone')
RUSSET = M('#b7562b', 'fur')
PEAT = M('#594038', 'fur')
JET = M('#332937', 'fur')
GOLDEN = M('#f6b439')
SCARLET = M('#cf3435')


def pig(m, hide, cheek, nose, tilt=22.5):
    barrel = quad(m, hide, (10, 9, 16), 6, 2.8, -5, 5, (10, -7))
    face(m, (0, 6, -10), (8, 8, 8), cheek, 3)
    ears(m, cheek, 4, 12.7, -9, tilt, 3, 3)
    muzzle(m, 7, -15, nose, 6)
    m.loose('tail', (0, 11, 8), 'body', (9, 8, 19), beats=2)
    block(m, 'tail', (0, 10.5, 9), (1, 1, 3), cheek)
    block(m, 'tail', (.5, 11.2, 10), (2, 1, 1), nose)
    m.bone('saddle', (0, 12, 0), 'body')
    block(m, 'saddle', (0, 12.3, 1), (12, 3, 10), LEATHER, name='seat')
    for s in BOTH:
        block(m, 'saddle', (s*5.55, 7, 1), (1, 6, 2), DARKLEATHER, name='girth')
        block(m, 'saddle', (s*5.8, 9, 1), (1, 2, 3), BRASS, name='buckle')
    return barrel


@animal('Orchard Saddleback', 'pig')
def _(m):
    hide = M('#562f36')
    b = pig(m, hide, M('#ab5851'), PINK, -22.5)
    for v in (b.left, b.right):
        v[:, 5:11] = CREAM.paint(m.rng, 9, 6)
    b.top[5:11] = CREAM.paint(m.rng, 6, 10)
    for s in BOTH:
        block(m, m.head, (s*2, 13.7, -10), (4, 1, 2), LEAF, rot=(0, 0, s*22.5), name='leaves')
    block(m, m.head, (0, 13.8, -11), (3, 2, 3), SCARLET, name='apple')
    block(m, m.head, (.4, 15.6, -11), (1, 1, 1), OAK, name='stem')


def comb(rng, mat, tip, w, h, d):
    """A clean row of bristle teeth with lit ends."""
    b = Box(w, h, d)
    reach = np.array([h - (i % 3) - int(rng.integers(0, 2)) for i in range(b.side.shape[1])])
    y = (h - 1 - np.arange(h))[:, None]
    b.side[:] = lay(mat, np.clip(.75 - y / h * .5 + tones(rng, 'shag', *b.side.shape[:2]) * .5, 0, .999))
    b.side[y >= reach - 1, :3] = tip.ramp[-2]
    b.side[y >= reach] = 0
    return b


def repaint(b, mat, kind='hide', **kw):
    """Lay a form-lit coat over a box that is already placed."""
    new = skin_of(kw.pop('rng'), mat, b.w, b.h, b.d, kind, **kw)
    b.side[:], b.top[:], b.bottom[:] = new.side, new.top, new.bottom
    return b


@animal('Bristle Boar', 'pig')
def _(m):
    # All shoulder, no hips, and a spine that stands up before it runs you down.
    rng = m.rng
    coat = M(gradient('#4f3226', '#68432f', '#835839', '#9e6f48', '#b98a5c'))
    mane = M(gradient('#231b22', '#32282d', '#453838', '#5b4b46', '#75625a'), 'fur')
    ember = M('#d9763a', 'fur')
    repaint(pig(m, coat, coat, M('#c4756b'), 45), coat, rng=rng, spine=.3)
    m.cube('body', (-6, 4.6, -9), (12, 12, 9), skin_of(rng, coat, 12, 12, 9, folds=(('right', .5, .5, 3, 6), ('left', .5, .5, 3, 6))), name='shoulder')
    m.cube('body', (-6, 4.6, -9), (12, 12, 9), pelt(rng, mane, 12, 12, 9, 4, 3, top=.8, low=.2), inflate=.3, name='mane')
    skull = next(c for c in m.cubes if c.name == 'head').box
    stamp(skull.front, 'kk....kk', dict(k=mane.ramp[0]), y=2)
    m.cube(m.head, (-4, 6, -14), (8, 8, 8), pelt(rng, mane, 8, 8, 8, 1, 1, top=.8, low=.5), inflate=.25, name='mane')
    for i, (y, z, w, h, d) in enumerate(((15.6, -6.6, 3, 6, 4), (15.6, -2.6, 3, 5, 4), (13.4, 2, 2, 4, 4), (13.4, 6, 2, 3, 3))):
        spine = m.loose(f'bristle_{i}', (0, y, z), 'body', (3, 0, 0), phase=i * .1, rot=(34, 0, 0))
        m.cube(spine, (-w / 2, y, z - d / 2), (w, h, d), comb(rng, mane, ember, w, h, d), name='bristle')
    crest = m.loose('bristle_4', (0, 13.4, -9), m.head, (3, 0, 0), phase=.05, rot=(30, 0, 0))
    m.cube(crest, (-1.5, 13, -11), (3, 4, 4), comb(rng, mane, ember, 3, 4, 4), name='bristle')
    for s in BOTH:
        at = (s * 3.4, 7, -15.6)
        m.cube(m.head, (at[0] - 1, 6.4, -16.6), (2, 4, 2), upright(rng, 2, 4, 2), rot=(6, 0, -14 * s), origin=at, name='tusk')


@animal('Reedbed Mudhog', 'pig')
def _(m):
    mud = M('#443235')
    cover(m.rng, pig(m, M('#827052', 'rough'), M('#72644d'), mud, -45), mud, 4, 2, up=True)
    block(m, 'body', (0, 13, 2), (9, 2, 9), MOSS, name='sod')
    m.loose('reeds', (0, 14, 3), 'body', (6, 0, 4))
    for x, z, h in ((-2, 1, 5), (0, 4, 7), (3, 3, 4)):
        block(m, 'reeds', (x, 14, z), (1, h, 1), GRASS, name='rush')
        block(m, 'reeds', (x, 13.8+h, z), (1, 3, 1), RUST, inflate=.25, name='cattail')
        block(m, 'reeds', (x+.7, 14, z), (1, 4, 1), LEAF, rot=(0, 0, -22.5), name='leaf')


@animal('Woolly Hog', 'pig')
def _(m):
    # A sheep's coat on a pig: tight curls with a ragged hem.
    rng = m.rng
    wool = M(gradient('#a8683a', '#c4844c', '#dba063', '#edbd80', '#fad9a4'), 'fur')
    pig(m, wool.but(contrast=.5), M(gradient('#a5624a', '#bd7a5c', '#d29472', '#e6b08c')), PINK)
    m.cube('body', (-6, 3, -8.5), (12, 12, 17), pelt(rng, wool, 12, 12, 17, 11, 3, 'down', .92, .3, tooth=3), name='fleece')
    m.cube(m.head, (-4, 6, -14), (8, 8, 8), pelt(rng, wool, 8, 8, 8, 3, 2, 'down', .95, .6), inflate=.25, name='forelock')
    for s in BOTH:
        block(m, m.head, (s*4.1, 6, -10), (1, 5, 5), wool, art=skin_of(rng, wool, 1, 5, 5, 'down', .9, .4), name='cheek')


@animal('Dune Warthog', 'pig')
def _(m):
    pig(m, M('#ba8253'), M('#915748'), PEAT, 45)
    for s in BOTH:
        block(m, m.head, (s*4, 6, -15), (2, 6, 2), TUSK, rot=(0, 0, -45*s), name='tusk')
        block(m, m.head, (s*4.5, 9, -12), (2, 2, 3), RUST, name='wart')
        block(m, m.head, (s*3, 5, -15.2), (1, 3, 1), HORN, rot=(0, 0, 22.5*s), name='tooth')
    block(m, 'body', (0, 13.5, -1), (2, 3, 12), PEAT, name='ridge')


@animal('Fig Beard Pig', 'pig')
def _(m):
    pig(m, M('#4c3937', 'fur'), M('#694637'), PINK, 45)
    m.loose('whiskers', (0, 8, -13), m.head, (6, 0, 2))
    for s in BOTH:
        block(m, 'whiskers', (s*4, 4, -12.5), (4, 5, 3), CREAM, rot=(0, 0, s*22.5), name='whisker')
        block(m, 'whiskers', (s*2, 2.5, -13.5), (3, 5, 2), STRAW, name='beard')
        block(m, 'whiskers', (s*5, 8.2, -13), (3, 1, 3), LEAF, name='leaf')
        block(m, 'whiskers', (s*5.4, 6.6, -14), (2, 2, 2), M('#a1456a'), name='fig')


def ox(m, hide, brow, nose=PEAT, width=12, height=11):
    b = quad(m, hide, (width, height, 18), 11, 3.3, -6, 6, (18, -8))
    block(m, 'body', (0, 12, -8), (7, 8, 6), hide, name='neck')
    face(m, (0, 13, -11), (8, 9, 7), brow, 4)
    ears(m, brow, 5, 17.5, -10, -22.5)
    muzzle(m, 13, -15, nose, 6)
    block(m, 'body', (0, 9, 5.5), (4, 2, 5), PINK, name='udder')
    m.loose('tail', (0, 19, 9), 'body', (-4, 0, 15), phase=.2)
    block(m, 'tail', (0, 10, 9.6), (1, 9, 1), hide)
    block(m, 'tail', (0, 7, 9.6), (2, 4, 2), PEAT, name='switch')
    return b


@animal('Buttercup Dairy', 'cow')
def _(m):
    ox(m, M('#fff1cf', 'fur', accent=M('#9c5933'), density=.37, size=4), CREAM, PINK)
    block(m, m.head, (0, 21.5, -11), (9, 1, 7), LEAF, inflate=.18, name='wreath')
    for s in BOTH:
        block(m, m.head, (s*4, 20.5, -9), (2, 4, 2), HORN, rot=(0, 0, -s*22.5), name='horn')
    for x, z in ((-4,-11), (-2,-14), (1,-14.2), (4,-12)):
        block(m, m.head, (x, 21, z), (3, 3, 2), GOLDEN, name='buttercup')
        block(m, m.head, (x, 22, z-1), (1, 1, 1), CREAM, name='heart')


@animal('Highland Cow', 'cow')
def _(m):
    rng = m.rng
    coat = M(gradient('#7d3420', '#9d4827', '#bd6231', '#d88042', '#eda15c'), 'fur')
    repaint(ox(m, coat.but(contrast=.5), coat.but(contrast=.5), PINK, 13), coat, 'fur', rng=rng, spine=.2)
    m.cube('body', (-6.5, 4, -9), (13, 18, 18), pelt(rng, coat, 13, 18, 18, 16, 5, top=.9, low=.12, tooth=3), inflate=.3, name='coat')
    for s in BOTH:
        block(m, m.head, (s*7, 20, -10), (7, 2, 2), HORN, rot=(0, 0, s*22.5), name='horn')
        block(m, m.head, (s*10.5, 22, -10), (1, 3, 1), BONE, name='tip')
    # You never quite see its eyes.
    hair = pelt(rng, coat, 9, 10, 8, 6, 3, top=.95, low=.4, tooth=3)
    hair.side[5:, :8] = hair.side[5:, 17:] = 0
    m.cube(m.head, (-4.5, 13, -15), (9, 10, 8), hair, inflate=.2, name='fringe')


@animal('Glacier Musk Ox', 'cow')
def _(m):
    rng = m.rng
    coat = M(gradient('#2c2229', '#3d3036', '#513f41', '#69534f', '#836a60'), 'fur')
    pale = M(gradient('#6f6260', '#877976', '#a0928c', '#b9aca3', '#d2c6bb'), 'fur')
    ox(m, coat.but(contrast=.5), coat.but(contrast=.5), DARK, 14, 12)
    m.cube('body', (-7, 2, -9), (14, 20, 18), pelt(rng, coat, 14, 20, 18, 19, 5, top=.8, low=.1, tooth=3), inflate=.4, name='mantle')
    m.cube('body', (-7, 16, -8), (14, 8, 13), pelt(rng, pale, 14, 8, 13, 6, 3, top=.9, low=.3, tooth=3), inflate=.7, name='hump')
    block(m, m.head, (0, 20.6, -11), (10, 3, 5), BONE, name='boss')
    for s in BOTH:
        block(m, m.head, (s*6, 14, -11), (2, 8, 3), BONE, name='horn')
        block(m, m.head, (s*6.4, 13.4, -13.6), (2, 2, 4), HORN, name='hook')


@animal('Sand Zebu', 'cow')
def _(m):
    sand = M('#d79556')
    ox(m, sand, M('#ae6637'), DARK, 10, 9)
    block(m, 'body', (0, 18, -4), (9, 6, 8), RUSSET, name='hump')
    block(m, 'body', (0, 23, -4), (6, 2, 5), RUSSET, name='peak')
    block(m, 'body', (0, 6, -9), (3, 9, 5), CREAM, rot=(22.5, 0, 0), name='dewlap')
    for s in BOTH:
        block(m, m.head, (s*5, 20, -9), (2, 7, 2), DARKHORN, rot=(0, 0, -22.5*s), name='horn')
        block(m, m.head, (s*6, 26, -9), (1, 3, 1), TUSK, rot=(0, 0, 22.5*s), name='point')


@animal('Painted Longhorn', 'cow')
def _(m):
    b = ox(m, M('#a33d27', accent=CREAM, size=3, density=.27), RUSSET)
    cover(m.rng, b, CREAM, 3, 2, up=True)
    for s in BOTH:
        block(m, m.head, (s*8, 20.2, -10), (10, 2, 3), HORN, name='horn')
        block(m, m.head, (s*14, 20.8, -10), (2, 5, 2), TUSK, rot=(0, 0, -45*s), name='point')
    block(m, m.head, (0, 18, -14.4), (2, 4, 1), CREAM, name='blaze')


@animal('Amethyst Ox', 'cow')
def _(m):
    crystal = M('#b684fb', 'crystal')
    ox(m, M('#534768', 'fur', accent=SLATE, density=.25), M('#756782'), JET)
    for s in BOTH:
        for x, h, z in ((5, 7, -10), (7, 5, -11), (4, 4, -13)):
            block(m, m.head, (s*x, 19.6, z), (2, h, 2), crystal, rot=(0, 0, -s*22.5), name='quartz')
        for z in (-4, 2):
            block(m, 'body', (s*5, 17, z), (4, 5, 5), SLATE, rot=(0, 0, -s*22.5), name='plate')
    block(m, m.head, (0, 19, -14.5), (2, 2, 1), crystal, rot=(0, 0, 45), name='star')


def sheep(m, skin, fleece=WHITE, skirt=7, wide=14, top=21, long=21, aft=0, cuff=6):
    quad(m, skin, (9, 8, 16), 11, 3, -5.8, 5.8, (16, -8), 3)
    face(m, (0, 12, -11), (8, 7, 7), skin, 3)
    muzzle(m, 11.8, -14.6, M('#ad7469') if skin != JET else DARK, 4, 2)
    ears(m, skin, 4.5, 15.7, -11.3, -22.5)
    # The clipped animal keeps its face and skin. Only the white locks take dye.
    m.bone('wool', (0, 13, 0), 'body')
    m.bone('wool_cap', (0, 18, -11), m.head)
    block(m, 'wool_cap', (0, 16.3, -10), (9, 4, 10), fleece, name='cap')
    block(m, 'wool', (0, skirt, aft), (wide, top-skirt, long), fleece, name='fleece')
    block(m, 'wool', (0, 10, aft+long/2+.5), (4, 5, 3), fleece, name='bob')
    for side, s in (('r', 1), ('l', -1)):
        for end, z in (('f', -5.8), ('b', 5.8)):
            bone = m.bone('wool_'+side+end, (s*3, 10, z), 'leg_'+side+end)
            block(m, bone, (s*3, 11-cuff, z), (5, cuff, 5), fleece, name='cuff')


@animal('Birch Fleece', 'sheep')
def _(m):
    sheep(m, M('#685747'), BIRCH)
    for s in BOTH:
        block(m, 'wool_cap', (s*2, 19.8, -10), (3, 3, 4), WHITE, rot=(0, 0, -s*22.5), name='curl')
        block(m, m.head, (s*4, 17.5, -12), (4, 2, 2), M('#e8ac3b', 'leaf'), rot=(0, 0, s*45), name='catkin')


@animal('Crag Ram', 'sheep')
def _(m):
    sheep(m, M('#65524b'), WHITE, 10, 11, 19, 16, 1, 3)
    block(m, 'wool', (0, 9, -5), (13, 13, 9), WHITE, name='shoulders')
    block(m, 'wool', (0, 21, -4), (7, 2, 10), WHITE, name='crest')
    block(m, 'body', (0, 5, -9), (5, 9, 4), GREYBONE, rot=(22.5, 0, 0), name='bib')
    for s in BOTH:
        for x, y, z, w, h, d in ((4.6, 18.4, -9.5, 4, 4, 5), (6.8, 17, -6.5, 3, 5, 5), (7.6, 11.5, -6.2, 3, 6, 4),
                                 (7.8, 9.4, -9.6, 3, 4, 5), (7.9, 11.4, -13.4, 2, 5, 3)):
            block(m, m.head, (s*x, y, z), (w, h, d), DARKHORN if y in (18.4, 11.5, 11.4) else HORN, name='curl')
        block(m, m.head, (s*8, 15.6, -14), (1, 2, 1), BONE, name='point')
    block(m, m.head, (0, 18.9, -12.4), (5, 2, 5), GREYBONE, inflate=.1, name='brow')


@animal('Saltlock Sheep', 'sheep')
def _(m):
    # Low and wide, with ropes of wool dragging in the surf.
    sheep(m, M('#35435b'), WHITE, 7, 15, 18, 22)
    block(m, 'wool', (0, 17.5, 1), (10, 2, 18), WHITE, name='parting')
    for s in BOTH:
        for i, (z, y) in enumerate(((-8, 2), (-4, 4), (0, 1), (4, 3), (8, 2))):
            block(m, 'wool', (s*(7+i%2*.6), y, z), (3, 15-y, 4), WHITE, rot=(0, 0, s*5), name='lock')
            block(m, 'wool', (s*(7.8+i%2*.6), y-1, z), (2, 3, 3), WHITE, name='rope')
        m.loose('wrack'+str(s+1), (s*9, 15, -2), 'wool', (5, 0, 1))
        block(m, 'wrack'+str(s+1), (s*9.4, 3, -2), (1, 12, 2), M('#438d80', 'leaf'), name='kelp')
        block(m, 'wool_cap', (s*3, 17, -14.8), (2, 2, 1), TEAL, name='kelp')


@animal('Fat Tail Sheep', 'sheep')
def _(m):
    # A pear: narrow in front, and the tail is half the animal.
    sheep(m, M('#b46b40'), CREAM, 10, 11, 19, 15, -1, 3)
    block(m, 'wool', (0, 8, 4), (15, 14, 11), CREAM, name='rump')
    m.loose('fat', (0, 17, 9), 'body', (5, 0, 6), beats=2)
    block(m, 'fat', (0, 6, 11.5), (13, 11, 6), M('#cd8751'), name='fat_tail')
    block(m, 'fat', (0, 3.5, 12), (6, 4, 4), M('#b8703f'), name='fat_tip')
    for s in BOTH:
        block(m, m.head, (s*5, 8.5, -11.5), (2, 9, 3), RUST, rot=(0, 0, 22.5*s), name='lobe')
        block(m, 'wool', (s*6, 16, -7), (4, 6, 6), CREAM, name='shawl')


@animal('Lantern Veil Sheep', 'sheep')
def _(m):
    # A tall hunched dome that hides the legs.
    sheep(m, JET, WHITE, 3, 14, 20, 18, 1)
    block(m, 'wool', (0, 18, -1), (12, 5, 15), WHITE, name='dome')
    block(m, 'wool', (0, 22, -2), (8, 3, 10), WHITE, name='crown')
    for i in range(5):
        for s in BOTH:
            block(m, 'wool', (s*7, 2-i%2, -6+4*i), (1, 9, 3), WHITE, name='fringe')
    for s in BOTH:
        block(m, 'wool_cap', (s*4.4, 8, -11), (2, 11, 6), WHITE, rot=(0, 0, 0), name='veil')
        block(m, 'wool_cap', (s*3, 19, -11), (3, 4, 7), WHITE, rot=(0, 0, s*22.5), name='hood')
        block(m, m.head, (s*5.4, 13.5, -14), (1, 3, 1), GOLDEN, name='pollen')


def goat(m, coat, blaze, beard, length=5):
    quad(m, coat, (10, 10, 15), 9, 3, -5, 5, (15, -7), 3)
    block(m, 'body', (0, 10, -7), (7, 9, 5), coat, inflate=.15, name='chest')
    face(m, (0, 11, -10), (7, 8, 7), blaze, 3, 'wk...kw')
    ears(m, coat, 4.5, 15, -10.3, 22.5)
    muzzle(m, 11, -14, DARK, 5, 2)
    m.loose('tuft', (0, 12, -12), m.head, (6, 0, 2))
    block(m, 'tuft', (0, 12-length, -12), (3, length, 3), beard, name='beard')
    m.loose('tail', (0, 15, 7), 'body', (9, 8, 2), rot=(-45, 0, 0))
    block(m, 'tail', (0, 14, 7), (3, 3, 5), blaze)
    for s, side in ((1, 'right'), (-1, 'left')):
        yield s, m.bone('horn_'+side, (s*2, 18, -10), m.head)


@animal('Storm Ibex', 'goat')
def _(m):
    for s, horn in goat(m, M('#807364', 'fur'), M('#513d38'), CREAM):
        block(m, horn, (s*2, 18, -9), (2, 6, 3), DARKHORN, rot=(22.5, 0, 0), name='horn')
        block(m, horn, (s*2, 22, -4), (2, 2, 9), DARKHORN, rot=(-22.5, 0, 0), name='sweep')
        block(m, horn, (s*2, 21, 1), (1, 4, 1), HORN, rot=(-45, 0, 0), name='tip')


@animal('Rime Goat', 'goat')
def _(m):
    for s, horn in goat(m, SNOW, M('#8293ac'), SNOW, 6):
        block(m, horn, (s*2, 18, -10), (2, 7, 2), ICE, rot=(0, 0, -s*22.5), name='icicle')
        block(m, 'body', (s*4, 6, -4), (4, 13, 9), WHITE, name='ruff')
        block(m, 'body', (s*4, 3, -5), (3, 5, 4), SNOW, name='spat')


@animal('Skerry Buck', 'goat')
def _(m):
    for s, horn in goat(m, M('#42556a', 'fur', accent=M('#8fa3ab')), M('#2f3f52', 'fur'), CREAM, 8):
        block(m, horn, (s*3, 18, -9), (2, 4, 2), HORN, rot=(0, 0, -s*45), name='horn')
        block(m, horn, (s*5, 20, -8), (2, 5, 2), BONE, rot=(45, 0, 0), name='hook')
        block(m, m.head, (s*3, 11, -12), (2, 3, 3), CREAM, name='muttonchop')


@animal('Beryl Ibex', 'goat')
def _(m):
    gem = M('#6fd9cd', 'crystal')
    for s, horn in goat(m, M('#423957', 'fur'), M('#8776a4'), JET, 3):
        for x, y, z in ((2, 18, -9), (4, 21, -8), (3, 24, -7)):
            block(m, horn, (s*x, y, z), (2, 4, 2), gem, rot=(0, 0, (45 if x==4 else -45)*s), name='facet')
        for i in range(3):
            block(m, 'body', (s*4, 14-i, -4+4*i), (4, 4, 4), SLATE, rot=(22.5, 0, 0), name='scute')


@animal('Oakmane Wolf', 'wolf')
def _(m):
    hide = M('#886249', 'fur')
    quad(m, hide, (7, 7, 14), 8, 2, -4, 5, (12, -6), 2, PEAT)
    block(m, 'body', (0, 6, -4), (10, 10, 8), PEAT, name='ruff')
    face(m, (0, 9, -9), (7, 7, 6), hide, 3, 'wk...kw')
    muzzle(m, 9, -13, CREAM, 4, 4)
    block(m, m.head, (0, 11, -14.8), (3, 1, 1), JET, name='nose')
    ears(m, PEAT, 2.4, 15, -9, -22.5, 3, 4)
    for s in BOTH:
        block(m, 'body', (s*4.4, 10, -5), (3, 6, 5), RUSSET, rot=(0, 0, -s*22.5), name='mane')
    m.loose('tail', (0, 12, 6), 'body', (5, 17, 2), beats=3, rot=(35, 0, 0))
    block(m, 'tail', (0, 10, 10), (3, 4, 9), hide)
    block(m, 'tail', (0, 10, 14), (3, 4, 3), CREAM, inflate=.12, name='tip')
    m.bone('collar', (0, 12, -7), 'body')
    block(m, 'collar', (0, 7, -7.7), (11, 10, 2), WHITE, name='band')
    m.bone('armour', (0, 11, 0), 'body')
    for i in range(3):
        block(m, 'armour', (0, 7, -2+4*i), (11-i, 10-i, 5), M('#bc836c', 'scale'), name='plate')


def bunny(m, fur, chest, lining, height=6, tilt=12, spread=2, width=2, flop=False, foot=4):
    frame(m, 3, (0, 5, -2.5), 6, 9)
    block(m, 'body', (0, 2, .2), (5, 5, 7), fur, name='barrel')
    block(m, 'body', (0, 2, -2), (4, 4, 4), chest, name='bib')
    face(m, (0, 3.5, -3.6), (6, 5, 5), fur, 2, 'wk..kw')
    nose = block(m, m.head, (0, 3.6, -6.3), (3, 2, 1), chest, name='nose').box
    stamp(nose.front, '.p.\n.n.', EYE)
    m.loose('tail', (0, 4, 3), 'body', (9, 5, 6))
    block(m, 'tail', (0, 3.5, 4), (3, 3, 3), chest)
    for s, side in ((1, 'r'), (-1, 'l')):
        ear = m.loose('ear_'+side, (s*spread, 7.7, -3), m.head, (5, 0, 5*s), phase=s*.14, rot=(14, 0, -tilt*s))
        b = block(m, ear, (s*spread, 7.7-height if flop else 7.7, -3), (width, height, 1), fur, name='ear').box
        b.front[1:-1, :width-1, :3] = lining.ramp[3]
        fore = m.bone('leg_'+side+'f', (s*1.3, 3, -2), 'root')
        block(m, fore, (s*1.3, 0, -2), (1.6, 3.4, 2), chest, name='paw')
        hind = m.bone('leg_'+side+'b', (s*2, 4, 2), 'root')
        block(m, hind, (s*2, 1, 2), (2, 5, 4), fur, name='haunch')
        block(m, hind, (s*2, 0, 3-foot/2), (2, 1, foot), chest, inflate=.07, name='foot')


@animal('Bramble Lop', 'rabbit')
def _(m):
    bunny(m, M('#855939', 'fur'), CREAM, ROSE, 6, -15, 3.5, 3, True)
    block(m, m.head, (0, 8.2, -4), (5, 1, 3), LEAF, name='bramble')
    for x in (-1.5, .3, 1.6):
        block(m, m.head, (x, 9, -4+x/2), (1, 1, 1), SCARLET, name='berry')


@animal('Catkin Hare', 'rabbit')
def _(m):
    bunny(m, BIRCH, WHITE, GOLDEN, 7, 21)
    for s in BOTH:
        block(m, 'ear_'+('r' if s==1 else 'l'), (s*2, 13, -3), (2, 2, 1), JET, inflate=.08, name='tip')


@animal('Snowshoe Hare', 'rabbit')
def _(m):
    bunny(m, SNOW, WHITE, M('#9fb9cd'), 4, 8, 1.6, 2, foot=6)
    block(m, 'body', (0, 3, -1), (7, 4, 4), WHITE, inflate=.12, name='ruff')
    for s in BOTH:
        block(m, m.head, (s*2.8, 3, -4), (2, 2, 3), WHITE, name='cheek')


@animal('Fan Ear Jackrabbit', 'rabbit')
def _(m):
    bunny(m, M('#d99b58'), CREAM, RUSSET, 9, 38, 2, 4)


@animal('Mesa Cottontail', 'rabbit')
def _(m):
    bunny(m, M('#c2522a', 'strata'), CREAM, PEAT, 5, 4)
    block(m, 'tail', (0, 3, 5), (4, 4, 4), WHITE, rot=(22.5, 0, 0), name='cotton')
    block(m, m.head, (0, 6, -6), (2, 2, 1), CREAM, name='blaze')


@animal('Driftwood Lop', 'rabbit')
def _(m):
    bunny(m, M('#817061', 'fur'), M('#dccead'), TEAL, 5, -47, 3, 2, True)
    for x in (-1, 0, 1):
        block(m, m.head, (x, 8, -5), (1, 3-abs(x), 1), M('#ff8866'), rot=(0, 0, -x*22.5), name='shell')


@animal('Puffball Bunny', 'rabbit')
def _(m):
    bunny(m, MUSHSTEM, WHITE, PINK, 4, 55, 2)
    block(m, m.head, (0, 8, -3), (7, 2, 6), GILL, name='gills')
    block(m, m.head, (0, 9, -3), (6, 3, 5), M('#bf3c44', accent=CREAM, density=.27, size=1), name='cap')


@animal('Moorhen', 'chicken')
def _(m):
    bird(m, M('#323242'), PEAT, JET, SCARLET, M('#b7a842'), 4, 4)
    block(m, m.head, (0, 8, -6), (2, 4, 1), SCARLET, name='shield')
    block(m, m.head, (0, 7.6, -8), (3, 1.5, 1), GOLDEN, inflate=.08, name='tip')
    block(m, 'tail', (0, 7, 6), (3, 2, 2), WHITE, inflate=.1, name='flag')


@animal('Pine Ptarmigan', 'chicken')
def _(m):
    bird(m, SNOW, M('#bcccd2', 'fur'), WHITE, JET, PEAT, 3, 4, -22.5)
    for s, side in ((1, 'r'), (-1, 'l')):
        block(m, 'leg_'+side, (s*1.6, .5, 0), (3, 3, 3), WHITE, name='spat')
        block(m, m.head, (s*1.5, 9.1, -6), (2, 1, 1), SCARLET, name='brow')
    block(m, 'body', (0, 2, -.6), (7, 6, 8), WHITE, name='down')


@animal('Rust Roadrunner', 'chicken')
def _(m):
    bird(m, CREAM, RUSSET, RUSSET, HORN, PEAT, 6, 10, -12, 4)
    block(m, m.head, (0, 13, -2), (3, 2, 6), JET, rot=(-22.5, 0, 0), name='crest')
    for s in BOTH:
        block(m, m.head, (s*2.5, 10, -3.5), (1, 1, 3), M('#358685'), name='mask')
        block(m, 'tail', (s*1.2, 10, 9), (1, 1.5, 9), JET, name='streamer')


@animal('Canopy Junglefowl', 'chicken')
def _(m):
    plumage = M('#145d55', 'scale')
    bird(m, RUSSET, plumage, GOLDEN, HORN, GOLDEN, 4, 6, -55)
    for z, h in ((-5, 2), (-3.7, 3), (-2.4, 2)):
        block(m, m.head, (0, 11.7, z), (1, h, 1.5), SCARLET, name='comb')
    m.loose('wattle', (0, 8, -6), m.head, (9, 0, 3))
    block(m, 'wattle', (0, 5, -6), (2, 3, 2), SCARLET)
    for s in BOTH:
        block(m, 'tail', (s*1.6, 5.5, 8), (2, 2, 8), M('#1c3a52', 'fur'), rot=(45, 0, 0), name='sickle')


@animal('Tidepool Hen', 'chicken')
def _(m):
    bird(m, M('#e6cbac'), TEAL, WHITE, M('#f49742'), RUST, 5, 5, -30)
    for s, side in ((1, 'r'), (-1, 'l')):
        block(m, m.head, (s*1.5, 12.6, -4), (2, 3, 2), M('#ed7959'), rot=(0, 0, -s*22.5), name='coral')
        block(m, 'leg_'+side, (s*1.6, 0, -1), (3, 1, 4), RUST, inflate=.07, name='web')
    block(m, 'body', (0, 7, -4), (6, 2, 1), TEAL, name='bib')


@animal('Raven Hen', 'chicken')
def _(m):
    bird(m, M('#38344a', 'fur'), NIGHT, JET, M('#878195'), JET, 4, 7, -22.5, 3)
    for s, side in ((1, 'r'), (-1, 'l')):
        block(m, 'wing_'+side, (s*3.4, 4, 3), (2, 3, 8), JET, rot=(-22.5, 0, 0), inflate=.13, name='pinion')
        block(m, m.head, (s*2, 10, -2), (1, 4, 1), NIGHT, rot=(45, 0, 0), name='tuft')
    block(m, m.head, (0, 6, -5), (2, 2, 2), GOLDEN, name='throat')


@animal('Inkcap Hen', 'chicken')
def _(m):
    bird(m, MUSHSTEM, M('#9e4867'), WHITE, GOLDEN, ROSE, 4, 3)
    block(m, m.head, (0, 10.5, -4), (7, 2, 6), JET, name='gills')
    block(m, m.head, (0, 12, -4), (5, 3, 5), M('#692b50', 'fur', accent=WHITE, density=.16), name='inkcap')
