"""Rigs for mobs that have no vanilla silhouette: elementals and the life of the open sea."""
from kit import *


def eyes(m, bone, at, size, art, colors, level=12, axis='z', side=-1):
    m.plane(bone, at, size, sprite(art, colors), axis=axis, glow=level, name='eyes')
    m.cubes[-1].faces = (('north',) if side < 0 else ('south',)) if axis == 'z' else (('east',) if side > 0 else ('west',))


# ---------------------------------------------------------------- elementals
def whirl(m, bone, y, size, h, mat, holes=.42, turns=1, glow=0, sag=0):
    """One ring of a funnel. Double-sided walls keep the far side visible through the gaps."""
    m.bone(bone, (0, y, 0), 'body'); m.spin(bone, 'y', turns=turns)
    for i, (axis, at) in enumerate((('z', (-size / 2, y, -size / 2)), ('z', (-size / 2, y, size / 2)), ('x', (-size / 2, y, -size / 2)), ('x', (size / 2, y, -size / 2)))):
        art = mat.paint(m.rng, h, size, True)
        # Streaks lean with the rotation rather than speckling.
        field = noise(m.rng, h, size + h, 1.1, 3.2)
        gap = np.array([[field[j, i + j] for i in range(size)] for j in range(h)]) < holes
        art[gap] = 0
        m.plane(bone, at, (size, h), art, axis=axis, name='whirl', glow=glow)


def elemental(m, core, wind, eye, debris=None, rings=((2, 6, 4, 2), (6, 10, 4, -1), (10, 14, 4, 1)), glow_wind=0, face=None, holes=.42, hands=True, head=None):
    """Floating bust above a funnel. Shares the Breeze's proportions and hover."""
    rng = m.rng
    m.kind = 'elemental'
    m.bone('root', (0, 0, 0)); m.bone('body', (0, 12, 0), 'root'); m.bone('hi_head', (0, 22, 0), 'body')
    m.shadow = (14, 28)
    skull = head or core
    h = box(rng, skull, 8, 8, 8)
    art = face or "........\n........\nkk....kk\n.kk..kk.\n.ew..we.\n........\n..kkkk..\n........"
    stamp(h.front, art, dict(k=skull.ramp[0], e=eye, w=shift(eye, .1)))
    m.cube('hi_head', (-4, 22, -4), (8, 8, 8), h, name='head')
    glow_face(m, 'hi_head', ''.join(c if c in 'ew\n' else '.' for c in art), dict(e=eye, w=shift(eye, .1)), (-4, 22, -4), level=15)
    for y, (w, hh, d) in ((17, (8, 4, 5)), (14, (6, 3, 4)), (12, (4, 2, 3))):
        block(m, 'body', (0, y, 0), (w, hh, d), core, name='chest')
    if hands:
        for s, k in (('r', 1), ('l', -1)):
            m.bone('arm_' + s, (7 * k, 19, 0), 'body')
            block(m, 'arm_' + s, (7 * k, 17.6, 0), (4, 4, 4), core, name='shoulder'); block(m, 'arm_' + s, (8 * k, 10, -1), (4, 5, 4), core, name='hand'); block(m, 'arm_' + s, (7 * k, 8.6, -2), (1, 2, 1), core, name='finger', edge=0); block(m, 'arm_' + s, (9 * k, 8.6, -2), (1, 2, 1), core, name='finger', edge=0)
    for i, (y, size, hh, turns) in enumerate(rings):
        whirl(m, f'whirl{i}', y, size, hh + 1, wind, holes, turns, glow_wind)
    if debris is not None:
        m.bone('debris', (0, 14, 0), 'body'); m.spin('debris', 'y', turns=1)
        for i in range(6):
            a = round(i * 60 / 22.5) * 22.5; y = 6 + (i * 5) % 14; s = 1 + i % 2
            block(m, 'debris', (0, y, -10 - i % 3), (s + 1, s, s + 1), debris, rot=(0, a, 0), origin=(0, y, 0), name='debris')
    return m


def _elemental(m, opt):
    _ = lambda n, l, tr, w=False: m.anim(n, l, m.add_sways(tr, l, w))
    hands = 'arm_r' in m.bones
    arms = lambda b, a: {('arm_r', 'position'): lambda t: (0, a * sin(t + .2), 0), ('arm_l', 'position'): lambda t: (0, a * sin(t + .55), 0),
                         ('arm_r', 'rotation'): lambda t: (b + 4 * sin(t), 0, 4), ('arm_l', 'rotation'): lambda t: (b - 4 * sin(t), 0, -4)} if hands else {}
    _('idle', 4, {('body', 'position'): lambda t: (0, 1.2 * sin(t), 0), ('body', 'rotation'): lambda t: (2 * sin(t), 0, 1.5 * cos(t)), **arms(6, .8)})
    _('walk', 2, {('body', 'position'): lambda t: (0, 1.2 * sin(t), 0), ('body', 'rotation'): lambda t: (-12 + 2 * sin(t), 0, 2 * cos(t)), **arms(-18, 1)}, True)
    m.anims['walk']['step'] = .25
    cast = {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (10, 0, 0)), (.55, (-14, 0, 0)), (1, (0, 0, 0))]), ('body', 'position'): ease([(0, (0, 0, 0)), (.35, (0, 3, 1)), (.55, (0, 0, -2)), (1, (0, 0, 0))])}
    if hands:
        cast |= {('arm_r', 'rotation'): ease([(0, (6, 0, 4)), (.35, (150, 0, 20)), (.55, (78, 0, -6)), (1, (6, 0, 4))]), ('arm_l', 'rotation'): ease([(0, (6, 0, -4)), (.35, (150, 0, -20)), (.55, (78, 0, 6)), (1, (6, 0, -4))])}
    m.anim('attack', .8, cast, False); m.anims['shoot'] = m.anims['attack']
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (16, 0, 8)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('body', 'scale'): ease([(0, (1, 1, 1)), (.2, (1.15, .9, 1.15)), (.85, (.05, .05, .05)), (1, (.02, .02, .02))]), ('body', 'position'): ease([(0, (0, 0, 0)), (.85, (0, -11, 0)), (1, (0, -11, 0))]), ('body', 'rotation'): [(0, (0, 0, 0)), (.25, (0, 80, 0)), (.5, (0, 190, 0)), (.75, (0, 320, 0)), (1, (0, 420, 0))]}, False)


