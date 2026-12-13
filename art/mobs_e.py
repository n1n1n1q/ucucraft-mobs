"""New arrivals: elementals for wind, sand, fire and ice, and the creatures met from a ship's deck."""
from creatures import *
from mobs_a import AMBER, LILY, STORM, lily, rose
from mobs_b import DEEPICE, DUNE, GOLD_HEX, JUNGLE, KELP, SANDSTONE, TURQ, crab, frond, lava_cracks, snowcap
from mobs_c import AMBERGLASS, DRIFT, HULL, STORMSAND, TAR, net
from mobs_d import AUR, BASALT, CORONA, CRIMSON, CRUST, FOAM, LAVA, SUNGOLD, VOID, WAVE, starry

# ------------------------------------------------------------ Elementals
SANDWIND = M(gradient('#b07a35', '#cf9b4c', '#e8bf70', '#f7dc9f', '#fff2cc'), 'sand', 1.3)


@mob('Simoom')
def _(m):
    elemental(m, SANDSTONE, SANDWIND, '#76ffe7', SANDSTONE, rings=((0, 6, 4, 2), (4, 11, 4, -1), (8, 16, 5, 1), (13, 20, 4, -1)), holes=.46)
    nemes = M(gradient('#8a5a24', '#b9832f', '#e0ab45', '#f6d27c'), 'strata', 1.5); shell(m, 'hi_head', (-4, 22, -4), (8, 8, 8), nemes, 8, 0, .55, 0, cut=lambda b: b.front.__setitem__((slice(2, 8), slice(0, 8)), 0), name='cowl')
    crown(m, GOLD, TURQ, 4, 7.2, 3, .7, at=(0, 22, 0)); block(m, 'body', (0, 18, -3), (3, 3, 1), M([TURQ, '#d4fff6'], 'smooth'), glow=13, name='heart', edge=0)
    for s, k in (('r', 1), ('l', -1)):
        block(m, 'arm_' + s, (7.4 * k, 20.8, 0), (6, 2, 6), GOLD, name='pauldron')


@mob('Dune Zephyr')
def _(m):
    elemental(m, DUNE, SANDWIND, '#3a2a1c', M('#c89a5a', 'stone'), rings=((2, 5, 4, 2), (6, 9, 4, -1), (10, 13, 3, 2)), hands=False, face="........\n........\n.ee..ee.\n.ew..we.\n........\n...ee...\n...ee...\n........")
    for x, z, a in ((-2, 0, 10), (2, 1, 60)): tuft(m, 'hi_head', (x, 30, z), M('#b9954c', 'fur'), 6, 4, a)
    shell(m, 'hi_head', (-4, 22, -4), (8, 8, 8), SANDWIND, 2.4, 1.6, .4, .4, name='sand')


@mob('Gale Sprite')
def _(m):
    cloud = M(gradient('#6b8096', '#8fa5b8', '#b5c7d4', '#dae6ec', '#f8fcfd'), 'snow', 1.2); elemental(m, STORM, cloud, '#b4faff', STONE, rings=((1, 6, 4, 2), (5, 10, 4, -1), (9, 15, 4, 1)))
    for at, s in (((0, 29.4, 0), (11, 3, 10)), ((2, 32, 1), (7, 3, 7)), ((-3, 31.8, -1), (5, 2, 5))): block(m, 'hi_head', at, s, cloud, name='cloud')
    bolt = sprite("..yy\n.yy.\nyyyy\n.yy.\nyy..\ny...", dict(y='#eaffff')); card(m, 'arm_r', (8, 4, -1), bolt, 0, glow=15, name='bolt'); card(m, 'arm_l', (-8, 4, -1), bolt, 0, glow=15, name='bolt')


