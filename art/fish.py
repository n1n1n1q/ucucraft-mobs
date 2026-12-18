"""The fishing plugin's 32 fish as 16x16 item sprites, drawn pixel by pixel.

Each fish is a grid of letters, head to the right, like the tropical fish in vanilla's inventory.
Capital letters are painted areas, shaded automatically from the silhouette (lit from the upper
left: top edges bright, bottom edges dark) on a five-step ramp per area; the dark first step of
each ramp outlines the fish. Lower-case and symbol letters are fixed pixels: eyes, gills, teeth,
glows. Letters listed in a fish's `loose` set are drawn outside the outline (whiskers, lures,
sparkles).

    python art/items.py <ucucraft-items>/src/main/resources/pack     (writes these with the other items)
    python art/fish.py <out-dir>                                      (a labelled preview sheet at 8x)
"""
import colorsys
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

S = 16


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _toward(h, target, amount):
    return (h + (((target - h + .5) % 1) - .5) * amount) % 1


def ramp(base):
    """Outline, dark, mid, light, highlight around a base colour: shadows lean blue, lights warm."""
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb(base)))
    out = []
    for dl, shift, ds in ((-.66, .18, 1.05), (-.3, .08, 1.05), (0, 0, 1), (.22, -.05, .95), (.45, -.08, .8)):
        hh = _toward(h, .66, shift) if shift > 0 else _toward(h, .14, -shift)
        ll = l * (1 + dl) if dl < 0 else l + (1 - l) * dl
        out.append(tuple(round(c * 255) for c in colorsys.hls_to_rgb(hh, min(1, max(0, ll)), min(1, s * ds))))
    return out


# Letters every fish shares, on top of its own palette.
COMMON = {
    'e': '#121419',          # eye
    'o': '#f4f6f2',          # eye white, glint
    'g': ('B', 1),           # gill line on the back
    'k': ('W', 1),           # gill line on the belly
    'f': ('F', 1),           # fin ray
    'm': ('B', 0),           # mouth
}


