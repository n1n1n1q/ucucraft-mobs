"""Build the prizes. Coordinates name cells, including the top sea layer at -1."""
from pathlib import Path
from string import ascii_letters, digits

SHIPS = Path(__file__).resolve().parents[1] / 'src/main/resources/ships'
OAK, SPRUCE, DARK = 'oak_planks', 'spruce_planks', 'dark_oak_planks'
RED, GOLD, BLACK = 'mangrove_planks', 'yellow_wool', 'black_wool'
IRON, BONE, REEF = 'gray_wool', 'white_wool', 'warped_planks'
STAIR = 'spruce_stairs[facing=north,half=bottom]'
SEAT = 'dark_oak_stairs[facing=north,half=bottom]'
SPAR = 'stripped_dark_oak_log'
RAIL = 'dark_oak_fence[north=true,south=true]'


class Ship(dict):
    def row(self, y, z, w, wood):
        for x in range(-w, w+1):
            self[x, y, z] = wood

    def pair(self, x, y, z, wood):
        self[-x, y, z] = self[x, y, z] = wood

    def keel(self, depth, aft, fore):
        for y in range(-depth, -1):
            for z in range(aft-y-2, fore+y+3):
                self[0, y, z] = DARK

    def hull(self, aft, spans, bottom, stripe, deck, rail, depth):
        """A sealed shallow bilge. Put the seams and all partial blocks above water."""
        widths = [w for count, w in spans for _ in range(count)]
        for i, w in enumerate(widths):
            z = aft+i
            r = max(0, w-1)
            self.row(-1, z, r, bottom)
            if r > 0 and i and i+1 < len(widths):
                inside = min(r-1, widths[i-1]-1, widths[i+1]-1)
                if inside >= 0:
                    self.row(-2, z, inside+1, bottom)
                    self.row(-1, z, inside, '~')
            self.pair(r, 0, z, bottom)
            self.row(1, z, w, deck)
            self.pair(w, 1, z, stripe)
            self.pair(w, 2, z, rail if w and 0 < i < len(widths)-1 else bottom)
            if i in (0, len(widths)-1):
                self.row(0, z, r, bottom)
                self.row(2, z, w, bottom)
        self.keel(depth, aft+2, aft+len(widths)-3)

    def quarter(self, z0, z1, w, y):
        for z in range(z0, z1+1):
            for h in range(2, y):
                self.pair(w, h, z, RED if h == y-1 else DARK)
            self.row(y-1, z, w-1, SPRUCE)
            self.pair(w, y, z, RAIL)
        self.row(y, z0, w, DARK)
        self.row(y-2, z0, w, DARK)
        for x in range(0, w, 2):
            self.pair(x, y-2, z0, 'yellow_stained_glass')
        self.pair(w, y+1, z0, 'soul_lantern')
        for h in range(2, y):
            self.pair(w-1, h, z1+y-h-1, STAIR)

    def posts(self, y, z, x, chest_z):
        self.wheel = 0, y, z
        self.chest = x, y, chest_z
        self[0, y, z-1] = SEAT

    def mast(self, z, y, head):
        for h in range(y, head+1):
            self[0, h, z] = SPAR

    def squares(self, z, foot, head, courses):
        self.mast(z, foot, head)
        for low, high, width, cloth, hem in courses:
            for h in range(low, high+1):
                w = width - int(h >= high-1 and width >= 3)
                self.row(h, z+1, w, hem if h == low else cloth)
            self.row(high+1, z+1, width, SPAR+'[axis=x]')

    def jib(self, tip, low, length, cloth):
        for h in range(length-1):
            for z in range(tip-length+1, tip-h+1):
                self[0, low+h, z] = cloth

    def ports(self, w, y, zs):
        for z in zs:
            self.pair(w, y, z, BLACK)
            self.pair(w+1, y, z, 'polished_blackstone_wall')

    def save(self, name):
        assert self.wheel not in self and self.chest not in self
        rx = max(abs(x) for x,y,z in self)
        rz = max(abs(z) for x,y,z in self)
        ys = sorted({y for x,y,z in self})
        palette = dict(zip(sorted(set(self.values()) - {'~'}), ascii_letters + digits))
        lines = [f'# {name.title()} | bow first (+z), wheel faces south. See tools/ship_blocks.py.',
                 f'size {2*rx+1} {2*rz+1}', 'wheel %d %d %d south' % self.wheel,
                 'chest %d %d %d south' % self.chest]
        lines += [f'key {key} {block}' for block, key in palette.items()]
        palette.update({'.':'.', '~':'~'})
        for y in ys:
            lines.append(f'layer {y}')
            for z in range(rz, -rz-1, -1):
                lines.append(''.join(palette[self.get((x,y,z), '.')] for x in range(-rx, rx+1)))
        (SHIPS / (name+'.blocks')).write_text('\n'.join(lines)+'\n')


