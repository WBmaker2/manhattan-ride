"""Overture (OSM + NYC open data) -> compact city file for the game and Blender.
Coordinates: metres, x=east, z=south, origin at Times Square."""
import pyarrow.parquet as pq, pyarrow.compute as pc, numpy as np, shapely, json, gzip, math, time, collections, hashlib, re, sys
from shapely import STRtree
from shapely.geometry import Point, Polygon, LineString, box, MultiPolygon
from shapely.ops import unary_union, substring
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
T0=time.time(); log=lambda *a:print(f'{time.time()-T0:5.0f}s',*a,flush=True)
LAT,LON=40.7580,-73.9855; KY=111132.95-559.85*math.cos(2*math.radians(40.78)); KX=111412.84*math.cos(math.radians(40.78))-93.5*math.cos(3*math.radians(40.78))
C=512
def proj(c): return np.column_stack([(c[:,0]-LON)*KX,-(c[:,1]-LAT)*KY])
def geom(w): return shapely.transform(shapely.from_wkb(w),proj)
def load(t,cols=None): return pq.read_table(f'raw/{t}.parquet',columns=cols)
def H(s): return int(hashlib.md5(str(s).encode()).hexdigest()[:8],16)
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    return [p for q in getattr(g,'geoms',[]) for p in polys(q)]
def lines(g):
    if g.is_empty: return []
    if g.geom_type=='LineString': return [g]
    return [p for q in getattr(g,'geoms',[]) for p in lines(q)]
prim=lambda x:(x['names'] or {}).get('primary') if x['names'] else None
rng=np.random.default_rng(7)
# ---------- land
land=load('land').to_pylist(); infra=load('infrastructure').to_pylist()
isl=[geom(x['geometry']) for x in land if prim(x)=='Manhattan Island'][0]
piers=[geom(x['geometry']) for x in infra if x['class']=='pier']; print('piers',len(piers))
piers=[p.buffer(.05) if p.area>0 else p.buffer(3) for p in piers]
main=unary_union([isl]+[p for p in piers if p.intersects(isl)]).buffer(.6,join_style=2).buffer(-.6,join_style=2)
main=max(polys(main),key=lambda p:p.area); main=Polygon(main.exterior,[r for r in main.interiors if Polygon(r).area>400]).simplify(.4)
sh=main.buffer(5); shapely.prepare(sh); shapely.prepare(main); log('island',main.area/1e6,len(main.exterior.coords),main.bounds)
water=[(x['class'],geom(x['geometry'])) for x in load('water').to_pylist()]
# ---------- terrain
D=np.load('raw/dem.npz'); A=np.clip(D['a'],-2,140); n=2**int(D['z'])
S=16; gx0=math.floor(main.bounds[0]/C)*C; gz0=math.floor(main.bounds[1]/C)*C; gx1=math.ceil(main.bounds[2]/C)*C; gz1=math.ceil(main.bounds[3]/C)*C
nx=(gx1-gx0)//S+1; nz=(gz1-gz0)//S+1
xs=gx0+np.arange(nx)*S; zs=gz0+np.arange(nz)*S; XX,ZZ=np.meshgrid(xs,zs)
lon=XX/KX+LON; lat=-ZZ/KY+LAT
px=((lon+180)/360*n-D['x0'])*256; py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-D['y0'])*256
Hh=map_coordinates(gaussian_filter(A,1.6),[py,px],order=1,mode='nearest')
inside=shapely.contains_xy(main,XX,ZZ); Hh=np.where(inside,np.maximum(Hh,2.0),np.nan)
idx=distance_transform_edt(~inside,return_distances=False,return_indices=True); Hh=np.maximum(gaussian_filter(Hh[tuple(idx)],.8),2.0)
def gh(x,z):
    fx=np.clip((np.asarray(x)-gx0)/S,0,nx-1.001); fz=np.clip((np.asarray(z)-gz0)/S,0,nz-1.001); i=fx.astype(int); j=fz.astype(int); u=fx-i; v=fz-j
    a,b,c,d=Hh[j,i],Hh[j,i+1],Hh[j+1,i],Hh[j+1,i+1]
    return np.where(u+v<=1,a+(b-a)*u+(c-a)*v,d+(c-d)*(1-u)+(b-d)*(1-v))
