"""Mounts. The driver sits over the middle of the hidden body, so every animal is built around that spot.

Tack hangs on bones of its own, which idle keeps shrunk away. The clips `saddle` and `chest` bring it out."""
from kit import *
from coat import hide, hoof, lay, pelt, shade, strand, tones, tufts, tusk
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
def trunk(m, links, mat, kind='hide', tip=None):
    """Four plain blocks, each hanging from the last, so a swing travels down them."""
    last = 'hi_head'
    for i, (pivot, size) in enumerate(links):
        n = m.bone(f'trunk{i}', pivot, last)
        w, h, d = size
        b = hide(m.rng, mat, w, h, d, kind, .80 - i * .05, .44 - i * .03, round_=.2)
        # Creases run across the front and fade on the sides.
        for y in range(2, b.h - 1, 3):
            for view, p in ((b.front, .8), (b.right, .45), (b.left, .45)):
                at = m.rng.random(view.shape[1]) < p
                view[y, at] = shade(view[y][at][None], mat, -1)[0]
        if tip is not None and i == len(links) - 1:
            b.side[-2:, :, :3] = tip.ramp[2]
            b.side[-1, m.rng.random(b.side.shape[1]) < .5, :3] = tip.ramp[1]
            b.bottom[..., :3] = tip.ramp[1]
            b.bottom[1:3, 1:-1:2, :3] = tip.ramp[0]
        x, y, z = pivot
        m.cube(n, (x - w / 2, y - h + 1, z - d / 2), size, b, name='trunk')
        last = n
    return last


def pillar(m, side, x, z, size, mat, nail, kind='hide', parent='root'):
    """One block for a leg, with its toenails painted on."""
    w, h, d = size
    leg = m.bone('leg_' + side, (x, h - 2, z), parent)
    b = hide(m.rng, mat, w, h, d, kind, .64, .36)
    hoof(b, nail, 1, 3)
    return m.cube(leg, (x - w / 2, 0, z - d / 2), size, b, name='leg')


def gaze(view, y, art, colors, margin=0):
    """The same eye on both edges of a face, mirrored."""
    rows = art.strip().split('\n')
    w = len(rows[0].strip())
    stamp(view, art, colors, margin, y)
    stamp(view, art, colors, view.shape[1] - margin - w, y, flip=True)


