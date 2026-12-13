"""Bodies that are not all the same person.

A build reshapes a finished zombie or skeleton before its clips are drawn. The torso and limbs change their
thickness, clothes follow the new outline, and packs, tools and lanterns move with it at their own size.
`tools/build_pack.py` picks the build for each mob.
"""
import numpy as np

from core import Box

# Torso width and depth, arms, legs, and how far a belly or chest stands out.
ZOMBIES = dict(
    stout=dict(wide=1.2, deep=1.34, arm=1.1, leg=1.14, bulge=(5, 12, 1.9)),
    broad=dict(wide=1.25, deep=1.14, arm=1.2, leg=1.06, bulge=(0, 5, .9)),
    gaunt=dict(wide=.8, deep=.76, arm=.72, leg=.76, bulge=None),
)
SKELETONS = dict(
    heavy=dict(wide=1.14, deep=1.28, arm=1.5, leg=1.5, knobs=True),
    thin=dict(wide=.82, deep=.8, arm=.66, leg=.66, knobs=False),
)
LIMBS = ('arm_r', 'arm_l', 'leg_r', 'leg_l')


def out(v, half, k):
    """Stretch what lies within the old outline and push what lies beyond it."""
    return v * k if abs(v) <= half else v + np.sign(v) * (k - 1) * half


def root_of(m, bone):
    """The limb, head or body a bone hangs from, and the loose bone right under it."""
    last = None
    while bone not in ('body', 'hi_head', 'root', *LIMBS):
        last, bone = bone, m.bones[bone]['parent']
    return bone, last


def shift(m, bones, cubes, dx=0, dy=0, dz=0):
    for b in bones:
        x, y, z = m.bones[b]['pivot']
        m.bones[b]['pivot'] = (x + dx, y + dy, z + dz)
    for c in cubes:
        c.at = (c.at[0] + dx, c.at[1] + dy, c.at[2] + dz)
        c.origin = (c.origin[0] + dx, c.origin[1] + dy, c.origin[2] + dz)


def resize(c, axis, low, high):
    at, size = list(c.at), list(c.size)
    at[axis], size[axis] = low, high - low
    c.at, c.size = tuple(at), tuple(size)
    c.origin = tuple(a + s / 2 for a, s in zip(at, size))


