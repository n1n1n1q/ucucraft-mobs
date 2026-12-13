"""Underground: what lives in any cave, then dripstone, lush, ice, sulfur and the deep."""
from bodies import *
from mobs_a import drowned, lily, quiver
from mobs_b import DEEPICE, KELP, crab, lava_cracks, snowcap, trap
from mobs_c import AMETHYST, CALCITE, DEEPSLATE, HULL, SMOOTHB, TAR

# ------------------------------------------------------------ Shared
DUST = M(gradient('#4f4c4a', '#67625d', '#827b72', '#9c9486', '#b8b09e'), 'stone')
COAL = M(gradient('#121216', '#1d1d23', '#2b2b33', '#3d3d47', '#565663'), 'rough', 1.2); RAIL = M(gradient('#4a3a36', '#6f5850', '#9a8278', '#c2b1a8'), 'metal')
SOOTY = M('#6d6f63'); CAVESKIN = M('#8e9a80'); CANVAS = M('#a08a5e', 'cloth'); MINER = M('#4d5d78', 'cloth'); MAROON = M('#6d3b38', 'cloth')
HELM = M(gradient('#7a5518', '#b07f22', '#dba830', '#f5cf55', '#ffe99a'), 'metal'); LAMP = ['#ffd76a', '#fff1b8', '#ffffff']
EMBER = ['#ff6a1c', '#ffb13d', '#fff2b0']; GLOWB = ['#e8892a', '#ffc04a', '#fff0a0']


def ore(m, names, gems, count=3, tiny=False):
    """Ore flecks set into stone, two or three pixels each, the way the blocks show them."""
    for cube in [c for c in m.cubes if c.name in names]:
        for view in (cube.box.front, cube.box.back, cube.box.left, cube.box.right, cube.box.top):
            h, w = view.shape[:2]
            if h < 3 or w < 3: continue
            for _ in range(count):
                y, x = int(m.rng.integers(h - 1)), int(m.rng.integers(w - 1))
                for dy, dx, tone in ((0, 0, 3), (0, 1, 2), (1, 0, 1), (1, 1, 0))[:3 if tiny else 4]:
                    if view[y + dy, x + dx, 3]: view[y + dy, x + dx, :3] = gems.ramp[min(tone, len(gems.ramp) - 1)]


def helmet(m, mat, lamp=True, y=6):
    x, y0, z = head_at(m)
    block(m, m.head, (x, y0 + y, z), (9, 2, 9), mat, name='helmet'); block(m, m.head, (x, y0 + y + 2, z), (7, 1, 7), mat, name='helmet'); block(m, m.head, (x, y0 + y - .6, z - 4.8), (9, 1, 2), mat, name='peak', edge=0)
    if lamp:
        block(m, m.head, (x, y0 + y + .2, z - 5), (4, 3, 1), DARKIRON, name='mount', edge=0); block(m, m.head, (x, y0 + y + .7, z - 5.5), (2, 2, 1), M(LAMP, 'smooth'), glow=15, name='headlamp', edge=0)


def torch(m, bone, at, tip=EMBER):
    """Upright in the hand once the arm is raised, so it lies along -Z here."""
    x, y, z = at
    block(m, bone, (x, y, z), (2, 2, 9), OAK, name='torch', edge=0); block(m, bone, (x, y - .2, z - 5.4), (2.4, 2.4, 2), TAR, name='wick', edge=0); block(m, bone, (x, y - .4, z - 7.6), (2.8, 2.8, 2.6), M(tip, 'smooth', 1.5), glow=15, name='flame', edge=0)
    n = m.loose('spark_' + bone, (x, y + 1, z - 9), bone, (0, 0, 16), beats=4); m.plane(n, (x - 2, y + 1, z - 12.6), (4, 4), sprite(".f..\n.ff.\nffhf\n.hh.", dict(f=tip[1], h=tip[2])), axis='y', glow=15, name='flame')


# ------------------------------------------------------------ Any cave
@mob('Lost Miner', arm_r=34)
def _(m):
    zombie(m, CAVESKIN, M('#8a4b3a', 'cloth'), MINER, shoe=DARKLEATHER, sleeve=7, glow='#ffe9a0', belt=DARKLEATHER); helmet(m, HELM); pickaxe(m)
    for x in (-2.5, 2.5): block(m, 'body', (x, 14, -2.2), (1, 10, .6), MINER, name='brace', edge=0); block(m, 'body', (x, 14, 2.2), (1, 10, .6), MINER, name='brace', edge=0)
    b = box(m.rng, M('#b5402f', 'cloth'), 8, 2, 8); m.cube('hi_head', (-4, 24, -4), (8, 2, 8), b, inflate=.5, name='neckerchief')


@mob('Rubble Sleeper', arm_r=64, arm_l=70, lean=-6)
def _(m):
    zombie(m, M('#80807a'), M('#6b5d4c', 'cloth'), M('#57504a', 'cloth'), glow='#e9e2b0', sleeve=5, hem=8); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), DUST, 2.4, 1.6, .35, .4, name='dust')
    for bone, at, s, r in (('body', (-2, 20, 3.6), (8, 5, 4), 8), ('body', (3, 15, 3.4), (6, 5, 4), -12), ('body', (-3, 23, 1), (5, 4, 5), 14), ('arm_r', (6.4, 21, .4), (6, 4, 6), 10), ('arm_l', (-6, 14, 0), (5, 4, 5), -8), ('hi_head', (2, 31.4, 1), (6, 3, 5), 12), ('leg_l', (-2, 5, 0), (5, 4, 5), 6)):
        block(m, bone, at, s, STONE if s[0] % 2 else DUST, rot=(0, r, r / 2), name='rubble')
    tuft(m, 'hi_head', (3, 34, 1), M('#8a9a5a', 'fur'), 4, 3)