def elephant(m, skin, pale, moss, bloom, cloth, trim, motif):
    rng = m.rng
    frame(m, 'giant', (42, 56), ('body', (0, 30, 8), 'root'), ('hi_head', (0, 43, -12), 'body'), ('jaw', (0, 34, -20), 'hi_head'))
    m.steed = dict(walk=1.8, run=1.1, swing=24, reach=34, knee=14, hip=20)
    seats(m, (0, 50, 0), (0, 54, 13), (0, 54, 25))
    body = hide(rng, skin, 26, 28, 43, folds=(('right', .82, .42, 4, 12), ('left', .18, .42, 4, 12), ('right', .2, .46, 4, 12), ('left', .8, .46, 4, 12), ('back', .5, .3, 4, 11)), spine=.2)
    m.cube('body', (-13, 20, -13.5), (26, 28, 43), body, name='body')
    nails = (skin.ramp[0], pale.ramp[2], pale.ramp[4])
    for side, x, z in (('rf', 7.4, -7.5), ('lf', -7.4, -7.5), ('rb', 7.4, 23.5), ('lb', -7.4, 23.5)):
        pillar(m, side, x, z, (10, 22, 10), skin, nails)
    head = hide(rng, skin, 18, 20, 16, top=.84, low=.4, folds=(('right', .4, .5, 3, 7), ('left', .6, .5, 3, 7)))
    ink = dict(k=PUPIL, w='#f7efe0', d=skin.ramp[0], l=skin.ramp[-1], p=pale.ramp[2])
    gaze(head.front, 6, '.lll\nddd.\nwkd.\nkkd.\n.dd.\n....\npp..\n.p..', ink)
    stamp(head.right, 'd\nw\nk', ink, 15, 7)
    stamp(head.left, 'd\nw\nk', ink, 0, 7)
    m.cube('hi_head', (-9, 33, -29), (18, 20, 16), head, name='head')
    for k, s in BOTH:
        # A broad ear with a lobe. Thin skin shows pink inside it.
        n = m.bone('ear_' + s, (8.5 * k, 46, -17), 'hi_head', (0, -20 * k, -4 * k))
        for w, hh, y, out in ((16, 18, 35, 0), (9, 4, 31, 1)):
            e = hide(rng, skin, w, hh, 2, top=.86, low=.4)
            inner = e.front
            yy, xx = np.mgrid[:hh, :w]
            near = xx if k > 0 else w - 1 - xx
            field = noise(rng, hh, w, 2.4, 2)
            pink = (near > 1 + field * 2) & (near < w - 2 - (field > .6)) & (yy > 2 + field * 2) & (yy < hh - 2 + (w < 10) - (field > .55))
            if w < 10:
                pink = (xx > 1) & (xx < w - 2) & (yy < 2)
            inner[pink, :3] = pale.ramp[np.clip((3.4 - yy / hh * 2.2 + field).astype(int), 1, 4)][pink]
            m.cube(n, (8.5 * k + out if k > 0 else -8.5 - out - w, y, -18), (w, hh, 2), e, name='ear')
        at = (6.6 * k, 36.5, -27)
        m.cube('hi_head', (at[0] - 1.5, 35, -40), (3, 3, 13), tusk(rng, IVORY, 3, 3, 13), rot=(14, -9 * k, 0), origin=at, name='tusk')
    j = hide(rng, skin, 8, 4, 9, top=.5, low=.3)
    j.front[1:3, 1:-1, :3] = pale.ramp[2]
    m.cube('jaw', (-4, 30, -28), (8, 4, 9), j, name='jaw')
    trunk(m, (((0, 47, -30.5), (9, 12, 8)), ((0, 36.6, -31), (8, 11, 7)), ((0, 27, -31.4), (7, 10, 6)), ((0, 18.2, -31.8), (6, 10, 5))), skin, tip=pale)
    m.loose('tail', (0, 42, 29), 'body', (5, 0, 8), rot=(-12, 0, 0))
    block(m, 'tail', (0, 26, 30), (2, 17, 1), skin, art=hide(rng, skin, 2, 17, 1, top=.6, low=.2), name='tail')
    card(m, 'tail', (0, 27.5, 30), strand(rng, M(gradient('#1f191b', '#2c2425', '#3a302e', '#4a3e39'), 'fur'), 4, 6, 2), 0, hang=True, name='tuft')
    if moss is not None:
        # An old animal that stands still long enough to be gardened on.
        m.cube('body', (-13, 20, -13.5), (26, 28, 43), pelt(rng, moss, 26, 28, 43, 9, 6, 'down', tooth=4), inflate=.3, name='moss')
        m.cube('hi_head', (-9, 33, -29), (18, 20, 16), pelt(rng, moss, 18, 20, 16, 4, 3, 'down', tooth=3), inflate=.3, name='moss')
        for bone, at, kind in (('body', (-7, 48.2, 26), 'orchid'), ('body', (8, 48.2, 25), 'bell'), ('hi_head', (5, 53.2, -19), 'orchid'), ('hi_head', (-4.6, 53.2, -25), 'daisy')):
            flower(m, bone, at, kind, '#fff3e6' if kind == 'daisy' else bloom)
        for bone, at, yaw in (('body', (9, 48.2, -9), 45), ('body', (-9, 48.2, 4), 30), ('hi_head', (-5, 53.2, -17), 20)):
            tuft(m, bone, at, LEAF, 7, 5, yaw)
        vines(m, 'body', moss, [(13.6, 41, 2, 90), (-13.6, 41, 16, 90)], 11, 4)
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
TURF = M(gradient('#33491f', '#44602a', '#587835', '#6f9142', '#88a853'), 'moss')


@mob('Verdant Elephant', spawn=None)
def _(m):
    elephant(m, M(gradient('#544c55', '#685f66', '#7d7377', '#93888a', '#aa9f9d')), M(gradient('#8a5f62', '#ab7c79', '#c99a92', '#e0b9ab', '#f2d6c6')),
             TURF, '#f08bb4', SCARLETS, SAFFRON, TEALS)


@mob('verdant_elephant__ivory', spawn=None)
def _(m):
    elephant(m, M(gradient('#a1897f', '#bba396', '#d2bdae', '#e6d5c5', '#f6eadb')), M(gradient('#a56f6c', '#c58f86', '#dcae9f', '#edcbba', '#f8e0d0')),
             None, None, TEALS, SAFFRON, SCARLETS)


