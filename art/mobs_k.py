"""Mounts. The driver sits over the middle of the hidden body, so every animal is built around that spot.

Tack hangs on bones of its own, which idle keeps shrunk away. The clips `saddle` and `chest` bring it out."""
from kit import *
from poses import act, held, loop
from render import euler
import steeds  # registers the clips

NONE = (0, 0, 0)
BOTH = ((1, 'r'), (-1, 'l'))
IVORY = M(gradient('#a58a62', '#cbb48a', '#e6d5ae', '#f5ead0', '#fffaec'), 'bone')
PUPIL = '#17131a'


def chain(m, bone, start, links, mat, taper=True, name='horn', **kw):
    """Boxes end to end, each turned by (pitch, yaw) from straight ahead. links: (length, thickness, pitch, yaw)."""
    at = np.array(start, float)
    for length, thick, pitch, yaw in links:
        x, y, z = at
        rot = (pitch, yaw, 0)
        b = box(m.rng, mat, thick, thick, length, edge=0)
        m.cube(bone, (x - thick / 2, y - thick / 2, z - length), (thick, thick, length), b, rot=rot, origin=tuple(at), name=name, **kw)
        at = at + euler(rot) @ np.array([0, 0, -(length - thick * .35)])
    return tuple(at)


def frame(m, kind, shadow, *bones):
    m.kind, m.face, m.shadow = kind, None, shadow
    m.bone('root', NONE)
    for name, pivot, parent, *rot in bones:
        m.bone(name, pivot, parent, *rot)


def seats(m, *spots, bone='body'):
    for i, at in enumerate(spots):
        m.bone(f'seat_{i}', at, bone)


def limb(m, side, x, z, hip, knee, upper, lower, hide, foot=None, nails=None, low=None, parent='root', foot_h=3, flare=.8, bend=0):
    """Two segments. `upper` and `lower` are (width, depth)."""
    leg, shin = m.bone('leg_' + side, (x, hip, z), parent), 'shin_' + side
    m.bone(shin, (x, knee, z + bend), leg)
    block(m, leg, (x, knee - 1, z + bend / 2), (upper[0], hip - knee + 2, upper[1]), hide, name='leg')
    b = box(m.rng, low or hide, lower[0], knee + .6, lower[1])
    if foot is not None:
        cover(m.rng, b, foot, foot_h, .4, 0, up=True, shadow=False)
    block(m, shin, (x, 0, z + bend), (lower[0], knee + .6, lower[1]), hide, art=b, name='shin')
    if nails is not None:
        w = lower[0] + flare
        pad = box(m.rng, hide, w, 3, lower[1] + flare)
        for i in range(1, pad.w - 1, 3):
            pad.front[1:, i:i + 2, :3] = nails.ramp[-2]
            pad.front[1, i:i + 2, :3] = nails.ramp[-1]
        block(m, shin, (x, 0, z + bend), (w, 3, lower[1] + flare), hide, art=pad, name='foot')


def eye(m, bone, x, y, z, white=True, size=2, iris='#3a2418', glow=0):
    """One on each flank of a head that looks sideways."""
    art = sprite({2: 'wi\nii', 3: 'iwi\nipp\niii'}[size], dict(w='#fff6e2' if white else iris, i=iris, p=PUPIL))
    for k, _ in BOTH:
        m.plane(bone, ((x + .04) * k, y, z), (size, size), art[:, ::-1] if k > 0 else art, axis='x', name='eye', glow=glow)


def wrinkles(b, mat, every=3, dark=-2):
    for y in range(every - 1, b.h, every):
        b.side[y] = step(b.side[y], mat.ramp, dark, np.arange(b.side.shape[1]) % 7 != y % 5)
    return b


# ---------------------------------------------------------------- cloth, wood and straps
def woven(rng, w, h, d, field, border, motif, fringe_=2, rows=None):
    """A saddle cloth laid over the back: patterned sides with a border and loose threads, open front and back."""
    b = Box(w, h, d)
    long = b.d
    side = field.paint(rng, b.h, long)
    body = b.h - fringe_
    side[body - 1], side[body - 3] = border.ramp[-2].tolist() + [255], border.ramp[-3].tolist() + [255]
    side[:body, (0, -1)] = border.ramp[-2].tolist() + [255]
    mid = body // 2 - 1
    for x in range(long):
        wave = abs(x % 6 - 3)
        if body < 9:
            side[2:body - 3, x, :3] = motif.ramp[-2] if x % 4 in (1, 2) else field.ramp[1]
            continue
        for dy, c in ((0, motif.ramp[-2]), (1, motif.ramp[1])):
            if 0 < x < long - 1 and 0 <= mid - 1 + wave + dy < body - 3:
                side[mid - 1 + wave + dy, x, :3] = c
    side[body:] = 0
    for x in range(0, long, 2):
        side[body:, x] = border.ramp[2 + x % 3].tolist() + [255]
    b.right[:], b.left[:] = side, side[:, ::-1]
    top = field.paint(rng, long, b.w, True, .05)
    top[(0, -1), :, :3] = border.ramp[-2]
    b.top[:] = top
    return b


def pole(m, bone, at, size, mat, **kw):
    return block(m, bone, at, size, mat, edge=0, **kw)


def lattice(rng, w, h, mat):
    art = np.zeros((h, w, 4), np.uint8)
    paint = mat.paint(rng, h, w)
    y, x = np.mgrid[:h, :w]
    keep = ((x + y) % 4 == 0) | ((x - y) % 4 == 0) | (y == 0) | (y == h - 1)
    art[keep] = paint[keep]
    return art


def tassel(m, parent, at, name, cord, knot, length=5):
    n = m.loose(name, at, parent, (9, 0, 9), beats=1, phase=(at[2] * .07) % 1, walk=1.5)
    x, y, z = at
    block(m, n, (x, y - 1.4, z), (1.4, 1.4, 1.4), knot, name='bead', edge=0)
    card(m, n, (x, y - 1, z), hanging(m.rng, cord, 3, length, .6, .4), 45, hang=True, cross=True, name='tassel')


def saddle(m, bone, y, z, hide, trim, size=(9, 12), horn=True, cantle=4):
    """Seat, pommel and cantle. `y` is where the rider's hips go."""
    w, d = size
    block(m, bone, (0, y - 2.6, z), (w, 2.2, d), hide, name='seat')
    block(m, bone, (0, y - 1.2, z - d / 2 + 1), (w - 2, 3, 2), hide, name='pommel')
    block(m, bone, (0, y - 1.2, z + d / 2 - .8), (w, cantle, 2), hide, rot=(-12, 0, 0), name='cantle')
    block(m, bone, (0, y + cantle - 1.9, z + d / 2 - .3), (w + .6, 1, 2.4), trim, rot=(-12, 0, 0), name='rim', edge=0)
    if horn:
        block(m, bone, (0, y + 1.6, z - d / 2 + .8), (2, 2, 2), trim, name='horn', edge=0)


def stirrups(m, bone, x, y, z, strap, iron, drop=8):
    for k, s in BOTH:
        n = m.loose(f'stirrup_{s}', (x * k, y, z), bone, (5, 0, 3), phase=.2 * k, walk=1.5)
        block(m, n, (x * k, y - drop, z), (.8, drop, 2), strap, name='strap', edge=0)
        m.plane(n, ((x + .1) * k, y - drop - 3, z - 2), (4, 4), sprite('.ii.\ni..i\ni..i\niiii', dict(i=iron.ramp[-2])), axis='x', name='stirrup')


def coffer(m, bone, at, size, wood, metal, side=0):
    """A lidded chest. `side` is the flank it hangs on, which is where its lock goes."""
    w, h, d = size
    x, y, z = at
    b = box(m.rng, wood, w, h, d)
    lid = round(h * .62)
    for view in (b.side,):
        view[b.h - lid] = step(view[b.h - lid], wood.ramp, -3)
        view[(0, -1), :] = step(view[(0, -1), :], wood.ramp, -2)
    for view in (b.right, b.left, b.front, b.back):
        view[:, (0, -1)] = step(view[:, (0, -1)], wood.ramp, -2)
    block(m, bone, at, size, wood, art=b, name='chest')
    for dz in (-d * .3, d * .3):
        block(m, bone, (x, y, z + dz), (w + .5, h + .25, 1.4), metal, name='band', edge=0)
    if side:
        block(m, bone, (x + side * (w / 2 + .3), y + lid - 1.6, z), (.8, 3, 2.4), GOLD, name='lock', edge=0)
    else:
        block(m, bone, (x, y + lid - 1.6, z - d / 2 - .3), (2.4, 3, .8), GOLD, name='lock', edge=0)


# ---------------------------------------------------------------- the giants
def trunk(m, links, mat, parent='hi_head', wrinkle=3):
    """Each link hangs from the last, so a swing travels down it."""
    last = parent
    for i, (pivot, size, ahead) in enumerate(links):
        n = m.bone(f'trunk{i}', pivot, last)
        w, h, d = size
        b = wrinkles(box(m.rng, mat, w, h, d), mat, wrinkle)
        x, y, z = pivot
        m.cube(n, (x - w / 2, y - h + 1.2, z - d / 2 + ahead), size, b, name='trunk')
        last = n
    return last