@mob('Coal Hauler', arm_r=42, arm_l=42)
def _(m):
    zombie(m, SOOTY, M('#4a463f', 'cloth'), M('#33353b', 'cloth'), shoe=TAR, sleeve=6, glow='#ffb05a'); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#5d4a38', 'cloth'), 2.4, .5, .4, 0, name='cap'); block(m, 'hi_head', (0, 29.6, -5), (7, 1, 2), M('#5d4a38', 'cloth'), name='peak', edge=0)
    b = box(m.rng, WICKER, 10, 11, 6); m.cube('body', (-5, 12, 2.4), (10, 11, 6), b, name='basket'); straps(m, LEATHER)
    for i, (x, z, s) in enumerate(((-2.6, 4.4, 4), (2, 5, 5), (0, 6.6, 4), (3, 3.8, 3), (-1, 5, 3))): block(m, 'body', (x, 22 + (i % 3), z), (s, 3, s - 1), COAL, rot=(0, 15 * i, 0), name='coal')
    block(m, 'body', (-2.6, 25.2, 4.2), (2, 1, 1.4), M(EMBER, 'smooth', 1.4), glow=13, name='ember', edge=0); gloves(m, DARKLEATHER)


@mob('Mushroom Forager', arm_l=30)
def _(m):
    zombie(m, M('#a59a8a'), M('#7b6a52', 'cloth'), M('#5a4a3c', 'cloth'), sleeve=8, glow='#fff0c8'); cap(m, M('#9b6b45', 'leaf'), GILL, size=13, h=3, spots='#d8b58c'); mantle(m, M('#69583f', 'cloth'), 4)
    for at, c, s in (((3, 23.6, 2), '#b0402f', 4), ((-3.4, 23.4, 1), '#9b6b45', 3)): toadstool(m, 'body', at, M(c, 'leaf'), MUSHSTEM, s)
    n = m.loose('basket', (-6, 12, 0), 'arm_l', (8, 0, 6)); b = box(m.rng, WICKER, 6, 4, 6); m.cube(n, (-9, 5, -3), (6, 4, 6), b, name='basket'); block(m, n, (-6, 9, 0), (6, 3, .6), WICKER, name='handle', edge=0)
    for x, z, c in ((-7.4, -1, '#b0402f'), (-5, 1, '#d7c3a0'), (-4.8, -1.6, '#9b6b45')): block(m, n, (x, 8.6, z), (2.6, 1.6, 2.6), M(c, 'leaf'), name='mushroom', edge=0)
    m.bones['basket']['rot'] = (-30, 0, 0)


@mob('Rail Layer', arm_r=26, arm_l=26)
def _(m):
    zombie(m, M('#7f8f86'), M('#7a7f86', 'cloth'), M('#54483a', 'cloth'), shoe=DARKLEATHER, sleeve=6, glow='#ffd890', belt=LEATHER); helmet(m, IRON, lamp=False); gloves(m, LEATHER)
    # Two sleepers and a pair of rails across the shoulders.
    for z in (3.4, 5.4): block(m, 'body', (0, 22.4 + (z - 3.4) * .2, z), (24, 1, 1), RAIL, name='rail', edge=0)
    for x in (-9, -3, 3, 9): block(m, 'body', (x, 21.2, 4.4), (2, 1.4, 6), OAK, name='sleeper', edge=0)
    n = m.loose('spikes', (3, 13, -2.6), 'body', (6, 0, 4)); block(m, n, (3, 9.6, -3.4), (3, 4, 2), LEATHER, name='bag'); spikes(m, n, IRON, [(2.4, 13.2, -3.4, 0, 0), (3.6, 13.4, -3.2, 0, 0)], (.8, 2, .8))
    # Spike maul: a long haft and a narrow double head.
    block(m, 'arm_r', (6, 11.4, -4), (1, 1, 14), OAK, name='haft', edge=0); block(m, 'arm_r', (6, 8.4, -11.5), (2, 7, 2), IRON, name='maul'); block(m, 'arm_r', (6, 10.9, -11.5), (3, 2, 3), DARKLEATHER, name='collar', edge=0)


@mob('Fossil Archer')
def _(m):
    rock = M(gradient('#6d5f4b', '#8a7a60', '#a89878', '#c5b794', '#ded3b4'), 'strata'); skeleton(m, M('#d8c9a3', 'bone'), wear=rock, glow='#ffcf7a', bowmat=rock, grip=BONE)
    spiral = "..kkkk..\n.kllllk.\nkllkklk.\nklklklkk\nklkkklk.\nkllllkk.\n.kkkkk..\n........"; b = box(m.rng, rock, 9, 9, 3); stamp(b.back, spiral, dict(k=rock.ramp[0], l=BONE.ramp[4])); m.cube('body', (-4.5, 14, 2), (9, 9, 3), b, name='ammonite'); straps(m, LEATHER)
    horns(m, M('#cdbf9b', 'bone'), kind='ram', y=4.5, spread=4); pauldrons(m, rock, (4, 3, 5), 21.4); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), rock, 2, 1.4, .3, .3, name='crust')


@mob('Tunnel Torchbearer')
def _(m):
    skeleton(m, M('#b9ad92', 'bone'), wear=MAROON, glow='#ffb95a', bowmat=OAK, grip=LEATHER); hood(m, MAROON, 6, peak=True); mantle(m, MAROON, 5); tail(m, MAROON, 8)
    # Torches wait in the quiver and one burns on the back, high enough to light the ceiling.
    block(m, 'body', (2, 14, 3.6), (4, 8, 3), LEATHER, rot=(0, 0, 18), name='quiver')
    for x in (-1, .6): block(m, 'body', (x, 21.6, 3.6), (1, 4, 1), OAK, rot=(0, 0, 18), name='torch', edge=0)
    block(m, 'body', (-4, 13, 3.6), (1.6, 20, 1.6), OAK, name='pole', edge=0); block(m, 'body', (-4, 33, 3.6), (3, 2, 3), DARKIRON, name='cresset'); block(m, 'body', (-4, 35, 3.6), (2.6, 2.6, 2.6), M(EMBER, 'smooth', 1.5), glow=15, name='flame', edge=0)
    n = m.loose('fire', (-4, 36, 3.6), 'body', (7, 0, 9), beats=4); card(m, n, (-4, 35.4, 3.6), rising(m.rng, M(EMBER, 'flame'), 5, 7, 1.8), 45, cross=True, glow=15, name='flame'); straps(m, LEATHER)


