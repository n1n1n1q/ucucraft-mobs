"""Vanilla-proportioned bodies and their animation sets."""
import math

import numpy as np

from core import Box, Model
from paint import (Mat, box, cover, drape, gradient, mix, noise, ramp, rgb, shift, speckle, sprite, stamp)

TAU = 2 * math.pi
sin, cos = (lambda t: math.sin(TAU * t)), (lambda t: math.cos(TAU * t))
X, Y, Z = (lambda f: lambda t: (f(t), 0, 0)), (lambda f: lambda t: (0, f(t), 0)), (lambda f: lambda t: (0, 0, f(t)))


class Rig(Model):
    """A model that also collects secondary motion for straps, leaves, lanterns and tails."""

    def __init__(self, name, rng):
        super().__init__(name, rng)
        self.sways, self.loops, self.kind, self.head, self.face = [], [], None, 'hi_head', None

    def sway(self, bone, amp, channel='rotation', beats=1, phase=0., walk=1.6):
        """Loose part. `beats` is cycles per four-second idle, `walk` scales the moving amplitude."""
        self.sways.append((bone, channel, tuple(amp), beats, phase, walk))
        return bone

    def spin(self, bone, axis, seconds=4, turns=1):
        self.loops.append((bone, axis, turns))
        return bone

    def loose(self, name, pivot, parent, amp=(4, 0, 2), beats=1, phase=0., rot=(0, 0, 0), walk=1.6, channel='rotation'):
        self.bone(name, pivot, parent, rot)
        return self.sway(name, amp, channel, beats, phase, walk)

    def add_sways(self, tracks, length, walking):
        for bone, channel, amp, beats, phase, walk in self.sways:
            if (bone, channel) in tracks:
                continue
            # Whole cycles only, otherwise the loop pops.
            n = max(1, round(beats * (length / 4 if not walking else 1)))
            gain = walk if walking else 1
            rest = (1, 1, 1) if channel == 'scale' else (0, 0, 0)
            tracks[bone, channel] = (lambda t, a=amp, n=n, p=phase, g=gain, r=rest:
                                     tuple(r[i] + a[i] * g * sin(n * t + p + i * .13) for i in range(3)))
        for bone, axis, turns in self.loops:
            sign, n = (1 if turns > 0 else -1), abs(turns) * (1 if walking else max(1, round(length / 2)))
                        # Linear key interpolation needs spans below a half turn.
            parts = 4 * n
            tracks[bone, 'rotation'] = [(length * i / parts, tuple(sign * 360 * n * i / parts * (axis == k) for k in 'xyz'))
                                        for i in range(parts + 1)]
        return tracks


def ease(points):
    """Piecewise smooth one-shot curve from (fraction, value) stops."""
    def at(t):
        for (a, u), (b, v) in zip(points, points[1:]):
            if t <= b:
                f = (t - a) / max(1e-6, b - a)
                f = f * f * (3 - 2 * f)
                return tuple(x + (y - x) * f for x, y in zip(u, v))
        return points[-1][1]
    return at


# ================================================================ humanoid
ZOMBIE_FACE = """
........
........
........
.bb..bb.
.ew..we.
...nn...
..mmmm..
........"""
SKULL_FACE = """
........
........
........
.bb..bb.
.ee..ee.
b..nn..b
.mmmmmm.
.b.b.b.b"""
CREEPER_FACE = """
........
........
.ee..ee.
.ep..pe.
...ee...
..eeee..
..eeee..
..e..e.."""


def face_colors(mat, eye='#15131a', pupil=None, deep=None):
    r = mat.ramp
    return dict(b=r[1], n=r[max(0, 1)], m=r[1], l=r[-1], k=r[0], e=eye, w=pupil if pupil is not None else eye,
                p=pupil if pupil is not None else eye, d=deep if deep is not None else r[0])


def glow_face(m, bone, art, colors, at, inflate=.0, depth=.04, level=12, size=(8, 8)):
    """Emissive eyes float just in front of the painted face."""
    x, y, z = at
    img = sprite(art, colors)
    m.plane(bone, (x, y, z - depth - inflate), size, img, name='eyes', glow=level)
    m.cubes[-1].faces = ('north',)


def skeleton_bones(m, slim=False):
    m.bone('root', (0, 0, 0))
    m.bone('body', (0, 12, 0), 'root')
    m.bone('hi_head', (0, 24, 0), 'body')
    m.bone('arm_r', (5, 22, 0), 'body')
    m.bone('arm_l', (-5, 22, 0), 'body')
    m.bone('leg_r', (2, 12, 0), 'root')
    m.bone('leg_l', (-2, 12, 0), 'root')
    m.shadow = (12, 31)


