"""Four stone guardians. All four keep the bones used by the gather arrival."""
from beasts import DARK, NONE, bare, blotch
from kit import *
from poses import act, loop


def boulder(m):
    """A grumpy old mountain props itself up on one enormous fist and mutters into its beard."""
    granite = M(gradient('#454757', '#616775', '#808a92', '#a6aead', '#c9c8bb'), 'stone', 1.1)
    moss = M(gradient('#404b35', '#626e38', '#889c50', '#bac872', '#dce39a'), 'moss')
    bare(m, ('root', NONE, None), ('body', (0, 10, 0), 'root'), ('hi_head', (-2, 24, -4), 'body'), ('jaw', (-2, 23, -6), 'hi_head'),
         ('arm_r', (10, 22, 0), 'body'), ('fist_r', (14, 13, -1), 'arm_r'), ('arm_l', (-10, 19, 0), 'body'), ('fist_l', (-12, 12, 0), 'arm_l'),
         ('leg_r', (4, 9, 0), 'root'), ('leg_l', (-4, 9, 0), 'root'), kind='boulder_golem', shadow=(22, 35))

    def weathered(bone, at, size, tilt, name):
        b = blotch(m.rng, box(m.rng, granite, *size), moss, .34, 3, .44)
        block(m, bone, at, size, granite, art=b, rot=tilt, name=name)
    # Each stone balances on the narrower one below it.
    block(m, 'body', (0, 8, 1), (15, 4, 10), SLATE, rot=(0, -6, 3), name='base')
    block(m, 'body', (-1, 11.6, .5), (10, 5, 9), granite, rot=(0, 8, -7), name='fulcrum')
    block(m, 'body', (1, 15.4, 1), (17, 5, 12), SLATE, rot=(0, -9, 6), name='ledge')
    weathered('body', (.5, 19.4, 1.5), (20, 5, 13), (0, 5, 4), 'ledge')
    block(m, 'body', (2, 23.6, 4), (10, 3, 8), granite, rot=(0, -10, -5), name='ridge')
    tuft(m, 'body', (3, 26, 5), GRASS)
    block(m, 'hi_head', (-2, 21.7, -6), (12, 7, 8), SLATE, name='head')
    block(m, 'hi_head', (-2, 23.5, -9.6), (11, 4, 1.4), DARK, name='sockets')
    glow_face(m, 'hi_head', '........ee.\n.eew...ewe.\n........ee.', dict(e='#81dafe', w='#f0ffff'), (-7.5, 24, -10.3), depth=.08, size=(11, 3))
    for x, y, r in ((1.35, 26.5, 13), (-5.35, 26.8, -17)):
        block(m, 'hi_head', (x, y, -10.8), (6, 2, 3), moss, rot=(0, 0, r), name='brow')
    block(m, 'hi_head', (-2, 22.3, -11), (3, 5, 4), granite, rot=(9, 0, 0), name='nose')
    block(m, 'hi_head', (-2, 21, -9.2), (9, 2, 4), DARK, name='scowl')
    block(m, 'jaw', (-2, 19.8, -9.5), (10, 2.6, 5), granite, name='chin')
    for x, h in ((-5, 2), (-2, 4), (1, 3)):
        block(m, 'jaw', (x, 20 - h, -10.5), (2.8, h + .7, 2), LICHEN, name='beard')
    weathered('hi_head', (-2.5, 27.4, -5.5), (17, 4, 13), (0, -4, -3), 'capstone')
    block(m, 'hi_head', (-5, 31.2, -4), (8, 2, 7), SLATE, rot=(0, -15, 3), name='pebble')
    block(m, 'hi_head', (-4, 33.1, -4), (4, 2, 4), granite, rot=(0, 12, -7), name='pebble')
    tuft(m, 'hi_head', (2, 30.9, -4), GRASS)
    weathered('arm_r', (12, 18.2, .4), (10, 9, 11), (0, 0, 9), 'shoulder')
    block(m, 'arm_r', (14, 11, -.5), (7, 9, 8), SLATE, rot=(0, 0, 8), name='elbow')
    weathered('fist_r', (15, 4, -1), (11, 10, 12), (0, 4, 2), 'club')
    for x, z in ((11, -2), (15, -3), (19, -1)):
        block(m, 'fist_r', (x, .25, z), (3.8, 5, 9), SLATE, name='knuckle')
    block(m, 'fist_r', (10.4, 5, -6), (4, 5, 4), granite, rot=(0, 0, 12), name='thumb')
    block(m, 'arm_l', (-11, 16, 0), (6, 6, 7), granite, rot=(0, 0, -12), name='shoulder')
    block(m, 'arm_l', (-12, 10, 0), (4, 7, 5), SLATE, name='elbow')
    block(m, 'fist_l', (-12, 6, 0), (6, 6, 7), granite, rot=(0, -8, 0), name='fist')
    for s, k in (('r', 1), ('l', -1)):
        block(m, 'leg_' + s, (4.2 * k, 3, 1), (6, 7, 6), SLATE, name='leg')
        block(m, 'leg_' + s, (4.6 * k, 0, 0), (8, 4, 9), granite, rot=(0, -6 * k, 0), name='foot')


