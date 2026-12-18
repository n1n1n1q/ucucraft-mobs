"""Clips for special moves. `slam` is the wind-up and the blow. `slam_on` loops for as long as a move lasts.

tools/build_pack.py MOVES holds the second at which each move lands. Moves.java lands it on the same tick."""
from build_pack import MOVES
from poses import act, loop, turns
from rigs import cos, sin

GAIT = dict(rf=0, lf=.12, rb=.5, lb=.62)


def kindof(m):
    if m.kind.endswith('_golem'): return m.kind
    if 'arm_r' in m.bones and 'leg_r' in m.bones or m.kind == 'imp': return 'human'
    if 'rear' in m.bones and 'leg_r1' in m.bones and m.kind != 'antlion': return 'crab' if m.kind == 'crab' else 'spider'
    return m.kind


def draw(m, names):
    for name in names:
        clip = CLIPS.get((kindof(m), name)) or CLIPS.get(('any', name))
        if clip is None: raise KeyError(f'{m.name}: no {name} clip for {kindof(m)}')
        clip(m, name, MOVES[name].lands)


CLIPS = {}


def clip(kind, name):
    def add(fn):
        for k in kind.split(): CLIPS[k, name] = fn
        return fn
    return add


# ================================================================ golems
@clip('boulder_golem', 'hurl')
def _(m, n, w):
    # Heave the throwing arm up with the whole cairn behind it.
    load = {'body': (10, -27, 7), 'hi_head': (-6, 23, -5), 'arm_r': (162, -8, 0), 'fist_r': 31, 'arm_l': (74, 0, -14)}
    act(m, n, w + .6, (.2, {'body': (-7, -15, 0), 'arm_r': 18, 'fist_r': -6}), (w - .38, load), (w - .16, load),
        (w, {'body': (-8, 20, 2), 'arm_r': (146, 6, 12), 'fist_r': -12, 'arm_l': -20, 'hi_head': (5, -18, 0)}),
        (w + .18, {'body': (-19, 26, 0), 'arm_r': (68, 8, 0), 'fist_r': -16, 'hi_head': (14, -20, 0)}))


@clip('boulder_golem', 'quake')
def _(m, n, w):
    high = {'body': (6, -9, 13), 'hi_head': (-12, 0, -12), 'arm_r': (142, 0, 16), 'fist_r': 8, 'arm_l': (26, 0, -45)}
    low = {'body': (-10, 11, 0), 'arm_r': 13, 'fist_r': -3, 'arm_l': (-25, 0, -24), 'hi_head': 7}
    act(m, n, w + .6, (w - .5, high), (w - .22, high), (w, low), (w + .25, low))


@clip('crystal_golem', 'spikes')
def _(m, n, w):
    point = {'body': (-13, 25, 0), 'hi_head': (8, -25, 0), 'arm_r': (88, -8, 0), 'blade_r': -32, 'arm_l': (-25, 0, -34)}
    act(m, n, w + .55, (.3, {'body': (0, -18, 0), 'arm_r': (140, 0, 12), 'blade_r': 25, 'arm_l': (0, 0, -60)}),
        (w - .15, {'arm_r': (162, 0, 12), 'blade_r': 12, 'shard_r+': (0, 3, 0)}), (w, point), (w + .25, point))


@clip('crystal_golem', 'quake')
def _(m, n, w):
    # Lift clear of the ground and plant both points together.
    high = {'root+': (0, 9, 0), 'arm_r': (0, 0, 75), 'arm_l': (0, 0, -75), 'hi_head': -17, 'leg_r': 18, 'leg_l': -18}
    low = {'root+': (0, 0, 0), 'arm_r': 0, 'arm_l': 0, 'arm_r+': (0, -2, 0), 'arm_l+': (0, -2, 0),
           'shard_r+': (3, -4, 0), 'shard_l+': (-3, -4, 0), 'hi_head': -6, 'leg_r': 0, 'leg_l': 0}
    act(m, n, w + .5, (w - .45, high), (w - .2, high), (w, low), (w + .2, low))


@clip('magma_golem', 'hurl')
def _(m, n, w):
    # The block comes out of the vents overhead.
    inhale = {'body*': (1.12, 1.15, 1.12), 'body': 12, 'jaw': -34, 'arm_r': (15, 0, 42), 'arm_l': (15, 0, -42)}
    act(m, n, w + .5, (w - .4, inhale), (w - .15, inhale),
        (w, {'body': -12, 'body*': (.92, 1.28, .92), 'jaw': 3, 'arm_r': (90, 0, 18), 'arm_l': (90, 0, -18), 'sparks+': (0, 18, 10)}),
        (w + .18, {'body': -15, 'body*': (1.1, .86, 1.1), 'sparks+': (0, 21, 7), 'sparks*': (.02, .02, .02)}))