def zombie(m, skin, shirt, pants, shoe=None, face=ZOMBIE_FACE, eye='#14141c', pupil=None, sleeve=5, hem=10, jag=1.3,
           collar=True, glow=None, belt=None, sleeves=None, hair=None, pale=True):
    """Husk-style repaint: streaked skin, torn cloth and a shaded muzzle."""
    rng = m.rng
    skeleton_bones(m)
    m.kind, m.face = 'zombie', face
    head = box(rng, skin, 8, 8, 8)
    if pale:  # vanilla undead faces sit in a darker or lighter patch
        patch = skin.but(colors=np.array([mix(c, skin.ramp[0], .18) for c in skin.ramp])).paint(rng, 4, 8)
        mask = np.array([[0, 1, 1, 1, 1, 1, 1, 0], [1] * 8, [1] * 8, [0, 1, 1, 1, 1, 1, 1, 0]], bool)
        head.front[3:7][mask] = patch[mask]
    if hair:
        cover(rng, head, hair, 2, 1.2, .2)
    stamp(head.front, face, face_colors(skin, eye, pupil))
    m.cube('hi_head', (-4, 24, -4), (8, 8, 8), head, name='head')
    if glow:
        glow_face(m, 'hi_head', ''.join(c if c in 'ew\n' else '.' for c in face), dict(e=glow, w=pupil if pupil is not None else glow), (-4, 24, -4))

    body = box(rng, shirt, 8, 12, 4)
    if collar:
        stamp(body.front, "..hddh..\n...hh...", dict(h=skin.ramp[2], d=skin.ramp[1]))
        stamp(body.top, "........\n..hhhh..\n..hhhh..", dict(h=skin.ramp[1]))
    cover(rng, body, pants, 1.6, 1.0, .2, up=True, shadow=False)
    if belt is not None:
        row = body.side.shape[0] - 3
        body.side[row, :, :3] = belt.paint(rng, 1, body.side.shape[1])[0, :, :3]
    m.cube('body', (-4, 12, -2), (8, 12, 4), body, name='torso')

    arm = box(rng, skin, 4, 12, 4)
    if sleeve:
        cover(rng, arm, sleeves or shirt, sleeve, jag)
    arm.bottom[:] = skin.paint(rng, 4, 4, True, -.25)
    m.cube('arm_r', (4, 12, -2), (4, 12, 4), arm, name='arm')
    other = box(rng, skin, 4, 12, 4)
    if sleeve:
        cover(rng, other, sleeves or shirt, sleeve, jag)
    m.cube('arm_l', (-8, 12, -2), (4, 12, 4), other, name='arm')

    for bone, x in (('leg_r', 0), ('leg_l', -4)):
        leg = box(rng, skin, 4, 12, 4)
        cover(rng, leg, pants, hem, jag)
        if shoe:
            cover(rng, leg, shoe, 2.4, .5, 0, up=True)
        m.cube(bone, (x, 0, -2), (4, 12, 4), leg, name='leg')
    return m


RIBS_FRONT = """
hhhhhhhh
...hh...
lhhhhhhl
...hd...
lhhhhhhl
...dd...
.hhhhhh.
...hd...
..h..h..
........
........
........"""
RIBS_BACK = """
.hhhhhh.
...hh...
hhhhhhhh
...dh...
hhhhhhhh
...hh...
.hhhhhh.
...dh...
...hh...
...hh...
...dh...
...hh..."""
RIBS_SIDE = """
.hh.
....
hhhh
....
dhhh
....
.hh.
....
....
....
....
...."""