@mob('Buried Sentinel')
def _(m):
    rust = M(gradient('#4a2f26', '#6f4532', '#95603f', '#b98457', '#c9a583'), 'metal', accent=M('#8a8d92', 'metal'), density=.3); skeleton(m, M('#a89a80', 'bone'), glow='#c8ffb0', bowmat=DARKOAK)
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), rust, 5, .6, .55, 0, cut=lambda b: b.front.__setitem__((slice(3, 8), slice(1, 7)), 0), name='helm'); block(m, 'hi_head', (0, 32, 0), (1, 2, 8), rust, name='ridge'); chestplate(m, rust, 8); pauldrons(m, rust, (4, 3, 5), 21.6); boots(m, rust, 5)
    vines(m, 'body', M('#6b5138', 'bark'), [(-3, 23, -2.8, 10), (2.6, 21, -2.9, -8), (0, 22, 2.9, 5)], 9, 3, loose=False); tuft(m, 'hi_head', (-2, 33, 2), M('#7a8a4a', 'fur'), 4, 3)


@mob('Ore Picker')
def _(m):
    rock = STONE; skeleton(m, GREYBONE, wear=M('#5a5148', 'cloth'), glow='#8fe8ff', bowmat=DARKOAK, grip=LEATHER); gold = M(['#8a5f18', '#d19c2c', '#ffd95a', '#fff3b0'], 'smooth'); dia = M(['#1f8a92', '#3cc4c6', '#8af0ea', '#e6fffb'], 'smooth'); red = M(['#7a1414', '#b81f1f', '#ef4a3a', '#ff9a80'], 'smooth')
    for bone, at, s, g in (('hi_head', (2.4, 31, 1), (5, 4, 5), dia), ('body', (-3, 20, 2.6), (6, 5, 4), gold), ('body', (2.6, 15, 2.8), (5, 5, 4), red), ('arm_l', (-5, 20, 0), (4, 4, 4), gold), ('leg_r', (2, 4, 0), (4, 4, 4), dia)):
        block(m, bone, at, s, rock, rot=(0, 10, 0), name='ore'); cube = m.cubes[-1]
        for view in (cube.box.front, cube.box.back, cube.box.left, cube.box.right, cube.box.top):
            for _ in range(2):
                y, x = int(m.rng.integers(view.shape[0] - 1)), int(m.rng.integers(view.shape[1] - 1)); view[y, x, :3] = g.ramp[2]; view[y, x + 1, :3] = g.ramp[1]; view[y + 1, x, :3] = g.ramp[1]
    helmet(m, M('#8a5a3a', 'metal'), lamp=False, y=6.4); belt(m, LEATHER, pouch=DARKLEATHER)


@mob('Blind Weaver')
def _(m):
    pale = M(gradient('#8d8478', '#b3a99b', '#d3cabc', '#ebe5da', '#fbf8f2'), 'skin'); spider(m, pale, back=M(gradient('#a5978c', '#c7b8ab', '#e2d5c8', '#f5ede4'), 'web', 1.2), leg=pale, eye='#c9b2a4', knee=M('#c4a493', 'skin'), glow=False, fang='#8a4a3c')
    for x, z, s in ((-2.6, 6, 3), (2.4, 8, 3), (0, 11, 4), (-2, 13, 3), (2.6, 12.6, 2)): block(m, 'rear', (x, 12.4, z), (s, s - 1, s), M(['#d8cfc0', '#f1ebdf', '#ffffff'], 'smooth'), name='egg', edge=0)
    for k in (1, -1): n = m.loose(f"feeler_{'r' if k > 0 else 'l'}", (2 * k, 11, -10), 'hi_head', (9, 6 * k, 0), beats=3, phase=.2 * k); block(m, n, (2 * k, 11, -15), (.8, .8, 10), pale, rot=(12, -10 * k, 0), origin=(2 * k, 11, -10), name='feeler', edge=0)


@mob('Oreback Spider')
def _(m):
    spider(m, M('#5b5a60', 'stone'), back=STONE, leg=M('#4c4b52', 'stone'), eye='#ff8a3c', eye2='#ffe0a0', knee=M('#b9825c', 'stone')); copper = M(['#8a4a2c', '#c9713f', '#ee9d66', '#57b59b'], 'smooth')
    block(m, 'rear', (0, 12, 8), (8, 3, 9), STONE, name='abdomen'); block(m, 'rear', (1, 14.6, 8), (5, 2, 5), STONE, name='abdomen'); ore(m, ['abdomen', 'thorax'], copper, 4)


@mob('Tunnel Huntsman')
def _(m):
    fur = M(gradient('#3b2c22', '#574233', '#785c45', '#9a7b5c', '#bd9f7c'), 'fur', 1.2); spider(m, fur, back=fur, leg=M(gradient('#33261e', '#4c392c', '#6d533f', '#8f7153'), 'fur'), eye='#f5f0d8', knee=M('#c2a27a', 'fur'), size=(11, 6, 11))
    band = M(gradient('#2a1e18', '#3d2c22', '#51392b'), 'fur'); a = [c for c in m.cubes if c.name == 'abdomen'][0].box
    for z in (1, 4, 7): a.top[z:z + 2, 2:9] = band.paint(m.rng, 2, 7, True)
    for k in (1, -1): block(m, 'hi_head', (2.4 * k, 4, -12.2), (2.4, 4, 2), fur, name='jaw')
    tuft(m, 'body', (0, 11.6, 0), fur, 6, 3)


@mob('Coal Seam Creeper')
def _(m):
    creeper(m, M(gradient('#46464c', '#5c5c62', '#737379', '#8b8b90', '#a3a3a6'), 'stone'), eye='#1a1410', glow='#ff9a3c', feet=COAL); ore(m, ['head', 'torso', 'foot'], COAL, 5); lava_cracks(m, ['torso'], EMBER[1::-1], 2, 6, 12)
    for at, s in (((2, 25.6, 1), (4, 2, 4)), ((-2, 25.6, -1), (3, 1, 3))): block(m, 'hi_head', at, s, COAL, name='coal')
    n = m.loose('smoke', (1, 27, 1), 'hi_head', (6, 0, 8), beats=2); card(m, n, (1, 27, 1), rising(m.rng, M(['#3a3a40', '#55555c', '#777780'], 'smooth'), 5, 5, 1.6), 45, cross=True, name='smoke')