# ---------------------------------------------------------------- jellies
def jelly(m, bell, inner, frill, tentacle, eye=None, glow=6, long=14, size=12, spots=None):
    rng = m.rng
    m.kind = 'jelly'
    m.bone('root', (0, 0, 0)); m.bone('body', (0, 12, 0), 'root'); m.shadow = (10, 14)
    s = size
    b = box(rng, bell, s, 5, s)
    if spots:
        speckle(rng, b.top, [spots], .06, 2); speckle(rng, b.side, [spots], .05)
    m.cube('body', (-s / 2, 11, -s / 2), (s, 5, s), b, name='bell'); block(m, 'body', (0, 16, 0), (s - 4, 3, s - 4), bell, name='bell'); block(m, 'body', (0, 19, 0), (s - 8, 1, s - 8), bell, name='bell')
    block(m, 'body', (0, 10.4, 0), (s - 3, 4, s - 3), inner, glow=glow, name='core')
    shell(m, 'body', (-s / 2, 6, -s / 2), (s, 6, s), frill, 4, 1.8, .2, .4, top=False, name='frill')
    r = s / 2 - 2
    for i, (x, z) in enumerate(((r, 0), (-r, 0), (0, r), (0, -r), (r * .4, r * .4), (-r * .4, -r * .4))):
        n = m.loose(f'arm{i}', (x, 10, z), 'body', (11, 0, 9), beats=2, phase=i * .17, walk=1.5)
        w = 4 if i > 3 else 2
        card(m, n, (x, 10.4, z), hanging(rng, tentacle, w, long - (i % 3) * 2, 1.2, .5), 45 * i, hang=True, cross=i > 3, name='tentacle', glow=max(0, glow - 2) if i > 3 else 0)


def _jelly(m, opt):
    pulse = lambda t: (1 + .09 * sin(2 * t), 1 - .13 * sin(2 * t), 1 + .09 * sin(2 * t))
    for n, l, w in (('idle', 4, False), ('walk', 2, True)):
        m.anim(n, l, m.add_sways({('body', 'scale'): pulse, ('body', 'position'): lambda t: (0, 1.8 * sin(2 * t + .25), 0), ('body', 'rotation'): lambda t: (3 * sin(t), 0, 3 * cos(t))}, l, w))
    m.anims['idle']['step'] = .2
    m.anim('hurt', .3, {('body', 'scale'): ease([(0, (1, 1, 1)), (.4, (.8, 1.2, .8)), (1, (1, 1, 1))])}, False)
    m.anim('death', 1.0, {('body', 'scale'): ease([(0, (1, 1, 1)), (1, (1.3, .15, 1.3))]), ('body', 'position'): ease([(0, (0, 0, 0)), (1, (0, -9, 0))])}, False)