def apply(m, build):
    table = ZOMBIES if m.kind == 'zombie' else SKELETONS if m.kind == 'skeleton' else {}
    if not build or build not in table:
        return
    b = table[build]
    zombie = m.kind == 'zombie'
    half = 2 if zombie else 1
    wide, deep = b['wide'], b['deep']
    places = {name: root_of(m, name) for name in m.bones}
    torso = next((c for c in m.cubes if c.name in ('torso', 'ribs')), None)
    skins = [c for c in m.cubes if c.bone == 'body' and not any(c.rot) and c.box.w == 8 and c.box.h == 12 and c.box.d == 4 and c.size == (8, 12, 4)]
    bulge = b.get('bulge') if zombie and torso is not None else None
    span = (24 - bulge[1], 24 - bulge[0]) if bulge else (0, 0)

    def bump(c):
        """How far a belly pushes something worn in front of it."""
        low, high = c.at[1], c.at[1] + c.size[1]
        return bulge[2] if bulge and min(high, span[1]) - max(low, span[0]) > .4 * (high - low) else 0

    # ---- the torso and what is worn on it
    for c in [c for c in m.cubes if places[c.bone][0] == 'body' and places[c.bone][1] is None and c.bone == 'body']:
        mid = [a + s / 2 for a, s in zip(c.at, c.size)]
        if any(c.rot):
            ox, oy, oz = c.origin
            shift(m, (), (c,), out(ox, 4, wide) - ox, 0, out(oz, 2, deep) - oz - (bump(c) if oz < -1.9 else 0))
            continue
        front = -bump(c) if c not in skins and c.at[2] < -1.9 else 0
        x0, x1 = (out(v, 4, wide) for v in (c.at[0], c.at[0] + c.size[0]))
        z0, z1 = (out(v, 2, deep) for v in (c.at[2], c.at[2] + c.size[2]))
        resize(c, 0, x0, x1)
        # A belt goes round the belly. A buckle or a lantern moves with it.
        resize(c, 2, z0 + front, z1 + (front if mid[2] < -1.9 else 0))
    for name, (top, loose) in places.items():
        if top == 'body' and loose == name:
            x, y, z = m.bones[name]['pivot']
            group = [n for n, (_, l) in places.items() if l == name]
            cubes = [c for c in m.cubes if c.bone in group]
            push = max([bump(c) for c in cubes], default=0) if z < -1.9 else 0
            shift(m, group, cubes, out(x, 4, wide) - x, 0, out(z, 2, deep) - z - push)
    if bulge:
        m.cubes.append(swelling(m, torso, skins, bulge, wide, deep))

    # ---- limbs
    for limb in LIMBS:
        arm, k = limb.startswith('arm'), b['arm' if limb.startswith('arm') else 'leg']
        side = 1 if limb.endswith('r') else -1
        centre = side * ((6 if zombie else 5) if arm else 2)
        goal = side * (4 * wide + half * k if arm else 2 * k if zombie else 2 + (k - 1) * .5)
        group = [n for n, (top, _) in places.items() if top == limb]
        cubes = [c for c in m.cubes if c.bone in group]
        for c in cubes:
            x, z = c.at[0] + c.size[0] / 2 - centre, c.at[2] + c.size[2] / 2
            if c.bone == limb and not any(c.rot) and abs(x) < .6 and abs(z) < .6 and min(c.size[0], c.size[2]) >= 2 * half - .1:
                resize(c, 0, centre + out(c.at[0] - centre, half, k), centre + out(c.at[0] + c.size[0] - centre, half, k))
                resize(c, 2, out(c.at[2], half, k), out(c.at[2] + c.size[2], half, k))
            elif c.at[1] + c.size[1] > 2 and max(abs(x), abs(z)) > half - .1 and max(c.size) < 7:  # A pad or a patch on the skin.
                shift(m, (), (c,), out(x, half, k) - x, 0, out(z, half, k) - z)
        shift(m, group, cubes, goal - centre)
        if b.get('knobs'):
            bone = next((c for c in cubes if c.name in ('arm', 'leg')), None)
            if bone is not None:
                for y in ((12, 17) if arm else (5,)):
                    w = 2 * k + .9
                    m.cube(limb, (goal - w / 2, y, -w / 2), (w, 2, w), tile(bone.box, w, 2, w, 24 - y if arm else 12 - y), name='knob')
    if b.get('knobs'):
        for c in m.cubes:
            if c.name in ('spine', 'shoulders', 'pelvis'):
                c.inflate += .35


def tile(box, w, h, d, row):
    """A short thicker piece cut from the paint of a limb."""
    new = Box(w, h, d)
    row = int(np.clip(row - h, 0, box.h - h))
    strip = box.side[row:row + h]
    new.side[:] = strip[:, np.arange(new.side.shape[1]) % strip.shape[1]]
    for view in (new.top, new.bottom):
        view[:] = box.top[np.arange(view.shape[0])[:, None] % box.d, np.arange(view.shape[1]) % box.w]
    new.side[0, :, :3] = np.minimum(255, new.side[0, :, :3].astype(int) * 1.08).astype(np.uint8)
    return new


def swelling(m, torso, skins, bulge, wide, deep):
    """Belly or chest. It wears the same clothes as the torso behind it."""
    top, low, depth = bulge
    side = torso.box.side.copy()
    for c in skins:
        if c is not torso and c.box.side.shape == side.shape:
            worn = c.box.side[..., 3] > 0
            side[worn] = c.box.side[worn]
    rows = side[top:low]
    b = Box(8, low - top, 2)
    b.front[:] = rows[:, 4:12]
    b.right[:], b.left[:] = rows[:, 2:4], rows[:, 12:14]
    b.back[:] = rows[:, 4:12]
    b.top[:], b.bottom[:] = rows[0, 4:12], rows[-1, 4:12]
    # Light falls on the upper edge and leaves the lower one in shade.
    b.top[..., :3] = np.minimum(255, b.top[..., :3].astype(int) * 1.1).astype(np.uint8)
    b.front[-1, :, :3] = (b.front[-1, :, :3] * .88).astype(np.uint8)
    b.bottom[..., :3] = (b.bottom[..., :3] * .78).astype(np.uint8)
    w, worn = 8 * wide - .9, max((c.inflate for c in skins), default=0)
    from core import Cube
    return Cube('belly' if top else 'chest', 'body', (-w / 2, 24 - low + .3, -2 * deep - depth - worn), (w, low - top - (.6 if top else .3), depth + .5), b)
