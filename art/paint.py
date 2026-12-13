"""Pixel painting: hue-shifted ramps, clustered tones, ragged edges and ASCII stamps.

Everything lands on a short palette per material, which is what makes vanilla textures read
as painted shapes. No source image is ever sampled."""
import math

import numpy as np

from core import Box


# ---------------------------------------------------------------- colour
def rgb(value):
    if isinstance(value, str):
        value = value.lstrip('#')
        return np.array([int(value[i:i + 2], 16) for i in (0, 2, 4)], float)
    return np.asarray(value, float)


def _to_lab(c):
    c = rgb(c) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566],
                  [.0883024619, .2817188376, .6299787005]]) @ c
    m = np.cbrt(m)
    return np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099],
                     [.0259040371, .7827717662, -.8086757660]]) @ m


def _from_lab(lab):
    m = np.array([[1, .3963377774, .2158037573], [1, -.1055613458, -.0638541728],
                  [1, -.0894841775, -1.2914855480]]) @ lab
    c = np.array([[4.0767416621, -3.3077115913, .2309699292], [-1.2684380046, 2.6097574011, -.3413193965],
                  [-.0041960863, -.7034186147, 1.7076147010]]) @ (m ** 3)
    c = np.clip(c, 0, 1)
    return np.round(255 * np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055))


def shift(color, light=0., chroma=1., hue=0., toward=None):
    """Move a colour in OKLCH. `toward` bends the hue by `hue` degrees toward that angle."""
    L, a, b = _to_lab(color)
    C, h = math.hypot(a, b) * chroma, math.degrees(math.atan2(b, a))
    if toward is not None:
        delta = (toward - h + 180) % 360 - 180
        h += max(-abs(hue), min(abs(hue), delta))
    else:
        h += hue
    h = math.radians(h)
    return _from_lab(np.array([min(1, max(0, L + light)), C * math.cos(h), C * math.sin(h)]))


def mix(a, b, t=.5):
    return _from_lab(_to_lab(a) * (1 - t) + _to_lab(b) * t)


def ramp(color, steps=6, spread=.30, hue=7):
    """Dark to light. Shadows cool toward violet, highlights warm toward yellow."""
    out = []
    for i in range(steps):
        t = i / (steps - 1) - .5
        out.append(shift(color, t * spread, 1 + .12 * t if t < 0 else 1 - .25 * t, abs(t) * 2 * hue * 1.3, 285 if t < 0 else 100))
    return np.array(out)


def gradient(*colors, steps=None):
    """An explicit hand-picked ramp, dark to light."""
    if steps is None or steps == len(colors):
        return np.array([rgb(c) for c in colors])
    out = []
    for i in range(steps):
        f = i * (len(colors) - 1) / (steps - 1)
        n = min(int(f), len(colors) - 2)
        out.append(mix(colors[n], colors[n + 1], f - n))
    return np.array(out)


# ---------------------------------------------------------------- fields
def noise(rng, h, w, sy, sx, wrap=True):
    """Smooth value noise in 0..1, stretched by cell size. Wraps around the box sides."""
    if h == 0 or w == 0:
        return np.zeros((h, w))
    gx, gy = max(1, round(w / sx)), max(1, math.ceil(h / sy)) + 2
    grid = rng.random((gy, gx))
    if not wrap:
        grid = rng.random((gy, gx + 2))
    ys, xs = (np.arange(h) + rng.random()) / sy, (np.arange(w) + .5) * gx / w
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    n = grid.shape[1]
    a, b = grid[y0][:, x0 % n], grid[y0][:, (x0 + 1) % n]
    c, d = grid[y0 + 1][:, x0 % n], grid[y0 + 1][:, (x0 + 1) % n]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def settle(index, rounds=1):
    """Fold single stray pixels into their surroundings so tones form clusters."""
    for _ in range(rounds):
        if index.shape[0] < 3 or index.shape[1] < 3:
            return index
        up, down = np.vstack([index[:1], index[:-1]]), np.vstack([index[1:], index[-1:]])
        left, right = np.roll(index, 1, 1), np.roll(index, -1, 1)
        alone = (up != index) & (down != index) & (left != index) & (right != index)
        index = np.where(alone, np.median(np.stack([up, down, left, right, index]), 0).astype(int), index)
    return index


