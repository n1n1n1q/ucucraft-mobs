"""Flat 16x16 pixel sprites for the Items plugin's original items, in the vanilla manner.

Rose gold (alloy, ingot, four armour icons and both worn layers), the blacksmith hammer, the lockpick,
shimmer and its bucket, and the five Enderstone ore blocks. Shapes are drawn as masks and shaded the same
way vanilla items are: light from the top left, a dark outline, a highlight on the lit corner.

    python art/items.py <ucucraft-items>/src/main/resources/pack     (writes these along with the 3D items)
    python art/sprites.py <out-dir>                                   (previews at 8x, for checking)
"""
import io
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

NS = 'ucucraft'


def hexes(*cs):
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in cs]


# Ramps: outline, dark, mid, light, highlight.
RAMPS = {
    'rose': hexes('#4e2326', '#9b5450', '#c97c72', '#e9a998', '#fcd9c8'),
    'rose_top': hexes('#4e2326', '#c97c72', '#e9a998', '#f6c3b2', '#fde6da'),
    'rose_end': hexes('#4e2326', '#7e3f3c', '#9b5450', '#b8665f', '#cf857a'),
    'iron': hexes('#25262b', '#575b64', '#8a8f99', '#bcc1c9', '#eceff3'),
    'steel': hexes('#1f2530', '#4b5566', '#7b8799', '#aeb9c8', '#e3e9f1'),
    'wood': hexes('#2a1a0e', '#4d3217', '#6c4a24', '#8a6533', '#a8823f'),
    'leather': hexes('#24130c', '#4a2617', '#6b3a22', '#8a5131', '#a86c44'),
    'brass': hexes('#3d2a0c', '#8a6420', '#b98a2c', '#dcb24a', '#f6dc86'),
    'gold': hexes('#4a3208', '#b07a12', '#e4ab22', '#f8d24a', '#fff2a0'),
    'copper': hexes('#3e1a0c', '#9a4a26', '#c46a3a', '#e08f5a', '#f6bb8a'),
    'raw_iron': hexes('#3a2a22', '#8a6a58', '#b8957e', '#d6b9a2', '#efdcc8'),
    'diamond': hexes('#0c3a3a', '#1f8a86', '#3fc9c0', '#8df0e6', '#e6fffb'),
    'redstone': hexes('#3a0608', '#8e1418', '#c8252a', '#ee4a40', '#ff9a86'),
    'coal': hexes('#0b0b0e', '#1d1d22', '#2e2e35', '#44444d', '#5f5f6a'),
    'iron_ore': hexes('#3b2518', '#8f6448', '#c09474', '#e0bc9c', '#f7e2cc'),
    'gold_ore': hexes('#4a3208', '#b07a12', '#e4ab22', '#f8d24a', '#fff2a0'),
    'end': hexes('#8c8b58', '#b9b97c', '#d4d596', '#e3e5aa', '#eff1c4'),
}


class Sprite:
    def __init__(self, w=16, h=16):
        self.w, self.h = w, h
        self.mat = np.full((h, w), '', dtype=object)     # material per pixel
        self.fixed = {}                                   # (x, y) -> rgb drawn over the shading

    def put(self, x, y, mat):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.mat[y, x] = mat

    def rect(self, x, y, w, h, mat):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, mat)

    def grid(self, rows, legend, at=(0, 0)):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in legend:
                    self.put(at[0] + x, at[1] + y, legend[ch])

    def line(self, x0, y0, x1, y1, mat):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            self.put(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), mat)

    def dot(self, x, y, rgb):
        self.fixed[(x, y)] = rgb

    def render(self, outline=True, noise=None, seed=0):
        rng = np.random.default_rng(seed)
        img = np.zeros((self.h, self.w, 4), np.uint8)
        inside = lambda x, y, m: 0 <= x < self.w and 0 <= y < self.h and self.mat[y, x] == m
        for y in range(self.h):
            for x in range(self.w):
                m = self.mat[y, x]
                if not m:
                    continue
                ramp = RAMPS[m]
                up, left = inside(x, y - 1, m), inside(x - 1, y, m)
                down, right = inside(x, y + 1, m), inside(x + 1, y, m)
                if not up and not left:
                    shade = 4
                elif not up or not left:
                    shade = 3
                elif not down and not right:
                    shade = 1
                elif not down or not right:
                    shade = 1 if not down else 2
                else:
                    shade = 2
                if noise and m in noise and shade == 2 and rng.random() < noise[m]:
                    shade = 3 if rng.random() < .5 else 1
                img[y, x] = (*ramp[shade], 255)
        if outline:
            out = img.copy()
            for y in range(self.h):
                for x in range(self.w):
                    if self.mat[y, x]:
                        continue
                    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < self.w and 0 <= yy < self.h and self.mat[yy, xx]:
                            out[y, x] = (*RAMPS[self.mat[yy, xx]][0], 255)
                            break
            img = out
        for (x, y), rgb in self.fixed.items():
            img[y, x] = (*rgb[:3], rgb[3] if len(rgb) > 3 else 255)
        return img