def _boulder(m, opt):
    grumble = lambda t: max(0, -sin(t)) * (1 - cos(8 * t))
    loop(m, 'idle', 4, {'body': lambda t: (-4 + sin(t), 0, -.6), 'hi_head': lambda t: (3 + 3 * grumble(t), 7 * sin(t), 2 * sin(t)),
                         'jaw': lambda t: -12 * grumble(t), 'arm_r': 10, 'fist_r': -6, 'arm_l': lambda t: 11 + 5 * sin(t), 'leg_r': 0, 'leg_l': 0}, step=.125)

    def trudge(name, span, stride, lean, reach):
        loop(m, name, span, {'leg_r': lambda t: stride * sin(t), 'leg_l': lambda t: -stride * sin(t),
             'root+': lambda t: (1.2 * cos(t), 1.4 * abs(sin(t)) + .52 * abs(sin(2 * t)), 0), 'body': lambda t: (-lean + 2 * sin(2 * t), -6 * sin(t), .4 * cos(t)),
             'hi_head': lambda t: (lean - 2, 5 * sin(t), -.4 * cos(t)), 'arm_r': lambda t: (lean + 6 - reach * sin(t), 0, 3),
             'fist_r': lambda t: (reach * .6 * sin(t) - 6, 0, -3), 'arm_l': lambda t: lean + 6 + stride * sin(t)}, True)
    trudge('walk', 1.2, 27, 6, 16)
    trudge('chase', .8, 39, 17, 29)
    act(m, 'attack', .75, (.15, {'body': (6, -24, 0)}), (.2, {'arm_r': (125, 0, 14), 'fist_r': 18}),
        (.3, {'body': (-18, 24, 0), 'arm_r': (64, 6, -8), 'fist_r': -4, 'hi_head': (15, -20, 0)}), (.42, {'arm_r': 52, 'body': (-14, 22, 0)}))
    act(m, 'hurt', .3, (.1, {'body': (7, -5, 3), 'hi_head': (-9, 0, 8), 'jaw': -23}))
    act(m, 'death', 1, (.15, {'body': (4, 0, 8), 'arm_r': (20, 0, 40), 'arm_l': (0, 0, -32), 'leg_r+': (0, 1.1, 0), 'leg_l+': (0, 1.1, 0)}),
        (.5, {'body+': (0, -7, 0), 'arm_r': (0, 0, 88), 'arm_r+': (0, -8, 0), 'arm_l': (0, 0, -85), 'arm_l+': (0, -5.5, 0),
              'leg_r': (0, 0, 61), 'leg_l': (0, 0, -61), 'leg_r+': (0, -.5, 0), 'leg_l+': (0, -.5, 0), 'body': (0, 8, 0), 'hi_head+': (1, 3, -5)}),
        (.75, {'hi_head+': (-3, -7, -12), 'hi_head': (0, 25, -80)}), (.84, {'hi_head+': (-4, -5, -12)}),
        (.95, {'hi_head+': (-5, -7.4, -12), 'hi_head': (0, 25, -91)}), stay=True)


