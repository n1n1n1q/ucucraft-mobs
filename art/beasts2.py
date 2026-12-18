"""More creatures with a body of their own: mimics, snapping plants, antlions, borers, wasps, imps, harpies and skulls."""
from beasts import *

GUM = M(gradient('#4a1424', '#6e2234', '#94364a', '#b8566a', '#d98490'), 'skin')
PIT = M(gradient('#0c0a10', '#17131a', '#241c26'), 'smooth')


# ---------------------------------------------------------------- mimics
def mimic(m, wood, metal, eye='#ffd24a', tooth=BONE, lock=GOLD, tongue=GUM):
    """A chest until it opens. Teeth, tongue and eyes sit inside the closed lid."""
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 0, 0), 'root'), ('hi_head', (0, 9, 7), 'body'), ('tongue0', (0, 9, 1), 'body'), ('tongue1', (0, 9.6, -5), 'tongue0'), kind='mimic', shadow=(16, 15))
    b = box(rng, wood, 14, 9, 14); b.top[:] = PIT.paint(rng, 14, 14, True); b.top[:2] = b.top[-2:] = GUM.paint(rng, 2, 14, True); b.top[:, :2] = b.top[:, -2:] = GUM.paint(rng, 14, 2, True)
    l = box(rng, wood, 14, 5, 14); l.bottom[:] = PIT.paint(rng, 14, 14, True); l.bottom[:2] = l.bottom[-2:] = GUM.paint(rng, 2, 14, True); l.bottom[:, :2] = l.bottom[:, -2:] = GUM.paint(rng, 14, 2, True)
    dark = wood.ramp[0]
    for view, rows in ((b.side, (0, -1)), (l.side, (0, -1))):
        for r in rows: view[r, :, :3] = dark
        for x in range(0, 56, 14): view[:, x, :3] = view[:, x + 13, :3] = dark
    l.top[0], l.top[-1], l.top[:, 0], l.top[:, -1] = [(*rgb(dark), 255)] * 4
    m.cube('body', (-7, 0, -7), (14, 9, 14), b, name='chest'); m.cube('hi_head', (-7, 9, -7), (14, 5, 14), l, name='lid')
    for x in (-5, 5): block(m, 'body', (x, 0, 0), (2, 9.1, 14.6), metal, name='band', edge=0, faces=('north', 'south', 'down', 'east', 'west')); block(m, 'hi_head', (x, 9, 0), (2, 5.4, 14.6), metal, name='band', edge=0)
    block(m, 'hi_head', (0, 7.4, -7.5), (3, 4, 1.4), lock, name='latch', edge=0)
    for i, x in enumerate((-6, -3.6, -1.2, 1.2, 3.6, 6)):
        block(m, 'body', (x, 9, -6), (1.6, 2.6 if i % 2 else 1.8, 1.4), tooth, name='tooth', edge=0); block(m, 'hi_head', (x - (1.1 if x > -5 else -.4), 7 if i % 2 else 6.4, -5.7), (1.5, 2.6, 1.3), tooth, name='tooth', edge=0)
    for k in (1, -1):
        for z in (-2.6, .6): block(m, 'body', (6.1 * k, 9, z), (1.3, 2, 1.5), tooth, name='tooth', edge=0)
        e = eye; m.plane('body', (3 * k - 1.5, 10, -2.6), (3, 2), sprite("ee.\nepe" if k > 0 else ".ee\nepe", dict(e=e, p='#15131a')), glow=14, name='eye')
    block(m, 'tongue0', (0, 9, -2.4), (5, 1.2, 7), tongue, name='tongue', edge=0); block(m, 'tongue1', (0, 9, -8), (4.6, 1, 6.4), tongue, name='tongue', edge=0)
    return m


def _mimic(m, opt):
    # Nothing moves while it waits. That is the point.
    loop(m, 'idle', 4, {'body': 0, 'hi_head': 0, 'root+': NONE, 'tongue0': 0, 'tongue1': 0, 'tongue1*': lambda t: (1, 1, .2)})
    hop = lambda t: max(0, math.sin(math.pi * min(1, t / .7))) if t < .7 else 0
    squash = lambda t: (1 + .1 * (t > .72) * sin((t - .7) / .6), 1 - .14 * (t > .72) * sin((t - .7) / .6), 1 + .1 * (t > .72) * sin((t - .7) / .6))
    loop(m, 'walk', .8, {'root+': lambda t: (0, 5 * hop(t), 0), 'body': lambda t: (10 * sin(t) * hop(t), 0, 0), 'body*': squash, 'hi_head': lambda t: 30 * hop(t), 'tongue0': lambda t: (10 * hop(t), 8 * sin(t), 0), 'tongue1*': (1, 1, 1), 'tongue1': lambda t: (-30 + 20 * hop(t), 10 * sin(t), 0)}, True, step=.05)
    loop(m, 'chase', .5, {'root+': lambda t: (0, 7 * hop(t), 0), 'body': lambda t: (14 * sin(t) * hop(t), 0, 4 * sin(t)), 'body*': squash, 'hi_head': lambda t: 16 + 44 * hop(t), 'tongue0': lambda t: (14 * hop(t), 14 * sin(t), 0), 'tongue1*': (1, 1, 1), 'tongue1': lambda t: (-40 + 40 * hop(t), 16 * sin(t), 0)}, True, step=.05)
    loop(m, 'aggro', 1.2, {'hi_head': lambda t: 24 + 10 * sin(t), 'tongue1*': (1, 1, 1), 'tongue1': lambda t: (-30 + 8 * sin(t), 14 * sin(t), 0)})
    act(m, 'attack', .5, (.16, {'hi_head': 74, 'body': 16, 'body+': (0, 1, 2), 'tongue1*': (1, 1, 1), 'tongue0': 24}), (.28, {'hi_head': 66, 'body': -16, 'body+': (0, 3, -7), 'tongue1*': (1, 1, 1)}), (.34, {'hi_head': -3, 'body': -10, 'body+': (0, 1, -6), 'tongue1*': (1, 1, .4)}))
    act(m, 'hurt', .3, (.1, {'hi_head': 34, 'body': (6, 0, 8)}))
    act(m, 'death', 1.0, (.2, {'hi_head': 110, 'body': 14, 'body+': (0, 5, 0)}), (.4, {'hi_head': 150, 'body': (0, 0, 8), 'body+': (0, 0, 0), 'tongue1*': (1, 1, 1), 'tongue0': (-4, 0, 0), 'tongue1': -34}), (.5, {'hi_head': 138, 'body': (0, 0, 0)}), (.6, {'hi_head': 150}), stay=True)


