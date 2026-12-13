"""Solar eclipse, blood moon, disasters, sky events and the four stock encounters."""
from kit import *
from mobs_a import SILT, bees, drowned, lily, quiver, rose
from mobs_b import (DEEPICE, DUNE, FROSTBONE, FROSTSKIN, GOLD_HEX, KELP, NAVY, PARKA, RUSTIRON, SANDSTONE, SEASKIN, SEALHIDE,
                    crab, flat_mat, frond, lava_cracks, snowcap, snowshoe, stray_rags)
from mobs_c import AMBERGLASS, DRIFT, HULL, SMOOTHB, STORMSAND, TAR, dust, net

# ------------------------------------------------------------ Solar eclipse: black velvet, gold corona
UMBRA = M(gradient('#0f0e1c', '#191830', '#262547', '#37365f', '#4e4d7c'), 'cloth'); VOID = M(gradient('#0d0c18', '#17162a', '#22213d', '#313052'), 'smooth', 1.2); SUNGOLD = M(gradient('#b5731c', '#dd9a2c', '#f5c14e', '#ffe493', '#fffbe0'), 'metal'); CORONA = M(['#efac46', '#ffd98a', '#fff9cf'], 'smooth', 1.6); NIGHTSKIN = M(gradient('#262640', '#363657', '#4a4a72', '#62628c', '#8080a8'), 'skin'); DUSKBONE = M(gradient('#4a4a66', '#656583', '#86869f', '#a9a9bb', '#cfcfd8'), 'bone')
STARS = ['#fff9cf', '#efac46', '#c9c9f0']


def starry(m, names=('cloth', 'cape', 'torso', 'hood', 'mantle'), density=.03):
    for c in m.cubes:
        if c.name in names:
            speckle(m.rng, c.box.side, STARS, density)


@mob('Corona Witness')
def _(m):
    zombie(m, NIGHTSKIN, UMBRA, UMBRA, glow='#fff9cf', pupil='#ffffff', sleeve=9, face=DEEP_FACE, eye='#0c0b16'); coat(m, UMBRA, 12, skirt=10, trim='#efac46'); mantle(m, UMBRA, 4, 1.6); belt(m, SUNGOLD, '#fff9cf'); halo(m, CORONA, (0, 29, 5.4), 8, 1, True, 15, 8, spin=1, rays=3); disc = sprite(".kkkk.\nkkkkkk\nkkkkkk\nkkkkkk\nkkkkkk\n.kkkk.", dict(k='#0b0a14')); m.plane('hi_head', (-3, 26, 5.3), (6, 6), disc, name='disc'); starry(m)


@mob('Umbra Pilgrim', arm_l=36)
def _(m):
    zombie(m, NIGHTSKIN, UMBRA, UMBRA, glow='#efac46', sleeve=11, face=DEEP_FACE, eye='#0c0b16'); hood(m, VOID, 8, peak=True); mantle(m, VOID, 7, 3); cape(m, VOID, 18, jag=3.5, trim='#efac46', emblem=".oo.\no..o\no..o\n.oo.", colors=dict(o='#efac46')); tail(m, VOID, 11, jag=3); lantern(m, 'arm_l', (-6, 12, 0), SUNGOLD, '#ffd98a', 1, (3, 4, 3)); starry(m)


@mob('Black Sun Regent', arm_l=40)
def _(m):
    zombie(m, NIGHTSKIN, VOID, VOID, glow='#fff9cf', sleeve=9, pupil='#ffffff'); crown(m, SUNGOLD, '#0b0a14', 6, 7.2, 4, .7); chestplate(m, SUNGOLD, 8, emblem=".kk.\nkook\nkook\n.kk.", colors=dict(k='#0b0a14', o='#2a2848')); pauldrons(m, SUNGOLD, (6, 3, 6), 22, spike=SUNGOLD); cape(m, VOID, 18, trim='#efac46', jag=1.6, emblem=".oooo.\noo..oo\no....o\no....o\noo..oo\n.oooo.", colors=dict(o='#efac46')); belt(m, SUNGOLD, '#0b0a14'); starry(m, ('cape',))
    n = 'sun'; m.bone(n, (-6, 4, 0), 'arm_l'); m.sway(n, (0, .8, 0), 'position', beats=2); block(m, n, (-6, 3, 0), (4, 4, 4), flat_mat('#0b0a14'), name='orb'); ring = halo(m, CORONA, (-6, 5, 0), 4, 1, False, 15, 8, spin=2, name='sunring'); m.bones['sunring']['parent'] = n


@mob('Zenith Archer')
def _(m):
    skeleton(m, DUSKBONE, wear=UMBRA, glow='#fff9cf', bowmat=SUNGOLD, grip=UMBRA, pupil='#ffffff'); halo(m, CORONA, (0, 34.5, 0), 5, 1, False, 15, 8, spin=1); chestplate(m, SUNGOLD, 5); tail(m, UMBRA, 10); mantle(m, UMBRA, 3, 1.2, .7); quiver(m, UMBRA, '#efac46')
    for y in (0, 90):
        block(m, 'hi_head', (0, 31.8, 0), (8.6, 1, 8.6), SUNGOLD, name='band', rot=(0, 0, 0)) if y == 0 else None


@mob('Sunspot Observer')
def _(m):
    skeleton(m, DUSKBONE, wear=UMBRA, bowmat=DARKIRON); hood(m, UMBRA, 8); coat(m, UMBRA, 12, skirt=8, trim='#efac46'); b = block(m, 'hi_head', (0, 27, -5), (8, 3, 1), DARKIRON, name='shield'); m.plane('hi_head', (-3, 28, -5.6), (6, 1), sprite("oyoyoy", dict(o='#efac46', y='#fff9cf')), glow=15, name='slit'); block(m, 'hi_head', (4, 29, -5), (2, 2, 7), SUNGOLD, name='scope'); m.plane('hi_head', (3, 29, -8.55), (2, 2), sprite("yo\noy", dict(y='#fff9cf', o='#efac46')), glow=15, name='lens'); starry(m)
    block(m, 'body', (3, 12, 3.6), (2, 13, 2), SUNGOLD, rot=(0, 0, 22.5), name='telescope'); block(m, 'body', (.6, 23.6, 3.6), (3, 4, 3), SUNGOLD, rot=(0, 0, 22.5), name='telescope')


@mob('Dusk Harrier')
def _(m):
    skeleton(m, DUSKBONE, wear=VOID, glow='#efac46', bowmat=VOID, grip=SUNGOLD); wings(m, M(gradient('#12111f', '#201f38', '#343259', '#5a568a', '#efac46'), 'fur'), at=(0, 22.5, 2.4), w=15, h=17, shape='feather', amp=16, y_rot=30); mask(m, VOID, "oo....oo\n.ooooooo\n..oooo..".replace('o', 'o'), dict(o='#4e4d7c'), (8, 4), 3.4, 0); block(m, 'hi_head', (0, 26, -6.4), (2, 3, 4), SUNGOLD, rot=(22.5, 0, 0), name='beak')
    for k in (1, -1):
        feathers(m, 'hi_head', (3 * k, 31, 2), '#37365f', 2, 7, tip='#efac46', fan=25)
    mantle(m, VOID, 4, 2); m.plane('hi_head', (-3, 28, -4.96), (6, 1), sprite("yo..oy", dict(y='#fff9cf', o='#efac46')), glow=14, name='eyes')


@mob('Cold Ray')
def _(m):
    skeleton(m, FROSTBONE, glow='#fff9cf', pupil='#ffffff', bowmat=SUNGOLD, grip=UMBRA); stray_rags(m, UMBRA); crystals(m, 'hi_head', (0, 31.5, 0), M(gradient('#3b4a8c', '#6a86c9', '#a8c6ef', '#fff3cc'), 'crystal'), 5, 8, 3, glow=8); halo(m, CORONA, (0, 28, 5), 7, 1, True, 13, 8, gap=3, spin=0); mantle(m, SNOW, 2, 1.4, .7); icicles(m, 'body', ICE, [(-2.6, 12.4, -1.7, 4), (2.4, 12.4, -1.7, 5), (0, 12.4, 1.7, 4)])


@mob('Last Light')
def _(m):
    skeleton(m, DUSKBONE, glow='#ffd98a', bowmat=DARKIRON); stray_rags(m, UMBRA); hood(m, UMBRA, 8, peak=True); cape(m, UMBRA, 17, jag=3, trim='#efac46'); block(m, 'body', (-7.4, 10, 2.4), (1, 28, 1), DARKIRON, name='pole', edge=0); block(m, 'body', (-7.4, 37, -1.6), (1, 1, 8), DARKIRON, name='pole', edge=0); lantern(m, 'body', (-7.4, 37, -5), SUNGOLD, '#ffe08a', 2, (5, 6, 5), 15); mantle(m, UMBRA, 5, 2); starry(m)