@mob('Gravel Creeper', waddle=5)
def _(m):
    gravel = M(gradient('#55504e', '#6f6a67', '#8a8480', '#a59f99', '#beb8b0'), 'rough', 1.5, accent=M('#7d6a5c', 'rough'), density=.2); creeper(m, gravel, eye='#231f1f', glow='#f0e4c0', girth=2)
    for bone, at, s in (('hi_head', (-2, 25.4, 1), (5, 2, 5)), ('hi_head', (2.6, 25.6, -2), (3, 2, 3)), ('body', (4.6, 8, 1), (3, 3, 4)), ('body', (-4.6, 12, -1), (3, 3, 3)), ('leg_lb', (-3.4, 0, 5), (4, 3, 3)), ('leg_rf', (3.4, 0, -5), (3, 2, 3))): block(m, bone, at, s, gravel, rot=(0, 15, 0), name='stone')
    block(m, 'body', (1, 14, -3.6), (2, 2, 1), M('#3f3d45', 'stone'), name='flint', edge=0)


@mob('Blasting Creeper')
def _(m):
    creeper(m, M('#7aa052'), eye='#16161c', pupil='#ffe07a', feet=DARKLEATHER); helmet(m, HELM, lamp=True, y=6.4)
    red = M(gradient('#7a1f1c', '#ab322a', '#d0503c', '#ea7c5c'), 'cloth')
    for k in (1, -1):
        for i in range(3): block(m, 'body', (2.4 * i - 2.4, 8.4, 3.2 * k), (2, 7, 2), red, name='stick'); block(m, 'body', (2.4 * i - 2.4, 15.2, 3.2 * k), (.8, 1.6, .8), ROPE, name='fuse', edge=0)
    block(m, 'body', (0, 11, 0), (9, 2, 9), DARKLEATHER, name='strap'); block(m, 'body', (0, 10.6, -4.8), (3, 3, 1), BRASS, name='clock'); block(m, 'body', (0, 11.4, -5.4), (1, 1, .4), M(EMBER, 'smooth'), glow=14, name='spark', edge=0)


@mob('Gilded Creeper')
def _(m):
    creeper(m, M(gradient('#4f5057', '#65666d', '#7d7e84', '#97989d', '#b0b1b4'), 'stone'), eye='#2a1c08', glow='#ffe27a', feet=GOLD); gold = M(gradient('#8a5f18', '#c98f24', '#f2c23c', '#ffe680', '#fffbd0'), 'metal'); ore(m, ['torso', 'foot'], gold, 5); ore(m, ['head'], gold, 2)
    crystals(m, 'hi_head', (1, 25.6, 1), gold, 5, 4, 2.6); crystals(m, 'body', (-4, 13, 0), gold, 3, 3, 1.2, lean=(0, 0, 45)); crystals(m, 'body', (2, 15, 2), gold, 3, 3, 1.2, lean=(45, 0, 0))


@mob('Cave Salamander')
def _(m):
    salamander(m, M(gradient('#8f3d17', '#c25a1f', '#e57f2e', '#f7a84a', '#ffca78'), 'skin', .8), M(gradient('#d9994a', '#efbf72', '#f9dba0'), 'skin', .6), spots=M(['#2a1a1a', '#3d2623', '#523430'], 'smooth'), eye='#1a1210')


@mob('Ember Salamander')
def _(m):
    fire = M(EMBER, 'flame', 1.2); hide = M(gradient('#1c1416', '#2d2022', '#443033', '#5f4443', '#7d5c55'), 'rough'); salamander(m, hide, M(gradient('#a83a16', '#dc6420', '#ff9a3c', '#ffc76a'), 'skin', 1.1), glow='#ffd24a', toes=M('#dc6420', 'skin'))
    lava_cracks(m, ['chest', 'waist', 'tail'], EMBER[1::-1], 3, 6, 14)
    for i, (b, z, y, h) in enumerate((('hi_head', -8, 7.4, 4), ('body', -3, 6.8, 6), ('waist', 4, 6.8, 6), ('tail0', 11, 5.8, 5), ('tail1', 17, 5, 4), ('tail2', 24, 4.4, 6))):
        n = m.loose(f'flame{i}', (0, y, z), b, (0, 0, 14), beats=4, phase=i * .17); card(m, n, (0, y - .4, z), rising(m.rng, fire, 5, h + 1, 1.6), 90, glow=15, name='flame'); card(m, n, (0, y - .4, z), rising(m.rng, fire, 3, h, 1.4), 0, glow=15, name='flame')


@mob('Blind Olm')
def _(m):
    salamander(m, M(gradient('#c9918c', '#e0b0a8', '#f0cdc4', '#fbe4dc', '#fff6f0'), 'smooth', 1.1), M(gradient('#e6c4ba', '#f6dfd6', '#fff4ee'), 'smooth'), blind=True, gills=M(gradient('#8f1f34', '#c23a4c', '#ef6f74', '#ffa8a0'), 'smooth'), tailfin=M(gradient('#d9a39c', '#f0c8be', '#ffe9e0'), 'smooth'))
    for k in (1, -1): m.plane('hi_head', (4.06 * k, 6, -11), (2, 1), sprite("dd", dict(d='#d09a98')), axis='x', name='socket')