def draw(grid, ramps, pal=None, loose=(), outline=None):
    """Grid of letters -> RGBA array. ramps: name -> base colour; pal: letter -> ramp name,
    (ramp name, fixed step), '#rrggbb', or a function (x, y) -> base colour."""
    rows = [r.ljust(S, '.') for r in grid] + ['.' * S] * (S - len(grid))
    if len(rows) != S or any(len(r) != S for r in rows):
        raise ValueError('a fish grid is 16x16')
    ramps = {k: ramp(v) for k, v in ramps.items()}
    pal = {**COMMON, **{k: k for k in ramps if len(k) == 1}, **(pal or {})}
    loose = set(loose)
    mask = np.array([[c != '.' and c not in loose for c in r] for r in rows])

    def empty(x, y):
        return not (0 <= x < S and 0 <= y < S and mask[y, x])

    def ramp_at(spec, x, y):
        if callable(spec):
            return ramp(spec(x, y))
        return ramps[spec]

    img = np.zeros((S, S, 4), np.uint8)
    edge_ramp = np.full((S, S), None, dtype=object)
    for y in range(S):
        for x in range(S):
            ch = rows[y][x]
            if ch == '.' or ch in loose:
                continue
            spec = pal[ch]
            if isinstance(spec, str) and spec.startswith('#'):
                img[y, x] = (*rgb(spec), 255)
                edge_ramp[y, x] = ramps.get('B')
                continue
            if isinstance(spec, tuple):
                src = spec[0] if spec[0] in ramps else pal[spec[0]]
                r = ramp_at(src, x, y)
                img[y, x] = (*r[spec[1]], 255)
                edge_ramp[y, x] = r
                continue
            r = ramp_at(spec, x, y)
            up, left, down = empty(x, y - 1), empty(x - 1, y), empty(x, y + 1)
            if up and left:
                step = 4
            elif up or (left and not down):
                step = 3
            elif down:
                step = 1
            else:
                step = 2
            img[y, x] = (*r[step], 255)
            edge_ramp[y, x] = r
    out = img.copy()
    line = rgb(outline) if outline else None
    for y in range(S):
        for x in range(S):
            if mask[y, x]:
                continue
            for dx, dy in ((0, -1), (-1, 0), (0, 1), (1, 0)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < S and 0 <= yy < S and mask[yy, xx]:
                    r = edge_ramp[yy, xx]
                    out[y, x] = (*(line or (r[0] if r else (20, 20, 24))), 255)
                    break
            else:
                ch = rows[y][x]
                if ch in loose:
                    out[y, x] = (*rgb(pal[ch]), 255)
    return out


def recolour(grid, fn):
    """A full 16x16 copy of grid with each letter replaced by fn(x, y, letter)."""
    rows = [r.ljust(S, '.') for r in grid] + ['.' * S] * (S - len(grid))
    return [''.join(fn(x, y, c) for x, c in enumerate(r)) for y, r in enumerate(rows)]


FISH = {}


def fish(kind):
    def reg(fn):
        FISH[kind] = fn
        return fn
    return reg


# ------------------------------------------------------------------ shared shapes

TROUT = [
    '................',
    '................',
    '................',
    '................',
    '......FF........',
    '.T...BBBBBBB....',
    '.TT.BBBBBBBBB...',
    '.TTBBBBBBBgBeB..',
    '.TTBBBBBBBgBBBB.',
    '.TTWWWWWWWkWWWW.',
    '.TT.WWWWWWWWW...',
    '.T...FX..FX.....',
]

CARP = [
    '................',
    '................',
    '................',
    '.....FFFFF......',
    '....BBBBBBBBB...',
    '.T.BBBBBBBBBBB..',
    '.TTBBBBBBBBgBeB.',
    '..TBBBBBBBBgBBB.',
    '.TTWWWWWWWWkWWW.',
    '.T.WWWWWWWWWWW..',
    '....WWWWWWWWW...',
    '.....FF...FF....',
]

EEL = [
    '................',
    '................',
    '................',
    '................',
    '................',
    '................',
    '............BB..',
    '.....BBB....BeB.',
    '....BBBBB..BBWW.',
    '...BBWWWBBBBW...',
    '..BBW...WBBW....',
    '.TWW.....WW.....',
    '..FF............',
]

SWORD = [
    '................',
    '................',
    '.....F..........',
    '.T...FF.........',
    '.T....FF........',
    '..T...FF........',
    '..T..BBBBBB.....',
    '..TTBBBBBgeB....',
    '...TWWWWWkWWLLL.',
    '..TTWWWWWkWW....',
    '..T..WWWWWW.....',
    '..T....FF.......',
    '.T......F.......',
    '.T..............',
]


# ------------------------------------------------------------------ common

@fish('sprat')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '................',
        '.T......FF......',
        '.TT..BBBBBBBB...',
        '..TTBBBBBBgBeB..',
        '..TTPPPPPPkPPPP.',
        '.TT..WWWWWWWWW..',
        '.T......F.......',
    ], dict(B='#5b84a2', P='#9cc2d6', W='#d8e4ea', F='#a4b8c8', T='#7f9cb4'))


@fish('minnow')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '................',
        '................',
        '........F.......',
        '.T...BBBBBB.....',
        '.TTTBBBBBBBeB...',
        '..TTPPPPPPPPPP..',
        '.TTTWWWWWWWWW...',
        '.T...WWWWWW.....',
        '.......F........',
    ], dict(B='#87884e', P='#4a4a2a', W='#d6d2a2', F='#aaa470', T='#9a9660'))


