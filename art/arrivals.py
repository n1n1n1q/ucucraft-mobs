"""How each mob enters the world, and how it runs at a player.

A spawn clip ends in the pose that idle starts with. Every mob draws its own timing, side and sway from its
seed, so two neighbours that share a style do not move as one.
"""
from rigs import ease, sin, cos

R, P, S = 'rotation', 'position', 'scale'
O, ONE = (0, 0, 0), (1, 1, 1)


def humanoid(m):
    return 'leg_r' in m.bones and 'arm_r' in m.bones


def rest(m, bone, channel=R):
    """Where idle holds a limb, so the clip lands there."""
    track = m.anims['idle']['tracks'].get((bone, channel))
    return tuple(track(0)) if callable(track) else tuple(track[0][1]) if track else O


def dig(m, k, j):
    """Hands break the surface first, then it hauls itself out on one knee."""
    h = m.height + 4
    out = {('root', P): [(0, (0, -h, 0)), (.14, (0, -h * .62, 0)), (.26, (0, -h * .62, 0)), (.46, (0, -h * .28, 0)), (.56, (0, -h * .31, 0)), (.84, (0, 1, 0)), (1, O)],
           ('root', R): [(0, (0, 14 * k, 0)), (.26, (0, 14 * k, 5 * k)), (.46, (-9, 8 * k, -6 * k)), (.6, (-13, 4 * k, 4 * k)), (.84, (4, 0, 0)), (1, O)]}
    if humanoid(m):
        r, l = rest(m, 'arm_r'), rest(m, 'arm_l')
        lead, trail = (('arm_r', r), ('arm_l', l)) if k > 0 else (('arm_l', l), ('arm_r', r))
        for (bone, end), late, side in ((lead, 0, k), (trail, .08, -k)):
            out[bone, R] = [(0, (176, 0, 6 * side)), (.14 + late, (168, 0, -6 * side)), (.26 + late, (182, 0, 14 * side)), (.46, (112, 0, 34 * side)), (.6, (62, 0, 30 * side)), (.84, (end[0] * .7, 0, 8 * side)), (1, end)]
        up, down = ('leg_r', 'leg_l') if k > 0 else ('leg_l', 'leg_r')
        out[up, R] = [(0, O), (.5, (8, 0, 0)), (.66, (74, 0, 0)), (.8, (40, 0, 0)), (1, O)]
        out[down, R] = [(0, O), (.5, (-24, 0, 0)), (.7, (-38, 0, 0)), (1, O)]
        out[m.neck, R] = [(0, (34, 0, 0)), (.3, (30, 0, 0)), (.46, (-18, 16 * k, 0)), (.64, (-10, -14 * k, 0)), (.84, (8, 0, 0)), (1, O)]
    return 1.5 + j, out


def whirl(m, k, j):
    """Spun up out of drifting sand."""
    h = m.height + 4
    turns = [(i / 12, (0, k * 900 * (1 - i / 12) ** 1.7, 0)) for i in range(13)]
    out = {('root', P): [(0, (0, -h, 0)), (.55, (0, -h * .25, 0)), (.8, (0, 2.4, 0)), (1, O)], ('root', R): turns}
    if humanoid(m):
        out |= {('arm_r', R): [(0, (8, 0, 60)), (.6, (14, 0, 84)), (1, rest(m, 'arm_r'))], ('arm_l', R): [(0, (8, 0, -60)), (.6, (14, 0, -84)), (1, rest(m, 'arm_l'))]}
    return 1.3 + j, out