@mob('Horizon Ox', reach=72)
def _(m):
    hide = M(gradient('#1b1a30', '#2a2848', '#3d3a63', '#57537f'), 'fur'); zombie(m, NIGHTSKIN, hide, UMBRA, shoe=SUNGOLD, glow='#efac46', sleeve=8); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), hide, 4, 1, .6, .3, name='pelt'); block(m, 'hi_head', (0, 24, -5.6), (6, 3, 4), M('#57537f', 'fur'), name='muzzle'); horns(m, SUNGOLD, CORONA, 'ox', y=5.6, spread=4.2); m.plane('hi_head', (-2, 24.2, -7.75), (4, 3), sprite("....\ng..g\n.gg.", dict(g=GOLD_HEX)), name='ring')
    arc = halo(m, CORONA, (0, 33, 0), 6, 1, True, 14, 8, gap=3, spin=0, name='sunrise'); m.bones['sunrise']['rot'] = (0, 0, 22.5); mantle(m, hide, 6, 2); chestplate(m, SUNGOLD, 4); cape(m, UMBRA, 14, trim='#efac46')


@mob('Shadow Sundial')
def _(m):
    stone = M(gradient('#2f2d44', '#45425f', '#615d7e', '#837f9c'), 'stone'); zombie(m, M('#5a5672'), UMBRA, UMBRA, face=GOLEM_FACE, glow='#efac46', sleeve=8); d = box(m.rng, stone, 16, 2, 16); c = 7.5; jj, ii = np.mgrid[0:16, 0:16]; r = np.hypot(jj - c, ii - c); cut = r > 8.3
    for v in (d.top, d.bottom): v[cut] = 0
    ring = (r > 5.8) & (r < 7); d.top[ring] = [*rgb('#efac46').astype(int), 255]; ticks = (r < 5.8) & ((abs(jj - c) < .6) | (abs(ii - c) < .6)); d.top[ticks] = [*rgb('#837f9c').astype(int), 255]
    for v in (d.front, d.back, d.left, d.right): v[:, :4] = v[:, -4:] = 0
    m.cube('hi_head', (-8, 32, -8), (16, 2, 16), d, name='dial'); block(m, 'hi_head', (0, 33.6, 1), (1, 7, 1), SUNGOLD, rot=(-22.5, 0, 0), name='gnomon', edge=0); block(m, 'hi_head', (0, 33.6, 2.4), (1, 4, 1), SUNGOLD, name='gnomon', edge=0); pauldrons(m, stone, (5, 3, 5)); coat(m, UMBRA, 12, skirt=9, trim='#efac46'); starry(m)


@mob('Orbit Weaver')
def _(m):
    spider(m, VOID.but(kind='fur'), back=VOID, leg=M(gradient('#17162a', '#262547', '#3b3a66', '#565488'), 'fur'), eye='#efac46', eye2='#fff9cf', knee=SUNGOLD); halo(m, CORONA, (0, 13.5, 9), 9, 1, False, 14, 8, spin=1, name='orbit'); m.bones['orbit'].update(parent='rear', rot=(16, 0, 12)); block(m, 'orbit', (0, 12.5, 0), (3, 3, 3), M(['#efac46', '#fff9cf'], 'smooth'), glow=15, name='planet', edge=0); block(m, 'orbit', (0, 12.8, 18), (2, 2, 2), M('#8080c0', 'smooth', 1.4), name='moon', edge=0); block(m, 'rear', (0, 12.8, 9), (6, 3, 6), M(['#17162a', '#0b0a14'], 'smooth'), name='sun'); m.plane('rear', (-4, 13.06, 5), (8, 8), sprite("..yyyy..\n.y....y.\ny......y\ny......y\ny......y\ny......y\n.y....y.\n..yyyy..", dict(y='#ffd98a')), axis='y', glow=14, name='corona'); starry(m, ('abdomen', 'thorax', 'head'), .05)


@mob('Velvet Occultor')
def _(m):
    spider(m, M(gradient('#1a1430', '#2a1f4a', '#3f2e69', '#5a448c'), 'fur'), back=UMBRA, leg=M(gradient('#17122b', '#271e45', '#3c2e66'), 'fur'), eye='#fff9cf', eye2='#ffffff', knee=SUNGOLD); wings(m, M(gradient('#16132a', '#262148', '#3b3370', '#5c4f9a'), 'cloth', 1.2), at=(0, 12.5, 2), w=17, h=17, shape='moth', eye=('#efac46', '#0b0a14', '#fff9cf'), beats=2); moth_wings(m, 28, 20, 2); shell(m, 'hi_head', (-4, 5, -11), (8, 8, 8), UMBRA, 4, 1.4, .5, .5, name='velvet'); starry(m, ('wing', 'abdomen'), .03)
    for k in (1, -1):
        feathers(m, 'hi_head', (2.4 * k, 12.6, -9), '#efac46', 1, 7); m.cubes[-1].rot = (22.5, 0, -18 * k)


@mob('Totality Creeper')
def _(m):
    creeper(m, VOID, feet=UMBRA, glow='#fff9cf', pupil='#ffffff', eye='#05050c'); halo(m, CORONA, (0, 22, 5), 8, 1, True, 15, 8, spin=1, rays=3); m.plane('hi_head', (-3, 19, 4.9), (6, 6), sprite(".kkkk.\nkkkkkk\nkkkkkk\nkkkkkk\nkkkkkk\n.kkkk.", dict(k='#05050c')), name='disc'); starry(m, ('torso', 'foot', 'head'), .04); b = [c for c in m.cubes if c.name == 'torso'][0]; m.plane('body', (-2.5, 9.5, -2.06), (5, 5), sprite(".yyy.\ny...y\ny...y\ny...y\n.yyy.", dict(y='#ffd98a')), glow=14, name='ring')


@mob('Solar Wind Creeper')
def _(m):
    creeper(m, M(gradient('#3a2a3c', '#5c3f45', '#8a5f48', '#c08a4a'), 'sand', 1.3), feet=UMBRA, glow='#fff9cf', eye='#1a1428'); ray = M(gradient('#c9772a', '#efac46', '#ffd98a', '#fffbe0'), 'smooth', 1.4); wings(m, ray, at=(0, 17, 2.4), w=14, h=16, shape='feather', amp=16, y_rot=26, beats=2, glow=10)
    for i in range(5):
        n = m.loose(f'plasma{i}', (-3 + i * 1.5, 25.6, 1), 'hi_head', (10, 0, 6), beats=2, phase=i * .2); card(m, n, (-3 + i * 1.5, 25.6, 1), rising(m.rng, ray, 3, 8 - abs(i - 2)), 0, rot=(22.5, 0, 0), glow=13, name='plasma')


@mob('Diamond Ring Creeper')
def _(m):
    creeper(m, VOID, feet=VOID, glow='#ffffff', eye='#05050c', pupil='#ffffff'); halo(m, SUNGOLD.but(colors=CORONA.ramp), (0, 30.4, 0), 6, 1, True, 14, 8, spin=0); gem = M(gradient('#bfe6f5', '#e6f8ff', '#ffffff'), 'crystal'); block(m, 'halo', (0, 35.6, 0), (3, 3, 3), gem, rot=(0, 0, 45), glow=15, name='diamond', edge=0); block(m, 'halo', (0, 39, 0), (1, 3, 1), gem, glow=15, name='glint', edge=0); block(m, 'halo', (3.6, 36.6, 0), (3, 1, 1), gem, glow=15, name='glint', edge=0); block(m, 'halo', (-3.6, 36.6, 0), (3, 1, 1), gem, glow=15, name='glint', edge=0); belt_ = box(m.rng, SUNGOLD, 8, 1, 4)
    for y in (8, 16):
        m.cube('body', (-4, y, -2), (8, 1, 4), box(m.rng, SUNGOLD, 8, 1, 4), inflate=.4, name='band')
    starry(m, ('torso', 'head'), .04)


