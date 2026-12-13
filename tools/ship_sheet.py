"""Review a fleet or individual .txt and .blocks files. Run with --help for views."""
import argparse
import math
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SHIPS = Path(__file__).resolve().parents[1] / 'src/main/resources/ships'
FLEET = 'cutter sloop lugger ketch brig xebec wraith galleon'.split()
COLORS = dict(dark_oak_log='392718', stripped_dark_oak='50331e', dark_oak='493020',
              spruce_log='4a3421', stripped_spruce='80603c', spruce='80603f', stripped_oak='c89c58',
              oak_log='695033', oak='ad8852', jungle='ae744e', birch='ddca8a', pale_oak='e1ded2',
              mangrove='89372d', acacia='b75b37', cherry='e5b4aa', warped='23716a', crimson='6c324c',
              blackstone='322e39', black='211f25', deepslate='45454b', iron='c6c4c3', gold='ffd243',
              dark_prismarine='345c50', prismarine='6cae9f', kelp='55682a', moss='708536',
              tube_coral='384acf', horn_coral='e3c437', fire_coral='b5372c', brain_coral='d86b9d',
              bubble_coral='ab39a5', sea_lantern='ceffed', soul_lantern='39e8ff', lantern='ffbd43',
              ochre='ffea99', barrel='805a33', chest='d89032', bone='e4debe', skeleton='d1cec7',
              cauldron='38343c', tnt='df4433', player_head='edb428', hay='d5ae3f', mud='574e50',
              sand='e4d5a3', calcite='dedad8', dried_kelp='3a4528', coal='262525', basalt='514f56',
              white='eeeae4', light_gray='aaa9a1', gray='45484c', brown='78492b', red='b32a26',
              blue='373797', cyan='198f96', light_blue='42b6df', lime='81c71f', yellow='f4bd28',
              orange='e77117', green='596f1f', pink='ee94ad', purple='8129ac', bamboo='c3ad52')
POSTS = dict(helm='#ffb12b', deck='#fff5cd', gunner='#ff5147', hermit='#b880ff',
             nest='#93da43', mortar='#f270bc', coffer='#01f3ff')


def lines(path):
    for line in path.read_text().splitlines():
        if line.strip() and not line.lstrip().startswith('#'):
            yield line.split()