def gather(m, k, j):
    """Loose bones jump together from the feet up. The skull arrives last and settles with a wobble."""
    out = {('leg_r', P): [(0, (0, -16, 0)), (.1, (0, -16, 0)), (.26, (0, 3, 0)), (.34, O), (1, O)], ('leg_l', P): [(0, (0, -16, 0)), (.2, (0, -16, 0)), (.34, (0, 3, 0)), (.42, O), (1, O)],
           ('leg_r', R): [(0, (0, 90 * k, 40)), (.3, O), (1, O)], ('leg_l', R): [(0, (0, -90 * k, -40)), (.38, O), (1, O)],
           ('body', P): [(0, (0, -52, 0)), (.3, (0, -52, 0)), (.52, (0, 5, 0)), (.6, (0, -.6, 0)), (.68, O), (1, O)], ('body', R): [(0, (0, 150 * k, 0)), (.3, (0, 150 * k, 0)), (.56, (0, -12 * k, 0)), (.68, O), (1, O)],
           (m.neck, P): [(0, (0, -20, 0)), (.56, (0, -20, 0)), (.57, (9 * k, 2, -3)), (.74, (2 * k, 10, 0)), (.86, (0, -.5, 0)), (.92, (0, .7, 0)), (1, O)],
           (m.neck, R): [(0, (0, 170 * k, 0)), (.58, (40, 170 * k, 0)), (.74, (-30, 60 * k, 20)), (.86, (0, -14 * k, 0)), (.93, (0, 7 * k, 0)), (1, O)]}
    for s, side, late in (('arm_r', 1, 0), ('arm_l', -1, .08)):
        out[s, P] = [(0, (16 * side, -16, 0)), (.46 + late, (14 * side, -12, 0)), (.62 + late, (3 * side, 4, 0)), (.7 + late, O), (1, O)]
        out[s, R] = [(0, (170, 0, 90 * side)), (.46 + late, (150, 0, 70 * side)), (.7 + late, (-14, 0, 6 * side)), (1, rest(m, s))]
    return 1.5 + j, out


def sprout(m, k, j):
    """Pushes up like a shoot: thin first, then a fat bounce."""
    return 1.2 + j, {('root', P): [(0, (0, -m.height - 4, 0)), (.2, (0, -m.height * .7, 0)), (.3, (0, -m.height * .7, 0)), (.62, (0, 3, 0)), (.74, O), (1, O)],
                     ('root', S): [(0, (.6, 1.2, .6)), (.3, (.66, 1.12, .66)), (.6, (.8, 1.24, .8)), (.76, (1.2, .78, 1.2)), (.88, (.95, 1.07, .95)), (1, ONE)],
                     ('root', R): [(0, (0, 160 * k, 0)), (.3, (0, 110 * k, 5)), (.62, (0, 12 * k, -4)), (.8, O), (1, O)],
                     (m.neck, R): [(0, (28, 0, 0)), (.62, (24, 0, 0)), (.8, (-12, 0, 0)), (1, O)]}


def spider_legs(m, keys):
    """keys: [(time, lift, yaw)] for all eight, the front pair a little ahead."""
    return {(f'leg_{s}{n}', R): [(max(0, min(1, t - (.04 if n == '1' else 0))) if 0 < t < 1 else t, (0, yaw * q, lift * q)) for t, lift, yaw in keys]
            for s, q in (('r', 1), ('l', -1)) for n in '1234' if f'leg_{s}{n}' in m.bones}


def thread(m, k, j):
    """Comes down on a line with its legs folded, touches, and spreads."""
    return 1.4 + j, {('root', P): [(0, (0, 62, 0)), (.3, (0, 26, 0)), (.42, (0, 22, 0)), (.64, (0, 5, 0)), (.72, (0, 0, 0)), (.8, (0, 1.6, 0)), (1, O)],
                     ('root', R): [(0, (0, 210 * k, 0)), (.3, (0, 100 * k, 0)), (.64, (0, 14 * k, 0)), (.76, O), (1, O)],
                     ('body', P): [(0, O), (.68, O), (.75, (0, -3.6, 0)), (.9, (0, -3, 0)), (1, O)], ('body', R): [(0, (-34, 0, 0)), (.5, (-26, 0, 0)), (.72, (4, 0, 0)), (1, O)],
                     **spider_legs(m, [(0, 78, 0), (.5, 70, 0), (.66, 26, 0), (.75, 15, 0), (.9, 12, 0), (1, 0, 0)])}


