"""Motorcycle, open roadster and helicopter the player can ride. Blender +Y is forward, origin on the ground between the wheels."""
import sys; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
reset(); V=Vector
black=mat('rubber','#141414',.85); steel=mat('steel','#c4c8cb',.28,1); dark=mat('darkmetal','#22252a',.45,.6); chrome=mat('chrome','#dfe3e6',.12,1); paint=mat('PAINT','#c43a22',.22,.25)
lampw=mat('HEADLIGHT','#fff4dc',.2,0,1.5); lampr=mat('TAILLIGHT','#c01410',.3,0,1.2); scr=mat('SCREEN','#0f2f3f',.2,0,.6); plate=mat('plate','#e8c84e',.5); seat=mat('SEAT','#1d1c1e',.7); hide=mat('LEATHER','#a8713f',.6); wind=mat('WIND','#9fb8c0',.05); alu=mat('engine','#8b9094',.4,.85)

def along(o,secs,m,n=20,sq=1,cap=True):
    """Loft along Y. secs: (y, zcentre, halfwidth, halfheight[, x])"""
    vs=[]
    for s in secs:
        y,z,rx,rz=s[:4]; x=s[4] if len(s)>4 else 0
        for i in range(n):
            a=2*math.pi*i/n; c,q=math.cos(a),math.sin(a); vs.append(V((x+rx*math.copysign(abs(c)**sq,c),y,z+rz*math.copysign(abs(q)**sq,q))))
    k=len(secs); fw=secs[-1][0]>secs[0][0]; F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k-1) for i in range(n)]
    if not fw: F=[f[::-1] for f in F]
    if cap: a=tuple(range(n)); F+=[a if fw else a[::-1],tuple((k-1)*n+i for i in (a[::-1] if fw else a))]
    o._add(vs,F,m,True)

# ================= motorcycle
FA=V((0,.72,.31)); RA=V((0,-.70,.31)); HT=V((0,.46,.86))
b=M(); t=b.tube
along(b,[(.40,.87,.05,.04),(.37,.875,.11,.08),(.28,.885,.155,.11),(.14,.88,.165,.115),(0,.855,.14,.095),(-.1,.83,.10,.06),(-.15,.82,.07,.035)],paint,24,.9)
b.lathe([(.034,0),(.034,.012),(.02,.016),(0,.016)],(0,.2,.992),chrome,18)
along(b,[(-.06,.80,.07,.03),(-.16,.79,.125,.045),(-.32,.79,.15,.05),(-.44,.80,.145,.055),(-.50,.835,.125,.05),(-.66,.865,.11,.042),(-.76,.875,.06,.025)],seat,22,.85)
along(b,[(-.12,.71,.10,.05),(-.4,.73,.11,.05),(-.62,.79,.10,.05),(-.80,.845,.08,.04),(-.90,.87,.045,.025)],paint,20,.8)
b.box((0,-.90,.855),(.10,.03,.045),lampr,bev=.01); b.box((0,-.93,.66),(.19,.012,.11),plate,rot=Matrix.Rotation(-.35,3,'X'),bev=.003); t((0,-.80,.82),(0,-.92,.72),.014,dark)
for s in(-1,1):
    b.box((s*.13,-.84,.80),(.09,.03,.03),mat('INDICATOR','#e07a18',.35),bev=.01)
    b.path([V((s*.045,.44,.80)),V((s*.115,.25,.72)),V((s*.135,-.1,.62)),V((s*.125,-.2,.40))],.022,dark,10); b.path([V((s*.12,-.16,.66)),V((s*.09,-.5,.74)),V((s*.05,-.8,.82))],.014,dark,8)
    b.path([V((s*.12,-.16,.37)),V((s*.105,-.4,.345)),V((s*.105,-.70,.31))],.026,alu,10); b.lathe([(.0,-.012),(.028,-.012),(.028,.012),(0,.012)],(s*.128,-.70,.31),steel,14,'X')
    t((s*.10,-.17,.38),(s*.27,-.17,.38),.014,dark,10); t((s*.17,-.17,.38),(s*.27,-.17,.38),.02,black,10)
    b.box((s*.135,-.05,.60),(.03,.24,.15),paint,rot=Matrix.Rotation(.2,3,'X'),bev=.012)