# ------------------------------------------------------------------ items

def blacksmith_hammer():
    s = Sprite()
    s.line(2, 13, 9, 6, 'wood')                       # handle, bottom left up into the head
    s.line(3, 13, 9, 7, 'wood')
    for x, y in ((1, 13), (2, 13), (2, 14), (3, 14), (3, 12), (4, 12)):
        s.put(x, y, 'leather')                        # wrapped grip
    # The head: a block across the handle's end, its long side running the other diagonal.
    cx, cy = 10, 5
    for y in range(16):
        for x in range(16):
            u, v = (x - cx) + (y - cy), (x - cx) - (y - cy)
            if abs(u) <= 6 and -2 <= v <= 3:
                s.put(x, y, 'iron')
    img = s.render(seed=1)
    for x, y in ((14, 6), (13, 7), (6, 1), (5, 2)):    # struck faces, worn bright
        if img[y, x, 3]:
            img[y, x] = (*RAMPS['iron'][4], 255)
    return img


def lockpick():
    s = Sprite()
    s.line(3, 12, 11, 4, 'steel')                     # the pick
    s.put(12, 4, 'steel'); s.put(12, 3, 'steel')      # its hooked tip
    s.put(13, 3, 'steel')
    s.rect(1, 12, 3, 3, 'brass'); s.put(2, 11, 'brass'); s.put(4, 13, 'brass')   # grip
    s.line(6, 13, 12, 13, 'steel')                    # tension wrench lying under it
    s.put(12, 12, 'steel')
    img = s.render(seed=2)
    img[13, 2] = (*RAMPS['brass'][0], 255)            # the grip's eye
    return img


def rose_gold_alloy():
    s = Sprite()
    s.grid(['....####....',
            '..########..',
            '.##########.',
            '.###########',
            '############',
            '.##########.',
            '..########..',
            '...#####....'], {'#': 'rose'}, at=(2, 4))
    img = s.render(noise={'rose': .35}, seed=3)
    # Unmixed specks of the three raw metals.
    for (x, y), m in {(5, 6): 'gold', (9, 7): 'copper', (6, 9): 'raw_iron', (11, 9): 'gold', (8, 10): 'copper',
                      (4, 8): 'raw_iron', (10, 5): 'raw_iron', (7, 7): 'gold'}.items():
        img[y, x] = (*RAMPS[m][3], 255)
        if y + 1 < 16 and img[y + 1, x, 3]:
            img[y + 1, x] = (*RAMPS[m][1], 255)
    return img


def rose_gold_ingot():
    s = Sprite()
    s.grid(['....tttttttt..',
            '...tttttttttt.',
            '..tttttttttte.',
            '.ffffffffffee.',
            '.ffffffffffe..',
            '.fffffffffe...'], {'t': 'rose_top', 'f': 'rose', 'e': 'rose_end'}, at=(1, 5))
    return s.render(seed=4)


def rose_gold_helmet():
    s = Sprite()
    s.grid(['...########...',
            '..##########..',
            '.############.',
            '.############.',
            '.###......###.',
            '.###......###.',
            '.##........##.'], {'#': 'rose'}, at=(1, 3))
    return s.render(seed=5)


def rose_gold_chestplate():
    s = Sprite()
    s.grid(['###.......###.',
            '####.....####.',
            '#############.',
            '#############.',
            '.###########..',
            '..#########...',
            '..#########...',
            '..#########...',
            '..#########...',
            '..#########...',
            '...#######....'], {'#': 'rose'}, at=(1, 2))
    img = s.render(seed=6)
    for y in range(6, 12):                            # the breastplate's ridge
        img[y, 7] = (*RAMPS['rose'][3], 255)
    return img


