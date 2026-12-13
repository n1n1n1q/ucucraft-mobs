"""Draw every rostered mob and package it. Needs numpy and Pillow (see art/requirements.txt)."""
import argparse
import base64
import importlib
import json
import re
import sys
import zlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'tools')]

import build_pack
from core import dump
from kit import DESIGNS
from sheet import build as draw

for module in sorted(HERE.glob('mobs_*.py')):
    importlib.import_module(module.stem)


def guide_entry(mob, data):
    """Keep only what the browser needs to draw and animate the same model."""
    index = {b['uuid']: i for i, b in enumerate(data['groups'])}
    parents, owner = {}, {}

    def walk(nodes, parent):
        for node in nodes:
            if isinstance(node, str):
                owner[node] = parent
            else:
                parents[index[node['uuid']]] = parent
                walk(node['children'], index[node['uuid']])
    walk(data['outliner'], -1)
    sides = ('north', 'south', 'east', 'west', 'up', 'down')
    cubes = [[owner[e['uuid']], e['from'], e['to'], e.get('inflate', 0), e['origin'], e['rotation'], e.get('light_emission', 0),
              [e['faces'][s]['uv'] if 'texture' in e['faces'][s] else 0 for s in sides]]
             for e in data['elements'] if any('texture' in f for f in e['faces'].values())]
    clips = {}
    for a in data['animations']:
        tracks = []
        for uid, animator in a['animators'].items():
            channels = {}
            for k in animator['keyframes']:
                p = k['data_points'][0]
                channels.setdefault(k['channel'][0], []).append([k['time'], float(p['x']), float(p['y']), float(p['z'])])
            tracks.append([index[uid], channels])
        clips[a['name']] = [a['length'], a['loop'] == 'loop', tracks]
    place = {'*': 'Event', '-': 'Pirate ship' if mob.pool == 'black_sails' else 'Encounter'}.get(mob.regions[0], 'Open water' if mob.regions[0][0] == '~' else 'Region')
    return dict(id=mob.key, name=re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', mob.name), pool=mob.pool.replace('_', ' ').title(), place=place,
                base={'elemental': 'elemental', 'sea': 'sea creature'}.get(mob.role, 'rat' if mob.slug == 'bilge_rat' else 'crab' if mob.species == 'silverfish' else mob.species), trait=build_pack.TRAITS[mob.trait],
                size=data['resolution']['width'], png=data['textures'][0]['source'].split(',')[1],
                bones=[[g['origin'], g['rotation'], parents[i]] for i, g in enumerate(data['groups'])], cubes=cubes, clips=clips)


def build(out):
    build_pack.build(out)
    entries = []
    with ZipFile(out / 'sea-content.zip', 'w', ZIP_DEFLATED) as pack:
        def write(name, text):  # Fixed timestamps keep rebuilds byte-identical.
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            pack.writestr(info, text)
        for mob in build_pack.roster():
            text = dump(draw(mob.slug))
            write(f'BetterModel/models/sea_{mob.slug}.bbmodel', text)
            entries.append(guide_entry(mob, json.loads(text)))
        write('BetterMob/mobs/sea.yml', (out / 'sea.yml').read_text())
    payload = base64.b64encode(zlib.compress(json.dumps(entries, separators=(',', ':')).encode(), 9)).decode()
    page = (HERE / 'guide.html').read_text()
    (out / 'field-guide.html').write_text(page.replace('__MODELS__', payload))
    print(f'{len(entries)} models drawn')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=build_pack.ROOT / 'build' / 'sea')
    build(parser.parse_args().output)