def crystal(m, calcite, gem):
    """A vain duellist admires the edge of its own blade through a single cold eye."""
    core = M(gradient('#211932', '#37254d', '#543979', '#766296'), 'crystal')
    bare(m, ('root', NONE, None), ('body', (0, 15, 0), 'root'), ('hi_head', (0, 32, -1), 'body'),
         ('arm_r', (8, 25, 0), 'body'), ('arm_l', (-8, 25, 0), 'body'), ('blade_r', (10, 18, 0), 'arm_r'), ('blade_l', (-10, 18, 0), 'arm_l'),
         ('leg_r', (3, 15, 0), 'root'), ('leg_l', (-3, 15, 0), 'root'), kind='crystal_golem', shadow=(15, 37))
    block(m, 'body', (0, 14, 0), (5, 11, 5), core, rot=(0, 45, 0), name='spindle')
    block(m, 'body', (0, 17, 0), (7, 3, 6), gem, name='girdle')
    block(m, 'body', (0, 20, 0), (8, 6, 7), core, name='heart')
    for z in (-4, 4):
        block(m, 'body', (0, 21, z), (4, 4, 2), gem, rot=(0, 0, 45), name='keystone', glow=9)
    block(m, 'hi_head', (0, 28.5, -1), (7, 7, 6), gem, rot=(0, 0, 45), name='mask')
    block(m, 'hi_head', (0, 29, -3.8), (6, 6, 1), DARK, rot=(0, 0, 45), name='socket')
    glow_face(m, 'hi_head', '.p.\n.e.\npep\npwp\npep\n.e.\n.p.', dict(p='#cc67ff', e='#ffbbff', w='#ffffff'),
              (-1.5, 28.5, -4.3), level=14, depth=.08, size=(3, 7))
    for s, k in (('r', 1), ('l', -1)):
        a, b, l = 'arm_' + s, 'blade_' + s, 'leg_' + s
        block(m, 'body', (5 * k, 20, 0), (4, 10, 8), calcite, rot=(0, 0, -42 * k), name='collar')
        block(m, 'body', (3.6 * k, 13, 0), (3, 6, 5), calcite, rot=(0, 0, 24 * k), name='hip')
        block(m, 'hi_head', (3.9 * k, 31, -.6), (2, 6, 3), calcite, rot=(0, 0, -25 * k), name='temple')
        n = m.loose('shard_' + s, (12 * k, 32, 0), 'body', (0, .85, 0), beats=2, phase=-.13, channel='position')
        for y, w, h in ((29, 3, 5), (34, 2, 2), (36, 1, 1)):
            block(m, n, (12 * k, y, 0), (w, h, w), gem, rot=(0, 30, -28 * k), origin=(12 * k, 32, 0), glow=9, name='shard')
        block(m, n, (16 * k, 28, 0), (2, 4, 2), gem, rot=(0, 30, -48 * k), glow=9, name='shard')
        block(m, a, (9 * k, 17, 0), (3, 9, 3), core, rot=(0, 0, 15 * k), name='arm')
        block(m, b, (10 * k, 15, 0), (5, 5, 5), calcite, rot=(0, 0, 45), name='guard')
        for y, w, h in ((10, 4, 7), (7, 3, 3), (4, 2, 3), (2, 1, 2)):
            block(m, b, (10 * k, y, 0), (w, h, w), gem, rot=(0, 45, 0), glow=9 if w < 3 else 0, name='blade')
        block(m, b, (10 * k, 6, -2), (1, 10, 1), calcite, rot=(6, 0, 0), name='edge')
        block(m, l, (3 * k, 6, 0), (3, 9, 3), core, rot=(0, 45, 0), name='leg')
        block(m, l, (3 * k, 2, .2), (3, 7, 4), calcite, rot=(0, 35, 0), name='greave')
        block(m, l, (3 * k, 0, 0), (2, 4, 2), gem, rot=(0, 45, 0), name='point')