def mammoth(m, coat, under, tip, skin, felt, trim, motif, snow=True):
    rng = m.rng
    frame(m, 'giant', (44, 60), ('body', (0, 30, 6), 'root'), ('hi_head', (0, 46, -14), 'body'), ('jaw', (0, 36, -21), 'hi_head'))
    m.steed = dict(walk=1.8, run=1.15, swing=23, reach=32, knee=14, hip=19)
    seats(m, (0, 54, 0), (0, 51, 13), (0, 49, 25))
    nails = (under.ramp[0], skin.ramp[2], skin.ramp[4])
    for side, x, z in (('rf', 7.6, -8), ('lf', -7.6, -8), ('rb', 7.4, 21), ('lb', -7.4, 21)):
        pillar(m, side, x, z, (10, 21, 10), under, nails, 'fur')
    # High shoulders, then the long slope of the back. A dark skirt hangs out from under a lighter mantle.
    for at, size, cape in (((-13, 20, -15), (26, 32, 18), 19), ((-12.5, 20, 2.6), (25, 27, 25), 14)):
        w, h, d = size
        m.cube('body', at, size, hide(rng, under, w, h, d, 'fur', .5, .2), name='body')
        m.cube('body', (at[0], at[1] - 7, at[2]), (w, 24, d), pelt(rng, under, w, 24, d, 24, 7, cap=False, top=.8, low=.12, tooth=3), inflate=.3, name='skirt')
        m.cube('body', at, size, pelt(rng, coat, w, h, d, cape, 6, tip=tip, tooth=3), inflate=.6, name='mantle')
    head = hide(rng, under, 19, 20, 16, 'fur', .7, .3)
    ink = dict(k=PUPIL, w='#f3e6cf', d=under.ramp[0], s=skin.ramp[3], t=skin.ramp[2])
    gaze(head.front, 9, '.dd.\nwkd.\nkkd.\n.ss.\n.tt.', ink)
    stamp(head.right, 'w\nk', ink, 15, 10)
    stamp(head.left, 'w\nk', ink, 0, 10)
    m.cube('hi_head', (-9.5, 36, -31), (19, 20, 16), head, name='head')
    hair = pelt(rng, coat, 19, 20, 16, 9, 4, tip=tip, tooth=3)
    for x in (*range(0, 5), *range(14, 19)):   # parted over the eyes
        hair.front[7 + (x % 2):, x] = 0
    m.cube('hi_head', (-9.5, 36, -31), (19, 20, 16), hair, inflate=.5, name='hair')
    m.cube('hi_head', (-6.5, 49, -28), (13, 11, 12), pelt(rng, coat, 13, 11, 12, 11, 4, tooth=3), inflate=.2, name='topknot')
    for k, s in BOTH:
        n = m.bone('ear_' + s, (9.5 * k, 50, -18), 'hi_head', (0, -24 * k, -12 * k))
        block(m, n, (13 * k, 42, -18), (7, 9, 2), coat, art=hide(rng, coat, 7, 9, 2, 'fur', .7, .2), name='ear')
        # Each tusk is two blocks: out from the cheek, then straight up.
        at = (7 * k, 39, -28)
        turn = dict(rot=(-16, -13 * k, 0), origin=at, name='tusk')
        m.cube('hi_head', (at[0] - 2, 37, -45), (4, 4, 17), tusk(rng, IVORY, 4, 4, 17), **turn)
        m.cube('hi_head', (at[0] - 1.5, 41, -44.5), (3, 10, 3), upright(rng, 3, 10, 3), **turn)
    m.cube('jaw', (-4.5, 32.5, -30), (9, 4, 10), hide(rng, under, 9, 4, 10, 'fur', .5, .2), name='jaw')
    card(m, 'jaw', (0, 33.6, -27), strand(rng, coat, 9, 9, 4, tip=tip), 0, hang=True, name='beard')
    trunk(m, (((0, 48, -32), (10, 13, 8)), ((0, 37, -32.5), (8, 11, 7)), ((0, 27.4, -33), (7, 10, 6)), ((0, 18.6, -33.4), (6, 10, 5))), under, 'fur', tip=skin)
    m.cube('trunk0', (-5, 36, -36), (10, 13, 8), pelt(rng, coat, 10, 13, 8, 7, 3, tip=tip), inflate=.25, name='hair')
    m.loose('tail', (0, 40, 27), 'body', (5, 0, 8), rot=(-12, 0, 0))
    card(m, 'tail', (0, 41, 28.4), strand(rng, under, 5, 16, 3), 45, hang=True, cross=True, name='tuft')
    if snow:
        for bone, at, size in (('body', (-12.5, 20, 2.6), (25, 27, 25)), ('body', (-13, 20, -15), (26, 32, 18)), ('hi_head', (-6.5, 49, -28), (13, 11, 12))):
            s = pelt(rng, SNOW, *size, 3, 3, 'down', .95, .5, tooth=4)
            bare = noise(rng, s.d, s.w, 6, 6) > .64
            s.top[bare] = 0
            m.cube(bone, at, size, s, inflate=.8, name='snow')
    longsaddle(m, felt, trim, motif)
    return m


def upright(rng, w, h, d):
    """The risen half of a tusk: it goes on getting paler toward the point."""
    b = tusk(rng, IVORY, w, h, d, 'y')
    b.side[-3:, :, :3] = IVORY.ramp[-2]
    b.side[:2, :, :3] = IVORY.ramp[-1]
    return b