t((0,-.32,.70),(0,-.40,.40),.024,dark,12)
for q in range(7): b.torus((0,-.33-q*.011,.665-q*.036),.034,.007,steel,16,6,axis='Z')
# engine
b.lathe([(0,-.17),(.10,-.17),(.135,-.15),(.14,-.05),(.14,.05),(.135,.15),(.10,.17),(0,.17)],(0,-.06,.39),alu,26,'X'); b.lathe([(0,-.18),(.075,-.18),(.09,-.16),(.09,.16),(.075,.18),(0,.18)],(0,.10,.37),alu,22,'X'); b.box((0,.03,.29),(.26,.36,.13),dark,bev=.03)
R=Matrix.Rotation(-.35,3,'X')
for q in range(7): b.box(V((0,.10,.47))+R@V((0,0,q*.031)),(.27-abs(q-3)*.006,.21,.014),alu if q%2 else dark,rot=R,bev=.003)
b.box(V((0,.10,.47))+R@V((0,0,.235)),(.24,.19,.05),dark,rot=R,bev=.014); b.box((0,.325,.60),(.27,.035,.26),dark,rot=Matrix.Rotation(.18,3,'X'),bev=.006)
for q in range(9): b.box((0,.348-(q-4)*.0045,.60+(q-4)*.025),(.24,.006,.008),steel)
for s in(-1,1): b.path([V((s*.06,.22,.60)),V((s*.075,.32,.52)),V((s*.07,.32,.36)),V((s*.06,.22,.225)),V((.08,.0,.20)),V((.13,-.2,.21))],.021,chrome,10)
b.path([V((.13,-.2,.21)),V((.175,-.32,.25))],.026,chrome,12); t((.175,-.31,.247),(.205,-.70,.385),.05,dark,18,r2=.056); t((.205,-.70,.385),(.207,-.725,.394),.058,chrome,18,r2=.05); t((.207,-.725,.394),(.207,-.727,.395),.034,black,14)
t((-.10,-.10,.44),(-.10,-.70,.375),.007,dark,6); t((-.10,-.10,.32),(-.10,-.70,.25),.007,dark,6)
b.path([V((0,-.38,.50)),V((0,-.50,.60)),V((0,-.66,.655)),V((0,-.82,.63))],.012,dark,8); b.torus(RA,.345,.012,dark,18,8,arc=1.5,start=.15,sx=6)
b.obj('moto_body')
s=M(); t=s.tube; ax=(HT-FA+V((0,-.0,0))).normalized()
for k in(-1,1):
    lo=V((k*.095,.72,.31)); up=V((k*.095,.445,.93)); mid=lo.lerp(up,.5); t(lo,mid,.028,dark,14); t(mid,up,.021,chrome,14); s.lathe([(0,-.02),(.03,-.02),(.03,.02),(0,.02)],lo,steel,14,'X')
    s.box((k*.075,.655,.36),(.02,.09,.07),alu,bev=.008)
for z in(.93,.80): s.box((0,.445+(.93-z)*.45,z),(.25,.09,.03),dark,bev=.01)
t((0,.50,.74),(0,.43,.96),.024,dark,12)
s.path([V((-.38,.33,1.055)),V((-.24,.40,1.05)),V((-.10,.44,.985)),V((.10,.44,.985)),V((.24,.40,1.05)),V((.38,.33,1.055))],.0125,dark,10)
for k in(-1,1):
    t((k*.265,.388,1.051),(k*.39,.325,1.056),.018,black,12); t((k*.24,.42,1.045),(k*.38,.385,1.05),.006,steel,8); s.box((k*.235,.405,1.055),(.05,.035,.035),dark,bev=.008)
    s.path([V((k*.25,.40,1.06)),V((k*.30,.42,1.16)),V((k*.33,.40,1.19))],.006,dark,8); s.ball((k*.345,.395,1.20),(.06,.012,.036),dark,16,8); s.box((k*.17,.55,.86),(.09,.03,.03),mat('INDICATOR'),bev=.01)