log('terrain',Hh.shape,Hh.max())
# ---------- roads
seg=[x for x in load('segment').to_pylist() if x['subtype'] in('road','rail')]
con={}
VK={'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4,'residential':5,'unclassified':5,'living_street':6,'service':7,'unknown':9,'cycleway':8,'pedestrian':10,'path':11,'track':11,'footway':12,'steps':13,'bridleway':12}
E=[];decks=[]
def cover(rules,key,a,b,test):
    m=(a+b)/2
    for r in rules or []:
        s,e=(r['between'] or [0,1])
        if s-1e-6<=m<=e+1e-6 and test(r[key]): return True
    return False
for x in seg:
    bb=x['bbox']; 
    g=geom(x['geometry'])
    if not sh.intersects(g): continue
    rail=x['subtype']=='rail'; cs=x['connectors'] or []
    L=g.length
    if L<.5: continue
    if rail:
        ups=[r for r in (x['level_rules'] or []) if r['value']>0]+[r for r in (x['rail_flags'] or []) if 'is_bridge' in (r['values'] or [])]
        for r in ups[:1]:
            s,e=(r['between'] or [0,1]); d=substring(g,s*L,e*L).intersection(sh)
            for l in lines(d):
                if l.length>25: decks.append(['rail',4.2,8.5,l.simplify(.4)])
        continue
    k=VK.get(x['class']); 
    if k is None: continue
    sub=x['subclass']; link=sub=='link'
    ow=0
    for r in x['access_restrictions'] or []:
        w=r['when'] or {}
        if r['access_type']=='denied' and not w.get('mode') and w.get('heading') and r['between'] is None: ow=1 if w['heading']=='backward' else -1
    ats=sorted({(round(c['at'],7),c['connector_id']) for c in cs})
    if not ats or ats[0][0]>1e-5: ats.insert(0,(0.,'s'+x['id']))
    if ats[-1][0]<1-1e-5: ats.append((1.,'e'+x['id']))
    # split foot paths less: only keep whole
    if k>=12: ats=[ats[0],ats[-1]]
    for (a,ca),(b,cb) in zip(ats,ats[1:]):
        if (b-a)*L<.3: continue
        lv=cover(x['level_rules'],'value',a,b,lambda v:v>0) or cover(x['road_flags'],'values',a,b,lambda v:v and 'is_bridge' in v)
        dn=cover(x['level_rules'],'value',a,b,lambda v:v<0) or cover(x['road_flags'],'values',a,b,lambda v:v and ('is_tunnel' in v or 'is_indoor' in v))
        if cover(x['road_flags'],'values',a,b,lambda v:v and 'is_under_construction' in v) or cover(x['road_flags'],'values',a,b,lambda v:v and 'is_indoor' in v): continue
        gg=substring(g,a*L,b*L)
        if lv and re.match('(Brooklyn|Manhattan|Williamsburg|Ed Koch Queensboro|Queensboro|George Washington) Bridge',prim(x) or ''): continue
        if lv and (k in(0,1) or link or prim(x)=='High Line' or gg.length>90 and k<12 and k!=10):
            hl=prim(x)=='High Line'
            for l in lines(gg.intersection(sh)): decks.append(['high' if hl else 'road',3.5 if hl else (3.2 if link else 6),9 if hl else 7,l.simplify(.3)])
            continue
        if dn and k in (0,1,7,12,13): continue
        if dn and gg.length>150: continue
        if not sh.contains(gg): 
            q=lines(gg.intersection(sh)); 
            if not q: continue
            gg=max(q,key=lambda t:t.length); 
            if gg.length<3: continue
            if gg.project(Point(substring(g,a*L,b*L).coords[0]))>1: pass
        E.append(dict(a=ca,b=cb,k=k,ow=ow,n=prim(x),sub=sub,g=gg,link=link))
BR={}
for x in seg:
    n=prim(x)
    if n and re.match('(Brooklyn|Manhattan|Williamsburg|Ed Koch Queensboro|Queensboro|George Washington) Bridge',n): BR.setdefault(n,[]).append(np.array(geom(x['geometry']).coords))
wat=unary_union([shapely.make_valid(g) for c,g in water if c in('ocean','river','strait') and g.area>1e4])
bridges={}
for n,v in BR.items():
    P=np.vstack(v); m=P.mean(0); d=np.linalg.svd(P-m,full_matrices=False)[2][0]; l=LineString([m-d*3000,m+d*3000]).intersection(wat); ls=[t for t in lines(l) if t.length>120]; q=[(round((np.array(t.coords[0])-m)@d),round((np.array(t.coords[-1])-m)@d)) for t in ls]
    bridges[n]=dict(m=m.round(1).tolist(),d=d.round(5).tolist(),water=q,ext=[round(((P-m)@d).min()),round(((P-m)@d).max())])
print(bridges); json.dump(bridges,open('raw/bridges.json','w'))
log('edges',len(E),'decks',len(decks))
# ---------- buildings load
cols=['id','names','height','min_height','is_underground','num_floors','class','subtype','facade_color','facade_material','roof_shape','roof_direction','roof_height','roof_orientation','roof_color','geometry','bbox']
bt=load('building',cols+['has_parts']); 
pt=load('building_part',[c for c in cols if c not in('class','subtype')]+['building_id']).to_pylist(); parts=collections.defaultdict(list)
for p in pt: parts[p['building_id']].append(p)
xm=bt.column('bbox').combine_chunks(); 
G=shapely.transform(shapely.from_wkb(bt.column('geometry').to_pylist()),proj); cen=shapely.centroid(G); inn=shapely.contains(sh,cen)
# bridge towers are modelled separately, so drop their footprints
tw=np.zeros(len(G),bool); _h=pc.fill_null(bt.column('height'),0).to_numpy(); _a=shapely.area(G); _c=shapely.get_coordinates(cen)
for n in ('Brooklyn Bridge','Manhattan Bridge','Williamsburg Bridge','Queensboro Bridge'):
    b=bridges[n]; d=np.array(b['d']); tw|=(abs((_c-np.array(b['m']))@np.array([-d[1],d[0]]))<12)&(abs((_c-np.array(b['m']))@d)<700)&(_h>80)&(_h<112)&(_a<500)
print('bridge towers skipped',tw.sum()); inn&=~tw
rows=bt.filter(np.array(inn)).to_pylist(); GG=G[inn]; log('buildings',len(rows))
CUSTOM={'Empire State Building':'esb','Chrysler Building':'chrysler','One World Trade Center':'wtc','Oculus':'oculus','Vessel':'vessel'}
B=[]; custom={}
PT={'guggenheim':(40.78298,-73.95897),'oculus':(40.71143,-74.01113)}
PT={k:Point(proj(np.array([[v[1],v[0]]]))[0]) for k,v in PT.items()}
def hh(x,d=11):
    h=x['height'] or (x['num_floors'] and x['num_floors']*3.4) or d
    return max(3,h)
def addb(x,g,own,h0,h1,rs=None,rh=0,main=True,name=None,outer=None):
    for p in polys(g):
        p=shapely.remove_repeated_points(shapely.simplify(p,.12),.15)
        if p.is_empty or p.area<4 or len(p.exterior.coords)<4: continue
        B.append(dict(x=x,g=shapely.geometry.polygon.orient(p,1),own=own,h0=h0,h1=h1,rs=rs,rh=rh,name=name,o=outer or x))
for x,g in zip(rows,GG):
    nm=prim(x); 
    if x['is_underground']: continue
    hit=[k for k,p in PT.items() if g.contains(p)]
    if hit: mr=g.minimum_rotated_rectangle; print(hit,nm,x['height'],g.area); custom[hit[0]]=dict(c=[round(v,1) for v in g.centroid.coords[0]],h=hh(x),mrr=[[round(a,1) for a in p] for p in mr.exterior.coords[:4]]); continue
    if nm in CUSTOM and CUSTOM[nm] not in custom:
        custom[CUSTOM[nm]]=dict(c=[round(v,1) for v in g.centroid.coords[0]],h=hh(x)); mr=g.minimum_rotated_rectangle
        custom[CUSTOM[nm]]['mrr']=[[round(a,1) for a in p] for p in mr.exterior.coords[:4]]; continue
    g=shapely.make_valid(g)
    ps=[p for p in parts.get(x['id'],[]) if not p['is_underground']] if x['has_parts'] else []
    if ps:
        pg=[(p,shapely.make_valid(geom(p['geometry']))) for p in ps]
        solid=[(p,q) for p,q in pg if q.area>1]
        ground=[q for p,q in solid if (p['min_height'] or 0)<4]
        rest=g.difference(unary_union(ground).buffer(.3)) if ground else g
        if rest.area>.12*g.area: 
            lo=min([hh(p,20) for p,q in solid if (p['min_height'] or 0)<4] or [hh(x)]); addb(x,rest,x['id'],0,min(lo,hh(x)),name=nm)
        for p,q in solid:
            a=p['min_height'] or 0; b=hh(p,min(hh(x),20))
            if b<=a+.2: continue
            addb(p,q,x['id'],a,b,p['roof_shape'],p['roof_height'] or 0,name=nm,outer=x)
    else: addb(x,g,x['id'],x['min_height'] or 0,hh(x),x['roof_shape'],x['roof_height'] or 0,name=nm)
log('solids',len(B),custom)
bg=np.array([b['g'] for b in B]); btree=STRtree(bg); own=np.array([H(b['own']) for b in B]); bh0=np.array([b['h0'] for b in B]); bh1=np.array([b['h1'] for b in B])
gidx=np.where(bh0<4)[0]; gtree=STRtree(bg[gidx])
# ---------- road widths
def clearance(P,N,maxd=24):
    ray=shapely.linestrings(np.stack([P,P+N*maxd],1)); q,b=gtree.query(ray,'intersects'); d=np.full(len(P),maxd,float)
    dd=shapely.distance(shapely.points(P[q]),bg[gidx][b]); np.minimum.at(d,q,dd); return d
VR=[i for i,e in enumerate(E) if e['k']<=7]
def pn(fr):
    P=[];N=[]
    for i in VR:
        g=E[i]['g'];L=g.length;p=np.array(g.interpolate(L*fr).coords[0]);a=np.array(g.interpolate(max(0,L*fr-3)).coords[0]);b=np.array(g.interpolate(min(L,L*fr+3)).coords[0]);t=(b-a)/(np.linalg.norm(b-a)+1e-9);P.append(p);N.append([-t[1],t[0]])
    return np.array(P),np.array(N)
cl=np.zeros((3,2,len(VR)))
for q,fr in enumerate((.25,.5,.75)):
    P,N=pn(fr); cl[q,0]=clearance(P,N); cl[q,1]=clearance(P,-N)
cL,cR=np.median(cl[:,0],0),np.median(cl[:,1],0)
P,N=pn(.5); rt=STRtree([E[i]['g'] for i in VR]); dual=np.zeros((2,len(VR)))
for s,sg in enumerate((1,-1)):
    ray=shapely.linestrings(np.stack([P+N*sg*2,P+N*sg*34],1)); q,r=rt.query(ray,'intersects')
    for a,b in zip(q,r):
        ea,eb=E[VR[a]],E[VR[b]]
        if a!=b and ea['ow'] and eb['ow'] and ea['n'] and ea['n']==eb['n'] and abs(N[a]@N[b])>.95:
            d=eb['g'].distance(Point(P[a])); 
            if dual[s,a]==0 or d<dual[s,a]: dual[s,a]=d
for j,i in enumerate(VR):
    e=E[i];k=e['k'];c=min(cL[j],cR[j]); dd=dual[:,j]
    if k==0: w=5.6 if not e['link'] else 3
    elif k==7: w=min(2.6,max(1.6,c-.3))
    elif e['link']: w=min(4,max(2.6,c-3))
    elif dd.any():
        s=0 if dd[0] else 1; out=(cR if s==0 else cL)[j]; w=np.clip(min(dd[s]/2-1.6,out-4.6),3.3,7.8); e['dual']=1 if s==0 else -1
    elif k in(1,2,3,4) : w=np.clip(c-5,4.4,10)
    else: w=np.clip(c-4,3.1,6.2)
    e['w']=float(w); e['c']=float(c)
BIG={14,23,34,42,57,72,79,86,96,106,110,116,125,135,145,155,165,181}
grp=collections.defaultdict(list)
for i in VR:
    e=E[i]; m=re.match(r'(?:East|West) (\d+)\w* Street$',e['n'] or '')
    if m and int(m[1]) not in BIG: e['w']=min(e['w'],5.4)
    if e['n'] and e['k'] in range(1,7) and not e['link']: grp[(e['n'],'dual' in e)].append(e)
for es in grp.values():
    m=float(np.average(sorted(e['w'] for e in es)[len(es)//4:max(1,len(es)//4)+len(es)//2+1]))
    for e in es: e['w']=min(m,max(2.8,e['c']-1.8))
for e in E:
    if e['k']>7: e['w']={8:1.7,9:1.2,10:3.2 if e['n'] else 2,11:1.2,12:1.25,13:1.2}[e['k']]
    if e['n'] in('East Drive','West Drive','Center Drive','Terrace Drive','Park Drive South','Park Drive North'): e['w']=5.0;e['k']=10;e['drive']=1
log('widths',{n:round(np.mean([e['w'] for e in E if e['n']==n]),1) for n in('5th Avenue','Broadway','Park Avenue','West 34th Street','West 45th Street','Bleecker Street','Wall Street','East Drive')})
# ---------- graph
nodes={};NP=[]
def node(k,p):
    if k not in nodes: nodes[k]=len(NP);NP.append(p)
    return nodes[k]
GE=[e for e in E if e['k']<=11 and not(e['k'] in(7,9) and e['g'].length<25)and e['sub'] not in('sidewalk','crosswalk','parking_aisle')]
for e in GE:
    e['g']=e['g'].simplify(.25) if e['g'].length>4 else e['g']; c=e['g'].coords; e['na']=node(e['a'],c[0]); e['nb']=node(e['b'],c[-1])
adj=collections.defaultdict(list)
for e in GE:
    adj[e['na']].append((e,0)); adj[e['nb']].append((e,1))
def dirat(e,end):
    c=np.array(e['g'].coords); 
    if end: c=c[::-1]
    j=1
    while j<len(c)-1 and np.linalg.norm(c[j]-c[0])<4: j+=1
    d=c[j]-c[0]; return d/(np.linalg.norm(d)+1e-9)
sigs=STRtree([geom(x['geometry']) for x in infra if x['class']=='traffic_signals'])
nsig=np.zeros(len(NP),int)
for i in range(len(NP)):
    v=[(e,s) for e,s in adj[i] if 1<=e['k']<=6]
    for e,s in v:
        d0=dirat(e,s);t=0
        for f,r in v:
            if f is e: continue
            d1=dirat(f,r); sn=abs(d0[0]*d1[1]-d0[1]*d1[0])
            if sn>.45: t=max(t,(f['w']+1.2)/max(sn,.6))
        e['tb' if s else 'ta']=t
    if len(v)>=3 and len(sigs.query(Point(NP[i]).buffer(22),'intersects')): nsig[i]=1
log('graph',len(NP),len(GE),'signals',nsig.sum())
# ---------- facades
edges=[];eo=[]
for i,b in enumerate(B):
    for r in [b['g'].exterior]+list(b['g'].interiors):
        c=np.array(r.coords); edges.append(np.hstack([c[:-1],c[1:]])); eo.append(np.full(len(c)-1,i))
ED=np.vstack(edges);EO=np.concatenate(eo);d=ED[:,2:]-ED[:,:2];Le=np.linalg.norm(d,axis=1);Nn=np.column_stack([d[:,1],-d[:,0]])/Le[:,None];M=(ED[:,:2]+ED[:,2:])/2
et=np.zeros(len(ED),int)
q,bb=btree.query(shapely.points(M+Nn*.55),'intersects'); ok=(bb!=EO[q])&(bh0[bb]<=bh0[EO[q]]+.5); q,bb=q[ok],bb[ok]
full=bh1[bb]>=bh1[EO[q]]-.3; same=own[bb]==own[EO[q]]
partial=(~full)&(~same)&(bh1[bb]>bh0[EO[q]]+3); et[q[partial&(bh1[EO[q]]<70)]]=3; 
# street facing
ray=shapely.linestrings(np.stack([M+Nn*.9,M+Nn*26],1)); st=[e for e in E if 1<=e['k']<=6 or e['k']==10 and e['n']]; stT=STRtree([e['g'] for e in st]); sk=np.array([1 if e['k'] in(1,2,3,4) or e['w']>7 else 2 for e in st])
rq,rb=gtree.query(ray,'intersects'); blocked=np.zeros(len(ED),bool); oo=own[gidx[rb]]!=own[EO[rq]]; blocked[rq[oo]]=1
sq,sr=stT.query(ray,'intersects'); face=np.zeros(len(ED),int)
for a,b in zip(sq,sk[sr]):
    if face[a]!=1: face[a]=b
can=(~blocked)&(face>0)&(et==0)&(Le>2.2); et[can]=face[can]; et[q[full]]=4
log('facade types',np.bincount(et))
# ---------- styles
def hood(x,z):
    la=-z/KY+LAT; lo=x/KX+LON
    if la<40.7125: return 'fidi'
    if la<40.7185 and lo<-74.0: return 'tribeca'
    if la<40.7255 and lo<-73.9965: return 'soho'
    if la<40.7255: return 'les'
    if la<40.7395: return 'village' if lo<-73.99 else 'ev'
    if la<40.7480: return 'chelsea' if lo<-73.992 else 'gramercy'
    if la<40.7650: return 'hk' if lo<-73.9905 else 'midtown'
    if la<40.7980: return 'uws' if lo<-73.968 else 'ues'
    return 'harlem'
MIX={'fidi':[(3,4),(9,3),(5,2),(1,1)],'tribeca':[(4,5),(0,2),(3,2),(1,2)],'soho':[(4,6),(0,2),(3,1)],'les':[(0,6),(1,3),(2,1)],'village':[(0,6),(10,2),(1,2),(4,1)],'ev':[(0,6),(1,3),(2,1)],'chelsea':[(0,3),(4,2),(1,3),(5,1)],'gramercy':[(1,4),(3,2),(0,2),(9,1)],'hk':[(0,4),(1,3),(2,1),(5,1)],'midtown':[(3,4),(9,3),(1,2),(5,2)],'uws':[(10,3),(3,2),(1,4),(0,1)],'ues':[(3,3),(10,2),(2,2),(1,4)],'harlem':[(0,4),(10,3),(1,4)]}
def style(b,i):
    o=b['o'];h=b['h1'];m=b['x']['facade_material'] or o['facade_material'];s=H(b['own']);c=b['g'].centroid;hd=hood(c.x,c.y);tot=o['height'] or h
    if m=='glass': return [6,7,8][s%3]
    if m=='brick': return [0,1,11 if tot>30 else 0,10 if tot<20 else 1][s%4]
    if m in('stone','plaster'): return 3
    if m=='concrete': return 5
    if m=='metal': return 8
    a=shapely.minimum_rotated_rectangle(b['g']).area
    if tot>130: return [6,6,7,8,9,3,5,6][s%8] if hd in('midtown','fidi','hk','chelsea') else [6,7,2,8][s%4]
    if tot>70: 
        return {'midtown':[3,9,5,7,6,1,3,8],'fidi':[3,9,5,7,6,9,3,8]}.get(hd,[2,1,2,6,5,1,8,2])[s%8]
    if tot>30 and hd in('les','harlem','ev') and a>500: return 11 if s%3 else 1
    t=MIX[hd]; r=s%sum(w for _,w in t)
    for y,w in t:
        r-=w
        if r<0:
            if y==10 and tot>22: y=1
            if y==4 and tot>45: y=3
            if y==0 and tot>32: y=1
            return y
RS={None:0,'flat':0,'pyramidal':1,'dome':2,'onion':2,'round':0,'skillion':3,'gabled':4,'hipped':1,'mansard':0,'saltbox':4}
ch=collections.defaultdict(lambda:dict(b=[],a=[],r=[],l=[],t=[],p=[]))
key=lambda x,z:(math.floor(x/C),math.floor(z/C))
def enc(c,o):
    q=np.round((np.asarray(c)[:,:2]-np.array(o)*C)*10).astype(int); q=np.vstack([q[:1],np.diff(q,axis=0)]); return q.ravel().tolist()
ptr=0; cnt=0
for i,b in enumerate(B):
    rings=[b['g'].exterior]+list(b['g'].interiors); c=b['g'].centroid; k=key(c.x,c.y); R=[];tt=[]
    for r in rings:
        n=len(r.coords)-1; R.append(enc(np.array(r.coords)[:-1],k)); tt.append(''.join(map(str,et[ptr:ptr+n]))); ptr+=n
    cp=shapely.get_coordinates(b['g']); 
    zb=float(gh(cp[:,0],cp[:,1]).min()) if b['own']==b['x']['id'] else None
    if zb is None:
        cc=shapely.get_coordinates(geom(b['o']['geometry'])); zb=float(gh(cc[:,0],cc[:,1]).min())
    fc=b['x']['facade_color'] or b['o']['facade_color'] or 0
    ch[k]['b'].append([style(b,i),round(zb*10),round(b['h0']*10),round(b['h1']*10),RS.get(b['rs'],0),round(b['rh']*10),round(b['x']['roof_direction'] or 0),H(b['own'])%9973,fc,R,tt,round((b['o']['height'] or b['h1'])*10)]); cnt+=1
log('encoded',cnt)
# ---------- ground paint
kinds=[]
LU={'park':1,'garden':2,'grass':2,'flowerbed':2,'pitch':4,'playground':5,'dog_park':5,'pedestrian':6,'track':9,'recreation_ground':1,'cemetery':1,'golf_course':1,'fairway':2,'schoolyard':6,'construction':11,'greenfield':1,'bunker':10}
for x in load('land_use').to_pylist():
    if x['class'] in LU: kinds.append((LU[x['class']],geom(x['geometry'])))
for x in land:
    k={'wood':3,'forest':3,'scrub':3,'shrubbery':3,'grass':2,'grassland':2,'bare_rock':8,'scree':8,'sand':10,'beach':10,'wetland':3}.get(x['class'])
    if k: kinds.append((k,geom(x['geometry'])))
for c,g in water:
    if g.area>30 and c not in('ocean','river','strait','bay','shoal','fairway') : kinds.append((7,g))
for x in infra:
    if x['class']=='fountain' : kinds.append((7,geom(x['geometry'])))
order={1:0,11:1,3:2,2:3,5:4,6:5,9:6,4:7,10:8,8:9,7:10}
kinds=[(k,shapely.make_valid(g).simplify(.3)) for k,g in kinds if g.area>8 and sh.intersects(g)]; kinds.sort(key=lambda t:(order[t[0]],-t[1].area)); log('areas',len(kinds))
def split(g,fn,margin=2.5):
    x0,z0,x1,z1=g.bounds
    for i in range(math.floor((x0-margin)/C),math.floor((x1+margin)/C)+1):
        for j in range(math.floor((z0-margin)/C),math.floor((z1+margin)/C)+1):
            q=g.intersection(box(i*C-margin,j*C-margin,(i+1)*C+margin,(j+1)*C+margin)) if g.length>0 else g
            if not q.is_empty: fn((i,j),q)
def penc(p,k): return [enc(np.array(r.coords)[:-1],k) for r in [p.exterior]+list(p.interiors)]
for kd,g in kinds:
    split(g,lambda k,q:[ch[k]['a'].append([kd]+penc(p,k)) for p in polys(q) if p.area>4])
rb=[e['g'].buffer(e['w'],join_style=1,cap_style=1,quad_segs=5) for e in E if e['k']<=6]
sv=[e['g'].buffer(e['w'],cap_style=2) for e in E if e['k']==7]
R=unary_union(rb).buffer(3.2,quad_segs=5).buffer(-3.2,quad_segs=5); R=unary_union([R]+sv).simplify(.08); shapely.prepare(R); log('road area km2',R.area/1e6)
for p in polys(R): split(p,lambda k,q:[ch[k]['r'].append(penc(s,k)) for s in polys(q) if s.area>.5])
for e in E:
    if e['k']>=8 and e['sub'] not in('sidewalk','crosswalk'):
        kk={8:1,10:2 if not e.get('drive') else 3,11:0,12:0,13:4,9:0}[e['k']]
        split(e['g'].simplify(.2),lambda k,q:[ch[k]['l'].append([kk,round(e['w']*10),enc(np.array(l.coords),k)]) for l in lines(q) if l.length>1])
# ---------- points
DR=unary_union([e['g'].buffer(e['w']+.4) for e in E if e.get('drive')]); shapely.prepare(DR)
def okpts(P,m=.6,road=True):
    P=np.asarray(P,float).reshape(-1,2); g=shapely.points(P); bad=np.zeros(len(P),bool); q,_=gtree.query(g.astype(object) if False else shapely.buffer(g,m),'intersects'); bad[q]=1
    if road: bad|=shapely.contains(R,g)|shapely.contains(DR,g)
    bad|=~shapely.contains(main,g); return P[~bad]
class Grid:
    def __init__(s,P): 
        from scipy.spatial import cKDTree; s.t=cKDTree(P if len(P) else [[1e9,1e9]])
    def far(s,P,d): return P[s.t.query(P)[0]>d] if len(P) else P
pts=lambda cl:np.array([geom(x['geometry']).coords[0] for x in infra if x['class']==cl and x['bbox']['xmin']<-73.905 and geom(x['geometry']).geom_type=='Point' and sh.contains(geom(x['geometry']))]).reshape(-1,2)
trees=okpts([geom(x['geometry']).coords[0] for x in land if x['class']=='tree' and sh.contains(geom(x['geometry']))],.8)
def along(step,off,prob,ks,mn=25):
    o=[]
    for e in GE:
        if e['k'] in ks and e['g'].length>mn and not e['link']:
            L=e['g'].length;a=e.get('ta',0)+7;b=L-e.get('tb',0)-7;s=a+rng.random()*4
            c0=np.array(e['g'].coords)
            while s<b:
                p=np.array(e['g'].interpolate(s).coords[0]);t=np.array(e['g'].interpolate(min(L,s+1)).coords[0])-np.array(e['g'].interpolate(max(0,s-1)).coords[0]);t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])
                for sg in (1,-1):
                    if e.get('dual')==sg and rng.random()>.3: continue
                    if rng.random()<prob: o.append(np.r_[p+n*sg*(e['w']+off),t*sg])
                s+=step*(.85+.3*rng.random())
    return np.array(o).reshape(-1,4)
sT=along(9,1.3,.5,(5,6)); aT=along(11,1.3,.28,(1,2,3,4)); cand=okpts(np.vstack([sT,aT])[:,:2],1.2); cand=Grid(trees).far(cand,7)
# woods / parks scatter
solidbad=unary_union([g for k,g in kinds if k in(4,5,6,7,8,9,10)]+[e['g'].buffer(e['w']+.9) for e in E if e['k']>=8]); shapely.prepare(solidbad)
sc=[]
for kd,g in kinds:
    if kd in(1,3) and g.area>300:
        n=int(g.area/(75 if kd==3 else 260)); x0,z0,x1,z1=g.bounds; m=int(n*min(12,(x1-x0)*(z1-z0)/g.area)); p=np.column_stack([rng.uniform(x0,x1,m),rng.uniform(z0,z1,m)]); sc.append(p[shapely.contains_xy(g,p[:,0],p[:,1])])
sc=np.vstack(sc); sc=sc[~shapely.contains_xy(solidbad,sc[:,0],sc[:,1])]; sc=okpts(sc,2); 
from scipy.spatial import cKDTree
def thin(P,d):
    t=cKDTree(P);keep=np.ones(len(P),bool)
    for i,j in t.query_pairs(d): 
        if keep[i] and keep[j]: keep[j]=0
    return P[keep]
sc=thin(sc,4.2); sc=Grid(trees).far(sc,5); log('trees',len(trees),len(cand),len(sc))
for P,sz in((trees,0),(cand,0),(sc,1)):
    for x,z in P:
        k=key(x,z); ch[k]['t'].append([round((x-k[0]*C)*10),round((z-k[1]*C)*10),sz])
# furniture types: 0 lamp 1 hydrant 2 bench 3 bin 4 mailbox 5 busstop 6 bikeshare 7 subway 8 bikerack
def headed(P,off=.75):
    """snap to the nearest road edge direction"""
    P=np.asarray(P).reshape(-1,2); tr=STRtree([e['g'] for e in GE if e['k']<=6]); ge=[e for e in GE if e['k']<=6]; ix=tr.nearest(shapely.points(P)); o=[]
    for p,i in zip(P,ix):
        e=ge[i];s=e['g'].project(Point(p)); q=np.array(e['g'].interpolate(s).coords[0]); d=p-q; a=math.atan2(-d[0],-d[1]); o.append([p[0],p[1],a,np.linalg.norm(d)-e['w']])
    return np.array(o).reshape(-1,4)
L0=pts('street_lamp'); lam=along(33,.8,.62,(1,2,3,4,5,6)); lam=Grid(L0).far(okpts(lam[:,:2],.3),17); 
hy0=pts('fire_hydrant'); hy=Grid(hy0).far(okpts(along(70,.8,.5,(2,3,4,5))[:,:2],.4),45)
sub=np.array([geom(x['geometry']).coords[0] for x in infra if x['class'] in('subway_station',) and geom(x['geometry']).geom_type=='Point' and sh.contains(geom(x['geometry']))]).reshape(-1,2)
F={0:np.vstack([L0,lam]),1:np.vstack([hy0,hy]),2:pts('bench'),3:pts('waste_basket'),4:pts('post_box'),5:pts('bus_stop'),6:pts('bicycle_rental'),7:sub}
for t,P in F.items():
    if not len(P): continue
    P=okpts(P,.15,road=True); hd=headed(P)
    for x,z,a,_ in hd:
        k=key(x,z); ch[k]['p'].append([t,round((x-k[0]*C)*10),round((z-k[1]*C)*10),round(a*100)])
    log('furn',t,len(P))
# ---------- outer world
wu=unary_union([shapely.make_valid(g) for c,g in water if c in('ocean','river','strait','bay') and g.area>1e4]); bx0,bz1=proj(np.array([[-74.06,40.675]]))[0]; bx1,bz0=proj(np.array([[-73.90,40.885]]))[0]
out=box(bx0,bz0,bx1,bz1).difference(wu).difference(main.buffer(25)); out=[p.simplify(4) for p in polys(out) if p.area>3000]
oh=pc.fill_null(bt.column('height'),6).to_numpy(); ar=shapely.area(G); near=main.buffer(3200); shapely.prepare(near)
sel=(~inn)&(~tw)&(oh>13)&(ar>140)&shapely.contains(near,cen); ii=np.where(sel)[0]; score=oh[ii]*np.sqrt(ar[ii])/(300+shapely.distance(main,cen[ii])); ii=ii[np.argsort(-score)[:15000]]
ob=[]
for g,h in zip(shapely.minimum_rotated_rectangle(G[ii]),oh[ii]):
    c=np.array(g.exterior.coords); a=c[1]-c[0]; b=c[2]-c[1]; m=(c[0]+c[2])/2; ob.append([round(m[0]),round(m[1]),round(np.linalg.norm(a)),round(np.linalg.norm(b)),round(math.atan2(a[1],a[0])*100),round(h)])
log('outer',len(out),len(ob))
names=sorted({e['n'] for e in GE if e['n']}); ni={n:i for i,n in enumerate(names)}
edges=[[e['na'],e['nb'],e['k'],round(e['w']*10),e['ow'],ni.get(e['n'],-1),round(e.get('ta',0)*10),round(e.get('tb',0)*10),e.get('dual',0),(np.round(np.array(e['g'].coords)*10).astype(int)).ravel().tolist()] for e in GE]
data=dict(chunk=C,grid=[gx0,gz0,nx,nz,S],h=np.round(Hh*20).astype(int).ravel().tolist(),coast=[np.round(np.array(r.coords)*10).astype(int).ravel().tolist() for r in [main.exterior]+list(main.interiors)],
 chunks={f'{k[0]},{k[1]}':v for k,v in ch.items()},nodes=np.round(np.array(NP)*10).astype(int).ravel().tolist(),sig=nsig.tolist(),edges=edges,names=names,decks=[[k,w,h,np.round(np.array(l.coords)*10).astype(int).ravel().tolist()] for k,w,h,l in decks],outer=[np.round(np.array(p.exterior.coords)).astype(int).ravel().tolist() for p in out],obox=ob,custom=custom)
class NE(json.JSONEncoder):
    def default(s,o): return o.item() if hasattr(o,'item') else super().default(o)
s=json.dumps(data,separators=(',',':'),cls=NE).encode(); open('game/data/city.json','wb').write(s); z=gzip.compress(s,9); open('raw/city.gz','wb').write(z); log('size',len(s)/1e6,len(z)/1e6,'chunks',len(ch))
for k in 'barltp': print(k,sum(len(v[k]) for v in ch.values()),len(json.dumps([v[k] for v in ch.values()],cls=NE))/1e6)
