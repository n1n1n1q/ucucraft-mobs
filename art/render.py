"""Orthographic renderer for exported .bbmodel data. Used for contact sheets and regression checks."""
import base64
import io
import math

import numpy as np
from PIL import Image, ImageDraw

LIGHTS = [np.array(v) / np.linalg.norm(v) for v in ((.2, 1., -.7), (-.2, 1., .7))]
CORNERS = {  # top-left, top-right, bottom-left as seen from outside; (x, y, z) picks from/to
    'north': ((1, 1, 0), (0, 1, 0), (1, 0, 0)), 'south': ((0, 1, 1), (1, 1, 1), (0, 0, 1)),
    'east': ((1, 1, 1), (1, 1, 0), (1, 0, 1)), 'west': ((0, 1, 0), (0, 1, 1), (0, 0, 0)),
    'up': ((0, 1, 0), (1, 1, 0), (0, 1, 1)), 'down': ((0, 0, 1), (1, 0, 1), (0, 0, 0))}
NORMALS = dict(north=(0, 0, -1), south=(0, 0, 1), east=(1, 0, 0), west=(-1, 0, 0), up=(0, 1, 0), down=(0, -1, 0))


def euler(r):
    x, y, z = (math.radians(v) for v in r)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def curve(keys, t):
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            f = (t - a[0]) / max(1e-6, b[0] - a[0])
            return a[1] * (1 - f) + b[1] * f
    return keys[-1][1]