s.lathe([(0,-.09),(.05,-.085),(.09,-.03),(.098,.03),(.098,.045),(.09,.05)],(0,.56,.88),dark,26,'Y'); s.lathe([(.09,.047),(.06,.058),(0,.062)],(0,.56,.88),lampw,26,'Y')
s.box((0,.475,1.035),(.13,.03,.085),black,rot=Matrix.Rotation(-.55,3,'X'),bev=.01); s.quad([(-.052,.449,1.012),(.052,.449,1.012),(.052,.484,1.069),(-.052,.484,1.069)],scr,[(0,0),(1,0),(1,1),(0,1)])
s.torus(FA,.345,.012,paint,22,8,arc=1.7,start=.75,sx=6)
s.obj('moto_steer')
def mwheel(name,w):
    o=M(); o.torus((0,0,0),.25,.062,black,56,14,sx=w); o.torus((0,0,0),.196,.016,dark,48,8,sx=3.2*w); o.lathe([(0,-.075),(.03,-.075),(.045,-.03),(.045,.03),(.03,.075),(0,.075)],(0,0,0),dark,18,'X')
    for q in range(5):
        a=q*2*math.pi/5; d=V((0,math.cos(a),math.sin(a)))
        for z in(-.35,.35): e=V((0,math.cos(a+z*.55),math.sin(a+z*.55))); o.tube(d*.035,e*.19,.012,dark,8)
    for k in((-1,1) if name[-1]=='F' else (1,)): o.lathe([(.075,-.0025),(.135,-.0025),(.135,.0025),(.075,.0025),(.075,-.0025)],(k*.06,0,0),steel,36,'X')
    if name[-1]=='R': o.lathe([(.05,-.004),(.09,-.004),(.09,.004),(.05,.004)],(-.10,0,0),steel,30,'X')
    o.obj(name)
mwheel('moto_wheelF',.95); mwheel('moto_wheelR',1.35)

# ================= roadster
W=1.86; WR=.335; WY=(1.32,-1.30)
K=[(2.17,.34,.50,.66),(2.09,.21,.61,.82),(1.72,.17,.715,.915),(1.32,.17,.775,.945),(.92,.17,.815,.925),(.55,.17,.845,.915),(.0,.17,.850,.915),(-.60,.17,.860,.925),(-.95,.18,.885,.945),(-1.30,.19,.905,.955),(-1.70,.22,.905,.925),(-2.02,.27,.885,.85),(-2.14,.40,.78,.76)]
B=M(); vs={}
def sec(k):
    y,z0,zb,w=k; h=zb-z0; return [(0,y,z0-.005),(w*.88,y,z0),(w*.97,y,z0+.09),(w*.985,y,z0+h*.42),(w,y,z0+h*.72),(w*.965,y,zb-.05),(w*.88,y,zb),(w*.5,y,zb+.028),(0,y,zb+.036)]
for sg in(1,-1):
    vs[sg]=[[B.bm.verts.new((p[0]*sg,p[1],p[2])) for p in sec(k)] for k in K]; S=vs[sg]
    for i in range(len(K)-1):
        for r in range(8):
            q=[S[i][r],S[i+1][r],S[i+1][r+1],S[i][r+1]]; f=B.bm.faces.new(q if sg>0 else q[::-1]); f.material_index=B.mi(paint); f.smooth=True
    for e,rev in((0,0),(len(K)-1,1)): q=S[e]; f=B.bm.faces.new(q if (sg>0)==(rev==1) else q[::-1]); f.material_index=B.mi(paint)
bmesh.ops.remove_doubles(B.bm,verts=B.bm.verts[:],dist=.0005)
assert all(len(e.link_faces)==2 for e in B.bm.edges); bmesh.ops.recalc_face_normals(B.bm,faces=B.bm.faces[:]); o=B.obj('car_body'); o.modifiers.new('ss','SUBSURF').levels=2; o.modifiers['ss'].render_levels=2
def cut(c):
    bmesh.ops.recalc_face_normals(c.bm,faces=c.bm.faces[:]); co=c.obj('cut'); d=o.modifiers.new('b','BOOLEAN'); d.object=co; d.operation='DIFFERENCE'; d.solver='EXACT'
    if hasattr(d,'material_mode'): d.material_mode='TRANSFER'
