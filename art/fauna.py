"""Short strides for small feet. The skull can grow independently of the neck on a baby."""
from kit import *

DARK = M('#433337', 'bone')
CREAM = M('#ffebbe', 'fur')
PINK = M('#db8980')
WHITE = M('#f4f2eb', 'fur')
EYE = dict(w='#fff7dd', k='#181320', n='#653b40', p='#e49081', b='#402935')
REST = (0, 0, 0)


def animal(name, species):
    return mob(name, spawn=None, animal=species)


def frame(m, hip, neck, width, height):
    m.kind = 'fauna'
    m.shadow = (width, height)
    m.bone('root', REST)
    m.bone('body', (0, hip, 0), 'root')
    m.bone('hi_head', neck, 'body')
    m.bone('skull', neck, 'hi_head')
    m.head = 'skull'


def legs(m, hide, x, front, back, length, thick, hoof=DARK):
    for s, side in ((1, 'r'), (-1, 'l')):
        for end, z in (('f', front), ('b', back)):
            part = m.bone('leg_' + side + end, (s*x, length, z), 'root')
            skin = box(m.rng, hide, thick, length+1, thick)
            cover(m.rng, skin, hoof, 2, .2, 0, up=True)
            block(m, part, (s*x, 0, z), (thick, length+1, thick), hide, art=skin, name='leg')


def face(m, at, size, hide, row, eyes='wk....kw'):
    skin = box(m.rng, hide, *size)
    stamp(skin.front, eyes, EYE, y=row)
    block(m, m.head, at, size, hide, art=skin, name='head')
    return skin


def muzzle(m, y, z, mat, w=5, depth=3):
    b = box(m.rng, mat, w, 3, depth)
    stamp(b.front, '.n' + '.'*(w-4) + 'n.', EYE, y=1)
    b.front[-1, :, :3] = mat.ramp[1]
    block(m, m.head, (0, y, z), (w, 3, depth), mat, art=b, name='nose')


def ears(m, mat, x, y, z, tilt=22.5, w=3, h=2):
    for s in (-1, 1):
        b = box(m.rng, mat, w, h, 1)
        b.front[1:, 1:-1, :3] = PINK.ramp[2]
        block(m, m.head, (s*x, y, z), (w, h, 1), mat, art=b, rot=(0, 0, s*tilt), name='ear')


def quad(m, hide, size, length, x, front, back, neck, thick=4, hoof=DARK):
    w, h, d = size
    frame(m, length, (0, *neck), w+2, length+h)
    legs(m, hide, x, front, back, length, thick, hoof)
    return block(m, 'body', (0, length-1, 0), size, hide, name='barrel').box


def bird(m, breast, feathers, head, bill, feet, length=4, train=5, slope=-45, beak=2):
    frame(m, length, (0, length+4, -3), 7, length+7)
    block(m, 'body', (0, length, 0), (6, 6, 8), breast, name='crop')
    face(m, (0, length+3, -4), (5, 5, 4), head, 2, 'wk.kw')
    block(m, m.head, (0, length+3.6, -6-beak/2+.2), (3, 1.5, beak), bill, name='bill')
    for s, side in ((1, 'r'), (-1, 'l')):
        knee = m.bone('leg_' + side, (s*1.5, length, 0), 'root')
        block(m, knee, (s*1.5, .5, 0), (1, length, 1), feet, name='shin')
        block(m, knee, (s*1.5, 0, -.7), (2, 1, 3), feet, name='toes')
        wing = m.loose('wing_' + side, (3*s, length+5, -2), 'body', (3, 0, s*3), phase=.1, walk=2)
        b = block(m, wing, (3.4*s, length+1, .7), (2, 4, 7), feathers, name='wing').box
        cover(m.rng, b, breast, 1, 1, 0, up=True)
    m.loose('tail', (0, length+4, 3), 'body', (4, 4, 0), phase=.22, rot=(slope, 0, 0))
    block(m, 'tail', (0, length+3, 3+train/2), (4, 2, train), feathers, name='fan')


