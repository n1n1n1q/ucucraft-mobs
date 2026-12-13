"""Hides painted the way the newer animals are: five tones, light that follows the body, and short dabs where
two tones meet. The grain breaks the edges of a shape, it never covers the shape."""
import numpy as np

from core import Box
from paint import Mat, gradient, noise, rgb, stamp

IVORY = Mat(gradient('#a58a62', '#cbb48a', '#e6d5ae', '#f5ead0', '#fffaec'), 'bone')

# Grain of each coat: (strength, height, width) of a dab.
GRAIN = dict(hide=(.23, 1.25, 1.8), fur=(.46, 2.5, 1.02), shag=(.66, 3.4, 1.02), down=(.34, 1.5, 1.2), bone=(.22, 3., 1.))


def tones(rng, kind, h, w):
    strength, sy, sx = GRAIN[kind]
    return (noise(rng, h, w, sy, sx) - .5) * strength + (noise(rng, h, w, 4, 4) - .5) * .20


def lay(mat, tone):
    n = len(mat.ramp)
    out = np.full(tone.shape + (4,), 255, np.uint8)
    out[..., :3] = mat.ramp[np.clip((tone * n).astype(int), 0, n - 1)]
    return out


def hide(rng, mat, w, h, d, kind='hide', top=.80, low=.24, folds=(), spine=0., round_=.14, under=.08):
    """A whole cube lit from above.

    folds: (view, across, down, step, depth) draws the arcs of skin around a shoulder, hip or cheek."""
    b = Box(w, h, d)
    v = (np.arange(b.h) / max(1, b.h - 1))[:, None]
    for view in (b.right, b.front, b.left, b.back):
        hh, ww = view.shape[:2]
        if not hh or not ww:
            continue
        u = np.abs((np.arange(ww) + .5) / ww * 2 - 1)[None]
        # Lit shoulder, long even flank, then the turn under the belly.
        tone = top + (low - top) * (.35 * v + .65 * v ** 2.2)
        tone = tone - round_ * np.clip(u - .72, 0, 1) / .28 * (ww > 4)
        view[:] = lay(mat, np.clip(tone + tones(rng, kind, hh, ww), 0, .999))
    for name, across, down, step, depth in folds:
        view = getattr(b, name)
        hh, ww = view.shape[:2]
        y, x = np.mgrid[:hh, :ww]
        r = np.hypot((x + .5 - across * ww), (y + .5 - down * hh) * 1.25)
        ring = (np.floor(r) % step == 0) & (r > 2) & (r < depth) & (y + .5 > down * hh - 1) & (rng.random(r.shape) < .86)
        view[ring] = shade(view[ring][None], mat, -1)[0]
    if b.top.size:
        x = np.abs((np.arange(b.w) + .5) / b.w * 2 - 1)[None]
        ridge = spine * (x < .22)
        b.top[:] = lay(mat, np.clip(top + .12 - .16 * np.clip(x - .6, 0, 1) - ridge + tones(rng, kind, b.d, b.w), 0, .999))
        b.bottom[:] = lay(mat, np.clip(under + tones(rng, kind, b.d, b.w) * .5, 0, .999))
    return b


def shade(pixels, mat, by):
    """Move pixels of this coat along its ramp."""
    flat = pixels.reshape(-1, 4).copy()
    gap = np.abs(flat[:, None, :3].astype(int) - mat.ramp[None].astype(int)).sum(-1)
    i, ok = gap.argmin(1), gap.min(1) < 6
    flat[ok, :3] = mat.ramp[np.clip(i + by, 0, len(mat.ramp) - 1)][ok]
    return flat.reshape(pixels.shape)


def tufts(rng, w, length, jag, tooth=2):
    """Lengths of hanging locks, each lock one to three pixels wide with a pointed end."""
    out = []
    while len(out) < w:
        n = int(rng.integers(1, tooth + 2))
        far = length - rng.random() * jag
        out += [far - abs(i - (n - 1) / 2) * 1.2 for i in range(n)]
    return np.round(np.array(out[:w])).astype(int)