def skeleton(m, bone, face=SKULL_FACE, eye='#1b1920', pupil=None, glow=None, wear=None, limbs=None, bow=True, ribs=True, bowmat=None,
             grip=None):
    """Vanilla skeleton silhouette. Ribs are double-sided so the chest stays open from every angle."""
    rng = m.rng
    skeleton_bones(m)
    m.kind, m.face = 'skeleton', face
    r = bone.ramp
    head = box(rng, bone, 8, 8, 8, edge=.04)
    stamp(head.front, face, dict(b=r[2], n=r[0], m=r[0], e=eye, w=pupil if pupil is not None else eye, l=r[-1], d=r[1], k=r[0]))
    m.cube('hi_head', (-4, 24, -4), (8, 8, 8), head, name='skull')
    if glow:
        glow_face(m, 'hi_head', ''.join(c if c in 'ew\n' else '.' for c in face), dict(e=glow, w=pupil if pupil is not None else glow), (-4, 24, -4))
    if ribs:
        tones = dict(h=r[-2], l=r[-1], d=r[2])
        def grid(art, h, w):
            img = bone.paint(rng, h, w)
            mask = np.zeros((h, w), bool)
            for j, row in enumerate(art.strip('\n').split('\n')):
                for i, c in enumerate(row):
                    mask[j, i] = c != '.'
                    if c == 'd':
                        img[j, i, :3] = tones['d']
            img[~mask] = 0
            return img
        m.plane('body', (-4, 12, -2), (8, 12), grid(RIBS_FRONT, 12, 8), name='ribs')
        m.plane('body', (-4, 12, 2), (8, 12), grid(RIBS_BACK, 12, 8)[:, ::-1], name='ribs')
        m.plane('body', (-3.98, 12, -2), (4, 12), grid(RIBS_SIDE, 12, 4), axis='x', name='ribs')
        m.plane('body', (3.98, 12, -2), (4, 12), grid(RIBS_SIDE, 12, 4), axis='x', name='ribs')
        m.cube('body', (-1, 13, .8), (2, 11, 1), box(rng, bone, 2, 11, 1, edge=0), name='spine')
        top = box(rng, bone, 8, 1, 4)
        m.cube('body', (-4, 23, -2), (8, 1, 4), top, name='shoulders')
        pelvis = box(rng, bone, 8, 2, 4)
        m.cube('body', (-4, 12, -2), (8, 2, 4), pelvis, name='pelvis')
    for side, x in (('r', 4), ('l', -6)):
        arm = box(rng, limbs or bone, 2, 12, 2, edge=0)
        if wear:
            cover(rng, arm, wear, 4, 1)
        m.cube('arm_' + side, (x, 12, -1), (2, 12, 2), arm, name='arm')
        leg = box(rng, limbs or bone, 2, 12, 2, edge=0)
        if wear:
            cover(rng, leg, wear, 6, 1.5)
        m.cube('leg_' + side, (1 if side == 'r' else -3, 0, -1), (2, 12, 2), leg, name='leg')
    if bow:
        make_bow(m, bowmat or Mat('#6b4a2b', 'plank'), grip or Mat('#b9b1a0', 'cloth'))
    return m


def make_bow(m, wood, grip, string='#d8d4cc', tip=None, span=1.):
    """Lies along Z under the hand, so it stands upright once the arm is raised to aim."""
    rng, b = m.rng, 'arm_r'
    c = (5, 11.4, 0)
    m.cube(b, (c[0] - .5, c[1] - .5, -1.5), (1, 1, 3), box(rng, grip, 1, 1, 3), name='grip')
    for s in (-1, 1):
        hinge = (c[0], c[1], s * 1.5)
        z0 = 1.5 if s > 0 else -6.5
        m.cube(b, (c[0] - .5, c[1] - .5, z0), (1, 1, 5), box(rng, wood, 1, 1, 5), name='bow',
               rot=(-22.5 * s, 0, 0), origin=hinge)
        # Second segment folds further toward the archer.
        ey, ez = c[1] + 5 * math.sin(math.radians(22.5)), s * (1.5 + 5 * math.cos(math.radians(22.5)))
        m.cube(b, (c[0] - .5, ey - .5, ez if s > 0 else ez - 3), (1, 1, 3), box(rng, tip or wood, 1, 1, 3), name='bow',
               rot=(-45 * s, 0, 0), origin=(c[0], ey, ez))
    ty = c[1] + 5 * math.sin(math.radians(22.5)) + 2.1
    tz = 1.5 + 5 * math.cos(math.radians(22.5)) + 2.1
    img = np.zeros((1, 16, 4), np.uint8)
    img[:, :] = [*rgb(string), 255]
    m.cube(b, (c[0] - .15, ty - .15, -tz), (.3, .3, 2 * tz), flat(1, 1, math.ceil(2 * tz), string), name='string')


def flat(w, h, d, color):
    b = Box(w, h, d)
    for view in (b.side, b.top, b.bottom):
        view[:] = [*rgb(color).astype(int), 255]
    return b