@clip('magma_golem', 'quake')
def _(m, n, w):
    squash = {'root*': (1.13, .7, 1.12), 'body+': (0, -4, 0), 'arm_r': (0, 0, 50), 'arm_l': (0, 0, -50), 'jaw': 3}
    act(m, n, w + .6, (.25, squash), (w - .3, {'root+': (0, 10, 0), 'root*': (1, 1, 1), 'body+': (0, 0, 0),
        'arm_r': (84, 0, 45), 'arm_l': (84, 0, -45), 'jaw': -30}), (w, {**squash, 'root+': (0, 0, 0)}), (w + .16, squash))


@clip('cave_golem', 'hurl')
def _(m, n, w):
    # Scoop with the flats of both hands, then flick the claws up.
    scoop = {'arm_r': (16, 16, -12), 'arm_l': (16, -16, 12), 'palm_r': -16, 'palm_l': -16, 'hi_head+': (0, 0, 4)}
    lift = {'body': 16, 'arm_r': (96, 25, 0), 'arm_l': (96, -25, 0), 'palm_r': 12, 'palm_l': 12, 'hi_head+': (0, 0, 2)}
    act(m, n, w + .55, (.25, scoop), (w - .35, scoop), (w - .15, {**lift, 'arm_r': (64, 24, 0), 'arm_l': (64, -24, 0)}),
        (w, lift), (w + .16, {'arm_r': (112, 0, 24), 'arm_l': (112, 0, -24), 'body': 7}))


@clip('cave_golem', 'slam')
def _(m, n, w):
    high = {'body': 14, 'arm_r': (86, 0, 14), 'arm_l': (86, 0, -14), 'palm_r': -18, 'palm_l': -18, 'hi_head+': (0, 0, 5)}
    low = {'body': -4, 'body+': (0, .7, -4), 'arm_r': (24, 14, -4), 'arm_l': (24, -14, 4), 'palm_r': -26, 'palm_l': -26, 'hi_head': 6}
    act(m, n, w + .55, (w - .36, high), (w - .16, high), (w, low), (w + .2, low))


# ================================================================ two arms, two legs
def stance(wide=24):
    return {'leg_r': wide, 'leg_l': -wide}


@clip('human', 'slam')
def _(m, n, w):
    up = {'arm_r': (192, 0, -10), 'arm_l': (172, 0, 12), 'body': 15, 'hi_head': -4, 'root+': (0, 1, 1)}
    down = {'arm_r': (36, 0, -10), 'arm_l': (44, 0, 12), 'body': -38, 'hi_head': 24, 'root+': (0, -1.4, -2), **stance(26)}
    act(m, n, w + .6, (w * .5, up), (w - .12, {**up, 'body': 18, 'arm_r': (198, 0, -10)}), (w, down), (w + .3, down))


@clip('human', 'lunge')
def _(m, n, w):
    # A shaft lies forward in a low hand, so that hand thrusts level. An empty hand stabs at full reach.
    from arrivals import rest
    shaft = rest(m, 'arm_r')[0] < 60 and m.kind != 'skeleton'
    back = {'arm_r': (2 if shaft else 48, 0, 6 if shaft else 22), 'arm_r+': (0, 2, 7 if shaft else 5), 'arm_l': (96, 0, -10), 'body': (6, -38, 0), 'hi_head': (0, 34, 0), **stance(-16)}
    out = {'arm_r': (22, -24, 0) if shaft else (112, 0, 0), 'arm_r+': (0, 2, -3.4) if shaft else (0, 0, -5), 'arm_l': (-30, 0, -20), 'body': (-16 if shaft else -28, 24, 0), 'body+': (0, 0, -5), 'hi_head': (12, -20, 0), 'jaw': -24, **stance(34)}
    act(m, n, w + .45, (w * .6, back), (w - .1, back), (w, out), (w + .18, out))