# ---------------------------------------------------------------- snapping plants
def snapper(m, lobe, inside, stalk, leaf, spike, eye=None, petals=None, glow=0):
    """Rooted. A trap on a long neck that can reach three blocks."""
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 0, 0), 'root'), ('stem0', (0, 1, 2), 'body', (12, 0, 0)), ('stem1', (0, 10, 2), 'stem0', (-34, 0, 0)), ('stem2', (0, 18, 2), 'stem1', (-14, 0, 0)), ('hi_head', (0, 25, 2), 'stem2', (36, 0, 0)), ('jaw', (0, 26, 1), 'hi_head'), kind='snapper', shadow=(16, 28))
    block(m, 'body', (0, 0, 1), (7, 3, 7), stalk, name='bulb'); block(m, 'body', (0, 0, 1), (10, 1.2, 10), leaf, name='root', edge=0)
    for i in range(7):
        a = i * 360 / 7; n = m.loose(f'leaf{i}', (0, 1.6, 1), 'body', (4, 0, 2), phase=i / 7, rot=(0, a, 0)); long = 11 + i % 2 * 2
        m.plane(n, (-3.5, 1.6, -long - 1.4), (7, long), leafy(rng, leaf, 7, long), axis='y', rot=(22.5 if i % 2 else 8, 0, 0), origin=(0, 1.6, -1.4), name='leaf')
    for n, y, w, h in (('stem0', 1, 4, 9), ('stem1', 10, 3.4, 8), ('stem2', 18, 3, 7)):
        block(m, n, (0, y - .6, 2), (w, h + 1.2, w), stalk, name='stalk'); block(m, n, (0, y - 2.4, 2), (w + 1.2, 4.8, w + 1.2), stalk, name='knot')
        for i in range(3): block(m, n, ((w / 2 + .5) * (1 if i % 2 else -1), y + 2 + i * 2.2, 2 + (i - 1)), (1.4, 1, 1), spike, rot=(0, 0, 22.5 * (1 if i % 2 else -1)), name='thorn', edge=0)
    for i in range(5):
        m.plane('stem2', (-2.5, 23.6, -5), (5, 7), leafy(rng, leaf, 5, 7), axis='y', rot=(20, i * 72, 0), origin=(0, 24, 2), name='collar')
    for bone, y, up in (('hi_head', 26, True), ('jaw', 22, False)):
        b = box(rng, lobe, 11, 4, 12); face = b.bottom if up else b.top; face[:] = inside.paint(rng, 12, 11, True); face[0] = face[-1] = (*rgb(lobe.ramp[3]), 255)
        for _ in range(7): y0, x0 = int(rng.integers(2, 10)), int(rng.integers(2, 9)); face[y0, x0, :3] = inside.ramp[-1]
        m.cube(bone, (-5.5, y, -11), (11, 4, 12), b, name='lobe'); block(m, bone, (0, y + (3.4 if up else -1.4), -4.4), (7, 2, 9), lobe, name='hump')
        if up: block(m, bone, (0, 23, 2), (5, 5, 5), stalk, name='knot')
        tip = 1 if up else 0
        for i, x in enumerate((-4.8, -2.4, 0, 2.4, 4.8)): block(m, bone, (x + (0 if up else 1.2 if x < 4 else -.6), y - 2.2 if up else y + 3.6, -11.2), (1, 2.6, 1), spike, rot=(-12 if up else 12, 0, 0), name='cilia', edge=0)
        for k in (1, -1):
            for z in (-8, -4.6, -1.2): block(m, bone, (5.6 * k, y - 2 if up else y + 3.6, z + (0 if up else 1.6)), (1, 2.4, 1), spike, rot=(0, 0, (12 if up else -12) * k), name='cilia', edge=0)
    if eye:
        for k in (1, -1): block(m, 'hi_head', (3.4 * k, 29.4, -8), (2.4, 2, 2.4), lobe, name='socket', edge=0); block(m, 'hi_head', (3.6 * k, 30, -9.2), (1.6, 1.4, .6), M([eye, shift(eye, .12)], 'smooth'), glow=13, name='eye', edge=0)
    if petals is not None:
        for i in range(8): m.plane('stem2', (-3.5, 25, -9), (7, 9), leafy(rng, petals, 7, 9), axis='y', rot=(-46, i * 45, 0), origin=(0, 25, 2), name='petal', glow=glow)
    return m


def leafy(rng, mat, w, h):
    """A pointed leaf lying flat, its tip at the first row."""
    art = mat.paint(rng, h, w, True); mid = (w - 1) / 2
    for j in range(h):
        v = (j + .5) / h; half = (w / 2) * math.sin(math.pi * min(1, v * .78 + .1)) ** .8
        for i in range(w):
            if abs(i - mid) > half: art[j, i] = 0
            elif abs(i - mid) < .6: art[j, i, :3] = mat.ramp[-1]
            elif abs(i - mid) > half - 1: art[j, i, :3] = mat.ramp[1]
    return art