# ================================================================ creeper
def creeper(m, mat, feet=None, face=CREEPER_FACE, eye='#16161c', pupil=None, glow=None, belly=None, head=None, girth=0, legs=None):
    """Classic silhouette. `girth` widens the torso the way heavier species carry themselves."""
    rng = m.rng
    m.kind, m.face = 'creeper', face
    m.bone('root', (0, 0, 0))
    m.bone('body', (0, 6, 0), 'root')
    m.bone('hi_head', (0, 18, 0), 'body')
    for name, x, z in (('leg_rf', 2, -2), ('leg_lf', -2, -2), ('leg_rb', 2, 2), ('leg_lb', -2, 2)):
        m.bone(name, (x, 6, z), 'root')
    m.shadow = (12, 27)
    skull = box(rng, head or mat, 8, 8, 8)
    r = (head or mat).ramp
    stamp(skull.front, face, dict(e=eye, p=pupil if pupil is not None else eye, b=r[1], d=r[0], l=r[-1], k=r[0], w=pupil if pupil is not None else eye))
    m.cube('hi_head', (-4, 18, -4), (8, 8, 8), skull, name='head')
    if glow:
        glow_face(m, 'hi_head', ''.join(c if c in 'pw\n' else '.' for c in face), dict(p=glow, w=glow), (-4, 18, -4))
    body = box(rng, mat, 8 + girth, 12, 4 + girth)
    if belly is not None:
        cover(rng, body, belly, 4, 1.5, .25, up=True, shadow=False)
    m.cube('body', (-4 - girth / 2, 6, -2 - girth / 2), (8 + girth, 12, 4 + girth), body, name='torso')
    for name, x, z in (('leg_rf', 0, -6), ('leg_lf', -4, -6), ('leg_rb', 0, 2), ('leg_lb', -4, 2)):
        leg = box(rng, legs or mat, 4, 6, 4)
        if feet is not None:
            cover(rng, leg, feet, 2.2, .8, .1, up=True)
        else:
            toe = leg.front if z < 0 else leg.back
            stamp(toe, "dd.d", dict(d=(legs or mat).ramp[0]), 0, 5)
        m.cube(name, (x, 0, z), (4, 6, 4), leg, name='foot')
    return m


# ================================================================ spider
SPIDER_FACE = """
........
..e..e..
........
.e.ee.e.
.ee..ee.
........
.f....f.
.f....f."""
LEGS = (('1', -1, 45, -45), ('2', 0, 22.5, -33), ('3', 1, -22.5, -33), ('4', 2, -45, -45))


def spider(m, mat, back=None, leg=None, eye='#c4201c', eye2=None, face=SPIDER_FACE, fang='#d9d2c4', knee=None, glow=True, rear=True, size=(10, 8, 12)):
    rng = m.rng
    m.kind, m.face = 'spider', face
    m.bone('root', (0, 0, 0))
    m.bone('body', (0, 9, 0), 'root')
    m.bone('hi_head', (0, 9, -3), 'body')
    m.bone('rear', (0, 9, 3), 'body')
    m.shadow = (20, 14)
    head = box(rng, mat, 8, 8, 8)
    colors = dict(e=eye, w=eye2 if eye2 is not None else eye, f=fang, b=mat.ramp[0], l=mat.ramp[-1], d=mat.ramp[1])
    stamp(head.front, face, colors)
    m.cube('hi_head', (-4, 5, -11), (8, 8, 8), head, name='head')
    if glow:
        glow_face(m, 'hi_head', ''.join(c if c in 'ew\n' else '.' for c in face), colors, (-4, 5, -11), level=15)
    for x in (-3, 2):
        m.cube('hi_head', (x, 3.2, -11.6), (1, 3, 1), box(rng, Mat(fang, 'bone'), 1, 3, 1, edge=0), name='fang', rot=(22.5, 0, 0))
    m.cube('body', (-3, 6, -3), (6, 6, 6), box(rng, mat, 6, 6, 6), name='thorax')
    if rear:
        w, h, d = size
        m.cube('rear', (-w / 2, 5, 3), size, box(rng, back or mat, w, h, d), name='abdomen')
    for n, z, yaw, roll in LEGS:
        for side in (1, -1):
            name = f"leg_{'r' if side > 0 else 'l'}{n}"
            m.bone(name, (4 * side, 9, z), 'root', (0, yaw * side, roll * side))
            art = box(rng, leg or mat, 16, 2, 2, edge=0)
            band = knee if knee is not None else (leg or mat).but(colors=np.array([shift(c, -.07) for c in (leg or mat).ramp]))
            joint = band.paint(rng, 2, 3)
            for view in (art.front, art.back):
                view[:, 7:10] = joint
            art.top[:, 7:10] = joint
            m.cube(name, (3 if side > 0 else -19, 8, z - 1), (16, 2, 2), art, name='leg')
    return m


# ================================================================ animation sets
EXTRA = {}  # creatures.py registers its own animation sets here