def longsaddle(m, felt, trim, motif):
    """Felt, fur and carved prows, stepped to follow the sloping back."""
    rng = m.rng
    t = m.bone('tack_saddle', (0, 48, 8), 'body')
    m.cube(t, (-13.5, 36, -7), (27, 17, 12), woven(rng, 27, 17, 12, felt, trim, motif, 2), inflate=.5, name='cloth')
    m.cube(t, (-13, 30.4, 5.4), (26, 17, 24), woven(rng, 26, 17, 24, felt, trim, motif, 3), inflate=.8, name='cloth')
    wood, fur = M('#8a5a35', 'plank'), M('#d9d0c2', 'fur')
    for y, z in ((54, 0), (51, 13), (49, 25)):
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
    mammoth(m, M(gradient('#5c2f22', '#7a4029', '#995332', '#b86b3e', '#d4884e'), 'fur'), M(gradient('#2f1c1f', '#422727', '#57332d', '#6c4133', '#82513b'), 'fur'), M('#c98a50', 'fur'),
            M(gradient('#5c4443', '#7b5f5a', '#9a7c72', '#b8998b', '#d3b8a6')), M('#3d6285', 'cloth'), M('#e6dcc6', 'cloth'), M('#c4473c', 'cloth'))


@mob('woolly_mammoth__cinder', spawn=None)
def _(m):
    mammoth(m, M(gradient('#2b2833', '#3c3843', '#504a53', '#675f64', '#817775'), 'fur'), M(gradient('#17151d', '#221f28', '#302b34', '#403942', '#524950'), 'fur'), M('#8f8580', 'fur'),
            M(gradient('#3d3538', '#564a4c', '#706161', '#8b7a76', '#a6948c')), M('#8f3c34', 'cloth'), M('#e6dcc6', 'cloth'), M('#3d6285', 'cloth'))


# ---------------------------------------------------------------- the boar
def comb(rng, mat, tip, w, h, d):
    """Bristles as clean teeth, dark with lit ends."""
    b = Box(w, h, d)
    n = b.side.shape[1]
    reach = np.array([h - (i % 3) * 2 - int(rng.integers(0, 2)) for i in range(n)])
    y = (h - 1 - np.arange(h))[:, None]
    b.side[:] = lay(mat, np.clip(.75 - y / h * .5 + tones(rng, 'shag', h, n) * .6, 0, .999))
    ends = y >= reach - 2
    b.side[ends, :3] = tip.ramp[-2]
    b.side[y >= reach] = 0
    return b


def ridge(m, parent, places, mat, tip, first=0):
    """Bristles that lie back until the animal loses its temper. places: (y, z, width, height, depth)."""
    for i, (y, z, w, h, d) in enumerate(places):
        n = m.bone(f'ridge{i + first}' if parent != 'hi_head' else f'crest{i}', (0, y, z), parent, (36, 0, 0))
        m.cube(n, (-w / 2, y - 1, z - d / 2), (w, h, d), comb(m.rng, mat, tip, w, h, d), name='bristle')


