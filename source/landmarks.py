"""Hero landmarks modelled in Blender at their true position (metres; x=east, y=north, Times Square = origin)."""
import sys,json; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
city=json.load(open('game/data/city.json')); cu=city['custom']; g=city['grid']; hs=city['h']; br=json.load(open('raw/bridges.json')); reset(); V=Vector
def gz(x,y): i=int(round((x-g[0])/g[4]));j=int(round((-y-g[1])/g[4])); return hs[min(max(j,0),g[3]-1)*g[2]+min(max(i,0),g[2]-1)]/20
def ll(la,lo): return ((lo+73.9855)*84430,(la-40.7580)*111050)
GRID=math.radians(-28.9)  # Manhattan grid: "uptown" direction, clockwise from north
F9=mat('FAC9','#c9c0ad',.7);F3=mat('FAC3','#cfc3aa',.7);F6=mat('FAC6','#5f7788',.1,.6);F8=mat('FAC8','#88a0a0',.1,.6);F20=mat('FAC20','#c3b79f',.8)
stone=mat('limestone','#c8beaa',.8); alu=mat('alu','#b9bdc0',.3,.9); stl=mat('crownsteel','#d4d9dc',.18,1); roof=mat('roof','#6d6962',.9); gran=mat('granite','#a99c86',.9); litw=mat('CROWNLIT','#fff1cf',.4,0,1.5); dk=mat('dk','#2a2d30',.4,.3); cop=mat('verdigris','#7fae9b',.7); conc=mat('concrete','#d9d5cc',.7); red=mat('BEACON','#ff2a1a',.4,0,2)
def oriented(P):
    """long axis angle + sizes of a mrr (game coords z south -> y north)"""
    q=[(a,-b) for a,b in P]; e=[V((q[1][0]-q[0][0],q[1][1]-q[0][1])),V((q[2][0]-q[1][0],q[2][1]-q[1][1]))]; L=max(e,key=lambda v:v.length); S=min(e,key=lambda v:v.length); return math.atan2(L.y,L.x),L.length,S.length,((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2)
# ---------- Empire State Building
a,L,S,c=oriented(cu['esb']['mrr']); m=M()
for w,d,z0,z1 in((128,57,0,25),(103,51,25,78),(88,46,78,104),(70,43,104,124),(56,41,124,268),(50,36,268,298),(42,31,298,320)): m.rect(0,0,w,d,z0,z1,F9,roof)
m.rect(0,0,30,47,25,95,F9,roof); m.rect(0,0,30,44.5,95,262,F9,roof)
for z,w,d in((25,128,57),(320,42,31),(298,50,36)): m.box((0,0,z+.4),(w+.8,d+.8,1.1),stone)
for sx in(-1,1):
    for k in range(5): m.box((sx*(8+k*3.0),20.75,196),(1,.8,143),stone); m.box((sx*(8+k*3.0),-20.75,196),(1,.8,143),stone)
m.rect(0,0,20,20,320,331,F9,roof); m.lathe([(8.6,331),(8.4,345),(7.4,346),(7,368),(6.2,371),(5.2,375),(3.6,379),(1.8,381)],(0,0,0),alu,24)
for k in range(4): 
    q=k*math.pi/2+math.pi/4; m.box((8*math.cos(q),8*math.sin(q),344),(2.2,2.2,26),alu,taper=.5)
for k in range(12): q=k*math.pi/6; m.box((7.6*math.cos(q),7.6*math.sin(q),355),(.9,.9,20),litw,rot=Matrix.Rotation(q,3,'Z'))
m.lathe([(1.7,381),(1.6,400),(1.0,401),(.9,420),(.4,421),(.25,443)],(0,0,0),alu,10); m.ball((0,0,443),(.6,)*3,red)
m.obj('LM_esb',(*c,gz(*c)),a)
# ---------- Chrysler
a,L,S,c=oriented(cu['chrysler']['mrr']); m=M()
for w,d,z0,z1 in((61,60,0,58),(52,52,58,76),(44,46,76,100),(36,38,100,128),(33,33,128,238)): m.rect(0,0,w,d,z0,z1,F9,roof)
for sx in(-1,1):
    for sy in(-1,1): m.box((sx*15.2,sy*15.2,183),(3.6,3.6,114),stone); m.box((sx*19,sy*19,214),(5,1,1),stl,rot=Matrix.Rotation(sx*sy*math.pi/4,3,'Z'))
def arch(w,zb,zt,dep,ax):
    """arched slab w wide, dep deep through the tower, sprung at zb, peak zt"""
    n=20; P=[(-w/2,zb-7)]+[(-w/2*math.cos(math.pi*i/n),zb+(zt-zb)*math.sin(math.pi*i/n)**.85) for i in range(n+1)]+[(w/2,zb-7)]
    f=lambda u,v,z:(u,v,z) if ax==0 else (v,-u,z)
    for i in range(len(P)-1): m.quad([f(P[i][0],-dep/2,P[i][1]),f(P[i+1][0],-dep/2,P[i+1][1]),f(P[i+1][0],dep/2,P[i+1][1]),f(P[i][0],dep/2,P[i][1])][::-1],stl)
    m.quad([f(u,-dep/2,z) for u,z in P][::-1],stl); m.quad([f(u,dep/2,z) for u,z in P],stl)
    k=max(3,int(w/3))
    for i in range(k):
        t=math.pi*(i+.5)/k; r=.80
        for s in(-1,1):
            cx=-w/2*math.cos(t)*r; cz=zb+(zt-zb)*math.sin(t)**.85*r; q=[(cx+dx*math.sin(t)-dz*-math.cos(t)*0,cz+dz) for dx,dz in((-.8,-.9),(.8,-.9),(0,1.5))]; p=[f(u,s*(dep/2+.06),z) for u,z in q]; m.quad(p if s<0 else p[::-1],litw)
for i in range(7):
    w=32.6-i*4.2; arch(w,238+i*5.4,253+i*5.7,34-i*4.1,0); arch(w,238+i*5.4,253+i*5.7,34-i*4.1,1)
m.lathe([(3.6,276),(2.6,284),(1.5,293),(.7,305),(.15,319)],(0,0,0),stl,8,smooth=False); m.obj('LM_chrysler',(*c,gz(*c)),a)
# ---------- One WTC
a,L,S,c=oriented(cu['wtc']['mrr']); m=M(); s=30.5; m.rect(0,0,61,61,0,57,F8,roof); b=[(-s,-s),(s,-s),(s,s),(-s,s)]; r=s*1.0; t=[(0,-r),(r,0),(0,r),(-r,0)]; z0,z1=57,406
for i in range(4):
    p,q=b[i],b[(i+1)%4]; u=t[i]; w=t[(i+1)%4]
    m.quad([(*p,z0),(*q,z0),(*u,z1)],F6,[(0,z0),(61,z0),(30.5,z1)]); m.quad([(*q,z0),(*w,z1),(*u,z1)],F6,[(30.5,z0),(61,z1),(9,z1)])
m.quad([(*p,z1) for p in t],roof); m.poly([(x*.985,y*.985) for x,y in t],z1,417,F8,roof); m.lathe([(17,417),(17,421),(15,421),(15,418)],(0,0,0),alu,32); m.lathe([(2.4,417),(1.8,450),(1.1,490),(.5,525),(.2,541)],(0,0,0),alu,12); m.ball((0,0,541),(1,)*3,red); m.obj('LM_wtc',(*c,gz(*c)),a)
# ---------- Vessel
c=(cu['vessel']['c'][0],-cu['vessel']['c'][1]); m=M(); copp=mat('copper','#b06a42',.25,.9); N=8
for lv in range(9):
    z=lv*5.2; r=8+15*(lv/8)**.85
    for i in range(N):
        a0=2*math.pi*(i+(lv%2)*.5)/N; p=lambda a,rr,zz:(rr*math.cos(a),rr*math.sin(a),zz); da=math.pi/N
        m.quad([p(a0-da*.45,r-1.6,z),p(a0+da*.45,r-1.6,z),p(a0+da*.45,r+1.6,z),p(a0-da*.45,r+1.6,z)],conc); m.tube(p(a0-da*.45,r+1.6,z-.3),p(a0+da*.45,r+1.6,z-.3),.45,copp,6); m.tube(p(a0-da*.45,r+1.6,z+1.1),p(a0+da*.45,r+1.6,z+1.1),.05,copp,5)
        if lv<8:
            r2=8+15*((lv+1)/8)**.85
            for s in(-1,1):
                A=V(p(a0+s*da*.45,r,z));B=V(p(a0+s*da*.55,r2,z+5.2)); 
                for o in(-1.3,1.3): d=V((math.cos(a0+s*da*.5),math.sin(a0+s*da*.5),0))*o; m.tube(A+d-V((0,0,.3)),B+d-V((0,0,.3)),.38,copp,6); m.tube(A+d+V((0,0,1)),B+d+V((0,0,1)),.05,copp,5)
                for k in range(10): m.box(A.lerp(B,(k+.5)/10),(.55,2.6,.12),conc,rot=Matrix.Rotation(a0+s*da*.5+math.pi/2,3,'Z'))
m.obj('LM_vessel',(*c,gz(*c)),0)
# ---------- Guggenheim
a,L,S,c=oriented(cu['guggenheim']['mrr']); m=M(); wh=mat('gugg','#eee9de',.6)
rx,ry=-L*.24,-S*.12
for i in range(4):
    r=11.5+i*1.5; z=5.2+i*5.6; m.lathe([(r,z),(r+1.1,z+4.3),(r+.8,z+4.3)],(rx,ry,0),wh,48); m.lathe([(r-1.5,z-1.3),(r-1.0,z)],(rx,ry,0),dk,48); m.lathe([(0,z+4.3),(r+.8,z+4.3)],(rx,ry,0),wh,48)
m.lathe([(8,27.5),(5,30.5),(0,31.5)],(rx,ry,0),F8,24); m.box((0,-S*.05,4.6),(L*.96,S*.62,1.6),wh,bev=.3); m.box((0,0,2),(L*.85,S*.45,4),dk); m.lathe([(8,5),(8.4,14),(0,14)],(L*.3,-S*.1,0),wh,32); m.rect(L*.12,S*.34,L*.55,S*.28,0,40,F3,roof); m.obj('LM_guggenheim',(*c,gz(*c)),a)
# ---------- Oculus
a,L,S,c=oriented(cu['oculus']['mrr']); m=M(); wh2=mat('oculus','#f4f3ef',.45); n=54
for i in range(n):
    u=-1+2*(i+.5)/n; x=u*L*.47; w=S*.42*math.sqrt(max(.02,1-u*u)); h=8+20*math.sqrt(max(0,1-u*u))
    for s in(-1,1): m.path([V((x,s*w,0)),V((x,s*w*.92,h*.45)),V((x,s*w*.42,h*.95)),V((x,s*1.2,h*1.05))],.34,wh2,5); m.tube((x,s*1.2,h*1.05),(x+u*8,s*(9+20*(1-abs(u))),h*1.05+15*(1-u*u*.6)),.3,wh2,5,r2=.1)
    x2=-1+2*(i+1.5)/n; w2=S*.42*math.sqrt(max(.02,1-x2*x2)); h2=8+20*math.sqrt(max(0,1-x2*x2))
    if i<n-1:
        for s in(-1,1): P=[(x,s*w,0),(x2*L*.47,s*w2,0),(x2*L*.47,s*w2*.42,h2*.95),(x,s*w*.42,h*.95)]; m.quad(P if s<0 else P[::-1],dk)
m.obj('LM_oculus',(*c,gz(*c)),a)
# ---------- Washington Square Arch
c=ll(40.73124,-73.99710); m=M(); ma=mat('marble','#dcd6c8',.6); W,H,D=17.4,18.5,7; ow,oh=9.1,14.3
for s in(-1,1): m.box((s*(ow/2+W/2)/2*1.0,0,oh*.34),((W-ow)/2,D,oh*.68),ma); 
n=16;zs=oh-ow/2
for i in range(n):
    t0,t1=math.pi*i/n,math.pi*(i+1)/n; p=[(-ow/2*math.cos(t),zs+ow/2*math.sin(t)) for t in(t0,t1)]
    for s in(-1,1): q=[(p[0][0],s*D/2,p[0][1]),(p[1][0],s*D/2,p[1][1]),(p[1][0],s*D/2,H),(p[0][0],s*D/2,H)]; m.quad(q if s<0 else q[::-1],ma)
    m.quad([(p[0][0],D/2,p[0][1]),(p[1][0],D/2,p[1][1]),(p[1][0],-D/2,p[1][1]),(p[0][0],-D/2,p[0][1])],ma)
for s in(-1,1):
    m.box((s*(ow+W)/4,0,(oh*.68+H)/2),((W-ow)/2,D,H-oh*.68),ma); m.box((s*(ow+W)/4,0,1),((W-ow)/2+.6,D+.7,2),ma,bev=.1)
    for f in(-1,1): m.box((s*(ow+W)/4,f*(D/2+.25),6),(2.2,.6,4.5),ma,bev=.2); m.loft([((s*(ow+W)/4,f*(D/2+.55),3.4),.6,.35),((s*(ow+W)/4,f*(D/2+.6),6),.7,.4),((s*(ow+W)/4,f*(D/2+.6),7.2),.3,.3),((s*(ow+W)/4,f*(D/2+.6),7.9),.25,.25)],ma,10)
m.box((0,0,H-1.2),(W+1.2,D+1.2,.8),ma,bev=.1); m.box((0,0,H+1.4),(W-.3,D-.3,4),ma); m.box((0,0,H+3.6),(W+.8,D+.8,.6),ma,bev=.1); m.obj('LM_arch',(*c,gz(*c)),GRID)
# ---------- Statue of Liberty
c=ll(40.68925,-74.04450); m=M(); star=[]
for i in range(22): r=48 if i%2 else 34; q=2*math.pi*i/22; star.append((r*math.cos(q),r*math.sin(q)))
m.lathe([(150,-3),(150,2.5),(0,2.5)],(0,0,0),mat('islandgrass','#5d7a45',.95),40); m.poly(star,2,11,gran,gran); m.box((0,0,16),(28,28,10),gran,taper=.85); m.box((0,0,34),(19,19,28),gran,taper=.82); m.box((0,0,47.5),(18.5,18.5,2.2),gran,bev=.3)
z=48.5
m.loft([((0,0,z),5.6,4.8),((0,.0,z+8),5.0,4.3),((.2,0,z+17),4.2,3.7),((.1,0,z+23),4.3,3.4),((0,0,z+28),4.1,2.9),((0,0,z+30.5),3.0,2.2),((0,0,z+31.5),1.4,1.4)],cop,26,sq=.9)
for i in range(16): q=2*math.pi*i/16; m.tube((5.5*math.cos(q),4.7*math.sin(q),z),(4.2*math.cos(q),3.4*math.sin(q),z+22),.5,cop,6,r2=.25)
m.loft([((0,0,z+31),1.2,1.2),((0,.1,z+32.6),1.55,1.7),((0,.1,z+34.5),1.6,1.8),((0,0,z+36.2),1.1,1.2)],cop,16); m.torus((0,0,z+35.2),1.9,.3,cop,24,6,axis='Z')
for i in range(7): q=math.radians(-15+i*35); m.tube((1.9*math.cos(q),.3+1.0*math.sin(q)*.2,z+35.4+1.0*math.sin(q)),(4.6*math.cos(q),.3,z+35.6+4.0*math.sin(q)),.22,cop,5,r2=.03)
m.tube((3.4,0,z+29.6),(4.4,.5,z+36.5),1.25,cop,12,r2=.85); m.tube((4.4,.5,z+36.5),(4.6,.6,z+42),.8,cop,10,r2=.55); m.lathe([(.4,z+41.5),(1.5,z+43),(1.5,z+43.6),(.5,z+43.7)],(4.6,.6,0),cop,14); m.loft([((4.6,.6,z+43.6),.7,.7),((4.6,.6,z+44.6),.95,.95),((4.6,.6,z+46.4),.15,.15)],mat('TORCH','#ffcf5a',.2,.8,1.6),12)
m.tube((-3.6,.2,z+28.8),(-4.3,2.2,z+23.5),1.15,cop,10,r2=.9); m.box((-3.6,3.2,z+24.6),(2.6,.7,4.2),cop,rot=Matrix.Rotation(.35,3,'Y'),bev=.1); m.obj('LM_liberty',(*c,3),math.radians(160))
# ---------- red steps (TKTS) + Columbus column + Bethesda fountain
c=ll(40.75902,-73.98488); m=M(); rg=mat('REDSTEPS','#c2121b',.35,0,.35)
for i in range(16): m.box((0,-7+i*.85,.15+i*.31/2),(12-.12*i,.85,.31*(i+1)),rg)
for s in(-1,1): m.quad([(s*6.1,-7.4,0),(s*5.1,6.2,0),(s*5.1,6.2,6.2),(s*6.1,-7.4,1.2)][::s],mat('clearglass','#9fb6bd',.05,.1))
m.obj('LM_steps',(*c,gz(*c)),math.radians(-8))
c=ll(40.76808,-73.98190); m=M(); m.box((0,0,1),(7,7,2),gran,bev=.15); m.box((0,0,3.6),(3.6,3.6,3.4),gran,bev=.1); m.lathe([(1.2,5),(1.05,16),(.95,17),(1.5,17.6),(1.5,18.2)],(0,0,0),gran,20); m.loft([((0,0,18.2),.6,.5),((0,0,20.2),.55,.4),((0,0,21.2),.3,.3),((0,0,21.8),.24,.26)],ma,10); m.obj('LM_columbus',(*c,gz(*c)))
c=ll(40.77437,-73.97085); m=M(); m.lathe([(14.5,0),(14.6,.6),(14,.65),(13.9,.35),(0,.35)],(0,0,0),gran,48); m.lathe([(1.6,.3),(1.2,2.8),(3.6,3.3),(3.7,3.6),(.8,3.5),(.7,5.2),(1.6,5.5),(.5,5.6),(.4,6.4)],(0,0,0),gran,28); m.loft([((0,0,6.3),.5,.45),((0,0,7.6),.4,.35),((0,.1,8.4),.2,.2),((0,.1,8.8),.16,.18)],cop,12)
for s in(-1,1): m.quad([(s*.2,-.2,8.2),(s*1.7,-.7,8.9),(s*1.3,-.6,7.6),(s*.3,-.2,7.4)][::s],cop)
m.obj('LM_bethesda',(*c,gz(*c)))
# ---------- bridges
def place(n): 
    b=br[n]; d=V((b['d'][0],-b['d'][1])); return V((b['m'][0],-b['m'][1])),d
def suspension(name,mid,d,span,side,tow,deck,wid,towerfn,cable,land,sm=False,truss=6,stays=False,ends=(6,6)):
    m=M(); half=span/2; sag=deck+6
    def dz(y): 
        e=half+side; ay=abs(y)
        if ay<=half: return deck+3*(1-(ay/half)**2)
        return deck-(deck-ends[int(y>0)])*min(1,max(0,(ay-half))/(land-half))
    Y=np.linspace(-land,land,int(land*2/16)+1); tr=mat('truss_'+name,cable,.6,.3); rd=mat('asph','#4a4a4c',.9)
    for y0,y1 in zip(Y,Y[1:]):
        a,b=dz(y0),dz(y1); w=wid/2
        P=[(-w,y0,a),(w,y0,a),(w,y1,b),(-w,y1,b)]; m.quad(P,rd); Q=[(x,y,z-1.2) for x,y,z in P]; m.quad(Q[::-1],tr)
        for s in(-1,1):
            for z in(-1.2,truss-1.2 if truss else 1): m.tube((s*w,y0,a+z),(s*w,y1,b+z),.35,tr,4,cap=False)
            if truss: 
                m.tube((s*w,y0,a-1.2),(s*w,(y0+y1)/2,(a+b)/2+truss-1.2),.22,tr,4,cap=False); m.tube((s*w,(y0+y1)/2,(a+b)/2+truss-1.2),(s*w,y1,b-1.2),.22,tr,4,cap=False)
        ym=(y0+y1)/2
        if abs(ym)>half+side*.95 and int(ym/16)%3==0: m.box((0,ym,dz(ym)/2-1.5),(wid*.85,3,max(1,dz(ym)-2.5)),gran if stays else tr)
    cz=lambda y: (sag+(tow-sag)*(y/half)**2) if abs(y)<=half else max(dz(y)+1,tow+(dz(half+side)+1-tow)*((abs(y)-half)/side)*(1+.35*(1-(abs(y)-half)/side)*0))
    cb=mat('cable_'+name,cable,.5,.4); xs=[-wid/2,wid/2]+([-wid*.13,wid*.13] if stays else [])
    for x in xs:
        yy=np.linspace(-half-side,half+side,61)
        for a,b in zip(yy,yy[1:]): m.tube((x,a,cz(a)),(x,b,cz(b)),.42,cb,6,cap=False)
        for y in np.arange(-half-side+12,half+side-6,10): 
            if cz(y)-dz(y)>2: m.tube((x,y,dz(y)),(x,y,cz(y)),.09,cb,3,cap=False)
        if stays:
            for t in(-half,half):
                for k in range(1,13): 
                    for s in(-1,1): m.tube((x,t,tow-2),(x,t+s*k*10,dz(t+s*k*10)),.07,cb,3,cap=False)
    for t in(-half,half): towerfn(m,t,tow,deck,wid)
    for y in np.arange(-half,half+1,24):
        for x in(-wid/2,wid/2): m.ball((x,y,cz(y)+.6),(.35,)*3,mat('BRIDGELAMP','#fff0cc',.4,0,2),6,4)
    m.obj(name,(mid.x,mid.y,0),math.atan2(-d.x,d.y))
def gothic(m,t,H,dk_,w):
    W=w+7;D=14; pw=(W-2*10.2)/3
    for i in range(3): m.box((-W/2+pw/2+i*(pw+10.2),t,(H-12)/2-3),(pw,D,H-12+6),gran); m.box((-W/2+pw/2+i*(pw+10.2),t,dk_/2-3),(pw+2.5,D+3,dk_+4),gran)
    m.box((0,t,H-5),(W,D,12),gran); m.box((0,t,H+.6),(W+2.5,D+2.5,1.8),gran,bev=.3)
    for i in range(2):   # pointed arches
        cx=-W/2+pw+5.1+i*(pw+10.2)
        for s in(-1,1):
            for k in range(7):
                f=k/7; m.box((cx+s*(5.1-(5.1*(f**1.7))/2),t,H-26+15*(f+1/14)),(5.1*(f**1.7)+.3,D-.4,15/7+.1),gran)
def steel(col,arch=False):
    def fn(m,t,H,dk_,w):
        q=mat('tower_'+col,col,.5,.4)
        for s in(-1,1): 
            for u in(-1,1): m.box((s*(w/2),t+u*2.6,H/2-2),(2.4,2.0,H+4),q)
            for z in np.arange(4,H,9): m.tube((s*w/2,t-2.6,z),(s*w/2,t+2.6,min(H,z+9)),.3,q,4); m.tube((s*w/2,t+2.6,z),(s*w/2,t-2.6,min(H,z+9)),.3,q,4)
            m.ball((s*w/2,t,H+1.5),(2,2,2.4),q); m.box((s*w/2,t,1),(9,14,9),gran)
        for z0,z1 in((dk_+10,(H+dk_)/2+4),((H+dk_)/2+4,H-3)):
            for y in(-2.6,2.6): m.tube((-w/2,t+y,z0),(w/2,t+y,z1),.8,q,6); m.tube((w/2,t+y,z0),(-w/2,t+y,z1),.8,q,6); m.box((0,t+y,z1),(w,1.2,2.6),q)
    return fn
for n,key,span,side,tow,deck,wid,fn,col,land,mw,tr,st in(('LM_brooklyn','Brooklyn Bridge',486,284,84,40,26,gothic,'#8d8371',850,0,3,True),('LM_manhattan','Manhattan Bridge',448,221,102,41,36,steel('#4c6f93'),'#4c6f93',880,0,8,False),('LM_williamsburg','Williamsburg Bridge',488,180,94,41,36,steel('#8b8f91'),'#8b8f91',900,0,12,False),('LM_gwb','George Washington Bridge Upper Level',1067,190,184,65,36,steel('#9aa2a6'),'#9aa2a6',880,0,9,False)):
    c,d=place(key); w=max(br[key]['water'][:1] if n!='LM_gwb' else br[key]['water'],key=lambda t:t[1]-t[0]); suspension(n,c+d*((w[0]+w[1])/2),d,span,side,tow,deck,wid,fn,col,land,truss=tr,stays=st,ends=(44,50) if n=='LM_gwb' else (6,6))
# Queensboro cantilever
c,d=place('Queensboro Bridge'); m=M(); q=mat('qb','#a39a88',.55,.3); P=[-383,-23,169,469]; w=15; dk_=40
def top(y):
    if y<P[0]-140 or y>P[3]+140: return dk_+8
    v=min(abs(y-p) for p in P); return dk_+9+46*max(0,1-v/115)**1.6
Y=np.arange(-860,1000,15.)
def dd(y): return dk_ if P[0]-120<y<P[3]+120 else max(5,dk_-(min(abs(y-P[0]+0),abs(y-P[3]))-120)*.075)
for a,b in zip(Y,Y[1:]):
    za,zb=dd(a),dd(b); m.quad([(-w,a,za),(w,a,za),(w,b,zb),(-w,b,zb)],mat('asph','#4a4a4c',.9)); m.quad([(-w,b,zb-1),(w,b,zb-1),(w,a,za-1),(-w,a,za-1)],q)
    if P[0]-140<a<P[3]+140:
        for s in(-w,w): 
            m.tube((s,a,top(a)),(s,b,top(b)),.7,q,5,cap=False); m.tube((s,a,za-1),(s,b,zb-1),.7,q,5,cap=False); m.tube((s,a,za),(s,a,top(a)),.4,q,4,cap=False); m.tube((s,a,za),(s,b,top(b)),.35,q,4,cap=False); m.tube((s,a,top(a)),(s,b,zb),.35,q,4,cap=False)
        if int(a/15)%2==0: m.tube((-w,a,top(a)),(w,a,top(a)),.4,q,4)
    elif int(a/15)%3==0: m.box((0,a,za/2-1),(24,3,za-1),gran)
for p in P:
    for s in(-w,w): m.box((s,p,48),(3,3.4,98),q); m.lathe([(1.6,97),(1.2,100),(.5,101),(.1,106)],(s,p,0),q,8); m.box((s,p,17),(8,12,36),gran)
    m.box((0,p,90),(2*w,2,3),q); m.box((0,p,62),(2*w,2,3),q)
m.obj('LM_queensboro',(c.x,c.y,0),math.atan2(-d.x,d.y))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/nyc/out/landmarks.blend'); export('/home/user/nyc/game/assets/landmarks.glb')
for o in bpy.data.objects: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[round(x) for x in o.dimensions],[round(x) for x in o.location])