@clip('human', 'hurl')
def _(m, n, w):
    act(m, n, w + .5, (w * .3, {'arm_r': (66, 0, -16), 'arm_l': (66, 0, 16), 'body': -46, 'hi_head': 20, 'root+': (0, -2, 0), **stance(12)}), (w * .42, {'arm_r': (66, 0, -16), 'arm_l': (66, 0, 16), 'body': -46, 'root+': (0, -2, 0)}),
        (w * .74, {'arm_r': (188, 0, -12), 'arm_l': (188, 0, 12), 'body': 16, 'hi_head': -6, 'root+': (0, 0, 1), **stance(-18)}), (w - .14, {'arm_r': (196, 0, -12), 'arm_l': (196, 0, 12), 'body': 20}), (w, {'arm_r': (84, 0, -6), 'arm_l': (84, 0, 6), 'body': -26, 'hi_head': 12, **stance(28)}), (w + .16, {'arm_r': (60, 0, 0), 'arm_l': (60, 0, 0), 'body': -28, 'hi_head': 14}))


@clip('human', 'bomb')
def _(m, n, w):
    act(m, n, w + .45, (w * .5, {'arm_r': (200, 0, 14), 'body': (14, -26, 0), 'arm_l': (90, 0, -8), 'hi_head': (0, 22, 0)}), (w - .1, {'arm_r': (208, 0, 14), 'body': (16, -28, 0)}), (w, {'arm_r': (60, 0, -14), 'body': (-20, 22, 0), 'arm_l': (10, 0, -20), 'hi_head': (12, -18, 0)}))


@clip('human', 'spikes')
def _(m, n, w):
    up = {'arm_r': (176, 0, 16), 'arm_l': (176, 0, -16), 'body': 12, 'hi_head': -8, 'leg_r': 48, 'root+': (0, .6, 0)}
    act(m, n, w + .7, (w * .5, up), (w - .12, up), (w, {'arm_r': (52, 0, 10), 'arm_l': (52, 0, -10), 'body': -48, 'hi_head': 34, 'leg_r': 30, 'leg_l': -34, 'root+': (0, -3.4, 0)}), (w + .4, {'arm_r': (52, 0, 10), 'arm_l': (52, 0, -10), 'body': -48, 'hi_head': 34, 'leg_r': 30, 'leg_l': -34, 'root+': (0, -3.4, 0)}))


@clip('human', 'rally')
def _(m, n, w):
    high = lambda a: {'arm_r': (a, 0, 4), 'arm_l': (26, 0, -22), 'body': 9, 'hi_head': 14, 'root+': (0, .5, 0)}
    act(m, n, w + .7, (w * .35, high(150)), (w * .5, {**high(120), 'root+': (0, -1, 0)}), (w * .68, high(176)), (w * .84, {**high(138), 'root+': (0, -1, 0)}), (w, {**high(182), 'body': 13, 'root+': (0, 1.4, 0)}), (w + .4, {**high(180), 'body': 11}))


@clip('human', 'mend')
def _(m, n, w):
    act(m, n, w + .6, (w * .4, {'arm_r': (70, 0, -20), 'arm_l': (70, 0, 20), 'body': -14, 'hi_head': -12}), (w, {'arm_r': (136, 0, 52), 'arm_l': (136, 0, -52), 'body': 10, 'hi_head': 18, 'root+': (0, 1, 0)}), (w + .3, {'arm_r': (130, 0, 60), 'arm_l': (130, 0, -60), 'body': 8, 'hi_head': 14}))


@clip('human', 'spit')
def _(m, n, w):
    act(m, n, w + .35, (w * .7, {'body': 14, 'hi_head': 20, 'jaw': -8, 'arm_r': (10, 0, 24), 'arm_l': (10, 0, -24)}), (w, {'body': -24, 'hi_head': 8, 'jaw': -44, 'arm_r': (-16, 0, 22), 'arm_l': (-16, 0, -22)}), (w + .12, {'body': -22, 'hi_head': 6, 'jaw': -40}))


@clip('human', 'breath')
def _(m, n, w):
    act(m, n, w + .1, (w * .75, {'body': 16, 'hi_head': 16, 'jaw': -10, 'arm_r': (0, 0, 34), 'arm_l': (0, 0, -34), 'body*': (1.06, 1.02, 1.08)}), (w, {'body': -20, 'hi_head': 14, 'jaw': -46}))
    loop(m, n + '_on', .8, {'body': lambda t: (-22, 12 * sin(t), 0), 'hi_head': lambda t: (14, 10 * sin(t + .08), 2 * sin(4 * t)), 'jaw': -46, 'arm_r': lambda t: (-18, 0, 28 + 3 * sin(2 * t)), 'arm_l': lambda t: (-18, 0, -28 - 3 * sin(2 * t)), 'leg_r': 16, 'leg_l': -16})