def elephant(m, hide, pale, moss, bloom, cloth, trim, motif):
    rng = m.rng
    frame(m, 'giant', (44, 56), ('body', (0, 32, 8), 'root'), ('hi_head', (0, 43, -14), 'body'), ('jaw', (0, 35, -19), 'hi_head'))
    m.steed = dict(walk=1.8, run=1.1, swing=25, reach=33, knee=34, hip=25)
    seats(m, (0, 50, 0), (0, 54, 13), (0, 54, 25))
    block(m, 'body', (0, 19, 8.5), (26, 27, 31), hide, name='barrel')
    block(m, 'body', (0, 20, -9), (25, 27, 12), hide, name='chest')
    block(m, 'body', (0, 22, 27), (23, 21, 11), hide, name='rump')
    block(m, 'body', (0, 45, 7), (18, 3.4, 30), hide, name='spine')
    block(m, 'body', (0, 17.6, 8), (19, 2.2, 26), pale, name='belly', edge=0)
    for side, x, z in (('rf', 7.6, -9), ('lf', -7.6, -9), ('rb', 7.4, 24.5), ('lb', -7.4, 24.5)):
        limb(m, side, x, z, 25, 12, (10.6, 11.6), (9.6, 10), hide, nails=pale)
    # Skull: two domes, hollow temples, a heavy brow.
    h = box(rng, hide, 18, 20, 16)
    speckle(rng, h.front[:9], pale.ramp[2:4], .1, 2)
    m.cube('hi_head', (-9, 34, -31), (18, 20, 16), h, name='head')
    for k, s in BOTH:
        block(m, 'hi_head', (4.4 * k, 52.4, -23.6), (8, 4.4, 10), hide, name='dome')
        block(m, 'hi_head', (8.6 * k, 36.4, -25), (2.4, 6, 8), hide, name='cheek')
        block(m, 'hi_head', (8.9 * k, 46.6, -29), (1.6, 1.6, 4.4), hide, name='brow', edge=0)
        # Ears: a broad leaf with a folded rim, freckled with pink where the skin is thin.
        n = m.bone('ear_' + s, (8.6 * k, 50, -17.4), 'hi_head', (0, -20 * k, -6 * k))
        for w, y, hh, out, depth in ((15, 37, 16, 0, 1.6), (12, 52.8, 2.6, 1, 1.4), (10, 32, 5.4, 1.4, 1.4), (5, 28.8, 3.4, 3, 1.2)):
            e = box(rng, hide, w, hh, depth, edge=0)
            for v, inner in ((e.front, True), (e.back, False)):
                field = noise(rng, v.shape[0], v.shape[1], 3, 3)
                outer = np.linspace(0, 1, v.shape[1])[None] if (v is e.front) == (k > 0) else np.linspace(1, 0, v.shape[1])[None]
                mark = field + outer * .55 > (1.02 if inner else 1.36)
                v[mark, :3] = pale.ramp[3 if inner else 1]
            m.cube(n, (8.6 * k + out if k > 0 else -8.6 - out - w, y, -18.2), (w, hh, depth), e, name='ear')
        m.bone('tip_' + s, (22 * k, 44, -17.4), n, (0, -30 * k, 0))
        m.cube('tip_' + s, (22 * k if k > 0 else -26.5, 36, -18.1), (4.5, 15, 1.3), box(rng, hide, 4.5, 15, 1.3, edge=0), name='ear')
        chain(m, 'hi_head', (5.8 * k, 36.6, -29), ((8, 3.6, -56, -9 * k), (7, 3.2, -30, -5 * k), (6, 2.6, -2, 4 * k), (4.4, 1.8, 22, 10 * k)), IVORY, name='tusk')
        block(m, 'hi_head', (5.8 * k, 35, -29.8), (4.8, 4.8, 3.4), hide, name='socket', edge=0)
    eye(m, 'hi_head', 9, 43.4, -30.2, True, 3)
    j = box(rng, pale, 9, 4, 10)
    m.cube('jaw', (-4.5, 31.4, -29), (9, 4, 10), j, name='jaw')
    block(m, 'jaw', (0, 30, -27.4), (5, 2, 5), pale, name='chin', edge=0)
    trunk(m, (((0, 45, -31), (11, 12, 7), -1), ((0, 35, -32.6), (9, 10, 7), 0), ((0, 27, -32.8), (7.6, 9, 6.4), 0),
              ((0, 19.6, -33), (6.4, 8, 5.6), 0), ((0, 13, -33), (5.4, 6, 5), -.2)), hide)
    block(m, 'trunk4', (0, 7.4, -33.8), (6, 1.8, 5.6), pale, name='tip', edge=0)
    block(m, 'trunk4', (0, 6.4, -35.8), (2.2, 1.6, 1.6), pale, name='finger', edge=0)
    m.loose('tail', (0, 41, 32), 'body', (5, 0, 8), rot=(-12, 0, 0))
    block(m, 'tail', (0, 27, 33), (2, 15, 2), hide, name='tail', edge=0)
    m.loose('tuft', (0, 28, 33), 'tail', (7, 0, 10), phase=-.15)
    card(m, 'tuft', (0, 29, 33), hanging(rng, M('#2c2420', 'fur'), 5, 7, 1), 45, hang=True, cross=True)
    if moss is not None:
        # An old animal that stands still long enough to be gardened on.
        shell(m, 'body', (-13, 19, -7), (26, 27, 31), moss, 7, 3.2, .3, .3, name='moss')
        shell(m, 'body', (-11.5, 22, 21.5), (23, 21, 11), moss, 6, 2.6, .3, .36, name='moss')
        shell(m, 'body', (-9, 45, -8), (18, 3.4, 30), moss, 3, 1, 0, .34, name='moss')
        for k, _ in BOTH:
            shell(m, 'hi_head', (4.4 * k - 4, 52.4, -28.6), (8, 4.4, 10), moss, 2.6, 1.4, .3, .34, name='moss')
        for x, y, z, kind in ((-6, 43, 30, 'orchid'), (6, 43, 28.6, 'bell'), (3, 56.8, -24, 'orchid'), (-9.6, 46, -6, 'bell')):
            flower(m, 'hi_head' if z < -20 else 'body', (x, y, z), kind, bloom)
        for x, y, z, yaw in ((7, 43, 31, 20), (-2, 43, 31.6, 70), (-5, 56.8, -22, 10), (10, 46, -7, 50)):
            tuft(m, 'hi_head' if z < -20 else 'body', (x, y, z), LEAF, 7, 5, yaw)
        vines(m, 'body', moss, [(13.5, 40, 3, 90), (13.5, 41, 19, 90), (-13.5, 40, 10, 90), (-13.5, 41, -2, 90), (11.8, 39, 28, 90)], 9, 5)
    howdah(m, cloth, trim, motif)
    return m


def howdah(m, cloth, trim, motif):
    rng = m.rng
    t = m.bone('tack_saddle', (0, 47, 8), 'body')
    m.cube(t, (-13.5, 31, -5), (27, 17, 35), woven(rng, 27, 17, 35, cloth, trim, motif, 3), inflate=.4, name='cloth')
    # Driver's pad on the withers.
    block(m, t, (0, 47.6, 0), (13, 2.2, 9), motif, name='pad')
    block(m, t, (0, 49.2, 4.2), (13, 1.4, 1.6), trim, name='roll', edge=0)
    wood, dark = M('#a3683a', 'plank'), M('#6b4126', 'plank')
    block(m, t, (0, 49, 19.4), (19, 2, 28), wood, name='floor')
    for x in (-8.6, 8.6):
        pole(m, t, (x, 48.2, 19.4), (2, 2, 31), dark, name='beam')
        for z in (6.6, 32.4):
            pole(m, t, (x, 50, z), (2, 10, 2), dark, name='post')
            block(m, t, (x, 60, z), (2.8, 1.6, 2.8), GOLD, name='cap', edge=0)
        pole(m, t, (x, 56.6, 19.4), (1.4, 1.6, 25), wood, name='rail')
        m.plane(t, (x, 51, 7.5), (24, 6), lattice(rng, 24, 6, M('#d9a860', 'plank')), axis='x', name='weave')
    pole(m, t, (0, 58.4, 32.4), (16, 1.8, 1.6), wood, name='rail')
    m.plane(t, (-8, 51, 32.4), (16, 8), lattice(rng, 16, 8, M('#d9a860', 'plank')), name='weave')
    crest = np.zeros((6, 12, 4), np.uint8)
    stamp(crest, ".....gg.....\n...gghhgg...\n..ghrrrrhg..\n.ghrrhhrrhg.\nghhrrhhrrhhg\ngggggggggggg", dict(g=GOLD.ramp[2], h=GOLD.ramp[-1], r=cloth.ramp[2]))
    m.plane(t, (-6, 60, 32.4), (12, 6), crest, name='crest')
    for z in (13, 25.6):
        block(m, t, (0, 51, z), (12, 2.8, 9), cloth, name='cushion')
    for i, (x, z) in enumerate(((10.2, 6.6), (-10.2, 6.6), (10.2, 32.4), (-10.2, 32.4))):
        tassel(m, t, (x, 58, z), f'tassel{i}', cloth, GOLD, 6)
    for x in (-13.95, 13.95):
        for z in (-3, 12, 27):
            block(m, t, (x, 33.6, z), (.8, 2.4, 2.4), GOLD, name='stud', edge=0)
    # Cloth on the brow.
    brow = m.bone('tack_saddle_brow', (0, 54, -28), 'hi_head')
    art = cloth.paint(rng, 14, 12)
    y, x = np.mgrid[:14, :12]
    edge = np.abs(x - 5.5) + np.maximum(0, y - 6) * .9
    art[edge > 6.4] = 0
    art[(edge > 5) & (edge <= 6.4), :3] = trim.ramp[-2]
    gem = np.abs(x - 5.5) + np.abs(y - 5.5)
    art[gem < 3.2, :3] = trim.ramp[-1]
    art[gem < 1.6, :3] = motif.ramp[-1]
    m.plane(brow, (-6, 41.4, -31.5), (12, 14), art, name='brow')
    block(m, brow, (0, 54, -24), (19, 1.2, 12), trim, name='band', edge=0)
    c = m.bone('tack_chest', (0, 42, 17), 'body')
    for k, _ in BOTH:
        coffer(m, c, (17 * k, 28, 17), (7, 11, 14), WICKER, DARKLEATHER, k)
        for z in (12.8, 21.2):
            block(m, c, (14.2 * k, 38, z), (1, 11, 1.4), DARKLEATHER, name='strap', edge=0)


# The old one that carries a garden, and a pale temple animal.
SCARLETS, INDIGO, SAFFRON = M('#b7352f', 'cloth'), M('#3b4a8f', 'cloth'), M('#e9a52f', 'cloth')
TEALS = M('#1f8a86', 'cloth')


@mob('Verdant Elephant', spawn=None)
def _(m):
    elephant(m, M(gradient('#4d4850', '#625c60', '#78706f', '#8f8580', '#a69a90', '#bdb0a2'), 'skin', .5), M(gradient('#7d5e5e', '#a07c76', '#bf9a8c', '#d8b8a5', '#e9cfba'), 'skin'),
             M('#5f8f3c', 'moss'), '#f08bb4', SCARLETS, SAFFRON, TEALS)


@mob('verdant_elephant__ivory', spawn=None)
def _(m):
    elephant(m, M(gradient('#8d7c77', '#aa9890', '#c4b3a7', '#dacbbd', '#ebdfd0', '#f8f0e2'), 'skin', .5), M(gradient('#a56f6c', '#c58f86', '#dcae9f', '#edcbba', '#f8e0d0'), 'skin'),
             None, None, TEALS, SAFFRON, SCARLETS)