for y in WY:
    for k in(-1,1):
        c=M(); c.lathe([(0,-.15),(WR*1.14,-.15),(WR*1.14,.25),(0,.25)] if k>0 else [(0,-.25),(WR*1.14,-.25),(WR*1.14,.15),(0,.15)],(k*(W/2-.10),y,WR),dark,40,'X',False); cut(c)
c=M(); c.box((0,-.13,.80),(1.44,1.30,1.10),dark,bev=.10); cut(c)
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
for x in [x for x in bpy.data.objects if x.name.startswith('cut')]: bpy.data.objects.remove(x)
d=M(); t=d.tube
# inside
along(d,[(.56,.80,.71,.06),(.42,.80,.71,.085),(.30,.775,.705,.08),(.27,.76,.70,.05)],dark,24,.45); d.box((0,.262,.785),(.30,.01,.10),scr,bev=.004); d.box((0,-.16,.36),(.24,.80,.24),dark,bev=.05); t((0,.0,.47),(0,-.02,.58),.012,chrome,8); d.ball((0,-.02,.60),(.026,.026,.026),black,12,8)
for k in(-1,1):
    x=k*.37; d.box((x,-.28,.31),(.50,.52,.17),hide,rot=Matrix.Rotation(.08,3,'X'),bev=.055)
    for s_ in(-1,1): d.box((x+s_*.225,-.30,.38),(.085,.44,.13),hide,bev=.035); d.box((x+s_*.205,-.605,.70),(.08,.12,.42),hide,rot=Matrix.Rotation(.28,3,'X'),bev=.035)
    d.box((x,-.625,.68),(.42,.13,.62),hide,rot=Matrix.Rotation(.28,3,'X'),bev=.05); d.box((x,-.715,1.02),(.25,.09,.15),hide,rot=Matrix.Rotation(.2,3,'X'),bev=.035)
    for q in range(4): d.box((x,-.555-q*.028,.52+q*.10),(.27,.02,.010),black,rot=Matrix.Rotation(.28,3,'X'))
    d.path([V((x-.19,-.80,.86)),V((x-.17,-.81,1.02)),V((x-.10,-.815,1.09)),V((x+.10,-.815,1.09)),V((x+.17,-.81,1.02)),V((x+.19,-.80,.86))],.02,chrome,10)
    d.box((k*.735,-.13,.80),(.045,1.24,.10),hide,bev=.02)
# windscreen, set back like a real roadster's, open at the top
P=[]; n=10
for j,(y,z,w,bow) in enumerate(((.60,.868,.74,.13),(.27,1.235,.63,.10))):
    P.append([V((w*(2*i/n-1),y-bow*(2*i/n-1)**2,z)) for i in range(n+1)])
for i in range(n): d.quad([P[0][i],P[0][i+1],P[1][i+1],P[1][i]],wind)
d.path(P[1],.014,dark,8); d.path(P[0],.012,dark,8); t(P[0][0],P[1][0],.019,dark,10); t(P[0][-1],P[1][-1],.019,dark,10); d.box((0,.24,1.18),(.20,.02,.055),dark,bev=.01)
# nose
along(d,[(2.13,.40,.50,.095),(2.185,.40,.47,.080)],dark,28,.4)
for q in range(5): d.box((0,2.186,.345+q*.028),(.88-abs(q-2)*.03,.012,.007),chrome)
for k in(-1,1):
    along(d,[(2.13,.395,.12,.07,k*.66),(2.155,.395,.10,.055,k*.66)],dark,18,.6); d.ball((k*.665,1.955,.612),(.135,.135,.062),lampw,20,10,rot=Matrix.Rotation(-.28,3,'X')@Matrix.Rotation(-k*.28,3,'Z')); d.box((k*.61,-2.105,.735),(.36,.10,.075),lampr,bev=.03); d.box((k*.30,-2.13,.735),(.22,.05,.05),lampr,bev=.015)
    d.box((k*(W/2-.028),.01,.225),(.05,1.72,.075),dark,bev=.02); t((k*.52,-2.08,.31),(k*.52,-2.19,.31),.05,chrome,18); t((k*.52,-2.185,.31),(k*.52,-2.193,.31),.040,black,18)
    t((k*.86,.50,.86),(k*.97,.50,.93),.014,dark,8); d.box((k*1.01,.49,.955),(.17,.085,.105),paint,bev=.032); d.box((k*1.01,.444,.955),(.14,.008,.08),chrome,bev=.003)
    d.box((k*.927,-.33,.70),(.022,.16,.026),chrome,bev=.008)
    for y in(.56,-.66): d.box((k*.918,y,.52),(.012,.010,.56),black)