def _snapper(m, opt):
    sway = lambda a, n, up=0: {'stem0': lambda t: (a * .5 * sin(n * t), 0, a * sin(n * t + .25)), 'stem1': lambda t: (up + a * sin(n * t - .1), 0, a * .8 * sin(n * t + .1)), 'stem2': lambda t: (a * sin(n * t - .2), a * 2 * sin(n * t), 0)}
    still = {'root+': NONE, 'body': 0}
    loop(m, 'idle', 4, {**sway(4, 1), **still, 'hi_head': lambda t: (3 * sin(t - .3), 8 * sin(t), 0), 'jaw': lambda t: (-6 - 5 * sin(2 * t), 0, 0)})
    loop(m, 'walk', 4, {**sway(5, 1), **still, 'hi_head': lambda t: (3 * sin(t - .3), 8 * sin(t), 0), 'jaw': lambda t: (-8 - 6 * sin(2 * t), 0, 0)})
    loop(m, 'chase', 1, {**sway(7, 1, 8), **still, 'hi_head': lambda t: (-8, 6 * sin(t), 5 * sin(t)), 'jaw': lambda t: (-24 - 14 * sin(2 * t), 0, 0)})
    loop(m, 'aggro', 1.2, {'jaw': lambda t: (-22 - 14 * sin(2 * t), 0, 0), 'hi_head': lambda t: (-8 + 3 * sin(t), 0, 4 * sin(t))})
    act(m, 'attack', .6, (.2, {'stem0': 22, 'stem1': 30, 'stem2': 14, 'hi_head': 4, 'jaw': -62}), (.34, {'stem0': -46, 'stem1': -14, 'stem2': 10, 'hi_head': 34, 'jaw': -56}), (.4, {'stem0': -48, 'stem1': -14, 'stem2': 10, 'hi_head': 32, 'jaw': 3}), (.48, {'stem0': -34, 'stem1': -4, 'hi_head': (26, 0, 16), 'jaw': 2}))
    act(m, 'hurt', .3, (.1, {'stem0': (10, 0, 10), 'stem1': 14, 'jaw': -34, 'hi_head': (10, 0, 14)}))
    act(m, 'death', 1.0, (.2, {'stem0': 16, 'stem1': 20, 'jaw': -60}), (.5, {'stem0': (-62, 20, 0), 'stem1': -30, 'stem2': -6, 'hi_head': (44, 20, 30), 'jaw': -30}), (.6, {'stem0': (-56, 20, 0), 'stem1': -26}), (.7, {'stem0': (-64, 20, 0), 'stem1': -30}), stay=True)


# ---------------------------------------------------------------- antlions
def antlion(m, shellm, belly, legm, jawm, eye='#ffb13d', bands=None):
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 6, 0), 'root'), ('hi_head', (0, 6, -5), 'body'), ('rear', (0, 7, 3), 'body'), ('mand_r', (3, 5.6, -10.6), 'hi_head'), ('mand_l', (-3, 5.6, -10.6), 'hi_head'), kind='antlion', shadow=(20, 13))
    stripe = bands or shellm
    b = box(rng, shellm, 9, 6, 9); m.cube('body', (-4.5, 3.6, -5), (9, 6, 9), b, name='thorax'); block(m, 'body', (0, 9.4, -1), (6, 1.4, 6), stripe, name='plate')
    for w, h, d, y, z in ((13, 8, 6, 3, 3), (14, 9, 6, 3, 8), (11, 7, 5, 3.4, 13.4), (6, 4, 3, 4.4, 17.6)):
        s = box(rng, shellm, w, h, d); s.top[:1] = s.top[-1:] = (*rgb(stripe.ramp[1]), 255); cover(rng, s, belly, max(1, h * .3), .5, .1, up=True, shadow=False); m.cube('rear', (-w / 2, y, z), (w, h, d), s, name='abdomen')
    for x, z in ((-3, 6), (3, 10), (-2, 12), (2, 5)): block(m, 'rear', (x, 11.4 if z < 12 else 10, z), (1, 1.6, 1), DARKHORN, name='bristle', edge=0)
    block(m, 'hi_head', (0, 4.2, -8.4), (9, 4.4, 7), shellm, name='head'); block(m, 'hi_head', (0, 8, -7.4), (5, 1, 4), stripe, name='plate', edge=0)
    look(m, 'hi_head', 4.52, 6.4, -11, 3, 2, eye, side=True, white=None); look(m, 'hi_head', 4.5, 6.4, -11.9, 2, 2, eye)
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; n = 'mand_' + s
        block(m, n, (4 * k, 4.8, -13.6), (2.4, 2.2, 6), jawm, rot=(0, -14 * k, 0), origin=(3 * k, 5.6, -10.6), name='mandible'); block(m, n, (4.8 * k, 4.9, -18.6), (2, 2, 5.4), jawm, rot=(0, 14 * k, 0), name='mandible'); block(m, n, (3.4 * k, 5, -21.8), (1.4, 1.6, 4), jawm, rot=(0, 34 * k, 0), name='tip', edge=0)
        for z, w in ((-14, 2), (-17.4, 2.4)): block(m, n, (2.9 * k, 5.2, z), (w, 1, 1.2), jawm, name='tooth', edge=0)
        m.plane('hi_head', (2.4 * k - (0 if k > 0 else 5), 8, -11), (5, 5), sprite("....b\n...b.\n..b..\n.b...\nb...." if k > 0 else "b....\n.b...\n..b..\n...b.\n....b", dict(b=legm.ramp[1])), name='feeler')
        for i, (z, yaw) in enumerate(((-3.4, -32), (0, -4), (3.2, 26))):
            n = m.bone(f'leg_{s}{i + 1}', (4 * k, 6, z), 'body', (0, -yaw * k, 0))
            block(m, n, (7.4 * k, 6, z), (7, 2.4, 2.4), legm, rot=(0, 0, 14 * k), origin=(4 * k, 6, z), name='femur'); block(m, n, (11.4 * k, .4, z), (2, 8, 2), legm, rot=(0, 0, 8 * k), name='tibia'); block(m, n, (12.2 * k, 0, z), (1.4, 1.2, 1.4), jawm, name='claw', edge=0)
    return m


TRIPOD = (('r1', 1, 0), ('l2', -1, 0), ('r3', 1, 0), ('l1', -1, .5), ('r2', 1, .5), ('l3', -1, .5))