def locks(m, name, parent, at, width, length, mat, axis='x', amp=(0, 0, 5), phase=0., tip=None, depth=2):
    """A hanging curtain of hair, two cards deep. `at` is the middle of its top edge."""
    n = m.loose(name, at, parent, amp, beats=1, phase=phase, walk=1.5)
    x, y, z = at
    for i in range(depth):
        art = hanging(m.rng, mat, width, length - i * 3, 2.6, .35)
        if tip is not None:
            for c in range(art.shape[1]):
                rows = np.flatnonzero(art[:, c, 3])
                if len(rows):
                    art[rows[-2 - c % 2:], c, :3] = tip.ramp[2 + (c * 7) % 3]
        off = (.7 + i * .8) * (1 if (x if axis == 'x' else z) > 0 else -1)
        if axis == 'x':
            m.plane(n, (x + off, y - length + i * 3, z - width / 2), (width, length - i * 3), art, axis='x', name='locks')
        else:
            m.plane(n, (x - width / 2, y - length + i * 3, z + off), (width, length - i * 3), art, name='locks')


def mammoth(m, coat, under, tip, skin, felt, trim, motif, snow=True):
    rng = m.rng
    frame(m, 'giant', (46, 60), ('body', (0, 32, 6), 'root'), ('hi_head', (0, 46, -15), 'body'), ('jaw', (0, 36, -20), 'hi_head'))
    m.steed = dict(walk=1.8, run=1.15, swing=24, reach=32, knee=32, hip=24)
    seats(m, (0, 54, 0), (0, 52.4, 13), (0, 47.6, 25))
    block(m, 'body', (0, 21, -6), (26, 31, 18), coat, name='shoulder')
    block(m, 'body', (0, 20, 9), (27, 29, 17), coat, name='barrel')
    block(m, 'body', (0, 20, 22.6), (25, 23, 14), coat, name='rump')
    block(m, 'body', (0, 51, -6.4), (19, 3, 14), coat, name='hump')
    for side, x, z in (('rf', 8, -9), ('lf', -8, -9), ('rb', 7.6, 21), ('lb', -7.6, 21)):
        limb(m, side, x, z, 24, 12, (11.6, 12), (10.4, 10.6), coat, nails=skin, low=under)
        shell(m, 'shin_' + side, (x - 5.2, 3, z - 5.3), (10.4, 9.6, 10.6), coat, 6, 2.2, .3, .5, name='feather')
    # Skirts on both flanks in three overlapping panels.
    for k, s in BOTH:
        for i, (z, w, y, h) in enumerate(((-7.4, 15, 31, 20), (7, 16, 30, 22), (20.6, 14, 29, 19))):
            locks(m, f'skirt_{s}{i}', 'body', (12.6 * k, y, z), w, h, coat if i % 2 == 0 else under, phase=i * .14 + (.5 if k < 0 else 0), tip=tip, amp=(2, 0, 5 * k))
    locks(m, 'bib', 'body', (0, 34, -15), 22, 20, coat, 'z', (5, 0, 2), tip=tip)
    locks(m, 'bustle', 'body', (0, 34, 29.6), 21, 14, coat, 'z', (4, 0, 2), phase=.4, tip=tip)
    # A high domed skull with a topknot.
    m.cube('hi_head', (-9.5, 37, -31), (19, 20, 16), box(rng, coat, 19, 20, 16), name='head')
    block(m, 'hi_head', (0, 55.6, -22.4), (15, 6, 13), coat, name='dome')
    block(m, 'hi_head', (0, 60.8, -21.6), (9, 3, 8), coat, name='dome')
    shell(m, 'hi_head', (-9.5, 37, -31), (19, 20, 16), under, 8, 3, .3, .5, name='fringe')
    for x, y, z, w, hh in ((0, 62.4, -23, 10, 5), (3, 61, -18, 9, 5)):
        tuft(m, 'hi_head', (x, y, z), under, w, hh, 30)
    for k, s in BOTH:
        block(m, 'hi_head', (9.3 * k, 47.4, -29), (1.8, 2, 4.6), coat, name='brow', edge=0)
        n = m.bone('ear_' + s, (9.4 * k, 51, -17), 'hi_head', (0, -22 * k, -10 * k))
        block(m, n, (13.4 * k, 43, -17), (8, 9, 2), under, name='ear')
        card(m, n, (14 * k, 44, -17), hanging(rng, coat, 8, 6, 1.6), 0, hang=True, name='locks')
        chain(m, 'hi_head', (6 * k, 38, -29), ((9, 5, -62, -14 * k), (10, 4.8, -36, -26 * k), (10, 4.4, -6, -20 * k), (10, 3.8, 24, 4 * k), (9, 3, 50, 34 * k), (6, 2, 66, 60 * k)), IVORY, name='tusk')
        block(m, 'hi_head', (6 * k, 36, -29.6), (6.4, 6, 4), coat, name='socket', edge=0)
    eye(m, 'hi_head', 10.1, 44, -30.6, True, 3)
    m.cube('jaw', (-5, 32.6, -29), (10, 4.4, 10), box(rng, under, 10, 4.4, 10), name='jaw')
    card(m, 'jaw', (0, 34, -26), hanging(rng, coat, 10, 9, 2), 0, hang=True, name='beard')
    card(m, 'jaw', (0, 34, -23), hanging(rng, under, 9, 8, 2), 0, hang=True, name='beard')
    trunk(m, (((0, 47, -31), (11.6, 12, 7.4), -1), ((0, 37, -32.8), (9.6, 10, 7.2), 0), ((0, 29, -33), (8, 9, 6.6), 0),
              ((0, 21.4, -33.2), (6.8, 8, 5.8), 0), ((0, 14.8, -33.2), (5.8, 6.4, 5.2), -.2)), coat)
    shell(m, 'trunk0', (-5.8, 36.2, -35.7), (11.6, 12, 7.4), under, 5, 2, .3, .35, name='fringe')
    block(m, 'trunk4', (0, 8.6, -34), (6.4, 2, 6), skin, name='tip', edge=0)
    m.loose('tail', (0, 38, 29), 'body', (5, 0, 8), rot=(-10, 0, 0))
    card(m, 'tail', (0, 39, 30.4), hanging(rng, under, 6, 14, 2), 45, hang=True, cross=True)
    if snow:
        shell(m, 'body', (-13.5, 20, .5), (27, 29, 17), SNOW, 3, 2, .2, .4, name='snow')
        shell(m, 'body', (-12.5, 20, 15.6), (25, 23, 14), SNOW, 4, 2, .25, .44, name='snow')
        shell(m, 'hi_head', (-4.5, 60.8, -25.6), (9, 3, 8), SNOW, 2, 1, 0, .4, name='snow')
        shell(m, 'hi_head', (-7.5, 55.6, -28.9), (15, 6, 13), SNOW, 2, 1.2, .2, .36, name='snow')
        icicles(m, 'body', ICE, [(13.6 * k, 29, z, n) for k in (1, -1) for z, n in ((-12, 4), (14.6, 5), (27, 3))])
    longsaddle(m, felt, trim, motif)
    return m


def longsaddle(m, felt, trim, motif):
    """Felt, fur and carved prows, stepped to follow the sloping back."""
    rng = m.rng
    t = m.bone('tack_saddle', (0, 48, 8), 'body')
    m.cube(t, (-13.5, 36, -7), (27, 17, 12), woven(rng, 27, 17, 12, felt, trim, motif, 2), inflate=.5, name='cloth')
    m.cube(t, (-14, 33.4, 3.6), (28, 16.4, 14.4), woven(rng, 28, 16.4, 14.4, felt, trim, motif, 2), inflate=.5, name='cloth')
    m.cube(t, (-13, 28, 17.4), (26, 16, 12), woven(rng, 26, 16, 12, felt, trim, motif, 2), inflate=.5, name='cloth')
    wood, fur = M('#8a5a35', 'plank'), M('#d9d0c2', 'fur')
    for y, z in ((54, 0), (52.4, 13), (47.6, 25)):
        block(m, t, (0, y - 3.4, z), (14, 2.6, 11), wood, name='frame')
        block(m, t, (0, y - 1.2, z), (12, 1.4, 10), fur, inflate=.2, name='fleece')
        shell(m, t, (-7, y - 5.4, z - 5.5), (14, 5, 11), fur, 3, 1.4, .3, .5, top=False, name='fleece')
    for k, _ in BOTH:
        # Two carved dragon heads look ahead past the rider's knees.
        chain(m, t, (7.6 * k, 52, -4), ((5, 2.4, 44, -8 * k), (4, 2.2, 74, -8 * k)), wood, name='prow')
        block(m, t, (8.4 * k, 57.4, -9.4), (2.6, 2.8, 5), wood, name='prow', edge=0)
        block(m, t, (8.4 * k, 59.6, -7), (1.2, 2, 2.4), trim, name='horn', edge=0)
        m.plane(t, ((9.74 * k), 58.6, -10), (1, 1), sprite('e', dict(e='#ffd45a')), axis='x', name='bead')
        chain(m, t, (6.6 * k, 45.6, 31), ((6, 2.2, 112, 0), (4, 2, 78, 0)), wood, name='prow')
    for i, (x, y, z) in enumerate(((14.4, 40, 4), (-14.4, 40, 4), (14.2, 35, 18), (-14.2, 35, 18))):
        tassel(m, t, (x, y, z), f'tassel{i}', motif, BRASS, 6)
    brow = m.bone('tack_saddle_brow', (0, 55, -30), 'hi_head')
    b = woven(rng, 20, 5, 5, felt, trim, motif, 0)
    b.front[:] = felt.paint(rng, 5, 20)
    b.front[(0, -1), :, :3] = trim.ramp[-2]
    b.front[1:4, 3:17:2, :3] = motif.ramp[-2]
    m.cube(brow, (-10, 49.6, -32), (20, 5, 5), b, inflate=.2, name='band')
    block(m, brow, (0, 49, -32.7), (5, 6, 1), BRASS, name='plate')
    block(m, brow, (0, 51, -33.1), (2, 2, 1), M('#8fd8ef', 'crystal'), name='gem', edge=0)
    c = m.bone('tack_chest', (0, 42, 15), 'body')
    for k, _ in BOTH:
        coffer(m, c, (18 * k, 27, 11), (7, 11, 14), M('#7b5233', 'plank'), DARKIRON, k)
        block(m, c, (17.6 * k, 38.2, 11), (6, 3.4, 13), fur, name='roll')
        for z in (7, 15):
            block(m, c, (14.6 * k, 37, z), (1, 10, 1.4), DARKLEATHER, name='strap', edge=0)