d.box((0,-2.13,.34),(1.20,.12,.15),dark,bev=.04); d.box((0,-2.165,.56),(.32,.02,.16),plate,bev=.004); d.box((0,2.195,.40),(.30,.014,.13),plate,bev=.004)
along(d,[(-1.86,.935,.66,.012),(-2.03,.955,.68,.014),(-2.08,.955,.67,.006)],paint,28,.5)
e=d.obj('car_d'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); e.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
w=M(); w.lathe([(.225,-.10),(.29,-.105),(.327,-.085),(WR,-.05),(WR,.05),(.327,.085),(.29,.105),(.225,.10)],(0,0,0),black,44,'X'); w.lathe([(.228,-.095),(.232,.098),(.216,.098),(.205,.02),(.205,-.09)],(0,0,0),steel,44,'X'); w.lathe([(0,-.02),(.155,-.02),(.155,.0),(0,.0)],(0,0,0),steel,30,'X'); w.lathe([(0,.088),(.036,.085),(.05,.06),(.05,.0)],(0,0,0),dark,18,'X')
for q in range(5):
    a=q*2*math.pi/5; 
    for z in(-.16,.16): w.tube((.072,.035*math.cos(a),.035*math.sin(a)),(.082,.214*math.cos(a+z),.214*math.sin(a+z)),.017,steel,8,r2=.014)