def burst(m, k, j):
    """Trapdoor hunter or crab. Feelers test the air, then everything comes out at once."""
    h = m.height
    out = {('root', P): [(0, (0, -h - 6, 0)), (.16, (0, -h * .62, 0)), (.4, (0, -h * .62, 0)), (.58, (0, 9, -1)), (.72, (0, 0, 0)), (.8, (0, 1.4, 0)), (1, O)],
           ('root', R): [(0, (30, 0, 0)), (.16, (24, 8 * k, 0)), (.3, (24, -8 * k, 0)), (.42, (28, 0, 0)), (.6, (8, 0, 10 * k)), (.72, (-5, 0, 0)), (1, O)],
           **spider_legs(m, [(0, 60, 0), (.16, 52, 10), (.3, 58, -12), (.42, 46, 0), (.6, 34, 0), (.72, 2, 0), (.78, 15, 0), (.9, 12, 0), (1, 0, 0)]),
           ('body', P): [(0, O), (.7, O), (.78, (0, -3.6, 0)), (.9, (0, -3, 0)), (1, O)]}
    for s, q in (('r', 1), ('l', -1)):
        if 'claw_' + s in m.bones:
            out['claw_' + s, R] = [(0, (70, 0, 0)), (.16, (60, 10 * q, 0)), (.42, (66, -10 * q, 0)), (.6, (48, 24 * q, 0)), (.76, (-8, 0, 0)), (1, O)]
            out['pinch_' + s, R] = [(0, O), (.2, (0, 34 * q, 0)), (.26, O), (.34, (0, 34 * q, 0)), (.42, O), (.58, (0, 38 * q, 0)), (.8, O), (1, O)]
    return 1.3 + j, out


def swirl(m, k, j):
    """Loose matter winds itself into a body."""
    out = {('body', S): [(0, (.06, .06, .06)), (.3, (.5, .22, .5)), (.62, (1.22, .84, 1.22)), (.8, (.94, 1.08, .94)), (1, ONE)],
           ('body', P): [(0, (0, -11, 0)), (.3, (0, -9, 0)), (.64, (0, 4, 0)), (.82, (0, -.6, 0)), (1, O)], ('body', R): [(i / 12, (0, k * 840 * (1 - i / 12) ** 1.8, 0)) for i in range(13)]}
    if 'arm_r' in m.bones:
        out |= {('arm_r', R): [(0, (0, 0, 96)), (.6, (20, 0, 84)), (.82, (40, 0, 10)), (1, rest(m, 'arm_r'))], ('arm_l', R): [(0, (0, 0, -96)), (.6, (20, 0, -84)), (.82, (40, 0, -10)), (1, rest(m, 'arm_l'))]}
    return 1.2 + j, out


def shade(m, k, j):
    """A flat shadow that stands up."""
    out = {('root', S): [(0, (.2, .01, .2)), (.26, (1.5, .012, 1.5)), (.36, (1.35, .05, 1.35)), (.66, (.62, 1.18, .62)), (.82, (1.08, .95, 1.08)), (1, ONE)], ('root', R): [(0, (0, 60 * k, 0)), (.4, (0, 30 * k, 0)), (.8, O), (1, O)],
           (m.neck, R): [(0, (-40, 0, 0)), (.6, (-38, 0, 0)), (.86, (9, 0, 0)), (1, O)]}
    if humanoid(m):
        out |= {('arm_r', R): [(0, (10, 0, 30)), (.5, (20, 0, 46)), (.8, (14, 0, 12)), (1, rest(m, 'arm_r'))], ('arm_l', R): [(0, (10, 0, -30)), (.5, (20, 0, -46)), (.8, (14, 0, -12)), (1, rest(m, 'arm_l'))]}
    return 1.3 + j, out


def drift(m, k, j):
    """Sinks out of the lights overhead and unfolds."""
    out = {('root', P): [(0, (0, 46, 0)), (.5, (3 * k, 14, 0)), (.8, (-1 * k, 1.5, 0)), (1, O)], ('root', R): [(0, (0, 170 * k, 0)), (.5, (0, 70 * k, 6 * k)), (.8, (0, 10 * k, -3 * k)), (1, O)],
           ('root', S): [(0, (.08, .08, .08)), (.3, (.6, .7, .6)), (.6, (1.04, 1.04, 1.04)), (1, ONE)]}
    if humanoid(m):
        out |= {('arm_r', R): [(0, (10, 0, 100)), (.6, (6, 0, 74)), (1, rest(m, 'arm_r'))], ('arm_l', R): [(0, (10, 0, -100)), (.6, (6, 0, -74)), (1, rest(m, 'arm_l'))], ('leg_r', R): [(0, (18, 0, 0)), (.8, (12, 0, 0)), (1, O)], ('leg_l', R): [(0, (-14, 0, 0)), (.8, (-8, 0, 0)), (1, O)]}
    return 1.5 + j, out


