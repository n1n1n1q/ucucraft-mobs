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
    # A gaff sail. The boom clears a head at the wheel and the peak rises aft.
    s.mast(2, 2, 11)
    for z in range(-6, 2):
        s[0,5,z] = SPAR+'[axis=z]'
        peak = 9+(1-z)//3
        for h in range(6, peak):
            s[0,h,z] = BONE
        s[0,peak,z] = SPAR+'[axis=z]'
    for z,h,color in [(-3,7,'blue_wool'),(-1,8,'brown_wool'),(-5,9,'light_gray_wool'),(-5,6,'light_gray_wool')]:
        s[0,h,z] = color
    for z in range(-1,2):
        s[0,11,z] = 'blue_wool'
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
    # A real hull: three cells under water, two rows of guns above it, hollow inside.
    aft, fore = -14, 12
    def beam(z):
        return 4 if z <= 7 else max(1, 4-(z-6)//2)
    def low(z):
        return max(1, beam(z+2)-1)
    for z in range(aft, fore+1):
        w, u = beam(z), low(z)
        end = z in (aft, fore)
        if aft+2 <= z <= fore-3:
            s.row(-3, z, u if z > 4 else u-1, DARK)
            for x in range(-u+1, u):
                s.setdefault((x,-2,z), '~')
                s.setdefault((x,-1,z), '~')
            s.pair(u,-2,z,DARK)
            s.pair(u,-1,z,DARK)
        if z in (aft+2, fore-3):
            for y in (-3,-2,-1):
                s.row(y,z,u,DARK)
        if aft+1 <= z <= fore-1:
            s.pair(min(w,u+1),0,z,RED)
            if u+1 < w:
                s.pair(w,0,z,DARK)
            if z in (aft+1, fore-1):
                s.row(0,z,min(w,u+1),RED)
        if z < aft+2:
            s.row(0,z,w,DARK)
        if z >= fore-3:
            s.row(0,z,min(w,u+1),DARK)
        s.pair(w,1,z,DARK)
        s.row(2,z,w,SPRUCE)
        s.pair(w,2,z,GOLD)
        s.pair(w,3,z,DARK if end else RAIL)
        if end:
            s.row(1,z,w,DARK)
    for z in (-9,-4,1):
        s.pair(4,1,z,BLACK)
        s.pair(5,1,z,'polished_blackstone_wall')
    for z in (-6,-2,2,5):
        s.pair(4,3,z,BLACK)
        s.pair(5,3,z,'polished_blackstone_wall')
    for z in range(-9, 6):
        s[0,-4,z] = DARK
        if -5 <= z <= 2:
            s[0,-5,z] = DARK
    # Main hatch. The mast goes down to the keel and carries the ladder.
    for z in range(-6,1):
        for x in (-1,0,1):
            s.pop((x,2,z), None)
    for y in range(-2,2):
        s[0,y,1] = SPAR
        s[0,y,0] = 'ladder[facing=north]'
    s[0,2,1] = SPAR
    s[0,2,0] = 'ladder[facing=north]'
    # Stern castle: lit windows below, the wheel on top.
    for z in range(aft,-10):
        s.pair(4,3,z,RED)
        s.pair(4,4,z,GOLD)
        s.row(4,z,3,SPRUCE)
        s.pair(4,5,z,RAIL)
    for z in (-12,-11):
        s.pair(4,3,z,'yellow_stained_glass')
    s.row(3,aft,4,RED)
    for x in (1,3):
        s.pair(x,3,aft,'yellow_stained_glass')
        s.pair(x,1,aft,'yellow_stained_glass')
    s.row(5,aft,4,RED)
    s.pair(4,6,aft,'lantern')
    s.pair(3,3,-10,STAIR)
    s.pair(3,4,-11,STAIR)
    s.posts(5,-12,2,-12)
    for z, courses, top in [(-7,[(7,10,3)],12),(1,[(6,10,5),(13,15,4)],20),(7,[(6,9,4),(12,13,3)],15)]:
        s.mast(z,3,top)
        for foot, head, width in courses:
            for h in range(foot, head+1):
                s.row(h, z+1, width-int(h == head and width > 3), 'red_wool' if h == foot else BLACK if foot < 8 and h == foot+1 else BONE)
            s.row(head+1, z+1, width, SPAR+'[axis=x]')
    s.row(18,1,1,DARK)
    for h in (19,20):
        for z in range(-2,1):
            s[0,h,z] = BLACK
    for i in range(6):
        s[0,3+i//2,11+i] = SPAR+'[axis=z]'
        if i % 2:
            s[0,4+i//2,11+i] = SPAR+'[axis=z]'
    s[0,2,13] = GOLD
    s.jib(15,6,5,BONE)
    for k in [k for k,v in s.items() if v == '~' and k[1] > 0]:
        del s[k]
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