@fish('perch')
def _():
    return draw([
        '................',
        '................',
        '........S.S.....',
        '....FF.SSSSS....',
        '....BBBBBBBBB...',
        '.R.BBPBPBPBBBB..',
        '.RRBBPBPBPBgBeB.',
        '..RBBPBPBPBgBBB.',
        '.RRWWPWPWWWkWWW.',
        '.R.WWWWWWWWWWW..',
        '....WWWWWWWWW...',
        '.....RR..RR.....',
    ], dict(B='#94a83e', P='#3c4a1a', W='#ecdc86', F='#b6a64a', S='#56662a', R='#e2643a'),
        pal={'o': '#f0d050'})


@fish('herring')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '.T......FF......',
        '.TT..BBBBBBBB...',
        '..TTBBBBBBBBeB..',
        '..TTPPPPPPPgPPP.',
        '..TTWWWWWWWkWWW.',
        '.TT..WWWWWWWWW..',
        '.T......FF......',
    ], dict(B='#2e5f8c', P='#8ab8d6', W='#e0e8ee', F='#88a2b6', T='#5a7a96'))


@fish('mackerel')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '.T..F..F..FF....',
        '.TT.BBBBBBBBBB..',
        '..TTPBBPBBPBBeB.',
        '..TTBPPBPPBPgBB.',
        '..TTWWWWWWWWkWW.',
        '.TT.WWWWWWWWWW..',
        '.T..F...F.......',
    ], dict(B='#2f8c86', P='#0f3436', W='#e0ecea', F='#4d7f86', T='#3a6a70'))


@fish('flounder')
def _():
    return draw([
        '................',
        '................',
        '......FfF.......',
        '....FfBBBfF.....',
        '...fBBBBBBBf....',
        '...FBPBBBBoeF...',
        '.T.fBBBQBPBoeF..',
        '.TTTBBPBBBBBBf..',
        '.T.FBBBBBPBQBf..',
        '...fBQPBBBBBF...',
        '....FBBBPBBf....',
        '.....FfFfFf.....',
    ], dict(B='#a08866', P='#5c4630', Q='#d8c6a0', F='#c8b08a', T='#a48e6a'), pal={'e': '#1a140e', 'o': '#efe4c8'})


# ------------------------------------------------------------------ uncommon

@fish('brook_trout')
def _():
    g = recolour(TROUT, lambda x, y, c: 'P' if c == 'B' and (x, y) in {(5, 6), (9, 6), (8, 7), (12, 6), (6, 5)}
                 else 'R' if c == 'B' and (x, y) in {(6, 7), (4, 8), (8, 8)} else c)
    return draw(g, dict(B='#5e7340', P='#bec68a', R='#e8443a', W='#ee8a4a', F='#d07a48', T='#7e8a52'),
                pal={'X': '#f4f2ea'})


@fish('catfish')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '......F.......~~',
        '.....FFBBB...~..',
        '.T..BBBBBBBBB...',
        '.TTBBBPBBBPeB...',
        '.TTBBBBBPBBBm.~.',
        '.TTWWWWWWWWWW..~',
        '.T..WWWWWWWWW..~',
        '....FFFFFF...~..',
        '..............~.',
    ], dict(B='#5c5040', P='#3a3026', W='#aa9c80', F='#4a4034', T='#52473a'), loose='~',
        pal={'~': '#5e5040'})


@fish('pike')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '................',
        '.T.FF...........',
        '.TTBBBBBBBBBBB..',
        '..TBPBBPBBPgBeB.',
        '..TWWPWWPWWkWmm.',
        '.TT.WWWWWWWW....',
        '.T.FF...........',
    ], dict(B='#5c7a38', P='#ccd47e', W='#e2dca2', F='#8a7a3c', T='#7c8a3c'), pal={'o': '#e8d070'})


@fish('sea_bass')
def _():
    return draw([
        '................',
        '................',
        '................',
        '.........S.S....',
        '.....FF.SSSS....',
        '.T..BBBBBBBBB...',
        '.TT.BBBBBBBBBB..',
        '..TTBBBBBBBgBeB.',
        '..TTPPPPPPPgPPP.',
        '..TTWWWWWWWkWWW.',
        '.TT.WWWWWWWWWW..',
        '.T...WWWWWWW....',
        '.......FF.......',
    ], dict(B='#5a6c80', P='#3a4654', W='#c2ccd6', F='#7a8898', S='#46525e', T='#66788a'))