@clip('human', 'hook')
def _(m, n, w):
    act(m, n, w + .7, (w * .45, {'arm_r': (176, 0, 30), 'body': (10, -18, 0)}), (w * .75, {'arm_r': (214, 0, -20), 'body': (14, -24, 0)}), (w, {'arm_r': (90, 0, 0), 'body': (-22, 20, 0), 'jaw': -40, 'hi_head': (10, -16, 0)}), (w + .25, {'arm_r': (92, 0, 0), 'arm_l': (92, 0, 8), 'body': (-18, 14, 0), 'jaw': -36}), (w + .42, {'arm_r': (48, 0, 20), 'arm_l': (40, 0, -10), 'body': (18, -14, 0), 'jaw': 0, **stance(20)}))


@clip('human', 'roar')
def _(m, n, w):
    open_ = lambda s: {'body': -20, 'hi_head': (26, 0, 5 * s), 'jaw': -52, 'arm_r': (-34, 0, 40), 'arm_l': (-34, 0, -40), **stance(20)}
    act(m, n, w + .8, (w * .7, {'body': 18, 'hi_head': -14, 'arm_r': (70, 0, -30), 'arm_l': (70, 0, 30)}), (w, open_(1)), *((w + .1 * i, open_((-1) ** i)) for i in range(1, 6)))


@clip('human', 'quake')
def _(m, n, w):
    act(m, n, w + .6, (w * .4, {'root+': (0, -2.6, 0), 'body': -18, 'arm_r': (-30, 0, 20), 'arm_l': (-30, 0, -20), 'leg_r': (30, 0, 0), 'leg_l': (30, 0, 0)}), (w * .72, {'root+': (0, 18, 0), 'body': 14, 'arm_r': (182, 0, -8), 'arm_l': (182, 0, 8), 'leg_r': -20, 'leg_l': -26}),
        (w, {'root+': (0, -2.4, 0), 'body': -34, 'arm_r': (40, 0, 6), 'arm_l': (40, 0, -6), 'hi_head': 22, 'leg_r': 34, 'leg_l': -30}), (w + .3, {'root+': (0, -2.4, 0), 'body': -32, 'arm_r': (40, 0, 6), 'arm_l': (40, 0, -6), 'hi_head': 20, 'leg_r': 34, 'leg_l': -30}))


@clip('human', 'charge')
def _(m, n, w):
    low = {'body': -40, 'hi_head': 10, 'arm_r': (-24, 0, 22), 'arm_l': (-24, 0, -22)}
    act(m, n, w + .1, (w * .25, {**low, 'leg_r': -10}), (w * .4, {**low, 'leg_r': -52, 'root+': (0, 0, 1)}), (w * .55, {**low, 'leg_r': 10}), (w * .7, {**low, 'leg_r': -52, 'root+': (0, 0, 1)}), (w * .85, {**low, 'body': -30, 'leg_r': 10, 'root+': (0, -1, 2.4)}), (w, {**low, 'body': -50}))
    loop(m, n + '_on', .4, {'body': lambda t: (-50, 0, 4 * sin(t)), 'hi_head': lambda t: (12, 0, -4 * sin(t)), 'arm_r': lambda t: (-46 + 8 * sin(t), 0, 24), 'arm_l': lambda t: (-46 - 8 * sin(t), 0, -24), 'leg_r': lambda t: 62 * sin(t), 'leg_l': lambda t: -62 * sin(t), 'root+': lambda t: (0, -1.4 + 1.4 * abs(cos(t)), 0)}, True)


@clip('human', 'spin')
def _(m, n, w):
    act(m, n, w + .05, (w * .8, {'body': (-8, -46, 0), 'arm_r': (80, 0, 40), 'arm_l': (60, 0, 20), 'root+': (0, -1.4, 0), 'hi_head': (0, 40, 0), **stance(14)}), (w, {'body': (-8, 0, 0), 'arm_r': (10, 0, 92), 'arm_l': (10, 0, -92)}))
    loop(m, n + '_on', .5, {'arm_r': lambda t: (10, 0, 94 + 6 * sin(t)), 'arm_l': lambda t: (10, 0, -94 - 6 * sin(t)), 'body': lambda t: (-8, 0, 5 * sin(t)), 'leg_r': lambda t: (14 * sin(2 * t), 0, 8), 'leg_l': lambda t: (-14 * sin(2 * t), 0, -8), 'root+': lambda t: (0, .6 * abs(sin(t)), 0)}, True)
    m.anims[n + '_on']['tracks'].update({('root', 'rotation'): turns(.5, 1, 'y')})