w.obj('car_wheel')
w=M(); w.torus((0,0,0),.172,.0145,black,40,10,axis='Z'); w.lathe([(.05,-.02),(.055,.0),(.035,.018),(0,.02)],(0,0,0),dark,20)
for a in(0,math.pi,-math.pi/2): w.tube((.04*math.cos(a),.04*math.sin(a),0),(.165*math.cos(a),.165*math.sin(a),0),.012,steel,8)
w.tube((0,0,-.02),(0,0,-.30),.018,dark,10); w.obj('car_steer')
# ================= sightseeing helicopter. The pilot sits on the right; skids stand on the ground.
glass=wind; white=mat('stripe','#e9ebe6',.3); navr=mat('NAVR','#ff2418',.3,0,2); navg=mat('NAVG','#18ff60',.3,0,2); strobe=mat('STROBE','#ffffff',.3,0,2)
HS=[(2.98,.96,1.06,.06),(2.90,.82,1.20,.26),(2.70,.69,1.44,.50),(2.40,.60,1.74,.71),(1.95,.53,2.05,.87),(1.35,.50,2.32,.95),(.60,.50,2.42,.97),(-.20,.52,2.42,.95),(-1.0,.60,2.36,.86),(-1.65,.80,2.22,.68),(-2.25,1.10,2.04,.46),(-3.0,1.36,1.90,.285),(-4.6,1.52,1.88,.19),(-6.9,1.67,1.90,.125)]
def hs(y):
    """smooth section at y: bottom, top, half width"""
    i=next((i for i in range(len(HS)-2) if y>=HS[i+1][0]),len(HS)-2); a,b=HS[i],HS[i+1]; t=(a[0]-y)/(a[0]-b[0]); p,q=HS[max(0,i-1)],HS[min(len(HS)-1,i+2)]; o=[]
    for k in(1,2,3):
        m0=(b[k]-p[k])/(b[0]-p[0] or 1)*(b[0]-a[0]) if i else (b[k]-a[k])*1.6; m1=(q[k]-a[k])/(q[0]-a[0])*(b[0]-a[0]) if q is not b else b[k]-a[k]
        o.append((2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b[k]+(t**3-t*t)*m1)
    return o
def ease(a,b,v): v=max(0,min(1,(v-a)/(b-a))); return v*v*(3-2*v)
def bands(y):
    """heights that every ring passes through, so that stripe and windows get clean edges: stripe, window sill, window head"""
    z0,z1,_=hs(y); H=z1-z0; r=ease(-.9,-2.4,y); f=[z0+H*k for k in(.30,.37,.46,.86)]; q=[1.10,1.20,1.31-.16*ease(1.4,2.7,y),2.10+(z1-.004-2.10)*ease(1.42,1.95,y)]; o=[]
    for k in range(4): v=q[k]+(f[k]-q[k])*r; o.append(min(max(v,z0+H*(.10+.06*k)),z1-.003*(4-k)))
    return o
def wide(y,z,g=0):
    z0,z1,w=hs(y); zc=z0+(z1-z0)*.47; k=abs(z-zc)/((z1-zc) if z>zc else (zc-z0)); return (w+g)*max(0,1-min(1,k)**(2/.78))**(.78/2)
def ring(y,g=0):
    z0,z1,w=hs(y); b=[z0,*bands(y),z1]; o=[]
    for i,n in enumerate((7,1,2,7,6)):
        for k in range(n):
            u=k/n; u=1-math.cos(u*math.pi/2) if i==0 else math.sin(u*math.pi/2) if i==4 else u; o.append(b[i]+(b[i+1]-b[i])*u)
    o.append(z1); R=[V((wide(y,z,g),y,z+(g if z==z1 else 0))) for z in o]; return R+[V((-p.x,p.y,p.z)) for p in R[-2:0:-1]]
h=M(); t=h.tube
ys=[2.98,2.94,2.90,2.84,2.76]+[2.70-.08*i for i in range(16)]+[1.42,1.34,1.2,1.0,.8,.6,.40,.32,.1,-.1,-.3,-.5,-.58,-.8,-1.0,-1.2,-1.4,-1.6,-1.8,-2.0,-2.2,-2.45,-2.7,-3.0,-3.4,-4.2,-5.0,-6.0,-6.9]
rings=[ring(y) for y in ys]; N=len(rings[0]); vv=[[h.bm.verts.new(p) for p in r] for r in rings]
def skin(y,j):
    j=min(j,N-1-j); # 0-6 belly, 7 stripe, 8-9 door, 10-16 window, 17-22 roof
    if j==7 and -2.3<y<2.72: return white
    if 10<=j<=16 and -.58<y<2.84: return dark if 1.34<y<1.42 or .32<y<.40 else glass
    return paint
for i in range(len(ys)-1):
    for j in range(N):
        q=[vv[i][j],vv[i+1][j],vv[i+1][(j+1)%N],vv[i][(j+1)%N]]; f=h.bm.faces.new(q); f.material_index=h.mi(skin((ys[i]+ys[i+1])/2,j)); f.smooth=True
f=h.bm.faces.new(vv[0]); f.material_index=h.mi(paint); f=h.bm.faces.new(vv[-1][::-1]); f.material_index=h.mi(paint); bmesh.ops.remove_doubles(h.bm,verts=h.bm.verts[:],dist=.0004); bmesh.ops.recalc_face_normals(h.bm,faces=h.bm.faces[:])
h.path([V((0,y,hs(y)[1]-.004)) for y in(1.9,2.1,2.3,2.5,2.65,2.76,2.84)],.022,dark,8) # centre post
for k in(-1,1): h.path([V((k*wide(y,bands(y)[3],.004),y,bands(y)[3])) for y in(-.58,-.1,.4,.9,1.4,1.55,1.7,1.85)],.012,black,6); h.path([V((k*wide(y,bands(y)[2],.004),y,bands(y)[2])) for y in(-.58,-.1,.4,.9,1.4,1.8,2.2,2.5,2.7,2.84)],.012,black,6)
# engine housing, intake, exhaust, mast
along(h,[(.62,2.40,.16,.03),(.50,2.46,.30,.12),(.20,2.54,.40,.22),(-.40,2.58,.43,.27),(-1.10,2.50,.41,.27),(-1.75,2.32,.32,.22),(-2.25,2.12,.18,.12)],paint,28,.8)
for k in(-1,1):
    h.box((k*.385,.02,2.60),(.05,.44,.20),black,bev=.02)
    for q in range(5): h.box((k*.412,-.14+q*.08,2.60),(.012,.012,.18),alu)
t((0,-1.35,2.62),(0,-2.02,2.74),.15,dark,18,r2=.165); t((0,-2.0,2.737),(0,-2.03,2.742),.135,black,18)
h.lathe([(.20,2.66),(.17,2.86),(.09,2.95),(.07,3.30)],(0,0,0),dark,18); t((0,0,2.9),(0,0,3.34),.05,steel,12)
for a in(.5,2.6,4.7): t((.15*math.cos(a),.15*math.sin(a),2.84),(.13*math.cos(a+.2),.13*math.sin(a+.2),3.24),.014,steel,6)
# tail: fins, stabiliser with end plates, rotor guard
def plate_(P,x,w,m):
    """thin upright plate from side-view points (y,z)"""
    a=[V((x-w/2,*p)) for p in P]; b=[V((x+w/2,*p)) for p in P]; n=len(P); h._add(a+b,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)
plate_([(-6.45,1.86),(-7.05,1.80),(-7.62,2.95),(-7.22,2.99)],0,.075,paint); plate_([(-6.45,1.72),(-7.0,1.74),(-7.45,1.02),(-7.12,1.0)],0,.07,paint); plate_([(-7.17,2.55),(-7.43,2.55),(-7.62,2.95),(-7.22,2.99)],0,.082,white)
h.box((0,-5.55,1.74),(2.36,.42,.045),paint,bev=.018)
for k in(-1,1): plate_([(-5.28,1.98),(-5.62,2.08),(-5.86,2.02),(-5.80,1.48),(-5.42,1.52)],k*1.18,.04,paint); h.ball((k*1.215,-5.36,1.80),(.035,.075,.035),navr if k<0 else navg,12,8)
h.ball((0,-7.45,3.0),(.04,.06,.05),strobe,12,8); h.ball((0,-.9,.565),(.06,.06,.05),navr,12,8); t((0,-7.0,1.82),(.20,-7.0,1.82),.045,dark,12); h.path([V((0,-7.3,1.0)),V((0,-7.65,1.02)),V((0,-7.95,1.2))],.014,dark,6)
# landing gear
for k in(-1,1):
    h.path([V((k*1.10,2.62,.36)),V((k*1.10,2.52,.20)),V((k*1.10,2.32,.08)),V((k*1.10,2.05,.045)),V((k*1.10,-1.75,.045))],.044,dark,12); h.box((k*1.10,.2,.010),(.07,3.0,.02),black)
    h.box((k*1.04,.92,.30),(.17,.62,.03),dark,bev=.01)
    for y in(1.15,-.95): h.path([V((k*1.10,y,.06)),V((k*1.02,y,.30)),V((k*.72,y,.50)),V((k*.2,y,.56))],.038,dark,10)
h.ball((.24,2.36,.60),(.12,.12,.09),dark,16,8); h.ball((.24,2.42,.585),(.095,.10,.075),lampw,16,8)
for k in(-1,1): # door handles, hinges and seams, pitot tubes
    for y,l in((1.20,.0),(.18,.0)): h.box((k*wide(y,1.25),y-.10,1.25),(.03,.13,.03),chrome,bev=.008)
    for y in(1.40,.36,-.60): h.path([V((p.x*k+k*.004,p.y,p.z)) for p in ring(y,.003) if p.x>.01 and .62<p.z<2.2],.006,black,5)
t((-.34,2.62,.92),(-.34,3.05,.90),.010,steel,8)
# cabin, lined in dark grey so that the paint does not show inside
lin=mat('lining','#2b2d31',.9); Y=[y for y in ys if -.58<=y<=2.84]; L_=[ring(y,-.022) for y in Y]; h._add([p for r in L_ for p in r],[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(Y)-1) for j in range(N) if skin((Y[i]+Y[i+1])/2,j) is not glass],lin,True)
fy=(2.3,1.9,1.4,.8,.2,-.56); h._add([V((k*(wide(y,.72)-.03),y,.72)) for y in fy for k in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],black); h._add([V((p.x*.965,-.56,1.45+(p.z-1.45)*.965)) for p in ring(-.56)],[tuple(range(N))],hide)
def seat_(x,y,w=.46):
    h.box((x,y,.92),(w,.48,.16),hide,bev=.05); h.box((x*.9,y,.80),(w*.6,.4,.14),dark); h.box((x,y-.27,1.30),(w,.13,.72),hide,rot=Matrix.Rotation(.12,3,'X'),bev=.05); h.box((x,y-.32,1.74),(.26,.10,.17),hide,rot=Matrix.Rotation(.1,3,'X'),bev=.035)