def crash(m, k, j):
    """Falls with the meteors, lands in a crouch and straightens."""
    out = {('root', P): [(0, (36 * k, 110, 40)), (.3, (0, -2, 0)), (.38, (0, 3, 0)), (.46, O), (1, O)], ('root', R): [(0, (50, 0, -60 * k)), (.28, (20, 0, -14 * k)), (.34, O), (1, O)],
           ('root', S): [(0, (.8, 1.2, .8)), (.28, (.85, 1.2, .85)), (.34, (1.3, .62, 1.3)), (.48, (1.12, .8, 1.12)), (.66, (1.1, .84, 1.1)), (.86, (.97, 1.04, .97)), (1, ONE)],
           (m.neck, R): [(0, (30, 0, 0)), (.34, (-34, 0, 0)), (.64, (-30, 0, 0)), (.86, (6, 0, 0)), (1, O)]}
    if humanoid(m):
        out |= {('arm_r', R): [(0, (170, 0, 30)), (.34, (34, 0, 24)), (.64, (30, 0, 26)), (1, rest(m, 'arm_r'))], ('arm_l', R): [(0, (170, 0, -30)), (.34, (-20, 0, -34)), (.64, (-16, 0, -30)), (1, rest(m, 'arm_l'))]}
    return 1.3 + j, out


def tide(m, k, j):
    """Carried up by the water, loose as weed until its feet find ground."""
    h = m.height + 4
    out = {('root', P): [(0, (0, -h, 4)), (.5, (0, -h * .2, 1)), (.72, (0, 3, 0)), (.88, (0, -.6, 0)), (1, O)], ('root', R): [(0, (34, 50 * k, 12)), (.3, (22, 30 * k, -12)), (.56, (10, 10 * k, 9)), (.8, (-5, 0, -3)), (1, O)]}
    if humanoid(m):
        for s, q, p in (('arm_r', 1, 0), ('arm_l', -1, .08)):
            out[s, R] = [(0, (150, 0, 44 * q)), (.26 + p, (120, 0, 78 * q)), (.5 + p, (150, 0, 34 * q)), (.76, (60, 0, 40 * q)), (1, rest(m, s))]
        out |= {('leg_r', R): [(0, (-30, 0, 4)), (.3, (14, 0, 4)), (.6, (-20, 0, 2)), (.84, O), (1, O)], ('leg_l', R): [(0, (12, 0, -4)), (.3, (-28, 0, -4)), (.6, (16, 0, -2)), (.84, O), (1, O)],
                (m.neck, R): [(0, (-34, 0, 14)), (.5, (-26, 0, -12)), (.8, (10, 0, 0)), (1, O)]}
    return 1.4 + j, out


def vault(m, k, j):
    """Over the rail: both hands on it, one leg across, boots on the planks."""
    out = {('root', P): [(0, (0, -m.height, 12)), (.26, (0, -m.height * .5, 12)), (.36, (0, -m.height * .5, 12)), (.62, (0, 8, 4)), (.78, (0, -.8, 0)), (1, O)],
           ('root', R): [(0, (-10, 0, 0)), (.36, (-16, 0, 6 * k)), (.6, (-26, 0, 18 * k)), (.78, (6, 0, 0)), (1, O)]}
    if humanoid(m):
        out |= {('arm_r', R): [(0, (172, 0, 4)), (.36, (160, 0, 4)), (.6, (50, 0, 10)), (.78, (20, 0, 30)), (1, rest(m, 'arm_r'))], ('arm_l', R): [(0, (172, 0, -4)), (.36, (160, 0, -4)), (.6, (50, 0, -10)), (.78, (20, 0, -30)), (1, rest(m, 'arm_l'))],
                ('leg_r', R): [(0, O), (.36, (20, 0, 0)), (.6, (80, 0, 30 if k > 0 else 0)), (.78, (30, 0, 0)), (1, O)], ('leg_l', R): [(0, O), (.36, (-10, 0, 0)), (.6, (-20, 0, 0 if k > 0 else -50)), (.78, (-24, 0, 0)), (1, O)]}
    return 1.1 + j, out