def blocks(path):
    cells, marks, keys = {}, {}, {}
    for op, *a in lines(path):
        if op == 'size':
            width, length = map(int, a)
        elif op == 'key':
            keys[a[0]] = a[1]
        elif op in ('wheel', 'chest'):
            marks[op] = (*map(int, a[:3]), a[3])
        elif op == 'layer':
            y, z = int(a[0]), length // 2
        else:
            assert len(op) == width and not a and z >= -length // 2 + 1
            for i, char in enumerate(op):
                if char != '.':
                    cells[i - width // 2, y, z] = '~' if char == '~' else keys[char]
            z -= 1
    return cells, marks


def model(path):
    parts, solids, posts = [], [], []

    def box(name, x, y, z, w, h, l):
        parts.append((name, np.array([x, y + h / 2, z]), np.diag([w, h, l])))

    if path.suffix == '.blocks':
        cells, marks = blocks(path)
        for role, (x, y, z, _) in marks.items():
            cells[x, y, z] = 'player_head' if role == 'wheel' else 'chest'
            posts.append(('helm' if role == 'wheel' else 'coffer', x, y, z))
        for (x, y, z), name in cells.items():
            if name == '~':
                continue
            if '_slab' in name or '_stairs' in name:
                top = 'top' in name
                box(name, x, y + .5 * top, z, 1, .5, 1)
                if '_stairs' in name:
                    dx, dz = ('east' in name) - ('west' in name), ('south' in name) - ('north' in name)
                    box(name, x + dx / 4, y + .5 * (not top), z + dz / 4, 1 - .5*abs(dx), .5, 1 - .5*abs(dz))
            elif '_fence' in name:
                box(name, x, y, z, .3, 1, .3)
                for axis, dx, dz in [('north', 0, -1), ('south', 0, 1), ('west', -1, 0), ('east', 1, 0)]:
                    if axis + '=true' in name:
                        box(name, x + dx/4, y+.45, z + dz/4, .13+.37*abs(dx), .4, .13+.37*abs(dz))
            elif '_trapdoor' in name:
                box(name, x, y + .81 * ('top' in name), z, 1, .19, 1)
            elif name in ('lantern', 'soul_lantern', 'player_head'):
                box(name, x, y, z, .55, .65, .55)
            else:
                box(name, x, y, z, 1, 1, 1)
        return parts, solids, posts

    for op, *a in lines(path):
        for side in ([1, -1] if op.startswith('m') else [1]):
            cmd = op.removeprefix('m')
            if cmd in ('box', 'solid'):
                x, y, z, w = map(float, a[:4])
                if cmd == 'solid':
                    solids.append((x*side, y, z, w))
                else:
                    box(a[6], x*side, y, z, w, float(a[4]), float(a[5]))
            elif cmd == 'board':
                x, y, z, u, v, t, w, h = map(float, a[:8])
                start, end = np.array([x*side, y, z]), np.array([u*side, v, t])
                d = end - start
                yaw = math.atan2(d[0], d[2])
                right = np.array([math.cos(yaw), 0, -math.sin(yaw)])
                up = np.cross(d / np.linalg.norm(d), right)
                parts.append((a[8], (start + end)/2, np.array([w*right, h*up, d])))
            elif cmd == 'tile':
                x, z, u, v, y, h, w, l = map(float, a[:8])
                nx, nz = int((u-x)/w+.5), int((v-z)/l+.5)
                w, l = (u-x)/nx, (v-z)/nz
                for i, j in product(range(nx), range(nz)):
                    box(a[8+(i+j) % (len(a)-8)], x+(i+.5)*w, y, z+(j+.5)*l, w, h, l)
            elif cmd == 'item':
                x, y, z, s, yaw = map(float, a[:5])
                w, l = (.04, s*.5) if yaw % 180 else (s*.5, .04)
                box('black', x, y-s/2, z, w, s, l)
            elif cmd == 'post':
                posts.append((a[0], *map(float, a[1:])))
            elif cmd == 'coffer':
                posts.append((cmd, *map(float, a)))
                box('chest', *map(float, a), .9, .9, .9)
            elif cmd not in ('hull', 'gun'):
                raise ValueError(op)
    return parts, solids, posts


def color(name):
    material = name.split('[')[0]
    code = next((code for k, code in COLORS.items() if k in material), 'fa00fd')
    return np.array(list(bytes.fromhex(code)))


def view(model, az, el, overlay, size):
    parts, solids, posts = model
    a, e = map(math.radians, (az, el))
    eye = np.array([-math.cos(e)*math.cos(a), math.sin(e), math.cos(e)*math.sin(a)])
    right = np.array([math.sin(a), 0, math.cos(a)])
    camera = np.array([right, np.cross(right, eye), eye]).T
    vertices = np.array(list(product([-.5, .5], repeat=3)))
    corners = np.concatenate([(p + vertices @ m) @ camera for _, p, m in parts])
    w, h = size
    scale = min((np.array([w,h])-30)/np.ptp(corners[:,:2], axis=0))
    origin = np.array([w,h,0])/2 - (corners.max(0)+corners.min(0))*scale/2
    sky = np.array([181, 207, 218])
    canvas = np.full((h,w,3), sky, dtype=np.uint8)
    if el == 0:
        canvas[int(origin[1]):] = [79,132,151]
    depth = np.full((h,w), -np.inf)

    # Each visible face is a parallelogram. Invert its two screen axes to recover depth per pixel.
    def paint(name, p, matrix):
        rgb = color(name)
        center, axes = p @ camera * scale + origin, matrix @ camera * scale
        for i, axis in enumerate(axes):
            if abs(axis[2]) < 1e-6:
                continue
            u, v = axes[i-2], axes[i-1]
            c = center + axis * math.copysign(.5, axis[2])
            extent = (abs(u)+abs(v))*.5
            x0, y0 = np.maximum(0, np.ceil(c-extent)[:2].astype(int))
            x1, y1 = np.minimum([w,h], np.floor(c+extent)[:2].astype(int)+1)
            if x1 <= x0 or y1 <= y0:
                continue
            dx, dy = np.arange(x0,x1)-c[0], np.arange(y0,y1)[:,None]-c[1]
            det = u[0]*v[1]-u[1]*v[0]
            s, t = (v[1]*dx-v[0]*dy)/det, (u[0]*dy-u[1]*dx)/det
            z = c[2]+s*u[2]+t*v[2]
            cut = np.s_[y0:y1,x0:x1]
            mask = (abs(s)<=.50001) & (abs(t)<=.50001) & (z>depth[cut])
            depth[cut][mask] = z[mask]
            shade = .84 + np.dot(axis, [-.26,-.28,.1])*np.sign(axis[2])/np.linalg.norm(axis)
            fill = np.clip(rgb*shade,0,255)
            canvas[cut][mask] = fill
            edge = np.minimum((.5-abs(s))*abs(det)/np.linalg.norm(v), (.5-abs(t))*abs(det)/np.linalg.norm(u))
            canvas[cut][mask & (edge < .85)] = fill*.76

    for part in parts:
        paint(*part)
    if overlay:
        canvas = (canvas*.36 + 32).astype(np.uint8)
        depth.fill(-np.inf)
        for x, y, z, d in solids:
            paint('cyan' if d > 1.5 else 'orange', np.array([x,y+d/2,z]), np.diag([d]*3))
    img = Image.fromarray(canvas)
    if overlay:
        draw = ImageDraw.Draw(img)
        for role, x, y, z in posts:
            u, v, _ = np.array([x,y,z]) @ camera * scale + origin
            draw.ellipse((u-8,v-8,u+8,v+8), POSTS[role], '#12202c', 2)
    return img


def sheet(paths, out, overlay=False):
    width, height = 2100, 420
    img = Image.new('RGB', (width, height*len(paths)), '#152634')
    draw = ImageDraw.Draw(img)
    for i, path in enumerate(paths):
        data = model(path)
        print(path.name, len(data[0]), 'shapes,', len(data[1]), 'colliders')
        label = path.stem.upper()
        if overlay:
            label += '       ' + '    '.join(POSTS)
        draw.text((15, i*height+5), label, fill='#fff6db', font=ImageFont.load_default(size=20))
        x = 0
        for bearing, elevation, span in [(0,0,560),(90,0,350),(0,90,560),(-35,23,630)]:
            frame = view(data, bearing, elevation, overlay, ((span-3)*2, (height-34)*2))
            img.paste(frame.resize((span-3,height-34), Image.Resampling.LANCZOS), (x,i*height+31))
            x += span
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Side, bow, plan and stern quarter. Defaults to all eight drawings.')
    parser.add_argument('out', type=Path)
    parser.add_argument('files', nargs='*', type=Path)
    parser.add_argument('--blocks', action='store_true')
    parser.add_argument('--overlay', action='store_true')
    args = parser.parse_args()
    sheet(args.files or [SHIPS / (k + ('.blocks' if args.blocks else '.txt')) for k in FLEET], args.out, args.overlay)
