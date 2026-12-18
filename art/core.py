"""Model container, texture atlas and Blockbench export.

Coordinates follow Blockbench: one unit is 1/16 block, Y is up and mobs face north (-Z),
so the mob's own right hand is +X. Every cube owns a painted box net in vanilla layout."""
import base64
import io
import json
import math
import uuid

import numpy as np
from PIL import Image

NS = uuid.UUID('6f1d7c39-6b0e-4d1e-9c6b-5ea000000000')
FACES = ('east', 'north', 'west', 'south', 'up', 'down')


class Box:
    """Painted net of one cube. `side` wraps right, front, left, back without a seam."""

    def __init__(self, w, h, d):
        self.w, self.h, self.d = (max(0, math.ceil(v - 1e-6)) for v in (w, h, d))
        self.side = np.zeros((self.h, 2 * (self.w + self.d), 4), np.uint8)
        self.top = np.zeros((self.d, self.w, 4), np.uint8)
        self.bottom = np.zeros((self.d, self.w, 4), np.uint8)

    @property
    def right(self):
        return self.side[:, :self.d]

    @property
    def front(self):
        return self.side[:, self.d:self.d + self.w]

    @property
    def left(self):
        return self.side[:, self.d + self.w:2 * self.d + self.w]

    @property
    def back(self):
        return self.side[:, 2 * self.d + self.w:]

    def copy(self):
        other = Box(self.w, self.h, self.d)
        other.side, other.top, other.bottom = self.side.copy(), self.top.copy(), self.bottom.copy()
        return other

    def mirrored(self):
        """Same paint for the opposite limb."""
        other = Box(self.w, self.h, self.d)
        other.right[:] = self.left[:, ::-1]
        other.left[:] = self.right[:, ::-1]
        other.front[:] = self.front[:, ::-1]
        other.back[:] = self.back[:, ::-1]
        other.top[:], other.bottom[:] = self.top[:, ::-1], self.bottom[:, ::-1]
        return other

    def views(self):
        return dict(east=self.right, north=self.front, west=self.left, south=self.back,
                    up=self.top, down=self.bottom)


class Cube:
    def __init__(self, name, bone, at, size, box, inflate=0, rot=(0, 0, 0), origin=None, glow=0, faces=FACES):
        self.name, self.bone, self.at, self.size = name, bone, tuple(at), tuple(size)
        self.box, self.inflate, self.rot, self.glow, self.faces = box, inflate, tuple(rot), glow, faces
        self.origin = tuple(origin) if origin is not None else tuple(a + s / 2 for a, s in zip(at, size))