def warp(m, k, j):
    """A crack in the air widens into a body. Also plays when it teleports.

    The client draws the eyes of the hidden enderman from the first frame. They hang in the air alone, then the head
    closes around them. So it may stretch sideways but never upward, which would lift the chin off those eyes.
    """
    return .7, {('root', S): [(0, (.03, 1, .03)), (.18, (.06, 1, .7)), (.3, (.7, .97, .06)), (.46, (1.3, .9, 1.3)), (.72, (1.03, 1, 1.03)), (1, ONE)],
                ('root', P): [(0, O), (.18, (3 * k, 0, 0)), (.3, (-3 * k, 0, 0)), (.46, (1 * k, 0, 0)), (.72, O), (1, O)]}


def slither(m, k, j):
    """Noses out of a crack and pulls the rest after it."""
    out = {('root', P): [(0, (0, -20, 16)), (.22, (0, -10, 12)), (.36, (0, -10, 12)), (.66, (0, 1.5, 2)), (.8, (0, -.4, 0)), (1, O)], ('root', R): [(0, (58, 0, 0)), (.36, (50, 0, 0)), (.66, (10, 0, 0)), (.8, (-5, 0, 0)), (1, O)],
           (m.neck, R): [(0, (-20, 0, 0)), (.22, (-26, 24 * k, 0)), (.36, (-26, -24 * k, 0)), (.6, (-10, 0, 0)), (1, O)]}
    for i, b in enumerate(b for b in ('waist', 'tail0', 'tail1', 'tail2') if b in m.bones):
        out[b, R] = [(0, (0, 18 * k, 0)), (.3, (0, -16 * k, 0)), (.5 + i * .05, (0, 22 * k, 0)), (.68 + i * .05, (0, -18 * k, 0)), (.84, (0, 6 * k, 0)), (1, O)]
    for s, q in (('rf', 1), ('lf', -1), ('rb', 1), ('lb', -1)):
        a = k * q * (1 if s[1] == 'f' else -1)
        out['leg_' + s, R] = [(0, (0, 30 * q, 20 * q)), (.36, (0, 34 * a * q, 14 * q)), (.5, (0, -34 * a * q, 24 * q)), (.66, (0, 26 * a * q, 10 * q)), (.82, O), (1, O)]
    return 1.3 + j, out


def surface(m, k, j):
    """Grows out of the gloom below."""
    if m.kind == 'serpent':
        return 1.4, {('root', P): [(0, (0, -22, 0)), (.72, (0, -2, 0)), (1, O)]}
    return 1.4 + j, {('root', P): [(0, (0, -30, 10)), (.6, (0, -4, 2)), (.82, (0, 1.4, 0)), (1, O)], ('root', R): [(0, (36, 24 * k, 16 * k)), (.5, (20, 10 * k, -8 * k)), (.8, (-5, 0, 0)), (1, O)],
                     ('root', S): [(0, (.1, .1, .1)), (.3, (.55, .55, .55)), (.7, (1.04, 1.04, 1.04)), (1, ONE)]}


def bloom(m, k, j):
    """Opens like an umbrella."""
    return 1.3 + j, {('root', S): [(0, (.1, .1, .1)), (.3, (.3, .9, .3)), (.56, (1.24, .6, 1.24)), (.76, (.9, 1.12, .9)), (1, ONE)], ('root', P): [(0, (0, -10, 0)), (.5, (0, -3, 0)), (.76, (0, 2, 0)), (1, O)], ('root', R): [(0, (0, 120 * k, 0)), (.7, (0, 10 * k, 0)), (1, O)]}


