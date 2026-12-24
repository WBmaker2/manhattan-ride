"""Kit for the hero landmarks: real footprints in each building's own axes, plus classical, gothic and modern facade pieces."""
import sys,json; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
import shapely
from PIL import Image
city=json.load(open('game/data/city.json')); g=city['grid']; hs=city['h']; SITE=json.load(open('raw/heroes.json')); V=Vector
def gz(x,y): i=int(round((x-g[0])/g[4]));j=int(round((-y-g[1])/g[4])); return hs[min(max(j,0),g[3]-1)*g[2]+min(max(i,0),g[2]-1)]/20
def ll(la,lo): return ((lo+73.9855)*84420,(la-40.7580)*111052)
def lin(h): return np.array([(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)])
_a=np.asarray(Image.open('game/assets/fac_c.webp').convert('RGB')); _n=_a.shape[0]//21; WALL=[np.percentile(((_a[i*_n:(i+1)*_n]/255.)**2.2).reshape(-1,3),72,axis=0) for i in range(21)]
def fac(l,hexc):
    """facade texture l, tinted so that its wall comes out as hexc"""
    t=np.clip(lin(hexc)/(WALL[l]*(.86 if l==13 else 1.05))/2*255,8,255).astype(int); return mat('FAC%d_%02x%02x%02x'%(l,*t),hexc,.8)
C=dict(lime='#cfc3a8',marble='#e6dcc6',granite='#a89f92',pink='#b5907a',brown='#74503d',slate='#4b535c',copper='#6fa38e',steel='#c3c9cc',dark='#1b1f23',glass='#26333d',bronze='#5a4630',white='#efece4',brick='#8d4f3a',tan='#c2a67c',terra='#d3c6ab',grey='#8f9294')
def st(n,rough=.82,metal=0): return mat('h_'+n,C[n],rough,metal)
GLASS=lambda: mat('h_glass',C['glass'],.12,.2); GOLD=lambda: mat('h_gold','#d8a636',.3,.9); LIT=lambda: mat('WINLIT','#ffe2ac',.4,0,1.2)
class Face:
    """a wall: origin (x,y) at its middle, outward normal n; u runs to the right as seen from outside"""
    def __init__(s,x,y,nx,ny): l=math.hypot(nx,ny); s.o=V((x,y)); s.n=V((nx/l,ny/l)); s.t=V((-ny/l,nx/l))
    def P(s,u,o,z): p=s.o+s.t*u+s.n*o; return (p.x,p.y,z)
    def shift(s,u=0,o=0): p=s.o+s.t*u+s.n*o; return Face(p.x,p.y,s.n.x,s.n.y)
