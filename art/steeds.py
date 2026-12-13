"""Clips of the mounts. A foot stays planted while it carries weight, then folds and swings ahead."""
from kit import *
from poses import act, loop

NONE = (0, 0, 0)
CALM = {}


def stride(p, duty, swing):
    """Angle of the leg and how far its joint is folded, at phase p."""
    p %= 1
    if p < duty:
        return swing * (1 - 2 * p / duty), 0.
    u = (p - duty) / (1 - duty)
    return -swing * math.cos(math.pi * u), math.sin(math.pi * u)


# When each hoof lands, as a share of the cycle.
AMBLE = dict(lb=0., lf=.25, rb=.5, rf=.75)
GALLOP = dict(rb=0., lb=.1, rf=.46, lf=.58)


def quad_legs(gait, duty, swing, knee, lift=0.):
    pose = {}
    for side, at in gait.items():
        pose['leg_' + side] = lambda t, at=at: stride(t - at, duty, swing)[0] + .3 * knee * stride(t - at, duty, swing)[1]
        pose['shin_' + side] = lambda t, at=at: -knee * stride(t - at, duty, swing)[1]
        if lift:
            pose['leg_' + side + '+'] = lambda t, at=at: (0, lift * stride(t - at, duty, swing)[1], 0)
    return pose


def tucked(front=84, back=78, fold=-158):
    """Legs of an animal lying down."""
    pose = {}
    for s in 'rl':
        pose[f'leg_{s}f'], pose[f'shin_{s}f'] = front, fold
        pose[f'leg_{s}b'], pose[f'shin_{s}b'] = back, fold
    return pose


def couched(drop):
    """Legs made of one block fold flat along the ground, forelegs ahead and hind legs under the belly."""
    pose = {}
    for s in 'rl':
        pose[f'leg_{s}f'], pose[f'leg_{s}f+'] = 90, (0, drop - 15 if drop > 10 else drop - 8, -2)
        pose[f'leg_{s}b'], pose[f'leg_{s}b+'] = 90, (0, drop - 15 if drop > 10 else drop - 8, 5)
    return pose


def every(m, prefix, value):
    return {b: value for b in m.bones if b.startswith(prefix)}


def layers(m):
    """Tack stays shrunk away in every clip until `saddle` or `chest` holds it out."""
    others = list(m.anims.values())
    for clip in ('saddle', 'chest'):
        bones = [b for b in m.bones if b.startswith('tack_' + clip)]
        for b in bones:
            for other in others:
                other['tracks'][b, 'scale'] = [(0, (.01,) * 3)]
        if bones:
            m.anim(clip, 1, {(b, 'scale'): [(0, (1.,) * 3)] for b in bones})


def topple(m, lean=14):
    w = m.shadow[0] / 2
    act(m, 'death', 1., (.2, {'root': (4, 0, lean), 'hi_head': (18, 0, 10)}), (.62, {'root': (0, 0, 93), 'root+': (w, w - 1, 0), 'hi_head': (-10, 0, 16)}), (.72, {'root': (0, 0, 88)}), (.82, {'root': (0, 0, 90), 'root+': (w, w - 1.4, 0)}), stay=True)


def hop(m, length, squat, rise, front, back, keep=None):
    """Crouch, leap with the forelegs gathered, then land on them."""
    fold = lambda a, b, c, d: {f'{part}_{s}{end}': v for s in 'rl' for part, end, v in (('leg', 'f', a), ('shin', 'f', b), ('leg', 'b', c), ('shin', 'b', d))}
    act(m, 'jump', length,
        (length * .14, {'root+': (0, -squat, 1), 'body': -4, 'hi_head': -8, **fold(24, -46, 26, -50), **(keep or {})}),
        (length * .34, {'root+': (0, 2, 0), 'body': rise, 'hi_head': rise * .6, **fold(front, -front * 1.7, -back, -8)}),
        (length * .58, {'root+': (0, 1, 0), 'body': -2, 'hi_head': 4, **fold(front * .5, -24, back * .4, -46)}),
        (length * .78, {'root+': (0, -squat * .8, 0), 'body': -7, 'hi_head': -12, **fold(18, -34, 20, -42)}))