@mob('Woolly Mammoth', spawn=None)
def _(m):
    mammoth(m, M(gradient('#3d2420', '#5a3527', '#784a2f', '#96623b', '#b37d4c'), 'fur', .62), M(gradient('#2f1d1f', '#472a24', '#60392a', '#7a4b33', '#95613f'), 'fur', .7), M('#b98149', 'fur', .6),
            M('#8c7068'), M('#3d6285', 'cloth'), M('#e6dcc6', 'cloth'), M('#c4473c', 'cloth'))


@mob('woolly_mammoth__cinder', spawn=None)
def _(m):
    mammoth(m, M(gradient('#1f1c25', '#302b34', '#443c44', '#5b5054', '#756766'), 'fur', .62), M(gradient('#17151d', '#242029', '#352e37', '#473f46', '#5d5355'), 'fur', .7), M('#8a7a72', 'fur', .6),
            M('#6d5f62'), M('#8f3c34', 'cloth'), M('#e6dcc6', 'cloth'), M('#3d6285', 'cloth'))


# ---------------------------------------------------------------- the boar
def ridge(m, parent, places, mat, tip, lift=0):
    """Bristles that lie back until the animal loses its temper. places: (x, y, z, width, height, depth)."""
    for i, (y, z, w, h, d) in enumerate(places):
        n = m.bone(f'ridge{i}' if parent != 'hi_head' else f'crest{i}', (0, y, z), parent, (-34, 0, 0))
        b = drape(m.rng, mat, w, h, d, h * .7, 2, .3, False, up=True)
        for c in range(b.side.shape[1]):
            rows = np.flatnonzero(b.side[:, c, 3])
            if len(rows) and c % 2:
                b.side[rows[:2], c, :3] = tip.ramp[-2]
        m.cube(n, (-w / 2, y - 1, z - d / 2), (w, h, d), b, name='bristle')
        m.plane(n, (0, y - 1, z - d / 2 - 1), (math.ceil(d) + 2, h), rising(m.rng, mat, math.ceil(d) + 2, h), axis='x', name='bristle')


def warboar(m, hide, dark, bristle, tip, cheek, cloth, trim, glow_eye='#ffb52e'):
    rng = m.rng
    frame(m, 'boar', (22, 30), ('body', (0, 17, 2), 'root'), ('hi_head', (0, 19, -15), 'body'), ('jaw', (0, 13, -22), 'hi_head'))
    m.steed = dict(walk=.9, run=.5, swing=30, reach=44, knee=44, hip=14)
    seats(m, (0, 24, 0))
    # All shoulder. The back drops away behind the hump.
    block(m, 'body', (0, 9.6, -10), (18, 18, 14), hide, name='shoulder')
    block(m, 'body', (0, 27, -10.4), (12, 2.4, 11), dark, name='hump')
    block(m, 'body', (0, 9.6, 3), (16, 13, 15), hide, name='barrel')
    block(m, 'body', (0, 10, 13.4), (14.6, 11, 8), hide, name='rump')
    block(m, 'body', (0, 7.8, -8), (12, 2.4, 12), dark, name='chest')
    shell(m, 'body', (-9, 9.6, -17), (18, 18, 14), dark, 7, 2.6, .3, .35, name='mane')
    shell(m, 'body', (-8, 9.6, -4.5), (16, 13, 15), dark, 3, 1.6, .3, .3, name='mane')
    for side, x, z, w in (('rf', 5.6, -10.6, 6.6), ('lf', -5.6, -10.6, 6.6), ('rb', 5, 12.6, 6), ('lb', -5, 12.6, 6)):
        limb(m, side, x, z, 14, 6.6, (w, 7), (4.4, 4.6), hide, foot=DARKHORN, low=dark, foot_h=2.4)
    m.cube('hi_head', (-6.5, 12, -27), (13, 13, 12), box(rng, hide, 13, 13, 12), name='head')
    shell(m, 'hi_head', (-6.5, 12, -27), (13, 13, 12), dark, 5, 2, .3, .35, name='mane')
    m.cube('hi_head', (-4.5, 12.6, -36), (9, 8, 10), box(rng, cheek, 9, 8, 10), name='snout')
    block(m, 'hi_head', (0, 19.6, -31.4), (7, 2.4, 10), cheek, rot=(-10, 0, 0), name='bridge')
    nose = box(rng, M('#a8605c'), 10, 7, 2.4)
    stamp(nose.front, '..........\n..........\n.nn....nn.\n.nn....nn.\n..........', dict(n='#3f2028'))
    block(m, 'hi_head', (0, 12.6, -37), (10, 7, 2.4), cheek, art=nose, name='disc')
    m.cube('jaw', (-3.5, 9.8, -34), (7, 3.4, 13), box(rng, dark, 7, 3.4, 13), name='jaw')
    for k, s in BOTH:
        n = m.loose('ear_' + s, (5.6 * k, 24, -19), 'hi_head', (6, 0, 7 * k), beats=2, phase=.2 * k, rot=(0, 0, -24 * k))
        e = box(rng, dark, 4, 7, 1.6)
        e.front[2:6, 1:3, :3] = cheek.ramp[2]
        block(m, n, (7 * k, 23, -19), (4, 7, 1.6), dark, art=e, name='ear')
        block(m, 'hi_head', (6.1 * k, 20.6, -24.6), (1.8, 2, 5), dark, rot=(0, 0, -14 * k), name='brow', edge=0)
        chain(m, 'jaw', (4 * k, 12.2, -32), ((6, 3, 6, -58 * k), (6, 2.7, 46, -38 * k), (5, 2.1, 72, -10 * k), (3, 1.3, 88, 20 * k)) if k > 0
              else ((6, 3, 6, -58 * k), (6, 2.7, 46, -38 * k), (3, 2.3, 72, -10 * k)), IVORY, name='tusk')
        chain(m, 'hi_head', (4.2 * k, 14.6, -28), ((4, 2, 24, -62 * k), (4, 1.6, 64, -34 * k)), IVORY, name='tusk')
    eye(m, 'hi_head', 6.5, 18.4, -26.4, False, 2, glow_eye, glow=10)
    # One tusk broke and somebody bound the stump.
    block(m, 'jaw', (-9, 12.6, -35), (3.2, 1.6, 3.2), BRASS, rot=(0, 38, 0), name='ring', edge=0)
    ridge(m, 'body', ((28.6, -13.6, 5, 9, 5), (28.8, -8, 5, 10, 5), (25, -3, 4, 8, 4)), bristle, tip)
    ridge(m, 'hi_head', ((24.4, -23, 5, 7, 4), (24.6, -18.4, 5, 9, 4)), bristle, tip)
    for i, (y, z, w, h, d) in enumerate(((22, 9.4, 4, 6, 4), (20.6, 14.4, 3, 5, 4))):
        n = m.bone(f'ridge{i + 3}', (0, y, z), 'body', (-34, 0, 0))
        m.cube(n, (-w / 2, y - 1, z - d / 2), (w, h, d), drape(rng, bristle, w, h, d, h * .7, 1.6, .3, False, up=True), name='bristle')
    m.loose('tail', (0, 19, 17), 'body', (8, 0, 18), beats=2, rot=(-20, 0, 0))
    block(m, 'tail', (0, 12.6, 17.6), (1.4, 7, 1.4), hide, name='tail', edge=0)
    card(m, 'tail', (0, 13.6, 17.6), hanging(rng, bristle, 4, 5, .8), 45, hang=True, cross=True)
    t = m.bone('tack_saddle', (0, 20, 2), 'body')
    m.cube(t, (-8.5, 11, -4), (17, 12, 14), woven(rng, 17, 12, 14, cloth, trim, trim, 2), inflate=.5, name='cloth')
    saddle(m, t, 24, 1.4, LEATHER, IRON, (10, 11), horn=False, cantle=6)
    for k, _ in BOTH:
        block(m, t, (8.9 * k, 9, 2), (1, 12, 3), DARKLEATHER, name='girth', edge=0)
        block(m, t, (9.4 * k, 17.4, -9), (1, 5, 9), LEATHER, name='plate')
        for z in (-12, -9, -6):
            block(m, t, (10 * k, 19, z), (.8, 1.4, 1.4), IRON, name='stud', edge=0)
        block(m, t, (9.1 * k, 20, -3), (1, 2, 8), DARKLEATHER, name='strap', edge=0)
    stirrups(m, t, 9.6, 19, 0, DARKLEATHER, IRON, 7)
    brow = m.bone('tack_saddle_brow', (0, 24, -27), 'hi_head')
    plate = box(rng, IRON, 9, 11, 1.4)
    stamp(plate.front, 'd.......d\n.........\n....c....\n...ccc...\n....c....\n....c....\n....c....', dict(d=IRON.ramp[0], c=cloth.ramp[-2]))
    block(m, brow, (0, 15.4, -27.6), (9, 11, 1.4), IRON, art=plate, name='plate')
    block(m, brow, (0, 24.6, -26), (10, 1.6, 4), IRON, name='plate', edge=0)
    chain(m, brow, (0, 23.4, -28), ((4, 2.4, 24, 0), (3.4, 1.4, 34, 0)), DARKIRON, name='spike')
    return m


@mob('Bristleback Warboar', spawn=None)
def _(m):
    warboar(m, M(gradient('#38231f', '#523127', '#6f4431', '#8c5a3e', '#a8714e'), 'fur', .7), M(gradient('#221a20', '#342528', '#4a332f', '#624538'), 'fur'), M('#2b2126', 'fur'), M('#c4672f', 'fur'),
            M('#9a6b58'), M('#8f2f2c', 'cloth'), M('#d7a54a', 'cloth'))


@mob('bristleback_warboar__ashen', spawn=None)
def _(m):
    warboar(m, M(gradient('#4a484e', '#65615f', '#827b73', '#a0978a', '#beb4a3'), 'fur', .7), M(gradient('#2d2c33', '#43403f', '#5c5750', '#777064'), 'fur'), M('#3a363a', 'fur'), M('#e8dcc2', 'fur'),
            M('#a98578'), M('#3a5a3c', 'cloth'), M('#d7a54a', 'cloth'))


@mob('bristleback_warboar__cinder', spawn=None)
def _(m):
    warboar(m, M(gradient('#17141b', '#25202a', '#362d36', '#4a3d43', '#624f50'), 'fur', .7), M(gradient('#100e14', '#1b171f', '#28212a', '#383036'), 'fur'), M('#7c2a20', 'fur'), M('#f08a3c', 'fur'),
            M('#6d4b4c'), M('#4b3a6b', 'cloth'), M('#d7a54a', 'cloth'), '#ff5a3a')