for x in(-.42,.42): seat_(x,1.02)
for x in(-.52,0,.52): seat_(x,-.16,.44)
h.box((0,2.02,1.13),(.92,.14,.30),dark,rot=Matrix.Rotation(-.28,3,'X'),bev=.03); h.box((0,1.80,.86),(.24,.52,.36),dark,bev=.03)
for x,w,m_ in((-.26,.30,scr),(.10,.30,scr),(.36,.13,black)): h.box((x,1.945,1.155),(w,.012,.20),m_,rot=Matrix.Rotation(-.28,3,'X'),bev=.004)
h.box((0,2.08,1.295),(.98,.26,.03),black,bev=.015); h.path([V((.42,1.50,.68)),V((.42,1.44,.95)),V((.42,1.36,1.20))],.014,dark,8); t((.42,1.365,1.18),(.42,1.35,1.29),.022,black,10); t((.14,.90,.84),(.14,1.24,1.06),.016,dark,8); t((.14,1.20,1.034),(.14,1.31,1.106),.023,black,10)
for x in(.31,.53): h.box((x,1.98,.80),(.09,.03,.14),steel,rot=Matrix.Rotation(-.5,3,'X'),bev=.008)
h.obj('heli_body')
r_=M(); r_.lathe([(0,-.07),(.16,-.06),(.18,.03),(.09,.10),(0,.11)],(0,0,0),dark,20)
for q in range(3):
    R=Matrix.Rotation(q*2*math.pi/3,3,'Z'); T=Matrix.Rotation(.10,3,'Y'); r_.box(R@V((0,.42,.0)),(.12,.62,.07),steel,rot=R,bev=.02); P=[]
    for y,w,z in((.62,.16,.0),(.95,.35,.005),(3.0,.35,.03),(4.7,.35,.10),(5.15,.35,.13),(5.28,.22,.14)):
        P.append([R@V(p) for p in((-w*.32,y,z+.012),(-w*.1,y,z+.034),(w*.68,y,z+.004),(-w*.1,y,z-.014))])
    vs=[p for s_ in P for p in s_]; k=len(P); r_._add(vs,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(k-2) for j in range(4)]+[(0,3,2,1)],dark); i=k-2; r_._add(vs[i*4:],[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]+[(4,5,6,7)],white)