class Scene:
    def __init__(self, data):
        self.data = data
        self.sheet = np.array(Image.open(io.BytesIO(base64.b64decode(data['textures'][0]['source'].split(',')[1]))).convert('RGBA'))
        self.groups = {g['uuid']: g for g in data['groups']}
        self.elements = {e['uuid']: e for e in data['elements']}
        self.anims, self.frames = {}, {}
        for a in data['animations']:
            tracks = {}
            for uid, animator in a['animators'].items():
                for k in animator['keyframes']:
                    p = k['data_points'][0]
                    tracks.setdefault((uid, k['channel']), []).append((k['time'], np.array([float(p[c]) for c in 'xyz'])))
            self.anims[a['name']] = (a['length'], a['loop'], tracks)

    def quads(self, pose=(), head=(0, 0)):
        """pose: [(animation, time)], later entries win per bone, matching BetterModel's layering."""
        active = {}
        for name, time in pose:
            if name not in self.anims:
                continue
            length, loop, tracks = self.anims[name]
            time = time % length if loop == 'loop' else min(time, length)
            bones = {uid for uid, _ in tracks}
            for uid in bones:
                active[uid] = {c: curve(k, time) for (u, c), k in tracks.items() if u == uid}
        out = []

        def walk(nodes, M, T, parent, spin):
            for node in nodes:
                if isinstance(node, str):
                    self._cube(self.elements[node], M, T, out)
                    continue
                g = self.groups[node['uuid']]
                a = active.get(node['uuid'], {})
                pivot = np.array(g['origin'], float)
                R = euler(np.array(g['rotation'], float) + a.get('rotation', 0))
                own = spin or g['name'].startswith(('h_', 'hi_'))
                if own and not spin:
                    R = euler((head[0], head[1], 0)) @ R
                S = np.diag(a.get('scale', np.ones(3)))
                P = pivot + a.get('position', np.zeros(3))
                M2 = M @ R @ S
                T2 = T + M @ P - M2 @ pivot
                self.frames[g['name']] = M2, T2
                walk(node['children'], M2, T2, g, own and g['name'].startswith('hi_'))

        walk(self.data['outliner'], np.eye(3), np.zeros(3), None, False)
        return out

    def _cube(self, e, M, T, out):
        i = e.get('inflate', 0)
        low, high = np.array(e['from'], float) - i, np.array(e['to'], float) + i
        box = (low, high)
        R, O = euler(e['rotation']), np.array(e['origin'], float)
        for face, spec in e['faces'].items():
            if 'texture' not in spec:
                continue
            pts = [np.array([box[c[k]][k] for k in range(3)]) for c in CORNERS[face]]
            pts = [M @ (R @ (p - O) + O) + T for p in pts]
            normal = M @ R @ np.array(NORMALS[face], float)
            out.append((pts, normal / (np.linalg.norm(normal) or 1), spec['uv'], e.get('light_emission', 0)))

    def draw(self, size=(240, 300), yaw=30, pitch=14, scale=7, center=(0, 16, 0), pose=(), head=(0, 0), back=(52, 60, 70)):
        w, h = size
        V = euler((pitch, 0, 0)) @ euler((0, 180 + yaw, 0))
        color = np.zeros((h, w, 3)) + back
        depth = np.full((h, w), -1e9)
        for pts, normal, uv, glow in self.quads(pose, head):
            n = V @ normal
            if n[2] <= 1e-4:
                continue
            a, b, c = (V @ (p - np.array(center)) for p in pts)
            sx = lambda p: np.array([w / 2 + p[0] * scale, h / 2 - p[1] * scale])
            o, u, v = sx(a), sx(b) - sx(a), sx(c) - sx(a)
            det = u[0] * v[1] - u[1] * v[0]
            if abs(det) < 1e-6:
                continue
            corners = np.array([o, o + u, o + v, o + u + v])
            x0, y0 = np.maximum(np.floor(corners.min(0)).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(corners.max(0)).astype(int), (w, h))
            if x0 >= x1 or y0 >= y1:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1]
            px, py = xx + .5 - o[0], yy + .5 - o[1]
            s, t = (px * v[1] - py * v[0]) / det, (u[0] * py - u[1] * px) / det
            inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
            z = a[2] + s * (b - a)[2] + t * (c - a)[2]
            tu = np.clip(uv[0] + s * (uv[2] - uv[0]), min(uv[0], uv[2]), max(uv[0], uv[2]) - 1e-3).astype(int)
            tv = np.clip(uv[1] + t * (uv[3] - uv[1]), min(uv[1], uv[3]), max(uv[1], uv[3]) - 1e-3).astype(int)
            texel = self.sheet[tv, tu]
            ok = inside & (texel[..., 3] > 25) & (z > depth[y0:y1, x0:x1])
            light = 1. if glow else min(1., .4 + .6 * sum(max(0, l @ normal) for l in LIGHTS))
            shade = texel[..., :3] * light
            color[y0:y1, x0:x1][ok] = shade[ok]
            depth[y0:y1, x0:x1][ok] = z[ok]
        return Image.fromarray(color.clip(0, 255).astype(np.uint8))

    def bounds(self):
        pts = np.array([p for quad in self.quads([('idle', 0)]) for p in quad[0]])
        return pts.min(0), pts.max(0)


def contact(entries, path, columns=6, cell=(230, 290), views=((28, 12),), pose=(('idle', 0),), scale=None, label=True):
    """entries: [(title, bbmodel dict)]"""
    count = len(entries) * len(views)
    rows = math.ceil(count / columns)
    sheet = Image.new('RGB', (cell[0] * columns, cell[1] * rows))
    draw = ImageDraw.Draw(sheet)
    n = 0
    for title, data in entries:
        scene = Scene(data)
        low, high = scene.bounds()
        mid = (low + high) / 2
        span = max(high[1] - low[1], 1)
        wide = math.hypot(high[0] - low[0], (high[2] - low[2]) * .8)
        fit = scale or min((cell[1] - 34) / (span + wide * .12), (cell[0] - 12) / wide, 8)
        for yaw, pitch in views:
            at = (n % columns * cell[0], n // columns * cell[1])
            sheet.paste(scene.draw(cell, yaw, pitch, fit, (0 if abs(mid[0]) < 6 else mid[0], mid[1], mid[2]), pose,
                                   back=(52, 60, 70) if (n % columns + n // columns) % 2 else (59, 68, 79)), at)
            if label:
                draw.text((at[0] + 5, at[1] + cell[1] - 13), title, fill=(235, 235, 235))
            n += 1
    sheet.save(path)
    return sheet.size
