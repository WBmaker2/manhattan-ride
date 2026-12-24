"""Takes the generic buildings off the hero sites, and writes the hero footprints as collision walls. raw/city0.json is the output of prep.py."""
import json,math,shapely,sys
sys.path.insert(0,'/home/user/nyc/src')
from shapely.strtree import STRtree
c=json.load(open('raw/city0.json')); S=json.load(open('raw/heroes.json'))
SKIP={'esb','chrysler','guggenheim'}   # already hand-made, already off the map
EXTRA=json.load(open('raw/hero_extra.json')) # name -> {o,a,clear:[ring],wall:[ring],keep}
def world(h,r): a=math.radians(h['a']); q,s=math.cos(a),math.sin(a); return [(h['o'][0]+x*q-y*s,-(h['o'][1]+x*s+y*q)) for x,y in r]
P=[];W=[];O=[]
PARK=shapely.Polygon([((lo+73.9855)*84420,-(la-40.758)*111052) for la,lo in((40.76810,-73.98190),(40.76435,-73.97305),(40.79685,-73.94935),(40.80060,-73.95815))]).buffer(-12)
for k,h in S.items():
    if k in SKIP: continue
    r=world(h,h['ring']); e={}; P.append((k,shapely.Polygon(shapely.make_valid(shapely.Polygon(r)).convex_hull if k=='intrepid' else r).buffer(0)))
    for w in e.get('wall',[h['ring']]): W.append(world(h,w))
for k,e in EXTRA.items():
    h=S.get(e.get('of',k),e)
    for r in e.get('clear',[]): P.append((k,shapely.Polygon(world(h,r)).buffer(0)))
    for r in e.get('open',[]): O.append(shapely.Polygon(world(h,r)).buffer(0))
    if 1:
        for r in e.get('wall',[]): W.append(world(h,r))
T=STRtree([p for _,p in P]); n={}
for key,ch in c['chunks'].items():
    i,j=map(int,key.split(',')); X,Z=i*512,j*512; keep=[]
    for b in ch['b']:
        r=b[9][0]; x=z=0; q=[]
        for t in range(0,len(r),2): x+=r[t]; z+=r[t+1]; q.append((X+x/10,Z+z/10))
        g=shapely.make_valid(shapely.Polygon(q)); hit=None
        for t in T.query(g):
            if g.area and g.intersection(P[t][1]).area>.45*g.area: hit=P[t][0]
        if hit: n[hit]=n.get(hit,0)+1
        else:
            if PARK.contains(g.centroid): # lodges and pavilions: low, and without shop fronts
                b[10]=['0'*len(v) for v in b[10]]; b[3]=55 if b[3]==110 else min(b[3],120)
            keep.append(b)
    ch['b']=keep; A=[P[t][1] for t in T.query(shapely.box(X,Z,X+512,Z+512))]+O
    free=lambda x,z,d: not any(p.distance(shapely.Point(x,z))<d for p in A)
    ch['t']=[t for t in ch['t'] if free(X+t[0]/10,Z+t[1]/10,2.5)]; ch['p']=[t for t in ch['p'] if free(X+t[1]/10,Z+t[2]/10,.6)]
def obb(o): x,z,w,d,a,_=o; a/=100; u=(math.cos(a)*w/2,math.sin(a)*w/2); v=(-math.sin(a)*d/2,math.cos(a)*d/2); return shapely.Polygon([(x-u[0]-v[0],z-u[1]-v[1]),(x+u[0]-v[0],z+u[1]-v[1]),(x+u[0]+v[0],z+u[1]+v[1]),(x-u[0]+v[0],z-u[1]+v[1])])
k0=len(c['obox']); c['obox']=[o for o in c['obox'] if not any(P[t][1].intersection(obb(o)).area>.4*o[2]*o[3] for t in T.query(obb(o)))]; print('outer boxes removed',k0-len(c['obox']))
c['heroes']=[[round(v*10) for p in shapely.Polygon(r).simplify(.3).exterior.coords[:-1] for v in p] for r in W]
json.dump(c,open('game/data/city.json','w'),separators=(',',':')); print(n,len(W))