bmesh.ops.recalc_face_normals(r_.bm,faces=r_.bm.faces[:]); r_.obj('heli_rotor')
b_=M(); blur=mat('ROTORBLUR','#30343a',.8); n=64
for a,b in((.7,3.2),(3.2,5.28)): b_._add([V((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),(r/5.28)**2*.12)) for r in(a,b) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],blur,True)
b_.obj('heli_blur')
t_=M(); t_.lathe([(0,-.05),(.07,-.05),(.07,.05),(0,.06)],(0,0,0),dark,14,'X')
for q in range(2):
    s_=1-2*q; t_.box((0,0,s_*.50),(.022,.17,.72),dark,bev=.006); t_.box((0,0,s_*.90),(.023,.17,.10),white,bev=.006); t_.box((0,0,s_*.13),(.05,.08,.14),steel,bev=.01)
t_.obj('heli_tail')
bpy.ops.wm.save_as_mainfile(filepath='/home/user/nyc/out/rides.blend'); export('/home/user/nyc/out/rides.glb')
for o in bpy.data.objects: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[round(x,2) for x in o.dimensions])
import json,base64,gzip
json.dump([base64.b64encode(gzip.compress(open('/home/user/nyc/out/rides.glb','rb').read(),9,mtime=0)).decode()],open('/home/user/nyc/game/assets/rides.json','w'))