@mob('Stone Pillbug')
def _(m):
    plate = M(gradient('#4e545e', '#666d78', '#818893', '#9ea4ac', '#bcc1c6'), 'shell', 1.1); legm = M('#8a7f76', 'skin'); spider(m, legm, back=legm, leg=legm, eye='#14141a', rear=False, glow=False, knee=legm)
    m.cubes = [c for c in m.cubes if c.bone not in ('hi_head', 'body')]
    for s in 'rl':
        for n in '1234': m.bones[f'leg_{s}{n}']['pivot'] = (3 * (1 if s == 'r' else -1), 5, {'1': -4, '2': -1, '3': 2, '4': 5}[n])
    for c in m.cubes:
        k = 1 if c.bone[4] == 'r' else -1; z = m.bones[c.bone]['pivot'][2]; c.size = (9, 1, 1); c.box = box(m.rng, legm, 9, 1, 1, edge=0); c.at = (3 if k > 0 else -12, 4.5, z - .5); c.origin = (0, 0, 0)
    for i, (w, h, z) in enumerate(((9, 5, -6), (11, 7, -3), (12, 8, 0), (12, 8, 3), (11, 7, 6), (9, 5, 9))):
        b = box(m.rng, plate, w, h, 4); b.side[-1, :, :3] = plate.ramp[0]; m.cube('body' if i < 3 else 'rear', (-w / 2, 2.4, z - 2), (w, h, 4), b, inflate=.02 + .06 * (i % 2), name='plate'); block(m, 'body' if i < 3 else 'rear', (0, 2.4 + h - .4, z + 1.2), (w - 4, .8, 1), plate.but(colors=plate.ramp[:3]), name='ridge', edge=0)
    m.bones['rear']['pivot'] = (0, 5, 2); block(m, 'hi_head', (0, 2.6, -9.4), (7, 4, 4), plate, name='head')
    for k in (1, -1):
        block(m, 'hi_head', (2.4 * k, 4.4, -11.3), (1.4, 1.4, .6), M(['#14141a', '#3a3a48'], 'smooth'), name='eye', edge=0); s = 'r' if k > 0 else 'l'
        n = m.loose('feeler_' + s, (1.6 * k, 5.4, -11), 'hi_head', (7, 9 * k, 0), beats=2, phase=.2 * k); block(m, n, (1.6 * k, 5.4, -14.6), (.8, .8, 7), legm, rot=(16, -22 * k, 0), origin=(1.6 * k, 5.4, -11), name='feeler', edge=0)


# ------------------------------------------------------------ Dripstone caves
DRIP = M(gradient('#5c4438', '#7a5c4a', '#97755e', '#b29279', '#ccb29a'), 'strata', 1.2); WETDRIP = M(gradient('#4f4a4a', '#6d635e', '#8f8076', '#b5a597'), 'skin')


def stalagmites(m, bone, places, down=False):
    for x, y, z, h in places:
        s = -1 if down else 1
        for i, (w, f) in enumerate(((3, .42), (2, .34), (1, .34))):
            hh = h * f; off = h * (0, .42, .72)[i]; block(m, bone, (x, y + (off if not down else -off - hh), z), (w, hh, w), DRIP, name='dripstone', edge=0)


@mob('Stalagmite Walker', arm_r=76)
def _(m):
    zombie(m, WETDRIP, DRIP, M('#57463c', 'cloth'), glow='#ffe0b0', sleeve=0, hem=9); shell(m, 'body', (-4, 12, -2), (8, 12, 4), DRIP, 9, 2, .5, .3, name='crust'); stalagmites(m, 'hi_head', ((0, 32, 0, 8), (-2.6, 31.6, 2, 5), (2.8, 31.6, -1.6, 4)))
    for s, k in (('r', 1), ('l', -1)): stalagmites(m, 'arm_' + s, ((6 * k, 23.6, 0, 5),)); block(m, 'arm_' + s, (6 * k, 11.6, 0), (5, 5, 5), DRIP, name='fist')
    stalagmites(m, 'arm_r', ((6, 12, 0, 8),), down=True); stalagmites(m, 'body', ((-2, 18, 3, 5),))


@mob('Dripstone Archer')
def _(m):
    skeleton(m, M('#c9b39b', 'bone'), wear=DRIP, glow='#ffd9a0', bowmat=DRIP, grip=BONE); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), DRIP, 3, 1.6, .4, .5, name='crust'); stalagmites(m, 'hi_head', ((1, 31.6, 0, 6), (-2.4, 31.6, 1, 4)))
    block(m, 'body', (2, 15, 3.4), (4, 8, 3), DRIP, rot=(0, 0, 22.5), name='quiver')
    for x in (-1.4, 0, 1): block(m, 'body', (x, 22.6, 3.4), (1, 4, 1), DRIP, rot=(0, 0, 22.5), name='spike', edge=0)
    stalagmites(m, 'body', ((-3, 13, -2.6, 4), (2.4, 12.6, -2.6, 5)), down=True)


@mob('Stalactite Spider')
def _(m):
    spider(m, M('#8a6b57', 'stone'), back=DRIP, leg=M('#6d5344', 'stone'), eye='#ffcf6a', eye2='#fff6d0', knee=DRIP); stalagmites(m, 'rear', ((0, 12.6, 7, 9), (-3, 12.4, 10, 6), (3, 12.4, 11, 7), (2.6, 12.4, 5, 5), (-2.4, 12.4, 13, 4)))
    stalagmites(m, 'body', ((0, 11.6, 0, 4),))


@mob('Dripstone Creeper')
def _(m):
    creeper(m, DRIP, eye='#2a1a14', glow='#ffd08a'); stalagmites(m, 'hi_head', ((0, 25.6, 0, 8), (2.8, 25.6, 2.4, 5), (-2.8, 25.6, -2, 5), (-2.4, 25.6, 2.6, 4))); stalagmites(m, 'body', ((4, 10, 0, 4), (-4, 13, 1, 5), (1, 12, 2.8, 5)))
    icicles(m, 'hi_head', DRIP, [(-3, 18.4, -4.4, 4), (3, 18.4, -4.4, 3)])


# ------------------------------------------------------------ Lush caves
AZALEA = M(gradient('#3f5f24', '#577d2e', '#739c3c', '#97ba55'), 'leaf'); PINKM = ['#b0468c', '#dd74b4', '#f5aed4']
SMOSS = M(gradient('#3d4f1c', '#536a26', '#6e8832', '#8ea645'), 'moss')


def berries(m, bone, places, length=9, n=0):
    """Cave vines with lit berries."""
    for i, (x, y, z, yaw) in enumerate(places):
        b = m.loose(f'vine{n}_{i}', (x, y, z), bone, (7, 0, 5), beats=1, phase=i * .2); card(m, b, (x, y, z), hanging(m.rng, AZALEA, 4, length, 1.2), yaw, hang=True, name='vine')
        for j in range(2): block(m, b, (x + (1 if j else -1), y - 3 - j * 3.4, z), (1.8, 1.8, 1.8), M(GLOWB, 'smooth', 1.4), glow=14, name='berry', edge=0)