# ---------------------------------------------------------------- swimmers
def membrane(m, mat, w, d, keep, ray=None):
    """Top-down wing art, root at column zero, front at the last row."""
    art = mat.paint(m.rng, d, w, True)
    jj, ii = np.mgrid[0:d, 0:w]
    mask = keep(ii / max(1, w - 1), 1 - jj / (d - 1))  # v runs tail to nose
    edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0))
    art[edge] = step(art[edge], mat.ramp, -1)
    if ray is not None:
        line = mask & (jj % 4 == 1)
        art[line, :3] = mix(ray, mat.ramp[len(mat.ramp) // 2], .4)
    art[~mask] = 0
    return art


def winged_fin(m, bone, k, root, y, z, w, d, mat, keep, ray=None, glow=0, thick=0):
    """Place membrane art on side k. Column zero always touches the body."""
    art = membrane(m, mat, w, d, keep, ray)
    if k > 0:  # top nets run from +X
        art = art[:, ::-1]
    x = root if k > 0 else root - w
    m.plane(bone, (x, y, z), (w, d), art, axis='y', name='fin', glow=glow)


def manta(m, back, belly, ray, eye='#15131a', spots=None, span=18):
    m.kind = 'manta'
    m.bone('root', (0, 5, 0)); m.bone('body', (0, 5, 0), 'root'); m.shadow = None
    b = box(m.rng, back, 10, 4, 18); b.bottom[:] = belly.paint(m.rng, 18, 10, True); b.side[-1] = belly.paint(m.rng, 1, b.side.shape[1])[0]
    if spots: speckle(m.rng, b.top, [spots], .06, 2)
    m.cube('body', (-5, 3, -9), (10, 4, 18), b, name='body'); block(m, 'body', (0, 6.6, 0), (6, 1, 12), back, name='ridge')
    for k in (1, -1):
        block(m, 'body', (4 * k, 3.6, -11), (2, 2, 5), belly, name='horn'); m.plane('body', (5.06 * k, 4.4, -7.6), (2, 2), sprite("ww\nwk" if k < 0 else "ww\nkw", dict(w='#f4efe0', k=eye)), axis='x', name='eye')
        s = 'r' if k > 0 else 'l'; m.bone('wing_' + s, (5 * k, 5, 0), 'body'); m.bone('tip_' + s, ((5 + span * .55) * k, 5, 0), 'wing_' + s)
        w1 = round(span * .55)
        c = box(m.rng, back, w1, 2, 15); c.bottom[:] = belly.paint(m.rng, 15, w1, True)
        if spots: speckle(m.rng, c.top, [spots], .05, 2)
        m.cube('wing_' + s, (5 if k > 0 else -5 - w1, 4.2, -8), (w1, 2, 15), c, name='wing')
        winged_fin(m, 'tip_' + s, k, (5 + w1) * k, 5.2, -7, span - w1 + 3, 13, back, lambda u, v: (v < 1 - .42 * u) & (v > .08 + .46 * u * u), None)
    m.bone('tail', (0, 5, 9), 'body'); block(m, 'tail', (0, 4.4, 17), (1, 1, 16), back, name='tail', edge=0); fin(m, 'tail', (0, 5, 9), back, 5, 4, sweep=.8, axis='x', ray=ray)


def _manta(m, opt):
    for n, l, amp in (('idle', 4, 20), ('walk', 2, 30)):
        c = 1 if n == 'walk' else 1
        m.anim(n, l, m.add_sways({**{('wing_' + s, 'rotation'): (lambda t, k=k: (0, 0, k * amp * sin(c * t))) for s, k in (('r', 1), ('l', -1))},
                                  **{('tip_' + s, 'rotation'): (lambda t, k=k: (0, 0, k * amp * 1.2 * sin(c * t - .16))) for s, k in (('r', 1), ('l', -1))},
                                  ('body', 'position'): lambda t: (0, -1.5 * sin(c * t), 0), ('tail', 'rotation'): lambda t: (7 * sin(c * t - .25), 6 * sin(t), 0)}, l, n == 'walk'))
    import steeds
    steeds.layers(m)


def shark(m, back, belly, eye='#101018', glow=None, dorsal=None, scars=True, teeth='#f4efe2', bulk=0):
    m.kind = 'shark'
    m.bone('root', (0, 5, 0)); m.bone('body', (0, 5, 4), 'root'); m.bone('head', (0, 5, -6), 'body'); m.bone('jaw', (0, 3, -8), 'head'); m.bone('tail', (0, 5, 8), 'body'); m.bone('fluke', (0, 5, 17), 'tail')
    def hull(w, h, d):
        b = box(m.rng, back, w, h, d); n = max(1, round(h * .42)); cover(m.rng, b, belly, n, .7, .1, up=True, shadow=False); b.bottom[:] = belly.paint(m.rng, d, w, True); return b
    w = 9 + bulk
    m.cube('body', (-w / 2, .5, -6), (w, 9, 14), hull(w, 9, 14), name='body')
    m.cube('head', (-4, 2.4, -16), (8, 7, 10), hull(8, 7, 10), name='head'); m.cube('head', (-3, 4.4, -20), (6, 4, 4), hull(6, 4, 4), name='snout')
    j = box(m.rng, belly, 7, 2, 9); m.cube('jaw', (-3.5, .8, -16.4), (7, 2, 9), j, name='jaw')
    row = np.zeros((2, 8, 4), np.uint8); row[0] = [*rgb(teeth).astype(int), 255]; row[1, ::2] = [*rgb(teeth).astype(int), 255]
    m.plane('head', (-3.5, 1.2, -16.2), (7, 2), row[:, :7], name='teeth'); up = row[::-1, :7]; m.plane('jaw', (-3, 2.4, -16), (6, 2), up[:, :6], name='teeth')
    for k in (1, -1):
        m.plane('head', (4.05 * k, 5.6, -14.4), (2, 2), sprite("ee\nee", dict(e=glow or eye)), axis='x', name='eye', glow=13 if glow else 0)
        g = np.zeros((4, 5, 4), np.uint8); g[:, ::2] = [*back.ramp[0].astype(int), 255]; m.plane('body', ((w / 2 + .05) * k, 3.4, -5.4), (5, 4), g, axis='x', name='gills')
        f = 'fin_' + ('r' if k > 0 else 'l'); m.bone(f, (w / 2 * k, 2.4, -1), 'body', (0, 0, -22 * k)); winged_fin(m, f, k, w / 2 * k, 2.4, -3, 9, 9, dorsal or back, lambda u, v: (v < 1 - .62 * u) & (v > .30 * u * u + .05))
    d = (dorsal or back).paint(m.rng, 8, 8)
    for i in range(8): d[:max(0, 7 - round(i * 1.15)) if i < 6 else (2 if i == 6 else 5), i] = 0  # leading edge slopes back
    m.plane('body', (0, 9.2, -2), (8, 8), d[:, ::-1], axis='x', name='dorsal')
    m.cube('tail', (-3, 2, 8), (6, 6, 9), hull(6, 6, 9), name='tail'); m.cube('fluke', (-1.5, 3.4, 17), (3, 3, 4), hull(3, 3, 4), name='tail')
    shape = """....##..
....###.
...####.
...###..
..####..
..###...
#####...
####....
####....
.####...
..###...
...###..
....##..
....#..."""  # column zero meets the body; the upper lobe is longer
    t = (dorsal or back).paint(m.rng, 14, 8); keep = np.array([[c == '#' for c in row] for row in shape.split()]); t[~keep] = 0
    edge = keep & ~np.roll(keep, -1, 1); t[edge] = step(t[edge], back.ramp, -1)
    m.plane('fluke', (0, -2, 19), (8, 14), t[:, ::-1], axis='x', name='fluke')
    if scars:
        b = m.cubes[0].box
        for v in (b.left, b.right): stamp(v, "s..s\n.s..\n..s.", dict(s=belly.ramp[-1]), 6, 1)


def _swim(m, opt, parts=(('head', -5, .0), ('tail', 14, .18), ('fluke', 22, .32))):
    for n, l, gain in (('idle', 4, .7), ('walk', 1.2, 1.25)):
        beats = 2 if n == 'idle' else 1
        m.anim(n, l, m.add_sways({**{(b, 'rotation'): (lambda t, a=a, p=p, g=gain, q=beats: (0, a * g * sin(q * t - p), 0)) for b, a, p in parts if b in m.bones},
                                  ('body', 'rotation'): lambda t, g=gain, q=beats: (0, 4 * g * sin(q * t + .1), 2 * sin(q * t)), ('body', 'position'): lambda t: (0, .6 * sin(t), 0)}, l, n == 'walk'))
    m.anim('aggro', 1.2, {('jaw', 'rotation'): lambda t: (-14 - 5 * sin(t), 0, 0)} if 'jaw' in m.bones else {('body', 'position'): lambda t: (0, 0, 0)})
    if 'jaw' in m.bones:
        m.anim('attack', .5, {('jaw', 'rotation'): ease([(0, (0, 0, 0)), (.35, (-42, 0, 0)), (.55, (4, 0, 0)), (1, (0, 0, 0))]), ('head', 'rotation'): ease([(0, (0, 0, 0)), (.35, (18, 0, 0)), (.6, (-8, 8, 0)), (1, (0, 0, 0))]), ('root', 'position'): ease([(0, (0, 0, 0)), (.35, (0, 1, 3)), (.55, (0, 0, -6)), (1, (0, 0, 0))])}, False)
    m.anim('hurt', .3, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.35, (0, 9, 14)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.7, (0, 0, 176)), (1, (0, 0, 180))])}, False)


