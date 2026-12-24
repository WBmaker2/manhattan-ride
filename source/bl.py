import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix, noise
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
MATS={}
def mat(name,col=(.5,.5,.5),rough=.6,metal=0,emit=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
    if isinstance(col,str): col=tuple((int(col[i:i+2],16)/255)**2.2 for i in(1,3,5))
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    m.diffuse_color=(*col,1); return m
class M:
    """mesh accumulator: many primitives into one object"""
    def __init__(s): s.bm=bmesh.new(); s.mats=[]; s.uv=s.bm.loops.layers.uv.new('UVMap')
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _add(s,vs,fs,m,smooth=False):
        v=[s.bm.verts.new(p) for p in vs]; i=s.mi(m); o=[]
        for f in fs:
            try: q=s.bm.faces.new([v[k] for k in f]); q.material_index=i; q.smooth=smooth; o.append(q)
            except ValueError: pass
        return v,o
    def box(s,c,d,m,rot=None,bev=0,taper=1):
        x,y,z=[a/2 for a in d]; V=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*taper,-y*taper,z),(x*taper,-y*taper,z),(x*taper,y*taper,z),(-x*taper,y*taper,z)]
        R=rot or Matrix.Identity(3); V=[R@Vector(p)+Vector(c) for p in V]
        v,f=s._add(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
        if bev:
            es=list({e for q in f for e in q.edges}); r=bmesh.ops.bevel(s.bm,geom=es,offset=bev,segments=2,affect='EDGES',profile=.5,clamp_overlap=True)
            for q in r['faces']: q.smooth=True; q.material_index=s.mi(m)
    def tube(s,p,q,r,m,n=10,r2=None,cap=True):
        p,q=Vector(p),Vector(q); d=q-p
        if d.length<1e-6: return
        R=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2; V=[]
        for c,rr in((p,r),(q,r2)): V+=[c+R@Vector((math.cos(a*2*math.pi/n)*rr,math.sin(a*2*math.pi/n)*rr,0)) for a in range(n)]
        F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; s._add(V,F,m,True)
        if cap: s._add(V[:n],[tuple(range(n))[::-1]],m); s._add(V[n:],[tuple(range(n))],m)
    def path(s,P,r,m,n=8):
        for i,(a,b) in enumerate(zip(P,P[1:])): s.tube(a,b,r,m,n)
        for a in P[1:-1]: s.ball(a,(r,)*3,m,n,max(4,n//2))
    def ball(s,c,r,m,u=16,v=10,rot=None):
        V=[];R=rot or Matrix.Identity(3)
        for j in range(v+1):
            t=math.pi*j/v
            for i in range(u): a=2*math.pi*i/u; V.append(R@Vector((r[0]*math.sin(t)*math.cos(a),r[1]*math.sin(t)*math.sin(a),r[2]*math.cos(t)))+Vector(c))
        F=[(j*u+i,(j+1)*u+i,(j+1)*u+(i+1)%u,j*u+(i+1)%u) for j in range(v) for i in range(u)]
        vs,_=s._add(V,F,m,True); bmesh.ops.remove_doubles(s.bm,verts=vs,dist=1e-5)
    def lathe(s,prof,c,m,n=16,axis='Z',smooth=True):
        if m.name[:3]=='FAC' and axis=='Z':
            for (r,z),(q,y) in zip(prof,prof[1:]):
                for i in range(n):
                    a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; w=2*math.pi*max(r,q)/n; s.quad([(c[0]+R_*math.cos(t),c[1]+R_*math.sin(t),c[2]+h) for R_,t,h in((r,a,z),(r,b,z),(q,b,y),(q,a,y))],m,[(i*w,z),(i*w+w,z),(i*w+w,y),(i*w,y)])
            return
        V=[];R={'Z':Matrix.Identity(3),'X':Matrix.Rotation(math.pi/2,3,'Y'),'Y':Matrix.Rotation(-math.pi/2,3,'X')}[axis]
        for r,z in prof: V+=[R@Vector((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z))+Vector(c) for i in range(n)]
        F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
        vs,_=s._add(V,F,m,smooth); bmesh.ops.remove_doubles(s.bm,verts=vs,dist=1e-5)
    def torus(s,c,R,r,m,n=36,k=10,axis='X',arc=2*math.pi,start=0,sx=1):
        V=[];full=abs(arc-2*math.pi)<1e-6; N=n if full else n+1
        for i in range(N):
            a=start+arc*i/n
            for j in range(k):
                b=2*math.pi*j/k; rr=R+r*math.cos(b); h=r*math.sin(b)*sx; p=(h,rr*math.cos(a),rr*math.sin(a)) if axis=='X' else ((rr*math.cos(a),h,rr*math.sin(a)) if axis=='Y' else (rr*math.cos(a),rr*math.sin(a),h)); V.append(Vector(p)+Vector(c))
        F=[(i*k+j,((i+1)%N)*k+j,((i+1)%N)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]; s._add(V,F,m,True)
    def loft(s,secs,m,n=14,cap=True,smooth=True,sq=1):
        """secs: (center, rx, ry[, tiltdeg]) ellipses stacked along their order, in XY planes"""
        V=[]
        for c,rx,ry in secs:
            for i in range(n):
                a=2*math.pi*i/n; ca,sa=math.cos(a),math.sin(a); V.append(Vector((c[0]+rx*math.copysign(abs(ca)**sq,ca),c[1]+ry*math.copysign(abs(sa)**sq,sa),c[2])))
        up=secs[-1][0][2]>secs[0][0][2]
        F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(secs)-1) for i in range(n)]
        if not up: F=[f[::-1] for f in F]
        s._add(V,F,m,smooth)
        if cap:
            a=tuple(range(n)); s._add(V[:n],[a[::-1] if up else a],m,smooth); s._add(V[-n:],[a if up else a[::-1]],m,smooth)
    def quad(s,P,m,uv=None):
        if uv is None and m.name[:3]=='FAC' and len(P)>2:
            a=Vector(P[0]); n=(Vector(P[1])-a).cross(Vector(P[2])-a); t=Vector((-n.y,n.x)) if n.x*n.x+n.y*n.y>1e-9 else Vector((1,0)); t.normalize(); flat=n.x*n.x+n.y*n.y<1e-6*n.length_squared; uv=[(p[0]*t.x+p[1]*t.y,p[1] if flat else p[2]) for p in P]
        _,f=s._add(P,[tuple(range(len(P)))],m)
        if uv and f:
            for l,u in zip(f[0].loops,uv): l[s.uv].uv=u
    def poly(s,P,z0,z1,m,top=None,uvscale=True):
        """prism with walls UV-mapped in metres; P counter-clockwise"""
        n=len(P);u=0
        for i in range(n):
            a,b=P[i],P[(i+1)%n]; L=math.dist(a,b); s.quad([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],m,[(u,z0),(u+L,z0),(u+L,z1),(u,z1)]); u+=L
        s.quad([(*p,z1) for p in P],top or m)
    def rect(s,cx,cy,w,d,z0,z1,m,top=None): s.poly([(cx-w/2,cy-d/2),(cx+w/2,cy-d/2),(cx+w/2,cy+d/2),(cx-w/2,cy+d/2)],z0,z1,m,top)
    def obj(s,name,loc=(0,0,0),rotz=0,parent=None,edge=None):
        me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=[f for f in s.bm.faces if False]) if False else None
        s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler[2]=rotz
        if parent: o.parent=parent
        return o
def export(path,objs=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs or bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_cameras=False,export_lights=False)