@mob('Flare Creeper')
def _(m):
    crust = M(gradient('#1f1420', '#34202a', '#54302f', '#7d4632'), 'stone', 1.2); creeper(m, crust, feet=VOID, glow='#fff9cf', eye='#ffb13d', pupil='#ffffff'); lava_cracks(m, ['torso', 'head', 'foot'], ('#ffe493', '#efac46'), 4, 10); fire = M(gradient('#e0621c', '#f5a03a', '#ffd67a', '#fffbe0'), 'flame')
    for x, z, h, a in ((-2, 0, 9, 10), (2, 1, 11, 50), (0, -1, 13, 85)):
        n = m.loose(f'flare{h}', (x, 26, z), 'hi_head', (8, 0, 8), beats=3, phase=h * .13); card(m, n, (x, 25.8, z), rising(m.rng, fire, 6, h, 2.4), a, cross=True, glow=15, name='flare')


# ------------------------------------------------------------ Blood moon: dried red, rust, thorn
BLOOD = M(gradient('#3a0f16', '#5a1720', '#7f202a', '#a83038', '#cf5050'), 'cloth'); CRIMSON = M(gradient('#4a1119', '#701a24', '#9a2830', '#c43f42', '#e86a62'), 'smooth', 1.3); GORESKIN = M(gradient('#4f3036', '#6e4346', '#8f5a58', '#b07a72', '#cf9f92'), 'skin'); REDBONE = M(gradient('#7a4a44', '#9c6a5e', '#be8f80', '#dcb8a6', '#f2dccd'), 'bone'); DARKRED = M(gradient('#1f0c12', '#33131a', '#4c1c24', '#6b2a30'), 'cloth')
RED_EYE, HOT = '#ff5a4f', '#ffd0a8'


@mob('Red Hart', reach=74)
def _(m):
    fur = M(gradient('#3f1518', '#5f2022', '#842f2e', '#ab4a40', '#cf7560'), 'fur'); zombie(m, GORESKIN, fur, DARKRED, shoe=DARKRED, glow=RED_EYE, pupil=HOT, sleeve=9); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), fur, 4, .8, .6, .3, name='pelt'); b = block(m, 'hi_head', (0, 24, -6), (5, 4, 5), M('#e0cdb8', 'bone'), name='muzzle'); b.box.front[1, (1, 3)] = [30, 12, 14, 255]; antlers(m, REDBONE, M('#f2dccd', 'bone'), spread=3, reach=8, tines=3, y=7.6); mantle(m, fur, 6, 2.2, .75)
    for k in (1, -1):
        block(m, 'hi_head', (5.2 * k, 29, 1), (3, 2, 1), fur, rot=(0, 0, 22.5 * k), name='ear', edge=0)
    vines(m, 'hi_head', CRIMSON, [(6, 37, 0, 0), (-6, 36, 0, 0)], 5, 2)


@mob('Crimson Courier', cycle=.8)
def _(m):
    zombie(m, GORESKIN, BLOOD, DARKRED, shoe=DARKLEATHER, glow=RED_EYE, sleeve=9); hood(m, BLOOD, 8, peak=True); cape(m, BLOOD, 13, jag=3); mantle(m, BLOOD, 3, 1.5); block(m, 'body', (3.4, 12, 3.8), (6, 6, 3), DARKLEATHER, name='satchel'); straps(m, DARKLEATHER, '#ffb482'); letter = box(m.rng, M('#f0dcc0', 'smooth'), 4, 3, 1); letter.front[1, 1:3] = [*rgb('#c73543').astype(int), 255]; m.cube('body', (1.4, 16.4, 4.6), (4, 3, 1), letter, name='letter')


@mob('Marrow Stitcher')
def _(m):
    zombie(m, GORESKIN, M('#b59a88', 'cloth', accent=BLOOD, density=.2, size=3), DARKRED, face='........\n' * 8, glow=None, sleeve=4, pale=False); f = m.cubes[0].box.front; stamp(f, "..k..k..\n.kok.kk.\n..k.kyk.\nk.k.k.k.\n........\nkkkkkkkk\n.k.k.k.k", dict(k='#2a0d12', o=RED_EYE, y=HOT), 0, 1); m.plane('hi_head', (-4, 24, -4.05), (8, 8), sprite("........\n........\n..o.....\n.....y..\n........\n........\n........\n........", dict(o=RED_EYE, y=HOT)), glow=13, name='eyes'); m.cubes[-1].faces = ('north',)
    for c in m.cubes:
        if c.name in ('torso', 'arm', 'leg'):
            y = c.box.h // 2; c.box.side[y, ::1, :3] = rgb('#5a1720'); c.box.side[y - 1, ::3, :3] = c.box.side[y + 1, ::3, :3] = rgb('#f0dcc0')
    for i, (x, y, rx) in enumerate(((-2, 32, 0), (1.4, 32, 0), (3, 31.6, 0))):
        block(m, 'hi_head', (x, y, -1 + i), (.6, 5, .6), IRON, rot=(22.5 - 22.5 * i, 0, 22.5 * (i - 1)), name='needle', edge=0); block(m, 'hi_head', (x, y + 4, -1 + i), (1, 1, 1), CRIMSON, name='thread', edge=0) if i == 1 else None
    for x in (-3, -1, 1, 3):
        block(m, 'body', (x, 15, -2.8), (1, 6, 1), REDBONE, rot=(0, 0, 0), name='rib', edge=0)
    belt(m, DARKLEATHER, pouch=BLOOD)


@mob('Scarlet Herald')
def _(m):
    skeleton(m, REDBONE, wear=BLOOD, glow=RED_EYE, pupil=HOT, bowmat=DARKRED, grip=GOLD); crown(m, DARKIRON, '#c73543', 5, 7.2, 4, .7); coat(m, BLOOD, 11, trim='#ffb482', skirt=9); pauldrons(m, DARKIRON, (4, 3, 5)); cape(m, BLOOD, 17, jag=2.4); block(m, 'body', (-7, 10, 2.8), (1, 32, 1), DARKOAK, name='pole', edge=0); n = m.loose('banner', (-7, 41, 2.8), 'body', (3, 8, 0)); art = BLOOD.paint(m.rng, 14, 9); stamp(art, "..ooo..\n.oo....\n.o.....\n.o.....\n.oo....\n..ooo..", dict(o='#ffb482'), 1, 3); hem = fringe(m.rng, 9, 12, 2.2, .3); art[np.arange(14)[:, None] >= hem] = 0; m.plane(n, (-7, 27, 2.8), (9, 14), art, axis='x', name='banner')


@mob('Sanguine Piper')
def _(m):
    skeleton(m, REDBONE, wear=DARKRED, glow=HOT, bowmat=REDBONE, grip=BLOOD); horns(m, DARKHORN, REDBONE, 'back', y=5, spread=4); mantle(m, BLOOD, 5, 2); tail(m, BLOOD, 10, jag=2.5); block(m, 'body', (-4, 14, -3.6), (5, 5, 4), CRIMSON, name='bag')
    for i, x in enumerate((-6, -4.4, -2.8)):
        block(m, 'body', (x, 18, -3.6 + i * .7), (1, 8 - i, 1), DARKOAK, rot=(0, 0, 22.5), name='drone', edge=0); block(m, 'body', (x - 2.6 + i * .4, 25 - i, -3.6 + i * .7), (1, 1, 1), REDBONE, rot=(0, 0, 0), name='cap', edge=0) if False else None
    block(m, 'hi_head', (-1, 24.6, -6), (1, 1, 4), DARKOAK, name='chanter', edge=0)


@mob('Rust Moon Ranger')
def _(m):
    skeleton(m, REDBONE, wear=M('#8a4a30', 'cloth'), glow='#ffb482', bowmat=RUSTIRON, grip=DARKLEATHER); hood(m, M('#6b2f24', 'cloth'), 8, peak=True); mantle(m, M('#6b2f24', 'cloth'), 5, 2); chestplate(m, RUSTIRON, 8, emblem=".oo.\noo..\noo..\n.oo.", colors=dict(o='#ffb482')); pauldrons(m, RUSTIRON, (4, 3, 5)); quiver(m, DARKLEATHER, '#c73543'); cape(m, M('#6b2f24', 'cloth'), 15, jag=3); boots(m, RUSTIRON, 5)


@mob('Garnet Widow')
def _(m):
    garnet = M(gradient('#4a0a20', '#7a1430', '#b02445', '#e04f68', '#ffb0b4'), 'crystal', 1.2); skeleton(m, M(gradient('#8a7078', '#ab929a', '#cbb5bb', '#e8d8da'), 'bone'), glow=RED_EYE, bowmat=garnet, grip=DARKRED); stray_rags(m, M(gradient('#1a0d16', '#2b1523', '#421f33'), 'cloth')); antlers(m, garnet, garnet, spread=3, reach=6, tines=3, y=7); veil = M(gradient('#2a121f', '#42202f', '#5f3043'), 'web'); v = shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), veil, 5, 1.6, .6, .5, holes=.3, name='veil'); n = m.loose('veil', (0, 31, 4.8), 'hi_head', (6, 0, 2)); card(m, n, (0, 31, 4.8), hanging(m.rng, veil, 10, 18, 2.5), 0, hang=True, name='veil'); crystals(m, 'body', (0, 17, -2.2), garnet, 4, 3, 1.5, glow=8, lean=(-45, 0, 0), thick=2); shell(m, 'body', (-4, 12, -2), (8, 12, 4), M(gradient('#1a0d16', '#2b1523', '#421f33'), 'cloth'), 12, 1, .6, 0, name='gown')