def wave(bones, ax=(0, 0, 0), turns=1, lag=.1, grow=1.):
    """One swing handed from link to link."""
    return {b: (lambda t, i=i: tuple(a * grow ** i * sin(turns * t - i * lag) for a in ax)) for i, b in enumerate(bones)}


TRUNK = [f'trunk{i}' for i in range(4)]


def link(*pitches, yaw=0, roll=0):
    """Poses a trunk from root to tip."""
    return {f'trunk{i}': (p, yaw * (.5 + i * .3), roll * (.6 + i * .36)) for i, p in enumerate(pitches)}


# ---------------------------------------------------------------- giants
def _giant(m, opt):
    g = m.steed
    old = m.name.startswith('sea_woolly')
    fan = lambda a, n: {'ear_r': lambda t: (0, a * sin(n * t) ** 2, 0), 'ear_l': lambda t: (0, -a * sin(n * t) ** 2, 0), 'tip_r': lambda t: (0, a * .8 * sin(n * t - .12), 0), 'tip_l': lambda t: (0, -a * .8 * sin(n * t - .12), 0)}
    resting = {f'trunk{i}': (lambda t, i=i: (4 * sin(t - i * .09) + (-3, 0, 8, 22)[i], 0, (2.4 + i) * sin(t + .2 - i * .12))) for i in range(4)}
    loop(m, 'idle', 5, {'body': lambda t: (.5 * sin(t), 0, 1.1 * sin(t + .1)), 'body+': lambda t: (.5 * sin(t), .3 * sin(2 * t), 0), 'hi_head': lambda t: (1.6 * sin(t + .2), 3 * sin(t), 1.4 * sin(t + .4)),
                        'jaw': lambda t: -2 + 2 * sin(2 * t), **resting, **fan(20 if not old else 8, 2)}, step=.25)
    for name, duty, swing, knee, length, roll in (('walk', .66, g['swing'], g['knee'], g['walk'], 2.6), ('chase', .52, g['reach'], g['knee'] * 1.4, g['run'], 3.2)):
        fast = name == 'chase'
        # The weight rolls over the leg that stands.
        loop(m, name, length, {**quad_legs(AMBLE, duty, swing, knee, 1.4 if fast else .6),
                               'root+': lambda t, a=g['hip'] * (1 - math.cos(math.radians(swing))) * .55, f=fast: (0, -a + (1.1 if f else .6) * cos(4 * t), 0),
                               'body': lambda t, r=roll: (1.1 * sin(2 * t + .1), 0, r * sin(t + .1)), 'body+': lambda t: (.8 * sin(t + .1), 0, 0),
                               'hi_head': lambda t, f=fast: ((7 if f else 0) + (3 if f else 2.4) * sin(2 * t - .1), 1.6 * sin(t), -roll * .7 * sin(t)),
                               'jaw': -6 if fast else -2,
                               **{b: (lambda t, i=i, f=fast: ((9 if f else 6) * sin(2 * t - .12 * i - .1) + ((14, 10, 2, -8)[i] if f else (-2, 0, 8, 20)[i]), 0, (3 + i) * sin(t - .1 * i))) for i, b in enumerate(TRUNK)},
                               **fan(26 if not old else 12, 1)}, True, step=length / 16)
    side = lambda a: {'hi_head': (6, a * .7, -a * .2), 'body': (0, a * .12, a * .05)}
    trunk_swing = [(.34, {**side(-26), **link(30, 12, 8, 2, roll=-26), 'root+': (0, 1, 2)}), (.5, {**side(-30), **link(34, 14, 14, 12, roll=-30)}),
                   (.68, {**side(26), **link(34, 18, 16, 8, roll=34), 'root+': (0, 0, -3)}), (.86, {**side(32), **link(24, 12, 22, 34, roll=30)})]
    tusk_sweep = [(.34, {'hi_head': (-26, -18, -14), 'body': (-4, -3, 0), 'root+': (0, -2, 3), **link(-10, -18, -40, -46)}), (.5, {'hi_head': (-30, -24, -16)}),
                  (.66, {'hi_head': (22, 22, 12), 'body': (5, 4, 2), 'root+': (0, 1, -4), **link(26, 18, 12, 2)}), (.82, {'hi_head': (26, 30, 14), **link(34, 24, 18, 12)})]
    act(m, 'special', 1.3, *(tusk_sweep if old else trunk_swing))
    act(m, 'attack', .8, (.24, {'hi_head': (-16, -6, 0), 'body': -2, 'root+': (0, -1, 2), **link(-8, -16, -40, -46)}), (.42, {'hi_head': (18, 4, 0), 'body': 4, 'root+': (0, 1, -4), **link(22, 14, 8, 0)}))
    # The trunk feels for food, takes it and curls back to the mouth.
    act(m, 'eat', 2.6, (.5, {'hi_head': (-12, 0, 0), **link(6, 4, 6, 44)}), (.8, {'hi_head': (-13, 3, 0), **link(8, 4, 10, 64)}), (1.3, {'hi_head': (6, 0, 0), **link(24, -34, -92, -92), 'jaw': -26}),
        (1.55, {**link(22, -38, -100, -98), 'jaw': -24}), (1.8, {'jaw': -4, 'hi_head': (3, 0, 0), **link(10, -10, -30, -24)}), (2.0, {'jaw': -14}), (2.2, {'jaw': -3}), (2.4, {'jaw': -10}))
    low = {'root+': lambda t: (0, -15 + .3 * sin(t), 0), **couched(15)}
    loop(m, 'sit', 5, {**low, 'body': lambda t: (.5 * sin(t), 0, 0), 'hi_head': lambda t: (3 + 1.6 * sin(t), 5 * sin(t), 0),
                       **{b: (lambda t, i=i: ((10, 18, 30, 30)[i] + 3 * sin(t - .1 * i), 0, 3 * sin(t - .1 * i))) for i, b in enumerate(TRUNK)}, **fan(16 if not old else 6, 2)}, step=.25)
    hop(m, 1.1, 2.4, 9, 30, 24, link(-6, -10, -24, -26))
    up = {'hi_head': (20, 0, 0), 'jaw': -24, 'body': (3, 0, 0), **link(44, 38, 38, 30)}
    act(m, 'spawn', 1.6, (.45, up), (.95, {**up, 'hi_head': (22, 5, 3), 'ear_r': (0, 34, 0), 'ear_l': (0, -34, 0)}))
    act(m, 'hurt', .35, (.1, {'hi_head': (12, 8, 8), 'body': (3, 0, 2), **link(20, 10, 6, 0)}))
    topple(m, 10)
    layers(m)