def warboar(m, coat, mane, tip, cheek, cloth, trim, iris='#f2b441'):
    rng = m.rng
    frame(m, 'boar', (22, 32), ('body', (0, 15, 2), 'root'), ('hi_head', (0, 19, -14), 'body', (-12, 0, 0)), ('jaw', (0, 13, -22), 'hi_head'))
    m.steed = dict(walk=.8, run=.46, swing=32, reach=46, knee=12, hip=10)
    seats(m, (0, 24, 0))
    # All shoulder. The back drops away behind the hump.
    back = hide(rng, coat, 15, 13, 19, folds=(('right', .25, .4, 3, 7), ('left', .75, .4, 3, 7)), spine=.3)
    m.cube('body', (-7.5, 9, -1), (15, 13, 19), back, name='body')
    hump = hide(rng, coat, 18, 18, 16, folds=(('right', .5, .45, 3, 9), ('left', .5, .45, 3, 9)), spine=.3)
    for view, x in ((hump.right, 4), (hump.left, 8)):   # old claw marks
        stamp(view, '..s..s\n.s..s.\n.s..s.\ns..s..', dict(s=cheek.ramp[-1]), x, 9)
    m.cube('body', (-9, 9, -16), (18, 18, 16), hump, name='body')
    m.cube('body', (-9, 9, -16), (18, 18, 16), pelt(rng, mane, 18, 18, 16, 6, 4, top=.8, low=.2), inflate=.35, name='mane')
    horn = ('#1f1a1d', '#3a3133', '#5a4d49')
    for side, x, z, size in (('rf', 5.4, -10, (6, 12, 6)), ('lf', -5.4, -10, (6, 12, 6)), ('rb', 4.6, 13, (5, 11, 6)), ('lb', -4.6, 13, (5, 11, 6))):
        pillar(m, side, x, z, size, coat, horn)
    head = hide(rng, coat, 12, 12, 12, top=.8, low=.4, folds=(('right', .5, .5, 3, 6), ('left', .5, .5, 3, 6)))
    ink = dict(k=PUPIL, i=iris, d=mane.ramp[0], w='#fbf0d8')
    gaze(head.front, 2, 'dd..\n.dd.\nwik.', ink, 0)
    stamp(head.right, 'dd\n.w', ink, 10, 3)
    stamp(head.left, 'dd\nw.', ink, 0, 3)
    m.cube('hi_head', (-6, 12, -27), (12, 12, 12), head, name='head')
    snout = hide(rng, cheek, 8, 7, 9, top=.84, low=.35)
    for y in (1, 3):   # wrinkled bridge
        for view in (snout.right, snout.left):
            view[y, 3:7] = shade(view[y, 3:7], cheek, -1)
        snout.top[y * 2, 1:-1] = shade(snout.top[y * 2, 1:-1], cheek, -2)
    m.cube('hi_head', (-4, 12, -36), (8, 7, 9), snout, name='snout')
    nose = hide(rng, SNOUT, 8, 6, 2, top=.8, low=.4)
    stamp(nose.front, '........\n........\n.nn..nn.\n.nn..nn.', dict(n='#4a2329'))
    m.cube('hi_head', (-4, 12.6, -37.4), (8, 6, 2), nose, inflate=.2, name='nose')
    j = hide(rng, coat, 6, 3, 13, top=.5, low=.25)
    m.cube('jaw', (-3, 9.4, -35), (6, 3, 13), j, name='jaw')
    for k, s in BOTH:
        n = m.loose('ear_' + s, (5.4 * k, 22, -19), 'hi_head', (6, 0, 7 * k), beats=2, phase=.2 * k, rot=(0, 0, -30 * k))
        e = hide(rng, coat, 7, 5, 1, top=.7, low=.3)
        e.front[1:4, 1:6, :3] = cheek.ramp[2]
        e.front[1, 1:6, :3] = cheek.ramp[1]
        if k < 0:   # a bite out of one ear
            e.front[3:, 0:2], e.back[3:, -2:] = 0, 0
        m.cube(n, (5.4 if k > 0 else -12.4, 19, -19.5), (7, 5, 1), e, name='ear')
        at = (4.6 * k, 12, -33)
        turn = dict(rot=(8, 0, -14 * k), origin=at, name='tusk')
        m.cube('jaw', (at[0] - 1.5, 10.6, -34.5), (3, 3, 3), tusk(rng, IVORY, 3, 3, 3, 'y'), **turn)
        m.cube('jaw', (at[0] - 1, 13, -34), (2, 8 if k > 0 else 5, 2), upright(rng, 2, 8 if k > 0 else 5, 2), **turn)
    block(m, 'jaw', (-5, 14, -33), (2.8, 1.4, 2.8), BRASS, rot=(8, 0, 14), origin=(-4.6, 12, -33), name='ring', edge=0)
    ridge(m, 'body', ((27, -13, 4, 9, 5), (27, -8, 4, 10, 5), (26.6, -3, 4, 8, 5), (21.6, 4, 3, 6, 5), (21.6, 10, 3, 5, 5)), mane, tip)
    ridge(m, 'hi_head', ((23.4, -22, 4, 6, 4), (23.8, -17.4, 4, 8, 4)), mane, tip)
    m.loose('tail', (0, 19, 17.4), 'body', (8, 0, 18), beats=2, rot=(-18, 0, 0))
    m.cube('tail', (-.5, 12, 17.4), (1, 8, 1), hide(rng, coat, 1, 8, 1, top=.6, low=.3), name='tail')
    card(m, 'tail', (0, 13, 17.9), strand(rng, mane, 3, 5, 2, tip=tip), 0, hang=True, name='tuft')
    t = m.bone('tack_saddle', (0, 20, 2), 'body')
    m.cube(t, (-8.5, 11, -4), (17, 12, 14), woven(rng, 17, 12, 14, cloth, trim, trim, 2), inflate=.6, name='cloth')
    saddle(m, t, 24.6, 2, LEATHER, IRON, (10, 11), horn=False, cantle=6)
    for k, _ in BOTH:
        block(m, t, (9.4 * k, 15, -9), (1, 7, 9), LEATHER, name='plate')
        for z in (-12, -9, -6):
            block(m, t, (10 * k, 18, z), (.8, 1.4, 1.4), IRON, name='stud', edge=0)
    stirrups(m, t, 9.8, 19, 0, DARKLEATHER, IRON, 7)
    brow = m.bone('tack_saddle_brow', (0, 23, -27), 'hi_head')
    plate = box(rng, IRON, 6, 9, 1)
    stamp(plate.front, 'd....d\n......\n..cc..\n.cccc.\n..cc..\n..cc..', dict(d=IRON.ramp[0], c=cloth.ramp[-2]))
    block(m, brow, (0, 15.6, -27.5), (6, 9, 1), IRON, art=plate, name='plate')
    block(m, brow, (0, 24, -24), (10, 1, 7), IRON, name='plate', edge=0)
    chain(m, brow, (0, 22.4, -27.6), ((6, 2, 30, 0),), DARKIRON, name='spike')
    return m