@fish('red_snapper')
def _():
    return draw([
        '................',
        '................',
        '................',
        '.......SSS......',
        '.....SSSSSS.....',
        '....BBBBBBBBB...',
        '.T.BBBBBBBBBBB..',
        '.TTBBBBBBBBgBeB.',
        '..TWWWWWWWWkWWW.',
        '.TTWWWWWWWWWWW..',
        '.T..WWWWWWWWW...',
        '.....WWWWWW.....',
        '......FF.FF.....',
    ], dict(B='#d64a3c', W='#f6aa98', F='#e8604c', S='#c23c32', T='#d8503e'), pal={'e': '#6a0c0c'})


@fish('eel')
def _():
    return draw(EEL, dict(B='#5a5430', W='#b0a46a', F='#3e3a20', T='#3e3a20'))


@fish('blind_cavefish')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '......FFF.......',
        '.T..BBBBBBBB....',
        '.TTBBBBBBBGBsB..',
        '.TTBBBBBBBGBBBB.',
        '.TTWWQQWWWGWWWW.',
        '.T..WWWWWWWWW...',
        '......FF.F......',
    ], dict(B='#ecc6c6', W='#f8e6e2', F='#f2d4d4', T='#eccaca', G='#e06c7c', Q='#d4a0a8'),
        pal={'s': ('B', 1)})


@fish('oasis_tilapia')
def _():
    return draw([
        '................',
        '................',
        '................',
        '....RRRRRRR.....',
        '...FFFFFFFFFF...',
        '.RTBBPBBPBBBBB..',
        '.RTBBPBBPBBdoeB.',
        '.RTBBPBBPBBgBBB.',
        '.RTWWPWWPWWkWWW.',
        '.RTWWWWWWWWWWW..',
        '...WWWWWWWWWW...',
        '....FFFFFF......',
        '....RRRR........',
    ], dict(B='#a69670', P='#867852', W='#d2c6a2', F='#8a7c5a', T='#8a7c5a', R='#d85a44'),
        pal={'d': '#2a241a'})


@fish('coral_parrotfish')
def _():
    return draw([
        '................',
        '................',
        '................',
        '.....FFFFFF.....',
        '.T...BBBBBBBB...',
        '.TT.BBPBPBPBBBB.',
        '..TBBPBPBPBgBeB.',
        '..TBBBPBPBPgBBK.',
        '..TWWWWWWWWkWWK.',
        '.TT.WWWWWWWWWW..',
        '.T...WWWWWWWW...',
        '......FFFF......',
    ], dict(B='#38baaa', P='#f290b2', W='#86dcc6', F='#f06a98', T='#f06a98', K='#f2eed8'),
        pal={'o': '#f6e070'})


@fish('lanternfish')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '................',
        '................',
        '.T......F.......',
        '.TT..BBBBBBB....',
        '..TTBBBBBBgeeB..',
        '..TTWWWWWWkeoWW.',
        '.TT.WLWLWLWLWW..',
        '.T.....F........',
    ], dict(B='#24324c', W='#3a4c6a', F='#3a4862', T='#2e3c58'), pal={'L': '#a8f6ff', 'o': '#c8faff'})


# ------------------------------------------------------------------ rare

@fish('arctic_char')
def _():
    g = recolour(TROUT, lambda x, y, c: 'P' if c == 'B' and (x, y) in {(6, 6), (9, 6), (4, 7), (8, 7), (6, 8), (11, 6)} else c)
    return draw(g, dict(B='#5e7488', P='#f2c8b0', W='#e45e3a', F='#d8583a', T='#5a6a7a'), pal={'X': '#f4f2ec'})