# ---------------------------------------------------------------- boar and ram
def _hoofed(m, opt):
    g, boar = m.steed, m.kind == 'boar'
    raised = lambda a: {**every(m, 'ridge', lambda t: a + 4 * sin(2 * t)), **every(m, 'crest', lambda t: a + 5 * sin(2 * t - .1))} if boar else {}
    loop(m, 'idle', 4, {'body': lambda t: (.7 * sin(2 * t), 0, 0), 'body+': lambda t: (0, .22 * sin(2 * t), 0), 'hi_head': lambda t: (2 * sin(t) - (3 if boar else 0), 5 * sin(t + .1), 1.5 * sin(2 * t)),
                        'jaw': lambda t: -1.5 + 1.5 * sin(2 * t), **raised(0)}, step=.2)
    loop(m, 'walk', g['walk'], {**quad_legs(AMBLE, .62, g['swing'], g['knee'], .8), 'root+': lambda t: (0, -1.1 + .5 * cos(4 * t), 0), 'body': lambda t: (1.1 * sin(2 * t), 0, 1.8 * sin(t)),
                                'hi_head': lambda t: (3 * sin(2 * t - .1) - (4 if boar else 0), 0, -1.4 * sin(t)), **raised(4)}, True, step=.05)
    # Hind legs drive together, then the forelegs catch the weight.
    loop(m, 'chase', g['run'], {**quad_legs(GALLOP, .34, g['reach'], g['knee'] * 1.6, 1.6), 'root+': lambda t: (0, -1.4 + 1.9 * sin(t + .52), 0), 'body': lambda t: ((6 if boar else 8) * sin(t + .18), 0, 0),
                                'hi_head': lambda t: ((-16 if boar else -4) - (6 if boar else 8) * sin(t + .06), 0, 0), 'jaw': -6 if boar else -2, **raised(-34)}, True, step=.05)
    if boar:
        act(m, 'special', .9, (.16, {'hi_head': (-30, 0, 0), 'body': -8, 'root+': (0, -2, 3)}), (.3, {'hi_head': (34, 0, 10), 'body': 10, 'root+': (0, 2, -6), 'jaw': -20}), (.48, {'hi_head': (30, 14, 16)}), (.66, {'hi_head': (-6, -6, -4), 'body': -2}))
        act(m, 'attack', .6, (.16, {'hi_head': (-24, -14, -10), 'body': -4}), (.3, {'hi_head': (26, 16, 14), 'body': 6, 'root+': (0, 1, -3), 'jaw': -14}))
    else:
        # Rears, then drops its whole weight behind the horns.
        rear = {'body': 30, 'root+': (0, 4, 4), 'hi_head': (-34, 0, 0), 'leg_rf': 44, 'leg_lf': 34, 'shin_rf': -80, 'shin_lf': -70, 'leg_rb': -18, 'leg_lb': -18}
        act(m, 'special', 1., (.3, rear), (.42, {**rear, 'body': 32}), (.58, {'body': -8, 'root+': (0, -1, -7), 'hi_head': (-46, 0, 0), 'leg_rf': 20, 'leg_lf': 20, 'shin_rf': -10, 'shin_lf': -10, 'leg_rb': -30, 'leg_lb': -30}), (.72, {'body': -3, 'root+': (0, 0, -4), 'hi_head': (-30, 0, 4)}))
        act(m, 'attack', .6, (.18, {'hi_head': (-20, 0, 0), 'body': 5, 'root+': (0, 1, 3)}), (.32, {'hi_head': (-44, 0, 0), 'body': -5, 'root+': (0, 0, -6)}))
    down = -52 if not boar else -27
    sink = {'hi_head+': (0, -1, 0) if boar else (0, -6, -1), 'body': -4 if boar else -11}
    act(m, 'eat', 2.4, (.4, {'hi_head': (down, 0, 0), **sink}), (.7, {'hi_head': (down + 10, -7, 0), 'jaw': -14}), (1., {'hi_head': (down, -7, 0), 'jaw': 0}), (1.3, {'hi_head': (down + 10, 7, 0), 'jaw': -14}),
        (1.6, {'hi_head': (down, 7, 0), 'jaw': 0, **sink}))
    loop(m, 'sit', 4, {'root+': lambda t: (0, (-7 if boar else -g['hip'] * .6) + .2 * sin(t), 0), **(couched(7) if boar else tucked(82, 76, -150)), 'body': lambda t: (.6 * sin(t), 0, 0), 'hi_head': lambda t: (2 * sin(t) + (0 if boar else 4), 7 * sin(t), 0), **raised(0)}, step=.25)
    hop(m, 1., 3, 20 if not boar else 14, 54, 44)
    act(m, 'spawn', .7, (.2, {'hi_head': (16, -10, 4), 'body': 3}), (.45, {'hi_head': (-8, 8, -4)}))
    act(m, 'hurt', .3, (.1, {'hi_head': (14, 8, 8), 'body': (6, 0, -6)}))
    topple(m)
    layers(m)