# ---------------------------------------------------------------- the running bird
def plume_card(rng, w, h, mat, tip, quill):
    """One feather, its tip at the top."""
    art = mat.paint(rng, h, w)
    mid = (w - 1) / 2
    y, x = np.mgrid[:h, :w]
    half = (w / 2) * np.clip(np.sin(np.pi * np.clip((y + 1) / (h + 1) * .86 + .06, 0, 1)), 0, 1) ** .6
    art[np.abs(x - mid) > half] = 0
    eye_ = (art[..., 3] > 0) & (y < h * .3)
    art[eye_, :3] = tip.ramp[-2]
    art[(art[..., 3] > 0) & (np.abs(x - mid) < .4), :3] = quill.ramp[-2]
    return art


def sandrunner(m, plume, pale, skin, flash, beak, legs_, rug, trim, motif):
    rng = m.rng
    frame(m, 'runner', (20, 44), ('body', (0, 21, 1), 'root'), ('neck', (0, 25, -8), 'body', (-30, 0, 0)), ('neck1', (0, 34, -8.6), 'neck', (44, 0, 0)),
          ('hi_head', (0, 43, -8.6), 'neck1', (-14, 0, 0)), ('jaw', (0, 43.2, -12), 'hi_head'))
    m.steed = dict(walk=.8, run=.42, swing=34, reach=52, hip=18)
    seats(m, (0, 25, 0))
    # A deep keel in front, tapering into a high tail.
    b = block(m, 'body', (0, 14, -1.6), (12, 11, 13), plume, name='barrel').box
    cover(rng, b, pale, 4, 1.4, .2, up=True, shadow=False)
    block(m, 'body', (0, 15, -9), (9.6, 10, 5), pale, rot=(14, 0, 0), name='breast')
    block(m, 'body', (0, 16.4, 7), (10, 9, 8), plume, rot=(10, 0, 0), name='rump')
    block(m, 'body', (0, 20, 12), (7, 6, 6), plume, rot=(24, 0, 0), name='rump')
    shell(m, 'body', (-6, 14, -8.1), (12, 11, 13), plume, 8, 2.4, .35, .4, name='feathers')
    for k, s in BOTH:
        leg = m.bone('leg_' + s, (4.2 * k, 19, 1), 'root')
        th = block(m, leg, (4.7 * k, 10, .2), (5.6, 10.6, 7.6), plume, rot=(10, 0, 0), name='thigh').box
        cover(rng, th, pale, 3, 1.6, .3, up=True, shadow=False)
        shin = m.bone('shin_' + s, (4.6 * k, 11.6, -.8), leg)
        block(m, shin, (4.6 * k, 6.4, 1.3), (3.2, 6, 3.2), legs_, rot=(24, 0, 0), name='shank', edge=0)
        foot = m.bone('foot_' + s, (4.6 * k, 7, 2.8), shin)
        block(m, foot, (4.6 * k, .6, 1.4), (2.4, 7.2, 2.4), legs_, rot=(-12, 0, 0), name='shank', edge=0)
        block(m, foot, (4.6 * k, 5.6, 2.8), (3.2, 2.8, 3), legs_, name='ankle', edge=0)
        toes = m.bone('toes_' + s, (4.6 * k, .8, .4), foot)
        for a, long in ((0, 6.4), (26, 5), (-26, 5)):
            m.cube(toes, (4.6 * k - .9, 0, -long + .8), (1.8, 1.6, long), box(rng, legs_, 1.8, 1.6, long, edge=0), rot=(0, a, 0), origin=(4.6 * k, .6, .6), name='toe')
            end = np.array([4.6 * k, 0, .6]) + euler((0, a, 0)) @ np.array([0, 0, -long - .2])
            block(m, toes, (end[0], 0, end[2]), (1.1, 1.1, 1.8), DARKHORN, rot=(0, a, 0), name='claw', edge=0)
        block(m, toes, (4.6 * k, .3, 2.4), (1.4, 1.2, 2.6), legs_, name='spur', edge=0)
        # Small wings, useless for flight and good for balance.
        w = m.loose('wing_' + s, (6 * k, 24.4, -5), 'body', (2, 4 * k, 5 * k), beats=2, phase=.1, rot=(8, 0, 0), walk=2)
        wb = box(rng, plume, 1.6, 8, 11)
        cover(rng, wb, flash, 2, 1, 0, up=True, shadow=False)
        block(m, w, (6.9 * k, 16.6, 0), (1.6, 8, 11), plume, art=wb, name='wing')
        for i in range(4):
            art = plume_card(rng, 4, 9, plume if i % 2 else pale, flash, pale)
            m.plane(w, (7.3 * k, 17 + i * 1.7, 3 + i * .5), (4, 9), art, axis='x', rot=(78 - i * 9, 0, 0), origin=(7.3 * k, 17 + i * 1.7, 5), name='quill')
    # A ruff, then the long painted neck.
    for y, w, hh, mat in ((20.6, 8, 8, plume), (25.6, 6, 5, pale)):
        shell(m, 'neck', (-w / 2, y, -8 - w / 2), (w, hh, w), mat, hh - 2, 1.6, .3, .2, name='ruff')
    block(m, 'neck', (0, 22, -8), (5.6, 13, 5.6), skin, name='neck')
    n1 = box(rng, skin, 4.6, 11, 4.6)
    for y in (3, 6):
        n1.side[y, :, :3] = flash.ramp[-2]
    block(m, 'neck1', (0, 33, -8.6), (4.6, 11, 4.6), skin, art=n1, name='neck')
    m.cube('hi_head', (-3.5, 42, -14.6), (7, 7, 9), box(rng, skin, 7, 7, 9), name='head')
    block(m, 'hi_head', (0, 47.6, -9.4), (5.6, 2.4, 7.4), plume, name='cap')
    for k, _ in BOTH:
        block(m, 'hi_head', (3.3 * k, 47, -12), (1.4, 1.2, 4.4), plume, rot=(10, 0, 0), name='brow', edge=0)
    eye(m, 'hi_head', 3.5, 44.2, -13.4, True, 3, '#f2a524')
    # A bill that could open a coconut.
    block(m, 'hi_head', (0, 43.2, -17.2), (5, 5, 7), beak, name='beak')
    block(m, 'hi_head', (0, 45.8, -16), (3.4, 2.8, 5), beak, name='beak')
    block(m, 'hi_head', (0, 41.2, -20.4), (3.6, 6, 2.2), beak, name='hook')
    block(m, 'hi_head', (0, 48, -14.8), (2.4, 1.2, 3), flash, name='cere', edge=0)
    for k, _ in BOTH:
        m.plane('hi_head', (2.54 * k, 46, -16.4), (1, 1), sprite('n', dict(n=beak.ramp[0])), axis='x', name='nostril')
    m.cube('jaw', (-2, 41.6, -18.8), (4, 1.8, 7), box(rng, beak, 4, 1.8, 7, edge=0), name='jaw')
    for i in range(6):
        n = m.loose(f'crest{i}', (0, 48.6, -10 + i * .7), 'hi_head', (6, 0, 2), beats=1, phase=i * .06, rot=(4 + i * 15, 0, 0))
        long = (11, 13, 14, 13, 11, 9)[i]
        m.plane(n, (0, 48, -12 + i * .7), (4, long), plume_card(rng, 4, long, flash if i % 2 else skin, flash, pale), axis='x', name='crest')
    # A fan for a rudder.
    m.bone('tail', (0, 24, 13), 'body', (48, 0, 0))
    for i in range(7):
        a, far = (i - 3) * 16, abs(i - 3)
        n = m.loose(f'fan{i}', (0, 24, 13), 'tail', (3, 0, 3), phase=i * .05, rot=(far * 3, 0, -a))
        m.plane(n, (-2.5, 23, 13 + far * .3), (5, 17 - far), plume_card(rng, 5, 17 - far, plume if i % 2 else pale, flash, pale), name='fan')
    t = m.bone('tack_saddle', (0, 22, 0), 'body')
    m.cube(t, (-6.5, 16, -5.6), (13, 10, 11), woven(rng, 13, 10, 11, rug, trim, motif, 2), inflate=.9, name='cloth')
    saddle(m, t, 26.6, .4, LEATHER, BRASS, (8, 9), cantle=4)
    block(m, t, (0, 25, 7), (11, 3, 3), motif, name='bedroll')
    for x in (-4, 4):
        block(m, t, (x, 24.8, 7), (1, 3.5, 3.5), DARKLEATHER, name='strap', edge=0)
    block(m, t, (0, 18, -11.6), (11, 1.8, 1), DARKLEATHER, name='strap', edge=0)
    for k, _ in BOTH:
        block(m, t, (5.9 * k, 18, -8.6), (1, 1.8, 6), DARKLEATHER, name='strap', edge=0)
    stirrups(m, t, 8.4, 19, -2, DARKLEATHER, BRASS, 5)
    for i, x in enumerate((-3.6, 0, 3.6)):
        tassel(m, t, (x, 18.4, -12.4), f'tassel{i}', motif, BRASS, 4)
    brow = m.bone('tack_saddle_brow', (0, 45, -11), 'hi_head')
    for k, _ in BOTH:
        block(m, brow, (3.7 * k, 43, -10), (.6, 1.2, 9), DARKLEATHER, name='strap', edge=0)
        block(m, brow, (3.9 * k, 42.4, -14), (.8, 2.2, 2.2), BRASS, name='ring', edge=0)
    return m


@mob('Sandrunner', spawn=None)
def _(m):
    sandrunner(m, M(gradient('#8a5a35', '#b07a42', '#cf9a54', '#e6b970', '#f6d596'), 'fur', .9), M(gradient('#c9a87e', '#e0c69c', '#f0deba', '#fbf1d8'), 'fur', .8), M(gradient('#14656b', '#1f8a88', '#3bada0', '#74cdb6'), 'skin'),
               M('#e8663a', 'fur', .7), M(gradient('#6b3f2c', '#9c6136', '#cf9144', '#eebb62'), 'bone'), M('#a8745a', 'scale'), M('#a5382f', 'cloth'), M('#f0d9a8', 'cloth'), M('#2f7f86', 'cloth'))


@mob('sandrunner__dusk', spawn=None)
def _(m):
    sandrunner(m, M(gradient('#231d33', '#352b49', '#4b3c5f', '#665177', '#856a8d'), 'fur', .9), M(gradient('#7a6387', '#9a82a0', '#bba5b8', '#dccbd0'), 'fur', .8), M(gradient('#8f3140', '#b84a4c', '#db6d5b', '#f19a7c'), 'skin'),
               M('#f2b441', 'fur', .7), M(gradient('#2d2730', '#473b43', '#665358', '#8a7270'), 'bone'), M('#5d4a56', 'scale'), M('#2f7f86', 'cloth'), M('#f0d9a8', 'cloth'), M('#e8663a', 'cloth'))