@fish('sturgeon')
def _():
    return draw([
        '................',
        '................',
        '................',
        '................',
        '.T..............',
        '.TT.............',
        '..TT.F..........',
        '...TBPBPBPBPBP..',
        '...BBBBBBBBBeBB.',
        '..TWPWPWPWPWWWW.',
        '.TT.WWWWWWWWW...',
        '...........~~...',
    ], dict(B='#686a5e', P='#dcd8c2', W='#cfcab4', F='#5a5a50', T='#5e5f54'), loose='~', pal={'~': '#3a3a30'})


@fish('halibut')
def _():
    return draw([
        '................',
        '.......FfF......',
        '.....FfBBBfF....',
        '....fBBBBBBBf...',
        '.T.FBBPBBBQBBF..',
        '.TTfBBBBBBBoeBf.',
        '..TFBQBBBPBBoeF.',
        '..TTBBBPBBBBBBf.',
        '..TTBBBBBBPBQBF.',
        '..TfBBPBBBBBBBf.',
        '.TTFBBBBQBBBBF..',
        '.T..fBBBBBPBf...',
        '.....FfBBBfF....',
        '.......FfF......',
    ], dict(B='#6c6046', P='#463e2c', Q='#a49474', F='#8a7c5c', T='#7a6c4e'), pal={'o': '#d8ccaa'})


@fish('bluefin_tuna')
def _():
    return draw([
        '................',
        '................',
        '.T..............',
        '.TT.....F.......',
        '..T....FFF......',
        '..T...BBBBBB....',
        '..TTYBBBBBBBBB..',
        '...TBBBBBBBgBeB.',
        '...TPPPPPPPkPPP.',
        '..TTYWWWWWWWWW..',
        '..T...WWWWWW....',
        '..T....FFF......',
        '.TT.....F.......',
        '.T..............',
    ], dict(B='#1c3466', P='#7c94b4', W='#d4dce4', F='#2a3e6a', T='#22386a', Y='#f2c83a'))


@fish('ember_carp')
def _():
    def paint(x, y, c):
        if (x, y) in {(6, 6), (9, 8), (5, 9), (8, 5)}:
            return 'y'
        if (x, y) in {(10, 5), (4, 7), (7, 9)}:
            return 'P'
        if c == 'B' and (x + y) % 2 == 0 and x < 11:
            return 'Q'
        return c
    return draw(recolour(CARP, paint), dict(B='#d44a22', Q='#ee7a36', W='#f6a23a', F='#f07a2a', T='#f6b23a', P='#6a1c10'),
                pal={'y': '#ffe88a', 'o': '#ffe070'})


@fish('golden_carp')
def _():
    g = recolour(CARP, lambda x, y, c: 'Q' if c in 'BW' and (x + y) % 2 == 0 and x < 11 else c)
    g[1] = '..*.........*...'
    g[12] = '..............*.'
    return draw(g, dict(B='#e0a420', Q='#f8d860', W='#f6d46a', F='#f0c040', T='#f6d050'), loose='*',
                pal={'*': '#fff6c0', 'm': '#8a5a10'})


@fish('geode_loach')
def _():
    return draw([
        '................',
        '................',
        '................',
        '.......c........',
        '.......CD..c....',
        '....c..CD.CD....',
        '....CD.CD.CD....',
        '..TBBBBBBBBBBB..',
        '.TTBPBBPBBPBBeB.',
        '.TTWWWWWWWWWWWW.',
        '..TWWWWWWWWWW.~.',
        '......F......~..',
    ], dict(B='#7a58b4', P='#5a3a92', W='#dcc8f2', F='#9a7ad0', T='#8a68c4', C='#b88cff'), loose='~',
        pal={'C': ('C', 3), 'D': ('C', 1), 'c': ('C', 4), '~': '#4a3270'})