def rose_gold_leggings():
    s = Sprite()
    s.grid(['###########',
            '###########',
            '####...####',
            '###.....###',
            '###.....###',
            '###.....###',
            '###.....###',
            '###.....###',
            '###.....###',
            '###.....###'], {'#': 'rose'}, at=(2, 2))
    img = s.render(seed=7)
    for x in range(3, 12):                            # the belt
        img[3, x] = (*RAMPS['rose'][1], 255)
    return img


def rose_gold_boots():
    s = Sprite()
    s.grid(['####....####.',
            '####....####.',
            '####....####.',
            '####....####.',
            '#####...#####',
            '#####...#####'], {'#': 'rose'}, at=(1, 6))
    return s.render(seed=8)


def shimmer_colour(x, y, t=0.):
    """Pink, lilac and pale blue, banded on a diagonal, like oil on water."""
    stops = hexes('#f6b6e6', '#c9a4f6', '#9ec2fb', '#b4f0f2', '#f6b6e6')
    v = ((x * .9 + y * .55) / 7 + t) % 1 * 4
    i = int(v); f = v - i
    a, b = np.array(stops[i]), np.array(stops[i + 1])
    return tuple(int(c) for c in a + (b - a) * f)


def shimmer():
    s = Sprite()
    s.grid(['.....#.....',
            '....###....',
            '...#####...',
            '..#######..',
            '.#########.',
            '.#########.',
            '.#########.',
            '..#######..',
            '...#####...'], {'#': 'rose'}, at=(2, 4))
    img = np.zeros((16, 16, 4), np.uint8)
    mask = s.mat == 'rose'
    outline = hexes('#5b3a8a')[0]
    for y in range(16):
        for x in range(16):
            if mask[y, x]:
                c = np.array(shimmer_colour(x, y), float)
                if not (y > 0 and mask[y - 1, x]) or not (x > 0 and mask[y, x - 1]):
                    c = c + (255 - c) * .35
                elif not (y < 15 and mask[y + 1, x]) or not (x < 15 and mask[y, x + 1]):
                    c = c * .78
                img[y, x] = (*c.astype(int), 255)
            elif any(0 <= x + dx < 16 and 0 <= y + dy < 16 and mask[y + dy, x + dx]
                     for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1))):
                img[y, x] = (*outline, 255)
    for x, y in ((5, 8), (6, 9), (5, 9)):             # glint
        img[y, x] = (255, 255, 255, 255)
    for x, y in ((12, 3), (13, 6), (3, 5)):           # loose sparkles
        img[y, x] = (255, 244, 252, 255)
    return img


def shimmer_bucket():
    s = Sprite()
    s.grid(['..##########..',
            '.############.',
            '.############.',
            '..##########..',
            '..##########..',
            '...########...',
            '...########...',
            '....######....'], {'#': 'iron'}, at=(1, 6))
    s.line(2, 6, 4, 3, 'iron'); s.line(13, 6, 11, 3, 'iron'); s.line(5, 2, 10, 2, 'iron')   # handle
    img = s.render(seed=9)
    for x in range(3, 13):                            # the shimmer's surface in the bucket's mouth
        for y in (7, 8):
            if 3 <= x <= 12 and not (y == 8 and x in (3, 12)):
                img[y, x] = (*shimmer_colour(x, y), 255)
    img[7, 5] = (255, 255, 255, 255)
    return img


# ------------------------------------------------------------------ blocks

def end_stone(seed):
    """End-stone-like ground: pale and pitted, its own pattern."""
    rng = np.random.default_rng(seed)
    ramp = RAMPS['end']
    img = np.zeros((16, 16, 4), np.uint8)
    img[..., :3] = ramp[2]; img[..., 3] = 255
    for _ in range(26):                               # pits: a dark pixel with a lit rim under it
        x, y = rng.integers(0, 16, 2)
        img[y, x, :3] = ramp[1]
        img[(y + 1) % 16, x, :3] = ramp[3]
        if rng.random() < .4:
            img[y, (x + 1) % 16, :3] = ramp[1]
    for _ in range(18):
        x, y = rng.integers(0, 16, 2)
        img[y, x, :3] = ramp[3 if rng.random() < .6 else 4]
    for _ in range(6):
        x, y = rng.integers(0, 16, 2)
        img[y, x, :3] = ramp[0]
    return img


