"""Assembles the whole island into one Blender file: terrain, painted streets, 57k building volumes, trees, landmarks."""
import sys,json,math,re,time; sys.path.insert(0,'/home/user/nyc/src')
from bl import *; import os, shapely
from shapely.geometry import Polygon, box
from mathutils.geometry import tessellate_polygon
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None; T0=time.time(); log=lambda *a: print(f'{time.time()-T0:5.0f}s',*a,flush=True)
reset(); S=bpy.context.scene; D=json.load(open('game/data/city.json')); gx,gz,nx,nz,st=D['grid']; H=np.array(D['h'],float).reshape(nz,nx)/20; C=512; TS=2048; RES=1024
os.makedirs('out/island',exist_ok=True)
def col(n):
    c=bpy.data.collections.new(n); S.collection.children.link(c); return c
def gh(x,z):
    u=np.clip((np.asarray(x)-gx)/st,0,nx-1.001); v=np.clip((np.asarray(z)-gz)/st,0,nz-1.001); i=u.astype(int); j=v.astype(int); u=u-i; v=v-j
    return (H[j,i]*(1-u)+H[j,i+1]*u)*(1-v)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*v
def dec(a): return np.cumsum(np.array(a,float).reshape(-1,2),0)/10
def mesh(name,V,F,mats,mi,uv,coll,colr=None):
    """V (n,3) game coords x,y,z -> Blender x,-z,y ; F list of index tuples"""
    V=np.round(np.asarray(V,np.float64)*8)/8; me=bpy.data.meshes.new(name); n=np.fromiter((len(f) for f in F),np.int32,len(F)); L=np.fromiter((i for f in F for i in f),np.int32,int(n.sum())); B=np.stack([V[:,0],-V[:,2],V[:,1]],1)
    me.vertices.add(len(B)); me.vertices.foreach_set('co',B.ravel())
    if not len(F): o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
    me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(n)[:-1]]).astype(np.int32))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.update(calc_edges=True); me.validate(); me.shade_flat(); o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
