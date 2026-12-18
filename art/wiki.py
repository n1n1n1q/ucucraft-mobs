"""Build the UCUCraft wiki, served by GitHub Pages from ucucraft/ucucraft.github.io.

    python art/wiki.py --out <site folder> [--repos <folder with the sibling repos>]

For now the wiki is the 3D models drawn in this art kit, each turnable in the browser:
  creatures/  every mob, animal and mount (the field guide without the ships)
  ships/      the pirate fleet, with crews on deck and the captured block builds
  items/      season and weather items, crops at each stage, seeds, harvests and dishes
and a home page linking them. Item facts come from the sibling repos' configs and language files:
ucucraft-items (names, lore, food, recipes), ucucraft-weather (warmth, finds), ucucraft-farming (where crops
grow) and this repo (which mobs drop what). A missing repo only leaves its facts out.

The site repo's workflow runs this on every change to the source repos. Run it by hand to preview.
"""
import argparse
import datetime
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'tools')]

import build  # noqa: E402  (draws every mob and ship)
import build_pack  # noqa: E402
import items  # noqa: E402

SEASON_ITEMS = list(items.ITEMS)
import farm  # noqa: E402,F401  (registers the crops, seeds, produce and dishes)
from render import Scene  # noqa: E402

PAGES = [('', 'UCUCraft wiki'), ('creatures/', 'Creatures'), ('ships/', 'Ships'), ('items/', 'Items')]
DISHES = ['rice_bowl', 'chili_stew', 'garden_salad', 'roasted_corn', 'hot_tea', 'iced_tea', 'coffee']
STAGES = ['sprout', 'young', 'growing']
# Category, sky top, sky low, ground under the item.
POOLS = dict(head=('Hats', '9fc6e4 f2e9d6 8a6a4a'), worn=('Clothing', 'a8c4dc efe7dc 7a6450'),
             held=('Tools and instruments', '86b3d6 e6eef0 7b8a94'), gem=('Weather finds', '3b4270 a994c4 4e4b5c'),
             crop=('Crops', '7db9e8 dcefe0 6b4a2e'), seeds=('Seeds', '8fc3e4 e8f0dc 6b4a2e'),
             produce=('Harvest', '8cc7e6 f7e6b8 a0784a'), dish=('Kitchen', 'd9b28a f8e8cc 8a5a3a'))
KIND = dict(head='Hat, worn on the head', worn='Clothing', held='Held in either hand', gem='Find',
            seeds='Seed: plant it on farmland', produce='Harvest', dish='Dish')
SLOT = dict(chest='worn on the body', feet='worn on the feet', head='worn on the head', legs='worn on the legs')
FINDS = {'meteoric-iron': ('meteoric_iron', 'meteors that land in a meteor shower'),
         'pumice': ('pumice', 'lava bombs from a volcanic eruption'),
         'obsidian-glass': ('obsidian_glass', 'lava bombs from a volcanic eruption'),
         'fulgurite': ('fulgurite', 'lightning striking sand, red sand or gravel'),
         'aurora-shard': ('aurora_shard', 'drifting down to players outdoors under an aurora at night, once a minute')}
MATERIALS = dict(POTION='Water Bottle', BOWL='Bowl', GLASS_BOTTLE='Glass Bottle', ICE='Ice', BREAD='Bread')


def yml(path):
    try:
        return yaml.safe_load(Path(path).read_text()) or {}
    except (OSError, yaml.YAMLError):
        return {}


def plain(text):
    return re.sub(r'<[^>]+>', '', text or '').strip()


def pct(chance):
    return f'{chance * 100:g}%'