@mob('Petal Zephyr')
def _(m):
    petal = M(gradient('#c9568f', '#e67fb0', '#f7abcb', '#ffd3e4', '#fff0f6'), 'leaf', 1.1); elemental(m, M('#7a5a3c', 'bark'), petal, '#ffea6f', M('#f7abcb', 'smooth'), rings=((2, 6, 4, 2), (6, 11, 4, -1), (10, 15, 3, 1)), holes=.55, hands=False)
    shell(m, 'hi_head', (-4, 22, -4), (8, 8, 8), JUNGLE, 2, 1.6, .4, .4, name='leaf')
    for yaw in range(0, 360, 45): frond(m, 'hi_head', (0, 30, 0), 9, 5, yaw, -118 if yaw % 90 else -134, petal if yaw % 90 else JUNGLE, True)
    for x, z in ((-2, 1), (2, -1)): flower(m, 'hi_head', (x, 30, z), 'orchid', '#f7abcb', h=5)


@mob('Rime Sprite')
def _(m):
    snow = M(gradient('#8fb4d6', '#b5d3ea', '#d9ebf6', '#f4fbff'), 'snow', 1.2); elemental(m, DEEPICE, snow, '#f6fbff', ICE, rings=((2, 6, 4, 2), (6, 10, 4, -1), (10, 14, 4, 1)), holes=.5); crystals(m, 'hi_head', (0, 29.5, 0), DEEPICE, 6, 7, 3, glow=6); shell(m, 'hi_head', (-4, 22, -4), (8, 8, 8), SNOW, 2, 1.5, .4, .4, name='snow')
    for s, k in (('r', 1), ('l', -1)): spikes(m, 'arm_' + s, ICE, [(8 * k, 21.4, 0, 0, -22.5 * k), (6 * k, 21.4, 1, 0, 0)], (1, 4, 1), glow=4)


@mob('Cinder Wraith')
def _(m):
    fire = M(gradient('#c9401a', '#f0701f', '#ffa53a', '#ffd870', '#fff6cf'), 'flame', 1.1); elemental(m, CRUST, fire, '#ffe250', BASALT, rings=((1, 5, 5, 2), (5, 9, 5, -1), (10, 13, 4, 1)), glow_wind=14, holes=.52); lava_cracks(m, ['chest', 'hand', 'shoulder'], count=2, length=6)
    for i, (x, z, a, h) in enumerate(((-2, 0, 15, 9), (2, 1, 60, 11), (0, -1, 95, 8))): n = m.loose(f'flame{i}', (x, 30, z), 'hi_head', (8, 0, 8), beats=3, phase=i * .3); card(m, n, (x, 29.6, z), rising(m.rng, fire, 6, h, 2.2), a, cross=True, glow=15, name='flame')


@mob('Mirage Flame')
def _(m):
    heat = M(gradient('#e08a3a', '#f5b45a', '#ffd98f', '#fff3cf', '#ffffff'), 'flame', .9); elemental(m, M(gradient('#b0583a', '#d07f52', '#e8aa78', '#f7d2a6'), 'smooth'), heat, '#ffffff', None, rings=((2, 5, 5, 2), (6, 9, 5, -1), (11, 12, 3, 2)), glow_wind=12, holes=.56, hands=False); halo(m, CORONA, (0, 26, 5), 6, 1, True, 14, 8, spin=1, rays=2); n = m.loose('flame', (0, 30, 0), 'hi_head', (6, 0, 6), beats=3); card(m, n, (0, 29.6, 0), rising(m.rng, heat, 7, 9, 2.2), 30, cross=True, glow=15, name='flame')


@mob('Spindrift')
def _(m):
    elemental(m, WAVE, M(gradient('#2c85a8', '#4fb0c2', '#8adbd8', '#d2f5ee', '#ffffff'), 'smooth', 1.3), '#f7ffd6', FOAM, rings=((0, 7, 4, 2), (4, 12, 4, -1), (8, 17, 5, 1)), holes=.4); shell(m, 'hi_head', (-4, 22, -4), (8, 8, 8), FOAM, 2, 1.8, .4, .6, name='foam'); block(m, 'hi_head', (0, 29.6, 1), (8, 4, 5), WAVE, name='crest'); block(m, 'hi_head', (0, 33, -1.4), (8, 2, 6), FOAM, name='crest')
    for s, k in (('r', 1), ('l', -1)): fin(m, 'arm_' + s, (9 * k, 10, -2), WAVE, 6, 8, sweep=.7, axis='x', rot=(0, 30 * k, 0), ray='#c0f5e6')
    coral(m, 'hi_head', (3, 34, 2), 'fan', '#f0705a', 30)