def whale(m, back, belly, light, barn=True, eye='#15131a', garden=None):
    """Three segments and long paddles. Its back carries glowing seams like lanterns on a pier."""
    m.kind = 'whale'
    m.bone('root', (0, 8, 0)); m.bone('body', (0, 8, 0), 'root'); m.bone('jaw', (0, 5, -13), 'body'); m.bone('tail', (0, 9, 15), 'body'); m.bone('fluke', (0, 9, 30), 'tail')
    b = box(m.rng, back, 20, 16, 32); b.bottom[:] = belly.paint(m.rng, 32, 20, True); cover(m.rng, b, belly, 4, 1, .1, up=True, shadow=False, top=False); m.cube('body', (-10, 1, -16), (20, 16, 32), b, name='body')
    throat = belly.but(kind='plank', contrast=1.6); m.cube('jaw', (-9, -.6, -19), (18, 6, 18), box(m.rng, throat, 18, 6, 18), name='jaw'); m.cube('body', (-9, 5, -21), (18, 10, 5), box(m.rng, back, 18, 10, 5), name='brow')
    m.cube('tail', (-6, 4, 15), (12, 10, 16), box(m.rng, back, 12, 10, 16), name='tail'); m.cube('fluke', (-3, 6.5, 30), (6, 5, 8), box(m.rng, back, 6, 5, 8), name='tail')
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; m.bone('fin_' + s, (10 * k, 4, -8), 'body', (0, -14 * k, -24 * k)); c = box(m.rng, back, 14, 2, 8); m.cube('fin_' + s, (10 if k > 0 else -24, 3, -12), (14, 2, 8), c, name='paddle')
        winged_fin(m, 'fluke', k, 2 * k, 9, 31, 12, 12, back, lambda u, v: (v < .95 - .55 * u) & (v > .55 - .62 * u + .5 * (u > .75) * (u - .75)))
        m.plane('body', (10.06 * k, 6.4, -13), (3, 2), sprite("wkw\nkkk", dict(w='#f4efe0', k=eye)), axis='x', name='eye')
        for i, (z, y) in enumerate(((-9, 12), (-4, 13.4), (1, 12.4), (6, 13.6), (11, 12))):
            m.plane('body', (10.07 * k, y, z), (3, 2), M(light, 'smooth', 1.4).paint(m.rng, 2, 3), axis='x', name='lamp', glow=14)
    for z in (-12, -6, 0, 6, 12):
        m.plane('body', (-1.5, 17.06, z), (3, 3), M(light, 'smooth', 1.4).paint(m.rng, 3, 3), axis='y', name='lamp', glow=14)
    if barn: barnacles(m, 'body', [(-6, 17, -10), (5, 17, -6), (7, 17, 2), (-7, 17, 6), (-10.6, 9, -4), (10.6, 8, 6), (4, 15, -21), (-5, 14.6, -21)])
    if garden: garden(m)