@mob('sandrunner__blossom', spawn=None)
def _(m):
    sandrunner(m, M(gradient('#b98d84', '#d7aea0', '#eccbbb', '#f8e2d5', '#fff5ec'), 'fur', .9), M(gradient('#d9c3bb', '#ecdcd4', '#f9efe8', '#ffffff'), 'fur', .8), M(gradient('#3f6cab', '#5b8fca', '#84b3e0', '#b4d6f1'), 'skin'),
               M('#e0567f', 'fur', .7), M(gradient('#4b4148', '#6c5d62', '#918085', '#bba8a6'), 'bone'), M('#c48f86', 'scale'), M('#5a3f7a', 'cloth'), M('#f0d9a8', 'cloth'), M('#e0567f', 'cloth'))


# ---------------------------------------------------------------- the ram
def ram(m, fleece, shade_, face_, horn, legs_, rug, trim, motif):
    rng = m.rng
    frame(m, 'ram', (20, 32), ('body', (0, 18, 1), 'root'), ('hi_head', (0, 25, -11), 'body'), ('jaw', (0, 22, -18), 'hi_head'))
    m.steed = dict(walk=.9, run=.5, swing=30, reach=46, knee=46, hip=14)
    seats(m, (0, 25, 0))
    block(m, 'body', (0, 11.6, 1.6), (14, 13, 22), fleece, name='barrel')
    block(m, 'body', (0, 12.6, -9), (13, 14, 8), fleece, name='chest')
    block(m, 'body', (0, 13, 12), (13, 11, 5), fleece, name='rump')
    # Thick wool in three tiers, longest on the chest.
    shell(m, 'body', (-7, 11.6, -9.4), (14, 13, 22), shade_, 11, 2.2, .35, .5, name='fleece')
    shell(m, 'body', (-7, 11.6, -9.4), (14, 13, 22), fleece, 7, 2.2, .35, .9, name='fleece')
    shell(m, 'body', (-6.5, 12.6, -13), (13, 14, 8), fleece, 9, 2.4, .35, 1, name='fleece')
    for i, (y, z, w, h) in enumerate(((21, -13.6, 12, 14), (17, -12.4, 10, 11))):
        locks(m, f'bib{i}', 'body', (0, y, z), w, h, fleece if i == 0 else shade_, 'z', (5, 0, 2), phase=i * .15)
    for k, s in BOTH:
        locks(m, f'skirt_{s}', 'body', (7 * k, 15, 1.6), 20, 7, shade_, amp=(1, 0, 4 * k), phase=.25 * k, depth=1)
    for side, x, z in (('rf', 4.4, -7.6), ('lf', -4.4, -7.6), ('rb', 4.2, 10.4), ('lb', -4.2, 10.4)):
        limb(m, side, x, z, 14, 7, (5, 5.6), (3.2, 3.4), fleece, foot=DARKHORN, low=legs_, foot_h=2.4)
        block(m, 'shin_' + side, (x, 0, z - .5), (3.6, 2, 3.4), DARKHORN, name='hoof', edge=0)
    block(m, 'body', (0, 20, -12), (8, 9, 6), fleece, rot=(20, 0, 0), name='neck')
    h = box(rng, face_, 8, 8, 8)
    m.cube('hi_head', (-4, 22.4, -20), (8, 8, 8), h, name='head')
    nz = box(rng, face_, 6, 6, 6)
    stamp(nz.front, '......\n......\n.n..n.\n......\n.mmmm.', dict(n='#3a2a2c', m='#5c4240'))
    block(m, 'hi_head', (0, 22, -22.4), (6, 6, 6), face_, art=nz, name='snout')
    block(m, 'hi_head', (0, 26.6, -21.6), (5, 2, 6), face_, rot=(-14, 0, 0), name='bridge')
    m.cube('jaw', (-2.5, 20.6, -24.4), (5, 2, 9), box(rng, face_, 5, 2, 9), name='jaw')
    card(m, 'jaw', (0, 21, -21), hanging(rng, fleece, 4, 7, 1.2), 45, hang=True, cross=True, name='beard')
    shell(m, 'hi_head', (-4, 22.4, -20), (8, 8, 8), fleece, 2, 1, .2, .6, name='fleece')
    for x, z, yaw in ((0, -19, 0), (2, -16, 50), (-2, -16, 130)):
        card(m, 'hi_head', (x, 29.6, z), rising(rng, fleece, 6, 4), yaw, name='fleece')
    eye(m, 'hi_head', 4, 26, -19, False, 2, '#e0a033')
    for k, _ in BOTH:
        m.plane('hi_head', (4.08 * k, 26, -19), (2, 1), sprite('pp', dict(p=PUPIL)), axis='x', name='pupil')
        n = m.loose('ear_' + _, (4 * k, 26.4, -14), 'hi_head', (5, 0, 8 * k), beats=2, phase=.2 * k, rot=(0, -20 * k, -24 * k))
        block(m, n, (7.4 * k, 25, -14), (7, 3, 1.4), face_, name='ear')
        # More than a full turn of horn: up and back over the neck, down, forward past the cheek and out.
        chain(m, 'hi_head', (3.4 * k, 29, -14.6), ((5.4, 5.6, 104, 34 * k), (5.6, 5.4, 150, 40 * k), (5.4, 5.2, 202, 30 * k), (5.2, 4.8, 250, 8 * k),
                                                   (5, 4.4, 296, -14 * k), (4.8, 3.8, 340, -26 * k), (4.4, 3, 26, -38 * k), (3.4, 2, 62, -52 * k)), horn)
    m.loose('tail', (0, 22, 14), 'body', (7, 0, 10), beats=2, rot=(24, 0, 0))
    block(m, 'tail', (0, 19, 15), (4, 5, 3), fleece, name='tail')
    t = m.bone('tack_saddle', (0, 21, 1), 'body')
    m.cube(t, (-8, 15.6, -5), (16, 10, 13), woven(rng, 16, 10, 13, rug, trim, motif, 2), inflate=.6, name='cloth')
    saddle(m, t, 26, .6, M('#8a5a35', 'plank'), BRASS, (9, 10), cantle=5)
    for k, _ in BOTH:
        block(m, t, (8.7 * k, 11, 0), (.8, 14, 2.4), DARKLEATHER, name='girth', edge=0)
        block(m, t, (8.6 * k, 19, 10), (3, 5, 5), LEATHER, name='bag')
        block(m, t, (10.2 * k, 21, 10), (.6, 1.4, 1.6), BRASS, name='buckle', edge=0)
    stirrups(m, t, 9.3, 18, -1, DARKLEATHER, BRASS, 6)
    block(m, t, (0, 19.4, -14.4), (15, 2, 1.2), rug, name='collar', edge=0)
    for k, _ in BOTH:
        block(m, t, (7.8 * k, 19.4, -9.6), (1.2, 2, 10.6), rug, name='collar', edge=0)
    for i, x in enumerate((-5, 0, 5)):
        n = m.loose(f'bell{i}', (x, 19.6, -15), t, (12, 0, 12), beats=2, phase=i * .3, walk=1.8)
        size = 3.4 if i == 1 else 2.6
        block(m, n, (x, 19.6 - size, -15.4), (size, size, size), GOLD, name='bell', edge=0)
        block(m, n, (x, 18.8 - size, -15.4), (1, 1, 1), DARKIRON, name='clapper', edge=0)
    brow = m.bone('tack_saddle_brow', (0, 26, -18), 'hi_head')
    block(m, brow, (0, 24, -22), (6.6, 1.2, 1.4), DARKLEATHER, name='strap', edge=0)
    for k, _ in BOTH:
        block(m, brow, (4.2 * k, 24, -18.4), (.6, 1.2, 7), DARKLEATHER, name='strap', edge=0)
    return m


@mob('Cragleap Ram', spawn=None)
def _(m):
    ram(m, M(gradient('#b3a08c', '#cdbca5', '#e2d5bf', '#f2e9d8', '#fdf8ee'), 'fur', .55), M(gradient('#8f7c6c', '#aa9782', '#c4b29b', '#d9cab3'), 'fur'), M(gradient('#4b3b38', '#66504a', '#836a5f', '#a08576'), 'skin'),
        M(gradient('#5d4a38', '#80684c', '#a38a66', '#c4ac84', '#dccaa4'), 'strata', 1.2), M('#7b665a', 'fur'), M('#2f5f8f', 'cloth'), M('#f0e2c2', 'cloth'), M('#c4473c', 'cloth'))


@mob('cragleap_ram__slate', spawn=None)
def _(m):
    ram(m, M(gradient('#33343f', '#474954', '#5f626c', '#7b7e86', '#9a9da2'), 'fur', .55), M(gradient('#25262f', '#363741', '#4a4c56', '#62656e'), 'fur'), M(gradient('#b3a695', '#cbc0ae', '#e0d7c6', '#f0eadc'), 'skin'),
        M(gradient('#2c2a30', '#433f44', '#5e585a', '#7d7573', '#9b928c'), 'strata', 1.2), M('#cfc4b2', 'fur'), M('#8f2f2c', 'cloth'), M('#f0e2c2', 'cloth'), M('#d7a54a', 'cloth'))


@mob('cragleap_ram__russet', spawn=None)
def _(m):
    ram(m, M(gradient('#6b3826', '#8d4d2e', '#ad683b', '#c98650', '#e0a66e'), 'fur', .55), M(gradient('#502a22', '#6b3928', '#874b31', '#a2613d'), 'fur'), M(gradient('#cbb79b', '#dfceb3', '#eee2ca', '#f9f1df'), 'skin'),
        M(gradient('#473528', '#69503a', '#8c7150', '#ae936c', '#cbb48a'), 'strata', 1.2), M('#e6d6bb', 'fur'), M('#3a5a3c', 'cloth'), M('#f0e2c2', 'cloth'), M('#d7a54a', 'cloth'))