def _antlion(m, opt):
    legs = lambda yaw, lift: {'leg_' + n: (lambda t, k=k, p=p: (0, k * yaw * cos(t + p), k * lift * max(0, sin(t + p)))) for n, k, p in TRIPOD}
    jaws = lambda f: {'mand_r': lambda t: (0, f(t), 0), 'mand_l': lambda t: (0, -f(t), 0)}
    loop(m, 'idle', 4, {**{'leg_' + n: (lambda t, p=p: (0, 2 * sin(t + p), 0)) for n, _, p in TRIPOD}, **jaws(lambda t: -4 - 10 * max(0, sin(2 * t))), 'rear': lambda t: (2 * sin(t), 0, 0), 'hi_head': lambda t: (2 * sin(t), 6 * sin(t + .2), 0), 'body+': lambda t: (0, .2 * sin(t), 0), 'root+': NONE})
    loop(m, 'walk', .6, {**legs(20, 24), **jaws(lambda t: -10 - 5 * sin(t)), 'rear': lambda t: (2 * sin(2 * t), 4 * sin(t), 0), 'body+': lambda t: (0, .4 * abs(sin(t)), 0)}, True)
    loop(m, 'chase', .4, {**legs(27, 30), **jaws(lambda t: -22 - 14 * sin(2 * t)), 'hi_head': lambda t: (10, 0, 3 * sin(t)), 'rear': lambda t: (8 + 3 * sin(2 * t), 5 * sin(t), 0), 'body': lambda t: (4, 0, 3 * sin(t)), 'body+': lambda t: (0, .8 * abs(sin(t)), 0)}, True)
    act(m, 'attack', .5, (.16, {'mand_r': (0, -44, 0), 'mand_l': (0, 44, 0), 'body': 10, 'body+': (0, 1, 3), 'hi_head': 8}), (.28, {'mand_r': (0, -40, 0), 'mand_l': (0, 40, 0), 'body': -6, 'body+': (0, 0, -6), 'hi_head': -4}), (.34, {'mand_r': (0, 14, 0), 'mand_l': (0, -14, 0), 'body+': (0, 0, -6), 'hi_head': 12}))
    act(m, 'hurt', .3, (.1, {'body': (8, 0, 8), 'rear': (-10, 0, 0), 'mand_r': (0, -30, 0), 'mand_l': (0, 30, 0)}))
    act(m, 'death', 1.0, (.22, {'root+': (0, 14, 0), 'root': (0, 0, 90)}), (.45, {'root+': (0, 11, 0), 'root': (0, 0, 180)}), (.8, {f'leg_{s}{i}': (0, 0, 40 * k) for s, k in (('r', 1), ('l', -1)) for i in (1, 2, 3)}), stay=True)


# ---------------------------------------------------------------- borers
def borer(m, hide, ring, belly, gum, tooth, glow=None, mandible=None):
    """What shows above ground of something much longer."""
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 0, 0), 'root'), ('seg1', (0, 8, 0), 'body', (-6, 0, 0)), ('seg2', (0, 17, 0), 'seg1', (-16, 0, 0)), ('seg3', (0, 25, 0), 'seg2', (-24, 0, 0)), ('hi_head', (0, 32, 0), 'seg3', (-30, 0, 0)), kind='borer', shadow=(16, 34))
    for n, y, w, h in (('body', -6, 13, 15), ('seg1', 8, 12, 10), ('seg2', 17, 11, 9), ('seg3', 25, 10, 8)):
        b = box(rng, hide, w, h, w); b.front[:, 2:-2] = belly.paint(rng, h, w - 4); m.cube(n, (-w / 2, y, -w / 2), (w, h, w), b, name='segment'); block(m, n, (0, y + h - 3, 0), (w + 1.6, 2.4, w + 1.6), ring, name='ring')
        for k in (1, -1): block(m, n, ((w / 2 + 1.2) * k, y + h - 2.6, 1), (2, 1.4, 1.4), tooth, rot=(0, 0, -22.5 * k), name='spur', edge=0)
    b = box(rng, hide, 10, 6, 10); b.top[:] = gum.paint(rng, 10, 10, True); b.top[3:7, 3:7] = (*rgb(glow or '#0c0a10'), 255); m.cube('hi_head', (-5, 32, -5), (10, 6, 10), b, name='head'); block(m, 'hi_head', (0, 34.6, 0), (11.4, 2, 11.4), ring, name='ring')
    if glow: m.plane('hi_head', (-2, 38.06, -2), (4, 4), sprite("aaaa\nabba\nabba\naaaa", dict(a=glow, b=shift(glow, .14))), axis='y', glow=14, name='throat')
    for i in range(4):
        for d in (-2.4, 0, 2.4): block(m, 'hi_head', (d, 37.6, -4), (1, 1.6, 1), tooth, rot=(0, 90 * i, 0), origin=(0, 37.6, 0), name='tooth', edge=0)
    for i, (x, z) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):  # Four jaws that close over the mouth.
        n = m.bone(f'mand{i}', (5 * x, 37.6, 5 * z), 'hi_head'); mm = mandible or ring; wide = (7, 6, 2.6) if x == 0 else (2.6, 6, 7); small = (4, 3, 2) if x == 0 else (2, 3, 4)
        block(m, n, (5 * x, 37.4, 5 * z), wide, mm, name='jaw'); block(m, n, (4.2 * x, 42.6, 4.2 * z), small, tooth, name='fang', edge=0)
    return m


def petals(f):
    """Jaw n leans outward by f(t)."""
    return {'mand0': lambda t: (-f(t), 0, 0), 'mand2': lambda t: (f(t), 0, 0), 'mand1': lambda t: (0, 0, -f(t)), 'mand3': lambda t: (0, 0, f(t))}


def spread(a):
    return {'mand0': (-a, 0, 0), 'mand2': (a, 0, 0), 'mand1': (0, 0, -a), 'mand3': (0, 0, a)}