SNOUT = M(gradient('#8a4448', '#a85a58', '#c4756b', '#dc9583', '#eeb6a0'))


@mob('Bristleback Warboar', spawn=None)
def _(m):
    warboar(m, M(gradient('#5e3527', '#784631', '#935a3d', '#ae724c', '#c98d60')), M(gradient('#231b23', '#32272d', '#443539', '#5a4744', '#735d53'), 'fur'), M('#d9763a', 'fur'),
            M(gradient('#7c5144', '#9a6a57', '#b7866d', '#d1a487', '#e6c2a4')), M('#8f2f2c', 'cloth'), M('#d7a54a', 'cloth'))


@mob('bristleback_warboar__ashen', spawn=None)
def _(m):
    warboar(m, M(gradient('#67636a', '#807b7d', '#9a948f', '#b4ada3', '#cec7b9')), M(gradient('#33303a', '#45414a', '#5b555b', '#746c6c', '#8e857f'), 'fur'), M('#efe4cc', 'fur'),
            M(gradient('#8a6d69', '#a78880', '#c2a498', '#dabfb0', '#eed8c8')), M('#3a5a3c', 'cloth'), M('#d7a54a', 'cloth'), '#8fc7e0')


@mob('bristleback_warboar__cinder', spawn=None)
def _(m):
    warboar(m, M(gradient('#262029', '#352d36', '#473c44', '#5b4d52', '#726162')), M(gradient('#4a1a1a', '#6b261f', '#8f3524', '#b34a2b', '#d56a35'), 'fur'), M('#ffb04e', 'fur'),
            M(gradient('#4d3538', '#674748', '#835c58', '#9f756b', '#b99180')), M('#4b3a6b', 'cloth'), M('#d7a54a', 'cloth'), '#ff7a3a')


# ---------------------------------------------------------------- the running bird
def quills(rng, plume, flash, pale, w, h, n, notch=2):
    """A spread of broad feathers on one card: dark gaps, a pale band, coloured ends. The tips are at the top."""
    art = lay(plume, np.clip(.35 + .5 * (np.arange(h) / h)[:, None] + tones(rng, 'down', h, w), 0, .999))
    each = w / n
    for x in range(w):
        i, part = int(x / each), (x % each) / each
        drop = round(abs(i - (n - 1) / 2) * notch) + (1 if part < .2 or part > .75 else 0)
        art[:drop, x] = 0
        art[drop:drop + 3, x, :3] = flash.ramp[min(len(flash.ramp) - 1, 2 + (part > .3))]
        art[drop + 3:drop + 4, x, :3] = pale.ramp[-1]
        if part < 1 / each and i:
            art[drop + 1:, x] = shade(art[drop + 1:, x][None], plume, -2)[0]
    return art