def _whale(m, opt):
    for n, l in (('idle', 8), ('walk', 4)):
        m.anim(n, l, m.add_sways({('body', 'rotation'): lambda t: (3 * sin(t), 0, 1.5 * cos(t)), ('tail', 'rotation'): lambda t: (10 * sin(t - .15), 0, 0), ('fluke', 'rotation'): lambda t: (18 * sin(t - .28), 0, 0), ('fin_r', 'rotation'): lambda t: (0, 8 * cos(t), -10 * sin(t)), ('fin_l', 'rotation'): lambda t: (0, -8 * cos(t), 10 * sin(t)), ('jaw', 'rotation'): lambda t: (-3 - 3 * sin(t), 0, 0), ('root', 'position'): lambda t: (0, 1.6 * sin(t + .2), 0)}, l, n == 'walk'))
        m.anims[n]['step'] = .4
    m.anim('hurt', .4, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.35, (0, 0, 6)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (1, (0, 0, 120))])}, False)


def serpent(m, back, belly, finm, ray, glow, segments=8, horn=None):
    """A chain of segments. Every joint repeats the last one's motion slightly later."""
    m.kind = 'serpent'
    m.bone('root', (0, 5, 0)); m.bone('body', (0, 5, -10), 'root'); m.bone('head', (0, 5, -10), 'body'); m.bone('jaw', (0, 3.4, -13), 'head')
    def hull(w, h, d):
        b = box(m.rng, back, w, h, d); cover(m.rng, b, belly, max(1, h // 3), .5, 0, up=True, shadow=False); b.bottom[:] = belly.paint(m.rng, d, w, True); return b
    m.cube('head', (-5, 2.6, -21), (10, 7, 12), hull(10, 7, 12), name='head'); m.cube('head', (-4, 3.4, -28), (8, 4, 7), hull(8, 4, 7), name='snout'); m.cube('jaw', (-3.5, 1, -27), (7, 2, 14), box(m.rng, belly, 7, 2, 14), name='jaw')
    for k in (1, -1):
        m.plane('head', (5.06 * k, 6, -18), (3, 2), sprite("ggg\n.gg", dict(g=glow)), axis='x', glow=15, name='eye'); block(m, 'head', (2.4 * k, 7, -26.4), (1, 1, 1), flat_mat_(back.ramp[0]), name='nostril', edge=0)
        fin(m, 'head', (5 * k, 2, -12), finm, 10, 10, sweep=1.9, axis='x', rot=(0, 42 * k, 0), ray=ray)
        for z in (-26, -23, -20):
            block(m, 'head', (3.4 * k, 1.8, z), (1, 2, 1), BONE, name='fang', edge=0)
    horns_ = horn or HORN
    for k in (1, -1):
        a = (3 * k, 9, -13); block(m, 'head', a, (2, 2, 7), horns_, rot=(22.5, 0, 0), origin=a, name='horn')
    fin(m, 'head', (0, 9.4, -20), finm, 9, 5, sweep=.7, axis='x', ray=ray)
    z = -10
    for i in range(segments):
        w = [9, 10, 10, 9, 8, 7, 5, 4][i * 8 // segments]; h = max(3, w - 1); n = f'seg{i}'; m.bone(n, (0, 5, z), 'body')
        m.cube(n, (-w / 2, 5 - h / 2, z), (w, h, 12), hull(w, h, 12), name='segment', inflate=.02 * (i % 2)); fin(m, n, (0, 5 + h / 2 - .2, z + 1), finm, 10, max(3, 7 - i // 2), sweep=1.6, axis='x', ray=ray)
        for k in (1, -1):
            m.plane(n, ((w / 2 + .06) * k, 4.6, z + 4), (4, 1), M([glow, shift(glow, .12)], 'smooth').paint(m.rng, 1, 4), axis='x', glow=13, name='light')
        z += 11
    t = 'tail'; m.bone(t, (0, 5, z), 'body')
    fan = sprite("""
..........rrr.
........rrff..
......rrfff...
....rrfffd....
..rrffffd.....
.rfffrdd......
rffrr.........
ddfffrr.......
..dffffrr.....
....ddfffrr...
......ddfffrr.
........ddfffr
""", dict(d=finm.ramp[0], f=finm.ramp[2], r=ray))
    m.plane(t, (0, -1, z - 1), (14, 12), fan[:, ::-1], axis='x', name='fin')


def flat_mat_(c):
    return M([c, c], 'smooth')


def _serpent(m, opt):
    segs = [b for b in m.bones if b.startswith('seg')] + ['tail']
    # Each joint samples one travelling wave. Relative angles in a chain used to lift the entire tail.
    def stroke(amp, sway):
        def joint(i, t):
            return sway * sin(t - i / 6), amp * sin(t - i / 4), 0
        def turn(i, t):
            x, y, _ = joint(i, t)
            a, b, _ = joint(i + 1, t)
            return math.degrees(math.atan2(y - b, 11)), math.degrees(math.atan2(a - x, 11)), 0
        tracks = {('head', 'position'): lambda t: joint(0, t), ('head', 'rotation'): lambda t: (3 * cos(t), -8 * sin(t), 0),
                  ('jaw', 'rotation'): lambda t: (-3 - 3 * sin(2 * t), 0, 0)}
        for i, bone in enumerate(segs):
            tracks[bone, 'position'] = lambda t, i=i: joint(i, t)
            tracks[bone, 'rotation'] = lambda t, i=i: turn(i, t)
        return tracks

    for name, length, amp, sway in (('idle', 4, 2.5, 3), ('walk', 2.4, 3.5, 5), ('chase', 1.6, 3.5, 5.5)):
        m.anim(name, length, stroke(amp, sway))
        m.anims[name]['step'] = .2
    # Lift the first two joints only. The third is the hinge at the waterline.
    for name, height, length in (('attack', 6, .7), ('rear', 15, 1.4)):
        lift = ease([(0, (0, 0, 0)), (.32, (0, height, height * .38)), (.55, (0, height * .68, 0)), (1, (0, 0, 0))])
        tracks = {('head', 'position'): lift, ('head', 'rotation'): ease([(0, (0, 0, 0)), (.32, (31, 12, 0)), (.55, (5, -10, 0)), (1, (0, 0, 0))]),
                  ('jaw', 'rotation'): ease([(0, (0, 0, 0)), (.32, (-42, 0, 0)), (.55, (3, 0, 0)), (1, (0, 0, 0))])}
        for i in range(2):
            tracks[f'seg{i}', 'position'] = lambda t, i=i, f=lift: tuple(v * (1 - .5 * i) for v in f(t))
            tracks[f'seg{i}', 'rotation'] = lambda t, f=lift: (math.degrees(math.atan2(f(t)[1], 22 - f(t)[2])), 0, 0)
        # The tail curls along the rail while the neck rises. Keep the joints eleven units apart.
        def curl(t, count, f=lift, h=height):
            angle = f(t)[1] / h * .32
            return (11 * sum(math.sin(i * angle) for i in range(count)), 2 * sin(t - count / 4) * min(count, 1),
                    11 * sum(math.cos(i * angle) - 1 for i in range(count)))
        for i, bone in enumerate(segs[2:]):
            tracks[bone, 'position'] = lambda t, i=i, f=curl: f(t, i)
            tracks[bone, 'rotation'] = lambda t, i=i, f=lift, h=height: (0, 18.3 * i * f(t)[1] / h, 0)
        m.anim(name, length, tracks, False)
    m.anim('hurt', .3, {('head', 'rotation'): ease([(0, (0, 0, 0)), (.35, (14, 12, 0)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (1, (0, 0, 175))])}, False)


def bird(m, body, wing, tipm, beak, eye='#14121a', hood_=None, glow=None, span=16, crest=None, legs='#e2983a', scale=1):
    m.kind = 'bird'
    m.bone('root', (0, 4, 0)); m.bone('body', (0, 4, 0), 'root'); m.bone('head', (0, 6, -5), 'body'); m.bone('tail', (0, 4, 6), 'body')
    m.cube('body', (-2.5, 1.6, -5), (5, 5, 11), box(m.rng, body, 5, 5, 11), name='body'); h = box(m.rng, hood_ or body, 4, 4, 5); m.cube('head', (-2, 4.4, -9.4), (4, 4, 5), h, name='head')
    block(m, 'head', (0, 5.4, -11), (2, 2, 4), beak, name='beak'); block(m, 'head', (0, 4.8, -12.6), (1, 1, 1), beak, name='hook', edge=0)
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; m.plane('head', (2.06 * k, 6.4, -8), (2, 1), sprite("ek" if k > 0 else "ke", dict(e=glow or eye, k=glow or '#f4efe2')), axis='x', glow=14 if glow else 0, name='eye')
        m.bone('wing_' + s, (2.4 * k, 6, -1), 'body'); m.bone('tip_' + s, ((2.4 + span * .5) * k, 6, -1), 'wing_' + s); w = span // 2
        winged_fin(m, 'wing_' + s, k, 2.4 * k, 6, -5, w, 9, wing, lambda u, v: (v > .12 * (1 - u)) & (v < 1))
        winged_fin(m, 'tip_' + s, k, (2.4 + w) * k, 6, -5, w + 1, 9, tipm, lambda u, v: (v < 1 - .34 * u) & (v > .05 + .5 * u - .12 * ((u * (w)) % 2 < 1)))
        block(m, 'body', (1.2 * k, .4, 4), (1, 1, 4), M([shift(legs, -.1), legs], 'smooth'), name='leg', edge=0)
    winged = membrane(m, wing, 6, 7, lambda u, v: (v > .1 + .25 * (abs(u - .5) < .2))); m.plane('tail', (-3, 4.4, 5.4), (6, 7), winged, axis='y', name='tail')
    if crest is not None:
        card(m, 'head', (0, 8, -6), rising(m.rng, crest, 5, 4), 90, name='crest')


def _bird(m, opt):
    flap = opt.get('flap', 34)
    def wings_(a, off, q, glide=False):
        def f(t, k):
            # Three beats, then a glide, the way gulls ride a swell.
            g = 1 if not glide else max(0, math.sin(math.pi * min(1, t * 1.6))) ** .5 if t < .625 else 0
            return (0, 0, k * (a * g * sin(q * t - off) + (5 if off == 0 else -8)))
        return f
    for n, l, q in (('idle', 4, 5), ('walk', 1.2, 2)):
        one, two = wings_(flap, 0, q, n == 'idle'), wings_(flap * .9, .14, q, n == 'idle')
        m.anim(n, l, m.add_sways({**{('wing_' + s, 'rotation'): (lambda t, k=k, f=one: f(t, k)) for s, k in (('r', 1), ('l', -1))}, **{('tip_' + s, 'rotation'): (lambda t, k=k, f=two: f(t, k)) for s, k in (('r', 1), ('l', -1))},
                                  ('body', 'position'): lambda t, q=q: (0, -.8 * sin(q * t), 0), ('body', 'rotation'): lambda t: (2 * sin(t), 0, 5 * sin(t)), ('head', 'rotation'): lambda t: (-3, 8 * sin(t), 0), ('tail', 'rotation'): lambda t: (3 * sin(2 * t), 0, 0)}, l, n == 'walk'))
        m.anims[n]['step'] = .1
    m.anim('attack', .5, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.4, (-34, 0, 0)), (1, (0, 0, 0))])}, False); m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.4, (10, 0, 24)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (1, (-60, 0, 170))])}, False)