def clear_face(m):
    """Moss, snow and honey part around the painted eyes."""
    rows = [r.strip() for r in m.face.strip('\n').split('\n')]
    keep = 'ewpk' if m.kind == 'cow' else 'ewp' if m.kind != 'creeper' else 'epwkd'
    for cube in m.cubes:
        if cube.bone == m.head and getattr(cube, 'layer', False):
            for j, row in enumerate(rows):
                for i, c in enumerate(row):
                    if c in keep:
                        cube.box.front[j, i] = 0


def finish(m, **opt):
    """Attach idle, walk, attack, aim, hurt and death clips for the rig's species."""
    if m.face:
        clear_face(m)
    {'zombie': _zombie, 'skeleton': _skeleton, 'creeper': _creeper, 'spider': _spider, 'cow': _cow, **EXTRA}[m.kind](m, opt)
    if 'hurt' not in m.anims:
        m.anim('hurt', .3, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.35, (0, 0, 12)), (1, (0, 0, 0))])}, False)
    if 'death' not in m.anims:
        m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.16, (0, 0, 24)), (.42, (0, 0, 90)), (.5, (0, 0, 86)), (.56, (0, 0, 90)), (1, (0, 0, 90))]),
                              ('root', 'position'): ease([(0, (0, 0, 0)), (.42, (0, 2, 0)), (1, (0, 2, 0))])}, False)
    return m


def _loop(m, name, length, tracks, walking=False):
    m.anim(name, length, m.add_sways(tracks, length, walking))