@mob('Aurora Veil')
def _(m):
    elemental(m, M(gradient('#1b3450', '#275478', '#3a7d9c', '#72b8c4'), 'smooth', 1.2), AUR, '#e0fff2', M(['#37e0a5', '#ffaafa'], 'smooth'), rings=((0, 6, 5, 1), (5, 11, 5, -1), (10, 16, 5, 1)), glow_wind=12, holes=.5); halo(m, AUR, (0, 33, 0), 6, 1, False, 14, 8, spin=1)
    for i, (x, yaw) in enumerate(((5, 80), (-5, 100), (2, 10), (-2, -10))): n = m.loose(f'ribbon{i}', (x, 21, 2.6), 'body', (12, 6, 12), phase=i * .25); card(m, n, (x, 21, 2.6), AUR.paint(m.rng, 18, 3), yaw, hang=True, glow=11, name='ribbon')


# ------------------------------------------------------------ Life of the open sea
@mob('Moon Jelly')
def _(m):
    jelly(m, M(gradient('#7a8fd0', '#9db4e6', '#c4d6f7', '#e9f2ff'), 'smooth', 1.2), M(['#b5a5ff', '#e6d8ff', '#ffffff'], 'smooth', 1.3), M(gradient('#8a9fe0', '#b9cdf5', '#eaf3ff'), 'cloth'), M(gradient('#8f8ae0', '#c0b5f5', '#efe4ff'), 'strata'), spots='#ffffff', glow=9)
    for x in (-1.4, 1.4):
        for z in (-1.4, 1.4): m.plane('body', (x - 1, 20.06, z - 1), (2, 2), M(['#d8c8ff', '#ffffff'], 'smooth').paint(m.rng, 2, 2), axis='y', glow=12, name='moon')


@mob('Stormcap Jelly')
def _(m):
    jelly(m, M(gradient('#3a1f4a', '#5c2f6b', '#84428c', '#b065ad', '#dc97cf'), 'shell', 1.2), M(['#ff8a5c', '#ffd08a', '#fff4cf'], 'smooth', 1.3), M(gradient('#a33a5c', '#d9606f', '#ff9a86'), 'cloth'), M(gradient('#7a2f5c', '#b5486f', '#f08a86', '#ffd0a8'), 'strata', 1.3), spots='#ffd08a', glow=12, long=22, size=14)
    for a in range(0, 360, 90): m.plane('body', (-2, 11.5, -7.08), (4, 2), M(['#ff8a5c', '#ffd08a'], 'smooth').paint(m.rng, 2, 4), rot=(0, a, 0), origin=(0, 12, 0), glow=13, name='flash')


@mob('Sailwing Manta')
def _(m):
    manta(m, M(gradient('#123045', '#1b4a66', '#286a88', '#3f90a8', '#6fbcc6'), 'smooth', 1.1), M(gradient('#b5c9c9', '#d5e3df', '#f2f8f3'), 'smooth'), '#87ffe5', spots='#d5f2ea', span=20)
    import mobs_k
    mobs_k.glider(m)


@mob('Wreckmaw Shark')
def _(m):
    shark(m, M(gradient('#33454f', '#475f6c', '#5f7d8a', '#7f9ca6', '#a7bec3'), 'smooth', 1.1), M(gradient('#b5bdb8', '#d2d8d0', '#eceee6'), 'smooth'), bulk=1); block(m, 'body', (3, 8.4, 5), (1, 9, 1), HULL, rot=(0, 0, -22.5), name='harpoon', edge=0); net(m, 'body', (4.8, 9, 2), 8, 8, 90); barnacles(m, 'body', [(-3, 9.4, 4), (-5.4, 5, 2), (3, 9.4, -3)]); block(m, 'body', (3, 15.4, 5), (2, 2, 2), IRON, rot=(0, 0, -22.5), origin=(3, 8.4, 5), name='harpoon')