@clip('human', 'guard')
def _(m, n, w):
    cover = {'arm_r': (96, -34, 0), 'arm_l': (84, 38, 0), 'body': -14, 'hi_head': 8, 'root+': (0, -1.8, 0), 'leg_r': 24, 'leg_l': -18}
    act(m, n, w + .05, (w, cover))
    loop(m, n + '_on', 1, {k: ((lambda t, v=v: (v[0] + 1.6 * sin(t), *v[1:])) if isinstance(v, tuple) and '+' not in k else v) for k, v in cover.items()})


@clip('human', 'volley')
def _(m, n, w):
    aim = lambda a, pull: {'arm_r': (a, 8, 0), 'arm_l': (a - 4, -30 - pull, 0), 'body': (12, -16, 0), 'hi_head': (12, 12, 0), **stance(-16)}
    act(m, n, w + .45, (w * .35, aim(120, 0)), (w * .7, aim(124, 18)), (w - .08, aim(126, 22)), (w, {**aim(112, -24), 'body': (4, -10, 0)}), (w + .15, {**aim(112, -20), 'body': (2, -8, 0)}))


@clip('human', 'pounce')
def _(m, n, w):
    act(m, n, w + .6, (w * .8, {'root+': (0, -4, 2), 'body': -44, 'hi_head': 34, 'arm_r': (60, 0, 10), 'arm_l': (60, 0, -10), 'leg_r': 46, 'leg_l': 30}), (w + .06, {'root+': (0, 1, -1), 'body': -58, 'hi_head': 44, 'jaw': -40, 'arm_r': (172, 0, 20), 'arm_l': (172, 0, -20), 'leg_r': -40, 'leg_l': -54}), (w + .4, {'root+': (0, 0, 0), 'body': -46, 'hi_head': 34, 'jaw': -44, 'arm_r': (120, 0, 12), 'arm_l': (120, 0, -12), 'leg_r': -20, 'leg_l': -30}))


@clip('human', 'burrow')
def _(m, n, w):
    act(m, n, w, (w * .4, {'root+': (0, 3, 0), 'body': -30, 'arm_r': (178, 0, 6), 'arm_l': (178, 0, -6)}), (w, {'root+': (0, -44, 0), 'body': -40, 'arm_r': (180, 0, 4), 'arm_l': (180, 0, -4)}), stay=True)
    under(m, n)


# ================================================================ anything
def under(m, n):
    loop(m, n + '_on', 1, {'root+': (0, -m.height - 12, 0)})


@clip('any', 'burrow')
def _(m, n, w):
    act(m, n, w, (w * .4, {'root+': (0, 5, 1), 'root': 14, 'hi_head': 10}), (w * .7, {'root+': (0, -3, -2), 'root': -34}), (w, {'root+': (0, -m.height - 8, -2), 'root': -20}), stay=True)
    under(m, n)


@clip('any', 'blink')
def _(m, n, w):
    act(m, n, w, (w * .55, {'root*': (1.16, .86, 1.16)}), (w, {'root*': (.06, 1.4, .06), 'root': (0, 170, 0)}), stay=True)


@clip('any', 'hide')
def _(m, n, w):
    act(m, n, w, (w, {'root+': (0, -2, 0)}))
    loop(m, n + '_on', 4, {'root+': (0, -2.4, 0), 'body': lambda t: (-22 + 1.2 * sin(t), 0, 0), 'hi_head': lambda t: (14 - 1 * sin(t), 0, 0), 'jaw': 0, 'leg_r': 22, 'leg_l': 16, 'arm_r': (46, 0, -6), 'arm_l': (46, 0, 6), 'tail0': (-18, 24, 0), 'tail1': (0, 34, 0), 'tail2': (0, 36, 0), **{f'frill_{s}{i}': (0, 44 * k, 0) for s, k in (('r', 1), ('l', -1)) for i in range(3)}})


# ================================================================ spiders, crabs and pillbugs
def eight(front=0, rest=0, yaw=0):
    return {f'leg_{s}{i}': (0, yaw * k, (front if i == 1 else rest) * k) for s, k in (('r', 1), ('l', -1)) for i in (1, 2, 3, 4)}


@clip('spider', 'pounce')
def _(m, n, w):
    act(m, n, w + .55, (w * .8, {'body+': (0, -3.6, 3), 'body': -10, 'rear': 20, 'hi_head': 14, **eight(14, 14)}), (w + .06, {'body+': (0, 3, -3), 'body': 26, 'rear': -22, 'hi_head': -10, **eight(58, -24, 14)}), (w + .35, {'body+': (0, 1, -2), 'body': 14, 'rear': -16, **eight(52, -10, 10)}))