@fish('blood_piranha')
def _():
    return draw([
        '................',
        '................',
        '................',
        '......FF........',
        '.....BBBBBB.....',
        '....BBBBBBBBB...',
        '.T.BBPBBBBBBBB..',
        '.TTBBBBBPBBgBeB.',
        '.TTBBBBBBBBgBBt.',
        '.TTWWWWWWWWkWWW.',
        '.T.WWWWWWWWWWW..',
        '....WWWWWWWWW...',
        '....FFWWWWW.....',
    ], dict(B='#878c96', P='#c8ccd4', W='#c42828', F='#5a2a2a', T='#4a2626'), pal={'e': '#ff2a1a', 't': '#f6f2e0'})


# ------------------------------------------------------------------ epic

@fish('swordfish')
def _():
    return draw(SWORD, dict(B='#3a3a6c', W='#c8cee0', F='#2e3058', T='#2a2c52', L='#8a8aac'))


@fish('storm_marlin')
def _():
    g = [
        '................',
        '................',
        '.....SSSSS......',
        '.T..SSSSSSS.....',
        '.T..SzSSSSSS....',
        '..T..SSSSSSS....',
        '..T..BBYBBYB....',
        '..TTBBYBBYBeB...',
        '...TWWWYWWYWWLL.',
        '..TTWWYWWYWWW...',
        '..T..WWWWWWW....',
        '..T....FF.......',
        '.T......F.......',
        '.T..............',
    ]
    return draw(g, dict(B='#2c3c54', W='#9aa8b8', F='#38506e', T='#2a3a50', S='#3a5c86', L='#7a8aa0', Y='#f6e85a'),
                pal={'z': '#fff8a0', 'o': '#f6ea5a'})


@fish('aurora_char')
def _():
    g = recolour(TROUT, lambda x, y, c: 'G' if c == 'B' and (x, y) in {(6, 6), (9, 6), (4, 7), (8, 7), (6, 8)} else c)
    g[2] = '.............*..'
    g[3] = '.*..............'
    stops = [rgb(c) for c in ('#3cc890', '#40b8c0', '#6a8ae8', '#9a6ae6', '#c070d8')]

    def hue(x, light):
        f = min(.999, max(0., (x - 1) / 13)) * (len(stops) - 1)
        a, b = np.array(stops[int(f)]), np.array(stops[int(f) + 1])
        c = a + (b - a) * (f - int(f))
        c = c + (255 - c) * light
        return '#%02x%02x%02x' % tuple(int(v) for v in c)
    return draw(g, dict(B='#40b8c0', W='#c0a0f0', F='#8a6ae0', T='#5ac8a0', G='#b0fff0'), loose='*',
                pal={'B': lambda x, y: hue(x, 0), 'W': lambda x, y: hue(x, .45), 'G': ('G', 3), '*': '#d8fff4', 'X': '#f4f0ff'})


@fish('eclipse_eel')
def _():
    g = recolour(EEL, lambda x, y, c: 'P' if c in 'BW' and x in (3, 6, 9) else c)
    return draw(g, dict(B='#1e1c26', W='#2e2a38', F='#141218', T='#141218', P='#f0c850'), pal={'e': '#fff2a0'})


# ------------------------------------------------------------------ legendary

@fish('wreck_grouper')
def _():
    return draw([
        '................',
        '................',
        '......FFFFF.....',
        '.....BBBBBBBB...',
        '....BBPBBBRBBB..',
        '.TTBBBBBPBBBBBB.',
        '.TTBPBBBBBBgBeB.',
        '.TTBBBPBBPBgBBB.',
        '.TTBBBBBBBBgmmm.',
        '.TTWWWPWWWWkWWL.',
        '.TTWWWWWRWWWWW..',
        '....WWWWWWWWW...',
        '....FF.FFFF.....',
    ], dict(B='#6a5638', P='#443620', W='#b8a078', F='#5a4a30', T='#5e4c32', R='#b8642e', L='#8a6a48'),
        pal={'o': '#d8c090'})