@mob('Frostfin Shark')
def _(m):
    shark(m, M(gradient('#4f6f94', '#6f92b5', '#96b8d4', '#c2dbec', '#e9f5fb'), 'ice', .8), SNOW, glow='#7fe0ff', dorsal=DEEPICE); crystals(m, 'body', (0, 9, 3), DEEPICE, 5, 6, 2.6, glow=5, lean=(22.5, 0, 0)); crystals(m, 'tail', (0, 7.6, 12), ICE, 3, 3, 1.5, glow=5); icicles(m, 'jaw', ICE, [(-2.6, 1, -13, 3), (2.4, 1, -11, 4), (0, 1, -15, 3)])


def reef(m):
    for at, k, c, a in (((-5, 17, 9), 'branch', '#f0637e', 20), ((6, 17, 10), 'fan', '#f7a63c', 60), ((3, 17, -12), 'tube', '#a565d8', 10), ((-6, 17, -2), 'horn', '#f2d64a', 70), ((7, 17, 4), 'branch', '#5fb5f5', 40)): coral(m, 'body', at, k, c, a)
    shell(m, 'body', (-10, 1, -16), (20, 16, 32), KELP, 1.4, 1.8, .3, .4, name='algae'); vines(m, 'body', KELP, [(10.6, 12, -6, 90), (-10.6, 11, 8, 90), (10.6, 10, 10, 90)], 10, 5)


@mob('Lantern Whale')
def _(m): whale(m, M(gradient('#16283f', '#213d5c', '#30587c', '#4a7a9c', '#75a5bb'), 'smooth', 1.1), M(gradient('#9db3b8', '#c3d3d2', '#e4ece6'), 'smooth'), ['#ffb13d', '#ffdf8f', '#fff8d8'], garden=reef)


def floe(m):
    block(m, 'body', (0, 16.6, 2), (16, 3, 20), SNOW, name='floe'); block(m, 'body', (2, 19.4, 5), (9, 3, 10), M(gradient('#7fb5e0', '#b5dcf5', '#eaf8ff'), 'ice'), name='floe'); crystals(m, 'body', (-4, 19, -3), DEEPICE, 5, 8, 3, glow=5); crystals(m, 'body', (3, 22, 6), DEEPICE, 4, 6, 3, glow=5); icicles(m, 'body', ICE, [(x, 16.8, z, n) for x, z, n in ((7.6, -6, 5), (7.6, 2, 7), (7.6, 9, 4), (-7.6, -4, 6), (-7.6, 5, 5))])


@mob('Floeback Whale')
def _(m): whale(m, M(gradient('#4a5f78', '#647f99', '#86a2b8', '#adc4d2', '#d6e4ea'), 'smooth', 1.1), SNOW, ['#5fc8ff', '#b5eeff', '#ffffff'], garden=floe)


@mob('Tidecoil Serpent')
def _(m): serpent(m, M(gradient('#0f3a44', '#17565c', '#237a74', '#3fa38c', '#85d1a8'), 'scale', 1.2), M(gradient('#a89a5c', '#ccc07c', '#ece4ac'), 'strata', 1.1), M(gradient('#a8382c', '#d45a38', '#f08a4c', '#ffc27a'), 'smooth', 1.2), '#ffe6a8', '#ffe24a')


@mob('Harbor Gull')
def _(m): bird(m, M(gradient('#b9c2c9', '#d6dde1', '#eef2f3', '#ffffff'), 'smooth'), M(gradient('#8d9aa6', '#abb7c1', '#c9d2d9', '#e6ebee'), 'plank', .8), M(gradient('#2a2c36', '#3d404c', '#8d9aa6', '#e6ebee'), 'plank', 1.2), M('#f0b53a', 'bone'), span=18)


@mob('Squall Petrel')
def _(m): bird(m, M(gradient('#1c2433', '#2b3749', '#3f4f66', '#5d7089'), 'fur'), M(gradient('#1c2433', '#2b3749', '#3f4f66', '#5d7089'), 'plank', 1), M(gradient('#16202e', '#2b4a6b', '#4f93b8', '#b4faff'), 'plank', 1.2), M('#5d7089', 'bone'), glow='#b4faff', span=24, crest=M(gradient('#2b4a6b', '#4f93b8', '#b4faff'), 'fur'), legs='#4f93b8')