@clip('spider', 'web')
def _(m, n, w):
    act(m, n, w + .4, (w * .7, {'body+': (0, 4, 1), 'body': -20, 'rear': (-64, 0, 0), 'hi_head': 18, **eight(40, 0)}), (w, {'body+': (0, 5, -2), 'body': -26, 'rear': (-86, 0, 0), 'hi_head': 22, **eight(48, -6)}), (w + .14, {'body+': (0, 5, -2), 'body': -24, 'rear': (-78, 0, 0), **eight(46, -6)}))


@clip('spider crab', 'spit')
def _(m, n, w):
    act(m, n, w + .35, (w * .7, {'body': 14, 'body+': (0, 0, 3), 'hi_head': 8, 'claw_r': (30, -24, 0), 'claw_l': (30, 24, 0)}), (w, {'body': -8, 'body+': (0, 1, -3), 'hi_head': -8, 'claw_r': (10, -30, 0), 'claw_l': (10, 30, 0)}))


@clip('spider', 'breath')
def _(m, n, w):
    act(m, n, w + .05, (w * .8, {'body': 18, 'rear': (-20, 0, 0), 'rear*': (1.16, 1.14, 1.1), 'body+': (0, 1, 2), **eight(34, 0)}), (w, {'body': -6, 'rear': 0}))
    loop(m, n + '_on', .6, {'body': lambda t: (-4, 10 * sin(t), 0), 'rear': lambda t: 12 * sin(2 * t), 'rear*': lambda t: (1 - .05 * sin(2 * t), 1 + .06 * sin(2 * t), 1), 'hi_head': lambda t: (-6, 8 * sin(t), 0)})


@clip('spider', 'hook')
def _(m, n, w):
    act(m, n, w + .6, (w * .8, {'body': 10, 'body+': (0, -2, 3), 'hi_head': 6, **eight(10, 8)}), (w, {'body': 4, 'body+': (0, 1, -4), 'hi_head': (26, 0, 0), **eight(20, -8)}), (w + .25, {'body+': (0, 1, -3), 'hi_head': 22}), (w + .42, {'body': -8, 'body+': (0, 0, 4), 'hi_head': -10}))


@clip('spider', 'roll')
def _(m, n, w):
    tuck = {**{f'leg_{s}{i}*': (.3, .3, .3) for s in 'rl' for i in (1, 2, 3, 4)}, 'hi_head*': (.5, .5, .5), 'hi_head+': (0, 0, 5)}
    act(m, n, w, (w * .6, {'body+': (0, 2, 0), 'root': -16, **tuck}), (w, {'body+': (0, -1, 0), **tuck}), stay=True)
    loop(m, n + '_on', .5, {k: v for k, v in tuck.items()}, True)
    m.anims[n + '_on']['tracks'].update({('body', 'rotation'): turns(.5, 1, 'x', -1)})


@clip('crab', 'guard')
def _(m, n, w):
    shut = {'claw_r': (40, 34, 0), 'claw_l': (40, -34, 0), 'body': 10, 'body+': (0, -2, 1), 'hi_head+': (0, -2, 3)}
    act(m, n, w + .05, (w, shut)); loop(m, n + '_on', 1, {**shut, 'body': lambda t: 10 + sin(t)})


# ================================================================ salamanders and creepers
@clip('salamander', 'pounce')
def _(m, n, w):
    splay = lambda a, b: {'leg_rf': (0, a, b), 'leg_lf': (0, -a, -b), 'leg_rb': (0, -a, b), 'leg_lb': (0, a, -b)}
    act(m, n, w + .55, (w * .8, {'root+': (0, -1, 3), 'body': -8, 'hi_head': 14, 'tail0': (16, 30, 0), **splay(-20, 20)}), (w + .06, {'root+': (0, 2, -2), 'body': 20, 'hi_head': -6, 'jaw': -50, 'tail0': (-12, 0, 0), **splay(50, 20)}), (w + .35, {'root+': (0, 0, -1), 'body': 4, 'jaw': -46, **splay(36, 14)}))


@clip('salamander', 'spit')
def _(m, n, w):
    act(m, n, w + .35, (w * .7, {'body': 16, 'hi_head': 18, 'body*': (1.1, 1.08, 1)}), (w, {'body': 0, 'hi_head': 4, 'jaw': -52, 'root+': (0, 0, -2)}), (w + .12, {'jaw': -44, 'hi_head': 2}))