@fish('fjord_kingfish')
def _():
    return draw([
        '................',
        '..............*.',
        '.T..............',
        '.TT.....K.K.....',
        '..T.....FFF.....',
        '..TT..BBBBBBBB..',
        '...TBBBBBBBBgeB.',
        '...TPPPPPPPPkPP.',
        '...TWWWWWWWWkWW.',
        '..TT..WWWWWWWW..',
        '..T......FF.....',
        '.TT.............',
        '.T..............',
    ], dict(B='#2c4e88', P='#9cc4ec', W='#dce8f4', F='#4a6ea6', T='#3a5a92', K='#f2c84a'), loose='*',
        pal={'*': '#fff4c0'})


@fish('coral_queen')
def _():
    return draw([
        '................',
        '...F............',
        '...FF...........',
        '....FFF....K....',
        '.....FFF..KKK.*.',
        '.T...BBBBBBBB...',
        '.TT.BPBBPBBBB...',
        '.TTTBPBBPBBBeB..',
        '.TTTBPBBPBBBBBB.',
        '.TT.BPBBPBBBBB..',
        '.T...BBBBBBBB...',
        '.....FFF........',
        '....FFF.........',
        '...FF...........',
        '...F............',
    ], dict(B='#f07aa2', P='#3ed2c6', F='#42d8c8', T='#42d8c8'), loose='*',
        pal={'*': '#fff6d0', 'o': '#ffffff', 'K': '#f8d850'})


@fish('abyss_angler')
def _():
    return draw([
        '................',
        '...........~~O..',
        '..........~..Oo.',
        '.........~...O..',
        '................',
        '.....BBBBBB.....',
        '....BBBBBBBBB...',
        '.T.BBBBBBBBeBB..',
        '.TTBBBBBBBBBBBB.',
        '.TTBBBBBBBBMfMf.',
        '.TTWWWWWWWWMMfM.',
        '.T.WWWWWWWWWWWW.',
        '....WWWWWWWWW...',
        '......FF..FF....',
    ], dict(B='#1e2a44', W='#2c3a58', F='#1a2238', T='#1a2238', M='#4a1830'), loose='~Oo',
        pal={'~': '#3a4a6a', 'O': '#60e0f0', 'o': '#d8ffff', 'e': '#c8f8ff', 'f': '#e8ecf0', 'M': ('M', 2)})


# ------------------------------------------------------------------ export

def images():
    """Pack path (under assets/ucucraft/textures/) -> RGBA array, one per fish."""
    return {f'item/fish/{kind}.png': fn() for kind, fn in FISH.items()}


def png(array):
    buf = io.BytesIO()
    Image.fromarray(np.asarray(array, np.uint8), 'RGBA').save(buf, 'PNG', optimize=True)
    return buf.getvalue()


def export(write):
    """Writes the fish textures through items.export's write(rel, data). UcucraftItems writes their
    models and item definitions itself, from each fish's placeholder entry in config.yml."""
    for rel, img in images().items():
        write('textures/' + rel, png(img))


def preview(out, scale=8, columns=8):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    imgs = list(images().items())
    cell = S * scale + 12
    rows = (len(imgs) + columns - 1) // columns
    sheet = Image.new('RGBA', (columns * cell, rows * (cell + 14)), (139, 139, 139, 255))
    pen = ImageDraw.Draw(sheet)
    for i, (rel, img) in enumerate(imgs):
        x, y = (i % columns) * cell, (i // columns) * (cell + 14)
        pen.rectangle([x + 4, y + 4, x + cell - 5, y + cell - 5], fill=(198, 198, 198, 255))
        sheet.alpha_composite(Image.fromarray(img, 'RGBA').resize((S * scale, S * scale), Image.NEAREST), (x + 6, y + 6))
        pen.text((x + 6, y + cell - 2), rel.split('/')[-1][:-4], fill=(20, 20, 20, 255))
    sheet.save(out / 'fish.png')
    return out / 'fish.png'


if __name__ == '__main__':
    print(preview(sys.argv[1] if len(sys.argv) > 1 else '.'))