@mob('Sunscale Flyingfish')
def _(m): flying_fish(m, M(gradient('#1c5a8a', '#2c85b5', '#5cb8d6', '#a8e6ea'), 'scale', 1.1), M(gradient('#e8c86a', '#f7e3a0', '#fffbe0'), 'smooth'), M(gradient('#f0a23a', '#ffc95c', '#ffe9a0'), 'smooth'), '#e2602c')


@mob('Gulper Angler')
def _(m): angler(m, M(gradient('#1c1830', '#2b2545', '#3f365f', '#5a4d7c', '#8070a0'), 'stone', 1), M(gradient('#4a2f5c', '#74457c', '#a862a0'), 'smooth'), ['#5ff2ee', '#b5fff5', '#ffffff'], '#ffe24a')


@mob('Cask Hermit')
def _(m):
    crab(m, M('#d0643c', 'shell', 1.2), M('#e0855a', 'shell'), '#ffffff', claws=M('#d0643c', 'shell', 1.2), size=(12, 5, 9)); cask = box(m.rng, HULL, 12, 12, 14)
    for z in (2, 11):
        for v in (cask.right, cask.left): v[:, z] = [*IRON.ramp[2].astype(int), 255]
        cask.top[z] = cask.bottom[z] = [*IRON.ramp[2].astype(int), 255]
    stamp(cask.back, "..kkkk..\n.kkkkkk.\nkkwwwwkk\nkkwkkwkk\nkkwwwwkk\n.kkkkkk.\n..kkkk..", dict(k=HULL.ramp[0], w='#d9c39a'), 2, 2); m.cube('rear', (-6, 10, -1), (12, 12, 14), cask, rot=(22.5, 0, 0), name='cask'); vines(m, 'rear', KELP, [(6.2, 20, 4, 90), (-6.2, 19, 8, 90)], 9, 5); barnacles(m, 'rear', [(3, 22.4, 8), (-3, 23, 4)]); coral(m, 'rear', (-2, 21.4, 10), 'branch', '#a565d8', 30)


def palm(m):
    trunk = M('#a8794a', 'strata', 1.2)
    for i, (x, y) in enumerate(((3, 15.6), (3.6, 19.6), (4.6, 23.6), (6, 27.4))): block(m, 'body', (x, y, 2), (2, 5, 2), trunk, rot=(0, 0, -22.5 if i > 1 else 0), name='trunk', edge=0)
    n = m.loose('crown', (7.4, 32, 2), 'body', (3, 0, 4))
    for yaw in range(0, 360, 45): frond(m, n, (7.4, 32, 2), 13, 6, yaw, -62 if yaw % 90 else -78, M(gradient('#2f6a2c', '#4a8f38', '#74b54a', '#b0d86c'), 'leaf', .8))
    for x, z in ((6, 1), (8.4, 3)): block(m, n, (x, 29.4, z), (2, 2, 2), M('#7a4f30', 'fur'), name='coconut')
    for x, z, a in ((-5, -5, 20), (-4, 6, 60), (6, -6, 40), (-6, 1, 80)): tuft(m, 'body', (x, 16, z), GRASS, 6, 4, a)
    flower(m, 'body', (-2, 16, -6), 'daisy', '#ff9ac0'); flower(m, 'body', (-6, 16, 4), 'orchid', '#ffc04a'); m.cube('body', (-5, 15.4, -2), (4, 3, 3), box(m.rng, HULL, 4, 3, 3), name='chest'); block(m, 'body', (-3, 16.4, -2.4), (1, 1, 1), GOLD, name='lock', edge=0); shell(m, 'body', (-12, 4, -14), (24, 6, 28), KELP, 1, 2, .2, .5, name='algae')
    coral(m, 'body', (-10, 10, 8), 'fan', '#f0637e', 20); coral(m, 'body', (10.4, 10, -8), 'branch', '#f7a63c', 50)


@mob('Isleback Turtle')
def _(m):
    isle_turtle(m, M(gradient('#3a6a4a', '#4f8a5c', '#70ab72', '#a3cf90'), 'scale', 1), M(gradient('#4a3a24', '#6b5532', '#8f7546', '#b89c64'), 'scale', 1.2), DUNE, palm)
    import mobs_k
    mobs_k.raft(m)