# ---------------------------------------------------------------- the salamander
def drake(m, back, belly, spots, eye_, dress, web, harness, trim, light=0, share=.2):
    """Low, long and wide-mouthed. The spine bends at the chest, the hips and four times in the tail."""
    rng = m.rng
    frame(m, 'drake', (20, 20), ('body', (0, 9, -2), 'root'), ('hi_head', (0, 10, -16), 'body'), ('jaw', (0, 7, -17), 'hi_head'), ('waist', (0, 9, 6), 'body'),
          ('tail0', (0, 9, 19), 'waist'), ('tail1', (0, 8.6, 28), 'tail0'), ('tail2', (0, 8, 37), 'tail1'), ('tail3', (0, 7.6, 45), 'tail2'))
    m.steed = dict(walk=1.2, run=.6, swing=34, reach=44, hip=9)
    seats(m, (0, 17, 0))

    def hull(w, h, d, low=3.):
        b = box(rng, back, w, h, d)
        for view, part_ in ((b.top, share * 1.5), (b.side[:max(1, int(h - low))], share)):
            if view.size and part_:
                field = noise(rng, view.shape[0], view.shape[1], 3.6, 3.6)
                mask = field > np.quantile(field, 1 - part_) if field.size > 30 else np.zeros_like(field, bool)
                view[mask] = spots.paint(rng, *view.shape[:2], True)[mask]
                rim = ~mask & (np.roll(mask, 1, 0) | np.roll(mask, 1, 1) | np.roll(mask, -1, 1))
                view[rim] = step(view[rim], back.ramp, -1)
        if low:
            cover(rng, b, belly, low, .7, .1, up=True, shadow=False)
        b.bottom[:] = belly.paint(rng, b.d, b.w, True, -.1)
        return b

    def lamp(view_bone, x, y, z, size=2):
        """Glowing freckles along the flank."""
        g = M([shift(light, -.1), light, shift(light, .12, .7)], 'smooth')
        for k, _ in BOTH:
            m.plane(view_bone, (x * k, y, z), (size, size), g.paint(rng, size, size, True), axis='x', glow=12, name='spot')
    m.cube('hi_head', (-9, 8, -32), (18, 6, 16), hull(18, 6, 16, 0), name='head')
    m.cube('hi_head', (-7, 8.2, -36), (14, 4.6, 4.4), hull(14, 4.6, 4.4, 0), name='snout')
    b = box(rng, belly, 16, 3, 15)
    b.top[:] = M(['#6e2436', '#9c4254', '#c46a76'], 'smooth').paint(rng, 15, 16, True)
    m.cube('jaw', (-8, 5, -31.6), (16, 3, 15), b, name='jaw')
    block(m, 'jaw', (0, 5.2, -33.4), (12, 2.6, 4), belly, name='jaw', edge=0)
    for k, s in BOTH:
        block(m, 'hi_head', (7 * k, 12.6, -26), (5.4, 4, 6), back, name='lid')
        block(m, 'hi_head', (2.4 * k, 12.4, -35.4), (1.4, .8, .8), M([back.ramp[0]] * 2, 'smooth'), name='nostril', edge=0)
        art = sprite('eeee\nepwe\neppe', dict(e=eye_, p=PUPIL, w='#ffffff'))
        m.plane('hi_head', (9.74 * k, 13, -28), (4, 3), art if k < 0 else art[:, ::-1], axis='x', glow=11, name='eye')
        m.plane('hi_head', (7 * k - 2, 13, -29.06), (4, 3), art if k > 0 else art[:, ::-1], glow=11, name='eye')
        m.cubes[-1].faces = ('north',)
    m.cube('body', (-7.5, 4.4, -18), (15, 11, 13), hull(15, 11, 13), name='chest')
    m.cube('body', (-8, 4, -6), (16, 11.6, 13), hull(16, 11.6, 13), name='barrel')
    m.cube('waist', (-7.5, 4.2, 6), (15, 11, 13), hull(15, 11, 13), inflate=-.1, name='waist')
    for n, w, h, z, d, y in (('tail0', 11, 9.6, 18, 10.6, 4.4), ('tail1', 8.6, 8, 28, 9.6, 4.6), ('tail2', 6.4, 6.4, 37, 8.6, 5), ('tail3', 4, 5, 45, 9, 5.4)):
        m.cube(n, (-w / 2, y, z), (w, h, d), hull(w, h, d, 2), name='tail')
        if web is not None:
            fin(m, n, (0, y + h - .6, z), web, math.ceil(d), 5 if n != 'tail0' else 4, .35, ray=web.ramp[1])
    for side, k, bone, z in (('rf', 1, 'body', -11), ('lf', -1, 'body', -11), ('rb', 1, 'waist', 14), ('lb', -1, 'waist', 14)):
        turn = -16 if z < 0 else 18
        n = m.bone('leg_' + side, (6.6 * k, 8.4, z), bone, (0, -turn * k, 0))
        block(m, n, (10 * k, 6, z), (9, 5, 5.6), back, rot=(0, 0, -10 * k), name='thigh')
        sh = m.bone('shin_' + side, (13.4 * k, 7.6, z), n)
        block(m, sh, (13.6 * k, .6, z), (4.6, 7.4, 4.8), back, name='shin')
        block(m, sh, (14.4 * k, 0, z - 1.4), (6.4, 1.6, 6.6), belly, name='foot', edge=0)
        for dx, dz, a in ((-1.4, -5.4, 0), (1.4, -5, -18), (3.6, -3, -44)):
            block(m, sh, ((14.4 + dx) * k, 0, z + dz), (1.8, 1.4, 3.4), belly, rot=(0, a * k, 0), name='toe', edge=0)
            block(m, sh, ((14.4 + dx * 1.2) * k, .2, z + dz * 1.28), (2.2, 1.2, 1.6), spots, name='pad', edge=0)
    if light:
        lamp('body', 7.6, 10, -15); lamp('body', 8.1, 9.4, -3, 3); lamp('body', 8.1, 11.6, 2)
        lamp('waist', 7.5, 9.6, 9, 3); lamp('waist', 7.5, 11, 14.6); lamp('tail0', 5.6, 8.4, 22); lamp('tail1', 4.4, 8.4, 31); lamp('tail2', 3.3, 8, 40)
    dress(m)
    t = m.bone('tack_saddle', (0, 15, 0), 'body')
    m.cube(t, (-8.5, 8, -5), (17, 8, 10), woven(rng, 17, 8, 10, harness, trim, trim, 2), inflate=.4, name='cloth')
    saddle(m, t, 18, 0, LEATHER, BRASS, (10, 10), cantle=5)
    # Straps over both shoulders and a chest ring keep the seat on when it goes up a wall.
    for k, _ in BOTH:
        block(m, t, (8.6 * k, 4, -4), (1, 12, 2), DARKLEATHER, name='girth', edge=0)
        block(m, t, (8.6 * k, 4, 4), (1, 12, 2), DARKLEATHER, name='girth', edge=0)
        block(m, t, (5 * k, 15, -11.4), (2, 1, 13), DARKLEATHER, rot=(0, 12 * k, 0), name='strap', edge=0)
        block(m, t, (4.4 * k, 18.4, -6.6), (1.4, 4, 1.4), BRASS, rot=(0, 0, -14 * k), name='grip', edge=0)
    block(m, t, (0, 4, -4), (17.6, 1, 2), DARKLEATHER, name='girth', edge=0)
    block(m, t, (0, 4, 4), (17.6, 1, 2), DARKLEATHER, name='girth', edge=0)
    block(m, t, (0, 15.2, -15.6), (12, 1.2, 2), DARKLEATHER, name='strap', edge=0)
    block(m, t, (0, 15, -15.8), (3, 2, 2.6), BRASS, name='ring', edge=0)
    stirrups(m, t, 9.4, 14, -1, DARKLEATHER, BRASS, 5)
    return m