@mob('Glowberry Gatherer', arm_l=36)
def _(m):
    zombie(m, M('#86a05c'), M('#6f7f3c', 'cloth'), M('#5c4a34', 'cloth'), sleeve=7, glow='#ffd87a'); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), SMOSS, 3, 1.8, .4, .5, name='moss'); mantle(m, SMOSS, 4, 2)
    berries(m, 'hi_head', ((-4.6, 31, 1, 80), (4.6, 31, 0, 95), (1, 31, 4.6, 10)), 10); berries(m, 'body', ((3, 23, 3, 10), (-3, 22, 3, -10)), 9, 1)
    n = m.loose('basket', (-6, 12, 0), 'arm_l', (8, 0, 6)); m.bones[n]['rot'] = (-36, 0, 0); m.cube(n, (-9, 5, -3), (6, 4, 6), box(m.rng, WICKER, 6, 4, 6), name='basket'); block(m, n, (-6, 9, 0), (6, 3, .6), WICKER, name='handle', edge=0); block(m, n, (-6, 8.4, 0), (5, 1.4, 5), M(GLOWB, 'smooth', 1.4), glow=14, name='berry', edge=0)


@mob('Azalea Archer')
def _(m):
    skeleton(m, M('#c6c4a0', 'bone', accent=SMOSS, density=.16), wear=SMOSS, glow='#ff9ad0', bowmat=OAK, grip=SMOSS); block(m, 'hi_head', (0, 31, 0), (12, 5, 12), AZALEA, name='bush'); block(m, 'hi_head', (0, 35.6, 0), (8, 2, 8), AZALEA, name='bush')
    for x, y, z in ((-4, 36, -3), (4, 36, 3), (0, 37.6, 0), (6.1, 33, -2), (-6.1, 34, 3), (-2, 33, -6.1), (3, 34.4, -6.1)): block(m, 'hi_head', (x, y - .6, z), (2, 2, 2), M(PINKM, 'smooth', 1.4), name='bloom', edge=0)
    mantle(m, SMOSS, 6, 2.4); vines(m, 'body', SMOSS, [(-2, 22, 3, 5), (2.4, 20, 3, -5)], 9, 4)


@mob('Sporebloom Creeper')
def _(m):
    creeper(m, M(gradient('#4a6a2a', '#628a36', '#80a848', '#a2c463'), 'moss'), eye='#2a1226', glow='#ffb0de', feet=SMOSS); petal = M(gradient('#8f2f70', '#c4559c', '#e98cc4', '#ffc4e2'), 'smooth', 1.2)
    for a in (0, 90, 180, 270): block(m, 'hi_head', (0, 26, -4), (6, 1, 7), petal, rot=(-16, a, 0), origin=(0, 26, 0), name='petal')
    block(m, 'hi_head', (0, 26, 0), (4, 2, 4), M('#7d9a3c', 'leaf'), name='heart')
    for i, (x, z) in enumerate(((-1, -1), (1, 0), (0, 1.2))): n = m.loose(f'stamen{i}', (x, 28, z), 'hi_head', (6, 0, 8), phase=i * .3); block(m, n, (x, 28, z), (.8, 4, .8), M('#c8e08a', 'smooth'), name='stamen', edge=0); block(m, n, (x, 32, z), (1.6, 1.6, 1.6), M(['#f7d26a', '#fff3b0'], 'smooth'), glow=8, name='pollen', edge=0)
    vines(m, 'body', SMOSS, [(-3, 17, -2.6, 8), (3, 16, 2.6, -8)], 8, 4)


@mob('Moss Salamander')
def _(m):
    salamander(m, M(gradient('#3f5a1f', '#557a2a', '#729a3a', '#97bb54', '#bfd67c'), 'moss', .8), M(gradient('#b5b068', '#d8d08c', '#efe9b4'), 'skin', .6), spots=M(['#e0dc70', '#f2f09a', '#fbfbc4'], 'smooth'), eye='#1c1420')
    for b, x, y, z, w in (('body', 1, 7, -3, 4), ('waist', -1, 7, 3, 5), ('tail0', 0, 6, 11, 3)): tuft(m, b, (x, y - .2, z), SMOSS, w, 4)
    flower(m, 'waist', (1.6, 7, 4), 'orchid', '#f5aed4', h=5); block(m, 'hi_head', (0, 7.4, -8), (6, 1, 5), SMOSS, name='moss')


# ------------------------------------------------------------ Ice caves
RIMESKIN = M('#8fb2c6'); FROSTED = M(gradient('#7ea4c4', '#a2c4dc', '#c6dfee', '#e6f4fb', '#ffffff'), 'snow')


@mob('Frozen Miner', arm_r=40)
def _(m):
    zombie(m, RIMESKIN, M('#5f7896', 'cloth'), M('#48536b', 'cloth'), shoe=DARKLEATHER, sleeve=8, glow='#d6f4ff'); helmet(m, M('#7f97ad', 'metal')); pickaxe(m, head=DEEPICE); shell(m, 'body', (-4, 12, -2), (8, 12, 4), FROSTED, 4, 2.2, .45, .5, name='rime')
    icicles(m, 'hi_head', ICE, [(-2, 26, -4.5, 5), (0, 26, -4.6, 7), (2, 26, -4.5, 4)]); crystals(m, 'body', (-3, 20, 2.6), DEEPICE, 4, 6, 2, glow=4, lean=(30, 0, 20)); icicles(m, 'arm_l', ICE, [(-7, 14, 0, 5), (-5, 14, 1, 4)])