@mob('Red Rot')
def _(m):
    skeleton(m, M(gradient('#4f3a30', '#6f5244', '#90705c', '#b39480'), 'bone', accent=CRIMSON, density=.25), wear=CRIMSON, glow=HOT, bowmat=DARKOAK, grip=CRIMSON); capm = M(gradient('#4f0e16', '#7a1820', '#ab2a2e', '#d4504a', '#f09080'), 'smooth', 1.3); cap(m, capm, M('#d9a890', 'plank'), size=13, h=3, spots='#f5d0b8')
    for at, s, b in (((4, 20, 1), 5, 'body'), ((-4.4, 17, 0), 4, 'body'), ((5.6, 18, 0), 4, 'arm_r'), ((-2, 8, -1.4), 3, 'leg_l'), ((2, 20.4, 2.6), 4, 'body')):
        toadstool(m, b, at, capm, MUSHSTEM, s, 0, '#f5d0b8', cap_h=1)
    vines(m, 'hi_head', CRIMSON, [(5.6, 31, 0, 90), (-5.6, 31, 1, 90), (2, 31, 5.8, 0)], 6, 2); shell(m, 'body', (-4, 12, -2), (8, 12, 4), CRIMSON, 3, 2.6, .35, .6, name='rot')


@mob('Crimson Angler', arm_l=70)
def _(m):
    drowned(m, M(gradient('#3a2a3a', '#553a48', '#744f58', '#966c6c'), 'skin'), BLOOD, None, eye=HOT, sleeve=6, face=TOOTH_FACE); lure = m.loose('lure', (0, 32, -2), 'hi_head', (5, 0, 8)); block(m, lure, (0, 31.6, -2), (1, 6, 1), CRIMSON, name='stalk', edge=0); block(m, lure, (0, 37, -5), (1, 1, 7), CRIMSON, name='stalk', edge=0); block(m, lure, (0, 33.6, -8), (3, 3, 3), M([RED_EYE, HOT, '#fff0d8'], 'smooth', 1.5), glow=15, name='lure', edge=0); block(m, lure, (0, 36, -8), (.6, 2, .6), CRIMSON, name='thread', edge=0)
    fin(m, 'hi_head', (0, 30, 0), CRIMSON, 7, 5, sweep=.8, axis='x', ray='#f0a090'); fin(m, 'body', (0, 12, 2), CRIMSON, 6, 11, sweep=.8, axis='x', ray='#f0a090'); net(m, 'body', (0, 23, 2.8), 9, 12)
    for k, s in ((1, 'r'), (-1, 'l')):
        fin(m, 'arm_' + s, (8 * k, 13, -2), CRIMSON, 5, 7, sweep=.8, axis='x', ray='#f0a090'); fin(m, 'hi_head', (4 * k, 25, 0), CRIMSON, 5, 5, sweep=.8, axis='x', rot=(0, 40 * k, 0), ray='#f0a090')


@mob('Moonblind Nomad')
def _(m):
    zombie(m, GORESKIN, M('#8f5f4a', 'cloth'), DARKRED, face='........\n' * 8, sleeve=10, hem=11, pale=True); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), M('#c9a68a', 'cloth'), 3, .6, .55, 0, name='turban'); b = box(m.rng, M('#e6d4c0', 'wrap'), 8, 3, 8); stamp(b.front, "........\n..r..r..\n..r..r..", dict(r='#a83038')); m.cube('hi_head', (-4, 27, -4), (8, 3, 8), b, inflate=.35, name='blindfold'); moon = sprite("..ooo.\n.oo...\noo....\noo....\n.oo...\n..ooo.", dict(o=RED_EYE)); m.plane('hi_head', (-3, 30, -5.1), (6, 6), moon, glow=12, name='moon'); coat(m, M('#8f5f4a', 'cloth'), 12, skirt=10, trim='#c73543'); mantle(m, BLOOD, 4, 1.8); block(m, 'arm_l', (-6, 11.6, -3), (1, 1, 22), DARKOAK, name='cane', edge=0)


@mob('Vein Runner')
def _(m):
    flesh = M(gradient('#4a1a20', '#6d262c', '#93363a', '#b9544f'), 'smooth', 1.3); spider(m, flesh, back=flesh, leg=M(gradient('#33131a', '#4c1c24', '#6b2a30', '#8a3c3e'), 'fur'), eye=HOT, eye2='#ffffff', knee=CRIMSON)
    for name, n in (('abdomen', 5), ('thorax', 2)):
        for c in [c for c in m.cubes if c.name == name]:
            before = c.box.side.copy(); cracks(m.rng, c.box, ('#ff7a5c', '#d43a3a'), n, 10); g = Box(*c.size); ch = (before != c.box.side).any(-1); g.side[ch] = c.box.side[ch]; m.cube(c.bone, c.at, c.size, g, inflate=.03, glow=9, name='vein')
    horns(m, REDBONE, M('#f2dccd', 'bone'), 'imp', y=5, spread=4); spikes(m, 'rear', REDBONE, [(0, 12.6, z, 22.5, 0) for z in (5, 8, 11, 14)], (1, 4, 1))


@mob('Shroud Weaver')
def _(m):
    spider(m, M(gradient('#1f0f18', '#331a26', '#4c2836', '#6b3c4a'), 'fur'), leg=M(gradient('#1a0d16', '#2e1822', '#472631'), 'fur'), eye=RED_EYE, eye2=HOT, knee=BLOOD); shroud = M(gradient('#8a6a6c', '#b08f8c', '#d4b8b0', '#f0ddd4'), 'web', .9); shell(m, 'rear', (-5, 5, 3), (10, 8, 12), shroud, 6, 2.6, .5, .5, holes=.3, name='shroud')
    for i, (x, z) in enumerate(((5.6, 6), (-5.6, 10), (5.6, 13))):
        n = m.loose(f'shroud{i}', (x, 10, z), 'rear', (4, 0, 9), phase=i * .3); card(m, n, (x, 11, z), hanging(m.rng, shroud, 7, 9, 2.4), 90, hang=True, name='shroud')
    wings(m, M(gradient('#4c1420', '#74202a', '#a3363a', '#c95a52'), 'web', 1), at=(0, 12.5, 4), w=13, h=14, shape='bat', beats=2); moth_wings(m, 22, 14, 2); block(m, 'rear', (0, 13, 9), (5, 4, 7), shroud, name='cocoon')


@mob('Leechheart Creeper')
def _(m):
    creeper(m, GORESKIN, feet=DARKRED, glow=HOT, eye='#1f0a10', face=WIDE_CREEPER, belly=CRIMSON); b = [c for c in m.cubes if c.name == 'torso'][0].box; stamp(b.front, ".kkkkk.\nkkdddkk\nkdddddk\nkdddddk\nkkdddkk\n.kkkkk.", dict(k='#2a0d12', d='#4a0f18'), 0, 2); h = 'heart'; m.bone(h, (0, 12.5, -2), 'body'); m.sway(h, (.14, .14, .14), 'scale', beats=4, walk=1); block(m, h, (0, 10.5, -2.4), (4, 4, 2), M(gradient('#8a1a24', '#c4303a', '#f0605a', '#ffb0a0'), 'smooth', 1.5), glow=10, name='heart')
    vines(m, 'body', CRIMSON, [(3.4, 15, -2.6, 0), (-3.4, 14, -2.6, 0), (4.5, 14, 0, 90), (-4.5, 12, 0, 90)], 7, 2); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), CRIMSON, 2, 2.4, .35, .6, name='drip')
    for x, z in ((-2, 0), (2, 1), (0, -2)):
        block(m, 'hi_head', (x, 25.6, z), (2, 2 + (x == 2), 2), CRIMSON, name='valve')