@clip('salamander', 'roar')
def _(m, n, w):
    act(m, n, w + .7, (w * .7, {'body': 8, 'hi_head': -16, 'body*': (1.12, 1.1, 1)}), (w, {'body': 14, 'hi_head': 20, 'jaw': -56}), *((w + .1 * i, {'body': 14, 'hi_head': (20, 0, 5 * (-1) ** i), 'jaw': -56}) for i in range(1, 5)))


@clip('salamander', 'breath')
def _(m, n, w):
    act(m, n, w + .05, (w * .8, {'body': 14, 'hi_head': 18, 'body*': (1.14, 1.1, 1)}), (w, {'body': 8, 'hi_head': 0, 'jaw': -50}))
    loop(m, n + '_on', .8, {'body': 8, 'hi_head': lambda t: (-2, 16 * sin(t), 0), 'jaw': -50, 'tail0': lambda t: (0, -14 * sin(t), 0), 'tail1': lambda t: (0, -16 * sin(t - .1), 0)})


@clip('creeper', 'bomb')
def _(m, n, w):
    act(m, n, w + .4, (w * .5, {'body': 16, 'hi_head': 14, 'body*': (1.06, .94, 1.06)}), (w - .1, {'body': 20, 'hi_head': 16}), (w, {'body': -24, 'hi_head': -10, 'body*': (.95, 1.06, .95)}))


# ================================================================ creatures
@clip('tortoise', 'roll')
def _(m, n, w):
    away = {'hi_head+': (0, -1, 8), 'hi_head*': (.5, .5, .4), 'tail0*': (.3, .3, .3), **{f'leg_{k}*': (.8, .2, .8) for k in GAIT}, **{f'leg_{k}+': (0, 1, 0) for k in GAIT}}
    act(m, n, w, (w * .5, {**away, 'body+': (0, -2, 0)}), (w * .8, {**away, 'body+': (0, 1, 0), 'body': 24}), (w, {**away, 'body': 0}), stay=True)
    loop(m, n + '_on', .4, dict(away), True); m.anims[n + '_on']['tracks'].update({('body', 'rotation'): turns(.4, 1, 'x', -1)})


@clip('tortoise', 'guard')
def _(m, n, w):
    away = {'hi_head+': (0, -1, 8), 'hi_head*': (.5, .5, .4), **{f'leg_{k}*': (.9, .3, .9) for k in GAIT}, 'body+': (0, -2.6, 0)}
    act(m, n, w + .05, (w, away)); loop(m, n + '_on', 1, {**away, 'body': lambda t: (0, 0, 1.4 * sin(2 * t))})


@clip('sporeling', 'breath')
def _(m, n, w):
    act(m, n, w + .05, (w * .8, {'body': 10, 'hi_head*': (1.22, 1.16, 1.22), 'body*': (1.08, .88, 1.08), 'arm_r': (20, 0, 60), 'arm_l': (20, 0, -60)}), (w, {'body': -20, 'hi_head*': (.9, .8, .9)}))
    loop(m, n + '_on', .4, {'body': lambda t: (-18, 0, 5 * sin(t)), 'hi_head*': lambda t: (1 + .12 * sin(t), .92 - .12 * sin(t), 1 + .12 * sin(t)), 'arm_r': (-30, 0, 50), 'arm_l': (-30, 0, -50)})


CLIPS['human', 'puff'] = CLIPS['sporeling', 'breath']


@clip('mimic', 'pounce')
def _(m, n, w):
    act(m, n, w + .6, (w * .7, {'body*': (1.14, .72, 1.14), 'hi_head': 12}), (w + .08, {'body*': (.9, 1.18, .9), 'body': 20, 'body+': (0, 2, 0), 'hi_head': 86, 'tongue0': 30, 'tongue1': -20, 'tongue1*': (1, 1, 1)}), (w + .36, {'body*': (1, 1, 1), 'body': -18, 'hi_head': 78, 'tongue1*': (1, 1, 1)}), (w + .44, {'hi_head': -2, 'body': -14}))


@clip('mimic', 'hide')
def _(m, n, w):
    act(m, n, w, (w, {'hi_head': 0})); loop(m, n + '_on', 4, {'hi_head': 0, 'body': 0, 'tongue1*': (1, 1, .2)})