class H:
    def __init__(s,k,o=None,a=None,z=None):
        s.k=k; S=SITE.get(k); s.b=M(); s.d=M(); s.S=S; s.o=o or S['o']; s.a=math.radians(S['a'] if a is None else a); s.ring=S and [tuple(p) for p in S['ring']]
        s.z=z if z is not None else (np.mean([gz(*s.w(*p)) for p in s.ring]) if s.ring else gz(*s.o)); s.bb=S and S['b']
    def w(s,x,y): c,q=math.cos(s.a),math.sin(s.a); return (s.o[0]+x*c-y*q,s.o[1]+x*q+y*c)
    def done(s):
        t=0
        for m,n in((s.b,'LM_'+s.k),(s.d,'LM_'+s.k+'_d')):
            if m.bm.faces: t+=sum(len(f.verts)-2 for f in m.bm.faces); m.obj(n,(*s.o,s.z),s.a)
        print(s.k,t,flush=True)
    def faces(s,x0,y0,x1,y1): return dict(S=Face((x0+x1)/2,y0,0,-1),N=Face((x0+x1)/2,y1,0,1),E=Face(x1,(y0+y1)/2,1,0),W=Face(x0,(y0+y1)/2,-1,0))
    # ---- masses
    def ext(s,r,z0,z1,m,top=None,b=None): (b or s.b).poly(ccw(r),z0-(4 if z0==0 else 0),z1,m,top or mat('roof','#6d6962',.9))
    def rect(s,x0,y0,x1,y1,z0,z1,m,top=None): s.ext([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,m,top)
    def cor(s,r,z,h,out,m,b=None): (b or s.b).poly(grow(r,out),z,z+h,m,m)
    def corr(s,x0,y0,x1,y1,z,h,out,m): s.cor([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,h,out,m)
    def pyr(s,r,z0,z1,m,f=0,c=None):
        """hipped or pyramid roof over ring r; f = size of the flat top"""
        r=ccw(r); c=np.mean(r,0) if c is None else c; t=[(c[0]+(x-c[0])*f,c[1]+(y-c[1])*f) for x,y in r]; n=len(r); u=0
        for i in range(n):
            j=(i+1)%n; L=math.dist(r[i],r[j]); q=[(*r[i],z0),(*r[j],z0)]+([(*t[j],z1),(*t[i],z1)] if f else [(*c,z1)]); s.b.quad(q,m,[(u,z0),(u+L,z0),(u+L/2*(1+f),z1),(u+L/2*(1-f),z1)][:len(q)]); u+=L
        if f: s.b.quad([(*p,z1) for p in t],m)
    def gable(s,x0,y0,x1,y1,z0,z1,m,wall,axis='x',over=.4):
        """pitched roof with the ridge along axis"""
        if axis=='x': A=[(x0-over,y0-over,z0),(x1+over,y0-over,z0),(x1+over,(y0+y1)/2,z1),(x0-over,(y0+y1)/2,z1)]; B=[(x1+over,y1+over,z0),(x0-over,y1+over,z0),(x0-over,(y0+y1)/2,z1),(x1+over,(y0+y1)/2,z1)]; G=[[(x0,y1,z0),(x0,y0,z0),(x0,(y0+y1)/2,z1)],[(x1,y0,z0),(x1,y1,z0),(x1,(y0+y1)/2,z1)]]
        else: A=[(x1+over,y0-over,z0),(x1+over,y1+over,z0),((x0+x1)/2,y1+over,z1),((x0+x1)/2,y0-over,z1)]; B=[(x0-over,y1+over,z0),(x0-over,y0-over,z0),((x0+x1)/2,y0-over,z1),((x0+x1)/2,y1+over,z1)]; G=[[(x0,y0,z0),(x1,y0,z0),((x0+x1)/2,y0,z1)],[(x1,y1,z0),(x0,y1,z0),((x0+x1)/2,y1,z1)]]
        for q in(A,B): s.b.quad(q,m)
        for q in G: s.b.quad(q,wall)
    def parts(s,fn,skip=lambda p:False,roof=None):
        """the mapped massing; fn(part) gives the wall material"""
        for p in s.S['parts']:
            if not p['z1'] or skip(p): continue
            r=[tuple(q) for q in p['r']]; z0,z1,rh=p['z0'],p['z1'],p['rh'] or 0; m=fn(p); rs=p['rs']
            if rs=='pyramidal' and rh: s.ext(r,z0,z1-rh,m); s.pyr(r,z1-rh,z1,roof or m)
            elif rs=='dome' and rh: s.ext(r,z0,z1-rh,m); c=np.mean(r,0); R=max(math.dist(c,q) for q in r); s.b.lathe([(R*math.cos(t),z1-rh+rh*math.sin(t)) for t in np.linspace(0,math.pi/2,8)],(*c,0),roof or m,24)
            elif rs=='skillion' and rh:
                rr=ccw(r); D=[math.hypot(*q) for q in rr]; lo,hi=min(D),max(D); Z=[z1-rh*(d-lo)/(hi-lo+1e-6) for d in D]; n=len(rr); u=0
                for i in range(n): j=(i+1)%n; L=math.dist(rr[i],rr[j]); s.b.quad([(*rr[i],z0),(*rr[j],z0),(*rr[j],Z[j]),(*rr[i],Z[i])],m,[(u,z0),(u+L,z0),(u+L,Z[j]),(u,Z[i])]); u+=L
                s.b.quad([(*q,z) for q,z in zip(rr,Z)],roof or m)
            else: s.ext(r,z0,z1,m,roof)
    # ---- pieces on a face
    def fb(s,F,u0,u1,o0,o1,z0,z1,m,b=None):
        b=b or s.d; P=F.P
        if m.name[:3]=='FAC':
            for a,oa,c,oc in((u0,o1,u1,o1),(u1,o1,u1,o0),(u0,o0,u0,o1)): w=abs(c-a)+abs(oc-oa); b.quad([P(a,oa,z0),P(c,oc,z0),P(c,oc,z1),P(a,oa,z1)],m,[(a,z0),(a+w,z0),(a+w,z1),(a,z1)])
            b.quad([P(u0,o1,z1),P(u1,o1,z1),P(u1,o0,z1),P(u0,o0,z1)],m); return
        b._add([P(u,o,z) for z in(z0,z1) for u,o in((u0,o1),(u1,o1),(u1,o0),(u0,o0))],[(0,1,5,4),(1,2,6,5),(3,0,4,7),(4,5,6,7),(3,2,1,0)],m)
    def shape(s,w,z0,z1,kind='rect'):
        h=w/2; P=[(-h,z0),(h,z0)]
        if kind=='rect': return P+[(h,z1),(-h,z1)]
        if kind=='arch': zs=z1-h; return P+[(h*math.cos(t),zs+h*math.sin(t)) for t in np.linspace(0,math.pi,11)]
        zs=z1-w*.9; q=[(h-w+w*math.cos(t),zs+w*.9/.866*math.sin(t)) for t in np.linspace(0,math.pi/3,6)]; return P+q+[(-x,z) for x,z in q[::-1][1:]]
    def win(s,F,u,z0,z1,w,m=None,kind='rect',fr=None,fw=.35,fo=.3,mul=0,o=.07,b=None,trans=0):
        """window or door; fr = surround material, mul = number of upright bars, trans = cross bars"""
        b=b or s.d; Q=s.shape(w,z0,z1,kind)
        if m is not False: b.quad([F.P(u+x,o,z) for x,z in Q],m or GLASS())
        if fr:
            R=s.shape(w+2*fw,z0-(fw if kind=='rect' else 0),z1+fw*(1 if kind!='point' else 1.2),kind); n=len(Q)
            for i in range(1 if kind!='rect' else 0,n):
                j=(i+1)%n; a,c,d,e=Q[i],Q[j],R[j],R[i]; b.quad([F.P(u+a[0],o+fo,a[1]),F.P(u+c[0],o+fo,c[1]),F.P(u+d[0],o+fo,d[1]),F.P(u+e[0],o+fo,e[1])],fr); b.quad([F.P(u+a[0],0,a[1]),F.P(u+c[0],0,c[1]),F.P(u+c[0],o+fo,c[1]),F.P(u+a[0],o+fo,a[1])],fr); b.quad([F.P(u+e[0],0,e[1]),F.P(u+d[0],0,d[1]),F.P(u+d[0],o+fo,d[1]),F.P(u+e[0],o+fo,e[1])],fr)
        for i in range(mul): x=-w/2+w*(i+1)/(mul+1); top=z1 if kind=='rect' else z1-w/2+math.sqrt(max(0,w*w/4-x*x)) if kind=='arch' else z1-w*.9*abs(x)/(w/2); s.fb(F,u+x-.07,u+x+.07,0,o+.1,z0,top,fr or st('dark'),b)
        for i in range(trans): z=z0+(z1-z0-(w/2 if kind!='rect' else 0))*(i+1)/(trans+(kind=='rect')); s.fb(F,u-w/2,u+w/2,0,o+.12,z-.08,z+.08,fr or st('dark'),b)
    def col(s,F,u,o,z0,z1,r,m,order='cor',n=12,b=None):
        b=b or s.d; x,y,_=F.P(u,o,0); h=z1-z0; cap=dict(cor=2.3,ion=1.1,dor=.9)[order]*r
        pr=[(r*1.35,z0),(r*1.35,z0+r*.35),(r*1.1,z0+r*.7),(r,z0+r*.9),(r*.98,z0+h*.35),(r*.86,z1-cap)]+([(r*.95,z1-cap*.95),(r*1.05,z1-cap*.5),(r*1.4,z1-cap*.12)] if order=='cor' else [(r*1.25,z1-cap*.4)]); b.lathe(pr,(x,y,0),m,n); q=r*1.5; b.box((x,y,z1-r*.12),(2*q,2*q,r*.3),m)
        if order=='ion':
            for sx in(-1,1): p=F.P(u+sx*r*1.15,o+.0,z1-cap*.45); e=F.n*r*1.2; b.tube((p[0]-e.x,p[1]-e.y,p[2]),(p[0]+e.x,p[1]+e.y,p[2]),r*.42,m,8)
    def cols(s,F,U,o,z0,z1,r,m,order='cor',n=12):
        for u in U: s.col(F,u,o,z0,z1,r,m,order,n)
    def ent(s,F,u0,u1,o0,o1,z,h,m,dent=True,b=None):
        """entablature: architrave, frieze, cornice, dentils"""
        s.fb(F,u0,u1,o0,o1,z,z+h*.62,m,b); s.fb(F,u0-.5,u1+.5,o0,o1+h*.28,z+h*.72,z+h,m,b); s.fb(F,u0-.2,u1+.2,o0,o1+h*.1,z+h*.62,z+h*.72,m,b)
        if dent:
            n=int((u1-u0)/(h*.34)); 
            for i in range(n): u=u0+(u1-u0)*(i+.5)/n; s.fb(F,u-h*.08,u+h*.08,o1,o1+h*.17,z+h*.6,z+h*.72,m,b)
    def ped(s,F,u0,u1,o0,o1,z,h,m,b=None):
        b=b or s.d; c=(u0+u1)/2
        for a in((u0,z),(u1,z)): pass
        e=.55; b.quad([F.P(u0,o1-e,z),F.P(u1,o1-e,z),F.P(c,o1-e,z+h)],m); b.quad([F.P(u1,o0,z),F.P(u0,o0,z),F.P(c,o0,z+h)],m)
        for a,q in((u0,c),(c,u1)):
            za,zq=(z,z+h) if a==u0 else(z+h,z); t=.7; A=[F.P(a,o,zz) for o in(o0,o1+.3) for zz in(za,za+t)]; B=[F.P(q,o,zz) for o in(o0,o1+.3) for zz in(zq,zq+t)]; b._add(A+B,[(1,3,7,5),(2,3,7,6),(0,2,6,4)],m)
    def steps(s,F,u0,u1,o0,n,rise,run,z,m,wrap=0):
        for i in range(n): s.fb(F,u0-wrap*run*i,u1+wrap*run*i,o0,o0+run*(i+1),z-rise*(i+1)-(4 if i==n-1 else 0),z-rise*i,m)
    def bal(s,F,u0,u1,o,z,m,h=1.1,step=2.4,b=None):
        s.fb(F,u0,u1,o-.3,o,z+h-.22,z+h,m,b); n=max(2,int((u1-u0)/step))
        for i in range(n+1): u=u0+(u1-u0)*i/n; s.fb(F,u-.22,u+.22,o-.28,o-.02,z,z+h-.2,m,b)
    def fig(s,x,y,z,h,m,arm=None,b=None):
        """standing figure"""
        b=b or s.d; k=h/1.75; b.loft([((x,y,z),.24*k,.22*k),((x,y,z+.7*k),.2*k,.17*k),((x,y,z+1.0*k),.17*k,.13*k),((x,y,z+1.35*k),.23*k,.14*k),((x,y,z+1.47*k),.09*k,.08*k)],m,10); b.ball((x,y,z+1.6*k),(.1*k,.11*k,.13*k),m,8,6)
        for q in(-1,1): e=(x+q*.33*k,y,z+(1.0 if arm!=q else 1.75)*k); b.tube((x+q*.2*k,y,z+1.38*k),e,.06*k,m,6)
    def text(s,F,u,o,z,t,h,m,dep=.15,b=None):
        c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=h/.7; c.extrude=dep/2; c.align_x='CENTER'; c.resolution_u=2; ob=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(ob); me=ob.to_mesh(depsgraph=bpy.context.evaluated_depsgraph_get()) if False else bpy.data.meshes.new_from_object(ob)
        (b or s.d)._add([F.P(u+v.co.x,o+dep/2+v.co.z,z+v.co.y) for v in me.vertices],[tuple(p.vertices) for p in me.polygons],m); bpy.data.objects.remove(ob)
    def pin(s,x,y,z,w,h,m,b=None):
        """gothic pinnacle"""
        b=b or s.d; b.box((x,y,z+h*.2),(w,w,h*.4),m); b.box((x,y,z+h*.42),(w*1.3,w*1.3,h*.05),m); b.tube((x,y,z+h*.44),(x,y,z+h),w*.62,m,4,r2=.03,cap=False)
    def piers(s,r,z0,z1,step,w,dep,m,minl=6,b=None,inset=0):
        """upright ribs along every long wall of ring r"""
        r=ccw(r)
        for a,c in zip(r,r[1:]+r[:1]):
            L=math.dist(a,c)
            if L<minl: continue
            t=((c[0]-a[0])/L,(c[1]-a[1])/L); F=Face((a[0]+c[0])/2,(a[1]+c[1])/2,t[1],-t[0]); n=max(1,round(L/step))
            for i in range(n+1): u=-L/2+L*i/n; s.fb(F,u-w/2,u+w/2,0,dep,z0,z1,m,b or s.b)
    def bands(s,r,Z,h,out,m,b=None):
        for z in Z: s.cor(r,z,h,out,m,b)
    def dome(s,x,y,z,r,h,m,n=32,ribs=0,rm=None,b=None):
        b=b or s.b; b.lathe([(r*math.cos(t),z+h*math.sin(t)) for t in np.linspace(0,math.pi/2,10)],(x,y,0),m,n)
        for i in range(ribs): q=2*math.pi*i/ribs; b.path([V((x+(r+.1)*math.cos(t)*math.cos(q),y+(r+.1)*math.cos(t)*math.sin(q),z+(h+.1)*math.sin(t))) for t in np.linspace(0,math.pi/2*.97,7)],.16,rm or m,4)
    def ringcols(s,x,y,R,n,z0,z1,r,m,order='cor'):
        for i in range(n): q=2*math.pi*(i+.5)/n; s.col(Face(x+R*math.cos(q),y+R*math.sin(q),math.cos(q),math.sin(q)),0,0,z0,z1,r,m,order,8)
    def clock(s,F,u,z,r,m=None,o=.15,b=None):
        b=b or s.d; f=mat('CLOCKLIT','#f6efd8',.5,0,.7); k=mat('h_dark',C['dark'],.5); N=28; b.quad([F.P(u+r*math.cos(2*math.pi*i/N),o,z+r*math.sin(2*math.pi*i/N)) for i in range(N)],f)
        for i in range(N): a,c=2*math.pi*i/N,2*math.pi*(i+1)/N; b.quad([F.P(u+q*math.cos(t),o+.1,z+q*math.sin(t)) for q,t in((r,a),(r*1.12,a),(r*1.12,c),(r,c))],m or k)
        for i in range(12): t=math.pi*i/6; b.quad([F.P(u+q*math.cos(t+e),o+.05,z+q*math.sin(t+e)) for q,e in((r*.8,-.05),(r*.94,-.05),(r*.94,.05),(r*.8,.05))],k)
        for t,l in((1.15,.75),(2.6,.52)): b.quad([F.P(u+x*math.cos(t)-y*math.sin(t),o+.08,z+x*math.sin(t)+y*math.cos(t)) for x,y in((-.1*r,-.035*r),(l*r,-.02*r),(l*r,.02*r),(-.1*r,.035*r))],k)
    def screen(s,F,u0,u1,o,z0,z1,k):
        s.b.quad([F.P(u0,o,z0),F.P(u1,o,z0),F.P(u1,o,z1),F.P(u0,o,z1)],mat('SCREEN%d'%k,'#4060ff',.4,0,1),[(0,.2499),(.2499,.2499),(.2499,0),(0,0)])
    def pole(s,x,y,z,h,col='#b3202a',L=2.4):
        s.d.tube((x,y,z),(x,y,z+h),.07,st('steel',.4,.8),5,cap=False); s.d.quad([(x,y,z+h),(x+L,y+.2,z+h-.1),(x+L,y+.2,z+h-1.5),(x,y,z+h-1.5)],mat('flag_'+col[1:],col,.9))
def ccw(r):
    r=[tuple(p) for p in r]; a=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(r,r[1:]+r[:1])); return r if a>0 else r[::-1]
def grow(r,d): q=shapely.Polygon(r).buffer(d,join_style=2); q=shapely.Polygon(r) if q.is_empty else max(shapely.get_parts(q),key=lambda a:a.area); return ccw(list(shapely.simplify(q,.05).exterior.coords)[:-1])
def rng(a,b,n): return [a+(b-a)*(i+.5)/n for i in range(n)]
def cur(l,t='7f7f7f'): return mat('FAC%d_%s'%(l,t),'#33414d',.3)
def blank(h): return fac(13,h)
def bays(h,F,U,rows,w,m=None,kind='rect',fr=None,fw=.35,fo=.3,**k):
    """grid of windows: rows = [(z0,z1)]"""
    for z0,z1 in rows:
        for u in U: h.win(F,u,z0,z1,w,m,kind,fr,fw,fo,**k)
def pil(h,F,U,z0,z1,w,d,m,cap=True):
    for u in U:
        h.fb(F,u-w/2,u+w/2,0,d,z0,z1,m)
        if cap: h.fb(F,u-w*.68,u+w*.68,0,d+.25,z1-w*.6,z1,m); h.fb(F,u-w*.62,u+w*.62,0,d+.2,z0,z0+w*.5,m)
def twin(U,g): return [u+s*g/2 for u in U for s in(-1,1)]
def miter(r,d):
    """every corner of ccw ring r moved inwards by d; keeps the number of corners"""
    r=ccw(r); n=len(r); o=[]
    for i in range(n):
        a,b,c=V(r[i-1]),V(r[i]),V(r[(i+1)%n]); u=(b-a).normalized(); v=(c-b).normalized(); n1=V((-u.y,u.x)); n2=V((-v.y,v.x)); m=(n1+n2); m=m/max(.35,m.dot(n1)) if m.length>1e-6 else n1; p=b+m*d; o.append((p.x,p.y))
    return o
def loft2(h,r0,r1,z0,z1,m,cap=None,b=None):
    """walls between two rings with the same corners; z1 may be one height per corner"""
    n=len(r0); b=b or h.b; Z=z1 if isinstance(z1,(list,tuple)) else [z1]*n; u=0; Y=z0 if isinstance(z0,(list,tuple)) else [z0]*n
    for i in range(n): j=(i+1)%n; L=math.dist(r0[i],r0[j]); K=math.dist(r1[i],r1[j]); b.quad([(*r0[i],Y[i]),(*r0[j],Y[j]),(*r1[j],Z[j]),(*r1[i],Z[i])],m,[(u,Y[i]),(u+L,Y[j]),(u+(L+K)/2,Z[j]),(u+(L-K)/2,Z[i])]); u+=L
    if cap: b.quad([(*p,z) for p,z in zip(r1,Z)],cap)
def edges(r,minl=5):
    """a face for every long side of ring r, with its half length"""
    r=ccw(r); o=[]
    for a,c in zip(r,r[1:]+r[:1]):
        L=math.dist(a,c)
        if L>=minl: o.append((Face((a[0]+c[0])/2,(a[1]+c[1])/2,(c[1]-a[1])/L,-(c[0]-a[0])/L),L/2))
    return o
def sq(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def cham(x0,y0,x1,y1,c): return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]

def blob(h,E,m,res=.16,b=None,z=(0,0,0),rot=0,k=1):
    """smooth sculpture out of metaballs: E = (x,y,z, rx,ry,rz) ellipsoids or (x0,y0,z0,x1,y1,z1,r0,r1) limbs"""
    mb=bpy.data.metaballs.new('mb'); mb.resolution=res; mb.threshold=.1; o=bpy.data.objects.new('mb',mb); bpy.context.scene.collection.objects.link(o)
    def el(p,r): e=mb.elements.new(); e.type='ELLIPSOID'; e.co=p; e.radius=1; e.size_x,e.size_y,e.size_z=[max(.02,v*1.25) for v in r]; e.stiffness=4
    for q in E:
        if len(q)==6: el(q[:3],q[3:])
        else:
            a,c=V(q[:3]),V(q[3:6]); n=max(2,int((c-a).length/(.6*min(q[6:]))))
            for i in range(n+1): r=q[6]+(q[7]-q[6])*i/n; el(a.lerp(c,i/n),(r,)*3)
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); R=Matrix.Rotation(rot,3,'Z'); (b or h.d)._add([R@(v.co*k)+V(z) for v in me.vertices],[tuple(p.vertices) for p in me.polygons],m,True); bpy.data.objects.remove(o)
HORSE=[(-.95,0,1.55,.55,.42,.5),(-.2,0,1.5,.8,.42,.46),(.6,0,1.6,.5,.42,.52),(.85,0,1.85,1.45,0,2.75,.34,.19),(1.5,0,2.75,2.05,0,2.35,.2,.13),(-1.1,.26,1.4,-1.25,.28,.75,.24,.13),(-1.25,.28,.75,-1.05,.28,0,.1,.09),(-1.0,-.26,1.4,-1.0,-.28,.75,.24,.13),(-1.0,-.28,.75,-.7,-.28,0,.1,.09),(.75,.26,1.4,.8,.26,.7,.2,.12),(.8,.26,.7,.75,.26,0,.1,.09),(.75,-.26,1.4,1.25,-.26,1.25,.2,.12),(1.25,-.26,1.25,1.2,-.26,.65,.1,.08),(-1.4,0,1.75,-1.7,0,1.5,.12,.12),(-1.7,0,1.5,-1.75,0,.8,.13,.05)]
RIDER=[(0,0,2.2,.26,.3,.3),(0,0,2.65,.24,.32,.36),(0,0,3.28,.15,.14,.19),(.05,.3,2.1,.45,.48,1.75,.17,.13),(.45,.48,1.75,.3,.5,1.0,.12,.09),(.05,-.3,2.1,.45,-.48,1.75,.17,.13),(.45,-.48,1.75,.3,-.5,1.0,.12,.09),(0,.32,2.85,.55,.2,2.45,.1,.07),(0,-.32,2.85,.3,-.45,2.4,.1,.07)]
BULL=[(-1.0,0,1.35,.85,.55,.62),(-.1,0,1.4,.85,.58,.66),(.7,0,1.55,.8,.62,.78),(.6,0,2.0,.6,.36,.42),(1.4,.15,1.35,.5,.36,.42),(1.85,.28,1.02,.36,.27,.3),(2.15,.36,.8,.22,.2,.18),(1.55,.42,1.5,1.75,.85,1.62,.09,.08),(1.75,.85,1.62,2.1,.88,1.95,.08,.03),(1.5,-.1,1.55,1.75,-.45,1.75,.09,.08),(1.75,-.45,1.75,2.15,-.42,2.05,.08,.03),(-1.4,.32,1.1,-1.75,.36,.6,.28,.15),(-1.75,.36,.6,-1.6,.36,0,.12,.11),(-1.3,-.32,1.1,-1.35,-.36,.55,.28,.15),(-1.35,-.36,.55,-1.15,-.36,0,.12,.11),(.8,.4,1.2,.95,.45,.6,.24,.14),(.95,.45,.6,.85,.45,0,.12,.11),(.75,-.4,1.2,1.35,-.45,.7,.24,.14),(1.35,-.45,.7,1.45,-.45,0,.12,.11),(-1.75,0,1.75,-2.1,.1,2.2,.08,.06),(-2.1,.1,2.2,-1.9,.35,2.6,.06,.05),(-1.9,.35,2.6,-1.5,.4,2.5,.06,.1)]
LION=[(-1.5,0,.75,.75,.62,.7),(-.5,0,.7,.95,.58,.62),(.6,0,.95,.72,.62,.85),(1.0,0,1.75,.62,.62,.75),(1.5,0,1.95,.42,.36,.42),(1.85,0,1.8,.26,.24,.22),(.8,.42,.3,2.2,.42,.22,.24,.2),(.8,-.42,.3,2.2,-.42,.22,.24,.2),(-1.6,.6,.35,-.5,.72,.2,.3,.2),(-1.6,-.6,.35,-.5,-.72,.2,.3,.2),(1.15,.38,2.4,.14,.1,.16),(1.15,-.38,2.4,.14,.1,.16),(-2.1,.2,.3,-1.2,.95,.15,.1,.1)]