def _borer(m, opt):
    wave = lambda a, n, lean=0: {'seg1': lambda t: (lean + a * sin(n * t), 0, a * cos(n * t)), 'seg2': lambda t: (lean + a * sin(n * t - .15), 0, a * cos(n * t - .15)), 'seg3': lambda t: (lean + a * sin(n * t - .3), 0, a * cos(n * t - .3))}
    loop(m, 'idle', 4, {**wave(4, 1), 'body': 0, 'root+': NONE, 'hi_head': lambda t: (4 * sin(t), 12 * sin(t + .2), 0), **petals(lambda t: 14 + 12 * sin(2 * t))})
    # It travels under the surface, with only the crown ploughing through.
    loop(m, 'walk', 1, {**wave(6, 1, -4), 'root+': lambda t: (0, -15 + 1.6 * sin(t), 0), 'body': lambda t: (0, 0, 5 * sin(t)), 'hi_head': lambda t: (14, 0, 0), **petals(lambda t: 4)}, True)
    loop(m, 'chase', .6, {**wave(8, 1, -6), 'root+': lambda t: (0, -13 + 3 * sin(t), 0), 'body': lambda t: (-8, 0, 7 * sin(t)), 'hi_head': lambda t: (16, 0, 0), **petals(lambda t: 26 + 18 * sin(2 * t))}, True)
    act(m, 'attack', .6, (.22, {'root+': (0, 2, 2), 'seg1': 12, 'seg2': 14, 'seg3': 16, 'hi_head': 10, **spread(62)}), (.36, {'body': -22, 'seg1': -22, 'seg2': -14, 'seg3': -2, 'hi_head': 12, **spread(54)}), (.42, {'body': -22, 'seg1': -22, 'seg2': -14, 'hi_head': 8, **spread(-6)}))
    act(m, 'hurt', .3, (.1, {'seg1': (10, 0, 8), 'seg2': (10, 0, 8), 'hi_head': 16, **spread(40)}))
    act(m, 'death', 1.0, (.2, {'seg1': 16, 'seg2': 18, 'seg3': 20, **spread(70)}), (.5, {'body': (0, 0, 14), 'seg1': (-10, 0, 44), 'seg2': (-10, 0, 40), 'seg3': (0, 0, 24), 'hi_head': (30, 0, 10), **spread(60)}), (.9, {'root+': (0, -22, 0), **spread(20)}), stay=True)


# ---------------------------------------------------------------- wasps
def wasp(m, fuzz, band, dark, wing, eye='#3a1014', sting=DARKHORN, glow=None, crest=None):
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 14, 0), 'root'), ('hi_head', (0, 14, -4), 'body'), ('rear', (0, 15, 4), 'body', (26, 0, 0)), ('rear1', (0, 14, 10), 'rear', (14, 0, 0)), kind='wasp', shadow=(12, 12))
    block(m, 'body', (0, 11, 0), (8, 7, 8), fuzz, name='thorax'); shell(m, 'body', (-4, 11, -4), (8, 7, 8), fuzz.but(kind='fur', contrast=1.3), 3, 1.4, .4, .2, name='ruff')
    block(m, 'hi_head', (0, 11.6, -6.6), (6, 6, 5), dark, name='head'); block(m, 'hi_head', (0, 12.6, -9.3), (3, 3.4, .6), band, name='mask', edge=0)
    e = M([shift(eye, -.06), eye, shift(eye, .1), shift(eye, .22)], 'smooth')
    for k in (1, -1):
        block(m, 'hi_head', (3 * k, 12.6, -7), (2, 4.4, 4.4), e, name='eye', edge=0, glow=10 if glow else 0); block(m, 'hi_head', (1.2 * k, 10.8, -9), (1.2, 1.6, 1.6), band, name='mandible', edge=0)
        n = m.loose('feeler_' + ('r' if k > 0 else 'l'), (1.4 * k, 17, -8), 'hi_head', (8, 0, 4 * k), beats=2, phase=.1 * k); block(m, n, (1.6 * k, 17, -9), (.8, 4, .8), dark, rot=(-28, 0, -14 * k), name='feeler', edge=0); block(m, n, (2.6 * k, 20, -12), (.8, .8, 4), dark, name='feeler', edge=0)
    for bone, w, z, d, mat in (('rear', 5, 4, 2, dark), ('rear', 8, 5.6, 2.6, band), ('rear', 8.6, 8, 2.4, dark), ('rear1', 8, 10.2, 2.6, band), ('rear1', 6.6, 12.6, 2.4, dark), ('rear1', 5, 14.8, 2.4, band), ('rear1', 3, 17, 2, dark)): block(m, bone, (0, 15 - w / 2, z + d / 2), (w, w, d), mat, name='abdomen', edge=0)
    block(m, 'rear1', (0, 14.4, 20.6), (1.2, 1.2, 4), sting, name='sting', edge=0, glow=glow or 0)
    for s, k in (('r', 1), ('l', -1)):
        for n, z, w, d, yaw in (('wing_', -1.6, 15, 6, 12), ('wing2_', 1.8, 10, 5, 34)):
            m.bone(n + s, (2.4 * k, 18.4, z), 'body', (0, -yaw * k, 0)); art = wing.paint(rng, d, w, True)
            for i in range(w):
                half = d / 2 * math.sin(math.pi * min(1, (i + 1.4) / (w + 1)) ** .8) + .6
                for j in range(d):
                    if abs(j - (d - 1) / 2) > half: art[j, i] = 0
                    elif j == 0 or (i + 2 * j) % 5 == 0: art[j, i, :3] = wing.ramp[0]
            m.plane(n + s, (2.4 * k if k > 0 else -2.4 - w, 18.4, z - d / 2), (w, d), art if k > 0 else art[:, ::-1], axis='y', name='wing')
        for i, z in enumerate((-2.4, .2, 2.8)):
            n = m.loose(f'shank_{s}{i}', (3 * k, 11.4, z), 'body', (6, 0, 3 * k), phase=i * .2, rot=(16 + 8 * i, 0, 10 * k)); block(m, n, (3.4 * k, 7, z), (1.2, 5, 1.2), dark, name='shank', edge=0); block(m, n, (3.8 * k, 3.6, z - .6), (1, 4, 1), band if i == 1 else dark, rot=(-18, 0, 0), name='shank', edge=0)
    if crest is not None: crest(m)
    return m


