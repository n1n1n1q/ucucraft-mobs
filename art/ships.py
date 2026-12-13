"""Pirate ships for the field guide: the raiding drawing, the prize built from blocks, and the crew on their posts.

Every tile is painted here. Nothing is sampled from Minecraft's own textures."""
import base64
import io
import math
import re
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools')]
from paint import mix, rgb, shift
from ship_sheet import COLORS, FLEET, SHIPS, blocks, lines

JAVA = ROOT / 'src/main/java/net/ucucraft/mobs/pirate'
# How a captain of each class fights, read off Raid.java and Fleet.java.
SHIP = dict(
    cutter=('Black Sail Cutter', 'Cuts across your bow and boards at once. Hunts alone or in threes, and runs when a third of the hull is left'),
    sloop=('Black Sail Sloop', 'Trades broadsides, then grapples and boards after three volleys'),
    lugger=("Smuggler's Lugger", 'Runs from you and drops powder charges in its wake. Catch it before it is gone'),
    ketch=('Bomb Ketch', 'Stays far off and lobs mortar shells. The landing spot is marked first. Never boards'),
    brig=("Captain Blacktide's Brig", 'Heavier broadsides and a captain at the helm. Boards after three volleys'),
    xebec=('Hunter Xebec', 'Blows a horn, lights its ram and charges in a straight line. Turn to make it miss'),
    wraith=('Drowned Ship', 'Rises out of the sea with a drowned crew and boards after one volley. Sails only at night, in storms or in fog'),
    galleon=("Blacktide's Galleon", 'Two gun decks that fire one after the other. Boards after five volleys'))
GLOW = ('lantern', 'froglight', 'sea_lantern')


# ---------------------------------------------------------------- tiles
def base_color(name):
    return rgb(next((c for k, c in COLORS.items() if k in name), 'a0a0a0'))