def _crystal(m, opt):
    admire = lambda t: max(0, sin(t)) ** 2
    loop(m, 'idle', 4, {'body+': lambda t: (0, .55 * sin(t), 0), 'body': lambda t: (0, 7 * sin(t), 0),
         'hi_head+': lambda t: (0, .55 * sin(2 * t), 0), 'hi_head': lambda t: (-14 * admire(t), -22 * sin(t), 6 * admire(t)),
         'arm_r': lambda t: (2 + 55 * admire(t), 10 * admire(t), 9), 'blade_r': lambda t: 109 * admire(t),
         'arm_l': lambda t: (2, 0, -9 - 4 * sin(t)), 'leg_r': 0, 'leg_l': 0})

    def glide(name, span, stride, tilt, spread):
        loop(m, name, span, {'leg_r': lambda t: stride * sin(t), 'leg_l': lambda t: -stride * sin(t),
             'root+': lambda t: (0, .6 + .45 * cos(2 * t), 0), 'body': lambda t: (-tilt, 5 * sin(t), 0), 'hi_head': lambda t: (tilt, -5 * sin(t), 0),
             'arm_r': lambda t: (-tilt - 7 * sin(t), 0, spread), 'arm_l': lambda t: (-tilt + 7 * sin(t), 0, -spread),
             'blade_r': -tilt, 'blade_l': -tilt}, True)
    glide('walk', 1, 23, 1, 10)
    glide('chase', .6, 38, 12, 30)
    act(m, 'attack', .5, (.1, {'body': (0, -28, 0), 'arm_l': (-22, 0, -36)}), (.15, {'arm_r': (85, -44, 0), 'blade_r': 45}),
        (.2, {'body': (-10, 28, 0), 'body+': (0, 0, -4), 'arm_r': (100, 0, 0), 'blade_r': 0, 'hi_head': (10, -28, 0)}),
        (.28, {'arm_r': (100, 10, 0), 'body': (-10, 28, 0)}))
    act(m, 'hurt', .3, (.1, {'body': (0, -18, 0), 'hi_head+': (0, 2, 1), 'shard_r+': (3, 2, 0), 'shard_l+': (-3, 2, 0)}))
    # The two sides split away first. The eye hangs for one last beat.
    split = {}
    for s, k in (('r', 1), ('l', -1)):
        split.update({'arm_' + s: (0, 0, 90 * k), 'arm_' + s + '+': (-2 * k, -7, 0), 'blade_' + s: (0, 0, -18 * k),
                      'shard_' + s + '+': (2 * k, -12, 6), 'shard_' + s: (0, 0, -57 * k), 'leg_' + s: (0, 0, 68 * k)})
    act(m, 'death', 1, (.2, {'body+': (0, 2, 0), 'hi_head+': (0, 1, 0), 'arm_r': (0, 0, 42), 'arm_l': (0, 0, -42)}),
        (.55, {**split, 'body+': (0, -12.5, 0), 'hi_head+': (0, 8, -5)}),
        (.85, {'hi_head+': (0, -14.5, -10), 'hi_head': (90, 0, 0)}), stay=True)