@clip('snapper', 'lunge')
def _(m, n, w):
    act(m, n, w + .5, (w * .7, {'stem0': 26, 'stem1': 36, 'stem2': 18, 'hi_head': -4, 'jaw': -64}), (w - .06, {'stem0': 28, 'stem1': 38, 'stem2': 20, 'jaw': -68}), (w, {'stem0': -56, 'stem1': -10, 'stem2': 16, 'stem1+': (0, 1.6, 0), 'stem2+': (0, 1.6, 0), 'hi_head': 30, 'hi_head+': (0, 1.6, 0), 'jaw': -50}), (w + .08, {'stem0': -58, 'stem1': -10, 'stem2': 16, 'stem1+': (0, 1.6, 0), 'stem2+': (0, 1.6, 0), 'hi_head': 28, 'hi_head+': (0, 1.6, 0), 'jaw': 4}), (w + .22, {'stem0': -44, 'stem1': -4, 'hi_head': (26, 0, 18), 'jaw': 4}))


@clip('snapper', 'hook')
def _(m, n, w):
    CLIPS['snapper', 'lunge'](m, n, w)


@clip('snapper', 'spit')
def _(m, n, w):
    act(m, n, w + .4, (w * .7, {'stem0': 18, 'stem1': 20, 'hi_head': 24, 'hi_head*': (1.12, 1.12, 1.06)}), (w, {'stem0': -18, 'stem1': -12, 'hi_head': 20, 'jaw': -54}), (w + .14, {'stem0': -16, 'jaw': -46}))


@clip('antlion', 'spit')
def _(m, n, w):
    act(m, n, w + .4, (w * .6, {'hi_head': -34, 'body': -8, 'mand_r': (0, 10, 0), 'mand_l': (0, -10, 0)}), (w, {'hi_head': 38, 'body': 10, 'body+': (0, 1, -1), 'mand_r': (0, -36, 0), 'mand_l': (0, 36, 0)}), (w + .12, {'hi_head': 30}))


@clip('borer', 'spit')
def _(m, n, w):
    from beasts2 import spread
    act(m, n, w + .4, (w * .7, {'seg1': 14, 'seg2': 16, 'seg3': 18, 'hi_head': 12, **spread(4), 'seg3*': (1.18, 1, 1.18)}), (w, {'seg1': -12, 'seg2': -10, 'seg3': 4, 'hi_head': 22, **spread(64)}), (w + .14, {'seg1': -10, 'seg3': 4, 'hi_head': 20, **spread(58)}))


@clip('wasp', 'dive')
def _(m, n, w):
    from beasts2 import buzz
    act(m, n, w + .05, (w * .8, {'body': 34, 'body+': (0, 4, 4), 'rear': -20, 'hi_head': -24}), (w, {'body': 20, 'body+': (0, 2, 0)}))
    buzz(m, n + '_on', .4, {'body': lambda t: (52, 0, 6 * sin(t)), 'rear': 40, 'rear1': 34, 'hi_head': -30, 'body+': (0, 2, 0)}, 50)


@clip('wasp', 'spit')
def _(m, n, w):
    act(m, n, w + .3, (w * .7, {'body': 30, 'rear': 30, 'rear1': 20, 'body+': (0, 2, 2)}), (w, {'body': 50, 'rear': 60, 'rear1': 44, 'body+': (0, 1, -2), 'hi_head': -30}))


@clip('harpy', 'dive')
def _(m, n, w):
    act(m, n, w + .05, (w * .8, {'body': 24, 'body+': (0, 4, 3), 'wing_r': (0, 10, 58), 'wing_l': (0, -10, -58), 'shank_r': 20, 'shank_l': 20}), (w, {'body': -60, 'hi_head': 50, 'wing_r': (0, 46, 10), 'wing_l': (0, -46, -10)}))
    loop(m, n + '_on', .4, {'body': lambda t: (-66, 0, 8 * sin(t)), 'hi_head': 56, 'wing_r': lambda t: (0, 50, 6 * sin(2 * t)), 'wing_l': lambda t: (0, -50, -6 * sin(2 * t)), 'tip_r': (0, 24, 0), 'tip_l': (0, -24, 0), 'shank_r': 84, 'shank_l': 84, 'tail0': 40}, True)


@clip('harpy', 'volley')
def _(m, n, w):
    act(m, n, w + .5, (w * .6, {'body': 20, 'body+': (0, 3, 2), 'wing_r': (0, -44, 40), 'wing_l': (0, 44, -40), 'tip_r': (0, -20, 20), 'tip_l': (0, 20, -20)}), (w - .06, {'body': 22, 'wing_r': (0, -48, 42), 'wing_l': (0, 48, -42)}), (w, {'body': -16, 'wing_r': (0, 60, 4), 'wing_l': (0, -60, -4), 'tip_r': (0, 40, 0), 'tip_l': (0, -40, 0), 'hi_head': 14}), (w + .14, {'body': -14, 'wing_r': (0, 56, 0), 'wing_l': (0, -56, 0)}))