@mob('Red Moon Creeper')
def _(m):
    moon = M(gradient('#5a1a1e', '#83282a', '#ac403a', '#cf6450', '#eb9a78'), 'stone', 1.2); creeper(m, moon, feet=DARKRED, glow='#fff0d8', eye='#2a0c10', pupil=HOT); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), moon, 1, .5, .2, 0, name='crust')
    for c in m.cubes:
        if c.name in ('torso', 'head'):
            for v in (c.box.back, c.box.right, c.box.left, c.box.top):
                if v.shape[0] > 4 and v.shape[1] > 3: stamp(v, ".dd.\nd.ld\n.dd.", dict(d='#5a1a1e', l='#eb9a78'), int(m.rng.integers(0, max(1, v.shape[1] - 3))), int(m.rng.integers(0, v.shape[0] - 3)))
    glowm = M([RED_EYE, '#ff9a78', HOT], 'smooth'); halo(m, glowm, (0, 24, 5), 8, 2, True, 13, 8, gap=3, spin=0, name='crescent'); m.bones['crescent']['rot'] = (0, 0, 68)
    for i, at in enumerate(((7, 14, 2), (-7, 18, -1), (6, 22, -5))):
        n = f'rock{i}'; m.bone(n, at, 'body'); m.sway(n, (.6, 1.2, .6), 'position', beats=1 + i, phase=i * .3); block(m, n, at, (2, 2, 2), moon, rot=(0, 22.5, 0), name='rock')


@mob('Nightfall Creeper')
def _(m):
    creeper(m, M(gradient('#170b14', '#26121f', '#3a1c2d', '#54293c'), 'cloth'), feet=DARKRED, glow=RED_EYE, eye='#08040a', pupil=HOT); cloak = M(gradient('#2a0f18', '#421824', '#5f2430', '#803540'), 'cloth'); hood(m, cloak, 8, peak=True)
    for x, z, yaw, w in ((4.8, 0, 90, 8), (-4.8, 0, 90, 8), (0, 4, 0, 11)):
        n = m.loose(f'cloak{yaw}{x > 0}', (x, 18.4, z), 'body', (5, 0, 4)); card(m, n, (x, 18.4, z), hanging(m.rng, cloak, w, 15, 3), yaw, hang=True, name='cloak')
    block(m, 'body', (0, 16, -3), (2, 2, 1), GOLD, name='clasp')


@mob('Thornheart Creeper')
def _(m):
    stem = M(gradient('#2a1a18', '#402a22', '#5c3f2e', '#7d5a40'), 'bark'); creeper(m, stem, feet=DARKRED, glow=RED_EYE, eye='#1a0c0c', pupil=HOT, face=JACK_CREEPER); antlers(m, stem, CRIMSON, spread=2.8, reach=6, tines=3, y=7.2); spikes(m, 'body', REDBONE, [(4, 16, 0, 0, -45), (-4, 14, 1, 0, 45), (4, 10, -1, 0, -45), (-4, 8.6, -1, 0, 45), (2, 13, -2, -45, 0), (-2, 16, -2, -45, 0), (1, 9, 2, 45, 0), (-2, 13, 2, 45, 0)], (1, 3, 1))
    for at in ((0, 25.6, -2), (-2.6, 25.6, 2), (3, 25.4, 1.6)):
        rose(m, 'hi_head', at, '#c73543')
    rose(m, 'body', (2.4, 12, -2.8), '#d4474f'); vines(m, 'hi_head', M('#6b2a30', 'leaf'), [(4.6, 25, 0, 90), (-4.6, 25, 0, 90)], 7, 3)


# ------------------------------------------------------------ Eruption, tsunami, heat, cold, aurora, meteors, earthquake
CRUST = M(gradient('#1c1719', '#2c2426', '#403436', '#5a4849'), 'stone', 1.2); OBSIDIAN = M(gradient('#0d0a16', '#1a1428', '#2b2140', '#483867', '#7d64a8'), 'crystal', 1.2); LAVA = M(['#d9401a', '#ff7a22', '#ffb13d', '#ffe9a0'], 'flame', 1.5)


@mob('Lava Crust', reach=72)
def _(m):
    zombie(m, CRUST, CRUST, CRUST, face=GOLEM_FACE, glow='#ffe250', pupil='#fff8c8', sleeve=0, hem=0, collar=False, pale=False); lava_cracks(m, ['torso', 'arm', 'leg', 'head'], count=4, length=11); pauldrons(m, CRUST, (6, 5, 6), 20.6); cairn(m, 'hi_head', (0, 31.6, 0), [CRUST], ((9, 2, 8), (5, 2, 5)), .4); block(m, 'hi_head', (0, 35.4, 0), (3, 1, 3), LAVA, glow=15, name='vent', edge=0)
    for s, x in (('r', 6), ('l', -6)):
        block(m, 'arm_' + s, (x, 9, 0), (6, 6, 6), CRUST, name='fist'); block(m, 'arm_' + s, (x, 8.8, 0), (4, 1, 4), LAVA, glow=14, name='palm', edge=0)


@mob('Obsidian Caller')
def _(m):
    skeleton(m, OBSIDIAN, glow='#ffb13d', pupil='#fff0b8', bowmat=OBSIDIAN, grip=LAVA, eye='#05040a'); crystals(m, 'hi_head', (0, 31.4, 0), OBSIDIAN, 6, 8, 3); stray_rags(m, M(gradient('#2a1418', '#451e1e', '#6b2d24', '#a34028'), 'cloth')); pauldrons(m, OBSIDIAN, (4, 4, 5)); crystals(m, 'body', (0, 18, 1.4), LAVA.but(kind='crystal'), 3, 4, 1.4, glow=12, lean=(45, 0, 0)); halo(m, M(['#ff7a22', '#ffd35c'], 'smooth'), (0, 29, 5), 6, 1, True, 12, 8, gap=4, spin=1)


@mob('Magma Vent Creeper')
def _(m):
    creeper(m, CRUST, feet=BASALT, glow='#ffe250', eye='#ff7a22', pupil='#fffbd0'); lava_cracks(m, ['torso', 'foot', 'head'], count=5, length=10); horns(m, BASALT, LAVA, 'spire', y=4.6, spread=3.8); block(m, 'hi_head', (0, 25.8, 0), (7, 3, 7), BASALT, name='cone'); block(m, 'hi_head', (0, 28.6, 0), (5, 2, 5), BASALT, name='cone'); block(m, 'hi_head', (0, 29.9, 0), (3, 1, 3), LAVA, glow=15, name='vent', edge=0)
    for i in range(3):
        n = f'smoke{i}'; m.bone(n, (0, 31, 0), 'hi_head'); m.sway(n, (1, 1.6, 1), 'position', beats=2, phase=i * .33); block(m, n, ((-1, 1.2, 0)[i], 32 + i * 2.6, (0, .6, -.8)[i]), (3 - i % 2, 2, 3 - i % 2), M(gradient('#3b3538', '#5a5255', '#7d7476'), 'snow'), name='smoke')


WAVE = M(gradient('#123a63', '#1c5a86', '#2c85a8', '#54b8c6', '#a8e8e0'), 'smooth', 1.3); FOAM = M(gradient('#b5dfe0', '#d8f1ee', '#f2fbf8', '#ffffff'), 'snow')


@mob('Riptide Herald', reach=70)
def _(m):
    drowned(m, M('#4a9aa8'), WAVE, None, eye='#f7ffd6', sleeve=6); shell(m, 'body', (-4, 12, -2), (8, 12, 4), FOAM, 2, 1.8, .6, .5, name='foam'); finm = M(gradient('#1c6a86', '#2f9aa8', '#5fcfc9', '#c0f5e6'), 'smooth'); fin(m, 'hi_head', (0, 31.6, -3), finm, 10, 7, sweep=.9, axis='x', ray='#f7ffd6')
    for k, s in ((1, 'r'), (-1, 'l')):
        fin(m, 'arm_' + s, (8 * k, 13, -2), finm, 6, 9, sweep=.8, axis='x', ray='#f7ffd6'); fin(m, 'hi_head', (4 * k, 25, 1), finm, 7, 7, sweep=.9, axis='x', rot=(0, 35 * k, 0), ray='#f7ffd6')
    cape(m, WAVE, 16, jag=3.5); c = [c for c in m.cubes if c.name == 'cape'][0].box; c.back[:2] = FOAM.paint(m.rng, 2, 8)


@mob('Breakwater Ox', reach=74)
def _(m):
    drowned(m, M('#5c8a90'), M('#4a5a66', 'cloth'), KELP, eye='#f7ffd6', hem=10); stone = M('#7d8a8c', 'brick', 1.1, accent=M('#5f8a5a', 'moss'), density=.14); block(m, 'body', (0, 14, 0), (12, 10, 7), stone, name='breakwater'); pauldrons(m, stone, (6, 5, 6), 20.4); horns(m, HORN, BONE, 'ox', y=5.4, spread=4); block(m, 'hi_head', (0, 24, -5.4), (6, 3, 3), M('#8fb0b0', 'smooth'), name='muzzle'); barnacles(m, 'body', [(3, 16, -3.8), (-4, 20, -3.8), (0, 24, 2), (-3, 15, 3.8), (4, 21, 3.8)]); vines(m, 'body', KELP, [(5, 18, -3.8, 0), (-5, 16, -3.8, 0), (3, 18, 3.8, 0)], 7, 3)