def buzz(m, name, length, pose, amp=38):
    """Wings beat five times a second on top of the given pose."""
    n = round(length / .2); beat = lambda k, p, a: (lambda t: (0, 0, k * (8 + a * sin(n * t + p))))
    loop(m, name, length, {**pose, 'wing_r': beat(1, 0, amp), 'wing_l': beat(-1, 0, amp), 'wing2_r': beat(1, .2, amp * .8), 'wing2_l': beat(-1, .2, amp * .8)}, name != 'idle', step=.05)


def _wasp(m, opt):
    buzz(m, 'idle', 1.2, {'body+': lambda t: (0, .9 * sin(t), 0), 'body': lambda t: (2 * sin(t), 0, 2 * cos(t)), 'hi_head': lambda t: (2, 6 * sin(t), 0), 'rear': lambda t: 4 * sin(t), 'rear1': lambda t: 5 * sin(t - .2), 'root+': NONE})
    buzz(m, 'walk', .8, {'body+': lambda t: (0, 1 * sin(t), 0), 'body': lambda t: (-14 + 2 * sin(t), 0, 4 * sin(t)), 'hi_head': 12, 'rear': lambda t: 8 + 4 * sin(t)}, 42)
    buzz(m, 'chase', .6, {'body+': lambda t: (.8 * sin(t), 1.2 * sin(2 * t), 0), 'body': lambda t: (-24 + 3 * sin(t), 0, 7 * sin(t)), 'hi_head': 20, 'rear': lambda t: -6 + 5 * sin(2 * t), 'rear1': 10}, 46)
    act(m, 'attack', .4, (.12, {'body': 20, 'body+': (0, 2, 3), 'rear': 20}), (.22, {'body': 46, 'body+': (0, 2, -6), 'rear': 44, 'rear1': 40, 'hi_head': -24}))
    act(m, 'hurt', .3, (.1, {'body': (10, 20, 20), 'rear': 30}))
    act(m, 'death', 1.0, (.3, {'root': (0, 200, 40), 'root+': (0, -2, 0), 'wing_r': (0, 0, 60), 'wing_l': (0, 0, -60)}), (.55, {'root': (0, 320, 180), 'root+': (0, 8, 0), 'rear': 50, 'rear1': 40}), (.65, {'root+': (0, 10, 0)}), (.75, {'root+': (0, 8, 0), 'wing_r': (0, 0, -10), 'wing_l': (0, 0, 10)}), stay=True)


# ---------------------------------------------------------------- imps
IMP_FACE = """
........
kk....kk
.kk..kk.
.ew..we.
........
kllllllk
.kkkkkk."""


def imp(m, skin, belly, wing, horn, eye, flame=None, cloth=None):
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 8, 0), 'root'), ('hi_head', (0, 15, 0), 'body'), ('arm_r', (4, 14, 0), 'body'), ('arm_l', (-4, 14, 0), 'body'), ('tail0', (0, 8.4, 2), 'body', (24, 0, 0)), ('tail1', (0, 8.4, 8), 'tail0', (-40, 0, 0)), kind='imp', shadow=(10, 22))
    b = box(rng, skin, 6, 7, 4); b.front[1:, 1:-1] = belly.paint(rng, 6, 4); m.cube('body', (-3, 8, -2), (6, 7, 4), b, name='torso')
    h = box(rng, skin, 8, 7, 7); stamp(h.front, IMP_FACE, dict(k=skin.ramp[0], l=eye, e=eye, w='#fffbe8')); m.cube('hi_head', (-4, 15, -4), (8, 7, 7), h, name='head'); m.plane('hi_head', (-4, 15, -4.04), (8, 7), sprite(IMP_FACE.replace('k', '.'), dict(l=eye, e=eye, w='#fffbe8')), glow=14, name='eyes'); m.cubes[-1].faces = ('north',)
    block(m, 'hi_head', (0, 17, -4.8), (1.6, 2, 1.6), skin, name='nose', edge=0)
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'
        block(m, 'hi_head', (3 * k, 21, -1.6), (2, 3, 2), horn, rot=(0, 0, -16 * k), name='horn', edge=0); block(m, 'hi_head', (4 * k, 23.4, -2.2), (1.3, 3, 1.3), horn, rot=(-14, 0, 10 * k), name='horn', edge=0); block(m, 'hi_head', (5.8 * k, 17.4, -.4), (4.4, 2.6, 1), skin, rot=(0, 18 * k, 20 * k), name='ear', edge=0)
        block(m, 'arm_' + s, (4.6 * k, 8, 0), (2, 6.4, 2), skin, name='arm', edge=0); block(m, 'arm_' + s, (4.6 * k, 6.4, -.4), (2.6, 2, 2.8), skin, name='hand', edge=0)
        for d in (-.9, .9): block(m, 'arm_' + s, (4.6 * k + d, 5.2, -1), (.8, 1.6, .8), horn, name='claw', edge=0)
        n = m.loose('shank_' + s, (1.6 * k, 8.4, 0), 'body', (9, 0, 2 * k), phase=.1 * k, rot=(22, 0, 4 * k)); block(m, n, (1.7 * k, 4.6, 0), (2.4, 4.4, 2.6), skin, name='thigh', edge=0); block(m, n, (1.7 * k, 1.6, .6), (1.6, 3.4, 1.6), skin, rot=(-24, 0, 0), name='shin', edge=0); block(m, n, (1.7 * k, .8, -.6), (2.4, 1.2, 2.8), horn, name='hoof', edge=0)
    wings(m, wing, at=(0, 14, 2), w=14, h=13, shape='bat', amp=10, y_rot=24)
    block(m, 'tail0', (0, 8, 5), (1.4, 1.4, 6.4), skin, name='tail', edge=0); block(m, 'tail1', (0, 8, 10.6), (1.2, 1.2, 5.6), skin, name='tail', edge=0); m.plane('tail1', (-2.5, 8.6, 12.4), (5, 5), sprite("..s..\n.sss.\nsssss\n..s..\n..s.."[::1], dict(s=horn.ramp[2]))[::-1], axis='y', name='spade')
    if flame:
        for k, b in ((1, 'arm_r'), (-1, 'arm_l')): n = m.loose('flame_' + b[-1], (4.6 * k, 5, -1), b, (0, 0, 16), beats=4); card(m, n, (4.6 * k, 1, -1), sprite(".a...\n.ab..\nabba.\nabcba\n.bcb.", dict(a=flame[0], b=flame[1], c=flame[2])), 45, cross=True, glow=15, name='flame')
    return m