def imgmat(name,path,rough=.8,metal=0,sat=1,val=1):
    m=mat(name,(.5,.5,.5),rough,metal); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(path)); t.image.pack(); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; nt.links.new(t.outputs['Color'],hs.inputs['Color']); nt.links.new(hs.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
# ---- ground texture tiles
AC={1:'#58743a',2:'#58743a',3:'#4c5a33',4:'#6d7f4a',5:'#7d6f68',6:'#9a958b',7:'#1c3f66',8:'#77736b',9:'#8a4a3a',10:'#b8a983',11:'#8a7f6d'}
coast=[np.array(r,float).reshape(-1,2)/10 for r in D['coast']]; main=shapely.make_valid(Polygon(coast[0],coast[1:])); shapely.prepare(main); lo=coast[0].min(0); hi=coast[0].max(0)
tiles=[(i,j) for i in range(math.floor(lo[0]/TS),math.floor(hi[0]/TS)+1) for j in range(math.floor(lo[1]/TS),math.floor(hi[1]/TS)+1) if main.intersects(box(i*TS,j*TS,(i+1)*TS,(j+1)*TS))]
gcol=col('Terrain and streets'); SS=2
for i,j in tiles:
    R=RES*SS; k=R/TS; im=Image.new('RGB',(R,R),'#9d9991'); d=ImageDraw.Draw(im); P=lambda q:[((x-i*TS)*k,(z-j*TS)*k) for x,z in q]; cs=[(a,b) for a in range(i*4-1,i*4+5) for b in range(j*4-1,j*4+5) if f'{a},{b}' in D['chunks']]; ch=[(np.array([a*C,b*C]),D['chunks'][f'{a},{b}']) for a,b in cs]
    def fill(rings,o,c):
        if len(rings)==1: d.polygon(P(dec(rings[0])+o),fill=c); return
        Q=[P(dec(r)+o) for r in rings]; A=np.array(Q[0]); x0,y0=np.floor(A.min(0)).astype(int); x1,y1=np.ceil(A.max(0)).astype(int)+1; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,R),min(y1,R)
        if x1<=x0 or y1<=y0: return
        m=Image.new('1',(int(x1-x0),int(y1-y0))); e=ImageDraw.Draw(m)
        for n,q in enumerate(Q): e.polygon([(x-x0,y-y0) for x,y in q],fill=0 if n else 1)
        im.paste(c,(int(x0),int(y0)),m)
    for o,c in ch:
        for a in c['a']: fill(a[1:],o,AC[a[0]])
    for o,c in ch:
        for t,w,p in c['l']: d.line(P(dec(p)+o),fill='#4a4a4c' if t in(1,3) else '#8f8b82',width=max(1,round(w/5*k)),joint='curve')
    for o,c in ch:
        for r in c['r']: fill(r,o,'#48484b')
    for e in D['edges']:
        if 1<=e[2]<=6 and e[4]==0 and e[3]>36:
            p=np.array(e[9],float).reshape(-1,2)/10
            if p[:,0].max()>i*TS and p[:,0].min()<(i+1)*TS and p[:,1].max()>j*TS and p[:,1].min()<(j+1)*TS: d.line(P(p),fill='#a8893f',width=1)
    f=f'out/island/g_{i}_{j}.jpg'; im.resize((RES,RES),Image.BOX).save(f,quality=55); m=imgmat(f'ground_{i}_{j}',f,.92)
    a=np.arange(i*TS,(i+1)*TS,st*2); b=np.arange(j*TS,(j+1)*TS,st*2); q=st*2; V=[];F=[];vi={}
    def vid(x,z):
        key=(round(x,2),round(z,2))
        if key not in vi: vi[key]=len(V); V.append(key)
        return vi[key]
    X,Z=np.meshgrid(a,b); cells=shapely.box(X.ravel(),Z.ravel(),X.ravel()+q,Z.ravel()+q); inn=shapely.contains(main,cells); cr=shapely.intersects(main,cells)&~inn
    for x,z in zip(X.ravel()[inn],Z.ravel()[inn]): F.append((vid(x,z),vid(x,z+q),vid(x+q,z+q),vid(x+q,z)))
    for g in shapely.intersection(main,cells[cr]):
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            if p.geom_type!='Polygon' or p.area<.5: continue
            p=shapely.geometry.polygon.orient(p,-1); F.append(tuple(vid(*c) for c in p.exterior.coords[:-1]))
    V=np.array(V); Y=gh(V[:,0],V[:,1]); L=np.array([v for f in F for v in f]); uv=np.stack([(V[L,0]-i*TS)/TS,1-(V[L,1]-j*TS)/TS],1); o=mesh(f'ground_{i}_{j}',np.stack([V[:,0],Y,V[:,1]],1),F,[m],np.zeros(len(F)),uv,gcol)
log('ground',len(tiles))
V=[];F=[]
for r in coast:
    n=len(r); k=len(V); y=gh(r[:,0],r[:,1]); V+=[(x,-3,z) for x,z in r]+[(x,h+.4,z) for (x,z),h in zip(r,y)]; F+=[(k+a,k+(a+1)%n,k+n+(a+1)%n,k+n+a) for a in range(n)]
mesh('seawall',V,F,[mat('seawall','#77736a',.9)],np.zeros(len(F)),None,gcol)
wm=mat('water','#12303c',.12); wm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.12; nt=wm.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.05; no.inputs['Detail'].default_value=6; tc=nt.nodes.new('ShaderNodeNewGeometry'); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=1.5; nt.links.new(tc.outputs['Position'],no.inputs['Vector']); nt.links.new(no.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],nt.nodes['Principled BSDF'].inputs['Normal'])
mesh('water',[(-200000,0,-200000),(-200000,0,200000),(200000,0,200000),(200000,0,-200000)],[(0,1,2,3)],[wm],[0],None,gcol)
# ---- opposite shores
fc=col('Opposite shores'); V=[];F=[]
for r in D['outer']:
    q=np.array(r,float).reshape(-1,2)[:-1]
    if len(q)<3: continue
    k=len(V); V+=[(x,3.6,z) for x,z in q]; F+=[tuple(k+a for a in t) for t in tessellate_polygon([[(x,z,0) for x,z in q]])]; n=len(q); b=len(V); V+=[(x,-2,z) for x,z in q]; F+=[(k+a,k+(a+1)%n,b+(a+1)%n,b+a) for a in range(n)]