def swoop(m, k, j):
    """Out of the sun on folded wings, then a braking beat."""
    out = {('root', P): [(0, (20 * k, 60, 70)), (.44, (6 * k, 12, 22)), (.66, (0, -3, 4)), (.84, (0, 1.4, 0)), (1, O)], ('root', R): [(0, (-40, 18 * k, -24 * k)), (.44, (-30, 10 * k, -14 * k)), (.66, (26, 0, 0)), (.84, (8, 0, 0)), (1, O)],
           ('root', S): [(0, (.15, .15, .15)), (.5, (.9, .9, .9)), (.7, ONE), (1, ONE)]}
    for s, q in (('r', 1), ('l', -1)):
        out['wing_' + s, R] = [(0, (0, -36 * q, 30 * q)), (.44, (0, -30 * q, 24 * q)), (.6, (0, 0, 56 * q)), (.7, (0, 0, -34 * q)), (.82, (0, 0, 40 * q)), (.92, (0, 0, -16 * q)), (1, rest(m, 'wing_' + s))]
        if 'tip_' + s in m.bones:
            out['tip_' + s, R] = [(0, (0, -30 * q, -40 * q)), (.44, (0, -24 * q, -34 * q)), (.62, (0, 0, 20 * q)), (.72, (0, 0, -40 * q)), (.84, (0, 0, 24 * q)), (1, rest(m, 'tip_' + s))]
    return 1.2 + j, out


STYLES = dict(dig=dig, whirl=whirl, gather=gather, sprout=sprout, thread=thread, burst=burst, swirl=swirl, shade=shade, drift=drift, crash=crash, tide=tide,
              vault=vault, warp=warp, slither=slither, surface=surface, bloom=bloom, swoop=swoop)


def arrive(m, style):
    rng = m.rng
    k = 1 if rng.random() < .5 else -1
    m.height = max(c.at[1] + c.size[1] for c in m.cubes)
    m.neck = next((b for b in ('hi_head', 'head') if b in m.bones), 'body')
    length, tracks = STYLES[style](m, k, round(rng.random() * 4) * .05 - .1)
    for (bone, channel), keys in tracks.items():
        if bone in m.bones and channel != S and not (channel == R and keys[-1][1] != O):
            keys[-1] = (1, rest(m, bone, channel))
    m.anim('spawn', round(length, 2), {key: ease(keys) for key, keys in tracks.items() if key[0] in m.bones}, False)
    m.anims['spawn']['step'] = .05