class Mat:
    """A material is a ramp plus a tone field. `accent` overlays sparse second-colour shapes."""

    def __init__(self, colors, kind='skin', contrast=1., accent=None, density=.12, size=2.2, shade=.22, **kw):
        self.ramp = ramp(colors) if isinstance(colors, str) else colors if isinstance(colors, np.ndarray) else gradient(*colors)
        self.kind, self.contrast, self.accent = kind, contrast, accent
        self.density, self.size, self.shade, self.kw = density, size, shade, kw

    def but(self, **kw):
        other = Mat(kw.pop('colors', self.ramp), kw.pop('kind', self.kind), kw.pop('contrast', self.contrast),
                    kw.pop('accent', self.accent), kw.pop('density', self.density), kw.pop('size', self.size),
                    kw.pop('shade', self.shade), **{**self.kw, **kw})
        return other

    def tone(self, rng, h, w, flat=False):
        """0..1 value field. `flat` marks tops and cards that have no up direction."""
        n = lambda sy, sx: noise(rng, h, w, sy, sx) - .5
        y, x = np.mgrid[0:h, 0:w]
        k = self.kind
        if k == 'skin':
            t = n(3.2, 1.6) * .55 + n(2.2, 3.2) * .35
        elif k == 'cloth':
            t = n(40, 1.7) * .58 + n(5, 2.2) * .30
        elif k == 'fur':
            t = n(2.2, 1.1) * .85 + n(5, 4) * .3
        elif k == 'bark':
            t = n(5.5, 1.15) * 1.0 + n(2.4, 2.4) * .22
            t -= (noise(rng, h, w, 4.5, 1.3) > .74) * .35
        elif k == 'birch':
            t = .25 + n(3, 4) * .2
            marks = noise(rng, h, w, 1.05, 3.4) > .72
            t = np.where(marks, -.5 + n(2, 2) * .2, t)
        elif k == 'plank':
            t = n(40, 1.2) * .3 + n(3, 1.2) * .35 - (x % 4 == 0) * .28
        elif k == 'strata':
            rows = noise(rng, h, 1, 1.35, 1) - .5
            wob = np.round(n(6, 4) * 1.2).astype(int)
            t = rows[np.clip(y + wob, 0, max(0, h - 1)), 0] * 1.1 + n(2, 3) * .22
        elif k == 'stone':
            t = n(2.0, 2.8) * .75 + n(1.2, 1.5) * .3
        elif k == 'rough':
            t = n(1.5, 1.5) * .95
        elif k == 'brick':
            course = y // 4
            seam = (y % 4 == 3) | ((x + (course % 2) * 3) % 6 == 5)
            t = n(2, 3) * .4 + .1 - seam * .5 + (y % 4 == 0) * .14
        elif k == 'moss':
            t = n(1.7, 1.9) * .95 + n(4, 4) * .25
        elif k == 'sand':
            t = n(1.15, 4.2) * .55 + n(4, 5) * .3
        elif k == 'snow':
            t = .2 + n(3, 4) * .35 + n(1.4, 2) * .16
        elif k == 'ice':
            d = (x + y + np.round(n(4, 4) * 3)) % 7
            t = n(4, 3) * .4 + np.select([d == 0, d == 1], [.42, .22], -.06)
        elif k == 'crystal':
            facet = ((x * 1.0 + np.floor(y / 3.5) * 1.7) % 3.2) / 3.2
            t = facet * .85 - .42 + n(5, 2) * .25
        elif k == 'metal':
            t = n(6, 5) * .22 + n(1.2, 3) * .16
            if h > 2 and w > 2:
                t += (y == 0) * .25 - (y == h - 1) * .25
        elif k == 'scale':
            off = (x + (y // 2) * 2) % 4
            t = n(4, 4) * .4 + np.where(y % 2 == 1, np.where((off == 0) | (off == 3), -.3, .02), np.where((off == 1) | (off == 2), .2, .02))
        elif k == 'bone':
            t = .08 + n(3.5, 1.3) * .42 + n(2, 2) * .22
        elif k == 'shell':
            t = n(1.2, 6) * .5 + n(3, 2) * .35
        elif k == 'web':
            t = n(1.3, 1.3) * .5 + ((x + y) % 4 == 0) * .3
        elif k == 'leaf':
            t = n(1.25, 1.35) * 1.15
        elif k == 'flame':
            t = n(3, 1.4) * .6 + (y / max(1, h - 1) - .45) * 1.25
        elif k == 'smooth':
            t = n(5, 5) * .35
        elif k == 'wrap':
            # Overlapping bandages with a slightly drifting seam.
            drift = np.round(noise(rng, 1, w, 1, 6)[0] * 2).astype(int)[None]
            r = (y + drift) % 3
            t = n(1.1, 3) * .35 + np.select([r == 0, r == 2], [.2, -.38], .04)
        else:
            raise KeyError(k)
        return np.clip(.5 + t * self.contrast, 0, 1)

    def paint(self, rng, h, w, flat=False, bias=0.):
        if not h or not w:
            return np.zeros((h, w, 4), np.uint8)
        t = self.tone(rng, h, w, flat) + bias
        if not flat and h > 3:
            t = t + self.shade * (.5 - np.arange(h)[:, None] / (h - 1))
        n = len(self.ramp)
        index = settle(np.clip((t * n).astype(int), 0, n - 1))
        out = np.full((h, w, 4), 255, np.uint8)
        out[..., :3] = self.ramp[index]
        if self.accent is not None:
            accent = self.accent if isinstance(self.accent, Mat) else Mat(self.accent, self.kind, self.contrast)
            field = noise(rng, h, w, self.size, self.size)
            mask = field > np.quantile(field, 1 - self.density) if field.size > 8 else field > .9
            out[mask] = accent.paint(rng, h, w, flat, bias)[mask]
        return out


# ---------------------------------------------------------------- boxes
def box(rng, mat, w, h, d, under=-.22, over=.10, edge=.06):
    """Paint a whole cube with top light, underside shadow and slightly rounded corners."""
    b = Box(w, h, d)
    b.side[:] = mat.paint(rng, b.h, b.side.shape[1])
    if edge and b.h > 2 and b.w > 3 and b.d > 1 and mat.kind not in ('crystal', 'flame'):
        for view in (b.front, b.back, b.right, b.left):
            if view.shape[1] > 3:
                for x in (0, -1):
                    view[:, x] = step(view[:, x], mat.ramp, -1, rng.random(b.h) < .55)
    b.top[:] = mat.paint(rng, b.d, b.w, True, over)
    b.bottom[:] = mat.paint(rng, b.d, b.w, True, under)
    return b


def step(pixels, colors, by, mask=None):
    """Move pixels along their ramp, leaving foreign colours alone."""
    out = pixels.copy()
    flat = out.reshape(-1, 4)
    dist = np.abs(flat[:, None, :3].astype(int) - np.asarray(colors)[None].astype(int)).sum(-1)
    index = dist.argmin(1)
    ok = dist.min(1) < 6
    if mask is not None:
        ok &= np.broadcast_to(mask, out.shape[:-1]).reshape(-1)
    flat[ok, :3] = np.asarray(colors)[np.clip(index + by, 0, len(colors) - 1)][ok]
    return flat.reshape(out.shape)


def fringe(rng, width, base, jag, drip=.16, smooth=1.6):
    """Per-column length of a torn or dripping edge, continuous around the box."""
    run = noise(rng, 1, width, 1, smooth)[0]
    length = base + (run - .5) * 2 * jag
    drops = rng.random(width) < drip
    length = length + drops * rng.integers(1, 3, width)
    return np.round(length).astype(int)


def cover(rng, b, mat, base, jag=1.2, drip=.16, top=True, up=False, columns=None, shadow=True):
    """Lay a second material over the upper (or lower) part of a box with a torn edge."""
    h, w = b.side.shape[:2]
    length = np.clip(fringe(rng, w, base, jag, drip), 0, h)
    y = np.arange(h)[:, None]
    mask = (h - 1 - y < length) if up else (y < length)
    if columns is not None:
        mask = mask & columns
    art = mat.paint(rng, h, w)
    b.side[mask] = art[mask]
    if shadow and not up:
        under = (y == length) & (b.side[..., 3] > 0)
        b.side[under, :3] = (b.side[under, :3] * .80).astype(np.uint8)
    if top and not up:
        b.top[:] = mat.paint(rng, b.d, b.w, True, .10)
    if top and up:
        b.bottom[:] = mat.paint(rng, b.d, b.w, True, -.2)
    return b


def drape(rng, mat, w, h, d, base, jag=1.5, drip=.2, top=True, holes=0., up=False):
    """A cutout outer layer: hood, shawl, moss, snow or torn trousers."""
    b = Box(w, h, d)
    hh, ww = b.side.shape[:2]
    length = np.clip(fringe(rng, ww, base, jag, drip), 0, hh)
    y = np.arange(hh)[:, None]
    mask = (hh - 1 - y < length) if up else (y < length)
    if holes:
        mask &= noise(rng, hh, ww, 1.8, 1.6) > holes
    art = mat.paint(rng, hh, ww)
    edge = mask & ~np.vstack([mask[1:], np.zeros((1, ww), bool)]) if not up else np.zeros_like(mask)
    art[edge] = step(art[edge], mat.ramp, -1)
    b.side[mask] = art[mask]
    if top:
        (b.bottom if up else b.top)[:] = mat.paint(rng, b.d, b.w, True, .1)
    return b


def stamp(view, art, colors, x=0, y=0, flip=False):
    """Draw an ASCII sprite. A dot or space leaves the pixel alone, '_' erases it."""
    rows = [r for r in art.strip('\n').split('\n')]
    for j, row in enumerate(rows):
        row = row.strip()
        if flip:
            row = row[::-1]
        for i, c in enumerate(row):
            if c in '. ' or not (0 <= y + j < view.shape[0] and 0 <= x + i < view.shape[1]):
                continue
            if c == '_':
                view[y + j, x + i] = 0
            else:
                view[y + j, x + i, :3], view[y + j, x + i, 3] = rgb(colors[c]), 255


def sprite(art, colors):
    rows = [r.strip() for r in art.strip('\n').split('\n')]
    out = np.zeros((len(rows), max(map(len, rows)), 4), np.uint8)
    stamp(out, art, colors)
    return out


def tint(b, color, amount):
    for view in (b.side, b.top, b.bottom):
        view[..., :3] = np.where(view[..., 3:] > 0, view[..., :3] * (1 - amount) + rgb(color) * amount, view[..., :3])
    return b


def speckle(rng, view, colors, density=.05, cluster=1):
    h, w = view.shape[:2]
    count = round(h * w * density / cluster)
    for _ in range(count):
        y, x = rng.integers(h), rng.integers(w)
        color = rgb(colors[rng.integers(len(colors))])
        for _ in range(cluster):
            if 0 <= y < h and 0 <= x < w and view[y, x, 3]:
                view[y, x, :3] = color
            if rng.random() < .5:
                y += rng.choice((-1, 1))
            else:
                x += rng.choice((-1, 1))


def cracks(rng, b, colors, count=3, length=9):
    """Branching seams that cross box edges. First colour is the core, second the rim."""
    h, w = b.side.shape[:2]
    for _ in range(count):
        x, y = int(rng.integers(w)), int(rng.integers(max(1, h // 2)))
        for _ in range(length):
            if not 0 <= y < h:
                break
            b.side[y, x % w, :3] = rgb(colors[0])
            if len(colors) > 1 and rng.random() < .5 and b.side[y, (x + 1) % w, 3]:
                b.side[y, (x + 1) % w, :3] = rgb(colors[1])
            x, y = x + int(rng.choice((-1, 0, 0, 1))), y + int(rng.random() < .75)
    return b