def motion(m, opt):
    kind = opt['animal']
    hen, hop = kind == 'chicken', kind == 'rabbit'
    hip = m.bones['body']['pivot'][1]
    def loop(name, length, tracks, moving=False):
        m.anim(name, length, m.add_sways(tracks, length, moving))

    idle = {('body', 'rotation'): X(lambda t: .85*sin(2*t)),
            ('body', 'position'): Y(lambda t: .16*sin(2*t)),
            ('hi_head', 'rotation'): lambda t: (2*sin(t), 5*sin(t), 2*sin(2*t))}
    for layer in ('saddle', 'armour', 'collar'):
        if layer in m.bones:
            idle[layer, 'scale'] = [(0, (.01,)*3)]
            m.anim(layer, 1, {(layer, 'scale'): [(0, (1,)*3)]})
    loop('idle', 4, idle)
    # The held skull clip leaves look tracking and the animal's gait alone.
    m.anim('baby', 1, {('skull', 'scale'): [(0, (1.23,)*3)]})
    for running in (False, True):
        swing = 48 if running else 31
        stride = .5 if hop else max(.4, round(hip*.075, 1))
        pitch = (6 if running else 3) if hen else 2
        tracks = {('body', 'rotation'): lambda t, p=pitch: (p*sin(2*t)-p, 0, 2*sin(t)),
                  ('hi_head', 'rotation'): X(lambda t, p=pitch: p*cos(2*t)),
                  ('root', 'position'): Y(lambda t, a=hip*(.22 if running else .1): -a*sin(t)**2)}
        for leg in (b for b in m.bones if b.startswith('leg_')):
            phase = (.5 if leg[4] == 'l' else 0) + (.42 if leg.endswith('b') else 0)
            if running and not hen:
                phase = (.12 if leg[4] == 'l' else 0) + (.46 if leg.endswith('b') else 0)
            if hop:
                phase = .48 if leg.endswith('b') else 0
                tracks['root', 'position'] = Y(lambda t, a=1.5 if running else .7: a*max(0, sin(t)))
                tracks['body', 'rotation'] = X(lambda t: 7*sin(t+.25))
            tracks[leg, 'rotation'] = X(lambda t, p=phase, a=swing: a*sin(t+p))
            tracks[leg, 'position'] = Y(lambda t, p=phase, a=hip*.14: a*max(0, cos(t+p)))
        if hen:
            tracks['hi_head', 'position'] = Z(lambda t: .55*sin(2*t))
        loop('run' if running else 'walk', round(stride*.8, 1) if running else stride, tracks, True)

    m.anim('look', 2, {('hi_head', 'rotation'): ease([(0, REST), (.25, (9, 29, 6)), (.55, (6, 30, 0)), (.8, (4, -11, -4)), (1, REST)])}, False)
    drop, angle = dict(cow=(5.6, 53), sheep=(4, 47), goat=(4, 46), rabbit=(1, 42),
                       chicken=(2, 61), pig=(.6, 29), wolf=(2, 40))[kind]
    feed = 'peck' if hen else 'root' if kind == 'pig' else 'graze'
    m.anim(feed, 2, {
        ('body', 'rotation'): X(lambda t: -9*min(1, 5*t, 5*(1-t))),
        ('hi_head', 'position'): ease([(0, REST), (.23, (0, -drop, -1)), (.77, (0, -drop, -1)), (1, REST)]),
        ('hi_head', 'rotation'): ease([(0, REST), (.25, (-angle, 0, 0)), (.38, (-angle+19, -6, 0)),
                                       (.5, (-angle, -6, 0)), (.63, (-angle+17, 7, 0)), (.75, (-angle, 7, 0)), (1, REST)])}, False)
    m.anims[feed]['step'] = .1
    if hop or hen or kind == 'wolf':
        sleep = {('body', 'position'): Y(lambda t: -hip*.65+.12*sin(t)),
                 ('hi_head', 'rotation'): lambda t: (-12, 60, -10+2*sin(t))}
        for leg in (b for b in m.bones if b.startswith('leg_')):
            sleep[leg, 'rotation'] = X(lambda t: 78)
            sleep[leg, 'position'] = Y(lambda t: -hip*.6)
        loop('sleep', 3, sleep)
    if kind == 'wolf':
        loop('sit', 3, {('body', 'rotation'): X(lambda t: 24+sin(t)), ('body', 'position'): Y(lambda t: -1.8),
                        ('hi_head', 'rotation'): X(lambda t: -20), **{('leg_'+s+'b', 'rotation'): X(lambda t: 52) for s in 'rl'},
                        **{('leg_'+s+'b', 'position'): Y(lambda t: -2.5) for s in 'rl'}})
    if m.name in ('sea_bristle_boar', 'sea_crag_ram'):
        m.anim('paw', .8, {('body', 'rotation'): X(lambda t: -7*t),
                            ('hi_head', 'rotation'): X(lambda t: -16*t),
                            ('leg_rf', 'rotation'): X(lambda t: 36*sin(2*t)),
                            ('leg_rf', 'position'): Y(lambda t: 2*max(0, cos(2*t)))}, False)
    if kind == 'wolf' or 'paw' in m.anims:
        m.anim('attack', .5, {('hi_head', 'rotation'): ease([(0, (-18, 0, 0)), (.4, (16, 0, 0)), (1, REST)])}, False)
    m.anim('spawn', .6, {('hi_head', 'rotation'): ease([(0, (-13, -8, 0)), (.45, (7, 6, 3)), (1, REST)])}, False)
    m.anim('hurt', .3, {('body', 'rotation'): ease([(0, REST), (.33, (6, 0, -7)), (1, REST)])}, False)
    w = m.shadow[0]/2
    m.anim('death', .8, {('root', 'rotation'): ease([(0, REST), (.24, (4, 0, 17)), (.67, (0, 0, 94)), (1, (0, 0, 90))]),
                         ('root', 'position'): ease([(0, REST), (.67, (w, w-.8, 0)), (1, (w, w-1, 0))])}, False)


EXTRA['fauna'] = motion