def flying_fish(m, back, belly, wing, ray):
    m.kind = 'fish'
    m.bone('root', (0, 3, 0)); m.bone('body', (0, 3, 0), 'root'); m.bone('tail', (0, 3, 5), 'body'); b = box(m.rng, back, 3, 4, 10); cover(m.rng, b, belly, 1.4, .4, 0, up=True, shadow=False); m.cube('body', (-1.5, 1, -5), (3, 4, 10), b, name='body'); block(m, 'body', (0, 1.6, -6), (2, 3, 2), back, name='nose')
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; m.bone('wing_' + s, (1.5 * k, 3.4, -2), 'body', (0, -12 * k, 14 * k)); winged_fin(m, 'wing_' + s, k, 1.5 * k, 3.4, -5, 10, 8, wing, lambda u, v: (v < 1 - .15 * u) & (v > .62 * u - .1 + .1 * ((u * 9) % 2 < 1)), ray); m.plane('body', (1.56 * k, 3, -4.6), (2, 2), sprite("wk\nkk", dict(w='#ffffff', k='#14141c')), axis='x', name='eye')
    fin(m, 'body', (0, 5, 0), wing, 4, 2, sweep=.4, axis='x', ray=ray); t = wing.paint(m.rng, 9, 5)
    for j in range(9): t[j, max(1, min(5, 2 + abs(j - 4))):] = 0; t[j, :max(0, abs(j - 4) - 2)] = 0
    m.plane('tail', (0, -1, 5), (5, 9), t[:, ::-1], axis='x', name='tail')