@mob('Foam Crab')
def _(m):
    crab(m, M(gradient('#14486b', '#1f6f93', '#39a0b5', '#7cd3cf'), 'shell', 1.3), M('#3f8fa5', 'shell'), '#f7ffd6', claws=M('#f0705a', 'shell', 1.2))
    for at, s in (((-3, 12.4, 1), (7, 2, 6)), ((3, 12.4, 4), (6, 3, 5)), ((2, 12.4, -1.4), (5, 1, 4)), ((-1, 14.4, 2.6), (4, 2, 4))):
        block(m, 'rear', at, s, FOAM, name='foam')
    shell(m, 'rear', (-8, 6.5, -4), (16, 6, 12), FOAM, 1, 1.6, .3, .5, name='foam'); coral(m, 'rear', (5.4, 12.6, 5), 'fan', '#f0705a', 20)


@mob('Undertow Creeper')
def _(m):
    creeper(m, WAVE, feet=M('#1c4866', 'smooth'), glow='#f7ffd6', eye='#0b2238'); foam = FOAM; n = 'curl'; block(m, 'hi_head', (0, 25.6, 2), (9, 4, 5), WAVE, name='wave'); block(m, 'hi_head', (0, 29.2, 0), (9, 2, 6), WAVE, name='wave'); block(m, 'hi_head', (0, 28.4, -4), (9, 2, 3), foam, name='crest'); block(m, 'hi_head', (0, 30.8, 0), (8, 1, 5), foam, name='crest'); shell(m, 'body', (-4, 6, -2), (8, 12, 4), foam, 2, 2.4, .35, .5, up=True, top=False, name='foam'); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), foam, 1, 1.8, .3, .6, name='foam')
    for k in (1, -1):
        f = m.loose('fin' + ('r' if k > 0 else 'l'), (4 * k, 12, 0), 'body', (0, 14 * k, 0), beats=2); fin(m, f, (4 * k, 8, 0), M(gradient('#1c6a86', '#2f9aa8', '#5fcfc9'), 'smooth'), 7, 8, sweep=.9, axis='x', rot=(0, 50 * k, 0), ray='#c0f5e6')
    n = 'swirl'; m.bone(n, (0, 3, 0), 'root'); m.spin(n, 'y')
    for a in range(0, 360, 60):
        block(m, n, (0, 2 + (a // 60 % 3) * 1.6, -8), (5, 1, 1), foam if a % 120 else WAVE, rot=(0, round(a / 22.5) * 22.5, 0), origin=(0, 2, 0), name='swirl', edge=0)


SALTY = M(gradient('#cdb9ab', '#e2d3c7', '#f3e9e1', '#ffffff'), 'crystal')


@mob('Salt Harvester', arm_r=26)
def _(m):
    zombie(m, M('#c08a6a'), M('#d9c2a8', 'cloth'), M('#9a6a4c', 'cloth'), shoe=ROPE, sleeve=6, hem=8, glow='#fffff1'); brim(m, STRAW, M('#ae5033', 'cloth'), 15, (7, 2, 7), 6.6); b = block(m, 'body', (0, 13, 4.8), (10, 8, 6), WICKER, name='basket'); crystals(m, 'body', (0, 20.4, 5), SALTY, 6, 4, 2.6); straps(m, ROPE, cross=True); block(m, 'arm_r', (6, 11.6, -4), (1, 1, 14), OAK, name='rake', edge=0); block(m, 'arm_r', (6, 11, -12), (7, 2, 1), OAK, name='rake')
    for at, bone in (((4.6, 22.6, 0), 'body'), ((-2, 5, -2), 'leg_l')):
        crystals(m, bone, at, SALTY, 3, 2, 1, thick=1)


@mob('Fever Bearer', arm_l=32)
def _(m):
    hot = M(gradient('#7a2a1e', '#a83e28', '#d05f3a', '#ee8d5c', '#ffc59a'), 'skin', 1.1); zombie(m, hot, M('#8a4a34', 'cloth'), M('#5c3428', 'cloth'), glow='#fffff1', sleeve=3, hem=7, face=TOOTH_FACE); lantern(m, 'arm_l', (-6, 12, 0), COPPER, '#ffce59', 1, (4, 5, 4), 15); band = M('#e8dcc8', 'cloth'); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), band, 2, .5, .4, 0, name='compress'); steam = M(gradient('#e0cfc4', '#f2e6de', '#ffffff'), 'snow')
    for i in range(4):
        n = f'steam{i}'; m.bone(n, (0, 33, 0), 'hi_head'); m.sway(n, (.8, 1.4, .8), 'position', beats=2, phase=i * .25); block(m, n, ((-2.6, 2, 0, 3)[i], 33.4 + i * 1.5, (0, 1.6, -2, -1)[i]), (2, 2 - i % 2, 2), steam, name='steam')
    mantle(m, M('#8a4a34', 'cloth'), 3, 2); lava_cracks(m, ['arm'], ('#ffce59', '#ff8a3c'), 2, 7, 11)


@mob('Drought Creeper')
def _(m):
    clay = M(gradient('#8a5a38', '#ab774c', '#c99a68', '#e4bf90'), 'stone', .8); creeper(m, clay, feet=M('#8a4a30', 'stone'), glow='#ffce59', eye='#3a2015'); 
    for c in m.cubes:
        if c.name in ('torso', 'foot', 'head'):
            f = c.box.front.copy(); cracks(m.rng, c.box, ('#5a3520',), 7, 8)
            if c.name == 'head': c.box.front[1:] = f[1:]
    dead = M('#9a7a4c', 'bark'); tuft(m, 'hi_head', (-2, 25.8, 1), M('#c9a45c', 'fur'), 7, 5); antlers(m, dead, dead, spread=1.6, reach=5, tines=3, y=7.4); tuft(m, 'body', (3.6, 17, 2), M('#c9a45c', 'fur'), 4, 3); dust(m, 'root', (0, 1, 0), 7, 2, 4, M('#d9b07a', 'sand'))


@mob('Ice Needle')
def _(m):
    skeleton(m, M(gradient('#5a86bf', '#86aedb', '#b5d4f0', '#e2f2fd'), 'bone'), wear=M('#3b5d8c', 'cloth'), bowmat=DEEPICE, grip=SNOW); visor(m, ICE, '#f6fbff', 2.6, 12, M('#3b5d8c', 'cloth'), 3); P = [(0, 20, 2, 45, 0), (-2.5, 22, 2, 45, 22.5), (2.5, 22, 2, 45, -22.5), (-1.5, 16, 2, 45, 0), (1.5, 17.6, 2, 45, 0)]; spikes(m, 'body', DEEPICE, P, (1, 9, 1), glow=3)
    spikes(m, 'hi_head', ICE, [(x, 31.4, z, rx, rz) for x, z, rx, rz in ((0, 0, 0, 0), (-2.4, 1, 0, 22.5), (2.4, 1, 0, -22.5), (0, 3, 22.5, 0))], (1, 7, 1), glow=3); mantle(m, SNOW, 2, 1.5, .6); shell(m, 'body', (-4, 12, -2), (8, 12, 4), M('#3b5d8c', 'cloth'), 7, 2, .3, .4, name='tunic')


@mob('Drifting Snow', reach=64)
def _(m):
    zombie(m, SNOW, SNOW, SNOW, face=DEEP_FACE, eye='#3b5d8c', glow='#9dd4f7', pupil='#e6f8ff', sleeve=0, hem=0, collar=False, pale=False)
    for bone, at, size, n in (('hi_head', (-4, 24, -4), (8, 8, 8), 4), ('body', (-4, 12, -2), (8, 12, 4), 8), ('arm_r', (4, 12, -2), (4, 12, 4), 7), ('arm_l', (-8, 12, -2), (4, 12, 4), 7)):
        shell(m, bone, at, size, SNOW, n, 2, .6, .5, name='snow')
    for at, s in (((0, 30.8, 0), (10, 3, 10)), ((1, 33.6, 0), (6, 2, 6))): block(m, 'hi_head', at, s, SNOW, name='drift')
    block(m, 'root', (0, 0, 0), (13, 2, 11), SNOW, name='drift'); block(m, 'root', (1, 1.8, 0), (9, 2, 8), SNOW, name='drift'); pack(m, M('#4c6b96', 'cloth'), LEATHER, (8, 7, 4), 15, roll=M('#c34a3a', 'cloth')); n = m.loose('scarf', (-2, 24.4, -4.4), 'body', (8, 0, 4)); card(m, n, (-2, 24.4, -4.6), hanging(m.rng, M('#c34a3a', 'cloth'), 3, 8), 0, hang=True, name='scarf'); shell(m, 'body', (-4, 12, -2), (8, 12, 4), M('#c34a3a', 'cloth'), 2, .3, .9, 0, name='scarf')


@mob('Black Ice Creeper')
def _(m):
    black = M(gradient('#0f1626', '#1a263d', '#283a58', '#3f5a80', '#7fa8cf'), 'ice', 1.2); creeper(m, black, feet=DEEPICE, glow='#9dd4f7', eye='#05080f', pupil='#e6f8ff'); cairn(m, 'hi_head', (0, 25.6, 0), [black, DEEPICE], ((8, 3, 7), (5, 3, 5), (3, 3, 3)), .7); crystals(m, 'body', (3, 14, 1.6), black, 4, 5, 2, lean=(22.5, 0, 0)); crystals(m, 'body', (-3.4, 9, 1), DEEPICE, 3, 4, 1.6, lean=(0, 0, 45), glow=4); snowcap(m, 1, .35); icicles(m, 'hi_head', ICE, [(-3.6, 18.2, -3.6, 3), (3.4, 18.2, -3.4, 5), (3.8, 18.2, 2, 3)])


AUR = M(gradient('#1f7a78', '#37e0a5', '#8af5cf', '#ffaafa', '#b07af0'), 'cloth', 1.4)


@mob('Ribbon Dancer')
def _(m):
    skeleton(m, M(gradient('#5a7f92', '#86a9b5', '#b5d3d6', '#e2f5f2'), 'bone'), glow='#37e0a5', pupil='#e0fff2', bowmat=AUR, grip=SNOW); stray_rags(m, M('#214665', 'cloth'))
    for i, (x, z, yaw, l) in enumerate(((4.4, 1, 70, 20), (-4.4, 1, 110, 20), (2, 3, 10, 22), (-2, 3, -10, 22))):
        n = m.loose(f'ribbon{i}', (x, 23, z), 'body', (12, 8, 12), beats=1 + i % 2, phase=i * .25, walk=2); card(m, n, (x, 23.4, z), AUR.paint(m.rng, l, 3), yaw, hang=True, glow=10, name='ribbon', rot=(18 if z > 1 else 0, yaw, 14 * (1 if x > 0 else -1)))
    halo(m, AUR, (0, 34, 0), 5, 1, False, 13, 8, spin=1); wings(m, AUR, at=(0, 22, 2.6), w=12, h=14, shape='moth', amp=16, y_rot=26, beats=1, glow=9); mantle(m, SNOW, 2, 1.4, .6)


@mob('Polar Surveyor')
def _(m):
    zombie(m, FROSTSKIN, M('#214665', 'cloth'), M('#1b3450', 'cloth'), shoe=DARKLEATHER, sleeve=10, glow='#37e0a5'); hood(m, M('#214665', 'cloth'), 8); ring = drape(m.rng, FURTRIM_, 8, 8, 2, 8, 0, 0); ring.front[1:7, 1:7] = 0; ring.back[:] = 0; m.cube('hi_head', (-4, 24, -5.2), (8, 8, 2), ring, inflate=.75, name='ruff'); coat(m, M('#214665', 'cloth'), 12, skirt=8, trim='#37e0a5', opening=False); halo(m, AUR, (0, 29, 5.6), 8, 1, True, 12, 8, gap=3, spin=0); m.bones['halo']['rot'] = (0, 0, 22.5); pack(m, M('#35607a', 'cloth'), LEATHER, (8, 8, 4), 13); block(m, 'arm_l', (-6, 9.6, 0), (4, 2, 4), BRASS, name='compass'); m.plane('arm_l', (-8, 9.55, -2), (4, 4), sprite(".gg.\ngrwg\ngwwg\n.gg.", dict(g='#b98d3e', r='#37e0a5', w='#f2fff9')), axis='y', glow=10, name='dial')


FURTRIM_ = M('#e9e2d4', 'fur')


@mob('Prism Creeper')
def _(m):
    prism = M(gradient('#1f5a72', '#2f9a9a', '#5fe0b5', '#c8a5f5', '#ffc5fb'), 'ice', 1.5); creeper(m, prism, feet=M('#214665', 'crystal'), glow='#ffffff', eye='#0c2236', pupil='#e0fff2'); antlers(m, AUR.but(kind='crystal'), AUR.but(kind='crystal'), spread=2.8, reach=7, tines=3, y=7.2)
    for c in [c for c in m.cubes if c.name in ('beam', 'tine')]: c.glow = 10
    crystals(m, 'body', (3.4, 13, 0), prism, 4, 5, 1.8, glow=7, lean=(0, 0, -45)); crystals(m, 'body', (-3.4, 15, 0), prism, 4, 5, 1.8, glow=7, lean=(0, 0, 45))
    for i, (x, yaw) in enumerate(((4.6, 90), (-4.6, 90))):
        n = m.loose(f'ribbon{i}', (x, 25, 0), 'hi_head', (8, 0, 10), phase=i * .4); card(m, n, (x, 25, 0), AUR.paint(m.rng, 14, 3), yaw, hang=True, glow=10, name='ribbon')


METEOR = M(gradient('#231c33', '#352b4a', '#4d4166', '#6e6189', '#9688b0'), 'stone', 1.2); STARFIRE = M(gradient('#e0701c', '#ffa53a', '#ffd67a', '#fffbe0'), 'flame')


@mob('Comet Tail')
def _(m):
    spider(m, METEOR, back=METEOR, leg=M('#3e345a', 'fur'), eye='#ffbd4c', eye2='#fff3c8', knee=M('#b380cf', 'crystal')); ice = M(gradient('#6a4fa8', '#9a7ad6', '#c9b0f2', '#f0e6ff'), 'crystal'); crystals(m, 'rear', (0, 12.6, 7), ice, 6, 7, 3.4, glow=9); lava_cracks(m, ['abdomen'], ('#ffd67a', '#ff8a3c'), 4, 9)
    for i, (x, y) in enumerate(((-3, 10), (0, 12), (3, 10), (-1.5, 7.6), (1.5, 7.6))):
        n = m.loose(f'tail{i}', (x, y, 15), 'rear', (0, 10, 0), beats=2, phase=i * .2); m.plane(n, (x, y - 1.5, 15), (12 - abs(i - 1) * 2, 3), tailstreak(m, 12 - abs(i - 1) * 2), axis='x', glow=12, name='comet')


def tailstreak(m, w):
    img = STARFIRE.paint(m.rng, 3, w, True)
    for i in range(w):  # x axis cards run back to front
        f = (w - 1 - i) / w
        if f > .75: img[(0, 2), i] = 0
        elif f > .4: img[0 if i % 2 else 2, i] = 0
        if m.rng.random() < f * .3: img[:, i] = 0
    return img


@mob('Falling Star')
def _(m):
    skeleton(m, M(gradient('#6a5a86', '#8f80a8', '#b8abc9', '#e2d9ea'), 'bone'), wear=M('#3e345a', 'cloth'), bowmat=STARFIRE, grip=METEOR); visor(m, GOLD, '#ffbd4c', 2.6, 14, M('#3e345a', 'cloth'), 3); star = sprite("...y...\n...y...\n..ywy..\nyywwwyy\n..ywy..\n...y...\n...y...", dict(y='#ffbd4c', w='#fffbe0')); card(m, 'hi_head', (0, 32, 0), star, 0, cross=True, glow=15, name='star'); cape(m, M(gradient('#241c3a', '#3a2e5a', '#5a4785', '#b380cf', '#ffbd4c'), 'strata', 1.2), 18, jag=3.5); mantle(m, M('#3e345a', 'cloth'), 4, 2)
    for c in m.cubes:
        if c.name in ('cape', 'mantle'): speckle(m.rng, c.box.side, ['#fffbe0', '#ffbd4c'], .04)


@mob('Crater Creeper')
def _(m):
    creeper(m, METEOR, feet=M('#2a2138', 'stone'), glow='#ffbd4c', eye='#120e1c', pupil='#fff3c8'); b = box(m.rng, METEOR, 12, 4, 12); b.top[3:9, 3:9] = [*rgb('#1a1428').astype(int), 255]; b.top[4:8, 4:8] = STARFIRE.paint(m.rng, 4, 4); m.cube('hi_head', (-6, 25.6, -6), (12, 4, 12), b, name='crater'); m.plane('hi_head', (-2, 29.65, -2), (4, 4), STARFIRE.paint(m.rng, 4, 4), axis='y', glow=15, name='core'); lava_cracks(m, ['torso', 'foot'], ('#ffd67a', '#ff8a3c'), 4, 9); iron = M('#b9aecb', 'metal')
    for i, at in enumerate(((7, 12, 1), (-7, 17, -2), (-6, 8, 4))):
        n = f'rock{i}'; m.bone(n, at, 'body'); m.sway(n, (.8, 1.4, .8), 'position', beats=1 + i % 2, phase=i * .3); block(m, n, at, (3, 3, 3) if i == 0 else (2, 2, 2), METEOR, rot=(0, 22.5, 0), name='rock')


RUBBLE = M('#8a7560', 'stone', 1.2); EARTH = M('#6a4c36', 'moss')


@mob('Fault Walker', reach=72)
def _(m):
    zombie(m, M('#94806a'), RUBBLE, EARTH, glow='#ffb941', sleeve=5, hem=8, face=GOLEM_FACE); horns(m, RUBBLE, M('#b29770', 'stone'), 'spire', y=5, spread=3.8); lava_cracks(m, ['torso', 'leg'], ('#ffb941', '#c96a1c'), 3, 12, 12); pauldrons(m, RUBBLE, (6, 4, 6)); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), EARTH, 1.4, 1.2, .35, .3, name='soil'); tuft(m, 'hi_head', (0, 32, 1), GRASS, 8, 4, 10)
    for i, at in enumerate(((7.6, 5, 3), (-8, 8, -1), (6, 11, 6))):
        n = f'rock{i}'; m.bone(n, at, 'root'); m.sway(n, (.5, 1.5, .5), 'position', beats=1, phase=i * .33); block(m, n, at, (3, 2, 3), RUBBLE, rot=(0, 22.5 * i, 0), name='rock')