def sandrunner(m, plume, pale, skin, flash, beak, legs_, rug, trim, motif):
    rng = m.rng
    frame(m, 'runner', (20, 46), ('body', (0, 20, 1), 'root'), ('neck', (0, 25, -6.4), 'body', (-20, 0, 0)), ('hi_head', (0, 41, -7.5), 'neck', (20, 0, 0)), ('jaw', (0, 39.6, -13), 'hi_head'))
    m.steed = dict(walk=.8, run=.42, swing=30, reach=46, hip=17)
    seats(m, (0, 25, 0))
    body = hide(rng, plume, 12, 11, 17, 'down', spine=.2)
    for view in (body.right, body.front, body.left, body.back):   # a pale underside, climbing at the chest
        hem = tufts(rng, view.shape[1], 8 if view is body.front else 4, 2)
        low = (view.shape[0] - 1 - np.arange(view.shape[0]))[:, None] < hem
        view[low] = lay(pale, np.clip(.75 + tones(rng, 'down', *view.shape[:2]), 0, .999))[low]
    body.bottom[:] = lay(pale, np.full(body.bottom.shape[:2], .3))
    m.cube('body', (-6, 14, -8), (12, 11, 17), body, name='body')
    for k, s in BOTH:
        leg = m.bone('leg_' + s, (3.4 * k, 17, 1), 'root', (-14, 0, 0))
        m.cube(leg, (3.4 * k - 2.5, 10, -2), (5, 7, 6), hide(rng, plume, 5, 7, 6, 'down', .7, .3), name='thigh')
        shin = m.bone('shin_' + s, (3.4 * k, 11, 1), leg, (14, 0, 0))
        shank = hide(rng, legs_, 2, 11, 2, 'bone', .8, .3)
        shank.side[2::3] = shade(shank.side[2::3], legs_, -1)
        m.cube(shin, (3.4 * k - 1, 0, 0), (2, 11, 2), shank, name='shank')
        toes = m.bone('toes_' + s, (3.4 * k, 0, 1), shin)
        foot = np.zeros((7, 5, 4), np.uint8)
        stamp(foot, 'c.c.c\nl.l.l\nl.l.l\nl.l.l\nlllll\n.lll.\n..l..', dict(c='#2e2529', l=legs_.ramp[2]))
        m.plane(toes, (3.4 * k - 2.5, .06, -4), (5, 7), foot, axis='y', name='toes')
        m.plane(toes, (3.4 * k - 2.5, .9, -4), (5, 7), foot, axis='y', name='toes')
        # Small wings, useless for flight and good for balance.
        w = m.loose('wing_' + s, (6 * k, 24, -5), 'body', (2, 3 * k, 5 * k), beats=2, phase=.1, rot=(0, 0, 4 * k), walk=2)
        b = hide(rng, plume, 1, 9, 13, 'down', .9, .4)
        for view in (b.right, b.left):
            aft = np.arange(13) if view is b.left else np.arange(13)[::-1]   # 0 at the front
            hem = 5 + aft // 3
            y = np.arange(9)[:, None]
            view[(y >= hem - 3) & (y < hem - 2), :3] = pale.ramp[-1]
            view[y >= hem - 2, :3] = flash.ramp[2]
            view[(y >= hem - 2) & (aft[None] % 3 == 2), :3] = flash.ramp[1]
            view[y >= hem] = 0
        b.front[6:], b.bottom[:] = 0, 0
        m.cube(w, (6 if k > 0 else -7, 15.6, -5.5), (1, 9, 13), b, name='wing')
    neck = hide(rng, skin, 5, 17, 5, 'down', .85, .5)
    for y, c in ((5, flash.ramp[2]), (6, flash.ramp[1]), (9, flash.ramp[2])):
        on = rng.random(20) < .9
        neck.side[y, on, :3] = c
    m.cube('neck', (-2.5, 24, -9.6), (5, 17, 5), neck, name='neck')
    m.cube('neck', (-3.5, 20, -10.6), (7, 9, 7), pelt(rng, pale, 7, 9, 7, 8, 3, 'down', .95, .45), inflate=.2, name='ruff')
    head = hide(rng, skin, 7, 7, 8, 'down', .85, .5)
    head.top[:, :, :3] = lay(plume, np.clip(.8 + tones(rng, 'down', 8, 7), 0, .999))[..., :3]
    head.side[0] = lay(plume, np.clip(.7 + tones(rng, 'down', 1, 30), 0, .999))[0]
    ink = dict(k=PUPIL, w='#fff6e2', i=IRIS.ramp[2], d=skin.ramp[0])
    stamp(head.right, 'ddd\niwk\nikk\n.d.', ink, 5, 1)
    stamp(head.left, 'ddd\nkwi\nkki\n.d.', ink, 0, 1)
    m.cube('hi_head', (-3.5, 38, -13.5), (7, 7, 8), head, name='head')
    # A bill that could open a coconut.
    bill = hide(rng, beak, 5, 5, 6, 'bone', .9, .35)
    for view, x in ((bill.right, 4), (bill.left, 1)):
        view[1, x, :3] = beak.ramp[0]
    m.cube('hi_head', (-2.5, 39.6, -19.5), (5, 5, 6), bill, name='beak')
    m.cube('hi_head', (-1.5, 37.6, -20), (3, 4, 2), hide(rng, beak, 3, 4, 2, 'bone', .5, .1), name='hook')
    m.cube('jaw', (-2, 38.2, -17.5), (4, 1, 5), hide(rng, beak, 4, 1, 5, 'bone', .4, .3), name='jaw')
    for i, (z, long, lean) in enumerate(((-11.5, 8, 12), (-9.5, 9, 34), (-7.5, 8, 58))):
        n = m.loose(f'crest{i}', (0, 44.6, z), 'hi_head', (6, 0, 2), beats=1, phase=i * .06, rot=(lean, 0, 0))
        m.plane(n, (0, 44, z - 1.5), (3, long), quills(rng, flash, beak, pale, 3, long, 1), axis='x', name='crest')
    # A fan for a rudder.
    m.loose('tail', (0, 24, 8), 'body', (3, 0, 2), beats=1, rot=(50, 0, 0))
    m.plane('tail', (-7.5, 23, 8), (15, 14), quills(rng, plume, flash, pale, 15, 14, 5), name='fan')
    m.plane('tail', (-4.5, 23, 7.2), (9, 9), quills(rng, pale, flash, plume, 9, 9, 3), name='fan')
    t = m.bone('tack_saddle', (0, 22, 0), 'body')
    m.cube(t, (-6.5, 15, -5.5), (13, 10, 11), woven(rng, 13, 10, 11, rug, trim, motif, 2), inflate=.8, name='cloth')
    saddle(m, t, 26.6, .4, LEATHER, BRASS, (8, 9), cantle=4)
    block(m, t, (0, 25, 7), (11, 3, 3), motif, name='bedroll')
    for x in (-4, 4):
        block(m, t, (x, 24.8, 7), (1, 3.5, 3.5), DARKLEATHER, name='strap', edge=0)
    block(m, t, (0, 18, -8.4), (13, 2, 1), DARKLEATHER, name='strap', edge=0)
    stirrups(m, t, 8.4, 19, -2, DARKLEATHER, BRASS, 5)
    for i, x in enumerate((-3.6, 0, 3.6)):
        tassel(m, t, (x, 18.4, -9.2), f'tassel{i}', motif, BRASS, 4)
    brow = m.bone('tack_saddle_brow', (0, 43, -10), 'hi_head')
    for k, _ in BOTH:
        block(m, brow, (3.6 * k, 39, -10.4), (.6, 1, 7), DARKLEATHER, name='strap', edge=0)
        block(m, brow, (2.9 * k, 38.6, -14.6), (.8, 2, 2), BRASS, name='ring', edge=0)
    return m


