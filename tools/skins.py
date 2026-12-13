"""Index texture metadata across More Mobs' current and compatibility trees."""
import base64
import csv
import json
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path


def profiles(root):
    rows = {}
    for path in sorted(root.rglob('*.mcfunction')):
        text = path.read_text(encoding='utf8')
        for value in set(re.findall(r'eyJ[A-Za-z0-9+/]{30,}={0,2}', text)):
            payload = json.loads(base64.b64decode(value + '==='))
            url = payload['textures']['SKIN']['url']
            match = re.fullmatch(r'https?://textures\.minecraft\.net/texture/([0-9a-f]{55,64})', url)
            if not match:
                raise ValueError(f'Unexpected texture reference in {path}')
            key = match[1]
            rel = path.relative_to(root).as_posix()
            variant = re.split(r'/functions?/', rel)[-1].removesuffix('.mcfunction')
            credit = re.search(r'https?://(?:www\.)?minecraft-heads\.com/[^\s]+', text)
            rows.setdefault(key, (variant, credit[0] if credit else '', rel))
    return rows


def index(root, output):
    rows = profiles(root)
    if not rows:
        raise ValueError('No texture profiles found')
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['variant', 'skin', 'head_reference', 'source_file'])
        for key, (variant, credit, path) in sorted(rows.items(), key=lambda item: item[1]):
            writer.writerow([variant, f'https://textures.minecraft.net/texture/{key}', credit, path])
    print(f'{len(rows)} distinct texture profiles. No textures downloaded.')


def convert(root, supplied, output):
    """Build standalone models from locally supplied skins, keyed by profile hash."""
    from profile_models import profile_model, validate
    rows = profiles(root)
    if not rows:
        raise ValueError('No profiles')
    files = {key: supplied/(key+'.png') for key in rows}
    missing = [str(f) for f in files.values() if not f.is_file()]
    if missing:
        raise FileNotFoundError(f'{len(missing)} supplied textures missing, starting with {missing[0]}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, 'w', ZIP_DEFLATED) as pack:
        for key, (variant, _, _) in rows.items():
            family, label = variant.split('/', 1)
            body = 'skeleton' if family in ('wither_skeleton','pillager') else family
            palette = {
                'drowned': ('22586a','b08549','87ffe5'),
                'stray': ('5584af','c1edfc','e7ffff'),
                'husk': ('c38340','f3cf83','76ffe7'),
                'wither_skeleton': ('39274f','736ca4','e77cff'),
            }.get(family, ('53402d','7b9a4b','dcf071'))
            style = next((shape for word,shape in [('king','crown'),('queen','crown'),
                          ('pharaoh','crown'),('pirate','brim'),('captain','brim'),
                          ('miner','lantern'),('moss','sprout'),('snow','crystal'),
                          ('goggles','visor')] if word in label),'stitch')
            name = 'profile_'+re.sub('[^a-z0-9_]', '_', variant)+'_'+key[:8]
            data = profile_model(name, body, style, palette, files[key].read_bytes())
            validate(data)
            pack.writestr('BetterModel/models/'+name+'.bbmodel', json.dumps(data,separators=(',',':')))
    print(f'{len(rows)} standalone models generated from supplied PNGs')


if __name__ == '__main__':
    if len(sys.argv) == 3:
        index(Path(sys.argv[1]), Path(sys.argv[2]))
    elif len(sys.argv) == 4:
        convert(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        sys.exit('Usage: skins.py CHECKOUT [SUPPLIED_PNG_DIR] OUTPUT')