@mob('Rubble Hauler')
def _(m):
    spider(m, M('#6b5846', 'fur'), back=EARTH, leg=M('#57463a', 'fur'), eye='#ffb941', eye2='#fff0c0', knee=RUBBLE); brick = M('#9a5a44', 'brick', 1.1); plank = HULL
    for at, s, mat, r in (((0, 12.6, 9), (11, 2, 12), plank, 0), ((-2.4, 14.6, 6), (5, 4, 5), brick, 22.5), ((2.6, 14.6, 10), (5, 5, 5), STONE, -22.5), ((-2, 14.6, 12), (4, 3, 4), RUBBLE, 0), ((.4, 18.6, 8.6), (4, 2, 4), brick, 0)):
        block(m, 'rear', at, s, mat, rot=(0, r, 0), name='load')
    block(m, 'rear', (3.4, 16, 4.6), (1, 9, 1), plank, rot=(0, 0, -22.5), name='beam', edge=0); tuft(m, 'rear', (-3, 17.4, 13), GRASS, 5, 3)
    for z in (5, 13): m.cube('rear', (-5, 5, z), (10, 8, 1), box(m.rng, ROPE, 10, 8, 1), inflate=.4, name='rope')


@mob('Aftershock Creeper')
def _(m):
    creeper(m, EARTH, feet=RUBBLE, glow='#ffb941', eye='#1c130d', legs=RUBBLE); b = [c for c in m.cubes if c.name == 'torso'][0]; m.cubes.remove(b); glowm = M(['#d9761c', '#ffb941', '#fff0c0'], 'smooth')
    for i, (y, h, dx) in enumerate(((6, 3, 0), (9.6, 3, 1.2), (13.2, 4, -1))):
        block(m, 'body', (dx, y, 0), (9, h, 6), EARTH if i % 2 else RUBBLE, name='stratum')
    block(m, 'body', (0, 7, 0), (6, 10, 3), glowm, glow=13, name='fault', edge=0); shell(m, 'hi_head', (-4, 18, -4), (8, 8, 8), GRASS, 1.4, 1.4, .35, .5, name='turf'); tuft(m, 'hi_head', (2, 26, 0), GRASS, 6, 4); block(m, 'hi_head', (-2, 25.6, 1), (3, 3, 3), RUBBLE, rot=(0, 22.5, 0), name='rock')
    for i, at in enumerate(((7, 9, 2), (-7, 13, 0), (6.4, 15, -3))):
        n = f'rock{i}'; m.bone(n, at, 'body'); m.sway(n, (.6, 1.4, .6), 'position', beats=2, phase=i * .33); block(m, n, at, (2, 2, 2), RUBBLE, name='rock')


