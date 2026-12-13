"""Cross-check the generated pack without a server. Model checks need numpy and Pillow."""
import base64
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pack
from build_pack import ROOT, SEA, roster
from profile_models import atlas
from skins import convert, profiles

try:
    import numpy  # noqa: F401
    from PIL import Image
except ImportError:
    Image = None


class IndexTest(unittest.TestCase):
    def test_bestiary_and_index_are_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_pack.build(Path(tmp))
            self.assertEqual((Path(tmp) / 'BESTIARY.md').read_text(), (ROOT / 'BESTIARY.md').read_text())
            rows = [r.split('\t') for r in (Path(tmp) / 'roster.tsv').read_text().splitlines()]
            self.assertEqual({9}, {len(r) for r in rows})
            yml = (Path(tmp) / 'sea.yml').read_text()
            for key, _, _, species, *_ in rows:
                self.assertIn(f'{key}:\n  Type: {species}\n', yml)
                self.assertIn("  Model: ''\n", yml.split(key + ':\n', 1)[1].split('  Health:', 1)[0])

    def test_coverage(self):
        mobs = list(roster())
        self.assertEqual(183, len(mobs))
        self.assertEqual(160, sum(m.role == '-' for m in mobs) - 1)  # The Cask Hermit is new but keeps native AI.
        self.assertEqual(set(SEA), {m.slug for m in mobs if m.role == 'sea'})
        self.assertEqual(32, len({r for m in mobs for r in m.regions if r[0] not in '-*~'}))


class ImporterTest(unittest.TestCase):
    def test_local_profile_and_legacy_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            key = 'e' * 64
            payload = {'textures': {'SKIN': {'url': 'https://textures.minecraft.net/texture/' + key}}}
            for folder in ['function', 'functions']:
                file = root / f'data/demo/{folder}/husk/desert.mcfunction'
                file.parent.mkdir(parents=True)
                file.write_bytes(base64.b64encode(json.dumps(payload).encode()))
            self.assertEqual(1, len(profiles(root)))
            png = atlas(5, ['22586a', 'b08549', '87ffe5'])
            (root / (key + '.png')).write_bytes(png)
            convert(root, root, root / 'test.zip')
            with ZipFile(root / 'test.zip') as pack:
                item, = pack.namelist()
                data = json.loads(pack.read(item))
                self.assertEqual(png, base64.b64decode(data['textures'][1]['source'].split(',')[1]))


@unittest.skipUnless(Image, 'numpy and Pillow are not installed')
class ModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / 'art'))
        import build
        cls.tmp = tempfile.TemporaryDirectory()
        build.build(Path(cls.tmp.name))
        with ZipFile(Path(cls.tmp.name) / 'sea-content.zip') as pack:
            cls.models = {n.split('/')[-1][4:-8]: json.loads(pack.read(n)) for n in pack.namelist() if n.endswith('.bbmodel')}
            cls.yml = pack.read('BetterMob/mobs/sea.yml').decode()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_mob_has_a_distinct_model(self):
        self.assertEqual({m.slug for m in roster()}, set(self.models))
        self.assertEqual(183, len({d['textures'][0]['source'] for d in self.models.values()}))

    def test_clips(self):
        need = {'zombie': {'aggro', 'attack', 'swim'}, 'husk': {'aggro', 'attack'}, 'drowned': {'aggro', 'attack', 'swim'},
                'skeleton': {'aggro', 'shoot', 'attack'}, 'stray': {'shoot', 'attack'}, 'bogged': {'aggro', 'shoot'},
                'creeper': {'swell'}, 'spider': {'attack'}, 'silverfish': {'attack'}, 'mooshroom': {'graze'}}
        for m in roster():
            clips = {a['name']: a for a in self.models[m.slug]['animations']}
            self.assertLessEqual({'idle', 'walk', 'hurt', 'death'} | need.get(m.species, set()), set(clips), m.slug)
            # A dead mob disappears after 20 ticks.
            self.assertLessEqual(clips['death']['length'], 1, m.slug)
            for name in ('idle', 'walk'):
                self.assertEqual('loop', clips[name]['loop'])
                for part in clips[name]['animators'].values():
                    for channel in ('rotation', 'position', 'scale'):
                        keys = [k for k in part['keyframes'] if k['channel'] == channel]
                        if not keys:
                            continue
                        first, last = ([float(k['data_points'][0][a]) for a in 'xyz'] for k in (keys[0], keys[-1]))
                        for a, b in zip(first, last):
                            off = abs(a - b) % 360 if channel == 'rotation' else abs(a - b)
                            self.assertLess(min(off, 360 - off), .2, f'{m.slug} {name} {part["name"]} jumps when it loops')

    def test_geometry(self):
        for slug, data in self.models.items():
            size = data['resolution']['width']
            sheet = Image.open(io.BytesIO(base64.b64decode(data['textures'][0]['source'].split(',')[1]))).convert('RGBA')
            self.assertEqual((size, size), sheet.size, slug)
            # Opaque bodies. Nothing may depend on the hidden mob showing through.
            self.assertLessEqual({a for _, a in sheet.getchannel('A').getcolors()}, {0, 255}, slug)
            for e in data['elements']:
                self.assertTrue(all(a <= b for a, b in zip(e['from'], e['to'])), slug)
                self.assertEqual(6, len(e['faces']), slug)
                for f in e['faces'].values():
                    self.assertTrue(all(0 <= v <= size for v in f['uv']), slug)

    def test_spider_heads_hide_the_vanilla_eyes(self):
        # Clients draw spider eyes on hidden spiders. Bodies.java shrinks the spider to 0.86 so they fall inside this head.
        for m in roster():
            if m.species != 'spider':
                continue
            data = self.models[m.slug]
            head, = [g for g in walk(data['outliner']) if g['uuid'] == next(b['uuid'] for b in data['groups'] if b['name'] == 'hi_head')]
            solid = [e for e in data['elements'] if e['uuid'] in head['children'] and not any(e['rotation'])
                     and min(b - a for a, b in zip(e['from'], e['to'])) > 2]
            for x in (-4, 4):
                for y in (8, 13):  # The eyes fill the upper five rows of the 8 by 8 face.
                    eye = (x * .86, y * .86, -11 * .86)
                    self.assertTrue(any(all(a < v < b for a, v, b in zip(e['from'], eye, e['to'])) for e in solid), m.slug)


def walk(nodes):
    for node in nodes:
        if isinstance(node, dict):
            yield node
            yield from walk(node['children'])


if __name__ == '__main__':
    unittest.main()