CLUSTERS = {   # mineral -> list of (x, y, shape) for its veins
    'diamond': [(2, 2, 'gem'), (9, 1, 'gem'), (5, 7, 'gem'), (11, 8, 'gem'), (2, 12, 'gem'), (9, 12, 'gem')],
    'gold': [(1, 2, 'nugget'), (8, 2, 'nugget'), (4, 7, 'nugget'), (11, 7, 'nugget'), (2, 12, 'nugget'), (9, 12, 'nugget')],
    'iron': [(2, 1, 'nugget'), (9, 3, 'nugget'), (4, 8, 'nugget'), (12, 9, 'nugget'), (1, 12, 'nugget'), (8, 12, 'nugget')],
    'redstone': [(1, 1, 'dust'), (9, 2, 'dust'), (5, 6, 'dust'), (12, 8, 'dust'), (2, 11, 'dust'), (9, 12, 'dust')],
    'coal': [(2, 2, 'lump'), (10, 1, 'lump'), (5, 7, 'lump'), (12, 8, 'lump'), (1, 12, 'lump'), (8, 12, 'lump')],
}
SHAPES = {
    'gem': ['.#.', '###', '.#.'],
    'nugget': ['##.', '###', '.##'],
    'dust': ['#.#', '.##', '#.#'],
    'lump': ['###', '###', '.#.'],
}
MINERAL_RAMP = {'diamond': 'diamond', 'gold': 'gold_ore', 'iron': 'iron_ore', 'redstone': 'redstone', 'coal': 'coal'}


def enderstone_ore(mineral):
    img = end_stone(zlib.crc32(mineral.encode()))
    s = Sprite()
    for x, y, shape in CLUSTERS[mineral]:
        s.grid(SHAPES[shape], {'#': MINERAL_RAMP[mineral]}, at=(x, y))
    ore = s.render(seed=zlib.crc32(mineral.encode()))
    lit = ore[..., 3] > 0
    img[lit] = ore[lit]
    return img


# ------------------------------------------------------------------ worn armour (64x32 layers)

def plate(img, x, y, w, h, ramp='rose', rivets=()):
    r = RAMPS[ramp]
    img[y:y + h, x:x + w] = (*r[2], 255)
    img[y, x:x + w] = (*r[3], 255)
    img[y:y + h, x] = (*r[3], 255)
    img[y + h - 1, x:x + w] = (*r[1], 255)
    img[y:y + h, x + w - 1] = (*r[1], 255)
    img[y, x] = (*r[4], 255)
    for rx, ry in rivets:
        img[y + ry, x + rx] = (*r[4], 255)


def box(img, u, v, w, h, d, faces, rows=None, ramp='rose'):
    """Paint a Minecraft box's UV unwrap at (u, v): w x h x d. rows limits the side faces to a band (top, bottom)."""
    top, bottom = rows or (0, h)
    sides = {'right': (u, v + d, d), 'front': (u + d, v + d, w), 'left': (u + d + w, v + d, d), 'back': (u + d + w + d, v + d, w)}
    for name, (x, y, ww) in sides.items():
        if name in faces:
            plate(img, x, y + top, ww, bottom - top, ramp)
    if 'top' in faces:
        plate(img, u + d, v, w, d, ramp)
    if 'bottom' in faces:
        plate(img, u + d + w, v, w, d, ramp)


def armour_layer():
    img = np.zeros((32, 64, 4), np.uint8)
    r = RAMPS['rose']
    # Helmet: the head box, the face left open.
    box(img, 0, 0, 8, 8, 8, ('top', 'right', 'left', 'back', 'front'))
    img[8 + 3:8 + 8, 8 + 1:8 + 7] = 0                  # face opening
    img[8 + 2, 8 + 1:8 + 7] = (*r[1], 255)            # brow band
    img[8 + 3:8 + 8, 8 + 7] = (*r[1], 255)           # cheek guards
    img[8 + 3:8 + 8, 8] = (*r[3], 255)
    img[8 + 1, 8 + 3:8 + 5] = (*r[4], 255)            # crest glint
    img[8 + 2, 0:8] = (*r[1], 255)                    # the brow band runs round the sides and back
    img[8 + 2, 16:32] = (*r[1], 255)
    img[8 + 3, 0:8] = (*r[3], 255)
    img[8 + 3, 16:32] = (*r[3], 255)
    img[0:8, 8 + 3:8 + 5] = (*r[3], 255)              # a ridge over the crown
    img[8:16, 24 + 3:24 + 5] = (*r[3], 255)
    # Chestplate: body and the arms' shoulders.
    box(img, 16, 16, 8, 12, 4, ('top', 'right', 'front', 'left', 'back'), rows=(0, 11))
    for y in range(20 + 2, 20 + 9):
        img[y, 20 + 3:20 + 5] = (*r[3], 255)          # breastplate ridge
    img[20 + 1, 20 + 1:20 + 7] = (*r[1], 255)         # collar
    img[20 + 10, 20:20 + 8] = (*r[1], 255)            # hem
    box(img, 40, 16, 4, 12, 4, ('top', 'right', 'front', 'left', 'back'), rows=(0, 5))
    # Boots: the bottom of each leg.
    box(img, 0, 16, 4, 12, 4, ('bottom', 'right', 'front', 'left', 'back'), rows=(8, 12))
    for x in range(0, 16):
        img[20 + 8, x] = (*r[3], 255)                 # cuff
    return img