def _fish(m, opt):
    for n, l, q in (('idle', 2, 3), ('walk', 1, 2)):
        m.anim(n, l, m.add_sways({('tail', 'rotation'): lambda t, q=q: (0, 26 * sin(q * t), 0), ('body', 'rotation'): lambda t, q=q: (0, -7 * sin(q * t), 0), ('wing_r', 'rotation'): lambda t, q=q: (0, 0, 14 * sin(q * t)), ('wing_l', 'rotation'): lambda t, q=q: (0, 0, -14 * sin(q * t))}, l, n == 'walk')); m.anims[n]['step'] = .1


def angler(m, hide, belly, lure, eye, teeth='#e9e4cf'):
    m.kind = 'angler'
    m.bone('root', (0, 6, 0)); m.bone('body', (0, 6, 0), 'root'); m.bone('head', (0, 7, -2), 'body'); m.bone('jaw', (0, 2, 0), 'body'); m.bone('tail', (0, 6, 8), 'body'); m.bone('fluke', (0, 6, 14), 'tail')
    m.cube('head', (-7, 5, -10), (14, 9, 18), box(m.rng, hide, 14, 9, 18), name='body'); m.cube('jaw', (-8, -1, -13), (16, 4, 18), box(m.rng, hide, 16, 4, 18), name='jaw'); m.cube('body', (-6, 2, -4), (12, 4, 12), box(m.rng, M(gradient('#2a0f1c', '#4a1c2c', '#6b2c3c'), 'smooth'), 12, 4, 12), name='maw')
    for i, x in enumerate((-6.4, -3.8, -1.2, 1.4, 4, 6.4)):
        h = 4 + (i * 2) % 3; block(m, 'jaw', (x, 2.6, -12.4), (1, h, 1), M(teeth, 'bone'), name='tooth', edge=0); block(m, 'head', (x + .8, 5 - h * .7, -9.6), (1, h - 1, 1), M(teeth, 'bone'), name='tooth', edge=0)
    for k in (1, -1):
        for z in (-8, -4): block(m, 'jaw', (7.4 * k, 2.6, z), (1, 3, 1), M(teeth, 'bone'), name='tooth', edge=0)
        m.plane('head', (7.06 * k, 9, -8), (3, 3), sprite("eee\newe\neee", dict(e=eye, w='#ffffff')), axis='x', glow=12, name='eye'); s = 'r' if k > 0 else 'l'; m.bone('fin_' + s, (7 * k, 5, 2), 'body', (0, -20 * k, -10 * k)); winged_fin(m, 'fin_' + s, k, 7 * k, 5, -1, 8, 8, belly, lambda u, v: (v < 1 - .2 * u) & (v > .3 * u + .1 * ((u * 7) % 2 < 1)), hide.ramp[-1])
    m.bone('rod', (0, 14, -4), 'head'); m.sway('rod', (9, 7, 0), beats=1); block(m, 'rod', (0, 13.6, -4), (1, 8, 1), hide, rot=(-22.5, 0, 0), origin=(0, 14, -4), name='rod', edge=0); block(m, 'rod', (0, 21, -10), (1, 1, 9), hide, name='rod', edge=0); m.bone('lure', (0, 21, -14), 'rod'); m.sway('lure', (14, 0, 12), beats=2); block(m, 'lure', (0, 17, -14), (3, 3, 3), M(lure, 'smooth', 1.4), glow=15, name='lure', edge=0); block(m, 'lure', (0, 20, -14), (.6, 2, .6), hide, name='thread', edge=0)
    m.cube('tail', (-4, 2.4, 7), (8, 8, 7), box(m.rng, hide, 8, 8, 7), name='tail'); fin(m, 'fluke', (0, 0, 13.6), belly, 8, 12, sweep=.7, axis='x', ray=hide.ramp[-1]); fin(m, 'head', (0, 14, -2), belly, 9, 5, sweep=.6, axis='x', ray=hide.ramp[-1])
    for x, z in ((-5, -6), (4, -2), (-3, 3), (5, 5)): block(m, 'head', (x, 13.6, z), (2, 1, 2), hide, name='wart')


