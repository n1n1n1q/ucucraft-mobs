"""A short way to write clips.

A pose is {part: value}. `arm_r` turns the bone, `arm_r+` moves it and `arm_r*` scales it. A plain number is a turn
about X. In a one-shot clip every named part starts and ends where idle holds it."""
from arrivals import rest
from rigs import ease

CHANNEL = {'+': 'position', '*': 'scale'}


def part(name):
    return name.rstrip('+*'), CHANNEL.get(name[-1], 'rotation')


def full(value):
    return tuple(value) if isinstance(value, tuple) else (value, 0, 0)


def held(m, key):
    """Where idle starts."""
    return (rest(m, *key) if (key in m.anims['idle']['tracks']) else (1, 1, 1) if key[1] == 'scale' else (0, 0, 0))


def act(m, name, length, *keys, stay=False):
    """keys: (second, pose). With `stay` the last pose holds, as in a death."""
    tracks = {}
    for at, pose in keys:
        for p, value in pose.items():
            if part(p)[0] in m.bones:
                tracks.setdefault(part(p), []).append((at / length, full(value)))
    m.anim(name, length, {key: ease([(0, held(m, key)), *stops] + ([(1, stops[-1][1])] if stay else [(1, held(m, key))])) for key, stops in tracks.items()}, False)
    m.anims[name]['step'] = .05


def loop(m, name, length, pose, walking=False, step=None):
    """pose values are functions of the phase 0..1, or fixed."""
    def curve(v):
        return (lambda t: full(v(t))) if callable(v) else (lambda t: full(v))
    m.anim(name, length, m.add_sways({part(p): curve(v) for p, v in pose.items() if part(p)[0] in m.bones}, length, walking))
    m.anims[name]['step'] = step or (.25 if length > 2 else length / max(4, round(length / .1)))


def turns(length, count, axis='x', sign=1):
    """Whole turns, in quarter steps so that linear keys stay below a half turn."""
    n = 4 * count
    return [(length * i / n, tuple(sign * 360 * count * i / n * (axis == k) for k in 'xyz')) for i in range(n + 1)]