class Model:
    def __init__(self, name, rng):
        self.name, self.rng = name, rng
        self.bones, self.cubes, self.anims, self.shadow = {}, [], {}, None

    def bone(self, name, pivot, parent=None, rot=(0, 0, 0)):
        self.bones[name] = dict(pivot=tuple(pivot), parent=parent, rot=tuple(rot))
        return name

    def cube(self, bone, at, size, box, **kw):
        if isinstance(box, Box) and (box.w, box.h, box.d) != tuple(math.ceil(s - 1e-6) for s in size):
            raise ValueError(f'{self.name}: {size} painted as {(box.w, box.h, box.d)}')
        assert bone in self.bones, bone
        cube = Cube(kw.pop('name', bone), bone, at, size, box, **kw)
        self.cubes.append(cube)
        return cube

    def plane(self, bone, at, size, image, axis='z', **kw):
        """Double-sided cutout card. `at` is its lower corner, `size` is (width, height)."""
        w, h = size
        if axis == 'z':
            box = Box(w, h, 0)
            box.front[:], box.back[:] = image, image[:, ::-1]
            return self.cube(bone, at, (w, h, 0), box, faces=('north', 'south'), **kw)
        if axis == 'x':
            box = Box(0, h, w)
            box.right[:], box.left[:] = image, image[:, ::-1]
            return self.cube(bone, at, (0, h, w), box, faces=('east', 'west'), **kw)
        box = Box(w, 0, h)
        box.top[:], box.bottom[:] = image, image
        return self.cube(bone, at, (w, 0, h), box, faces=('up', 'down'), **kw)

    def anim(self, name, length, tracks, loop=True):
        """tracks: {(bone, channel): callable(t in 0..1) or [(time, (x,y,z))]}"""
        self.anims[name] = dict(length=length, loop=loop, tracks=tracks)

    # ------------------------------------------------------------------ export
    def uid(self, *key):
        return str(uuid.uuid5(NS, '/'.join(map(str, (self.name,) + key))))

    def atlas(self):
        """Shelf-pack opaque face crops. Identical images share one region."""
        images, refs = {}, {}
        for i, cube in enumerate(self.cubes):
            for face, view in cube.box.views().items():
                if face not in cube.faces or not view.size or not view[..., 3].any():
                    continue
                key = (view.shape, view.tobytes())
                images[key] = view
                refs[i, face] = key
        order = sorted(images, key=lambda k: (-k[0][0], -k[0][1], k[1]))
        area = sum((k[0][0]) * (k[0][1]) for k in order)
        size = 32
        while size * size < area:
            size *= 2
        while True:
            placed, x, y, shelf = {}, 0, 0, 0
            for key in order:
                h, w = key[0][:2]
                if x + w > size:
                    x, y, shelf = 0, y + shelf, 0
                if w > size or y + h > size:
                    break
                placed[key] = (x, y)
                x, shelf = x + w, max(shelf, h)
            if len(placed) == len(order):
                break
            size *= 2
        sheet = np.zeros((size, size, 4), np.uint8)
        for key, (x, y) in placed.items():
            h, w = key[0][:2]
            sheet[y:y + h, x:x + w] = images[key]
        return sheet, {ref: placed[key] + key[0][:2][::-1] for ref, key in refs.items()}

    def bbmodel(self):
        sheet, spots = self.atlas()
        size = len(sheet)
        elements, members = [], {b: [] for b in self.bones}
        for i, cube in enumerate(self.cubes):
            faces = {}
            for face in FACES:
                if (i, face) not in spots:
                    faces[face] = dict(uv=[0, 0, 0, 0])  # BetterModel needs all six, untextured ones stay invisible
                    continue
                x, y, w, h = spots[i, face]
                # Vanilla nets run right to left on caps.
                uv = {'up': [x + w, y + h, x, y], 'down': [x + w, y, x, y + h]}.get(face, [x, y, x + w, y + h])
                faces[face] = dict(uv=uv, texture=0)
            if not any('texture' in f for f in faces.values()):
                continue
            uid = self.uid('cube', i)
            members[cube.bone].append(uid)
            low = [round(v, 4) for v in cube.at]
            element = dict(name=cube.name + ('_glow' if cube.glow else ''), type='cube', uuid=uid, box_uv=False,
                           to=[round(a + s, 4) for a, s in zip(cube.at, cube.size)],
                           origin=[round(v, 4) for v in cube.origin], rotation=list(cube.rot), faces=faces)
            element['from'] = low
            if cube.inflate:
                element['inflate'] = cube.inflate
            if cube.glow:
                element['light_emission'] = cube.glow
            elements.append(element)
        ids = {b: self.uid('bone', b) for b in self.bones}
        if self.shadow:
            w, h = self.shadow
            uid = self.uid('shadow')
            elements.append(dict(name='shadow', type='cube', uuid=uid, box_uv=False, to=[w / 2, h, w / 2],
                                 origin=[0, 0, 0], rotation=[0, 0, 0], faces={f: dict(uv=[0, 0, 0, 0]) for f in FACES}, **{'from': [-w / 2, 0, -w / 2]}))
            ids['shadow'], members['shadow'] = self.uid('bone', 'shadow'), [uid]
        bones = dict(self.bones)
        if self.shadow:
            bones['shadow'] = dict(pivot=(0, 0, 0), parent=None, rot=(0, 0, 0))
        nodes = {b: dict(uuid=ids[b], isOpen=False, children=list(members[b])) for b in bones}
        roots = []
        for b, info in bones.items():
            (nodes[info['parent']]['children'] if info['parent'] else roots).append(nodes[b])
        png = io.BytesIO()
        Image.fromarray(sheet).save(png, 'PNG', optimize=True)
        return dict(
            meta=dict(format_version='5.0', model_format='free', box_uv=False), name=self.name,
            resolution=dict(width=size, height=size), elements=elements,
            groups=[dict(name=b, uuid=ids[b], origin=list(i['pivot']), rotation=list(i['rot'])) for b, i in bones.items()],
            outliner=roots,
            textures=[dict(name=self.name + '.png', id='0', uuid=self.uid('texture'), width=size, height=size,
                           uv_width=size, uv_height=size,
                           source='data:image/png;base64,' + base64.b64encode(png.getvalue()).decode())],
            animations=[self._animation(name, a, ids) for name, a in self.anims.items()])

    def _animation(self, name, anim, ids):
        animators = {}
        length = anim['length']
        for (bone, channel), track in anim['tracks'].items():
            keys = sample(track, length, anim.get('step')) if callable(track) else track
            entry = animators.setdefault(ids[bone], dict(name=bone, type='bone', keyframes=[]))
            for n, (time, value) in enumerate(keys):
                entry['keyframes'].append(dict(
                    uuid=self.uid('key', name, bone, channel, n), channel=channel, time=round(time, 4),
                    interpolation='linear', data_points=[dict(zip('xyz', (str(round(float(v), 3)) for v in value)))]))
        # BetterModel hands untracked children of a moving bone one shared empty frame. When that is also the frame they
        # already show, it skips the switch, and a head hangs in the air while the body falls. A key with the pose that idle starts from prevents that.
        def moved(bone):
            while bone := self.bones[bone]['parent']:
                if ids[bone] in animators: return True
        for bone in [b for b in self.bones if ids[b] not in animators and moved(b)]:
            idle = {c: t(0) if callable(t) else t[0][1] for (b, c), t in self.anims['idle']['tracks'].items() if b == bone}
            animators[ids[bone]] = dict(name=bone, type='bone', keyframes=[dict(
                uuid=self.uid('key', name, bone, channel, 'rest'), channel=channel, time=0, interpolation='linear',
                data_points=[dict(zip('xyz', (str(round(float(v), 3)) for v in value)))]) for channel, value in (idle or {'rotation': (0, 0, 0)}).items()])
        return dict(name=name, uuid=self.uid('anim', name), loop='loop' if anim['loop'] else 'once', override=False,
                    length=length, snapping=20, animators=animators)


def sample(fn, length, step=None):
    """Bake a curve to tick-aligned linear keys. Long idles need fewer packets than walks."""
    step = step or (0.1 if length <= 1.3 else 0.25)
    count = round(length / step)
    return [(i * step, fn(i / count)) for i in range(count + 1)]


def dump(model):
    """Compact JSON. Numpy scalars from the painters become plain numbers."""
    return json.dumps(model.bbmodel(), separators=(',', ':'), default=lambda v: v.item())