def commit(repo):
    try:
        return subprocess.run(['git', '-C', str(repo), 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


# ------------------------------------------------------------------ items

class Facts:
    """Everything the other repos say about the items."""

    def __init__(self, repos):
        items_res = repos / 'ucucraft-items/src/main/resources'
        lang = yml(items_res / 'lang/en.yml')
        config = yml(items_res / 'config.yml')
        self.names = {k: plain(v) for k, v in (lang.get('item-names') or {}).items()}
        self.lore = {k: ' '.join(plain(x) for x in v) for k, v in (lang.get('item-lore') or {}).items()}
        self.defs = config.get('items') or {}
        self.recipes = [r for r in (config.get('recipes') or {}).values() if isinstance(r, dict) and r.get('enabled', True)]
        self.gear = (yml(repos / 'ucucraft-weather/src/main/resources/config.yml').get('gear') or {})
        farming = yml(repos / 'ucucraft-farming/src/main/resources/config.yml')
        self.crops = farming.get('crops') or {}
        flang = yml(repos / 'ucucraft-farming/src/main/resources/lang/en.yml')
        self.crop_names = flang.get('crops') or {}
        self.regions = flang.get('regions') or {}
        self.belts = flang.get('belts') or {}
        mobs = yml(HERE.parent / 'src/main/resources/config.yml').get('item-drops') or {}
        self.drops = (mobs.get('drops') or {}) if mobs.get('enabled', True) else {}
        self.mobs = {m.slug: m for m in build_pack.roster()}

    def name(self, id):
        return self.names.get(id) or id.replace('_', ' ').title()

    def ingredient(self, spec):
        if isinstance(spec, str):
            return MATERIALS.get(spec, spec.replace('_', ' ').title())
        if 'item' in spec:
            return self.name(spec['item'])
        return MATERIALS.get(spec.get('material', '?'), spec.get('material', '?').replace('_', ' ').title())

    @staticmethod
    def ingredients(recipe):
        if recipe.get('type') == 'shaped':
            keys = recipe.get('ingredients') or {}
            counts = {}
            for row in recipe.get('shape') or []:
                for ch in row:
                    if ch in keys:
                        counts[ch] = counts.get(ch, 0) + 1
            return [(keys[k], n) for k, n in counts.items()]
        if recipe.get('type') in ('furnace', 'smoker', 'blasting', 'campfire'):
            return [(recipe.get('input'), 1)]
        out = []
        for spec in recipe.get('ingredients') or []:
            for i, (s, n) in enumerate(out):
                if s == spec:
                    out[i] = (s, n + 1)
                    break
            else:
                out.append((spec, 1))
        return out

    def made_from(self, id):
        lines = []
        for r in self.recipes:
            result = r.get('result') or {}
            if result.get('item') != id:
                continue
            parts = [f'{n} {self.ingredient(s)}' if n > 1 else self.ingredient(s) for s, n in self.ingredients(r)]
            how = 'Smelt ' if r.get('type') == 'furnace' else 'Craft from '
            lines.append(how + ' + '.join(parts) + (f" (makes {result['amount']})" if result.get('amount', 1) > 1 else ''))
        return '. '.join(lines)

    def used_in(self, id):
        out = []
        for r in self.recipes:
            if any(isinstance(s, dict) and s.get('item') == id for s, _ in self.ingredients(r)):
                result = r.get('result') or {}
                out.append(self.name(result['item']) if 'item' in result else self.ingredient(result))
        return ', '.join(dict.fromkeys(out))

    def dropped_by(self, id):
        out = []
        for key, table in self.drops.items():
            chance = (table or {}).get(id)
            if not chance:
                continue
            if key.startswith('pool:'):
                who = key[5:].replace('_', ' ').title() + ' mobs'
            else:
                mob = self.mobs.get(key)
                who = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', mob.name) if mob else key.replace('_', ' ').title()
            out.append(f'{who} ({pct(chance)})')
        for key, (item_id, where) in FINDS.items():
            chance = (self.gear.get('drops') or {}).get(key)
            if item_id == id and chance:
                out.append(f'{pct(chance)} from {where}')
        return ', '.join(out)

    def warmth(self, id):
        comfort = self.gear.get('comfort') or [12, 24]
        bits = []
        for spec in ((self.gear.get('worn') or {}).get(id), (self.gear.get('held') or {}).get(id)):
            if not spec:
                continue
            if spec.get('cold'):
                bits.append(f"{spec['cold']:+g} °C felt when colder than {comfort[0]} °C")
            if spec.get('heat'):
                bits.append(f"{spec['heat']:+g} °C felt when hotter than {comfort[1]} °C" + (' outdoors by day' if spec.get('sun') else ''))
        food = (self.gear.get('food') or {}).get(id)
        if food:
            for k, when in (('cold', 'cold'), ('heat', 'hot')):
                if food.get(k):
                    bits.append(f"{food[k]:+g} °C felt for {food.get('minutes', 4):g} minutes while {when}")
        if id == 'waterskin' and self.gear.get('waterskin'):
            w = self.gear['waterskin']
            bits.append(f"{w.get('cooling', -6):+g} °C felt for {w.get('minutes', 4):g} minutes per sip, {w.get('sips', 4)} sips")
        return '; '.join(bits)

    def food(self, id):
        f = (self.defs.get(id) or {}).get('food')
        if not isinstance(f, dict):
            return ''
        n = f.get('nutrition', 2)
        text = f"{'Drink' if f.get('drink') else 'Eat'}: {n} hunger ({n / 2:g} drumstick{'s' if n != 2 else ''}), saturation {f.get('saturation', 1.2):g}"
        if f.get('always'):
            text += ', even when full'
        if f.get('remainder'):
            text += f", gives back a {MATERIALS.get(f['remainder'], f['remainder'].title()).lower()}"
        for e in f.get('effects') or []:
            text += f", {e['type'].replace('_', ' ').title()} {'I' * int(e.get('level', 1))} for {e.get('seconds', 30)} s"
        return text

    def grows(self, crop):
        c = self.crops.get(crop)
        if not c:
            return []
        homes = ', '.join(sorted(self.regions.get(r, r.title()) for r in c.get('regions') or []))
        belts = ', '.join(self.belts.get(b, b) for b in c.get('belts') or [])
        t = c.get('temperature') or [0, 0, 0, 0]
        kind = 'Perennial: stays and bears again' if c.get('perennial') else 'Annual: harvested once'
        days = c.get('days', 5)
        notes = [kind, f"{days:g} in-game days to ripen at best" + (f', then {days / 3:.3g} to bear again' if c.get('perennial') else '')]
        if c.get('wet'):
            notes.append('needs water beside its farmland')
        if c.get('tall'):
            notes.append('storms can flatten it')
        if c.get('fog', 1) > 1:
            notes.append('grows faster in fog')
        return [['Home', homes or 'anywhere in its belts'], ['Slowly in', f'other {belts} lands' if belts else '—'],
                ['Best at', f'{t[1]:g} to {t[2]:g} °C, stops below {t[0]:g} and above {t[3]:g}'],
                ['Frost', f"hurts young plants at {c.get('frost', -1):g} °C and below"], ['Growth', '; '.join(notes)]]


def item_entries(facts):
    built = {}
    for id, (fn, kind, opts) in items.ITEMS.items():
        m = items.rig(id)
        fn(m)
        built[id] = (kind, opts, build.shape(m.bbmodel()))
    out = []

    def entry(id, cat, model, facts_list, **extra):
        name, land = POOLS[cat]
        words = ' '.join([id.replace('_', ' '), facts.lore.get(id, ''), cat])
        return dict(id=id, name=extra.pop('title', facts.name(id)), pool=name, place=name, base='item', trait='', light=0, build='',
                    span=[1, 1], moves=[], new=0, land=land, noun=extra.pop('noun', 'item'), words=words,
                    facts=[f for f in facts_list if f[1]], cmd=extra.pop('cmd', f'/items give {id}'), zoom=1.05, thumb=1.1, **model, **extra)

    def common(id):
        return [['What it does', facts.lore.get(id, '')], ['Warmth', facts.warmth(id)], ['Food', facts.food(id)],
                ['Made from', facts.made_from(id)], ['Used in', facts.used_in(id)], ['Found', facts.dropped_by(id)]]

    for id in SEASON_ITEMS:
        kind, opts, model = built[id]
        cat = kind if kind in ('head', 'worn', 'held') else 'gem'
        what = KIND[cat] + (f", {SLOT[opts['slot']]}" if cat == 'worn' and opts.get('slot') else '')
        out.append(entry(id, cat, model, [['Kind', what], *common(id)]))
    crops = []
    for id in items.ITEMS:
        if id.startswith('crop_') and id.endswith('_3'):
            crops.append(id[5:-2])
    for crop in crops:
        ripe = built[f'crop_{crop}_3'][2]
        coats = {}
        for stage, label in enumerate(STAGES):
            other = built[f'crop_{crop}_{stage}'][2]
            coats[label] = {k: other[k] for k in ('png', 'size', 'bones', 'cubes', 'clips') if other[k] != ripe[k]}
        name = facts.crop_names.get(crop, crop.title())
        seed = (facts.crops.get(crop) or {}).get('seed', f'{crop}_seeds')
        produce = (facts.crops.get(crop) or {}).get('produce', crop)
        out.append(entry(f'crop_{crop}', 'crop', ripe, [['Plant', f'{facts.name(seed)} on farmland'], ['Harvest', facts.name(produce)], *facts.grows(crop)],
                         title=f'{name} plant', noun='crop', coats=coats, first='ripe', cmd=f'/items give {seed}'))
    for id in items.ITEMS:
        if id in SEASON_ITEMS or id.startswith('crop_'):
            continue
        model = built[id][2]
        if id.endswith('_seeds'):
            crop = id[:-6]
            seeds_from = 'Breaking grass or ferns in its home lands now and then'
            out.append(entry(id, 'seeds', model, [['Kind', KIND['seeds']], ['Grows into', facts.crop_names.get(crop, crop.title())],
                                                  ['Get it', seeds_from], ['Home', (facts.grows(crop) or [[0, '']])[0][1]], *common(id)]))
        elif id in DISHES:
            out.append(entry(id, 'dish', model, [['Kind', KIND['dish']], *common(id)]))
        else:
            crop = next((c for c, spec in facts.crops.items() if spec.get('produce', c) == id), None)
            grown = [['Grown from', facts.name((facts.crops.get(crop) or {}).get('seed', f'{crop}_seeds'))]] if crop else []
            out.append(entry(id, 'produce', model, [['Kind', KIND['produce']], *grown, *common(id)]))
    pools = [p for p, _ in POOLS.values()]
    out.sort(key=lambda e: pools.index(e['pool']))
    return out


# ------------------------------------------------------------------ pictures for the home page

def as_bbmodel(entry):
    """A guide entry back as a minimal bbmodel, for the Python renderer."""
    sides = ('north', 'south', 'east', 'west', 'up', 'down')
    elements, members = [], {}
    for i, (bone, low, high, inflate, origin, rotation, glow, uvs) in enumerate(entry['cubes']):
        uid = f'c{i}'
        faces = {s: (dict(uv=uv, texture=0) if uv else dict(uv=[0, 0, 0, 0])) for s, uv in zip(sides, uvs)}
        elements.append({'uuid': uid, 'from': low, 'to': high, 'inflate': inflate, 'origin': origin, 'rotation': rotation,
                         'light_emission': glow, 'faces': faces})
        members.setdefault(bone, []).append(uid)
    groups = [dict(uuid=f'g{i}', name=f'b{i}', origin=o, rotation=r) for i, (o, r, _) in enumerate(entry['bones'])]
    nodes = {i: dict(uuid=f'g{i}', children=list(members.get(i, []))) for i in range(len(groups))}
    roots = list(members.get(-1, []))
    for i, (_, _, parent) in enumerate(entry['bones']):
        (nodes[parent]['children'] if parent >= 0 else roots).append(nodes[i])
    return dict(elements=elements, groups=groups, outliner=roots, animations=[],
                textures=[dict(source='data:image/png;base64,' + entry['png'])])


def render(entry, size, yaw, pitch):
    """One model on a transparent background, fitted to size."""
    scene = Scene(as_bbmodel(entry))
    low, high = scene.bounds()
    mid = (low + high) / 2
    wide = max(high[0] - low[0], high[2] - low[2], 1)
    tall = max(high[1] - low[1], 1)
    scale = min(size[0] * .8 / (wide * 1.1), size[1] * .78 / (tall + wide * .3))
    key = (255, 0, 255)
    img = scene.draw(size, yaw, pitch, scale, tuple(mid), back=key).convert('RGBA')
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][:3] == key:
                px[x, y] = (0, 0, 0, 0)
    return img


def picture(entries, path, size=(420, 300), yaw=32, pitch=14):
    """A row of models for a home page tile."""
    from PIL import Image
    sheet = Image.new('RGBA', size, (0, 0, 0, 0))
    w = size[0] // len(entries)
    for i, entry in enumerate(entries):
        cell = render(entry, (w + 40, size[1]) if len(entries) > 1 else size, yaw, pitch)
        sheet.alpha_composite(cell, (i * w - (20 if len(entries) > 1 else 0), 0))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, optimize=True)