IRIS = M('#f2a524')


@mob('Sandrunner', spawn=None)
def _(m):
    sandrunner(m, M(gradient('#8f5f3a', '#ad7a45', '#c99655', '#e0b26b', '#f2ce8a')), M(gradient('#c2a077', '#d8bb91', '#ead4ad', '#f6e7c8', '#fff6e2')), M(gradient('#17696c', '#22857f', '#38a093', '#5cbaa6', '#8ad2ba')),
               M(gradient('#a53c28', '#c75031', '#e4693c', '#f68a52')), M(gradient('#6b3f2c', '#96592f', '#c17f38', '#e3a648', '#f8cd6e'), 'bone'), M(gradient('#6e4a42', '#8c6152', '#aa7c66', '#c69a7e')), M('#a5382f', 'cloth'), M('#f0d9a8', 'cloth'), M('#2f7f86', 'cloth'))


@mob('sandrunner__dusk', spawn=None)
def _(m):
    sandrunner(m, M(gradient('#2c2540', '#3d3354', '#524569', '#6b5a80', '#877498')), M(gradient('#776187', '#94799d', '#b295b2', '#ceb4c6', '#e6d2d9')), M(gradient('#8f3140', '#ad4248', '#ca5b55', '#e27b69', '#f5a083')),
               M(gradient('#b5752a', '#d89431', '#f2b441', '#ffd56e')), M(gradient('#2d2730', '#40363e', '#584a50', '#736265', '#917f7c'), 'bone'), M(gradient('#3f313d', '#564552', '#705c67', '#8c7780')), M('#2f7f86', 'cloth'), M('#f0d9a8', 'cloth'), M('#e8663a', 'cloth'))


@mob('sandrunner__blossom', spawn=None)
def _(m):
    sandrunner(m, M(gradient('#c2928b', '#d8ada2', '#eac7ba', '#f6ddd1', '#fff1e8')), M(gradient('#d0b8b4', '#e2cfc9', '#f1e4de', '#fbf3ee', '#ffffff')), M(gradient('#3f6cab', '#5583bf', '#709dd0', '#91b9e0', '#b8d6ef')),
               M(gradient('#a83862', '#c94a75', '#e5658c', '#f78eaa')), M(gradient('#4b4148', '#655860', '#83747a', '#a39396', '#c3b4b2'), 'bone'), M(gradient('#8f5f60', '#ad7a76', '#c99890', '#e2b8ac')), M('#5a3f7a', 'cloth'), M('#f0d9a8', 'cloth'), M('#e0567f', 'cloth'))


# ---------------------------------------------------------------- the ram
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