mesh('outer_land',V,F,[mat('outer','#5d6150',1)],np.zeros(len(F)),None,fc)
V=[];F=[]
for x,z,w,d,a,h in D['obox']:
    a/=100; ux=np.array([math.cos(a),math.sin(a)])*w/2; uz=np.array([-math.sin(a),math.cos(a)])*d/2; k=len(V); c=np.array([x,z]); Q=[c-ux-uz,c+ux-uz,c+ux+uz,c-ux+uz]; V+=[(*p[:1],3,p[1]) for p in Q]+[(p[0],3.6+h,p[1]) for p in Q]; F+=[(k+(b+1)%4,k+b,k+4+b,k+4+(b+1)%4) for b in range(4)]+[(k+7,k+6,k+5,k+4)]
mesh('outer_buildings',V,F,[mat('outer_b','#8d8279',.9)],np.zeros(len(F)),None,fc); log('outer')
# ---- buildings
BAY=[2.8,3.2,3.6,3.2,3,3.2,3,3,3,3,2.9,3.2,2,3]; FLR=[3,3.2,3,3.6,4,3.6,4,3.8,4.2,3.6,3.4,2.8,2,3]; A=Image.open('game/assets/fac_c.webp').convert('RGB'); FM=[]
NAMES=['redbrick','buffbrick','whitebrick','limestone','castiron','stone_office','curtain_blue','curtain_dark','curtain_green','concrete_office','brownstone','housing','blank_brick','blank_stone']
for i in range(14): f=f'out/island/f{i}.jpg'; A.crop((0,512*i,512,512*i+512)).save(f,quality=70); FM.append(imgmat('facade_'+NAMES[i],f,.25 if i in(6,7,8) else .8,.3 if i in(6,7,8) else 0,.72,1.7 if i in(6,7,8) else 1.12))
FM.append(mat('roof_tar','#77736c',.95)); FM.append(mat('roof_copper','#6f9a88',.7)); BC=col('Buildings'); acc={}
for key,c in D['chunks'].items():
    ci,cj=map(int,key.split(',')); tk=(ci//2,cj//2); V,F,MI,UV=acc.setdefault(tk,([],[],[],[])); O=np.array([ci*C,cj*C])
    for sty,zb,h0,h1,rs,rh,rd,sd,_,rings,et,tot in c['b']:
        zb/=10;h0/=10;h1/=10;rh/=10;h=h1-h0; R=[dec(r)+O for r in rings]; o0=R[0]; cen=o0.mean(0); mx=np.linalg.norm(o0-cen,axis=1).max()
        if rs and not rh: rh=min(mx if rs==2 else mx*.6,h*.6)
        rh=min(rh,h) if rs else 0; dirv=np.array([math.sin(math.radians(rd)),-math.cos(math.radians(rd))]); q=o0@dirv; a,b=q.min(),q.max(); top=zb+h1-rh
        topat=(lambda p:top+rh*(1-(p@dirv-a)/((b-a) or 1))) if rs==3 else (lambda p:top)
        yb=zb+h0-(1.6 if h0<3 else 0); blank=12 if sty in(0,1,10,11) else 13; tops=[]
        for r,ty in zip(R,et):
            n=len(r); k=len(V); tp=[topat(p) for p in r]; V+=[(p[0],yb,p[1]) for p in r]+[(p[0],t,p[1]) for p,t in zip(r,tp)]; tops.append(range(k+n,k+2*n))
            for i in range(n):
                j=(i+1)%n; L=float(np.hypot(*(r[j]-r[i])))
                if ty[i]=='4' or L<.02: continue
                if ty[i]=='3' or L<1.7: s=blank;u=L/4;w0=(tp[i]-yb)/4;w1=(tp[j]-yb)/4
                else: s=sty;u=max(1,round(L/BAY[sty]))/2;w0=max(1,round((tp[i]-yb)/FLR[sty]))/2;w1=max(1,round((tp[j]-yb)/FLR[sty]))/2
                F.append((k+j,k+i,k+n+i,k+n+j)); MI.append(s); UV+=[(0,0),(u,0),(u,w0),(0,w1)]
        if not rs or rs==3 or len(R)>1:
            if len(R)==1: F.append(tuple(tops[0])[::-1]); MI.append(14); UV+=[(0,0)]*len(R[0])
            else:
                ids=[v for t in tops for v in t]
                for t in tessellate_polygon([[(p[0],p[1],0) for p in r] for r in R]):
                    P3=[V[ids[v]] for v in t]; cr=(P3[1][0]-P3[0][0])*(P3[2][2]-P3[0][2])-(P3[1][2]-P3[0][2])*(P3[2][0]-P3[0][0]); F.append(tuple(ids[v] for v in (t if cr<0 else t[::-1]))); MI.append(14); UV+=[(0,0)]*3
        else:
            prev=list(tops[0]); n=len(prev); steps=4 if rs==2 else 1; mm=15 if tot>1000 else 14
            for s in range(1,steps+1):
                f=s/steps; kk=math.cos(f*math.pi/2) if rs==2 else 1-f; y=top+rh*(math.sin(f*math.pi/2) if rs==2 else f)
                if s==steps: V.append((cen[0],y,cen[1])); e=len(V)-1; F+=[(prev[(i+1)%n],prev[i],e) for i in range(n)]; MI+=[mm]*n; UV+=[(0,0)]*3*n
                else: b0=len(V); V+=[(cen[0]+(p[0]-cen[0])*kk,y,cen[1]+(p[1]-cen[1])*kk) for p in o0]; cur=list(range(b0,b0+n)); F+=[(prev[(i+1)%n],prev[i],cur[i],cur[(i+1)%n]) for i in range(n)]; MI+=[mm]*n; UV+=[(0,0)]*4*n; prev=cur
nf=0
for (i,j),(V,F,MI,UV) in acc.items():
    if F: mesh(f'buildings_{i}_{j}',V,F,FM,MI,UV,BC); nf+=len(F)
log('buildings',len(acc),nf)
# ---- trees: one object with instances on points
TC=col('Trees'); m=M(); m.tube((0,0,0),(0,0,3.4),.22,mat('bark','#4d4238',.95),5,.14,cap=False); lf=mat('leaves','#4a662c',.9)
for c,r in(((0,0,5.6),(2.7,2.6,2.5)),((1.2,.6,7.2),(1.8,1.8,1.7)),((-1.1,-.7,6.9),(1.9,1.8,1.7))): m.ball(c,r,lf,7,5)
tr=m.obj('tree_source',(0,0,-200)); 
for c in list(tr.users_collection): c.objects.unlink(tr)
TC.objects.link(tr); P=np.array([(t[0]/10+int(k.split(',')[0])*C,t[1]/10+int(k.split(',')[1])*C) for k,c in D['chunks'].items() for t in c['t']]); po=mesh('trees',np.stack([P[:,0],gh(P[:,0],P[:,1]),P[:,1]],1),[],[],[],None,TC)
ng=bpy.data.node_groups.new('Scatter trees','GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=ng.nodes; gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput'); ip=N.new('GeometryNodeInstanceOnPoints'); oi=N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=tr; oi.inputs['As Instance'].default_value=True; rs_=N.new('FunctionNodeRandomValue'); rs_.data_type='FLOAT'; fs=[s for s in rs_.inputs if s.enabled and s.type=='VALUE']; fs[0].default_value=.7; fs[1].default_value=1.35
lk=ng.links.new; lk(gi.outputs[0],ip.inputs['Points']); lk(oi.outputs['Geometry'],ip.inputs['Instance']); lk([s for s in rs_.outputs if s.enabled][0],ip.inputs['Scale']); lk(ip.outputs[0],go.inputs[0]); po.modifiers.new('Scatter','NODES').node_group=ng; log('trees',len(P))
# ---- landmarks
LC=col('Landmarks')
for f in ('landmarks','heroes'):
    with bpy.data.libraries.load(os.path.abspath(f'out/{f}.blend')) as (s,t): t.objects=[o for o in s.objects if o.startswith('LM_')]
    for o in t.objects:
        if o: LC.objects.link(o)
for m in bpy.data.materials:
    f=re.match(r'FAC(\d+)',m.name)
    if f:
        i=int(f[1]); p=f'out/island/f{i}.jpg'
        if not os.path.exists(p): A.crop((0,512*i,512,512*i+512)).save(p,quality=88)
        nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(p)); t.image.pack(); TL=[[5.6,6],[6.4,6.4],[7.2,6],[6.4,7.2],[6,8],[6.4,7.2],[6,8],[6,7.6],[6,8.4],[6,7.2],[5.8,6.8],[6.4,5.6],[4,4],[6,6],[7,5],[7,5],[7,5],[7,5],[7,5],[7,5],[6.4,5]][i]
        u=nt.nodes.new('ShaderNodeUVMap'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/TL[0],1/TL[1],1); nt.links.new(u.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); out=t.outputs[0]; q=re.match(r'FAC\d+_(..)(..)(..)',m.name)
        if q: # wall tint, 7f = unchanged
            x=nt.nodes.new('ShaderNodeVectorMath'); x.operation='MULTIPLY'; x.inputs[1].default_value=[int(v,16)/127 for v in q.groups()]; nt.links.new(out,x.inputs[0]); out=x.outputs[0]
        nt.links.new(out,nt.nodes['Principled BSDF'].inputs['Base Color'])