def cutter():
    s = Ship()
    s.hull(-6, [(2,1),(8,2),(2,1),(1,0)], SPRUCE, 'blue_wool', OAK, RAIL, 2)
    s.ports(2, 2, [0])
    s.posts(2, -3, 1, -4)
    s.mast(2, 2, 5)
    s.mast(1, 5, 10)
    for h in range(4,10):
        for z in range(-5+(h-4)//3, 2-(h-4)//3):
            s[0,h,z] = SPAR+'[axis=z]' if h == 4 or h == 9 else BONE
    for z,h,color in [(-3,5,'blue_wool'),(-1,7,'brown_wool'),(-4,8,'light_gray_wool')]:
        s[0,h,z] = color
    for z in range(-2,1):
        s[0,10,z] = 'blue_wool'
    s[0,3,6] = 'oak_slab'
    s.save('cutter')


def black_sails(brig):
    s = Ship()
    w = 4 if brig else 3
    aft = -12 if brig else -8
    s.hull(aft, [(21 if brig else 14,w),(2,w-1),(2,1),(1,0)], DARK, RED, SPRUCE, RAIL, 4 if brig else 3)
    s.quarter(aft, -6 if brig else -4, w, 4 if brig else 3)
    s.posts(4 if brig else 3, -8 if brig else -5, 2 if brig else 1, -10 if brig else -7)
    s.ports(w, 2, [-3,0,4] if brig else [-2,3])
    for z in ([6,-3] if brig else [1]):
        courses = [(5,10,4,BLACK,BLACK),(12,14,3,BLACK,BLACK)] if brig else [(5,11,3,BLACK,BLACK)]
        s.squares(z, 2, 18 if brig else 16, courses)
        s[1,8,z+1] = IRON
        s[-1,6,z+1] = IRON
        s.row(16 if brig else 13, z, 1, DARK)
        s[0,18 if brig else 16,z+1] = BLACK
    tip = 18 if brig else 14
    for i in range(6):
        s[0,2+i//2,tip-5+i] = SPAR+'[axis=z]'
        if i%2 == 1:
            s[0,3+i//2,tip-5+i] = DARK
    s.jib(tip-1, 5, 8 if brig else 7, BLACK)
    s[0,5,tip-2] = BLACK
    s[0,4,tip-2] = DARK
    s[1,2,8 if brig else 5] = 'barrel'
    s.save('brig' if brig else 'sloop')


def lugger():
    s = Ship()
    s.hull(-9, [(2,2),(13,3),(2,2),(1,1),(1,0)], DARK, BLACK, SPRUCE, 'dark_oak_slab', 3)
    s.posts(2,-6,-1,-7)
    s.ports(3,2,[-2,4])
    for z in [-2,4]:
        s.pair(3,3,z,'dark_oak_trapdoor[half=bottom]')
    for z in [0,1,2]:
        s.row(2,z,1,SPRUCE)
        s.row(3,z,1,'light_gray_wool' if z==1 else 'brown_wool')
    for z in [-7,-6]:
        s[1,2,z] = 'barrel[facing=up]'
    for mast, aft, fore, top in [(-4,-8,-2,10),(5,0,8,12)]:
        s.mast(mast,2,top+1)
        for z in range(aft,fore+1):
            head = top-(z-aft)//3
            for h in range(5,head+1):
                s[0,h,z] = 'orange_wool' if z in (aft+2,fore) else GOLD
            s[0,head+1,z] = SPAR+'[axis=z]'
    s[0,11,-5] = BLACK
    s[0,11,-6] = BLACK
    s[0,11,-4] = BLACK
    s.save('lugger')


def ketch():
    s = Ship()
    s.hull(-10, [(3,3),(15,4),(2,3),(1,2)], DARK, IRON, SPRUCE, RAIL, 3)
    s.ports(4,2,[-3])
    s.posts(2,-7,2,-8)
    s.pair(3,3,-10,'lantern')
    for z in [-6,-2,1,5,7]:
        for y in [1,2]:
            s.pair(4,y,z,'polished_deepslate_wall' if y==2 else BLACK)
    for z in range(3,7):
        s.row(2,z,2,'birch_slab')
    for z in [4,5]:
        s.row(2,z,1,BLACK)
    s[0,3,5]='cauldron'
    s.squares(-5,2,11,[(5,9,3,IRON,BLACK)])
    s.squares(-1,2,16,[(6,13,5,'light_gray_wool',IRON)])
    s[-2,7,0]=s[1,7,0]=IRON
    for z in range(-4,-1):
        s[0,16,z]='red_wool'
    s.save('ketch')


def xebec():
    s = Ship()
    s.hull(-14, [(3,1),(3,2),(3,3),(10,4),(4,3),(3,2),(2,1),(1,0)], RED, BONE, OAK, 'acacia_slab', 3)
    s.ports(4,2,[-5,-2,2,4])
    s.posts(2,-10,0,-12)
    for z in [-10,9]:
        s.pair(2,2,z,RED)
        s.pair(2,3,z,'lantern')
    for sign in (-1,1):
        for i in range(3):
            s[0,2+i//2,sign*(13+i)]=RED
            s[0,3+i//2,sign*(13+i)]=OAK
    s[0,1,15]=s[0,1,16]=IRON
    for z,aft,w,h in [(-8,-12,7,7),(0,-5,9,11),(9,5,8,9)]:
        s.mast(z,2,5+h*2//3)
        for i in range(h):
            for j in range(w-i*w//h):
                s[0,5+i,aft+j]='red_wool' if i//2%2==0 else BONE
            s[0,5+i,aft+w-i*w//h]=SPAR
    s[0,6,-5] = SPAR
    s.save('xebec')


def wraith():
    s = Ship()
    s.hull(-13, [(1,1),(2,3),(17,4),(3,3),(2,2),(1,1),(1,0)], REEF, 'cyan_wool', DARK, 'warped_fence', 3)
    s.ports(4,2,[-4,-1,3])
    s.posts(2,-9,1,-11)
    s.pair(1,3,-13,'soul_lantern')
    s.pair(1,1,-13,'light_blue_stained_glass')
    for i,z in enumerate([-9,-7,-5,0,2,4,6]):
        for y in range(1,3+i%3):
            s.pair(4,y,z,'stripped_spruce_log' if y<3 else 'dark_oak_fence')
        s[5*(-1)**i,2,z] = ['pink_wool','green_wool','purple_wool'][i%3]
    s.mast(-7,2,6)
    s.mast(-8,6,8)
    s.row(6,-7,3,REEF)
    for x in [-3,-2,1,3]:
        s[x,5,-7]='cyan_wool'
    s.mast(3,2,16)
    s.row(13,4,5,REEF)
    for x,b in enumerate([7,5,6,9,7,6,8,6,5,8,7], -5):
        for y in range(b,13):
            if (x,y) not in [(-3,10),(-3,9),(2,8),(2,9),(3,9)]:
                s[x,y,4]='cyan_wool' if x%3 else 'light_gray_wool'
    s.jib(11,5,7,'cyan_wool')
    for h in range(4):
        for z in range(-6+h,-1):
            s[0,6+h,z] = IRON if h%2 else 'cyan_wool'
    for i in range(3):
        s[5,1-i,4] = 'green_wool'
        s[-5,1-i,-7] = 'green_wool'
    s[5,2,4] = s[-5,2,-7] = 'green_wool'
    s[0,3,13]=s[1,3,13]=REEF
    s[1,4,13]='soul_lantern'
    s.save('wraith')


def galleon():
    s = Ship()
    # The lower gun deck doubles as the watertight floor. The upper deck overhangs it.
    for z in range(-16,18):
        w = min(4, (17-z)//2+1, z+19)
        u = max(0,w-2)
        if -14 <= z <= 13:
            s.row(0,z,u,DARK)
            s.pair(u,1,z,RED)
            s.pair(u,2,z,DARK)
        s.row(3,z,w,SPRUCE)
        s.pair(w,3,z,GOLD)
        s.pair(w,4,z,RAIL)
        if -12 <= z <= 12:
            s[0,-1,z] = DARK
        if z in (-14,13):
            s.row(1,z,u,RED)
            s.row(2,z,u,DARK)
    s.keel(6,-4,4)
    for z in (-8,-3,2,7):
        for y in (1,4):
            s.pair(2 if y==1 else 4,y,z,BLACK)
            s.pair(3 if y==1 else 5,y,z,'polished_blackstone_wall')
            if y == 4:
                s.pair(6,y,z,'polished_blackstone_wall')
    for z in [-2,-3,-4]:
        del s[0,3,z]
    for i in range(3):
        for y in range(1,1+i):
            s[0,y,-2-i]=DARK
        s[0,1+i,-2-i]=STAIR
    for z in range(-16,-10):
        s.row(5,z,4,SPRUCE)
        s.pair(4,4,z,RED)
        s.pair(4,6,z,RAIL)
        for x in range(-3,4):
            del s[x,3,z]
        if z == -11:
            s.row(4,z,3,DARK)
    s.row(6,-16,4,DARK)
    s.pair(3,4,-10,STAIR)
    s.pair(3,5,-11,STAIR)
    s.posts(6,-13,2,-14)
    s.row(5,-16,4,GOLD)
    s.pair(4,7,-16,'lantern')
    s.row(4,-16,3,'yellow_stained_glass')
    for z in range(-15,-11):
        s.pair(4,4,z,'yellow_stained_glass')
    for z,h,w in [(-9,17,3),(3,22,5),(11,19,4)]:
        s.squares(z,4,h,[(7,9,w,BLACK,'red_wool'),(12,13,w-2,BONE,BONE)])
    for h in range(20,23):
        for z in range(-3,3):
            s[0,h,z]=BLACK
    s.jib(18,8,6,BONE)
    for i in range(4):
        s[0,4+i,16+i//2]=RED
        s[0,5+i,16+i//2]=GOLD
    s.save('galleon')


if __name__ == '__main__':
    cutter()
    black_sails(False)
    lugger()
    ketch()
    black_sails(True)
    xebec()
    wraith()
    galleon()