# ------------------------------------------------------------ Difficulty and swarm extras
VOIDCLOTH = M(gradient('#151026', '#241a40', '#382a60', '#54428a', '#736ca4'), 'cloth'); VIOLET = M(['#9a5cf0', '#e77cff', '#ffd8ff'], 'smooth')


@mob('SkeletalMinion')
def _(m):
    skeleton(m, M('#c4bda8', 'bone'), wear=VOIDCLOTH, glow='#e77cff', bowmat=DARKOAK); bandages(m, M('#9a8f80', 'wrap'), holes=.66, head=False); chestplate(m, DARKIRON, 5); shell(m, 'hi_head', (-4, 24, -4), (8, 8, 8), DARKIRON, 3, .2, .5, 0, name='helm'); block(m, 'hi_head', (0, 28, -4.8), (2, 4, 1), DARKIRON, name='nasal'); belt(m, DARKLEATHER, '#736ca4')


@mob('InfernalArcher')
def _(m):
    skeleton(m, M(gradient('#2a1a1e', '#452a2c', '#6a3f38', '#94604c'), 'bone'), wear=M('#5a1f1c', 'cloth'), glow='#ffb13d', pupil='#fff0b8', bowmat=LAVA, grip=DARKIRON); horns(m, DARKHORN, LAVA, 'spire', y=5, spread=3.6); lava_cracks(m, ['skull'], count=2, length=6); pauldrons(m, DARKIRON, (4, 3, 5), spike=LAVA); fire = LAVA
    for i, (x, a) in enumerate(((-1.6, 20), (1.6, 70))):
        n = m.loose(f'flame{i}', (x, 32, 1), 'hi_head', (8, 0, 8), beats=3, phase=i * .4); card(m, n, (x, 31.6, 1), rising(m.rng, fire, 5, 7, 2.2), a, cross=True, glow=15, name='flame')
    chestplate(m, DARKIRON, 7, emblem="o..o\n.oo.", colors=dict(o='#ff7a22')); tail(m, M('#5a1f1c', 'cloth'), 10, jag=3)


@mob('VoidStalker')
def _(m):
    zombie(m, M(gradient('#15101f', '#221a33', '#342850', '#4c3c72'), 'skin'), VOIDCLOTH, VOIDCLOTH, face=DEEP_FACE, glow='#e77cff', pupil='#ffffff', eye='#07050d', sleeve=9, hem=11); hood(m, VOIDCLOTH, 8, 1.6, peak=True); mantle(m, VOIDCLOTH, 6, 3); cape(m, VOIDCLOTH, 18, jag=4); tail(m, VOIDCLOTH, 11, jag=3.5)
    for i, at in enumerate(((7, 20, 3), (-7, 14, 3), (6, 8, -4), (-6, 26, 4))):
        n = f'mote{i}'; m.bone(n, at, 'root'); m.sway(n, (1, 2, 1), 'position', beats=1 + i % 2, phase=i * .27); block(m, n, at, (1, 1, 1) if i % 2 else (2, 2, 2), VIOLET, glow=14, name='mote', edge=0)


@mob('SwarmWraith', cycle=.8)
def _(m):
    zombie(m, M(gradient('#4a4a72', '#65659a', '#8a8abf', '#b9b9e0'), 'skin'), VOIDCLOTH, VOIDCLOTH, face=TOOTH_FACE, eye='#0d0a18', glow='#e77cff', sleeve=4, hem=8, jag=3); wings(m, M(gradient('#1f1838', '#33285a', '#54428a', '#8a6cc4'), 'cloth'), at=(0, 22, 2.4), w=13, h=15, shape='bat', amp=20, y_rot=26, beats=3); shell(m, 'body', (-4, 12, -2), (8, 12, 4), VOIDCLOTH, 8, 3.5, .4, .6, name='rags'); horns(m, M('#54428a', 'bone'), VIOLET, 'imp', y=4.8, spread=4)