# ---- light, sky, camera
w=bpy.data.worlds.new('sky'); S.world=w; w.use_nodes=True; nt=w.node_tree; sk=nt.nodes.new('ShaderNodeTexSky'); bg=nt.nodes['Background']
sk.sun_elevation=math.radians(33); sk.sun_rotation=math.radians(232); sk.sun_disc=False; bg.inputs[1].default_value=.09; nt.links.new(sk.outputs[0],bg.inputs[0])
su=bpy.data.lights.new('Sun','SUN'); su.energy=3.2; su.angle=.01; su.color=(1,.93,.83); so=bpy.data.objects.new('Sun',su); S.collection.objects.link(so); so.rotation_euler=Vector((-math.sin(math.radians(232)),-math.cos(math.radians(232)),-math.tan(math.radians(33)))).to_track_quat('-Z','Y').to_euler()
def cam(n,p,t,f=35):
    c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=400000; c.clip_start=1; o=bpy.data.objects.new(n,c); S.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
c1=cam('Cam_Downtown',(-3000,-7900,900),(-900,-3200,60)); c2=cam('Cam_CentralPark',(-600,300,620),(1300,3000,0),28); c3=cam('Cam_Midtown',(-1700,-2600,520),(350,-250,120),35); c4=cam('Cam_Island',(-9000,-11500,7800),(1400,900,0),35); S.camera=c1
S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=True; S.render.resolution_x=1280; S.render.resolution_y=720; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [e.identifier for e in S.view_settings.bl_rna.properties['look'].enum_items] else 'None'
for s in [] : pass
S.unit_settings.system='METRIC'; bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/manhattan_island.blend'),compress=True); log('saved',os.path.getsize('out/manhattan_island.blend')/1e6,'MB')