def leggings_layer():
    img = np.zeros((32, 64, 4), np.uint8)
    r = RAMPS['rose']
    box(img, 16, 16, 8, 12, 4, ('right', 'front', 'left', 'back'), rows=(8, 12))   # the waist
    img[20 + 8, 16:40] = (*r[1], 255)                 # belt
    img[20 + 9, 20 + 3:20 + 5] = (*r[4], 255)         # buckle
    box(img, 0, 16, 4, 12, 4, ('right', 'front', 'left', 'back'), rows=(0, 9))
    for x in range(0, 16):
        img[20 + 4, x] = (*r[1], 255)                 # knee plates
        img[20 + 5, x] = (*r[3], 255)
    return img


# ------------------------------------------------------------------ export

ICONS = {
    'blacksmith_hammer': (blacksmith_hammer, 'handheld'),
    'lockpick': (lockpick, 'handheld'),
    'rose_gold_alloy': (rose_gold_alloy, 'generated'),
    'rose_gold_ingot': (rose_gold_ingot, 'generated'),
    'rose_gold_helmet': (rose_gold_helmet, 'generated'),
    'rose_gold_chestplate': (rose_gold_chestplate, 'generated'),
    'rose_gold_leggings': (rose_gold_leggings, 'generated'),
    'rose_gold_boots': (rose_gold_boots, 'generated'),
    'shimmer': (shimmer, 'generated'),
    'shimmer_bucket': (shimmer_bucket, 'generated'),
}
MINERALS = ('diamond', 'gold', 'iron', 'redstone', 'coal')


def png(array):
    buf = io.BytesIO()
    Image.fromarray(np.asarray(array, np.uint8), 'RGBA').save(buf, 'PNG', optimize=True)
    return buf.getvalue()


def images():
    """Pack path (under assets/ucucraft/textures/) -> RGBA array."""
    out = {f'item/{id}.png': fn() for id, (fn, _) in ICONS.items()}
    out.update({f'block/enderstone_{m}_ore.png': enderstone_ore(m) for m in MINERALS})
    out['entity/equipment/humanoid/rose_gold.png'] = armour_layer()
    out['entity/equipment/humanoid_leggings/rose_gold.png'] = leggings_layer()
    return out


def export(write):
    """Writes the sprites and their flat item models through items.export's write(rel, data)."""
    for rel, img in images().items():
        write('textures/' + rel, png(img))
    for id, (_, parent) in ICONS.items():
        write(f'models/item/{id}.json', {'parent': f'minecraft:item/{parent}', 'textures': {'layer0': f'{NS}:item/{id}'}})
        write(f'items/{id}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{id}'}})


def preview(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    imgs = images()
    icons = [v for k, v in imgs.items() if not k.startswith('entity/')]
    sheet = Image.new('RGBA', (len(icons) * 136, 136), (58, 58, 68, 255))
    for i, img in enumerate(icons):
        sheet.alpha_composite(Image.fromarray(img, 'RGBA').resize((128, 128), Image.NEAREST), (136 * i + 4, 4))
    sheet.save(out / 'sprites.png')
    layers = Image.new('RGBA', (64 * 8, 64 * 8 + 8), (58, 58, 68, 255))
    for i, k in enumerate(('entity/equipment/humanoid/rose_gold.png', 'entity/equipment/humanoid_leggings/rose_gold.png')):
        layers.alpha_composite(Image.fromarray(imgs[k], 'RGBA').resize((512, 256), Image.NEAREST), (0, i * 264))
    layers.save(out / 'layers.png')


if __name__ == '__main__':
    preview(sys.argv[1])