def _zombie(m, opt):
    reach, speed = opt.get('reach', 80), opt.get('cycle', 1.0)
    ar, al = (opt.get('arm_r', reach), opt.get('arm_l', reach))
    # An arm held low is carrying something. Its load hangs plumb and stays low in a fight.
    raise_ = lambda base: max(base, 104) if base >= 60 or (ar < 60 and al < 60) else base
    for name, info in m.bones.items():
        if info['parent'] in ('arm_r', 'arm_l') and name in ('lantern', 'pail', 'bucket', 'lash_r', 'lash_l', 'chain_r', 'chain_l', 'sun'):
            info['rot'] = (-(ar if info['parent'] == 'arm_r' else al), 0, 0)
    lean = opt.get('lean', 0)
    breathe = {('arm_r', 'rotation'): lambda t: (ar + 2.6 * sin(t), 0, 1.5 + 1.6 * cos(t)),
               ('arm_l', 'rotation'): lambda t: (al - 2.6 * sin(t), 0, -1.5 - 1.6 * cos(t)),
               ('body', 'rotation'): lambda t: (lean + .8 * sin(t), 0, .5 * cos(t)),
               ('leg_r', 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))], ('leg_l', 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))],
               ('root', 'position'): [(0, (0, 0, 0)), (4, (0, 0, 0))]}
    _loop(m, 'idle', 4, breathe)
    _loop(m, 'walk', speed, {
        ('leg_r', 'rotation'): lambda t: (38 * sin(t), 0, 0), ('leg_l', 'rotation'): lambda t: (-38 * sin(t), 0, 0),
        ('arm_r', 'rotation'): lambda t: (ar + 5 * sin(t + .1), 0, 2 + 2 * cos(t)),
        ('arm_l', 'rotation'): lambda t: (al - 5 * sin(t + .1), 0, -2 - 2 * cos(t)),
        ('body', 'rotation'): lambda t: (lean - 2, 3 * sin(t), 2 * sin(t)),
        ('root', 'position'): lambda t: (0, -.5 + .6 * abs(cos(t)), 0)}, True)
    m.anim('aggro', 4, {('arm_r', 'rotation'): lambda t: (raise_(ar) + 3 * sin(2 * t), 0, 2 * cos(t)),
                        ('arm_l', 'rotation'): lambda t: (raise_(al) - 3 * sin(2 * t), 0, -2 * cos(t))})
    def swing(base):
        if raise_(base) == base:
            return ease([(0, (base, 0, 0)), (.3, (base + 14, 0, 0)), (.55, (base - 8, 0, 0)), (1, (base, 0, 0))])
        return ease([(0, (base, 0, 0)), (.3, (150, 0, 0)), (.55, (42, 0, 0)), (1, (base, 0, 0))])
    # A blade is drawn back over the shoulder and cut across, with the hips behind it.
    slash = ease([(0, (ar, 0, 0)), (.32, (158, 0, -24)), (.52, (26, 0, 30)), (.68, (18, 0, 34)), (1, (ar, 0, 0))])
    twist = [(0, (0, 0, 0)), (.32, (9, -22, 0)), (.52, (-14, 26, 0)), (.68, (-12, 24, 0)), (1, (0, 0, 0))]
    m.anim('attack', .6, {('arm_r', 'rotation'): slash if opt.get('blade') else swing(ar), ('arm_l', 'rotation'): swing(al),
                          ('body', 'rotation'): ease(twist if opt.get('blade') else [(0, (0, 0, 0)), (.3, (8, 0, 0)), (.55, (-13, 0, 0)), (1, (0, 0, 0))])}, False)
    rest = (0, 0, 0)
    if opt.get('leap'):  # Held through the air while boarding.
        m.anim('leap', .8, {('arm_r', 'rotation'): lambda t: (150 + 6 * sin(t), 0, -14), ('arm_l', 'rotation'): lambda t: (128 - 8 * sin(t), 0, -24),
                            ('leg_r', 'rotation'): lambda t: (46 + 5 * sin(t), 0, 6), ('leg_l', 'rotation'): lambda t: (-40 + 5 * sin(t), 0, -6),
                            ('body', 'rotation'): lambda t: (-10 + 2 * sin(t), 0, 0)})
    if opt.get('touch'):  # Match to the touch hole, then a flinch from the blast.
        m.anim('shoot', .9, {('arm_r', 'rotation'): ease([(0, (ar, 0, 0)), (.3, (64, -12, 0)), (.5, (66, -12, 0)), (.58, (34, 18, 8)), (1, (ar, 0, 0))]),
                             ('arm_l', 'rotation'): ease([(0, (al, 0, 0)), (.5, (al, 0, 0)), (.6, (138, -40, 0)), (.8, (134, -40, 0)), (1, (al, 0, 0))]),
                             ('body', 'rotation'): ease([(0, rest), (.3, (-12, 0, 0)), (.5, (-12, 0, 0)), (.6, (12, -10, 0)), (1, rest)])}, False)
    if opt.get('lash'):  # Swing the chain overhead and cast it.
        m.anim('shoot', .9, {('arm_r', 'rotation'): ease([(0, (ar, 0, 0)), (.3, (176, 0, 18)), (.5, (200, 0, -16)), (.62, (84, 0, 0)), (.8, (80, 0, 0)), (1, (ar, 0, 0))]),
                             ('chain_r', 'rotation'): ease([(0, rest), (.3, (-60, 0, 50)), (.5, (-90, 0, -40)), (.62, (0, 0, 0)), (1, rest)]),
                             ('body', 'rotation'): ease([(0, rest), (.4, (12, -18, 0)), (.62, (-16, 20, 0)), (1, rest)])}, False)
    if opt.get('signal'):  # Blade to the sky, then down at the enemy.
        m.anim('shoot', 1.2, {('arm_r', 'rotation'): ease([(0, (ar, 0, 0)), (.25, (168, 0, 8)), (.55, (170, 0, 8)), (.7, (62, 0, 0)), (.88, (60, 0, 0)), (1, (ar, 0, 0))]),
                              ('body', 'rotation'): ease([(0, rest), (.25, (9, 0, 0)), (.55, (9, 0, 0)), (.7, (-8, 0, 0)), (1, rest)])}, False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (11, 0, 4)), (1, (0, 0, 0))])}, False)
    flutter = lambda k, p: lambda t: (k + 18 * sin(2 * t + p), 0, 0)
    m.anim('swim', 1.2, {('root', 'rotation'): [(0, (-74, 0, 0)), (1.2, (-74, 0, 0))], ('root', 'position'): lambda t: (0, 8 + .8 * sin(t), 8),
                         ('leg_r', 'rotation'): flutter(0, 0), ('leg_l', 'rotation'): flutter(0, .5),
                         ('arm_r', 'rotation'): lambda t: (112 + 60 * cos(t), 0, 14 + 14 * sin(t)),
                         ('arm_l', 'rotation'): lambda t: (112 - 60 * cos(t), 0, -14 + 14 * sin(t)),
                         ('hi_head', 'rotation'): [(0, (48, 0, 0)), (1.2, (48, 0, 0))]})