# ---------------------------------------------------------------- the running bird
def _runner(m, opt):
    g = m.steed
    crests = [b for b in m.bones if b.startswith('crest')]

    def legs(duty, swing, fold, lift):
        """The joint points backward, so a lifted foot swings up in front of it."""
        pose = {}
        for s, at in (('r', 0.), ('l', .5)):
            pose['leg_' + s] = lambda t, at=at: stride(t - at, duty, swing)[0] - .30 * fold * stride(t - at, duty, swing)[1]
            pose['shin_' + s] = lambda t, at=at: fold * stride(t - at, duty, swing)[1]
            pose['leg_' + s + '+'] = lambda t, at=at: (0, lift * stride(t - at, duty, swing)[1], 0)

            def toes(t, at=at):
                a, f = stride(t - at, duty, swing)
                # Flat under load, hanging in the air.
                return -(a + .7 * fold * f) - 40 * f
            pose['toes_' + s] = toes
        return pose

    def both(leg, shin, toe=None):
        toe = -(leg + shin) if toe is None else toe
        return {f'{part}_{s}': v for s in 'rl' for part, v in (('leg', leg), ('shin', shin), ('toes', toe))}
    crest = lambda a: {b: a for b in crests}
    loop(m, 'idle', 4, {'body': lambda t: (.8 * sin(2 * t), 0, 0), 'neck': lambda t: (2 * sin(t), 0, 1.5 * sin(t)), 'hi_head': lambda t: (-1.6 * sin(t), 10 * max(-.6, min(.6, 1.6 * sin(t))), 0),
                        'jaw': lambda t: -2 - 2 * sin(3 * t), 'tail': lambda t: (3 * sin(t + .2), 0, 2 * sin(t))}, step=.2)
    # The head holds still while the body walks on under it.
    loop(m, 'walk', g['walk'], {**legs(.6, g['swing'], 44, .6), 'root+': lambda t: (0, -1. + .5 * cos(2 * t - .3), 0), 'body': lambda t: (1.2 * sin(2 * t), 2 * sin(t), 2 * sin(t)),
                                'neck': lambda t: (5 * sin(2 * t), 0, 0), 'hi_head': lambda t: (-5 * sin(2 * t), -2 * sin(t), 0), 'tail': lambda t: (4 * sin(2 * t - .1), 5 * sin(t), 0)}, True, step=.05)
    # Neck low and stretched, head level, wings out.
    loop(m, 'chase', g['run'], {**legs(.36, g['reach'], 78, 1.6), 'root+': lambda t: (0, -1.2 + 1.7 * cos(2 * t + .28), 0), 'body': lambda t: (-4 + 2 * sin(2 * t), 3 * sin(t), 3 * sin(t)),
                                'neck': lambda t: (-30 + 4 * sin(2 * t), 0, 0), 'hi_head': lambda t: (32 - 4 * sin(2 * t), -3 * sin(t), 0), 'jaw': -7,
                                **{f'crest{i}': (lambda t, i=i: (16 + 7 * sin(2 * t - i * .07), 0, 0)) for i in range(len(crests))},
                                'wing_r': lambda t: (0, 8, 26 + 12 * sin(2 * t)), 'wing_l': lambda t: (0, -8, -26 - 12 * sin(2 * t)), 'tail': lambda t: (-12 + 5 * sin(2 * t - .1), 8 * sin(t), 0)}, True, step=.05)
    spread = lambda a: {'wing_r': (0, 8, a), 'wing_l': (0, -8, -a)}
    kick = {'leg_r': 66, 'shin_r': 22, 'toes_r': -20, 'body': (14, 0, 4), 'root+': (0, 3, 1), 'neck': 12, 'hi_head': -20, **spread(56)}
    act(m, 'special', .8, (.16, {'leg_r': 14, 'shin_r': 84, 'toes_r': -40, 'body': (8, 0, 3), 'root+': (0, 1, 2), 'neck': 10, 'hi_head': -12}), (.3, kick), (.42, {**kick, 'leg_r': 60}), (.56, {'leg_r': 12, 'shin_r': 30, 'body': (-4, 0, 0)}))
    act(m, 'attack', .5, (.14, {'neck': (20, 8, 0), 'hi_head': -18, 'jaw': -22}), (.26, {'neck': (-56, 0, 0), 'hi_head': 18, 'jaw': -14, 'body': -6}), (.32, {'jaw': 0}))
    low = {'body': -16, 'root+': (0, -1.6, 0), 'tail': 12}
    act(m, 'eat', 2.2, (.4, {**low, 'neck': -104, 'hi_head': 40}), (.5, {'jaw': -20}), (.58, {**low, 'neck': -112, 'hi_head': 44, 'jaw': 0}), (.8, {'neck': -96, 'hi_head': 36}), (1., {**low, 'neck': -112, 'hi_head': 44, 'jaw': -18}), (1.08, {'jaw': 0, **low}),
        (1.5, {'neck': 12, 'hi_head': 14, 'body': 2, 'root+': NONE, 'jaw': -10, 'tail': 0}), (1.75, {'neck': 8, 'hi_head': 8, 'jaw': 0}))
    loop(m, 'sit', 4, {'root+': lambda t: (0, -10.6 + .2 * sin(t), 0), **both(-36, 126), 'neck': lambda t: (4 + 2 * sin(t), 0, 0), 'hi_head': lambda t: (-4 - 2 * sin(t), 14 * sin(t), 0)}, step=.25)
    act(m, 'jump', .9, (.13, {'root+': (0, -4, 1), **both(-28, 62), 'neck': -14, 'hi_head': 12}),
        (.32, {'root+': (0, 2, 0), 'body': 10, **both(-30, 10, -20), 'neck': 10, 'hi_head': -14, **spread(64)}),
        (.54, {'body': 2, **both(6, 50, -50), **spread(40)}),
        (.7, {'root+': (0, -3, 0), 'body': -6, **both(-24, 54), 'neck': -16, 'hi_head': 12}))
    act(m, 'spawn', .9, (.2, {'neck': 14, 'hi_head': 8, **spread(64), 'jaw': -20, 'body': 6}), (.4, spread(30)), (.58, {'neck': 12, 'hi_head': 8, **spread(64), 'jaw': -16}))
    act(m, 'hurt', .3, (.1, {'neck': 18, 'hi_head': 10, 'body': (6, 0, -6), **spread(40)}))
    topple(m)
    layers(m)


