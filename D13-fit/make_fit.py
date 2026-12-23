"""Build a flat-print side gauge for the front 80 mm of D/13. Units: mm."""
from pathlib import Path
from collections import Counter
from math import dist
from struct import pack

# x points towards user, y is height above desk, z is print thickness.
front, rail, tip, clearance = 80, 19, 80-26, 29
profile = [(0,clearance), (tip-2,clearance), (tip,clearance+2), (tip+2,clearance),
           (front-rail,clearance), (front-rail,0), (front,0), (front,6),
           (59,84), (59,90), (0,90), (0,84), (55,84), (68,35), (0,35)]
width = 10

def turn(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def triangles(poly):
    ring = list(poly)
    while len(ring)>3:
        for i,b in enumerate(ring):
            a,c=ring[i-1],ring[(i+1)%len(ring)]
            if turn(a,b,c)<=0: continue
            if any(min(turn(a,b,p),turn(b,c,p),turn(c,a,p))>=0
                   for p in ring if p not in (a,b,c)): continue
            yield a,b,c
            ring.pop(i)
            break
        else: raise ValueError('Invalid profile')
    yield tuple(ring)

def cross(a,b):
    return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))

def mesh():
    for tri in triangles(profile):
        yield tuple(p+(0,) for p in tri[::-1])
        yield tuple(p+(width,) for p in tri)
    for p,q in zip(profile,profile[1:]+profile[:1]):
        yield p+(0,),q+(0,),q+(width,)
        yield p+(0,),q+(width,),p+(width,)

if __name__=='__main__':
    faces=list(mesh())
    out=bytearray(pack('<80sI',b'D13 | stand clearance gauge | mm | not load bearing',len(faces)))
    edges=Counter(); volume=0
    for a,b,c in faces:
        edges.update([(a,b),(b,c),(c,a)])
        n=cross(tuple(x-y for x,y in zip(b,a)),tuple(x-y for x,y in zip(c,a)))
        length=dist(n,(0,0,0)); assert length>0
        volume+=sum(x*y for x,y in zip(a,n))/6
        out.extend(pack('<12fH',*(x/length for x in n),*a,*b,*c,0))
    assert all(edges[u,v]==edges[v,u]==1 for u,v in edges)
    area=sum(turn((0,0),a,b) for a,b in zip(profile,profile[1:]+profile[:1]))/2
    assert volume>0 and abs(volume-area*width)<1e-5
    Path(__file__).with_name('D13-toe-fit.stl').write_bytes(out)
    print(len(faces),'triangles; solid volume',round(volume,2),'mm³')