@mob('Icicle Archer')
def _(m):
    skeleton(m, M('#c3dbe8', 'bone'), wear=DEEPICE, glow='#9fe4ff', pupil='#ffffff', bowmat=DEEPICE, grip=ICE); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), ICE, 3.4, 1.4, .45, .4, name='ice'); icicles(m, 'hi_head', ICE, [(-4.4, 30, -2, 6), (4.4, 30, 1, 7), (-4.4, 30, 3, 5), (4.4, 30, -3, 4), (0, 29, 4.5, 8)])
    spikes(m, 'hi_head', DEEPICE, [(-2, 31.6, 0, 0, 12), (1, 31.6, 1, 0, -8), (3, 31.6, -1, 0, -24)], (1.6, 6, 1.6), glow=4); pauldrons(m, ICE, (4, 3, 5)); mantle(m, M('#3f6ba0', 'cloth'), 5, 2)


@mob('Icefall Creeper')
def _(m):
    creeper(m, M(gradient('#3f6fae', '#5c90ca', '#83b4e2', '#b4d9f3', '#e4f5fd'), 'ice', 1.1), eye='#12284a', glow='#d8f6ff', feet=SNOW); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), SNOW, 2, 1.2, .4, .5, name='snow'); crystals(m, 'hi_head', (0, 25.8, 1), DEEPICE, 5, 7, 2.8, glow=5)
    icicles(m, 'body', ICE, [(x, 17, z, n) for x, z, n in ((-3, -2.6, 8), (0, -2.7, 5), (3, -2.6, 10), (-2, 2.6, 9), (2, 2.6, 6), (4.6, 0, 7), (-4.6, 0, 8))])


@mob('Frost Salamander')
def _(m):
    salamander(m, M(gradient('#2f5f9a', '#4a83bd', '#73abd9', '#a6d2ef', '#d9f0fb'), 'ice', .8), FROSTED, glow='#e6fbff', toes=FROSTED, tailfin=M(gradient('#5a95d2', '#9fd0f2', '#e6f6ff'), 'ice'))
    for b, z, y, n in (('body', -3, 6.6, 5), ('waist', 3, 6.6, 6), ('waist', 6.6, 6.4, 4)): crystals(m, b, (0, y, z), DEEPICE, 3, n, 1.6, glow=5)
    for k in (1, -1): block(m, 'hi_head', (3 * k, 7.6, -6), (1, 4, 1), ICE, rot=(-34, 0, -18 * k), origin=(3 * k, 7.6, -6), name='horn', edge=0)


# ------------------------------------------------------------ Sulfur caves
SULF = M(gradient('#8f7420', '#b99a2a', '#dcc03c', '#f3e06a', '#fff7b4'), 'rough', 1.1); CINNABAR = M(gradient('#5c1f1c', '#83302a', '#ab4a3c', '#cf7258'), 'rough', 1.1); ACID = ['#8fd03a', '#d2f06a', '#f8ffc8']


@mob('Sulfur Digger', arm_r=38)
def _(m):
    zombie(m, M('#a39a5c'), M('#6d5a3a', 'cloth'), M('#4d4a44', 'cloth'), shoe=M('#33312f', 'cloth'), sleeve=9, glow='#f4ff9a')
    shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#5b5346', 'cloth'), 8, 0, .4, 0, name='gasmask'); visor(m, BRASS, '#e9ff7a', 3.4, 10)  # Filter canister under the goggles.
    block(m, 'hi_head', (0, 24.6, -6), (4, 3, 3), M('#5b5346', 'cloth'), name='snout'); block(m, 'hi_head', (0, 24.4, -8.4), (3.4, 3.4, 2), DARKIRON, name='filter'); block(m, 'body', (0, 13, 4), (7, 9, 4), BRASS, name='tank'); block(m, 'body', (3, 21.4, 2.6), (1, 5, 1), M('#33312f', 'cloth'), name='hose', edge=0); straps(m, DARKLEATHER); pickaxe(m, head=DARKIRON); gloves(m, M('#33312f', 'cloth'))
    shell(m, 'leg_r', (0, 0, -2), (4, 12, 4), SULF, 4, 1.6, .3, .3, up=True, name='dust'); shell(m, 'leg_l', (-4, 0, -2), (4, 12, 4), SULF, 3, 1.6, .3, .3, up=True, name='dust')


@mob('Brimstone Creeper')
def _(m):
    creeper(m, SULF, eye='#3a1a12', glow='#eaff7a', feet=CINNABAR); cover(m.rng, [c for c in m.cubes if c.name == 'torso'][0].box, CINNABAR, 4, 1.8, .3, up=True); crystals(m, 'hi_head', (0, 25.6, 0), SULF, 6, 6, 3); crystals(m, 'body', (4, 13, 0), SULF, 3, 4, 1.4, lean=(0, 0, -50)); crystals(m, 'body', (-4, 9, 1), CINNABAR, 3, 4, 1.4, lean=(0, 0, 50))
    for at in ((-2, 14, -2.6), (2, 9, -2.6)): block(m, 'body', at, (2, 2, 1), M(ACID, 'smooth'), glow=9, name='vent', edge=0)


@mob('Vent Spider')
def _(m):
    spider(m, M(gradient('#4a3a2c', '#665039', '#85694a', '#a5875f'), 'rough'), back=SULF, leg=CINNABAR, eye='#eaff7a', eye2='#ffffff', knee=SULF)
    for x, z, h in ((-2.4, 6, 5), (2.2, 8, 7), (-1, 12, 4)):
        block(m, 'rear', (x, 12.4, z), (4, h, 4), SULF, name='chimney'); block(m, 'rear', (x, 12.2 + h, z), (2, .6, 2), M(ACID, 'smooth'), glow=10, name='vent', edge=0)
        n = m.loose(f'steam{h}', (x, 12.6 + h, z), 'rear', (7, 0, 9), beats=2, phase=h * .1); card(m, n, (x, 12.6 + h, z), rising(m.rng, M(['#c9cba0', '#e6e7c8', '#fbfbee'], 'smooth'), 4, 5, 1.8), 45, cross=True, name='steam')


@mob('Brine Salamander')
def _(m):
    salamander(m, M(gradient('#a3831c', '#cfae2e', '#eed250', '#fbec8c', '#fffbd0'), 'skin', .8), M(gradient('#e2d28a', '#f5eab8', '#fffae0'), 'skin', .6), spots=M(['#3c1f1c', '#5c2c26', '#83423a'], 'smooth'), glow='#b5ff5a', warts=CINNABAR, tailfin=CINNABAR)
    for k in (1, -1): block(m, 'hi_head', (4 * k, 6.6, -6.6), (2, 2, 4), CINNABAR, name='gland')