def _skeleton(m, opt):
    _loop(m, 'idle', 4, {
        ('arm_r', 'rotation'): lambda t: (6 + 2.4 * sin(t), 0, 2.5 + 1.5 * cos(t)), ('arm_l', 'rotation'): lambda t: (-2.4 * sin(t), 0, -2.5 - 1.5 * cos(t)),
        ('body', 'rotation'): lambda t: (.8 * sin(t), 1.5 * cos(t), 0),
        ('leg_r', 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))], ('leg_l', 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))],
        ('root', 'position'): [(0, (0, 0, 0)), (4, (0, 0, 0))]})
    _loop(m, 'walk', 1.0, {
        ('leg_r', 'rotation'): lambda t: (38 * sin(t), 0, 0), ('leg_l', 'rotation'): lambda t: (-38 * sin(t), 0, 0),
        ('arm_r', 'rotation'): lambda t: (6 - 26 * sin(t), 0, 2), ('arm_l', 'rotation'): lambda t: (30 * sin(t), 0, -2),
        ('body', 'rotation'): lambda t: (-2, 5 * sin(t), 0), ('root', 'position'): lambda t: (0, -.5 + .7 * abs(cos(t)), 0)}, True)
    m.anim('aggro', 2, {('arm_r', 'rotation'): lambda t: (90 + 1.4 * sin(t), 5, 0), ('arm_l', 'rotation'): lambda t: (88 - 1.4 * sin(t), -34, 0)})
    m.anim('shoot', .5, {('arm_l', 'rotation'): ease([(0, (88, -34, 0)), (.2, (84, 14, 0)), (.5, (70, 26, 0)), (1, (88, -34, 0))]),
                         ('arm_r', 'rotation'): ease([(0, (90, 5, 0)), (.2, (99, 5, 0)), (1, (90, 5, 0))]),
                         ('body', 'rotation'): ease([(0, (0, 0, 0)), (.2, (4, -5, 0)), (1, (0, 0, 0))])}, False)
    m.anim('attack', .5, {('arm_r', 'rotation'): ease([(0, (6, 0, 0)), (.35, (140, 0, 0)), (.6, (40, 0, 0)), (1, (6, 0, 0))])}, False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (12, 0, -5)), (1, (0, 0, 0))])}, False)


def _creeper(m, opt):
    waddle = opt.get('waddle', 3.5)
    legs = {('leg_' + n, 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))] for n in ('rf', 'lf', 'rb', 'lb')}
    _loop(m, 'idle', 4, {**legs, ('body', 'scale'): lambda t: (1 + .012 * sin(t), 1 + .008 * cos(t), 1 + .012 * sin(t)),
                         ('body', 'rotation'): lambda t: (0, 0, .7 * sin(t)), ('root', 'position'): [(0, (0, 0, 0)), (4, (0, 0, 0))]})
    gait = {('leg_rf', 'rotation'): 0, ('leg_lb', 'rotation'): 0, ('leg_lf', 'rotation'): .5, ('leg_rb', 'rotation'): .5}
    _loop(m, 'walk', .9, {**{k: (lambda t, p=p: (40 * sin(t + p), 0, 0)) for k, p in gait.items()},
                          ('body', 'rotation'): lambda t: (2.5 * cos(2 * t), 0, waddle * sin(t)),
                          ('body', 'scale'): [(0, (1, 1, 1)), (.9, (1, 1, 1))],
                          ('root', 'position'): lambda t: (0, .7 * abs(sin(t)), 0)}, True)
    def puff(t):
        # Shiver faster as the fuse runs down.
        s = 1 + .17 * t ** 1.8 + .025 * t * math.sin(t * 60)
        return s, 1 + .09 * t ** 2 - .02 * t * math.sin(t * 60), s
    m.anim('swell', 1.5, {('body', 'scale'): puff, ('body', 'rotation'): lambda t: (0, 0, 3 * t * math.sin(t * 75)),
                          **{('leg_' + n, 'rotation'): (lambda t, k=k: (0, 0, 7 * t * k)) for n, k in (('rf', 1), ('rb', 1), ('lf', -1), ('lb', -1))}})
    m.anims['swell'].update(step=.05, loop=False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (9, 0, 5)), (1, (0, 0, 0))])}, False)