def speckle(c, rng, amount=.035, steps=4, cell=(1, 1)):
    tones = [shift(c, d) for d in np.linspace(-amount, amount, steps)]
    grid = rng.integers(0, steps, (16 // cell[0] + 1, 16 // cell[1] + 1)).repeat(cell[0], 0).repeat(cell[1], 1)[:16, :16]
    return np.array(tones)[grid]


def opaque(img):
    return np.dstack([img, np.full((16, 16), 255.)])


def planks(c, rng):
    img = np.zeros((16, 16, 3))
    for row in range(4):
        tone = shift(c, rng.uniform(-.018, .018))
        y = row * 4
        img[y:y+4] = tone
        for _ in range(5):
            x, w = rng.integers(0, 14), rng.integers(3, 8)
            img[y + rng.integers(0, 3), x:x+w] = shift(tone, rng.choice([-.035, .03]))
        img[y, :] = np.where(rng.random((16, 1)) < .7, shift(tone, .035), img[y, :])
        img[y+3, :] = shift(tone, -.1)
        joint = (3, 11, 6, 14)[row]
        img[y:y+3, joint] = shift(tone, -.075)
    return opaque(img)


def stripped(c, rng):
    img = np.zeros((16, 16, 3))
    for x in range(16):
        tone = shift(c, (0, .02, -.02, .03, 0, -.035, .01, .025, -.015, 0, .03, -.03, .01, 0, .02, -.025)[x])
        img[:, x] = tone
        for _ in range(2):
            y, h = rng.integers(0, 13), rng.integers(2, 6)
            img[y:y+h, x] = shift(tone, rng.choice([-.03, .025]))
    return opaque(img)


def bark(c, rng):
    img = np.zeros((16, 16, 3))
    for x in range(16):
        tone = shift(c, (.02, .05, -.06, .03, .0, .04, -.07, .02, .05, .01, -.06, .04, .02, -.05, .03, -.02)[x])
        img[:, x] = tone
        for _ in range(3):
            y, h = rng.integers(0, 14), rng.integers(1, 5)
            img[y:y+h, x] = shift(tone, rng.choice([-.05, .035]))
    return opaque(img)


def rings(c, rng):
    y, x = np.mgrid[:16, :16]
    d = np.maximum(abs(x - 7.5), abs(y - 7.5)).astype(int)
    tones = [shift(c, v) for v in (-.03, .05, -.02, .045, -.03, .04, .01, -.14)]
    return opaque(np.array(tones)[d])


def cloth(c, rng):
    img = speckle(c, rng, .022, 4, (2, 2))
    y, x = np.mgrid[:16, :16]
    img = np.where(((x + y * 3) % 5 == 0)[..., None], np.clip(img * 1.045, 0, 255), img)
    return opaque(np.where(((x * 2 + y) % 7 == 0)[..., None], img * .95, img))


def smooth(c, rng):
    return opaque(speckle(c, rng, .012, 3, (2, 2)))


def slab_stone(c, rng):
    img = speckle(c, rng, .025, 4)
    img[0], img[:, 0] = shift(c, .07), shift(c, .05)
    img[15], img[:, 15] = shift(c, -.09), shift(c, -.07)
    return opaque(img)


def rough(c, rng):
    return opaque((speckle(c, rng, .07, 5, (2, 2)) + speckle(c, rng, .05, 4)) / 2)


def metal(c, rng):
    img = np.zeros((16, 16, 3))
    for y in range(16):
        img[y] = shift(c, .05 - .012 * (y % 8))
    img[0], img[:, 0], img[15], img[:, 15] = shift(c, .1), shift(c, .07), shift(c, -.12), shift(c, -.1)
    for k in range(5):
        img[4+k, 9-k] = shift(c, .12)
    return opaque(img)


def lamp(c, rng):
    img = speckle(shift(c, .03), rng, .035, 4, (2, 2))
    y, x = np.mgrid[:16, :16]
    edge = np.maximum(abs(x - 7.5), abs(y - 7.5)) > 7
    return opaque(np.where(edge[..., None], shift(c, -.12), img))


def glass(c, rng):
    img = np.zeros((16, 16, 4))
    y, x = np.mgrid[:16, :16]
    edge = np.maximum(abs(x - 7.5), abs(y - 7.5)) > 7
    img[edge] = [*shift(c, -.06), 255]
    img[(x + y) % 2 == 0] = [*c, 255]
    for k in range(4):
        img[3+k, 6-k] = [*shift(c, .16), 255]
    return img


def stamp(rows, key, ground=None):
    img = np.zeros((16, 16, 4))
    if ground is not None:
        img[...] = ground
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in key:
                img[y, x] = [*rgb(key[ch]), 255]
    return img


SKULL = ('................ ................ ......####...... ....########.... ...##########... ...##########... ...##..##..##... '
         '...##..##..##... ...#####.####... ....###..###.... .....######..... ..#...####...#.. ..##.#....#.##.. ....##.##.##.... ......####...... ................').split()
WHEEL = ('................ .......##....... ..#....##....#.. ...#.######.#... ....##.##.##.... ...##..##..##... ...#.#.##.#.#... .######oo######. '
         '.######oo######. ...#.#.##.#.#... ...##..##..##... ....##.##.##.... ...#.######.#... ..#....##....#.. .......##....... ................').split()


def tile(name, face):
    """Pixels for one named face. Grain runs up the tile, "turn" lays it on its side."""
    turn = face.endswith('~')
    face = face.rstrip('~')
    rng = np.random.default_rng(zlib.crc32(f'{name}/{face}'.encode()))
    c = base_color(name)
    if name == 'jolly_roger':
        img = cloth(rgb('211f25'), rng)
        mark = stamp(SKULL, {'#': 'eeeae4'})
        img = np.where(mark[..., 3:] > 0, mark, img)
    elif name == 'player_head':
        img = np.where((w := stamp(WHEEL, {'#': '7a4f2a', 'o': 'f4bd28'}))[..., 3:] > 0, w, opaque(speckle(rgb('3a2415'), rng, .02)))
    elif name == 'skeleton_skull':
        img = opaque(speckle(c, rng, .03, 4, (2, 2)))
        if face == 'front':
            img[6:10, 3:7] = img[6:10, 9:13] = [*rgb('2b2724'), 255]
            img[10:12, 7:9] = [*rgb('57504a'), 255]
            img[13, 3:13:2] = [*rgb('57504a'), 255]
    elif name == 'chest':
        img = planks(c, rng)
        img[0] = img[15] = img[:, 0] = img[:, 15] = [*shift(c, -.2), 255]
        if face != 'end':
            img[6] = [*shift(c, -.22), 255]
        if face == 'front':
            img[5:9, 7:9] = [*rgb('c6c4c3'), 255]
    elif name == 'barrel':
        img = np.swapaxes(planks(c, rng), 0, 1)
        if face == 'end':
            img[:] = planks(shift(c, .03), rng)
            img[0] = img[15] = img[:, 0] = img[:, 15] = [*shift(c, -.14), 255]
            img[6:10, 6:10] = [*shift(c, -.2), 255]
        else:
            img[2:4] = img[12:14] = [*rgb('6f6a66'), 255]
    elif name == 'tnt':
        img = opaque(speckle(c, rng, .04, 4, (16, 2)))
        if face != 'end':
            img[5:11] = [*rgb('e9e4dc'), 255]
            for x in (2, 3, 4, 7, 9, 12, 13, 14):
                img[7:9, x] = [*rgb('2b2724'), 255]
    elif name == 'ladder':
        img = np.zeros((16, 16, 4))
        img[:, 2:4] = img[:, 12:14] = [*rgb('8a6233'), 255]
        for y in (2, 6, 10, 14):
            img[y, 1:15] = [*rgb('a87a45'), 255]
            img[min(15, y+1), 1:15] = [*rgb('6b4a26'), 255]
    elif name in ('lantern', 'soul_lantern'):
        img = np.zeros((16, 16, 4))
        img[...] = [*rgb('3a3f4a'), 255]
        img[4:13, 3:13] = [*c, 255]
        img[6:11, 5:11] = [*shift(c, .14), 255]
    elif name == 'cauldron':
        img = slab_stone(c, rng)
        if face == 'end':
            img[2:14, 2:14] = [*rgb('17161a'), 255]
    elif 'glass' in name:
        img = glass(c, rng)
    elif any(k in name for k in GLOW):
        img = lamp(c, rng)
    elif 'log' in name or 'stem' in name or name in ('basalt', 'polished_basalt', 'bone_block', 'hay_block'):
        wood = rings if face == 'end' else stripped if 'stripped' in name or 'bone' in name else bark
        img = wood(shift(c, .05) if face == 'end' and 'stripped' not in name else c, rng)
    elif any(k in name for k in ('planks', 'stairs', 'slab', 'fence', 'trapdoor')):
        img = planks(c, rng)
    elif 'wool' in name:
        img = cloth(c, rng)
    elif 'concrete' in name or 'terracotta' in name or 'smooth' in name or name == 'calcite':
        img = smooth(c, rng)
    elif name in ('gold_block', 'iron_block'):
        img = metal(c, rng)
    elif any(k in name for k in ('coral', 'moss', 'kelp', 'coal', 'sand')):
        img = rough(c, rng)
    else:
        img = slab_stone(c, rng)
    return np.rot90(img).copy() if turn else img


class Sheet:
    """Only the tiles one ship uses, in a square atlas. A one pixel border keeps neighbours from bleeding in at an edge."""
    def __init__(self):
        self.at, self.tiles = {}, []

    def spot(self, name, face):
        key = name, face
        if key not in self.at:
            self.at[key] = len(self.tiles)
            self.tiles.append(tile(name, face))
        return self.at[key]

    def finish(self, cubes):
        wide = math.ceil(math.sqrt(len(self.tiles)))
        img = np.zeros((wide * 18, wide * 18, 4), np.uint8)
        for i, t in enumerate(self.tiles):
            y, x = divmod(i, wide)
            img[y*18:y*18+18, x*18:x*18+18] = np.pad(np.clip(t, 0, 255), ((1, 1), (1, 1), (0, 0)), 'edge')
        for cube in cubes:
            for f, uv in enumerate(cube[7]):
                if uv:
                    n, *part = uv
                    y, x = divmod(n, wide)
                    cube[7][f] = [tidy(v + (x, y)[i % 2] * 18 + 1) for i, v in enumerate(part)]
        out = io.BytesIO()
        Image.fromarray(img).quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(out, 'PNG', optimize=True)
        return base64.b64encode(out.getvalue()).decode()


def tidy(v):
    v = round(float(v), 2)
    return int(v) if v == int(v) else v


# ---------------------------------------------------------------- shapes
def state(text):
    name, _, rest = text.partition('[')
    return name, dict(p.split('=') for p in rest.rstrip(']').split(',') if p)


def shape(name, s):
    """Boxes inside one block, in sixteenths, and the face that shows the front."""
    if 'slab' in name:
        return [((0, 8, 0), (16, 16, 16)) if s.get('type') == 'top' else ((0, 0, 0), (16, 8, 16))]
    if 'stairs' in name:
        top = s.get('half') == 'top'
        step = dict(north=((0, 0), (16, 8)), south=((0, 8), (16, 16)), west=((0, 0), (8, 16)), east=((8, 0), (16, 16)))[s.get('facing', 'north')]
        a, b = (0, 8) if top else (8, 16)
        return [((0, 8 if top else 0, 0), (16, 16 if top else 8, 16)), ((step[0][0], a, step[0][1]), (step[1][0], b, step[1][1]))]
    if 'fence' in name:
        arms = dict(north=((7, 0), (9, 6)), south=((7, 10), (9, 16)), west=((0, 7), (6, 9)), east=((10, 7), (16, 9)))
        return [((6, 0, 6), (10, 16, 10))] + [((a[0], y, a[1]), (b[0], y + 3, b[1])) for side, (a, b) in arms.items()
                                              if s.get(side) == 'true' for y in (6, 12)]
    if 'wall' in name:
        return [((4, 0, 4), (12, 16, 12))]
    if 'trapdoor' in name:
        if s.get('open') == 'true':
            return [dict(south=((0, 0, 0), (16, 16, 3)), north=((0, 0, 13), (16, 16, 16)), east=((0, 0, 0), (3, 16, 16)),
                         west=((13, 0, 0), (16, 16, 16)))[s.get('facing', 'north')]]
        return [((0, 13, 0), (16, 16, 16)) if s.get('half') == 'top' else ((0, 0, 0), (16, 3, 16))]
    if name == 'ladder':
        return [dict(north=((0, 0, 14.5), (16, 16, 15)), south=((0, 0, 1), (16, 16, 1.5)), east=((1, 0, 0), (1.5, 16, 16)),
                     west=((14.5, 0, 0), (15, 16, 16)))[s.get('facing', 'north')]]
    if name in ('lantern', 'soul_lantern'):
        return [((5, 0, 5), (11, 7, 11)), ((6, 7, 6), (10, 9, 10))]
    if name in ('player_head', 'skeleton_skull'):
        return [((4, 0, 4), (12, 8, 12))]
    if name == 'chest':
        return [((1, 0, 1), (15, 14, 15))]
    return [((0, 0, 0), (16, 16, 16))]


# north, south, east, west, up, down, as the page expects them
SIDES = ('north', 'south', 'east', 'west', 'up', 'down')
AXIS = dict(north='z', south='z', east='x', west='x', up='y', down='y')


def faces(sheet, name, s, a, b, skip=()):
    out = []
    (x1, y1, z1), (x2, y2, z2) = a, b
    whole = name in ('lantern', 'soul_lantern', 'player_head', 'skeleton_skull', 'chest')
    for side in SIDES:
        if side in skip:
            out.append(0)
            continue
        kind = 'side'
        if 'axis' in s or 'log' in name or 'stem' in name:
            axis = s.get('axis', 'y')
            if AXIS[side] == axis:
                kind = 'end'
            # Grain follows the trunk. Only a trunk lying along x or z seen from its flank needs a turned tile.
            elif axis == 'x' or axis == 'z' and side in ('east', 'west'):
                kind = 'side~'
        elif name in ('barrel', 'chest', 'cauldron', 'tnt') and side in ('up', 'down'):
            kind = 'end'
        elif name in ('chest', 'skeleton_skull') and side == s.get('facing', 'south'):
            kind = 'front'
        uv = [0, 0, 16, 16] if whole else dict(
            north=[16-x2, 16-y2, 16-x1, 16-y1], south=[x1, 16-y2, x2, 16-y1], west=[z1, 16-y2, z2, 16-y1],
            east=[16-z2, 16-y2, 16-z1, 16-y1], up=[x1, z1, x2, z2], down=[x1, 16-z2, x2, 16-z1])[side]
        out.append([sheet.spot(name, kind), *uv])
    return out


def put(cubes, sheet, text, centre, size, turn=(0, 0, 0), glow=False, skip=()):
    """One block stretched to `size` blocks around `centre`, the way a block display draws it."""
    name, s = state(text)
    size, centre = np.array(size, float), np.array(centre, float) * 16
    shine = 15 if glow or any(k in name for k in GLOW) else 0
    for a, b in shape(name, s):
        lo, hi = (np.array(a) - 8) * size + centre, (np.array(b) - 8) * size + centre
        cubes.append([0, [tidy(v) for v in lo], [tidy(v) for v in hi], 0, [tidy(v) for v in centre], [tidy(v) for v in turn], shine,
                      faces(sheet, name, s, a, b, skip)])


def mirror(text):
    return text.replace('=east', '=#').replace('=west', '=east').replace('=#', '=west')


def raider(path):
    """The same reading as Blueprint.java."""
    cubes, sheet, posts, guns, hull = [], Sheet(), [], 0, None
    for op, *a in lines(path):
        for side in ((1, -1) if op.startswith('m') else (1,)):
            cmd = op.removeprefix('m')
            glow = a[-1] == 'glow'
            if cmd == 'hull':
                hull = [float(v) for v in a]
            elif cmd == 'box':
                x, y, z, w, h, l = map(float, a[:6])
                put(cubes, sheet, a[6] if side > 0 else mirror(a[6]), (x*side, y + h/2, z), (w, h, l), glow=glow)
            elif cmd == 'board':
                x, y, z, u, v, t, w, h = map(float, a[:8])
                dx, dy, dz = (u - x) * side, v - y, t - z
                length = math.sqrt(dx*dx + dy*dy + dz*dz)
                put(cubes, sheet, a[8] if side > 0 else mirror(a[8]), ((x + u)/2*side, (y + v)/2, (z + t)/2), (w, h, length),
                    (-math.degrees(math.asin(dy / length)), math.degrees(math.atan2(dx, dz)), 0), glow)
            elif cmd == 'tile':
                x, z, u, v, y, h, w, l = map(float, a[:8])
                nx, nz = int((u-x)/w + .5), int((v-z)/l + .5)
                w, l = (u-x)/nx, (v-z)/nz
                for i in range(nx):
                    for j in range(nz):
                        put(cubes, sheet, a[9] if len(a) > 9 and (i + j) % 2 else a[8], (x + (i+.5)*w, y + h/2, z + (j+.5)*l), (w, h, l))
            elif cmd == 'item':
                x, y, z, s, yaw = map(float, a[:5])
                put(cubes, sheet, a[5], (x, y, z), (.5*s, s, .04), (0, yaw, 0), glow)
            elif cmd == 'gun':
                guns += 1
            elif cmd == 'post':
                posts.append((a[0], *map(float, a[1:])))
            elif cmd == 'coffer':
                x, y, z = map(float, a)
                put(cubes, sheet, 'chest[facing=south]', (x, y + .5, z), (1, 1, 1))
    return cubes, sheet.finish(cubes), posts, guns, hull


def prize(path):
    cells, marks = blocks(path)
    for role, (x, y, z, facing) in marks.items():
        cells[x, y, z] = f"{'player_head' if role == 'wheel' else 'chest'}[facing={facing}]"
    solid = {at for at, text in cells.items() if text != '~' and shape(*state(text)) == [((0, 0, 0), (16, 16, 16))] and 'glass' not in text}
    near = dict(north=(0, 0, -1), south=(0, 0, 1), east=(1, 0, 0), west=(-1, 0, 0), up=(0, 1, 0), down=(0, -1, 0))
    cubes, sheet, count = [], Sheet(), 0
    for (x, y, z), text in cells.items():
        if text == '~':
            continue
        count += 1
        hidden = [side for side, (i, j, k) in near.items() if (x, y, z) in solid and (x+i, y+j, z+k) in solid]
        if len(hidden) < 6:
            put(cubes, sheet, text, (x, y + .5, z), (1, 1, 1), skip=hidden)
    used = [c for c, t in cells.items() if t != '~']
    size = [max(c[i] for c in used) - min(c[i] for c in used) + 1 for i in range(3)]
    return cubes, sheet.finish(cubes), count, size


# ---------------------------------------------------------------- crew and figures
def classes():
    """Kind.java and Hand.java are the only place these figures are written."""
    roles = dict(re.findall(r'(\w+)\("(\w+)", (?:true|false)\)', (JAVA / 'Hand.java').read_text()))
    out = {}
    for name, args in re.findall(r'^    ([A-Z]+)\((\d+, .*?)\)[,;]$', (JAVA / 'Kind.java').read_text(), re.M):
        a = [v.strip() for v in args.split(',')]
        out[name.lower()] = dict(hull=int(a[0]), speed=float(a[1]), leader=roles[a[9]], deck=[roles[r] for r in a[10:]])
    fleets = {}
    for ships in re.findall(r'new Line\("\w+", \d+, ([A-Z, ]+)\)', (JAVA / 'Fleet.java').read_text()):
        line = ships.lower().split(', ')
        for kind in set(line):
            fleets.setdefault(kind, []).append(line)
    return out, fleets


def crew(kind, posts, figures):
    """Same stations as Pirates.crew. Gunners face their gun, the rest look about."""
    drowned, deck, out = kind == 'wraith', 0, []
    for role, x, y, z in posts:
        turn = (math.sin(x * 12.9 + z * 4.1) * 70)
        if role == 'helm':
            slug, turn = figures['leader'], 0
        elif role == 'gunner':
            slug, turn = 'bilge_keeper' if drowned else 'sooty_gunner', 90 if x > 0 else -90
        elif role == 'nest':
            slug = 'siltmask_diver' if drowned else 'crowsnest_marksman'
        elif role == 'hermit':
            slug, turn = 'keelhauled' if drowned else 'broadside_hermit', 0
        elif role == 'deck':
            slug = figures['deck'][deck % len(figures['deck'])]
            deck += 1
        else:
            continue
        out.append(['sea_' + slug, tidy(x * 16), tidy(y * 16), tidy(z * 16), tidy(turn)])
    return out


def entries(live=('sloop', 'brig')):
    figures, fleets = classes()
    names = dict(cutter='cutter', sloop='sloop', lugger='lugger', ketch='ketch', brig='brig', xebec='xebec', wraith='drowned ship', galleon='galleon')
    out = []
    for kind in FLEET:
        cubes, png, posts, guns, (beam, length, _) = raider(SHIPS / f'{kind}.txt')
        built, skin, count, size = prize(SHIPS / f'{kind}.blocks')
        lines_ = sorted(fleets[kind], key=len)
        sails = ['alone' if len(l) == 1 else 'with ' + ' and '.join(
            (lambda n, k: f"{['another' if k == kind else 'a', 'two other' if k == kind else 'two'][n-1]} {names[k]}{'s' if n > 1 else ''}")(others.count(k), k)
            for k in dict.fromkeys(others)) for l in lines_ for others in [[*l[:l.index(kind)], *l[l.index(kind)+1:]]]]
        out.append(dict(id=f'ship_{kind}', kind=kind, name=SHIP[kind][0], pool='Pirate Fleet', place='Pirate ship', base='ship', trait=SHIP[kind][1],
                        light=0, build='', span=[1, 1], moves=[], new=int(kind not in live), bones=[[[0, 0, 0], [0, 180, 0], -1]], cubes=cubes, clips={}, png=png,
                        size=[round(length * 2), round(beam * 2)], guns=guns, hull=figures[kind]['hull'], speed=figures[kind]['speed'],
                        fleet=sails, crew=crew(kind, posts, figures[kind]),
                        prize=dict(cubes=built, png=skin, count=count, size=size)))
    return out


if __name__ == '__main__':
    for e in entries():
        print(e['name'], len(e['cubes']), 'shapes', e['prize']['count'], 'blocks', e['size'], e['guns'], 'guns', e['hull'], len(e['crew']), e['fleet'], len(e['png']), len(e['prize']['png']))
