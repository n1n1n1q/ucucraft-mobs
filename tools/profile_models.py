"""Models for skins.py, the standalone importer for supplied player skins. The live roster is drawn by art/."""
import base64
import hashlib
import math
import random
import struct
import uuid
import zlib


def seed_for(name):
    return int(hashlib.sha256(name.encode()).hexdigest()[:8],16)


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))


def atlas(seed, palette):
    # Four rows of hand-sized material swatches with a woven edge and scattered flecks.
    rng = random.Random(seed)
    base, trim, glow = [bytes.fromhex(c) for c in palette]
    colors = [base, trim, glow, bytes.fromhex('161725'), bytes.fromhex('e8d9ad'),
              bytes(int(v * .55) for v in base), bytes((a+b)//2 for a, b in zip(base, trim)),
              bytes((a+255)//2 for a in trim)]
    raw = bytearray()
    for y in range(64):
        raw.append(0)
        for x in range(64):
            i = y//16 * 2 + x//32
            value = rng.choice([-14, -6, -3, 0, 0, 0, 4, 8, 12])
            if y % 16 == 0:
                value += 17
            if y % 16 == 15 or x % 16 == 0:
                value -= 20
            raw.extend(max(0, min(255, c+value)) for c in colors[i])
    header = struct.pack('>IIBBBBB', 64, 64, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')


def texture(name, data, uid, index):
    if data[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', data[16:24]) != (64, 64):
        raise ValueError('Expected a 64 by 64 PNG')
    return dict(name=name+'.png', id=str(index), uuid=uid, width=64, height=64, uv_width=64,
                uv_height=64, source='data:image/png;base64,'+base64.b64encode(data).decode())


class Rig:
    def __init__(self, name, palette):
        self.name = name
        self.seed = seed_for(name)
        self.bones = {}
        self.parts = []
        self.tracks = {}
        self.textures = [texture(name, atlas(self.seed, palette), self.uid('paint'), 0)]

    def uid(self, label):
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, self.name+'/'+str(label)))

    def bone(self, name, pivot, stride=0):
        self.bones[name] = dict(name=name, uuid=self.uid(name), origin=pivot, rotation=[0]*3, children=[])
        if stride:
            self.tracks[name] = stride

    def box(self, bone, center, size, ink, title='tile'):
        key = self.uid(len(self.parts))
        low = [v-w/2 for v, w in zip(center, size)]
        high = [v+w/2 for v, w in zip(center, size)]
        u, v = (ink%2)*32, (ink//2)*16
        w, h, d = [max(1, min(16, round(n))) for n in size]
        faces = {}
        for face in ['north','east','south','west','up','down']:
            a = d if face in ('east','west') else w
            b = d if face in ('up','down') else h
            offset = u + (16 if face in ('east','west','down') else 0)
            faces[face] = dict(uv=[offset,v,offset+a,v+b], texture=0)
        self.parts.append({'name':title, 'type':'cube', 'uuid':key, 'from':low, 'to':high,
                           'origin':center, 'box_uv':False, 'faces':faces})
        self.bones[bone]['children'].append(key)
        return faces

    def animation(self, name, length, bones):
        tracks = {}
        for bone, swing in bones.items():
            frames = []
            for i, amount in enumerate([swing, -swing, swing]):
                frames.append(dict(uuid=self.uid(f'{name}/{bone}/{i}'), channel='rotation',
                                   time=length*i/2, interpolation='linear',
                                   data_points=[dict(x=str(amount), y='0', z='0')]))
            tracks[self.uid(bone)] = dict(name=bone, type='bone', keyframes=frames)
        return dict(name=name, uuid=self.uid(name), length=length, loop='loop', snapping=20,
                    override=False, animators=tracks)

    def build(self, profile=False):
        return dict(name=self.name, meta=dict(format_version='5.0', model_format='free', box_uv=False),
                    resolution=dict(width=64, height=64), elements=self.parts, textures=self.textures,
                    groups=[{k:v for k,v in g.items() if k!='children'} for g in self.bones.values()],
                    outliner=[dict(uuid=g['uuid'], children=g['children']) for g in self.bones.values()],
                    animations=([self.animation('idle', 2.4, {'h_head':3})] if profile else [])
                    + ([self.animation('walk', .8, self.tracks)] if self.tracks else []))


def headdress(style, place):
    if style == 'halo':
        for i in range(12):
            t = i*math.pi/6
            place(round(6*math.cos(t), 2), 2+round(6*math.sin(t), 2), 5.5, 2,2,1, 2 if i%3==0 else 1)
    elif style == 'cap':
        place(0,4,0,14,2,12,1)
        place(0,5.5,0,10,1,9,0)
        for x in (-3,2):
            place(x,6,1,2,1,2,4)
    elif style == 'brim':
        place(0,3.5,0,14,1,12,1)
        place(0,5,0,8,2,8,6)
        place(0,5,-4,2,2,1,2)
    elif style == 'hood':
        place(0,4,0,10,2,10,5)
        for s in (-1,1):
            place(s*4.5,0,0,1,7,10,5)
        for s in (-1,1):
            place(s*4,-2,-4.9,1,2,1,1)
    elif style == 'lantern':
        place(0,4,0,9,1,9,1)
        place(0,6,0,3,3,3,2)
        place(0,8,0,5,1,5,5)
    elif style == 'cairn':
        for i in range(3):
            place(i%2,4+i*1.5,0,10-3*i,1.5,9-2*i,(6,1,7)[i])
    elif style == 'visor':
        # Lift the goggles to the forehead so the native eyes remain visible.
        place(0,2.8,0,10,1,9,5)
        for s in (-1,1):
            place(s*2,2.8,-4.6,3,2,1,1)
            place(s*2,2.8,-5.2,2,1,.5,2)
            place(s*5,2,0,2,3,4,1)
    elif style == 'stitch':
        for i in range(4):
            place(-4.55,3-i,i-2,.6,.7,1,4)
        place(0,3,0,9,1,9,1)
    elif style == 'pack':
        place(0,4,0,9,2,9,1)
        place(0,5,-3,3,2,3,2)
    elif style == 'sprout':
        place(0,6,0,1,5,1,1)
        place(2,6,0,4,1,3,7)
        place(-2,8,0,4,1,3,1)
    elif style == 'crown':
        place(0,3,0,10,2,10,1)
        for x in (-4,0,4):
            place(x,5,-4,2,3 if x else 5,2,7)
        place(0,3,-5,2,2,1,2)
    elif style == 'crystal':
        for x, h in [(-3,5),(0,8),(3,3)]:
            place(x,4+h/2,0,2,h,3,1)
            place(x,4+h,0,1,1,2,2)
    elif style == 'honey':
        for x,y in [(-4,4),(0,5),(4,4),(-5,1),(5,1)]:
            place(x,y,0,3,3,5,1)
            place(x,y,-3,1,1,1,2)
    elif style in ('horns','antlers'):
        for s in (-1,1):
            place(5*s,3,0,3,2,3,1)
            place(6*s,5,0,2,4,2,4)
            if style=='antlers':
                place(7*s,7,0,4,1,1,1)
                place(9*s,8,0,1,3,1,4)
                place(5*s,8,0,1,4,1,4)
    elif style in ('wings','fins'):
        for s in (-1,1):
            for i in range(3):
                place(s*(5+i),1+i,2,1,(9 if style=='wings' else 6)-i,4-i, (1,7,2)[i])
    else:
        raise ValueError(style)


def profile_model(name, species, style, palette, skin):
    """Standalone viewer for explicitly supplied profiles, outside the live roster."""
    rig = Rig(name, palette)
    box = rig.box
    spider = species == 'spider'
    grazer = species == 'mooshroom'
    creeper = species == 'creeper'
    archer = species in ('stray','skeleton','bogged')
    rig.bone('body', [0,10,0])
    if spider:
        y,z = 6,-7
        box('body',[0,6,5],[12,9,13],0,'abdomen')
        box('body',[0,6,-2],[9,7,6],5)
        for i in range(3):
            box('body',[0,10.5,2+i*3],[8-i*2,1,1],1)
        for s in (-1,1):
            for i in range(4):
                limb = f'leg_{s+1}_{i}'
                depth = -5+i*3.5
                rig.bone(limb,[4*s,6,depth],s*(-1)**i*14)
                reach = 10 + (i%2)*1.5
                box(limb,[(reach+4)*s/2,6,depth],[reach-3,2,2],6)
                box(limb,[reach*s,3.5,depth],[2,7,2],1 if i%2 else 5)
    elif creeper or grazer:
        y,z = (18,-10) if grazer else (22,0)
        box('body',[0,13,0],[12,10,18] if grazer else [8,13,6],0,'mantle')
        for s in (-1,1):
            for d in (-1,1):
                x,depth = s*(4 if grazer else 2.25),d*(6 if grazer else 3)
                limb = f'foot_{s+1}_{d+1}'
                rig.bone(limb,[x,8,depth],s*d*22)
                box(limb,[x,4,depth],[4,8,4],6)
                box(limb,[x,1,depth],[4.25,2,4.25],5)
        if grazer:
            for depth in (0,6):
                box('body',[2,19,depth],[2,3,2],4)
                box('body',[2,21,depth],[6,2,5],1)
            box('body',[0,13,-9],[11,2,1],1)
        else:
            for i in range(3):
                box('body',[0,10+3*i,0],[8.5,1,6.5],1)
            box('body',[0,14,-3.5],[3,4,1],2)
    else:
        y,z = 27,0
        width = 2.5 if archer else 3.8
        box('body',[0,17.5,0],[8,11,5],0,'coat')
        box('body',[0,14,0],[8.5,2,6],5,'sash')
        box('body',[0,14,-3],[2,2,1],2,'clasp')
        if archer:
            for i in range(3):
                box('body',[0,17+i*2,-2.6],[7-i,1,1],4,'rib')
        else:
            box('body',[0,20,3],[9,6,1],1,'mantle')
        for s in (-1,1):
            leg, arm = ('left' if s<0 else 'right')+'_leg', ('left' if s<0 else 'right')+'_arm'
            rig.bone(leg,[2*s,12,0],s*27)
            rig.bone(arm,[6*s,22,0],-s*19)
            box(leg,[2*s,6,0],[width,12,width],6)
            box(leg,[2*s,1.5,-.5],[width+.2,3,width+1],5)
            box(arm,[6*s,17,0],[width,11,width],0)
            box(arm,[6*s,21.5,0],[4.5,3,5],1)
            box(arm,[6*s,13.5,0],[width+.5,1,width+.5],1)
            if archer and s>0:
                box(arm,[6,13,-4],[1,10,1],1,'bow')
                for sign in (-1,1):
                    box(arm,[6,13+5*sign,-2],[1,1,4],1)
                box(arm,[6,13,0],[.4,10,.4],4)
    rig.bone('h_head',[0,y-3,z])
    def place(x,dy,dz,w,h,d,ink):
        return box('h_head',[x,y+dy,z+dz],[w,h,d],ink,style)
    face = place(0,0,0,8,8,8,0)
    skin_layers(rig, skin, face, place(0,0,0,8.5,8.5,8.5,0))
    headdress(style,place)
    return rig.build(profile=True)


def skin_layers(rig, skin, inner, outer):
    rig.textures.append(texture(rig.name+'_skin',skin,rig.uid('skin'),1))
    for layer, faces in enumerate((inner, outer)):
        for side,(a,b) in dict(north=(8,8),east=(0,8),south=(24,8),west=(16,8),up=(8,0),down=(16,0)).items():
            a += layer*32
            faces[side] = dict(texture=1,uv=[a,b,a+8,b+8])


# One fit for the in-game wash, back accessories and guide illustration.
SPIDER_REAR = ((0,9,9),(10,8,12))


def validate(data):
    parts = {part['uuid'] for part in data['elements']}
    assert len(parts) == len(data['elements'])
    assert sorted(parts) == sorted(uid for g in data['outliner'] for uid in g['children'])
    assert {b['uuid'] for b in data['groups']} == {b['uuid'] for b in data['outliner']}
    for element in data['elements']:
        assert all(x < y for x, y in zip(element['from'], element['to']))
        assert all(0 <= v <= 64 for face in element['faces'].values() for v in face['uv'])
