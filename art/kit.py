"""Shared palette of materials and the registry used by the design files."""
from core import Box, Model
from paint import *
from paint import Mat as M
from parts import *
from rigs import *
from rigs import Rig, finish

DESIGNS = {}


def mob(name, **motion):
    def register(fn):
        slug = name.lower().replace(' ', '_')
        assert slug not in DESIGNS, slug
        DESIGNS[slug] = (fn, motion)
        return fn
    return register


# Undead flesh by climate.
GREEN = M('#6f9a4f'); OLIVE = M('#7d8a4a'); MOSSY = M('#66803f'); GREY = M('#8d9388'); ASH = M('#9a9690')
TAN = M('#b89a66'); SALT = M('#cfc3ab'); BLUE = M('#6f9aa3'); TEAL = M('#4f8d83'); PALE = M('#c9c6bd')
RUST = M('#a3603f'); UMBER = M('#6f5138'); ROSE = M('#a8676a'); NIGHT = M('#4d5578')
# Cloth and leather.
LINEN = M('#d3c39c', 'cloth'); HEMP = M('#b09765', 'cloth'); DENIM = M('#4a628a', 'cloth'); WOOL = M('#e2ded2', 'cloth')
LEATHER = M('#7a4f30', 'cloth', .8); DARKLEATHER = M('#4b3425', 'cloth', .8); ROPE = M('#c2a268', 'wrap')
BROWN = M('#5f4630', 'cloth'); INK = M('#2f3142', 'cloth'); RED = M('#a23b35', 'cloth'); FOREST = M('#4a6b3a', 'cloth')
# Natural stuff.
STRAW = M('#e0bd5c', 'fur'); WICKER = M('#c79b4d', 'plank'); OAK = M('#6d5233', 'bark'); DARKOAK = M('#46321f', 'bark'); SPRUCE = M('#4e3826', 'bark')
BIRCH = M(gradient('#33302e', '#8b857a', '#cfc8b8', '#e4dfd0', '#efebdf', '#f8f5ec'), 'birch'); LOG = M('#a98350', 'plank')
MOSS = M('#5f8238', 'moss'); DARKMOSS = M('#41592c', 'moss'); LEAF = M('#558b36', 'leaf'); GRASS = M('#6fa843', 'fur'); LICHEN = M('#a9b58b', 'moss')
BONE = M('#d8d2bd', 'bone'); OLDBONE = M('#b9ad8c', 'bone'); GREYBONE = M('#b4b4b0', 'bone'); HORN = M('#cdbb95', 'bone'); DARKHORN = M('#6f5f4c', 'bone')
STONE = M('#85868a', 'stone'); DARKSTONE = M('#55565e', 'stone'); SLATE = M('#4b5563', 'stone'); BASALT = M('#3d3b42', 'stone')
IRON = M('#a9adb3', 'metal'); DARKIRON = M('#4a4d57', 'metal'); GOLD = M('#e6b53c', 'metal'); COPPER = M('#c26b45', 'metal'); BRASS = M('#b98d3e', 'metal')
PATINA = M('#4fa08a', 'metal', accent=M('#b8714a', 'metal'), density=.22)
ICE = M('#93c4ec', 'ice', hue=2) if False else M(gradient('#4a7fc0', '#6ba3db', '#92c5ee', '#b9dff8', '#dcf2fd', '#f6fdff'), 'ice')
SNOW = M(gradient('#a9c3da', '#c6dae8', '#dfebf3', '#eff6fa', '#ffffff'), 'snow')
MUSHSTEM = M('#d9cdb4', 'bone'); GILL = M('#cdb894', 'plank')

WOOD_FACE = """
........
.kk..kk.
..kkkk..
.ew..we.
..k..k..
...kk...
.kkkkkk.
..kkkk.."""
TOOTH_FACE = """
........
........
.bb..bb.
.ew..we.
...nn...
.kkkkkk.
.lklklk.
..kkkk.."""
DEEP_FACE = """
........
........
.kk..kk.
.kw..wk.
.kk..kk.
...nn...
..kkkk..
........"""
MASK_FACE = """
........
........
........
.ee..ee.
.ew..we.
........
..mmmm..
........"""
GOLEM_FACE = """
........
kkkkkkkk
........
.ew..we.
........
........
..kkkk..
........"""
SAD_CREEPER = """
........
........
.ke..ek.
.ep..pe.
...ee...
..eeee..
..e..e..
........"""
WIDE_CREEPER = """
........
........
.ee..ee.
.pp..pp.
...ee...
.eeeeee.
.eeeeee.
.ee..ee."""
JACK_CREEPER = """
........
.e....e.
.ee..ee.
.ppeepp.
...ee...
.e.ee.e.
.eeeeee.
..e..e.."""
GLARE = """
........
.k....k.
.ee..ee.
.ep..pe.
...ee...
..eeee..
.eeeeee.
.e....e."""