def magma(m, soot):
    """A furious glutton walks on stumps, gulps air through its belly and belches live coals."""
    heat = M(gradient('#8b1f1d', '#de3912', '#ff711b', '#ffb626', '#ffef87'), 'flame')
    slag = M(gradient('#221723', '#3f2531', '#633334', '#98412a', '#c64a21'), 'rough')
    bare(m, ('root', NONE, None), ('body', (0, 6, 0), 'root'), ('hi_head', (0, 18, -8), 'body'), ('jaw', (0, 10, -6), 'body'),
         ('arm_r', (12, 18, 0), 'body'), ('arm_l', (-12, 18, 0), 'body'), ('fist_r', (15, 12, 0), 'arm_r'), ('fist_l', (-15, 12, 0), 'arm_l'),
         ('leg_r', (5, 6, 0), 'root'), ('leg_l', (-5, 6, 0), 'root'), ('sparks', (0, 13, -7), 'body'), ('pool', (0, 9, 0), 'body'), kind='magma_golem', shadow=(25, 29))
    block(m, 'body', (0, 5, 0), (19, 5, 14), slag, name='hearth')
    block(m, 'body', (0, 8, 0), (24, 11, 17), soot, name='kiln')
    block(m, 'body', (0, 18, 1), (19, 5, 14), BASALT, name='crown')
    block(m, 'body', (0, 7, -8.6), (18, 10, 3), DARK, name='maw')
    block(m, 'body', (0, 8, -9.7), (15, 8, 1), heat, glow=15, name='fire')
    block(m, 'jaw', (0, 5.7, -9.4), (18.6, 3, 5), slag, name='jaw')
    for x in range(-6, 7, 4):
        block(m, 'jaw', (x, 8.4, -10.7), (2, 3 if abs(x) > 2 else 2, 2), BASALT, name='tooth')
    for x in (-6.75, -4, 0, 4, 6.75):
        h = 4 if abs(x) > 6 else 3
        block(m, 'body', (x, 15.8 - h, -10.6), (2, h, 2), BASALT, name='tooth')
    # The eyes turn in the front of the furnace. The whole mouth stays on the belly.
    block(m, 'hi_head', (0, 15, -8), (16, 6, 6), soot, name='head')
    glow_face(m, 'hi_head', 'rr............rr\nryyyr......ryyyr\n.rwwwy....ywwwr.\n...ryy....yyr...',
              dict(r='#ff5016', y='#ffcf28', w='#ffffcd'), (-8, 15.5, -11), depth=.08, level=15, size=(16, 4))
    for s, k, h in (('r', 1, 8), ('l', -1, 5)):
        a, f, l = 'arm_' + s, 'fist_' + s, 'leg_' + s
        block(m, 'hi_head', (4.85 * k, 19, -9), (9, 3, 6), BASALT, rot=(0, 0, 17 * k), name='scowl')
        block(m, 'body', (5 * k, 20, 4), (6, h, 6), soot, name='chimney')
        block(m, 'body', (5 * k, 19 + h, 4), (7, 2, 7), slag, name='rim')
        block(m, 'body', (5 * k, 20.3 + h, 4), (5, 1, 5), heat, name='vent', glow=15)
        block(m, a, (13 * k, 12, .3), (7, 8, 8), slag, rot=(0, 0, k * 22), name='shoulder')
        block(m, a, (15 * k, 10, 0), (6, 5, 6), heat, glow=15, name='lava')
        block(m, f, (15 * k, 5, -.5), (9, 8, 10), soot, name='crust')
        block(m, f, (15 * k, 4, -1), (8, 3, 8), slag, name='fist')
        for dx, dz, drop in ((-2, -4.7, 3), (1, -3, 1), (3.2, 1, 2)):
            block(m, f, ((15 + dx) * k, 4.8 - drop, dz), (2, drop + 2, 2), heat, glow=15, name='drip')
        block(m, l, (5 * k, 2, .5), (6, 5, 7), slag, name='stump')
        block(m, l, (5.5 * k, 0, -.5), (9, 3, 10), soot, name='foot')
    # Molten core spreads out from inside the kiln as its crust sinks.
    for x, y, z, w, d in ((0, 8.55, 0, 13, 7), (-1, 8.2, -.5, 10, 10), (1.2, 8.4, -.8, 6, 12), (6, 8.1, 2, 3, 4)):
        pool = block(m, 'pool', (x, y, z), (w, 2, d), heat, glow=15, name='lava')
        pool.box.top[:] = heat.but(kind='rough', contrast=1.4).paint(m.rng, d, w, True)
    for x, y, z in ((-3, 13, -7), (0, 15.2, -6), (2, 12, -7.7), (4, 14, -6)):
        block(m, 'sparks', (x, y, z), (1, 1, 1), heat, rot=(0, 0, x * 10), glow=15, name='coal')


def _magma(m, opt):
    belch = lambda t: max(0, cos(t - .66) * 4 - 3)
    sparks = ease([(0, NONE), (.6, NONE), (.65, (0, 2, -10)), (.75, (0, 14, -17)), (.8, NONE), (1, NONE)])
    fade = ease([(0, (1, 1, 1)), (.7, (1.5, 1, 1)), (.75, (.02, .02, .02)), (.8, (.02, .02, .02)), (.85, (1, 1, 1)), (1, (1, 1, 1))])
    loop(m, 'idle', 4, {'body': lambda t: 3 * sin(t) + 10 * belch(t), 'body*': lambda t: (1 + .04 * sin(t), 1 - .03 * sin(t), 1 + .06 * sin(t)),
         'jaw': lambda t: -4 + 4 * cos(3 * t) - 24 * belch(t), 'hi_head': lambda t: (4 * belch(t), 5 * sin(t), 0),
         'sparks+': sparks, 'sparks*': fade,
         'leg_r': 0, 'leg_l': 0, 'arm_r': lambda t: (6, 0, 6 + 12 * belch(t)), 'arm_l': lambda t: (6, 0, -6 - 12 * belch(t))}, step=.1)

    def waddle(name, span, stride, rock, gape):
        loop(m, name, span, {'leg_r': lambda t: stride * sin(t), 'leg_l': lambda t: -stride * sin(t),
             'root+': lambda t: (-1.6 * cos(t), 2 * abs(sin(t)) + .66 * abs(sin(2 * t)), 0), 'body': lambda t: (-gape / 3, 8 * sin(t), rock * cos(t)),
             'hi_head': lambda t: (gape / 3, -6 * sin(t), -rock * .5 * cos(t)), 'jaw': lambda t: -gape * (.65 + .35 * cos(2 * t)),
             'arm_r': lambda t: (12 - stride * sin(t), 0, 12), 'arm_l': lambda t: (12 + stride * sin(t), 0, -12),
             'fist_r': lambda t: 8 * cos(t), 'fist_l': lambda t: -8 * cos(t)}, True, step=.05)
    waddle('walk', .8, 31, 6, 9)
    waddle('chase', .5, 44, 6, 30)
    act(m, 'attack', .6, (.12, {'body': 12, 'jaw': -34, 'arm_r': (25, 0, 34), 'arm_l': (25, 0, -34)}),
        (.25, {'body': -9, 'body+': (0, 0, -5), 'jaw': 5, 'arm_r': (76, 28, 0), 'arm_l': (76, -28, 0)}), (.35, {'jaw': 3, 'body+': (0, 0, -4)}))
    act(m, 'hurt', .3, (.1, {'body*': (1.08, .8, 1.06), 'jaw': -26, 'arm_r': (4, 0, 24), 'arm_l': (4, 0, -24)}))
    act(m, 'death', 1, (.2, {'root*': (.92, 1.08, .92), 'jaw': -34}),
        (.55, {'pool+': (0, -5.8, 0), 'pool*': (2.2, 1, 2), 'root*': (1.14, .42, 1.2), 'arm_r': (0, 0, 36), 'arm_l': (0, 0, -36), 'hi_head+': (0, -6, 3)}),
        (.95, {'pool+': (0, 5, 0), 'pool*': (3.5, 6, 2.6), 'root*': (1, .08, 1.12), 'body+': (0, -3, 0), 'jaw': 0}), stay=True)