# ------------------------------------------------------------------ pages

def nav(depth, current):
    up = '../' * depth
    links = ''.join(f'<a href="{up}{href}"{" aria-current=page" if href == current else ""}>{html.escape(label)}</a>' for href, label in PAGES)
    return f'<nav aria-label="Wiki">{links}</nav>'


HOME = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>UCUCraft wiki</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="The UCUCraft Minecraft server wiki: every custom creature, pirate ship and item on the Sundered Sea as a 3D model you can turn in your browser.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Nunito+Sans:wght@400;600;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#0c2426);--ink:light-dark(#12292b,#eaf4ef);--dim:light-dark(#4b6365,#a4bfbc);--line:light-dark(#c9d8d6,#28484a);--sea:#0d5a5e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "Nunito Sans",system-ui,sans-serif}
h1,h2{font-family:"Pixelify Sans","Courier New",monospace;line-height:1.05;margin:0;font-weight:700}
nav{background:#0a4447;padding:8px max(5vw,16px);display:flex;flex-wrap:wrap;gap:4px 22px;font-weight:700}nav a{color:#d8eee9;text-decoration:none;padding:6px 0;border-bottom:3px solid #0000}nav a:hover{color:#fff;border-color:#ffffff55}nav a[aria-current=page]{color:#fff;border-color:#ffd23f}nav a:first-child{font-family:"Pixelify Sans","Courier New",monospace;font-size:19px;margin-right:12px}
header{background:var(--sea);color:#fff;padding:clamp(28px,5vw,56px) max(5vw,16px)}header h1{font-size:clamp(36px,6vw,64px)}header p{max-width:52em;margin:12px 0 0;font-size:18px}
main{padding:clamp(24px,4vw,48px) max(5vw,16px) 56px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:18px}
.tile{display:grid;grid-template-rows:auto 1fr;color:inherit;text-decoration:none;border:2px solid var(--line);background:var(--bg)}
.tile:hover{border-color:var(--sea)}.tile:focus-visible{outline:3px solid #c23a17;outline-offset:3px}
.pic{aspect-ratio:7/5;background:linear-gradient(var(--a),var(--b));display:grid;place-items:center;overflow:hidden}.pic img{width:100%;height:100%;object-fit:contain;image-rendering:pixelated}
.tile div+div{padding:16px 18px 20px}.tile h2{font-size:30px;display:flex;align-items:baseline;gap:10px}.tile h2 small{font:600 16px "Nunito Sans",system-ui,sans-serif;color:var(--dim)}.tile p{margin:8px 0 0;color:var(--dim)}
footer{padding:0 max(5vw,16px) 40px;color:var(--dim);font-size:15px}footer a{color:inherit}
</style></head><body>
__NAV__
<header><h1>UCUCraft wiki</h1><p>The Sundered Sea server, piece by piece. For now: every custom 3D model on the server, drawn for it and turnable right here in your browser. Pick a creature, a ship or an item to see it move and to read what it does and where to find it.</p></header>
<main><div class="tiles">__TILES__</div></main>
<footer>__FOOTER__</footer>
</body></html>
'''


def home(out, counts, sources):
    tiles = [('creatures/', 'Creatures', counts['creatures'], 'creatures', 'Regional monsters, animals, mounts, cave dwellers, event mobs and pirates, with every move they make.', '7db9e8', 'dcefe0'),
             ('ships/', 'Ships', counts['ships'], 'ships', 'The Black Sails pirate fleet under sail with its crew on deck, and rebuilt from blocks once captured.', '7cb0cf', 'f0d9a8'),
             ('items/', 'Items', counts['items'], 'items', 'Clothing, instruments and finds from the seasons and the weather, and the crops, seeds, harvests and dishes of the farms.', '9fc6e4', 'f2e9d6')]
    cards = ''.join(f'<a class="tile" href="{href}"><div class="pic" style="--a:#{a};--b:#{b}"><img src="img/{href[:-1]}.png" alt="" width="420" height="300"></div>'
                    f'<div><h2>{title} <small>{n} {noun}</small></h2><p>{text}</p></div></a>' for href, title, n, noun, text, a, b in tiles)
    built = datetime.datetime.now(datetime.timezone.utc).strftime('%-d %B %Y')
    links = ', '.join(f'<a href="https://github.com/ucucraft/{r}/commit/{sha}">{r} {sha[:7]}</a>' for r, sha in sources.items() if sha)
    footer = f'Built {built} from {links}. Models are drawn in <a href="https://github.com/ucucraft/ucucraft-mobs/tree/main/art">ucucraft-mobs/art</a>.'
    (out / 'index.html').write_text(HOME.replace('__NAV__', nav(0, '')).replace('__TILES__', cards).replace('__FOOTER__', footer))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--repos', type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    out, repos = args.out, args.repos
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        _, entries = build.build(Path(tmp))
    ships = [e for e in entries if e['base'] == 'ship']
    crew = {id for s in ships for id, *_ in s['crew']}
    creatures = [e for e in entries if e['base'] != 'ship']
    aboard = ships + [dict(e, extra=1) for e in creatures if e['id'] in crew]
    things = item_entries(Facts(repos))
    new = 'Anything tagged New is drawn but not on the server yet.'
    pages = {
        'creatures/': build.page(creatures, title='Creatures · UCUCraft wiki', heading='Creatures', nav=nav(1, 'creatures/'),
                                 intro=f'Every custom creature on the Sundered Sea: regional monsters, animals and mounts, cave dwellers, event mobs and pirates. Turn a model, play its moves, dress a mount in its saddle and chests, and filter by where it lives. {new} So are the sea creatures\' new colours and sizes.',
                                 about='Every custom Minecraft mob on the UCUCraft server as a 3D model with its animations, habitat and abilities.',
                                 config=dict(build.GUIDE['config'], search='mammoth, whale, wasp')),
        'ships/': build.page(aboard, title='Ships · UCUCraft wiki', heading='Ships', nav=nav(1, 'ships/'),
                             intro=f'The Black Sails pirate fleet. See each ship under sail with its crew on deck, or rebuilt from blocks the way it is once you capture it. {new} Capturing ships is not on the server yet either.',
                             about='The pirate ships of the UCUCraft server as 3D models with their crews, guns and captured block builds.',
                             config=dict(build.GUIDE['config'], search='galleon, mortar, drowned', first="Captain Blacktide's Brig")),
        'items/': build.page(things, title='Items · UCUCraft wiki', heading='Items', nav=nav(1, 'items/'),
                             intro='Clothing, instruments and finds from the seasons and the weather, and the crops, seeds, harvests and dishes of the farms. Each one says what it does, where it comes from and what it makes. Crops show every growth stage.',
                             about='Custom items of the UCUCraft server as 3D models: clothing, weather instruments, finds, crops, seeds and dishes.',
                             config=dict(search='hat, tea, frost', place='Category', body='Kind', first='Christmas Hat', copy='Copy give command', everywhere='All items')),
    }
    for path, text in pages.items():
        (out / path).mkdir(parents=True, exist_ok=True)
        (out / path / 'index.html').write_text(text)
    def pick(group, *names):
        return [next(e for e in group if e['name'] == n or e['id'] == n) for n in names]
    picture(pick(creatures, 'Hollow Oak', 'Moss Strider', 'Puffball Creeper'), out / 'img/creatures.png')
    picture(pick(ships, 'ship_galleon'), out / 'img/ships.png', yaw=58, pitch=16)
    picture(pick(things, 'christmas_hat', 'storm_glass', 'rice_bowl'), out / 'img/items.png')
    sources = {r: commit(repos / r) for r in ('ucucraft-mobs', 'ucucraft-items', 'ucucraft-weather', 'ucucraft-farming')}
    counts = dict(creatures=len(creatures), ships=len(ships), items=len(things))
    home(out, counts, sources)
    (out / '.nojekyll').write_text('')
    (out / 'build.json').write_text(json.dumps(dict(sources=sources, counts=counts), indent=1) + '\n')
    print(f"wiki: {counts['creatures']} creatures, {counts['ships']} ships, {counts['items']} items -> {out}")


if __name__ == '__main__':
    main()