def isle_turtle(m, skin, shellm, sand, build):
    m.kind = 'turtle'
    m.bone('root', (0, 0, 0)); m.bone('body', (0, 6, 0), 'root'); m.bone('hi_head', (0, 7, -13), 'body'); m.shadow = (26, 20)
    m.cube('body', (-12, 4, -14), (24, 6, 28), box(m.rng, shellm, 24, 6, 28), name='shell'); m.cube('body', (-10, 10, -12), (20, 4, 24), box(m.rng, shellm, 20, 4, 24), name='shell'); m.cube('body', (-9, 2, -12), (18, 2, 24), box(m.rng, M('#d8c68c', 'scale'), 18, 2, 24), name='plastron')
    h = box(m.rng, skin, 8, 7, 9)
    for v in (h.left, h.right): stamp(v, "wk\nkk", dict(w='#f4efe0', k='#15131a'), 2 if v is h.left else 5, 2)
    m.cube('hi_head', (-4, 4.4, -24), (8, 7, 9), h, name='head'); block(m, 'hi_head', (0, 4.2, -24.4), (6, 2, 2), M('#c9b678', 'bone'), name='beak'); m.cube('hi_head', (-3, 4.6, -16), (6, 5, 5), box(m.rng, skin, 6, 5, 5), name='neck')
    for n, x, z, w, d in (('rf', 11, -8, 16, 8), ('lf', -11, -8, 16, 8), ('rb', 10, 11, 9, 7), ('lb', -10, 11, 9, 7)):
        k = 1 if x > 0 else -1; m.bone('leg_' + n, (x, 5, z), 'body', (0, (18 if z > 0 else -18) * -k * -1, -8 * k)); m.cube('leg_' + n, (x if k > 0 else x - w, 4, z - d / 2), (w, 2, d), box(m.rng, skin, w, 2, d), name='flipper')
    m.cube('body', (-1.5, 4, 14), (3, 2, 5), box(m.rng, skin, 3, 2, 5), name='tail')
    m.cube('body', (-8, 14, -9), (16, 2, 18), box(m.rng, sand, 16, 2, 18), name='beach'); build(m)


def _turtle(m, opt):
    for n, l, a in (('idle', 4, 7), ('walk', 2, 22)):
        m.anim(n, l, m.add_sways({('leg_rf', 'rotation'): lambda t, a=a: (0, a * cos(t), a * sin(t)), ('leg_lf', 'rotation'): lambda t, a=a: (0, -a * cos(t), -a * sin(t)), ('leg_rb', 'rotation'): lambda t, a=a: (0, -a * .6 * sin(t), 0), ('leg_lb', 'rotation'): lambda t, a=a: (0, a * .6 * sin(t), 0), ('body', 'rotation'): lambda t: (1.6 * sin(t), 0, 1.2 * cos(t)), ('body', 'position'): lambda t: (0, .8 * sin(t), 0)}, l, n == 'walk')); m.anims[n]['step'] = .2
    m.anim('hurt', .3, {('hi_head', 'position'): ease([(0, (0, 0, 0)), (.4, (0, 0, 6)), (1, (0, 0, 0))])}, False); m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (1, (0, 0, 30))])}, False)
    import steeds
    steeds.layers(m)


MOTION = dict(elemental=_elemental, jelly=_jelly, manta=_manta, shark=_swim, angler=_swim, whale=_whale, serpent=_serpent, bird=_bird, fish=_fish, turtle=_turtle)
EXTRA.update(MOTION)