def cave(m, shale):
    """A shy blind guardian listens from inside its shell, ready to pull its face behind its digging hands."""
    flint = M(gradient('#333441', '#51505d', '#696878', '#928b91', '#b9ada3'), 'strata')
    cap = M(gradient('#533136', '#8d4335', '#bd693d', '#e3a758', '#ffe9a9'), 'smooth', 1.3)
    light = M(gradient('#d67d24', '#ffb931', '#ffdf77', '#fff4ad'), 'bone')
    bare(m, ('root', NONE, None), ('body', (0, 7, 3), 'root'), ('hi_head', (0, 10, -8), 'body'),
         ('arm_r', (9, 14, -3), 'body'), ('arm_l', (-9, 14, -3), 'body'), ('palm_r', (13, 7, -6), 'arm_r'), ('palm_l', (-13, 7, -6), 'arm_l'),
         ('leg_r', (5, 7, 7), 'root'), ('leg_l', (-5, 7, 7), 'root'), ('caps', (0, 18, 0), 'body'), kind='cave_golem', shadow=(22, 26))
    block(m, 'body', (0, 4, 1), (16, 9.8, 19), shale, name='den')
    # Overlapping bands form a vault above the face, all the way down to the hind feet.
    for z, y, w, tilt in ((-6, 13, 17, -19), (-1, 15, 19, 0), (4, 13, 18, 18), (9, 9, 15, 36)):
        block(m, 'body', (0, y, z), (w, 5, 6), flint, rot=(tilt, 0, 0), name='vault')
    block(m, 'hi_head', (0, 7, -9), (9, 7, 7), flint, name='head')
    snout = block(m, 'hi_head', (0, 6.5, -12.6), (7, 5, 4), shale, name='snout')
    stamp(snout.box.front, '..hhh..\n.hsssh.\n.sk.ks.\n..sss..', dict(h=flint.ramp[3], s=flint.ramp[1], k='#100f1b'))
    for s, k in (('r', 1), ('l', -1)):
        a, p, l = 'arm_' + s, 'palm_' + s, 'leg_' + s
        ear = block(m, 'hi_head', (5 * k, 9, -11), (3, 6, 3), OLDBONE, rot=(0, -24 * k, -27 * k), name='ear')
        stamp(ear.box.front, '.h.\n.d.\n.d.\n.d.\n.s.', dict(h='#f6e4b6', d='#37272b', s='#75534a'))
        block(m, a, (11 * k, 7, -3), (7, 10, 8), flint, rot=(0, 0, 27 * k), name='shoulder')
        block(m, a, (13 * k, 5, -5), (5, 6, 6), shale, rot=(26, 0, 0), name='elbow')
        block(m, p, (13 * k, 2, -8), (8, 6, 8), flint, rot=(14, 0, 0), name='palm')
        for dx, length in ((-2.6, 7), (0, 9), (2.6, 6)):
            block(m, p, ((13 + dx) * k, 1.1, -10 - length / 2), (2, 2, length), OLDBONE, rot=(-12, 0, -4 * k), name='claw')
        block(m, l, (6 * k, 2, 7.25), (5.6, 7, 7), shale, name='haunch')
        block(m, l, (6.5 * k, 0, 7), (7, 3, 8), flint, name='foot')
    for x, y, z, w, h in ((-4, 19, 0, 8, 4), (2, 18, 3, 5, 2), (-7.7, 15, 5, 5, 2)):
        block(m, 'caps', (x, y - 1, z), (2, h + 1, 2), MUSHSTEM, name='stalk')
        block(m, 'caps', (x, y + h - .5, z), (w, 1, w), light, glow=14, name='gills')
        brim = block(m, 'caps', (x, y + h + .5, z), (w + 1, 2, w + 1), cap, name='cap')
        brim.box.side[0, 1::3, :3] = cap.ramp[-1]
        spots = block(m, 'caps', (x, y + h + 2.5, z), (w - 2, 1, w - 2), cap, name='cap')
        stamp(spots.box.top, '.h...h\n...h..\nh...h.', dict(h=cap.ramp[-1]))


