"""Build the runtime index, BetterMob definitions and the bestiary. Standard library only.

Models are drawn separately by art/build.py, which needs numpy and Pillow.
"""
import argparse
import re
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
TRAITS = {
    'scout': 'Tracks from 36 blocks',
    'swift': '15% faster, lighter build',
    'sturdy': 'Resists knockback',
    'bulky': '35% more health, 12% slower',
    'gentle': 'Grazes peacefully',
    'slow': 'Slowness for 3s',
    'root': 'Slowness III for 1s',
    'mark': 'Glowing for 6s',
    'hush': 'Darkness for 3s',
    'frost': 'Freezing and a 2s chill',
    'drain': 'Weakness for 4s',
    'spore': 'Poison for 3s',
    'gust': 'Pushes away',
    'dust': 'Blindness for 2s',
    'ember': 'Burns for 2s',
    'calm': 'Harmless',
    'fortune': 'Harmless. Luck for sailors within 24 blocks',
}
# Health, movement and melee damage before country and equipment scaling.
STATS = dict(zombie=(20, .23, 3), husk=(20, .23, 3), drowned=(20, .23, 3),
             skeleton=(20, .25, 2), bogged=(16, .25, 2), stray=(20, .25, 2),
             spider=(16, .30, 2), silverfish=(16, .30, 2), creeper=(20, .25, 2), mooshroom=(10, .20, 0))
ELEMENTAL = (24, .27, 4)
SEA = dict(harbor_gull=(6, 0), squall_petrel=(14, 3), moon_jelly=(8, 2), stormcap_jelly=(14, 3),
           sunscale_flyingfish=(4, 0), sailwing_manta=(30, 0), isleback_turtle=(80, 0),
           wreckmaw_shark=(34, 6), frostfin_shark=(38, 6), gulper_angler=(44, 8),
           plunder_macaw=(10, 3), lantern_whale=(160, 0), floeback_whale=(160, 0), tidecoil_serpent=(120, 8))
# What each body wears under its decorations, for the bestiary.
BODY = dict(elemental='Elemental', sea='Sea creature')


class Mob(NamedTuple):
    pool: str
    regions: list
    palette: tuple
    species: str
    style: str
    trait: str
    name: str
    slug: str
    role: str
    replaces: list
    weight: int

    @property
    def key(self):
        return self.name if self.pool == 'encounters' else 'sea_' + self.slug


def roster():
    for line in (ROOT / 'roster.txt').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        if line.startswith('['):
            pool, main, trim, light, *regions = line[1:-1].split()
            continue
        line, _, extra = line.partition(' | ')
        species, style, trait, name = line.split(' ', 3)
        extra = dict(pair.split('=') for pair in extra.split())
        slug = name.lower().replace(' ', '_')
        assert re.fullmatch('[a-z_]+', slug) and trait in TRAITS, line
        yield Mob(pool, regions, (main, trim, light), species, style, trait, name, slug, extra.get('role', '-'),
                  extra.get('from', species).split(','), int(extra.get('weight', 4)))


def definition(mob):
    if mob.role == 'sea':
        (hp, damage), speed = SEA[mob.slug], None
    else:
        hp, speed, damage = ELEMENTAL if mob.role == 'elemental' else STATS[mob.species]
    if mob.trait == 'swift':
        hp, speed = hp - 2, speed * 1.15
    elif mob.trait == 'bulky':
        hp, speed = round(hp * 1.35), speed * .88
    if mob.slug == 'captain_blacktide':
        hp, speed, damage = 90, .23, 6
    fields = [f'{mob.key}:', f'  Type: {mob.species.upper()}', f"  Display: '&f{mob.name}'",
              # Empty on purpose. A missing field makes BetterMob attach its own model.
              "  Model: ''", f'  Health: {hp}', f'  Damage: {damage}', '  Options:']
    if speed:
        fields.append(f'    MovementSpeed: {speed:.4f}')
    immune = mob.species in ('husk', 'stray', 'bogged') or mob.pool in ('sandstorm', 'black_sails') or mob.role != '-'
    fields.append(f'    PreventSunburn: {str(immune).lower()}')
    if mob.trait == 'scout':
        fields.append('    FollowRange: 36')
    if mob.trait == 'sturdy' or mob.slug in ('captain_blacktide', 'tidecoil_serpent', 'lantern_whale', 'floeback_whale', 'isleback_turtle'):
        fields.append('    KnockbackResistance: 0.6')
    if mob.species in ('stray', 'skeleton', 'bogged'):
        fields.extend(['  Equipment:', '    - BOW:HAND'])
    return '\n'.join(fields) + '\n'


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    mobs = list(roster())
    assert len({m.key for m in mobs}) == len(mobs)
    guide = ['# Sundered Sea bestiary', '',
             f'{len(mobs)} mobs. Each one is a full animated model over a hidden vanilla mob that keeps its usual AI and hitbox. '
             'Use `/ucm test <ID>` to inspect one in game and `/ucm test act` to play its clips.', '',
             'Land pools use map regions and fall back to local biomes. Event pools take priority. '
             'Effects trigger on a successful hit against a player, including arrows. Creepers affect players '
             'within four blocks when they burst. Their bursts leave terrain intact.', '',
             'Elementals replace some of the listed native spawns. Sea creatures approach players on ocean water.', '']
    last = None
    for m in mobs:
        if m.pool != last:
            last = m.pool
            first = m.regions[0]
            place = {'*': 'Event', '-': 'Pirate ships' if m.pool == 'black_sails' else 'Swarm and difficulty extras'}.get(first)
            if first.startswith('~'):
                place = {'open': 'Any ocean', 'warm': 'Temperate and warm oceans', 'cold': 'Cold and frozen oceans',
                         'deep': 'Deep oceans', 'storm': 'Any ocean in rain or thunder'}[first[1:]]
            guide.extend(['', '## ' + m.pool.replace('_', ' ').title(), '', place or ', '.join(m.regions), '',
                          '| Mob | Body | Behaviour | BetterMob ID |', '|---|---|---|---|'])
        body = BODY.get(m.role, 'Rat' if m.slug == 'bilge_rat' else 'Crab' if m.species == 'silverfish' else m.species.title())
        if m.role == 'elemental':
            body += ' (' + ', '.join(m.replaces) + ' spawns)'
        guide.append(f'| {m.name} | {body} | {TRAITS[m.trait]} | `{m.key}` |')
    rows = ['\t'.join([m.key, m.pool, ','.join(m.regions), m.species.upper(), m.trait, m.slug, m.role,
                       ','.join(m.replaces).upper(), str(m.weight)]) for m in mobs]
    (out / 'roster.tsv').write_text('\n'.join(rows) + '\n')
    (out / 'sea.yml').write_text(''.join(map(definition, mobs)))
    (out / 'BESTIARY.md').write_text('\n'.join(guide) + '\n')
    print(f'{len(mobs)} mobs indexed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT / 'build' / 'sea')
    build(parser.parse_args().output)
