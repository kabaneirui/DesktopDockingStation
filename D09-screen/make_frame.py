"""D09 panel prototype • dimensions in mm. Python 3, no CAD dependencies.
Z=0 is the visible face on the build plate. Local origin is the screen centre.
"""
from itertools import product
from pathlib import Path
from math import sqrt, sin,cos,pi
from collections import Counter
import struct
out=Path(__file__).resolve().parent
SX,SY,ST=231.0,64.3,4.8
WX,WY=SX/2-1.5,SY/2-1.5
PX,PY=SX/2+0.5,SY/2+0.5
lip,height=2.,8.
HX,HY,R=120.,25.,1.6

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def mesh(name,tab=False,sample=False):
    holes=[(HX,HY)] if tab or sample else list(product([-HX,HX],[-HY,HY]))
    def grid(x,y):
        x=set(x);y=set(y)
        for a,b in holes:
            x.update(a+i/2 for i in range(-4,5)); y.update(b+i/2 for i in range(-4,5))
        return sorted(x),sorted(y)
    if tab:
        x,y=grid([110,124],[20,30]);z=[0,2.4]
    else:
        x,y=grid([s*i for s in [-1,1] for i in [88,WX,PX,124]], [s*i for s in [-1,1] for i in [16,WY,PY,39]])
        if sample:x=[84]+[v for v in x if v>84];y=[9]+[v for v in y if v>9]
        z=[0,lip,height]
    axis=x,y,z
    def exists(x,y,z):
        if any(max(abs(x-a),abs(y-b))<2 for a,b in holes):return False
        if tab:return True
        x,y=abs(x),abs(y)
        if z<lip:return x>WX or y>WY
        # Four independent rear corner seats, with flex exits on every side.
        return (x>PX or y>PY) and x>88 and y>16
    def point(q):
        x,y,z=[v[i] for v,i in zip(axis,q)]
        for a,b in holes:
            u,v=x-a,y-b
            if max(abs(u),abs(v))==2:
                # Map a square cut-out boundary to a 32-sided round bore.
                t=(v/2 if u==2 else 2-u/2 if v==2 else 4-v/2 if u==-2 else 6+u/2)*pi/4
                x=round(a+R*cos(t),6);y=round(b+R*sin(t),6)
        return x,y,z
    cells={q for q in product(*(range(len(v)-1) for v in axis)) if exists(*[(v[i]+v[i+1])/2 for i,v in zip(q,axis)])}
    tris=[]
    for q in sorted(cells):
        for k in range(3):
            for d in (-1,1):
                n=list(q); n[k]+=d
                if tuple(n) in cells:continue
                face=[]
                for a,b in [(0,0),(1,0),(1,1),(0,1)]:
                    r=list(q);r[k]+=int(d>0);r[(k+1)%3]+=a;r[(k+2)%3]+=b;face.append(point(r))
                if d<0:face.reverse()
                tris.extend([(face[0],face[1],face[2]),(face[2],face[3],face[0])])
    shift=[min(v) for v in axis];volume=0;edges=Counter()
    with (out/(name+'.stl')).open('wb') as f:
        f.write(struct.pack('<80sI',('D09 mm '+name).encode(),len(tris)))
        for t in tris:
            a,b,c=[sub(p,shift) for p in t];n=cross(sub(b,a),sub(c,a));l=sqrt(dot(n,n));assert l>1e-8
            volume+=dot(a,n)/6;edges.update([(a,b),(b,c),(c,a)])
            f.write(struct.pack('<12fH',*[v/l for v in n],*a,*b,*c,0))
    assert volume>0 and all(v==edges[b,a]==1 for (a,b),v in edges.items())
    # Euler characteristic for one closed surface with one handle per bore/window.
    chi=len({a for a,b in edges})-len(edges)//2+len(tris)
    assert chi==2-2*(len(holes)+int(not(tab or sample)))
    print(name, [v[-1]-v[0] for v in axis],len(tris),'triangles',round(volume/1000,3),'cm³')
if __name__=='__main__':
    mesh('01_corner_test',sample=True);mesh('02_bezel');mesh('03_retainer_x4',tab=True)