def _cave(m, opt):
    tuck = lambda t: max(0, min(1, -1.8 * sin(t)))
    loop(m, 'idle', 4, {'body+': lambda t: (0, -1.9 * tuck(t), 0), 'body': lambda t: (-5 * tuck(t), 0, 0),
         'hi_head': lambda t: (-18 * tuck(t), 17 * sin(2 * t), 20 * sin(t)), 'hi_head+': lambda t: (0, 0, 6 * tuck(t)),
         'arm_r': lambda t: (48 * tuck(t), 24 * tuck(t), -30 * tuck(t)), 'arm_l': lambda t: (48 * tuck(t), -24 * tuck(t), 30 * tuck(t)),
         'palm_r': lambda t: -35 * tuck(t), 'palm_l': lambda t: -35 * tuck(t), 'leg_r': 0, 'leg_l': 0})

    def crawl(name, span, stride, stretch):
        pose = {'body': lambda t: (-stretch, -7 * sin(t), 0), 'hi_head': lambda t: (stretch, 8 * sin(t), 12 * cos(t)),
                'root+': lambda t: (.8 * cos(t), 1.2 * abs(sin(t)) + .45 * abs(sin(2 * t)), 0)}
        for s, k in (('r', 1), ('l', -1)):
            pose['leg_' + s] = lambda t, k=k: k * stride * 1.3 * sin(t)
            pose['arm_' + s] = lambda t, k=k: stretch - k * stride * sin(t)
            pose['arm_' + s + '+'] = lambda t, k=k: (0, .12 * stretch + 2 * max(0, -k * cos(t)), 0)
            pose['palm_' + s] = lambda t, k=k: k * stride * sin(t) + 9 * max(0, -k * cos(t))
        loop(m, name, span, pose, True)
    crawl('walk', .9, 18, 1)
    crawl('chase', .6, 31, 6)
    act(m, 'attack', .6, (.15, {'body': (4, 21, 0), 'hi_head': (4, -16, 16), 'arm_l': (46, 15, -7), 'palm_l': -35}),
        (.25, {'body': (-6, -19, 0), 'arm_l': (51, -16, -10), 'palm_l': -50, 'body+': (0, 1.5, -3), 'arm_r': 6}), (.35, {'arm_l': 26, 'palm_l': -23}))
    act(m, 'hurt', .3, (.1, {'hi_head+': (0, 0, 6), 'body': -4, 'arm_r': (30, 10, -10), 'arm_l': (30, -10, 10)}))
    act(m, 'death', 1, (.2, {'hi_head+': (0, 0, 7), 'body': 12, 'arm_r': (46, 0, -14), 'arm_l': (46, 0, 14)}),
        (.6, {'caps+': (1, -9, 0), 'body+': (0, -4, 0), 'body': 0, 'leg_r+': (0, -4, 0), 'leg_l+': (0, -4, 0), 'leg_r*': (1, .43, 1), 'leg_l*': (1, .43, 1),
              'arm_r': (68, 20, -30), 'arm_l': (68, -20, 30), 'palm_r': -62, 'palm_l': -62}), stay=True)


EXTRA.update(boulder_golem=_boulder, crystal_golem=_crystal, magma_golem=_magma, cave_golem=_cave)