def _imp(m, opt):
    flap = lambda a, n, y=0: {'wing_r': lambda t: (0, y + a * sin(n * t), 6 * cos(n * t)), 'wing_l': lambda t: (0, -y - a * sin(n * t), -6 * cos(n * t))}
    loop(m, 'idle', 2, {**flap(30, 4), 'body+': lambda t: (0, 1.4 * sin(2 * t), 0), 'body': lambda t: (-4 + 2 * sin(t), 0, 2 * sin(t)), 'hi_head': lambda t: (2, 10 * sin(t), 8 * sin(t)), 'arm_r': lambda t: (30 + 6 * sin(t), 0, 18), 'arm_l': lambda t: (30 - 6 * sin(t), 0, -18), 'tail0': lambda t: (0, 14 * sin(t), 0), 'tail1': lambda t: (0, 22 * sin(t - .15), 0), 'root+': NONE}, step=.1)
    loop(m, 'walk', 1, {**flap(34, 2), 'body+': lambda t: (0, 1.4 * sin(2 * t), 0), 'body': lambda t: (-22, 0, 4 * sin(t)), 'hi_head': lambda t: (18, 0, 0), 'arm_r': -20, 'arm_l': -20, 'tail0': lambda t: (-10, 12 * sin(t), 0), 'tail1': lambda t: (0, 18 * sin(t), 0)}, True)
    loop(m, 'chase', .4, {**flap(38, 1), 'body+': lambda t: (0, 1.2 * sin(t), 0), 'body': lambda t: (-32, 0, 5 * sin(t)), 'hi_head': lambda t: (28, 0, 4 * sin(t)), 'arm_r': lambda t: (96 + 12 * sin(t), 0, 14), 'arm_l': lambda t: (96 - 12 * sin(t), 0, -14), 'tail0': lambda t: (-20, 12 * sin(t), 0)}, True)
    act(m, 'attack', .5, (.14, {'arm_r': (170, 0, 20), 'body': 10}), (.26, {'arm_r': (40, 0, -30), 'arm_l': (150, 0, -10), 'body': (-30, 24, 0)}), (.36, {'arm_l': (30, 0, 30), 'arm_r': (30, 0, 0), 'body': (-30, -20, 0)}))
    act(m, 'hurt', .3, (.1, {'body': (16, 20, 14), 'hi_head': -14}))
    act(m, 'death', 1.0, (.3, {'root': (0, 140, 60), 'arm_r': (150, 0, 60), 'arm_l': (150, 0, -60), 'wing_r': (0, 60, 0), 'wing_l': (0, -60, 0)}), (.6, {'root': (-84, 260, 0), 'root+': (0, 2, 0)}), (.7, {'root+': (0, 4, 0)}), (.8, {'root+': (0, 2, 0)}), stay=True)


# ---------------------------------------------------------------- harpies
def quills(rng, mat, w, h, tip=None, long=.5):
    """A wing card: coverts above, separate flight feathers below. Column 0 is the shoulder."""
    art = mat.paint(rng, h, w)
    for i in range(w):
        u = i / (w - 1); end = h * (1 - long * (1 - u) * .5) - (i % 3 == 2) * 1.6 - (i % 3 == 0) * .6; start = h * .18 * (1 - math.sin(math.pi * min(1, u * .8 + .2)))
        for j in range(h):
            if j > end or j < start: art[j, i] = 0
            elif i % 3 == 2 and j > h * .45: art[j, i, :3] = mat.ramp[1]
            elif tip is not None and j > end - 3: art[j, i, :3] = tip.ramp[min(len(tip.ramp) - 1, 1 + i % 3)]
            elif j < start + 2: art[j, i, :3] = mat.ramp[-1]
    return art