# ================================================================ chase
def run(m, opt):
    """Full-body pursuit. It replaces walk, so it carries the legs as well as the threat."""
    kind = m.kind
    if kind in ('zombie', 'skeleton'):
        shooter = kind == 'skeleton'
        ar, al = opt.get('arm_r', opt.get('reach', 80)), opt.get('arm_l', opt.get('reach', 80))
        lean = opt.get('lean', 0)
        claw = lambda base, side: ((lambda t: (102 + 24 * sin(t * 2 + .25 * side), 0, 8 * side + 6 * cos(t))) if base >= 60 or ar < 60 and al < 60 and not opt.get('blade') else
                                   (lambda t: (base + 12 + 14 * side * sin(t), 0, 4 * side)))
        arms = ({('arm_r', R): lambda t: (90 + 2.5 * sin(2 * t), 5, 0), ('arm_l', R): lambda t: (88 - 2.5 * sin(2 * t), -34, 0)} if shooter else
                {('arm_r', R): (lambda t: (128 + 10 * sin(2 * t), 0, -22)) if opt.get('blade') else claw(ar, 1), ('arm_l', R): claw(al, -1)})
        amp, length, tilt = (40, .9, -4) if shooter else (48, .9 * opt.get('cycle', 1), -13)
        tracks = {('leg_r', R): lambda t: (amp * sin(t) + 4, 0, 0), ('leg_l', R): lambda t: (-amp * sin(t) + 4, 0, 0), **arms,
                  ('body', R): lambda t: (lean + tilt + 2 * cos(2 * t), 5 * sin(t), 4 * sin(t)), ('root', P): lambda t: (0, -.8 + 1.5 * abs(cos(t)), 0),
                  ('hi_head', R): lambda t: (-tilt * .7, -4 * sin(t), -3 * sin(t))}
    elif kind == 'creeper':
        gait = dict(rf=0, lb=0, lf=.5, rb=.5)
        length = .7
        tracks = {**{('leg_' + n, R): (lambda t, p=p: (50 * sin(t + p), 0, 0)) for n, p in gait.items()}, ('body', R): lambda t: (-17 + 3 * cos(2 * t), 0, 5 * sin(t)), ('body', P): lambda t: (0, -.8, -1),
                  ('body', S): lambda t: (1 + .03 * sin(2 * t), 1 - .04 * sin(2 * t), 1 + .03 * sin(2 * t)), ('hi_head', R): lambda t: (13 - 3 * cos(2 * t), 0, -3 * sin(t)), ('root', P): lambda t: (0, 1.1 * abs(sin(t)), 0)}
    elif kind in ('spider', 'crab'):
        phase = {'1': .75, '2': .25, '3': .5, '4': 0.}
        length, tracks = .5, {}
        for s, k in (('r', 1), ('l', -1)):
            for n, p in phase.items():
                tracks['leg_' + s + n, R] = lambda t, k=k, p=p + (0 if k > 0 else .5): (0, k * 27 * cos(t + p), k * (4 + 24 * max(0, sin(t + p))))
        if kind == 'spider':
            tracks |= {('body', R): lambda t: (-9 + 2 * sin(2 * t), 3 * sin(t), 0), ('body', P): lambda t: (0, -1.2 + .6 * sin(2 * t), 0), ('rear', R): lambda t: (17 + 3 * sin(2 * t), 4 * sin(t), 0), ('hi_head', R): lambda t: (7, 0, 0)}
        else:  # Runs with both claws up and snapping.
            tracks |= {('body', R): lambda t: (6, 0, 5 * sin(t)), ('body', P): lambda t: (0, .6 * abs(sin(2 * t)), 0)}
            for s, k in (('r', 1), ('l', -1)):
                tracks['claw_' + s, R] = lambda t, k=k: (34 + 7 * sin(t + .25 * k), 13 * k, 0)
                tracks['pinch_' + s, R] = lambda t, k=k: (0, k * 20 * max(0, sin(2 * t + .25 * k)), 0)
    elif kind == 'elemental':
        length = 1.2
        tracks = {('body', P): lambda t: (0, 1.8 * sin(t), -1), ('body', R): lambda t: (-21 + 3 * sin(t), 0, 4 * cos(t))}
        if 'arm_r' in m.bones:
            tracks |= {('arm_r', R): lambda t: (64 + 10 * sin(t), 0, 14), ('arm_l', R): lambda t: (64 - 10 * sin(t), 0, -14)}
    elif kind == 'rat':
        gait = dict(rf=0, lf=.1, rb=.5, lb=.6)
        length = .4
        tracks = {**{('leg_' + n, R): (lambda t, p=p: (58 * sin(t + p), 0, 0)) for n, p in gait.items()}, ('body', R): lambda t: (13 * sin(t + .1), 0, 0), ('hi_head', R): lambda t: (-11 * sin(t + .1), 0, 0), ('body', P): lambda t: (0, 1.7 * abs(sin(t)), 0)}
    elif kind in ('shark', 'angler', 'serpent', 'bird', 'jelly', 'manta') and 'chase' not in m.anims:
        # The same stroke, harder and with the mouth open.
        base = m.anims['walk']
        length = round(base['length'] * .7, 1)
        gain = lambda f: (lambda t: tuple(v * 1.22 for v in f(t)))
        tracks = {key: gain(f) if callable(f) and key[1] == R else f for key, f in base['tracks'].items() if callable(f)}
        if 'jaw' in m.bones:
            tracks['jaw', R] = lambda t: (-17 - 7 * sin(t), 0, 0)
        m.anim('chase', length, tracks)
        m.anims['chase']['step'] = .1
        return
    else:
        return
    m.anim('chase', length, m.add_sways(tracks, length, True))
    m.anims['chase']['step'] = length / round(length / .1)