# ------------------------------------------------------------ The deep: below Y 0
SCULK = M(gradient('#07141c', '#0b2530', '#0f3a48', '#14576a'), 'moss', 1.2, accent=M(['#1aa3b0', '#4fe0e0'], 'smooth'), density=.06); SOUL = ['#1aa3b0', '#4fe0e0', '#d8ffff']; SLATED = M(gradient('#26262c', '#37373f', '#4b4b54', '#63636c', '#7e7e86'), 'brick')


@mob('Sculk Host')
def _(m):
    zombie(m, M('#6b7f84'), M('#39424f', 'cloth'), M('#2c313c', 'cloth'), glow='#5ff2ee', pupil='#e0ffff', sleeve=6, hem=8); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), SCULK, 4, 2.4, .4, .5, name='sculk'); shell(m, 'body', (-4, 12, -2), (8, 12, 4), SCULK, 7, 3, .45, .5, name='sculk'); shell(m, 'arm_l', (-8, 12, -2), (4, 12, 4), SCULK, 9, 2, .4, .4, name='sculk')
    for k in (1, -1): n = m.loose(f"tendril_{'r' if k > 0 else 'l'}", (3 * k, 31.6, 1), 'hi_head', (8, 0, 10 * k), beats=3); card(m, n, (3 * k, 31.4, 1), sprite("e...e\nee..e\n.e.ee\n.sse.\n..s..\n..s..", dict(e=SOUL[1], s='#14576a')), 20 * k, name='tendril', glow=11)
    for x, y in ((-2, 19), (1, 16)): block(m, 'body', (x, y, -2.7), (2, 2, 1), M(SOUL, 'smooth'), glow=11, name='soul', edge=0)


@mob('Warden Cultist')
def _(m):
    skeleton(m, M('#8b93a0', 'bone'), wear=SLATED, glow='#5ff2ee', bowmat=SCULK, grip=SLATED); robe_ = M(gradient('#10141f', '#1a2130', '#273145', '#37445c'), 'cloth'); hood(m, robe_, 8, peak=True); mantle(m, robe_, 7, 2); tail(m, robe_, 10); shell(m, 'leg_r', (1, 0, -1), (2, 12, 2), robe_, 9, 2, .7, .4, name='robe'); shell(m, 'leg_l', (-3, 0, -1), (2, 12, 2), robe_, 9, 2, .7, .4, name='robe')
    horns(m, M('#b8c4bc', 'bone'), M(SOUL, 'bone'), 'spire', y=5.4, spread=4); block(m, 'body', (0, 18, -3), (3, 3, 1), M(SOUL, 'smooth'), glow=12, name='soul', edge=0)


@mob('Shrieker Creeper')
def _(m):
    creeper(m, SLATED, eye='#04090d', glow='#4fe0e0', feet=SCULK); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), SCULK, 3, 2, .4, .5, name='sculk'); shell(m, 'body', (-4, 6, -2), (8, 12, 4), SCULK, 4, 2.4, .4, .5, name='sculk')
    bone = M('#c8cfc0', 'bone')
    for x, z in ((-4, -4), (4, -4), (-4, 4), (4, 4)): block(m, 'hi_head', (x, 25.8, z), (2, 5, 2), bone, rot=(6 if z < 0 else -6, 0, 6 if x < 0 else -6), name='tooth', edge=0)
    block(m, 'hi_head', (0, 26, 0), (7, 2, 7), SCULK, name='throat'); block(m, 'hi_head', (0, 27.6, 0), (4, .6, 4), M(SOUL, 'smooth'), glow=12, name='soul', edge=0); block(m, 'body', (0, 10, -2.6), (3, 3, 1), M(SOUL, 'smooth'), glow=10, name='soul', edge=0)


@mob('Deepslate Crawler')
def _(m):
    spider(m, SLATED, back=SLATED, leg=M(gradient('#202026', '#303038', '#44444d', '#5c5c66'), 'stone'), eye='#4fe0e0', eye2='#e0ffff', knee=M(['#14576a', '#1aa3b0'], 'smooth')); shell(m, 'rear', (-5, 5, 3), (10, 8, 12), SCULK, 4, 2, .5, .5, name='sculk')
    for x, z in ((-3, 6), (2.6, 8), (-1, 12)): block(m, 'rear', (x, 13, z), (2, 3, 2), M(gradient('#a7a79c', '#c8cfc0', '#e8ece0'), 'bone'), name='spur', edge=0); block(m, 'rear', (x, 15.6, z), (1.4, 1.4, 1.4), M(SOUL, 'smooth'), glow=11, name='soul', edge=0)


@mob('Abyss Salamander')
def _(m):
    salamander(m, M(gradient('#08131c', '#0e2230', '#163648', '#235064', '#3a7384'), 'skin', .9), M(gradient('#14576a', '#1f7f8c', '#48b5b8'), 'smooth', 1.2), glow='#5ff2ee', spots=M(['#1aa3b0', '#2cc4c8', '#7af0ec'], 'smooth'), tailfin=M(gradient('#14576a', '#1aa3b0', '#8af6f0'), 'smooth'), toes=M('#1f7f8c', 'smooth'))
    n = m.loose('lure', (0, 7.4, -9), 'hi_head', (8, 10, 0), beats=1); block(m, n, (0, 7.4, -9), (.8, 6, .8), SCULK, name='stalk', edge=0); block(m, n, (0, 13.2, -10.4), (.8, .8, 3), SCULK, name='stalk', edge=0); block(m, n, (0, 11.8, -12.4), (2.4, 2.4, 2.4), M(SOUL, 'smooth', 1.4), glow=15, name='lure', edge=0)
    for b, z, y in (('body', -4, 5), ('body', -1, 5), ('waist', 3, 5), ('waist', 6, 5), ('tail0', 11, 4.4)):
        for k in (1, -1): m.plane(b, ((3.6 if b != 'tail0' else 2.6) * k, y, z), (2, 1), M(SOUL, 'smooth').paint(m.rng, 1, 2), axis='x', glow=13, name='spot')