# ---------------------------------------------------------------- the salamander
def _drake(m, opt):
    g = m.steed
    tail = [f'tail{i}' for i in range(4)]

    def crawl(swing, lift, duty, bend):
        pose = {'body': lambda t: (0, bend * sin(t), 0), 'waist': lambda t: (0, -2 * bend * sin(t - .04), 0), 'hi_head': lambda t: (0, -bend * .9 * sin(t + .02), 0)}
        for i, b in enumerate(tail):
            pose[b] = lambda t, i=i: (0, bend * (1.5 + i * .45) * sin(t - .16 - i * .13), 0)
        for side, at in dict(rf=0., lb=0.04, lf=.5, rb=.54).items():
            k = 1 if side[0] == 'r' else -1
            pose['leg_' + side] = lambda t, k=k, at=at: (0, k * stride(t - at, duty, swing)[0], k * lift * stride(t - at, duty, swing)[1])
            pose['shin_' + side] = lambda t, k=k, at=at: (0, -.5 * k * stride(t - at, duty, swing)[0], -k * lift * .9 * stride(t - at, duty, swing)[1])
        return pose
    loop(m, 'idle', 4, {'body': lambda t: (0, 0, .5 * sin(t)), 'body+': lambda t: (0, .3 * sin(t), 0), 'hi_head': lambda t: (2 * sin(t), 5 * sin(t - .1), 0), 'jaw': lambda t: -1.5 - 1.5 * sin(2 * t),
                        **{b: (lambda t, i=i: (-1.5 * i, (4 + 2.4 * i) * sin(t - i * .12), 0)) for i, b in enumerate(tail)}}, step=.25)
    loop(m, 'walk', g['walk'], {**crawl(g['swing'], 22, .6, 4), 'root+': lambda t: (0, .3 * cos(2 * t), 0)}, True, step=.1)
    loop(m, 'chase', g['run'], {**crawl(g['reach'], 34, .46, 6.5), 'root+': lambda t: (0, .8 + .9 * cos(2 * t), 0), 'jaw': -8}, True, step=.05)
    folded = {f'leg_{s}{e}': (0, (-62 if s == 'r' else 62), (-14 if s == 'r' else 14)) for s in 'rl' for e in 'fb'}
    ripple = lambda a: {'body': lambda t: (0, a * sin(t), 0), 'waist': lambda t: (0, -1.8 * a * sin(t - .06), 0), 'hi_head': lambda t: (0, -a * sin(t), 0), **{b: (lambda t, i=i: (0, a * (1.7 + i * .55) * sin(t - .2 - i * .14), 0)) for i, b in enumerate(tail)}}
    loop(m, 'swim', 1., {**ripple(7), **folded, 'root+': lambda t: (0, 1 + .8 * sin(t), 0)}, True, step=.05)
    # On a wall the whole animal stands on its tail. The rider leans back against the cantle.
    loop(m, 'climb', .8, {**crawl(38, 18, .6, 5), 'root': (72, 0, 0), 'root+': (0, 9, -6), 'tail0': lambda t: (-9, 9 * sin(t - .16), 0), 'tail1': lambda t: (-9, 10 * sin(t - .29), 0)}, True, step=.1)
    sweep = lambda a: {'body': (0, a * .5, 0), 'waist': (0, a * .8, 0), **{b: (2, a, 0) for b in tail}}
    act(m, 'special', .9, (.22, {**sweep(-18), 'hi_head': (6, 12, 0), 'root+': (0, -.6, 0)}), (.34, sweep(-20)), (.5, {**sweep(30), 'hi_head': (4, -18, 0), 'root': (0, -16, 0)}), (.62, {**sweep(26), 'root': (0, -14, 0)}))
    act(m, 'attack', .5, (.14, {'hi_head': (16, 0, 0), 'jaw': -34, 'root+': (0, 0, 2)}), (.26, {'hi_head': (-6, 0, 0), 'jaw': 3, 'root+': (0, 0, -5), 'body': -3}))
    act(m, 'eat', 2., (.3, {'hi_head': (-14, 0, 0), 'jaw': -8}), (.45, {'hi_head': (10, 0, 0), 'jaw': -34}), (.55, {'hi_head': (-8, 0, 0), 'jaw': 2}), (.9, {'hi_head': (10, 4, 0), 'jaw': -10}), (1.1, {'jaw': 0}), (1.3, {'jaw': -10, 'hi_head': (12, -4, 0)}), (1.5, {'jaw': 0}))
    curl = {b: (lambda t, i=i: (0, 30 + i * 6 + 2 * sin(t - i * .1), 0)) for i, b in enumerate(tail)}
    loop(m, 'sit', 4, {'root+': lambda t: (0, -3.4 + .3 * sin(t), 0), **{f'leg_{s}{e}': (0, 0, 20 if s == 'r' else -20) for s in 'rl' for e in 'fb'}, 'waist': (0, 16, 0), **curl, 'hi_head': lambda t: (2 + 2 * sin(t), 10, 0)}, step=.25)
    reach = {'leg_rf': (0, 40, 10), 'leg_lf': (0, -40, -10), 'leg_rb': (0, -46, 0), 'leg_lb': (0, 46, 0)}
    act(m, 'jump', .9, (.14, {'root+': (0, -3, 2), 'body': -3, 'leg_rf': (0, -20, 18), 'leg_lf': (0, 20, -18), 'leg_rb': (0, 24, 18), 'leg_lb': (0, -24, -18)}), (.32, {'root+': (0, 2, 0), 'body': 13, 'waist': -7, 'hi_head': (8, 0, 0), **reach, 'tail0': -8, 'tail1': -8}),
        (.56, {'body': -4, 'waist': 5, 'tail0': 10, 'tail1': 10, 'tail2': 8, **reach}), (.72, {'root+': (0, -3, 0), 'body': -5, 'hi_head': (-8, 0, 0), 'leg_rf': (0, 10, 20), 'leg_lf': (0, -10, -20)}))
    act(m, 'spawn', .8, (.2, {'hi_head': (18, -10, 0), 'jaw': -26}), (.5, {'hi_head': (8, 10, 0), 'jaw': -4, 'tail1': (0, 24, 0), 'tail2': (0, 24, 0)}))
    act(m, 'hurt', .3, (.1, {'hi_head': (14, 14, 0), 'body': (0, -10, 0), 'waist': (0, 14, 0), 'jaw': -22}))
    act(m, 'death', 1., (.2, {'root': (0, 0, 30), 'jaw': -34, 'hi_head': (16, 0, 0)}), (.55, {'root': (0, 0, 180), 'root+': (0, 15.6, 0)}), (.66, {'root': (0, 0, 172)}), (.76, {'root': (0, 0, 180), 'root+': (0, 15.6, 0), 'tail1': (0, 16, 0), 'tail2': (0, 16, 0), **{f'leg_{s}{e}': (0, 0, -24 if s == 'r' else 24) for s in 'rl' for e in 'fb'}}), stay=True)
    layers(m)


EXTRA.update(giant=_giant, boar=_hoofed, ram=_hoofed, runner=_runner, drake=_drake)