def gill_fans(m, stem, frond_, long=10):
    """Three feathery gills on each side of the head."""
    for k, s in BOTH:
        for i, (y, tilt, grow) in enumerate(((13.4, 46, 1), (11, 14, 1.15), (8.6, -16, .85))):
            g = m.loose(f'gill_{s}{i}', (8.6 * k, y, -18), 'hi_head', (0, 8 * k, 7 * k), beats=1, phase=i * .12, rot=(0, 34 * k, tilt * k))
            n = round(long * grow)
            art = np.zeros((7, n, 4), np.uint8)
            for x in range(n):
                # Barbs lean toward the tip and shorten along the stem.
                reach = min(3, round(3.4 * math.sin(math.pi * (x + 1.2) / (n + 1.4))))
                for d in range(1, reach + 1):
                    if (x - d // 2) % 2 == 0 and x + d // 2 < n:
                        art[3 - d, x], art[3 + d, x] = [frond_.ramp[min(len(frond_.ramp) - 1, d)].tolist() + [255]] * 2
                art[3, x] = stem.ramp[2 + (x > n // 2)].tolist() + [255]
            m.plane(g, (8.6 * k if k > 0 else -8.6 - n, y - 3.5, -18), (n, 7), art if k > 0 else art[:, ::-1], name='gill')


def mossy(m):
    gill_fans(m, M('#9c3f58'), M(gradient('#8f3b52', '#c4586c', '#e88a90', '#f8bcb0'), 'smooth'))
    moss = M('#5f9140', 'moss')
    shell(m, 'body', (-8, 4, -6), (16, 11.6, 13), moss, 3, 2, .3, .3, name='moss')
    shell(m, 'waist', (-7.5, 4.2, 6), (15, 11, 13), moss, 3, 2, .3, .3, name='moss')
    shell(m, 'hi_head', (-9, 8, -32), (18, 6, 16), moss, 1.4, 1, .2, .24, name='moss')
    for bone, x, y, z, size in (('waist', -3.4, 15, 14, 5), ('waist', 3.6, 15, 10.6, 3.6), ('tail0', .6, 13.8, 23, 4), ('hi_head', 3, 13.8, -19, 3.4)):
        cap = M('#d9573f', accent=M('#fff0dc'), density=.16)
        block(m, bone, (x, y, z), (size * .4, size * .8, size * .4), MUSHSTEM, name='stem', edge=0)
        block(m, bone, (x, y + size * .7, z), (size, size * .5, size), cap, name='cap')
    for bone, x, y, z, yaw in (('waist', 1, 15, 17, 20), ('hi_head', -3, 13.9, -20, 60), ('tail1', 0, 12.4, 33, 10), ('waist', 5, 15, 16.6, 70)):
        tuft(m, bone, (x, y, z), LEAF, 6, 4, yaw)
    for bone, x, z in (('waist', -5.6, 9, ), ('hi_head', -5.4, -18)):
        flower(m, bone, (x, 14.6 if bone == 'waist' else 13.8, z), 'firefly', '#ffe97a', core='#fff6b0', glow=10)


def molten(m):
    plate = M(gradient('#1d1a20', '#2c272d', '#3f383d', '#564c4f'), 'stone')
    hot = M(gradient('#e0481c', '#ff7a24', '#ffb43a', '#ffe27a'), 'flame')
    for k, _ in BOTH:
        chain(m, 'hi_head', (6.6 * k, 14, -19), ((6, 3.4, 30, 168 * k), (5, 2.6, 52, 164 * k), (4, 1.6, 74, 160 * k)), plate)
        chain(m, 'hi_head', (8.6 * k, 10, -18), ((5, 2.4, 10, -128 * k), (3.6, 1.4, 34, -140 * k)), plate)
    # Cooled crust along the spine with fire in the gaps.
    for bone, y, z, w, h in (('body', 15, -14, 7, 5), ('waist', 15, 10, 8, 6), ('waist', 15, 16, 7, 5), ('tail0', 13.6, 23, 6, 5), ('tail1', 12.2, 32, 5, 4), ('tail2', 11, 41, 4, 3.4), ('tail3', 10, 49, 3, 3)):
        block(m, bone, (0, y - 1, z), (w, 2, 5), plate, name='plate')
        block(m, bone, (0, y + .4, z + .6), (w * .55, h, 2.6), plate, rot=(-26, 0, 0), name='plate')
        block(m, bone, (0, y + .2, z - 1.4), (w * .7, 1.2, 1), hot, name='vein', glow=12, edge=0)
    for bone, x, y, z in (('tail3', 0, 9.8, 52), ('hi_head', 0, 13.6, -18)):
        n = m.loose('flame_' + bone, (x, y, z), bone, (9, 0, 9), beats=3, walk=1.5)
        card(m, n, (x, y, z), rising(m.rng, hot, 5, 7), 45, cross=True, glow=14, name='flame')


def frozen(m):
    gill_fans(m, M('#4c7fb0'), M(gradient('#5aa6d8', '#92cdf0', '#c9ecfb', '#ffffff'), 'smooth'), 12)
    for bone, y, z, n, size in (('body', 15, -14.6, 3, 6), ('waist', 15, 10.6, 4, 9), ('waist', 14.6, 17, 3, 6), ('tail0', 13.4, 24, 3, 6), ('tail1', 12, 33, 2, 5), ('tail2', 10.8, 42, 2, 4)):
        crystals(m, bone, (0, y - .6, z), ICE, n, size, 2.6, 7, thick=3 if size > 6 else 2)
    shell(m, 'waist', (-7.5, 4.2, 6), (15, 11, 13), SNOW, 2, 1.6, .3, .3, name='snow')
    shell(m, 'hi_head', (-9, 8, -32), (18, 6, 16), SNOW, 1, .8, .2, .24, name='snow')
    for k, _ in BOTH:
        icicles(m, 'jaw', ICE, [(7.4 * k, 6, -28, 3), (6.4 * k, 6, -24, 4.4), (7.6 * k, 6, -20, 3)])


@mob('Great Salamander', spawn=None)
def _(m):
    drake(m, M(gradient('#1f4034', '#2d5a41', '#41764d', '#5c935a', '#80b06a'), 'skin', .45), M(gradient('#b98a4a', '#d8ae62', '#efd08a', '#fbe8b6'), 'skin'), M(gradient('#eeb437', '#ffd257', '#ffe68a'), 'smooth'), '#ffd23f', mossy,
          M(gradient('#b04a5c', '#d8707c', '#f2a39c'), 'skin'), M('#6d4a8c', 'cloth'), M('#f0d9a8', 'cloth'), '#b8ff8a')


@mob('great_salamander__ember', spawn=None)
def _(m):
    drake(m, M(gradient('#17141a', '#262026', '#392f34', '#4f4145', '#68565a'), 'stone', .55), M(gradient('#8a2a18', '#c4451e', '#ee7a2a', '#ffb04a'), 'skin'), M(gradient('#c93a16', '#f2701e', '#ffa83a'), 'smooth'), '#ffc23a', molten,
          None, M('#8f2f2c', 'cloth'), M('#e8b34a', 'cloth'), '#ff8a2a', .13)


@mob('great_salamander__frost', spawn=None)
def _(m):
    drake(m, M(gradient('#35527d', '#4b76a4', '#6d9fc8', '#98c4e0', '#c4e2f2'), 'skin', .45), M(gradient('#a9bfd8', '#cadbea', '#e4eff7', '#ffffff'), 'skin'), M(gradient('#e0f2fb', '#f4fbff', '#ffffff'), 'smooth'), '#7df0ff', frozen,
          M(gradient('#4a7fc0', '#8ec3ea', '#d3effc'), 'ice'), M('#2f4f7f', 'cloth'), M('#eadfcb', 'cloth'), '#9df4ff', .16)


# ---------------------------------------------------------------- the living raft
def raft(m):
    """Planks lashed across the islet of the turtle. Drawn at half size, because the animal is scaled up twice."""
    rng = m.rng
    deck, log = M('#b07f4c', 'plank'), M('#7a5535', 'bark')
    t = m.bone('tack_saddle', (0, 16, -5), 'body')
    for z in (-11, -5.6, -.2):
        block(m, t, (0, 15.8, z), (19, 1, 1.4), log, name='beam', edge=0)
    for i, x in enumerate((-7.6, -3.8, 0, 3.8, 7.6)):
        block(m, t, (x, 16.8, -5.6 + (i % 2) * .5), (3.6, .8, 12), deck, name='plank', edge=0)
    for k, _ in BOTH:
        for z in (-11, -.2):
            block(m, t, (8.8 * k, 16.8, z), (1.2, 5 if z < -5 else 4, 1.2), log, name='post', edge=0)
        block(m, t, (8.8 * k, 20, -5.6), (.6, .6, 10.8), ROPE, name='rope', edge=0)
        block(m, t, (8.8 * k, 18.4, -5.6), (.6, .6, 10.8), ROPE, name='rope', edge=0)
    block(m, t, (0, 20.8, -11), (19, .8, .8), log, name='rail', edge=0)
    m.plane(t, (-8, 17.6, -11), (16, 3), lattice(rng, 16, 3, ROPE), name='net')
    # Ropes over the shell hold everything down.
    for z in (-8, 8):
        block(m, t, (0, 3.6, z), (24.8, 6.8, .9), ROPE, name='rope', edge=0)
        block(m, t, (0, 9.6, z), (20.8, 4.8, .9), ROPE, name='rope', edge=0)
    for x, z in ((0, -7.4), (-5, -2.6), (5, -2.6)):
        block(m, t, (x, 17.6, z), (4.4, .8, 3.6), M('#b7352f', 'cloth') if x else M('#2f7f86', 'cloth'), name='cushion', edge=0)
    block(m, t, (8.8, 21.8, -11), (.8, 5, .8), log, name='post', edge=0)
    block(m, t, (8.8, 26.4, -12.6), (.8, .8, 4), log, name='post', edge=0)
    lantern(m, t, (8.8, 26.4, -14), DARKIRON, '#ffc861', 1, (3, 4, 3), 12, name='raft_lantern')
    tassel(m, t, (-8.8, 20.6, -11.6), 'raft_tassel', M('#b7352f', 'cloth'), GOLD, 4)
    c = m.bone('tack_chest', (0, 16, 7), 'body')
    coffer(m, c, (-5.4, 15.8, 6.4), (7, 4.6, 4.6), M('#8a5a35', 'plank'), DARKIRON)
    block(m, c, (6.6, 15.8, 8), (3.4, 4, 3.4), M('#9c6b3e', 'plank'), name='barrel')
    for y in (16.4, 18.8):
        block(m, c, (6.6, y, 8), (3.8, .6, 3.8), DARKIRON, name='hoop', edge=0)
    seats(m, (0, 18.6, -7), (-5, 18.6, -2.4), (5, 18.6, -2.4))


def glider(m):
    """A low saddle of sea leather and shell on the manta, with a bar across its horns to hold on to."""
    hide, cloth, trim = M('#8f5a3a', 'cloth'), M('#e0a13c', 'cloth'), M(gradient('#b98d5a', '#e2c08c', '#f7e6c4'), 'shell')
    t = m.bone('tack_saddle', (0, 7, 0), 'body')
    # A cloth over the back, then the girth that holds it.
    block(m, t, (0, 6.9, 1), (10.6, .9, 11), cloth, name='cloth')
    for k, _ in BOTH:
        block(m, t, (5.2 * k, 4.2, 1), (.6, 3.2, 11), cloth, name='cloth')
        for z in (-3, 1, 5):
            block(m, t, (5.5 * k, 3.4, z), (.4, 1.6, 1.6), trim, name='tassel', edge=0)
    for z in (-2.4, 4.4):
        block(m, t, (0, 2.6, z), (11, .6, 1.4), hide, name='girth', edge=0)
        for k, _ in BOTH:
            block(m, t, (5.5 * k, 2.6, z), (.6, 5, 1.4), hide, name='girth', edge=0)
    block(m, t, (0, 7.7, 1.4), (6.4, 1.4, 7), hide, name='seat')
    block(m, t, (0, 8.6, 5.2), (7, 3, 1.6), hide, rot=(-18, 0, 0), name='cantle')
    # A fan of shell behind the rider.
    for i, (h, turn) in enumerate(((3.4, 52), (4.4, 27), (5, 0), (4.4, -27), (3.4, -52))):
        block(m, t, (0, 10.4, 6.2 + i % 2 * .3), (2.4, h, .7), M('#e7a88f', 'shell') if i % 2 else trim, rot=(-18, 0, turn), origin=(0, 9.8, 6.2), name='fan', edge=0)
    block(m, t, (0, 8, -2.6), (3.4, 2.4, 1.6), hide, rot=(16, 0, 0), name='pommel')
    block(m, t, (0, 9.8, -3), (1.2, 1.2, 1.2), trim, name='pearl', edge=0)
    # Reins run from the pommel to a bar between the horns.
    block(m, t, (0, 5.8, -12.6), (12, 1, 1), M('#7a5535', 'bark'), name='bar', edge=0)
    for k, _ in BOTH:
        block(m, t, (4 * k, 3.4, -12.6), (2.4, 2.4, 1.2), hide, name='cuff', edge=0)
        block(m, t, (2.2 * k, 7.4, -7.4), (.5, .5, 10.6), ROPE, rot=(-12, -18 * k, 0), name='rein', edge=0)
        block(m, t, (6.2 * k, 5.4, -12.6), (.9, 1.8, 1.8), GOLD, name='knob', edge=0)
    seats(m, (0, 9.4, 1))