def _spider(m, opt):
    rest = {('leg_' + s + n, 'rotation'): (lambda t, k=i: (0, 1.5 * sin(t + k * .25), 1.2 * sin(t + k * .25 + .2)))
            for s in 'rl' for i, n in enumerate('1234')}
    _loop(m, 'idle', 4, {**rest, ('rear', 'rotation'): lambda t: (1.6 * sin(t), 0, 0), ('body', 'position'): lambda t: (0, .25 * sin(t), 0)})
    phase = {'1': .75, '2': .25, '3': .5, '4': 0.}
    walk = {}
    for s, k in (('r', 1), ('l', -1)):
        for n, p in phase.items():
            walk['leg_' + s + n, 'rotation'] = (lambda t, k=k, p=p + (0 if k > 0 else .5):
                                               (0, k * 21 * cos(t + p), k * 20 * max(0, sin(t + p))))
    _loop(m, 'walk', .8, {**walk, ('rear', 'rotation'): lambda t: (1.5 * cos(2 * t), 3 * sin(t), 0), ('body', 'position'): lambda t: (0, .35 * sin(2 * t), 0)}, True)
    m.anim('attack', .5, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.3, (14, 0, 0)), (.55, (-9, 0, 0)), (1, (0, 0, 0))]),
                          ('body', 'position'): ease([(0, (0, 0, 0)), (.3, (0, 1.5, 2)), (.55, (0, 0, -4)), (1, (0, 0, 0))]),
                          **{('leg_' + s + '1', 'rotation'): ease([(0, (0, 0, 0)), (.3, (0, -10 * k, 46 * k)), (.55, (0, 8 * k, -6 * k)), (1, (0, 0, 0))]) for s, k in (('r', 1), ('l', -1))}}, False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (8, 0, 6)), (1, (0, 0, 0))])}, False)
    m.anim('death', 1.0, {('root', 'rotation'): ease([(0, (0, 0, 0)), (.45, (0, 0, 180)), (1, (0, 0, 180))]),
                          ('root', 'position'): ease([(0, (0, 0, 0)), (.22, (0, 16, 0)), (.45, (0, 13, 0)), (1, (0, 13, 0))]),
                          **{('leg_' + s + n, 'rotation'): ease([(0, (0, 0, 0)), (.45, (0, 0, 0)), (.7, (0, 0, -30 * k)), (1, (0, 0, -34 * k))]) for s, k in (('r', 1), ('l', -1)) for n in '1234'}}, False)


# ================================================================ cattle
COW_FACE = """
........
........
ek....ke
........
..mmmm..
.mnmmnm.
.mmmmmm.
..mddm.."""


def cow(m, hide, muzzle, horn=None, face=COW_FACE, eye='#17141a'):
    rng = m.rng
    m.kind, m.face = 'cow', face
    m.bone('root', (0, 0, 0)); m.bone('body', (0, 12, 0), 'root'); m.bone('hi_head', (0, 20, -8), 'body')
    for n, x, z in (('rf', 4, -6), ('lf', -4, -6), ('rb', 4, 7), ('lb', -4, 7)):
        m.bone('leg_' + n, (x, 12, z), 'root')
    m.shadow = (18, 22)
    head = box(rng, hide, 8, 8, 6)
    r = muzzle.ramp
    stamp(head.front, face, dict(e=eye, k='#f4efe4', m=r[3], n=r[0], d=r[1]))
    m.cube('hi_head', (-4, 16, -14), (8, 8, 6), head, name='head')
    m.cube('body', (-6, 12, -8), (12, 10, 18), box(rng, hide, 12, 10, 18), name='torso')
    m.cube('body', (-2, 11, 4), (4, 1, 6), box(rng, muzzle, 4, 1, 6), name='udder')
    for n, x, z in (('rf', 2, -8), ('lf', -6, -8), ('rb', 2, 5), ('lb', -6, 5)):
        leg = box(rng, hide, 4, 12, 4)
        cover(rng, leg, Mat('#4b413c', 'bone'), 2, .4, 0, up=True, shadow=False)
        m.cube('leg_' + n, (x, 0, z), (4, 12, 4), leg, name='leg')
    if horn is not None:
        for x in (-5, 4):
            m.cube('hi_head', (x, 22, -12), (1, 3, 1), box(rng, horn, 1, 3, 1, edge=0), name='horn')
    return m


def _cow(m, opt):
    legs = {('leg_' + n, 'rotation'): [(0, (0, 0, 0)), (4, (0, 0, 0))] for n in ('rf', 'lf', 'rb', 'lb')}
    _loop(m, 'idle', 4, {**legs, ('body', 'rotation'): lambda t: (.5 * sin(t), 0, 0)})
    _loop(m, 'walk', 1.0, {**{('leg_' + n, 'rotation'): (lambda t, p=p: (32 * sin(t + p), 0, 0)) for n, p in (('rf', 0), ('lb', 0), ('lf', .5), ('rb', .5))},
                           ('body', 'rotation'): lambda t: (.8 * cos(2 * t), 0, 1.4 * sin(t))}, True)
    m.anim('graze', 3, {('hi_head', 'rotation'): ease([(0, (0, 0, 0)), (.2, (-48, 0, 0)), (.4, (-42, 4, 0)), (.6, (-48, -4, 0)), (.8, (-46, 0, 0)), (1, (0, 0, 0))]),
                        ('hi_head', 'position'): ease([(0, (0, 0, 0)), (.2, (0, -6, -1)), (.8, (0, -6, -1)), (1, (0, 0, 0))])}, False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, (0, 0, 0)), (.35, (-5, 0, 5)), (1, (0, 0, 0))])}, False)
