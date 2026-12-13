"""Creatures with a body of their own: newtfolk, tortoises, golems and sporelings."""
from kit import *
from poses import act, loop, turns

DARK = M(['#100e14', '#1c1820'], 'smooth')
NONE = (0, 0, 0)


def look(m, bone, x, y, z, w, h, eye, level=13, side=False, white='#fffbe8', slit=False):
    """A pair of eyes on the front of a head, or on its flanks. (x, y) is the outer lower corner of the right eye, z the face."""
    e = eye if isinstance(eye, (list, tuple)) else (eye, shift(eye, .14))
    if slit: white = e[0]
    for k in (1, -1):
        rows = [''.join('w' if j == 0 and i == (w - 1 if k > 0 else 0) else 'e' for i in range(w)) for j in range(h)]
        if slit: rows = [''.join('p' if i == w // 2 else c for i, c in enumerate(r)) for r in rows]
        art = sprite('\n'.join(rows), dict(e=e[0], w=white or e[1], p='#15131a'))
        if side:
            m.plane(bone, (x * k + .04 * k, y, z), (w, h), art[:, ::-1] if k > 0 else art, axis='x', glow=level, name='eye')
        else:
            m.plane(bone, (x - w if k > 0 else -x, y, z - .04), (w, h), art, glow=level, name='eye'); m.cubes[-1].faces = ('north',)


def bare(m, *bones, kind, shadow):
    m.kind, m.face, m.shadow = kind, None, shadow
    for name, pivot, parent, *rot in bones:
        m.bone(name, pivot, parent, *rot)


def blotch(rng, b, mat, share=.3, size=2.2, low=1.):
    """Soft patches over the upper part of a box."""
    for view in (b.top, b.side[:max(1, round(b.h * low))]):
        if view.size:
            field = noise(rng, *view.shape[:2], size, size); mask = (field > np.quantile(field, 1 - share)) & (view[..., 3] > 0)
            view[mask] = mat.paint(rng, *view.shape[:2], True)[mask]
    return b


def fall(m, side=1, late=.42, drop=2):
    """Topples to its side."""
    act(m, 'death', 1.0, (.16, {'root': (0, 0, 20 * side)}), (late, {'root': (0, 0, 90 * side), 'root+': (0, drop, 0)}), (late + .08, {'root': (0, 0, 85 * side)}), (late + .15, {'root': (0, 0, 90 * side)}), stay=True)


# ---------------------------------------------------------------- newtfolk
def newt(m, skin, belly, frill, eye='#ffcf3f', spots=None, tailfin=None, toes=None, webs=None):
    """An upright salamander: wide mouth, eyes on the corners of the head, a fan of gills and a heavy tail."""
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 8, 1), 'root'), ('hi_head', (0, 18, -.5), 'body'), ('jaw', (0, 19, -1), 'hi_head'), ('arm_r', (5.6, 16.6, 0), 'body'), ('arm_l', (-5.6, 16.6, 0), 'body'),
         ('leg_r', (2.8, 8, 1), 'root'), ('leg_l', (-2.8, 8, 1), 'root'), ('tail0', (0, 10, 3), 'body', (30, 0, 0)), ('tail1', (0, 10, 9), 'tail0', (-6, 0, 0)), ('tail2', (0, 10, 15), 'tail1', (-16, 0, 0)), kind='newt', shadow=(10, 26))
    toes = toes or belly
    coat = lambda w, h, d, share=.3: blotch(rng, box(rng, skin, w, h, d), spots, share) if spots is not None else box(rng, skin, w, h, d)
    b = coat(9, 11, 6); b.front[2:, 1:-1] = belly.paint(rng, 9, 7); b.bottom[:] = belly.paint(rng, 6, 9, True, -.1); m.cube('body', (-4.5, 7.6, -2.6), (9, 11, 6), b, name='torso')
    block(m, 'body', (0, 7, .6), (8, 3, 5.4), skin, name='hips')
    h = coat(11, 4, 8, .24); m.cube('hi_head', (-5.5, 19, -7), (11, 4, 8), h, name='head'); s = coat(9, 3, 2, .1); m.cube('hi_head', (-4.5, 19, -9), (9, 3, 2), s, name='snout')
    j = box(rng, belly, 11, 2, 8); j.top[:] = M(['#6e2436', '#9c4254', '#c46a76'], 'smooth').paint(rng, 8, 11, True); m.cube('jaw', (-5.5, 17, -7), (11, 2, 8), j, inflate=-.06, name='jaw'); block(m, 'jaw', (0, 17.2, -8), (9, 1.6, 2), belly, name='jaw', edge=0)
    for k in (1, -1):
        block(m, 'hi_head', (4.4 * k, 21.4, -5), (4, 4, 4), skin, name='lid'); block(m, 'hi_head', (1.3 * k, 21.4, -9.1), (.8, .6, .4), M([skin.ramp[0]] * 2, 'smooth'), name='nostril', edge=0)
    look(m, 'hi_head', 6.04, 22, -7, 3, 2, eye, slit=True); look(m, 'hi_head', 6.44, 22, -7, 1, 2, eye, side=True, white=None)
    for k in (1, -1):
        side = 'r' if k > 0 else 'l'
        art = sprite(".....ff.\nff..ffhf\n.fsffss.\nssssshf.\n.fssff..\nff..ff..", dict(s=frill.ramp[1], f=frill.ramp[len(frill.ramp) // 2], h=frill.ramp[-1]))
        for i, (y, tilt, yaw) in enumerate(((21.6, 40, -26), (20, 8, -32), (18.4, -22, -26))):
            g = m.loose(f'frill_{side}{i}', (5 * k, y, -.4), 'hi_head', (0, 9 * k, 7 * k), phase=i * .14, rot=(0, yaw * k, tilt * k)); m.plane(g, (5 * k if k > 0 else -13, y - 3, -.4), (8, 6), art if k > 0 else art[:, ::-1], name='frill')
        n = 'arm_' + side; m.cube(n, (6 * k - 1.5, 9, -1.4), (3, 9, 3), coat(3, 9, 3, .2), name='arm'); block(m, n, (6 * k, 7, -.4), (4, 2.4, 4), toes, name='hand')
        for dx in (-1.4, 0, 1.4): block(m, n, (6 * k + dx, 5.8, -1.7), (1, 1.8, 1.2), toes, name='finger', edge=0)
        n = 'leg_' + side; m.cube(n, (3.4 * k - 2, 3.4, -1.2), (4, 6, 5), coat(4, 6, 5, .2), name='thigh'); block(m, n, (3.6 * k, .6, 1.6), (3, 4, 3), skin, name='shin'); block(m, n, (3.9 * k, 0, -.8), (5, 1.2, 6), toes, name='foot', edge=0)
        for dx in (-2, 0, 2): block(m, n, (3.9 * k + dx, 0, -4.6), (1.3, 1, 2.2), toes, name='toe', edge=0)
        if webs is not None: m.plane(n, (3.9 * k - 2.4, .5, -5), (5, 2), webs.paint(rng, 2, 5, True), axis='y', name='web')
    for bone, y, z, w, t, l in (('tail0', 7.4, 2.4, 5, 5, 7), ('tail1', 8, 9, 4, 4, 6), ('tail2', 8.6, 14.8, 2, 3, 7)):
        m.cube(bone, (-w / 2, y, z), (w, t, l), coat(w, t, l, .22), name='tail')
        if tailfin is not None: fin(m, bone, (0, y + t - .2, z), tailfin, l, 3 if bone == 'tail0' else 4, sweep=.4, axis='x', ray=tailfin.ramp[1]); fin(m, bone, (0, y - 1.8, z), tailfin, l, 2, sweep=.1, axis='x', ray=tailfin.ramp[1])
    return m


def _newt(m, opt):
    ar, al = opt.get('arm_r', 18), opt.get('arm_l', 18)
    loop(m, 'idle', 4, {'body': lambda t: (-6 + 1.4 * sin(t), 0, 0), 'hi_head': lambda t: (5 + 2 * sin(2 * t), 9 * sin(t + .1), 0), 'jaw': lambda t: (-1.5 - 1.5 * sin(2 * t), 0, 0), 'arm_r': lambda t: (ar + 3 * sin(t), 0, 4), 'arm_l': lambda t: (al - 3 * sin(t), 0, -4),
                        'tail0': lambda t: (0, 9 * sin(t), 0), 'tail1': lambda t: (0, 12 * sin(t - .12), 0), 'tail2': lambda t: (0, 15 * sin(t - .24), 0), 'leg_r': 0, 'leg_l': 0, 'root+': NONE})

    def gait(amp, lean, sway, arms, wag, drop=0):
        return {'leg_r': lambda t: (amp * sin(t), 0, 0), 'leg_l': lambda t: (-amp * sin(t), 0, 0), 'body': lambda t: (lean, sway * sin(t), sway * .7 * sin(t)), 'hi_head': lambda t: (5 - lean * .75, -sway * sin(t), -sway * .5 * sin(t)), **arms,
                'tail0': lambda t: (lean * .5, wag * sin(t - .1), 0), 'tail1': lambda t: (0, wag * 1.2 * sin(t - .22), 0), 'tail2': lambda t: (0, wag * 1.4 * sin(t - .34), 0), 'root+': lambda t: (0, drop + .9 * abs(cos(t)) - .4, 0)}
    loop(m, 'walk', .9, gait(36, -12, 9, {'arm_r': lambda t: (ar - (18 if ar < 40 else 4) * sin(t), 0, 6), 'arm_l': lambda t: (al + (18 if al < 40 else 4) * sin(t), 0, -6)}, 16), True)
    loop(m, 'chase', .6, {**gait(50, -32, 10, {'arm_r': lambda t: (max(ar, 44) + 20 * sin(2 * t), 0, 14), 'arm_l': lambda t: (max(al, 44) - 20 * sin(2 * t), 0, -14)}, 22, -.6), 'jaw': lambda t: (-18 - 8 * sin(2 * t), 0, 0)}, True)
    loop(m, 'aggro', 1.2, {'jaw': lambda t: (-14 - 6 * sin(t), 0, 0), 'arm_r': lambda t: (max(ar, 40) + 4 * sin(t), 0, 16), 'arm_l': lambda t: (max(al, 40) - 4 * sin(t), 0, -16)})
    act(m, 'attack', .5, (.14, {'body': (6, -18, 0), 'arm_r': (140, 0, 20), 'arm_l': (60, 0, -18), 'jaw': -30, 'hi_head': 10}), (.26, {'body': (-30, 16, 0), 'arm_r': (34, 0, -24), 'arm_l': (120, 0, -20), 'jaw': -34, 'hi_head': 16, 'body+': (0, 0, -3)}),
        (.36, {'body': (-30, -10, 0), 'arm_r': (26, 0, -20), 'arm_l': (34, 0, 22), 'jaw': 2, 'hi_head': 12, 'body+': (0, 0, -3)}))
    act(m, 'hurt', .3, (.1, {'body': (12, 8, 8), 'jaw': -26, 'tail0': (0, 30, 0)}))
    act(m, 'death', 1.0, (.14, {'root': (0, 0, -10), 'jaw': -34, 'arm_r': (60, 0, 40), 'arm_l': (60, 0, -40)}), (.44, {'root': (88, 0, 0), 'root+': (0, 4, 8), 'tail0': (-30, 0, 0), 'hi_head': -20, 'arm_r': (20, 0, 80), 'arm_l': (20, 0, -80)}), (.5, {'root': (82, 0, 0)}), (.56, {'root': (88, 0, 0)}), stay=True)


# ---------------------------------------------------------------- tortoises
def scutes(rng, b, mat, rim, cell=5):
    """Shell plates: a dark seam around each, growth rings inside."""
    rim = rgb(rim)
    for view, top in ((b.side, False), (b.top, True)):
        h, w = view.shape[:2]
        for y in range(h):
            for x in range(w):
                if not view[y, x, 3]: continue
                row = y // cell if top else 0
                i, j = (x + (cell // 2 if row % 2 else 0)) % cell, y % cell if top else y + 1
                edge = min(i, cell - 1 - i, j if top else 9, (cell - 1 - j) if top else 9)
                view[y, x, :3] = rim if i == 0 or top and j == 0 else mat.ramp[min(len(mat.ramp) - 1, 2 + (edge + (1 if rng.random() < .18 else 0)))]
    return b


def tortoise(m, shellm, rim, skin, belly, eye='#1a1512', claws=DARKHORN):
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 8, 0), 'root'), ('hi_head', (0, 6.5, -9), 'body'), ('jaw', (0, 6.4, -13), 'hi_head'), ('tail0', (0, 5, 9), 'body'), *(('leg_' + n, (x, 5.4, z), 'body') for n, x, z in (('rf', 6.4, -6.4), ('lf', -6.4, -6.4), ('rb', 6.4, 6.6), ('lb', -6.4, 6.6))), kind='tortoise', shadow=(18, 15))
    for (w, h, d), y in (((18, 4, 20), 5), ((15, 4, 16), 9), ((10, 2, 11), 13)):
        b = scutes(rng, box(rng, shellm, w, h, d), shellm, rim); m.cube('body', (-w / 2, y, -d / 2), (w, h, d), b, name='shell')
    block(m, 'body', (0, 4.4, 0), (19, 1.6, 21), M([shift(rim, .02), shift(rim, .12), shift(rim, .2)], 'bone'), name='lip', edge=0); block(m, 'body', (0, 3, 0), (14, 2, 16), belly, name='plastron')
    block(m, 'hi_head', (0, 5, -11), (4, 4, 5), skin, name='neck'); h = box(rng, skin, 6, 5, 6); m.cube('hi_head', (-3, 5.6, -18), (6, 5, 6), h, name='head'); block(m, 'hi_head', (0, 6.8, -18.6), (4, 3, 1.4), claws, name='beak', edge=0); block(m, 'jaw', (0, 4.8, -15.4), (5, 1.4, 6), belly, name='jaw', edge=0)
    look(m, 'hi_head', 3.02, 8, -16.6, 2, 2, eye, 0, side=True)
    for k in (1, -1): block(m, 'hi_head', (2.6 * k, 10, -15.6), (1.6, 1, 3), skin, name='brow', edge=0)
    for n, x, z in (('rf', 6.4, -6.4), ('lf', -6.4, -6.4), ('rb', 6.4, 6.6), ('lb', -6.4, 6.6)):
        block(m, 'leg_' + n, (x, 0, z), (5, 6, 5), skin, name='leg')
        for dx in (-1.7, 0, 1.7): block(m, 'leg_' + n, (x + dx, 0, z - 2.8), (1.1, 1.2, 1), claws, name='claw', edge=0)
    block(m, 'tail0', (0, 4, 11), (3, 3, 4), skin, name='tail', edge=0); block(m, 'tail0', (0, 4.4, 14), (1.6, 1.6, 3), skin, name='tail', edge=0)
    return m


GAIT = dict(rf=0, lb=.1, lf=.5, rb=.6)


def _tortoise(m, opt):
    loop(m, 'idle', 4, {'hi_head': lambda t: (3 * sin(t), 12 * sin(t), 0), 'hi_head+': lambda t: (0, 0, -.5 + .5 * sin(t)), 'jaw': lambda t: 3 * max(0, sin(2 * t)), 'body+': lambda t: (0, .25 * sin(t), 0), 'tail0': lambda t: (0, 10 * sin(2 * t), 0), 'body': 0, **{'leg_' + n: 0 for n in GAIT}})
    step = lambda amp, lift: {'leg_' + n: (lambda t, p=p: (amp * sin(t + p), 0, 0)) for n, p in GAIT.items()}
    loop(m, 'walk', 1.2, {**step(28, 0), 'body': lambda t: (1.5 * sin(2 * t), 0, 4 * sin(t)), 'hi_head': lambda t: (2, 5 * sin(t), -4 * sin(t)), 'tail0': lambda t: (0, 14 * sin(t), 0)}, True)
    loop(m, 'chase', .6, {**step(38, 0), 'body': lambda t: (3 * sin(2 * t) - 3, 0, 5 * sin(t)), 'hi_head': lambda t: (10, 4 * sin(t), -5 * sin(t)), 'hi_head+': (0, .5, -2.4), 'jaw': lambda t: 14 + 8 * sin(2 * t), 'tail0': lambda t: (0, 18 * sin(t), 0)}, True)
    act(m, 'attack', .5, (.16, {'hi_head+': (0, 0, 4), 'hi_head': 6, 'jaw': 24, 'body': 5}), (.28, {'hi_head+': (0, 1, -5), 'hi_head': 4, 'jaw': 26, 'body': -5}), (.34, {'hi_head+': (0, 1, -5), 'jaw': -2, 'hi_head': -6}))
    act(m, 'hurt', .3, (.1, {'hi_head+': (0, -.5, 5), 'body': (6, 0, 5)}))
    away = {'hi_head+': (0, -1, 8), 'hi_head*': (.5, .5, .4), **{f'leg_{n}*': (.8, .2, .8) for n in GAIT}, **{f'leg_{n}+': (0, 1, 0) for n in GAIT}}
    act(m, 'death', 1.0, (.2, {'body+': (0, 10, 0), 'body': (0, 0, 70), **away}), (.46, {'body+': (0, 0, 0), 'body': (0, 0, 180)}), (.6, {'body': (0, 0, 168)}), (.75, {'body': (0, 0, 188)}), (.9, {'body': (0, 0, 180)}), stay=True)


# ---------------------------------------------------------------- golems
# Height, width and limb thickness against the Boulder Golem.
STATURES = dict(boulder=(1, 1, 1), squat=(.77, 1.1, 1.2), lanky=(1.26, .74, .68), heaped=(.88, 1.2, 1.06))

plain_bare, plain_block = bare, block


def golem(m, rock, dark, eye, trim=None, level=14, stature='boulder'):
    """Boulders that hold together around one lit eye slot. The fists hang almost to the ground."""
    rng = m.rng
    tall, wide, thick = STATURES[stature]
    # A limb hangs from the edge of the chest whatever its own thickness.
    gap = lambda x: x if abs(x) < 3 else math.copysign(abs(x) * wide + (thick - wide) * 2, x)
    chest = {'body'}

    def bare(m, *bones, **kw):
        # The head keeps its size, so it sits on the shoulders instead of moving in proportion.
        bones = [(n, at if at == NONE else (gap(at[0]), at[1] * tall, at[2] * (wide if n == 'hi_head' else 1)), up) for n, at, up in bones]
        plain_bare(m, *bones, **kw)

    def block(m, bone, at, size, mat, **kw):
        x, y, z = at
        if bone == 'hi_head':
            low = 26 * tall
            return plain_block(m, bone, (x, low + (y - 26), z + 4 - 4 * wide), size, mat, **kw)
        k = wide if bone in chest else thick
        nx = x * wide if bone in chest else gap(x) + (x - math.copysign(12 if 'arm' in bone or 'fist' in bone else 4.8, x)) * (thick - wide)
        size = (max(1, round(size[0] * k)), max(1, round(size[1] * tall)), max(1, round(size[2] * k)))
        return plain_block(m, bone, (nx, y * tall, z * k), size, mat, **kw)
    bare(m, ('root', NONE, None), ('body', (0, 11, 0), 'root'), ('hi_head', (0, 26, -4), 'body'), ('arm_r', (11, 24, 0), 'body'), ('arm_l', (-11, 24, 0), 'body'), ('fist_r', (12.4, 14, -.4), 'arm_r'), ('fist_l', (-12.4, 14, -.4), 'arm_l'), ('leg_r', (4.6, 10, 0), 'root'), ('leg_l', (-4.6, 10, 0), 'root'), kind='golem', shadow=(round(22 * wide), round(33 * tall)))
    block(m, 'body', (0, 17, 0), (18, 11, 12), rock, name='chest'); block(m, 'body', (0, 10, 0), (12, 8, 9), dark, name='waist'); block(m, 'body', (-3, 26.6, 2.6), (10, 4, 8), rock, rot=(0, 11, 4), name='hump'); block(m, 'body', (4.6, 19, -5.6), (7, 6, 2), rock, rot=(0, 0, -8), name='slab'); block(m, 'body', (-4, 22, -5.8), (6, 4, 2), dark, rot=(0, 0, 11), name='slab')
    block(m, 'hi_head', (0, 24, -7), (9, 7, 8), rock, name='head'); block(m, 'hi_head', (0, 28.6, -8.2), (10, 3, 7), dark, rot=(8, 0, 0), name='brow'); block(m, 'hi_head', (0, 23, -8), (7, 2, 7), dark, name='chin')
    block(m, 'hi_head', (0, 26, -10.95), (7, 2, .6), DARK, name='slot', edge=0)
    e = eye if isinstance(eye, (tuple, list)) else (eye, shift(eye, .14))
    for k in (1, -1): m.plane('hi_head', (1 if k > 0 else -3, 26 * tall, -7.32 - 4 * wide), (2, 2), sprite("ee\new" if k > 0 else "ee\nwe", dict(e=e[0], w=e[1])), glow=level, name='eye'); m.cubes[-1].faces = ('north',)
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; a, f = 'arm_' + s, 'fist_' + s
        block(m, a, (11.4 * k, 19, 0), (8, 8, 9), rock, rot=(0, 0, -6 * k), name='shoulder'); block(m, a, (12.2 * k, 12, 0), (5, 8, 5), dark, name='joint')
        block(m, f, (12.6 * k, 5.4, -.4), (8, 9, 8) if k > 0 else (7, 8, 8), rock, name='forearm'); block(m, f, (12.6 * k, 1.4, -1), (9, 5, 9) if k > 0 else (8, 5, 9), rock, name='fist')
        for dz in (-3.6, -.6, 2.2): block(m, f, (12.6 * k - 4 * k, .8, dz), (2, 3, 2), dark, name='knuckle', edge=0)
        l = 'leg_' + s; block(m, l, (4.8 * k, 4, 0), (6, 7, 7), dark, name='thigh'); block(m, l, (5 * k, 0, -.6), (8, 5, 9), rock, name='foot')
    m.tall = tall
    # Where a trim drawn for the Boulder Golem belongs on this one.
    m.on = lambda bone, at: (at[0] * wide if bone in chest else gap(at[0]), at[1] * tall, at[2] * (wide if bone in chest else thick))
    if trim is not None: trim(m)
    return m


def _golem(m, opt):
    h = m.tall
    loop(m, 'idle', 4, {'body': lambda t: (-5 + 1.2 * sin(t), 0, .8 * cos(t)), 'body+': lambda t: (0, .3 * sin(t), 0), 'hi_head': lambda t: (2, 9 * sin(t), 0), 'arm_r': lambda t: (8 + 2 * sin(t), 0, 2), 'arm_l': lambda t: (8 - 2 * sin(t), 0, -2), 'fist_r': lambda t: (4, 0, -2 + sin(t)), 'fist_l': lambda t: (4, 0, 2 - sin(t)), 'leg_r': 0, 'leg_l': 0, 'root+': NONE})
    loop(m, 'walk', 1.4, {'leg_r': lambda t: 26 * sin(t), 'leg_l': lambda t: -26 * sin(t), 'arm_r': lambda t: (8 - 18 * sin(t), 0, 2), 'arm_l': lambda t: (8 + 18 * sin(t), 0, -2), 'body': lambda t: (-8, 5 * sin(t), 6 * sin(t)), 'hi_head': lambda t: (4, -4 * sin(t), -5 * sin(t)), 'root+': lambda t: (0, .8 * abs(cos(t)) - .3, 0)}, True)
    # Runs on its knuckles.
    loop(m, 'chase', .9, {'leg_r': lambda t: 34 * sin(t), 'leg_l': lambda t: 34 * sin(t + .14), 'arm_r': lambda t: (44 - 34 * sin(t), 0, 2), 'arm_l': lambda t: (44 - 34 * sin(t + .14), 0, -2), 'fist_r': lambda t: 14 + 14 * sin(t), 'fist_l': lambda t: 14 + 14 * sin(t + .14), 'body': lambda t: (-28 + 7 * sin(t + .2), 0, 3 * sin(t)), 'hi_head': lambda t: (24 - 6 * sin(t + .2), 0, 0), 'root+': lambda t: (0, 1.4 * max(0, sin(t + .3)), 0)}, True)
    act(m, 'attack', .7, (.26, {'arm_r': (150, 0, -10), 'fist_r': 24, 'body': (10, -20, 0), 'hi_head': (-4, 14, 0)}), (.42, {'arm_r': (34, 0, -14), 'fist_r': 0, 'body': (-26, 22, 0), 'hi_head': (16, -14, 0), 'body+': (0, 0, -3)}), (.52, {'arm_r': (30, 0, -14), 'body': (-24, 20, 0), 'body+': (0, 0, -3)}))
    act(m, 'hurt', .3, (.1, {'body': (8, 6, 3), 'hi_head': (10, -8, 0)}))
    act(m, 'death', 1.0, (.12, {'body': (8, 0, 4)}), (.4, {'body+': (0, -9 * h, 0), 'body': (-12, 14, 8), 'leg_r': (0, 0, 60), 'leg_l': (0, 0, -60), 'arm_r': (10, 0, 40), 'arm_l': (-14, 0, -46), 'arm_r+': (4, -8, 0), 'arm_l+': (-4, -8, 2), 'hi_head+': (0, 2, -2)}),
        (.62, {'hi_head+': (2, -18 * h + 5, -8), 'hi_head': (40, 30, 30), 'arm_r': (80, 20, 60), 'arm_l': (70, -20, -66), 'arm_r+': (6, -17 * h, -4), 'arm_l+': (-6, -17 * h, 4), 'body+': (0, -10 * h, 0)}), (.7, {'hi_head+': (2, -18 * h + 6, -8)}), stay=True)


# ---------------------------------------------------------------- sporelings
def sporeling(m, capm, gill, stem, spots, eye='#1a1518', glow=0, skirt=None):
    rng = m.rng
    bare(m, ('root', NONE, None), ('body', (0, 3, 0), 'root'), ('hi_head', (0, 12, 0), 'body'), ('arm_r', (4.4, 7.6, -.4), 'body'), ('arm_l', (-4.4, 7.6, -.4), 'body'), ('leg_r', (2.2, 3, 0), 'root'), ('leg_l', (-2.2, 3, 0), 'root'), kind='sporeling', shadow=(14, 20))
    b = box(rng, stem, 8, 11, 7); m.cube('body', (-4, 2, -3.5), (8, 11, 7), b, name='stem'); stamp(b.front, ".ee..ee.\n.we..ew.\n.ee..ee.\n........\n...mm...\n..m..m..", dict(e=eye, w='#ffffff', m=stem.ramp[0]), 0, 4)
    if glow: glow_face(m, 'body', ".gg..gg.\n.gw..wg.\n.gg..gg.\n........\n........\n........\n........\n........", dict(g=glow, w='#ffffff'), (-4, 1, -3.5), level=13)
    if skirt is not None: shell(m, 'body', (-4, 2, -3.5), (8, 11, 7), skirt, 2.2, 1.2, .5, .3, name='skirt')
    under = Box(14, 1, 14); under.side[:] = capm.paint(rng, 1, 56); under.bottom[:] = gill.paint(rng, 14, 14, True); under.top[:] = capm.paint(rng, 14, 14, True)
    for i in range(14):
        for j in range(14):
            if (abs(i - 6.5) > abs(j - 6.5) and j % 2) or (abs(i - 6.5) <= abs(j - 6.5) and i % 2): under.bottom[j, i, :3] = gill.ramp[1]
    m.cube('hi_head', (-7, 12, -7), (14, 1, 14), under, name='gills')
    for w, h, y in ((14, 3, 13), (11, 2, 16), (7, 2, 18)):
        c = box(rng, capm, w, h, w)
        for view, n in ((c.top, 5 if w < 12 else 4), (c.side, 6)):
            for _ in range(n):
                y0, x0 = int(rng.integers(max(1, view.shape[0] - 1))), int(rng.integers(view.shape[1] - 2)); view[y0:y0 + 2, x0:x0 + 2 + int(rng.integers(2)), :3] = rgb(spots)
        m.cube('hi_head', (-w / 2, y, -w / 2), (w, h, w), c, name='cap')
    for k in (1, -1):
        s = 'r' if k > 0 else 'l'; block(m, 'arm_' + s, (5 * k, 3.6, -.4), (2, 5, 2), stem, name='arm', edge=0); block(m, 'leg_' + s, (2.2 * k, 0, -.4), (3, 3, 4), stem, name='leg', edge=0)
    return m


def _sporeling(m, opt):
    loop(m, 'idle', 4, {'body': lambda t: (0, 0, 2 * sin(t)), 'hi_head': lambda t: (2 * sin(2 * t), 0, 3 * sin(t - .1)), 'hi_head*': lambda t: (1 + .02 * sin(2 * t), 1 - .03 * sin(2 * t), 1 + .02 * sin(2 * t)), 'arm_r': lambda t: (4 * sin(t), 0, 12), 'arm_l': lambda t: (-4 * sin(t), 0, -12), 'leg_r': 0, 'leg_l': 0, 'root+': NONE})
    loop(m, 'walk', .7, {'leg_r': lambda t: 44 * sin(t), 'leg_l': lambda t: -44 * sin(t), 'body': lambda t: (-3, 6 * sin(t), 9 * sin(t)), 'hi_head': lambda t: (0, 0, -7 * sin(t - .1)), 'arm_r': lambda t: (-30 * sin(t), 0, 16), 'arm_l': lambda t: (30 * sin(t), 0, -16), 'root+': lambda t: (0, 1.2 * abs(cos(t)), 0)}, True)
    loop(m, 'chase', .4, {'leg_r': lambda t: 58 * sin(t), 'leg_l': lambda t: -58 * sin(t), 'body': lambda t: (-18, 6 * sin(t), 8 * sin(t)), 'hi_head': lambda t: (10 + 4 * sin(2 * t), 0, -8 * sin(t - .1)), 'arm_r': lambda t: (130 + 14 * sin(2 * t), 0, 20), 'arm_l': lambda t: (130 - 14 * sin(2 * t), 0, -20), 'root+': lambda t: (0, 2 * abs(cos(t)), 0)}, True)
    act(m, 'attack', .5, (.16, {'body': 14, 'body+': (0, -.6, 1), 'hi_head': 10, 'arm_r': (-40, 0, 30), 'arm_l': (-40, 0, -30)}), (.28, {'body': -46, 'body+': (0, 2, -4), 'hi_head': -14, 'hi_head*': (1.1, .86, 1.1), 'arm_r': (90, 0, 20), 'arm_l': (90, 0, -20)}))
    act(m, 'hurt', .3, (.1, {'body': (10, 0, 12), 'hi_head': (-8, 0, 14), 'hi_head*': (.9, 1.14, .9)}))
    act(m, 'death', 1.0, (.2, {'body*': (1.2, .7, 1.2), 'hi_head*': (1.15, .8, 1.15)}), (.36, {'body*': (.8, 1.2, .8), 'hi_head+': (0, 6, 0), 'hi_head*': (1, 1, 1)}), (.7, {'body*': (1.1, .16, 1.1), 'hi_head+': (0, 4, 0), 'hi_head': (0, 60, 14)}), (.85, {'hi_head+': (0, 4, 0), 'hi_head': (0, 80, -4)}), stay=True)


EXTRA.update(newt=_newt, tortoise=_tortoise, golem=_golem, sporeling=_sporeling)