def pelt(rng, mat, w, h, d, length, jag=3, kind='shag', top=.86, low=.18, cap=True, tip=None, tooth=2):
    """An outer layer of long hair, moss or snow with a ragged hem. Everything below the hem is cut away."""
    b = Box(w, h, d)
    hh, ww = b.side.shape[:2]
    reach = np.clip(tufts(rng, ww, length, jag, tooth), 1, hh)
    y = np.arange(hh)[:, None]
    v = y / np.maximum(1, reach - 1)
    b.side[:] = lay(mat, np.clip(top + (low - top) * v ** 1.5 + tones(rng, kind, hh, ww), 0, .999))
    if tip is not None:
        ends = (y >= reach - 1 - (reach % 3 == 0)) & (rng.random(ww) < .45)[None]
        b.side[ends, :3] = tip.ramp[-2]
    b.side[y >= reach] = 0
    if cap:
        b.top[:] = lay(mat, np.clip(top + tones(rng, kind, b.d, b.w), 0, .999))
    return b


def strand(rng, mat, w, h, jag=3, kind='shag', top=.8, low=.2, tip=None):
    """The same hair on a flat card."""
    return pelt(rng, mat, w, h, 0, h, jag, kind, top, low, False, tip).front.copy()


def tusk(rng, mat, w, h, d, along='z', root=0):
    """Ivory: dark at the gum, pale to the point. `root` is the end that sits in the jaw."""
    b = Box(w, h, d)
    grain = lambda a: (noise(rng, *a.shape[:2], 3, 1) - .5) * .25
    line = lambda n: np.linspace(.12, .95, n) if not root else np.linspace(.95, .12, n)
    if along == 'z':   # root at +z (back), point at -z (front)
        b.right[:] = lay(mat, np.clip(line(b.d)[None] + grain(b.right), 0, .999))
        b.left[:] = lay(mat, np.clip(line(b.d)[None, ::-1] + grain(b.left), 0, .999))
        b.top[:] = lay(mat, np.clip(line(b.d)[::-1][:, None] + .08 + grain(b.top), 0, .999))
        b.bottom[:] = lay(mat, np.clip(line(b.d)[::-1][:, None] - .25 + grain(b.bottom), 0, .999))
        b.front[:], b.back[:] = lay(mat, np.full((b.h, b.w), .95 if not root else .1)), lay(mat, np.full((b.h, b.w), .1 if not root else .95))
    else:              # root at the bottom, point at the top
        b.side[:] = lay(mat, np.clip(line(b.h)[::-1][:, None] + grain(b.side), 0, .999))
        b.top[:], b.bottom[:] = lay(mat, np.full((b.d, b.w), .95)), lay(mat, np.full((b.d, b.w), .1))
    return b


def upright(rng, w, h, d):
    """The risen half of a tusk: it goes on getting paler toward the point."""
    b = tusk(rng, IVORY, w, h, d, 'y')
    b.side[-3:, :, :3] = IVORY.ramp[-2]
    b.side[:2, :, :3] = IVORY.ramp[-1]
    return b


def hoof(b, colors, rows=1, toes=3):
    """Dark sole with lighter nails on the front and sides."""
    b.side[b.h - rows:, :, :3] = rgb(colors[0])
    b.bottom[..., :3] = rgb(colors[0])
    for view in (b.right, b.front, b.left):
        n = view.shape[1]
        for i in range(toes):
            x = round((i + .5) * n / toes - 1)
            view[b.h - 2:b.h, max(0, x):x + 2, :3] = rgb(colors[1])
            view[b.h - 2, max(0, x):x + 2, :3] = rgb(colors[2])
    return b


def face(view, art, colors, x=0, y=0):
    stamp(view, art, colors, x, y)