def harpy(m, plumage, breast, wing, tipm, beak, eye, crest=None, sash=None):
    """Owl's head, eagle's wings and feet. Nothing human but the stare."""
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 12, 0), 'root'), ('hi_head', (0, 24, 0), 'body'), ('wing_r', (4, 22.6, .6), 'body'), ('wing_l', (-4, 22.6, .6), 'body'), ('tip_r', (17, 22.6, .6), 'wing_r'), ('tip_l', (-17, 22.6, .6), 'wing_l'), ('tail0', (0, 13, 3), 'body', (26, 0, 0)), kind='harpy', shadow=(14, 33))
    b = box(rng, plumage, 8, 12, 7); b.front[:, 1:-1] = breast.paint(rng, 12, 6)
    for y in range(2, 12, 3):
        for x in range(1 + y % 2, 7, 2): b.front[y, x, :3] = breast.ramp[1]
    m.cube('body', (-4, 12, -3.5), (8, 12, 7), b, name='torso'); shell(m, 'body', (-4, 12, -3.5), (8, 12, 7), plumage, 3.4, 1.6, .5, .3, name='ruff')
    h = box(rng, plumage, 9, 8, 8); m.cube('hi_head', (-4.5, 24, -4.5), (9, 8, 8), h, name='head')
    disc = box(rng, breast, 8, 7, 1); m.cube('hi_head', (-4, 24.4, -5.1), (8, 7, 1), disc, name='face'); m.plane('hi_head', (-4, 24.4, -5.16), (8, 7), sprite("k......k\n.k....k.\n.ee..ee.\n.ep..pe.\n........\n........\n........", dict(k=plumage.ramp[0], e=eye, p='#15131a')), name='mask'); m.cubes[-1].faces = ('north',)
    m.plane('hi_head', (-4, 24.4, -5.2), (8, 7), sprite("........\n........\n.ee..ee.\n.e....e.\n........\n........\n........", dict(e=eye)), glow=12, name='eyes'); m.cubes[-1].faces = ('north',)
    block(m, 'hi_head', (0, 25.4, -6), (2, 2.6, 2), beak, name='beak', edge=0); block(m, 'hi_head', (0, 24.6, -6.6), (1.2, 1.4, 1.2), beak, name='hook', edge=0)
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; a = quills(rng, wing, 14, 14, tipm, .4); c = quills(rng, wing, 14, 15, tipm, -.3)
        for i in range(14):  # The outer hand sweeps to a point.
            c[max(0, round(15 - i * .5)):, i] = 0
        m.plane('wing_' + s, (4 if k > 0 else -18, 10.6, .6), (14, 14), a if k > 0 else a[:, ::-1], name='wing'); m.plane('tip_' + s, (17 if k > 0 else -31, 9.4, .7), (14, 15), c if k > 0 else c[:, ::-1], name='wing'); block(m, 'wing_' + s, (10 * k, 21.4, .6), (13, 2, 2), plumage, name='arm', edge=0); block(m, 'tip_' + s, (22 * k, 21.6, .6), (10, 1.4, 1.4), plumage, name='arm', edge=0)
        card(m, 'hi_head', (3.4 * k, 31, -1), rising(rng, crest or plumage, 3, 5, .6), 20 * k, rot=(-18, 20 * k, -24 * k), name='tuft')
        n = m.loose('shank_' + s, (2.2 * k, 13, 0), 'body', (8, 0, 2 * k), phase=.12 * k, rot=(16, 0, 0)); block(m, n, (2.2 * k, 7.6, 0), (4, 6, 4.4), plumage, name='thigh'); block(m, n, (2.2 * k, 3.4, .4), (1.6, 5, 1.6), beak, name='shank', edge=0)
        for dx, dz, r in ((-1.2, -1.8, 22), (0, -2.2, 0), (1.2, -1.8, -22), (0, 2.4, 0)): block(m, n, (2.2 * k + dx, 2.4, dz), (1, 1.4, 3), beak, rot=(14 if dz < 0 else -14, r, 0), name='toe', edge=0); block(m, n, (2.2 * k + dx * 1.7, 1.2, dz * 1.8), (.8, 1.6, .8), DARKHORN, name='talon', edge=0)
    fan = quills(rng, wing, 11, 11, tipm, 0); m.plane('tail0', (-5.5, 13, 3), (11, 11), fan[::-1], axis='y', name='tail')
    if sash is not None: shell(m, 'body', (-4, 12, -3.5), (8, 12, 7), sash, 2, .8, .62, .1, top=False, cut=None, name='collar')
    return m


def _harpy(m, opt):
    flap = lambda a, n, base=8, y=0: {'wing_r': lambda t: (0, y, base + a * sin(n * t)), 'wing_l': lambda t: (0, -y, -base - a * sin(n * t)), 'tip_r': lambda t: (0, y, a * 1.1 * sin(n * t - .16)), 'tip_l': lambda t: (0, -y, -a * 1.1 * sin(n * t - .16))}
    loop(m, 'idle', 2, {**flap(32, 2, 10, 10), 'body+': lambda t: (0, -1.8 * sin(2 * t), 0), 'body': lambda t: (-4 + 2 * sin(2 * t), 0, 0), 'hi_head': lambda t: (4 - 2 * sin(2 * t), 14 * sin(t), 0), 'tail0': lambda t: 6 * sin(2 * t), 'root+': NONE}, step=.1)
    loop(m, 'walk', 1, {**flap(34, 1, 8, 14), 'body+': lambda t: (0, -1.8 * sin(t), 0), 'body': lambda t: (-30 + 3 * sin(t), 0, 0), 'hi_head': lambda t: (26 - 3 * sin(t), 0, 0), 'tail0': lambda t: 16 + 6 * sin(t)}, True)
    loop(m, 'chase', .7, {**flap(42, 1, 8, 18), 'body+': lambda t: (0, -2 * sin(t), 0), 'body': lambda t: (-42 + 4 * sin(t), 0, 4 * sin(t)), 'hi_head': lambda t: (38, 0, 0), 'tail0': lambda t: 24 + 6 * sin(t)}, True)
    act(m, 'attack', .5, (.16, {'body': 26, 'body+': (0, 3, 2), 'shank_r': 30, 'shank_l': 30, 'wing_r': (0, 10, 50), 'wing_l': (0, -10, -50)}), (.3, {'body': 34, 'body+': (0, 0, -6), 'shank_r': 64, 'shank_l': 56, 'wing_r': (0, 20, -14), 'wing_l': (0, -20, 14), 'hi_head': -18}))
    act(m, 'hurt', .3, (.1, {'body': (12, 0, 16), 'wing_r': (0, 0, 44), 'wing_l': (0, 0, -20)}))
    act(m, 'death', 1.0, (.25, {'root': (20, 80, 20), 'wing_r': (0, 0, 70), 'wing_l': (0, 0, -70)}), (.55, {'root': (88, 160, 0), 'root+': (0, 3, 0), 'wing_r': (0, 0, 20), 'wing_l': (0, 0, -20), 'tip_r': (0, 0, 20), 'tip_l': (0, 0, -20)}), (.65, {'root': (80, 160, 0)}), (.75, {'root': (88, 160, 0)}), stay=True)


EXTRA.update(mimic=_mimic, snapper=_snapper, antlion=_antlion, borer=_borer, wasp=_wasp, imp=_imp, harpy=_harpy)
