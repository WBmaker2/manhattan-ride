"""Bike, rider, vehicles, street furniture, trees. Blender +Y is forward."""
import sys; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
import random
reset(); random.seed(4)
V=Vector
black=mat('rubber','#141414',.85); steel=mat('steel','#c4c8cb',.28,1); dark=mat('darkmetal','#22252a',.45,.6); paint=mat('TINT','#ffffff',.28,.15); lampw=mat('HEADLIGHT','#fff4dc',.2,0,1.5); lampr=mat('TAILLIGHT','#c01410',.3,0,1.2); glass=mat('GLASS','#0c1217',.06,.2); plast=mat('plastic','#2d3033',.6); chrome=mat('chrome','#dfe3e6',.12,1); white=mat('white','#e9e8e4',.5)
galv=mat('galv','#8d9291',.5,.7); green=mat('nycgreen','#1f3b2d',.55,.2); wood=mat('wood','#7a5636',.75); conc=mat('conc','#9b968c',.9); yellow=mat('yellow','#e9b21a',.45); red=mat('red','#a8201a',.5); blue=mat('blue','#1d3f86',.45)
# ================= bicycle (wheel r .34, wheelbase 1.0; origin = ground between wheels)
RW=.34; YF,YR=.51,-.49
fr=mat('frame','#c43a22',.25,.3)
BB=V((0,-.06,.28)); ST=V((0,-.2,.80)); HT=V((0,.33,.86)); HB=V((0,.375,.73)); RA=V((0,YR,RW)); FA=V((0,YF,RW))
b=M(); t=b.tube
t(BB,ST,.0165,fr,14); t(BB,HB,.021,fr,14); t(ST+V((0,.012,-.05)),HT+V((0,.012,-.04)),.0165,fr,14); t(HB,HT,.022,fr,14)
for s in(-1,1):
    o=V((s*.062,0,0)); t(BB+V((s*.03,0,0)),RA+o,.0095,fr,10); t(ST+V((s*.016,0,-.06)),RA+o,.0085,fr,10); b.box(RA+o,(.008,.05,.06),dark,bev=.002)
b.lathe([(.024,-.04),(.024,.04)],BB,dark,14,'X'); t(ST,ST+V((0,-.05,.15)),.0135,dark,12); 
sp=ST+V((0,-.055,.17)); b.loft([((0,sp.y-.02,sp.z-.02),.05,.11),((0,sp.y-.01,sp.z+.005),.074,.135),((0,sp.y,sp.z+.03),.066,.132),((0,sp.y,sp.z+.042),.04,.10)],black,18); b.ball((0,sp.y+.12,sp.z+.012),(.022,.075,.018),black,12,8)
b.torus(RA,.348,.0055,dark,20,6,arc=2.0,start=.6) ; b.box((0,YR-.02,.72),(.13,.3,.012),dark,bev=.004)
for s in(-1,1): t((s*.05,YR+.02,.72),RA+V((s*.07,0,0)),.005,dark)
b.box((0,YR-.19,.70),(.07,.03,.05),lampr,bev=.008)
t((0,.045,.49),(0,.165,.615),.034,white,16); t((0,.165,.615),(0,.183,.634),.02,dark,12)
# chain
for s in(1,): 
    x=.045; t((x,BB.y,BB.z+.095),(x,RA.y,RA.z+.045),.005,dark,6); t((x,BB.y,BB.z-.095),(x,RA.y,RA.z-.045),.005,dark,6)
b.obj('bike_frame')
s=M(); t=s.tube; ax=(HT-HB).normalized(); cr=HB-ax*.03
s.box(cr,(.11,.045,.04),fr,bev=.012)
for k in(-1,1): t(cr+V((k*.05,0,0)),FA+V((k*.055,0,0)),.013,fr,12,r2=.009)
stem=HT+ax*.05; t(HT,stem,.017,dark,12); h=stem+V((0,.07,.015)); t(stem,h,.015,dark,12)
s.path([h+V((-.33,-.075,.03)),h+V((-.2,-.03,.022)),h+V((-.06,0,0)),h+V((.06,0,0)),h+V((.2,-.03,.022)),h+V((.33,-.075,.03))],.012,dark,12)
for k in(-1,1):
    t(h+V((k*.23,-.041,.0245)),h+V((k*.335,-.077,.031)),.0165,black,12); s.path([h+V((k*.21,-.03,.02)),h+V((k*.22,.03,-.0)),h+V((k*.31,.0,-.01))],.005,steel,8)
s.lathe([(.028,0),(.028,.01),(.02,.022),(.0,.026)],h+V((-.12,-.01,.012)),steel,14); s.box(h+V((0,.055,-.01)),(.05,.05,.045),dark,bev=.01); s.lathe([(.019,0),(.0,.004)],h+V((0,.081,-.01)),lampw,14,'Y')
s.box(h+V((0,-.02,.03)),(.065,.11,.012),black,bev=.004); s.quad([tuple(h+V(p)) for p in((-.028,-.068,.0365),(.028,-.068,.0365),(.028,.028,.0365),(-.028,.028,.0365))],mat('SCREEN','#0f2f3f',.2,0,.6),[(0,0),(1,0),(1,1),(0,1)])
s.torus(FA,.352,.006,dark,16,6,arc=1.5,start=.3)
s.obj('bike_steer')
def wheel(name,rear):
    w=M(); w.torus((0,0,0),RW-.018,.0185,black,56,10); w.torus((0,0,0),RW-.043,.011,dark,48,8,sx=1.1); w.lathe([(.012,-.05),(.022,-.03),(.014,-.015),(.014,.015),(.022,.03),(.012,.05)],(0,0,0),steel,12,'X')
    for i in range(28):
        a=2*math.pi*i/28; o=(i%4-1.5)*.12; k=1 if i%2 else -1; w.tube((k*.028,.02*math.cos(a+o),.02*math.sin(a+o)),(0,(RW-.05)*math.cos(a),(RW-.05)*math.sin(a)),.0013,steel,4,cap=False)
    w.torus((-.045,0,0),.075,.004,steel,24,4)
    if rear:
        for q in range(5): w.lathe([(.022,.034+q*.0045),(.05-q*.006,.034+q*.0045),(.05-q*.006,.0365+q*.0045),(.022,.0365+q*.0045)],(0,0,0),steel,20,'X')
    w.obj(name)
wheel('bike_wheelF',0); wheel('bike_wheelR',1)
c=M(); c.torus((.045,0,0),.09,.006,steel,32,6); 
for i in range(5): a=i*2*math.pi/5; c.tube((.045,0,0),(.045,.088*math.cos(a),.088*math.sin(a)),.007,dark,8)
for k in(-1,1): c.tube((k*.05,0,0),(k*.075,0,-k*.17),.012,dark,10,r2=.009); c.lathe([(.016,-.01),(.016,.01)],(k*.052,0,0),dark,12,'X')
c.obj('bike_crank')
p=M(); p.box((0,0,0),(.09,.075,.018),dark,bev=.005); p.obj('bike_pedal')
# ================= rider parts (each part hangs along -Z from its joint)
skin=mat('SKIN','#b98363',.55); shirt=mat('SHIRT','#2f6f8f',.8); pants=mat('PANTS','#2a2f3a',.85); shoe=mat('SHOE','#e6e3dc',.6); helm=mat('HELMET','#f1efe9',.3); bag=mat('BAG','#c98a2b',.8); hair=mat('HAIR','#2a1a12',.8)
def limb(name,L,prof,m,sq=1,extra=None):
    o=M(); o.loft([((0,y,-z*L),rx,ry) for z,rx,ry,y in prof],m,14)
    if extra: extra(o)
    o.obj(name)
limb('r_thigh',.44,[(-.09,.05,.06,0),(-.05,.085,.092,-.005),(.05,.092,.10,-.005),(.3,.085,.09,.004),(.6,.07,.074,.006),(.85,.061,.063,.004),(1.0,.058,.06,.004),(1.06,.04,.045,.002)],pants)
def sock(o): o.loft([((0,-.004,-.345),.04,.044),((0,0,-.40),.037,.04),((0,0,-.435),.04,.044)],white,12)
limb('r_shin',.44,[(-.06,.035,.04,0),(-.02,.056,.06,0),(.1,.056,.062,-.006),(.28,.054,.063,-.014),(.55,.045,.05,-.006),(.78,.041,.044,0)],pants,extra=sock)
f=M(); f.loft([((0,.045,-.075),.046,.142),((0,.045,-.055),.05,.146),((0,.035,-.03),.047,.128),((0,.005,0),.042,.082),((0,-.018,.03),.038,.052),((0,-.02,.045),.036,.046)],shoe,18); f.loft([((0,.045,-.088),.044,.138),((0,.045,-.072),.048,.144)],black,18); f.obj('r_foot')
limb('r_uarm',.29,[(-.12,.03,.034,0),(-.05,.054,.058,0),(.08,.056,.058,0),(.5,.048,.05,0),(.8,.045,.047,0),(.84,.036,.038,0),(1.05,.034,.036,0)],shirt)
def hand(o): o.ball((0,.012,-.285),(.026,.044,.046),skin,12,8); o.ball((.0,.03,-.312),(.03,.034,.026),skin,10,6)
limb('r_farm',.26,[(-.04,.03,.032,0),(.05,.037,.039,0),(.3,.037,.038,0),(.7,.028,.029,0),(1.0,.023,.026,0)],skin,extra=hand)
# torso: hip joint at origin, spine along +Z, .50 long to shoulders; +Y chest
o=M(); o.loft([((0,-.01,-.1),.10,.09),((0,-.012,-.05),.15,.125),((0,-.01,.02),.162,.128),((0,0,.06),.155,.115)],pants,20); o.loft([((0,0,.03),.158,.119),((0,.002,.14),.146,.108),((0,.006,.25),.158,.115),((0,.008,.36),.176,.122),((0,0,.45),.172,.108),((0,-.008,.50),.125,.085),((0,-.01,.535),.068,.066),((0,-.008,.55),.055,.056)],shirt,22)
for s in(-1,1): o.ball((s*.172,-.002,.455),(.058,.06,.062),shirt,14,10)
o.loft([((0,-.006,.53),.05,.052),((0,.01,.62),.047,.05)],skin,14)
# backpack
o.loft([((0,-.165,.06),.12,.05),((0,-.18,.1),.135,.07),((0,-.185,.28),.135,.075),((0,-.17,.42),.115,.06),((0,-.16,.455),.07,.03)],bag,18,sq=.7); o.box((0,-.25,.17),(.19,.05,.15),bag,bev=.02); o.box((0,-.262,.34),(.06,.02,.025),lampr,bev=.005)
for s in(-1,1): o.path([V((s*.1,-.12,.46)),V((s*.105,.0,.545-.03)),V((s*.105,.1,.45)),V((s*.12,.128,.33)),V((s*.15,.06,.18)),V((s*.13,-.12,.12))],.014,plast,8)
o.obj('r_torso')
h=M(); h.loft([((0,.028,-.115),.026,.03),((0,.03,-.10),.045,.052),((0,.015,-.055),.066,.082),((0,.004,0),.076,.095),((0,-.002,.05),.076,.097),((0,-.006,.09),.06,.08),((0,-.008,.115),.03,.04)],skin,20); h.ball((0,.103,-.018),(.012,.02,.02),skin,8,6)
for s in(-1,1): h.ball((s*.077,-.005,-.012),(.01,.018,.028),skin,8,6); h.ball((s*.03,.086,.012),(.026,.016,.017),glass,10,6); h.tube((s*.05,.08,.014),(s*.078,.0,.012),.003,dark,6); h.path([V((s*.076,.03,.03)),V((s*.066,.03,-.05)),V((s*.03,.035,-.112)),V((0,.04,-.118))],.0045,black,6)
h.loft([((0,-.05,-.06),.055,.05),((0,-.035,.0),.079,.075),((0,-.02,.05),.08,.09)],hair,16)
h.loft([((0,-.012,.028),.097,.128),((0,-.012,.055),.1,.134),((0,-.014,.09),.092,.124),((0,-.018,.125),.07,.098),((0,-.02,.148),.034,.05)],helm,24)
for k in(-2,-1,0,1,2): h.box((k*.032,-.012,.137-abs(k)*.0105),(.013,.155-abs(k)*.022,.03),black,bev=.004)
h.box((0,.118,.05),(.12,.05,.008),black,bev=.003); h.obj('r_head')
# ================= pedestrians
def ped(name,kind):
    """A walker in rest pose, 1.76 m. kind: m shirt+backpack, w skirt, c long coat, h hoodie+cap, s summer dress, b suit+briefcase."""
    fem=kind in 'ws'; k=.955 if fem else 1.0; bt=M(); tee=mat('pedshirt','#e8e6df',.8); lip=mat('lip','#8a3b35',.6); eye=mat('eye','#17130f',.4); metalb=mat('buckle','#b99b56',.35,.8)
    L=lambda P,m,n=14,**q: bt.loft([((x,y,z*k),a,b) for (x,y,z),a,b in P],m,n,**q)
    # hips and legs block
    if kind in 'mhb': L([((0,-.005,.80),.125,.10),((0,-.01,.88),.158,.122),((0,-.005,.97),.150,.112),((0,0,1.02),.142,.102)],pants)
    if kind=='w': L([((0,0,.53),.178,.135),((0,0,.70),.176,.135),((0,-.005,.88),.168,.128),((0,0,1.01),.128,.094)],pants)
    if kind=='s': L([((0,0,.46),.235,.185),((0,0,.60),.205,.160),((0,-.005,.86),.166,.126),((0,0,1.03),.122,.092)],shirt)
    if kind=='c': L([((0,0,.52),.190,.150),((0,0,.75),.180,.138),((0,-.005,.92),.170,.128),((0,0,1.06),.156,.114)],shirt)
    # trunk
    if fem: L([((0,0,1.0),.127,.094),((0,.004,1.10),.122,.092),((0,.014,1.24),.150,.118),((0,.010,1.34),.152,.108),((0,-.004,1.425),.150,.078),((0,-.008,1.465),.075,.058),((0,-.008,1.49),.050,.048)],shirt,16)
    else: L([((0,0,.98 if kind!='c' else 1.05),.156,.114),((0,.002,1.10),.158,.112),((0,.010,1.25),.180,.122),((0,.006,1.36),.186,.112),((0,-.004,1.435),.172,.082),((0,-.010,1.475),.085,.062),((0,-.008,1.495),.056,.052)],shirt,16)
    if kind in 'cb': 
        bt.quad([(-.036,.118,1.04),(.036,.118,1.04),(.052,.112,1.44),(-.052,.112,1.44)],tee); 
        for s in(-1,1): bt.quad([(s*.018,.122,1.12),(s*.075,.121,1.36),(s*.085,.088,1.47),(s*.045,.098,1.47)],shirt)
        if kind=='b': bt.box((0,.119,1.29),(.034,.012,.27),bag); 
    if kind=='c': 
        bt.torus((0,-.004,1.475),.078,.032,bag,14,7,axis='Z'); bt.box((.045,.092,1.36),(.075,.035,.21),bag,bev=.01); bt.torus((0,0,1.05),.153,.014,black,16,4,axis='Z')
    if kind=='h': bt.loft([((0,-.095,1.40),.085,.055),((0,-.105,1.46),.105,.06),((0,-.085,1.515),.07,.05)],shirt,12); bt.box((0,.122,1.10),(.20,.02,.13),shirt,bev=.008)
    if kind=='m': bt.torus((0,0,1.0),.147,.012,black,14,4,axis='Z')
    # neck, head, face
    z=(0 if not fem else -.075); A=lambda P,m,n=14,**q: bt.loft([((x,y,zz+z),a,b) for (x,y,zz),a,b in P],m,n,**q)
    A([((0,-.012,1.45),.052,.054),((0,-.004,1.545),.047,.052)],skin,12)
    A([((0,.026,1.522),.022,.026),((0,.026,1.535),.040,.046),((0,.015,1.575),.060,.074),((0,.004,1.635),.071,.090),((0,-.002,1.69),.073,.094),((0,-.006,1.735),.060,.080),((0,-.008,1.762),.030,.042)],skin,16)
    bt.ball((0,.098,1.612+z),(.011,.019,.019),skin,6,5); bt.box((0,.087,1.575+z),(.036,.008,.009),lip)
    for s in(-1,1): bt.ball((s*.029,.083,1.642+z),(.0115,.009,.0075),eye,6,4); bt.box((s*.030,.088,1.661+z),(.028,.008,.006),hair); bt.ball((s*.074,-.004,1.622+z),(.010,.017,.026),skin,6,5)
    # hair and hats
    if fem:
        A([((0,-.030,1.46 if kind=='w' else 1.60),.070,.040),((0,-.036,1.56 if kind=='w' else 1.63),.080,.062),((0,-.022,1.66),.082,.088),((0,-.012,1.72),.080,.098),((0,-.010,1.765),.056,.070),((0,-.012,1.785),.020,.028)],hair,16)
        if kind=='s': bt.ball((0,-.10,1.70+z),(.048,.046,.046),hair,10,7)
        for s in(-1,1): A([((s*.068,.030,1.60 if kind=='w' else 1.66),.012,.022),((s*.066,.034,1.71),.020,.040)],hair,8)
    else:
        A([((0,-.036,1.60),.062,.046),((0,-.026,1.655),.076,.076),((0,-.012,1.71),.079,.096),((0,-.008,1.760),.060,.078),((0,-.010,1.785),.024,.034)],hair,16)
    if kind=='h': A([((0,-.010,1.700),.083,.101),((0,-.010,1.745),.080,.098),((0,-.012,1.785),.055,.068),((0,-.012,1.80),.012,.016)],bag,16); bt.box((0,.118,1.705),(.135,.11,.012),bag,bev=.005)
    if kind=='h': 
        for s in(-1,1): bt.ball((s*.086,-.004,1.63),(.014,.030,.034),black,8,6)
    # bags
    if kind=='m':
        bt.loft([((0,-.155,1.0),.10,.045),((0,-.175,1.04),.128,.066),((0,-.18,1.22),.13,.072),((0,-.155,1.40),.10,.045)],bag,12,sq=.7)
        for s in(-1,1): bt.path([V((s*.09,-.10,1.43)),V((s*.095,.02,1.468)),V((s*.10,.112,1.36)),V((s*.13,.085,1.18)),V((s*.13,-.10,1.08))],.012,bag,5)
    if kind=='w': 
        bt.box((.195,-.01,.90),(.075,.25,.19),bag,bev=.018); bt.path([V((.185,.08,.99)),V((.14,.095,1.20)),V((.09,.05,1.40)),V((.10,-.06,1.39)),V((.18,-.09,.99))],.009,bag,5)
    if kind=='s': bt.box((-.20,-.02,.86),(.05,.20,.26),bag,bev=.012); bt.path([V((-.20,.05,.98)),V((-.175,.02,1.20)),V((-.13,0,1.42)),V((-.18,-.06,1.2)),V((-.20,-.08,.98))],.008,bag,5)
    bt.obj(name+'_body')
    for s,n in((-1,'L'),(1,'R')):
        l=M(); tm=pants if not fem else skin; x=s*.082
        if fem: l.loft([((x,0,.86),.078,.088),((x,.004,.62),.062,.070),((x,.004,.46),.046,.052),((x,-.012,.33),.048,.056),((x,-.006,.16),.032,.036),((x,-.004,.08),.028,.032)],tm,12)
        else: l.loft([((x,0,.89),.084,.096),((x,.004,.66),.072,.082),((x,.006,.47),.058,.066),((x,-.006,.30),.055,.063),((x,-.002,.12),.050,.058),((x,-.004,.075),.051,.062)],tm,12)
        sh=shoe if kind in 'mhb' else black; l.loft([((x,.045,.0),.044,.128),((x,.045,.022),.046,.132)],white if kind in 'mh' else black,12); l.loft([((x,.045,.02),.043,.126),((x,.040,.055),.040,.112),((x,.005,.085),.038,.060),((x,-.008,.115),.036,.044)],sh,12); l.obj(f'{name}_leg{n}')
        a=M(); q=k; sl=skin if kind=='s' else shirt; ax=s*(.176 if not fem else .150)
        a.ball((ax,-.004,1.405*q),(.050,.052,.054),shirt,10,7); a.loft([((ax,-.004,1.415*q),.046,.049),((ax+s*.018,-.006,1.28*q),.045,.048),((ax+s*.030,-.012,1.14*q),.038,.041)],sl,10)
        a.loft([((ax+s*.030,-.012,1.15*q),.038,.041),((ax+s*.032,.022,1.02*q),.035,.037),((ax+s*.030,.056,.905*q),.030,.032)],sl,10); a.ball((ax+s*.030,.072,.852*q),(.021,.036,.048),skin,8,6); a.ball((ax+s*.012,.094,.866*q),(.012,.016,.028),skin,6,5)
        if kind=='b' and s>0: a.box((ax+s*.03,.07,.68),(.075,.36,.25),bag,bev=.012); a.box((ax+s*.03,.07,.825),(.02,.11,.02),black)
        a.obj(f'{name}_arm{n}')
for q,kd in(('pedM','m'),('pedW','w'),('pedC','c'),('pedH','h'),('pedS','s'),('pedB','b')): ped(q,kd)
d=M(); d.tube((0,0,-.55),(0,0,.36),.010,steel,6); d.tube((0,0,-.62),(0,0,-.55),.016,black,6)
for q in range(8):
    a0,a1=q*math.pi/4,(q+1)*math.pi/4; p=lambda r,a,z:(r*math.cos(a),r*math.sin(a),z); d.quad([p(.02,a0,.36),p(.02,a1,.36),p(.36,a1,.27),p(.36,a0,.27)],paint); d.quad([p(.36,a0,.27),p(.36,a1,.27),p(.60,a1,.10),p(.60,a0,.10)],paint)
d.obj('umbrella')
# ================= vehicles
def lerp(a,b,t): return a+(b-a)*t
def car(name,L,W,keys,wr,wy,paintm=paint,taxi=False,cab=(0,0),win=(),seams=(),back=None,trunk=None,roofrail=False):
    """keys: (y, zbottom, zbelt, zroof, halfwidth, roofhalf) front -> back; cab: index range where the roof rises above the belt.
    seams: y of the door gaps; back: (lamp z, lamp half width, lamp height, lamp x) on the tail; trunk: (z0,z1,halfwidth) lid outline."""
    from mathutils.bvhtree import BVHTree
    B=M(); rows=8; st=keys
    def sec(k):
        y,z0,zb,zr,w,rw=k; up=zr>zb+.02
        m=z0+(zb-z0)*.45
        return [V((w*.9,y,z0)),V((w*.985,y,z0+.1)),V((w,y,m)),V((w*.975,y,zb-.06)),V((w*.945,y,zb)),V((rw,y,zr-.05)) if up else V((w*.8,y,zb+.018)),V((rw*.86,y,zr)) if up else V((w*.45,y,zb+.035)),V((0,y,zr+.025)) if up else V((0,y,zb+.042))]
    S=[sec(k) for k in st]; bm=B.bm; ends={}
    for sgn in(1,-1):
        vs=[[bm.verts.new((p.x*sgn,p.y,p.z)) for p in s] for s in S]; ends[sgn]=vs
        for i in range(len(S)-1):
            for r in range(rows-1):
                g=False; A=st[i];C=st[i+1]; ua=A[3]>A[2]+.02;ub=C[3]>C[2]+.02
                if r==4 and ua and ub and i in win: g=True
                if r in(4,5,6) and ua!=ub: g=True
                q=[vs[i][r],vs[i+1][r],vs[i+1][r+1],vs[i][r+1]]
                if sgn<0: q=q[::-1]
                try: f=bm.faces.new(q)
                except ValueError: continue
                f.material_index=B.mi(glass if g else paintm); f.smooth=True
                if (ua!=ub) and r==4 : f.material_index=B.mi(dark)
        for r in range(1): # flat floor
            for i in range(len(S)-1): pass
    for e in(0,len(S)-1): # nose and tail as rows of quads, so that they round off evenly
        for r in range(rows-1):
            q=[ends[1][e][r],ends[1][e][r+1],ends[-1][e][r+1],ends[-1][e][r]]
            f=bm.faces.new(q if r<rows-2 else q); f.material_index=B.mi(paintm); f.smooth=True
    for i in range(len(S)-1):
        f=bm.faces.new([ends[1][i][0],ends[-1][i][0],ends[-1][i+1][0],ends[1][i+1][0]]); f.material_index=B.mi(dark)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0005); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    o=B.obj(name)
    mo=o.modifiers.new('ss','SUBSURF'); mo.levels=1; mo.render_levels=1
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T=BVHTree.FromObject(o,dg)
    hit=lambda a,n:(T.ray_cast(V(a),V(n))[0])
    for y in wy:
        for s in(-1,1):
            c=M(); c.lathe([(0,-.17),(wr*1.15,-.17),(wr*1.15,.25),(0,.25)] if s>0 else [(0,-.25),(wr*1.15,-.25),(wr*1.15,.17),(0,.17)],(s*(W/2-.08),y,wr),dark,24,'X',False); bmesh.ops.recalc_face_normals(c.bm,faces=c.bm.faces[:]); co=c.obj('cut'); d=o.modifiers.new('b','BOOLEAN'); d.object=co; d.operation='DIFFERENCE'; d.solver='EXACT'; d.material_mode='TRANSFER' if hasattr(d,'material_mode') else 'INDEX'
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for x in [x for x in bpy.data.objects if x.name.startswith('cut')]: bpy.data.objects.remove(x)
    d=M(); yf=st[0][0]; yb=st[-1][0]; hw=st[1][4]; zf=st[1][2]; far=9
    def tail(x,z,e=.012): h=hit((x,-far,z),(0,1,0)); return V((x,(h.y if h else yb)-e,z))
    def nose(x,z,e=.012): h=hit((x,far,z),(0,-1,0)); return V((x,(h.y if h else yf)+e,z))
    def patch(fn,x0,x1,z0,z1,m,n=5,e=.014): # a panel that lies on the curved nose or tail
        k=2
        for i in range(n):
            for j in range(k):
                a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; u,v=z0+(z1-z0)*j/k,z0+(z1-z0)*(j+1)/k; P=[fn(a,u,e),fn(b,u,e),fn(b,v,e),fn(a,v,e)]
                N=(P[1]-P[0]).cross(P[2]-P[0]); d.quad([tuple(q) for q in (P if (N.y<0)==(fn is tail) else P[::-1])],m)
    line=lambda P,r=.0055:[d.tube(P[i],P[i+1],r,black,4,cap=False) for i in range(len(P)-1) if P[i] and P[i+1]]
    for y in wy:
        for s in(-1,1):
            x=s*(W/2-.12); d.lathe([(0,-.09),(wr*.6,-.1),(wr*.68,-.11),(wr*.92,-.11),(wr,-.07),(wr,.07),(wr*.92,.11),(wr*.68,.11),(wr*.62,.08),(0,.05)],(x,y,wr),black,22,'X')
            d.lathe([(wr*.68,s*.085),(wr*.64,s*.1),(wr*.60,s*.075),(wr*.58,s*.02)],(x,y,wr),steel,22,'X'); d.lathe([(wr*.17,s*.085),(wr*.12,s*.095),(0,s*.095)],(x,y,wr),steel,12,'X'); d.lathe([(wr*.6,s*.03),(0,s*.03)],(x,y,wr),dark,18,'X')
            for q in range(5): a=q*2*math.pi/5; d.box((x+s*.075,y-math.sin(a)*wr*.37,wr+math.cos(a)*wr*.37),(.022,wr*.15,wr*.56),steel,rot=Matrix.Rotation(a,3,'X'),bev=.004)
    for s in(-1,1): # sills, door gaps, handles, mirrors
        side=lambda y,z:(lambda h:h and V((h.x+s*.001,y,z)))(hit((s*3,y,z),(-s,0,0)))
        zb=st[cab[0]][2]
        for y in seams: line([side(y,z) for z in [.34+q*(zb-.36)/6 for q in range(7)]])
        if len(seams)>1: line([side(seams[0]+(seams[-1]-seams[0])*q/8,.34) for q in range(9)])
        for y in cab[2:]: 
            h=side(y,zb-.15); 
            if h: d.box(h+V((s*.012,0,0)),(.03,.19,.026),paintm if not taxi else dark,bev=.008)
        d.box((s*(W/2-.045),(wy[0]+wy[1])/2,.25),(.07,wy[0]-wy[1]-2.35*wr,.1),dark,bev=.02)
        ym=st[cab[0]][0]-.3; d.box((s*(W/2+.075),ym,zb+.09),(.19,.1,.13),paintm if not taxi else dark,bev=.035); d.box((s*(W/2-.03),ym+.02,zb+.05),(.12,.05,.03),dark); d.box((s*(W/2+.075),ym-.052,zb+.09),(.155,.006,.1),glass)
        if roofrail: d.path([V((s*st[cab[0]+1][5]*.86,st[cab[0]+1][0]-.1,st[cab[0]+1][3]+.02)),V((s*st[cab[0]+1][5]*.88,st[cab[0]+1][0]-.3,st[cab[0]+1][3]+.055)),V((s*st[cab[1]][5]*.88,st[cab[1]][0]+.2,st[cab[1]][3]+.05)),V((s*st[cab[1]][5]*.86,st[cab[1]][0]+.02,st[cab[1]][3]+.01))],.017,dark,6)
    lz,lw,lh,lx=back
    for s in(-1,1):
        patch(tail,s*(lx-lw),s*(lx+lw),lz-lh,lz+lh,lampr); patch(tail,s*(lx-lw),s*(lx-lw*.45),lz-lh*.45,lz+lh*.2,lampw,2,.02); patch(tail,s*(hw*.55),s*(hw*.85),.44,.475,lampr,3)
        patch(nose,s*hw*.42,s*hw*.93,zf*.80-.055,zf*.80+.05,lampw,6); patch(nose,s*hw*.55,s*hw*.86,.36,.42,dark,3)
    patch(nose,-hw*.40,hw*.40,zf*.80-.10,zf*.80+.045,dark,6,.01); patch(nose,-hw*.62,hw*.62,.30,.46,dark,6,.01); patch(nose,-hw*.38,hw*.38,zf*.80-.03,zf*.80-.015,chrome,4,.018); d.ball(nose(0,zf*.80-.022,.02),(.055,.012,.04),chrome,10,6)
    patch(tail,-hw*.86,hw*.86,.27,.40,dark,8,.008)
    if trunk:
        z0,z1,x1=trunk; line([tail(-x1,z1,.001),tail(-x1,z0+.05,.001),tail(-x1+.06,z0,.001),tail(0,z0,.001),tail(x1-.06,z0,.001),tail(x1,z0+.05,.001),tail(x1,z1,.001)])
        pz=(z0+lz-lh)/2 if z0<lz-lh-.12 else z0-.1
        d.ball(tail(0,lz,.015),(.05,.012,.035),chrome,8,5)
    else: pz=.62
    pl=mat('plate','#d9d3b4',.5); pz=max(pz,.52); P=tail(0,pz,.03); d.box(P,(.31,.018,.155),pl,bev=.004); d.box(P+V((0,.012,0)),(.40,.02,.2),dark,bev=.01); P=nose(0,.40,.03); d.box(P,(.31,.018,.155),pl,bev=.004)
    if taxi:
        z=max(k[3] for k in st); y=(st[cab[0]][0]+st[cab[1]][0])/2+.1; d.box((0,y,z+.11),(.55,.2,.16),mat('TAXISIGN','#fff2c0',.4,0,1.5),bev=.03); d.box((0,y,z+.03),(.7,.26,.04),dark,bev=.01)
    e=d.obj(name+'_d'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); e.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); return o
sed=[(2.36,.34,.60,.60,.70,.5),(2.30,.24,.70,.70,.82,.6),(1.95,.2,.79,.79,.90,.6),(1.4,.19,.88,.88,.915,.6),(.98,.19,.93,.93,.92,.6),(.22,.19,.95,1.39,.92,.60),(-.10,.19,.955,1.45,.92,.62),(-.17,.19,.955,1.453,.92,.62),(-.98,.2,.97,1.42,.92,.61),(-1.06,.2,.97,1.405,.92,.60),(-1.82,.22,1.01,1.01,.90,.6),(-2.20,.26,1.01,1.01,.86,.6),(-2.34,.32,.93,.93,.80,.55)]
car('car_sedan',4.7,1.84,sed,.335,(1.45,-1.40),win=(5,7,8),cab=(5,9,-.35,-1.2),seams=(.92,-.13,-1.12),back=(.80,.17,.065,.60),trunk=(.62,.98,.44))
suv=[(2.30,.38,.80,.80,.74,.5),(2.25,.27,.94,.94,.85,.6),(1.95,.23,1.02,1.02,.92,.6),(1.4,.22,1.07,1.07,.935,.6),(.98,.22,1.10,1.10,.94,.6),(.36,.22,1.12,1.58,.94,.66),(.05,.22,1.12,1.675,.94,.68),(-.10,.22,1.12,1.685,.94,.68),(-1.0,.23,1.14,1.69,.94,.68),(-1.08,.23,1.14,1.69,.94,.68),(-1.98,.25,1.16,1.655,.93,.67),(-2.26,.29,1.15,1.15,.90,.62),(-2.33,.36,1.02,1.02,.85,.6)]
car('car_suv',4.65,1.88,suv,.365,(1.42,-1.40),win=(5,7,9),cab=(5,10,-.35,-1.25),seams=(.95,-.09,-1.12),back=(.98,.10,.115,.74),trunk=(.56,1.1,.62),roofrail=True)
car('car_taxi',4.65,1.88,suv,.365,(1.42,-1.40),paintm=mat('taxi','#f2b40c',.32,.1),win=(5,7,9),cab=(5,10,-.35,-1.25),seams=(.95,-.09,-1.12),back=(.98,.10,.115,.74),trunk=(.56,1.1,.62),taxi=True)
van=[(2.78,.4,.86,.86,.82,.6),(2.70,.28,1.05,1.05,.92,.7),(2.3,.25,1.2,1.2,.97,.7),(2.0,.25,1.25,1.25,.98,.7),(1.35,.25,1.3,2.25,.99,.82),(1.0,.25,1.3,2.4,.99,.84),(.2,.25,1.3,2.45,.99,.85),(.12,.25,1.3,2.45,.99,.85),(-2.55,.27,1.3,2.45,.99,.85),(-2.72,.31,1.3,2.43,.975,.84),(-2.78,.36,1.3,2.38,.95,.82)]
car('car_van',5.6,1.98,van,.36,(1.85,-1.75),win=(4,5),cab=(4,8,.35),seams=(1.55,.16,-1.05),back=(1.12,.06,.20,.83))
_v=bpy.data.objects['car_van']; d=M()
for s in(-1,1): d.box((s*.38,-2.80,1.75),(.56,.015,.55),glass,bev=.004)
d.tube((0,-2.80,.5),(0,-2.80,2.25),.007,black,4); e=d.obj('vb'); bpy.ops.object.select_all(action='DESELECT'); _v.select_set(True); e.select_set(True); bpy.context.view_layer.objects.active=_v; bpy.ops.object.join()
# box truck
o=car('car_truck',2.4,2.1,[(3.4,.5,.95,.95,.88,.7),(3.32,.4,1.2,1.2,.98,.8),(2.95,.4,1.4,1.4,1.02,.8),(2.45,.4,1.45,2.3,1.03,.86),(2.1,.4,1.45,2.42,1.03,.88),(1.3,.4,1.45,2.42,1.03,.88),(1.2,.45,1.45,2.4,1.02,.87)],.45,(2.55,-1.9),win=(3,4),cab=(3,5,1.75),seams=(2.35,1.35),back=(.9,.08,.06,.7))
d=M(); d.box((0,-1.15,2.15),(2.35,4.5,2.5),white,bev=.04); d.box((0,-1.15,.75),(1.0,4.6,.25),dark); d.box((0,-3.42,2.1),(2.1,.03,2.25),mat('rolldoor','#c9c9c6',.5,.2)); 
for s in(-1,1): d.box((s*1.0,-3.42,.8),(.2,.05,.15),lampr); d.lathe([(0,-.1),(.4,-.11),(.45,-.07),(.45,.07),(.4,.11),(0,.09)],(s*.75,-1.9,.45),black,18,'X')
e=d.obj('tb'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); e.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
# city bus
d=M(); bw=mat('busblue','#1c4f9c',.35,.1); by=mat('busyellow','#f0b51e',.4)
d.box((0,0,1.72),(2.55,12,2.75),bw,bev=.12); d.box((0,0,3.15),(2.0,10,.2),white,bev=.05); 
for s in(-1,1):
    d.box((s*1.262,.4,2.05),(.05,10.4,1.05),glass,bev=.01); 
    for q in range(8): d.box((s*1.29,-4.6+q*1.42,2.05),(.02,.07,1.05),dark)
    d.box((s*1.27,-.2,1.12),(.03,11.2,.12),by); 
    for y in(3.7,-3.0): d.lathe([(0,-.12),(.44,-.13),(.5,-.08),(.5,.08),(.44,.13),(0,.11)],(s*1.13,y,.5),black,20,'X'); d.lathe([(.3,s*.1),(.26,s*.14),(0,s*.15)],(s*1.13,y,.5),steel,16,'X'); d.lathe([(0,-.05),(.6,-.05),(.6,.05),(0,.05)],(s*1.235,y,.55),dark,20,'X')
    d.box((s*1.0,6.0,.85),(.35,.08,.18),lampw,bev=.03); d.box((s*1.05,-6.0,1.2),(.2,.08,.4),lampr,bev=.03)
for y in(5.0,-.6): d.box((1.285,y,1.5),(.03,1.15,2.15),glass); d.box((1.3,y,1.5),(.02,.06,2.15),dark)
d.box((0,6.0,2.0),(2.2,.06,1.35),glass,bev=.02); d.box((0,6.01,2.88),(1.7,.06,.3),mat('BUSSIGN','#ffa31a',.4,0,2),bev=.01); d.box((0,-6.0,2.3),(1.9,.05,.8),glass); d.box((0,6.03,.55),(2.3,.12,.3),dark,bev=.04)
d.obj('car_bus')
# ================= street furniture
d=M(); d.lathe([(.2,0),(.2,.25),(.14,.45),(.1,.6),(.085,3),(.06,8.2)],(0,0,0),galv,12); P=[V((0,0,8)),V((0,-.5,8.75)),V((0,-1.4,9.05)),V((0,-2.3,9.05))]; d.path(P,.045,galv,8); d.box((0,-2.65,9.03),(.3,.85,.14),galv,bev=.04); d.box((0,-2.7,8.95),(.22,.6,.03),mat('STREETLAMP','#ffe2b0',.3,0,1)); d.obj('lamp')
d=M(); hy=mat('hyd','#2a2c2c',.5,.4); hc=mat('hydcap','#b9bcbb',.35,.8); d.lathe([(.17,0),(.17,.05),(.12,.07),(.12,.5),(.15,.52),(.15,.56),(.13,.6),(.1,.68),(.04,.73)],(0,0,0),hy,18); d.lathe([(.03,.72),(.03,.78),(0,.78)],(0,0,0),hc,6)
for s in(-1,1): d.lathe([(.065,s*.1),(.065,s*.18),(.05,s*.2),(0,s*.21)],(0,0,.42),hc,14,'X')
d.lathe([(.08,.1),(.08,.19),(0,.21)],(0,0,.36),hc,14,'Y'); d.obj('hydrant')
d=M()
for q in range(4): d.box((0,-.17+q*.125,.45),(1.8,.1,.04),wood,bev=.01)
for q in range(3): d.box((0,-.27-q*.03,.6+q*.13),(1.8,.035,.1),wood,bev=.01)
for s in(-.8,0,.8): d.box((s,0,.22),(.06,.42,.44),conc,bev=.015); d.box((s,-.26,.6),(.05,.05,.6),dark,rot=Matrix.Rotation(.2,3,'X'),bev=.01)
d.obj('bench')
d=M(); 
for q in range(24): a=q*2*math.pi/24; d.tube((.23*math.cos(a),.23*math.sin(a),.08),(.29*math.cos(a),.29*math.sin(a),.85),.009,green,5)
for z,r in((.08,.23),(.45,.26),(.85,.29)): d.torus((0,0,z),r,.016,green,24,6,axis='Z')
d.lathe([(.21,.06),(.26,.8),(0,.78)],(0,0,0),black,16); d.obj('bin')
d=M(); d.box((0,0,.72),(.52,.5,.85),blue,bev=.02); d.lathe([(.255,-.26),(.255,.26)],(0,0,1.14),blue,20,'X'); d.box((0,0,1.14),(.52,.5,.02),blue)
for s in(-1,1): 
    d.lathe([(0,s*.255),(.25,s*.26)],(0,0,1.14),blue,20,'X')
    for y in(-1,1): d.box((s*.21,y*.2,.15),(.07,.07,.3),blue)
d.box((0,.252,.95),(.4,.01,.16),white); d.obj('mailbox')
d=M(); gl=mat('clearglass','#9fb6bd',.05,.1)
for s in(-1.9,0,1.9): d.box((s,-.65,1.25),(.09,.09,2.5),steel,bev=.01)
d.box((0,-.05,2.55),(4.3,1.6,.12),dark,bev=.03); d.box((-1.9,.0,1.25),(.08,1.1,2.1),mat('AD','#d9d4c7',.4,0,.5)); d.box((.3,-.45,.48),(2.2,.4,.05),wood,bev=.01); d.box((0,-.66,.35),(3.8,.03,.05),steel); d.box((0,-.66,2.25),(3.8,.03,.05),steel); d.box((2.6,.4,1.4),(.06,.06,2.8),galv); d.box((2.6,.4,2.7),(.04,.4,.4),blue,bev=.01); d.obj('busstop')
d=M(); 
for q in range(9): d.box((-3.2+q*.8,0,.45),(.12,.3,.9),galv,bev=.03); 
d.box((0,0,.03),(7.4,.5,.05),dark); d.box((3.9,0,1.0),(.45,.25,2.0),dark,bev=.03)
cb=mat('sharebike','#1d5fae',.35,.2)
for q in range(8):
    if q in(3,6): continue
    x=-3.2+q*.8
    for y in(.4,1.5): d.torus((x,y,.33),.3,.03,black,18,6)
    d.path([V((x,.4,.33)),V((x,.85,.3)),V((x,1.05,.8))],.03,cb,8); d.tube((x,.85,.3),(x,1.5,.33),.025,cb,8); d.tube((x,.4,.33),(x,.55,.98),.028,cb,8); d.tube((x-.28,.53,1.02),(x+.28,.53,1.02),.018,black,6); d.box((x,1.06,.88),(.16,.26,.06),black,bev=.02); d.box((x,.25,.72),(.3,.28,.22),dark,bev=.03); d.box((x,1.5,.66),(.05,.5,.06),cb,bev=.02)
d.obj('bikeshare')
d=M()
for s in(-1,1):
    for q in range(13): d.tube((s*1.1,-2.2+q*.36,0),(s*1.1,-2.2+q*.36,1.0),.015,green,6)
    d.box((s*1.1,-.05,1.03),(.06,4.5,.06),green); d.box((s*1.1,-.05,.12),(.12,4.5,.24),conc)
    d.tube((s*1.1,2.2,0),(s*1.1,2.2,2.3),.05,green,10); d.ball((s*1.1,2.2,2.45),(.2,.2,.2),mat('GLOBE','#3fbf6a',.3,0,1.6),16,10)
d.box((0,-2.3,.55),(2.3,.06,1.1),green); d.box((0,2.2,2.05),(2.1,.08,.42),black,bev=.01)
for q in range(9): d.box((0,2.0-q*.3,-.08-q*.17),(2.1,.3,.17),conc)
d.quad([(-1.08,-2.2,.012),(1.08,-2.2,.012),(1.08,2.2,.012),(-1.08,2.2,.012)],mat('hole','#0a0a0a',1)); d.obj('subway')
# traffic signal: pole at origin, arm toward -Y? (arm along +X into the road)
d=M(); d.lathe([(.16,0),(.16,.3),(.1,.5),(.08,5.6)],(0,0,0),galv,12); d.path([V((0,0,5.3)),V((1.2,0,5.75)),V((5.2,0,5.9))],.05,galv,8)
sy=mat('sigyellow','#d9a514',.5)
def head(x,z,y=.0):
    d.box((x,y,z),(.34,.24,1.02),sy,bev=.03)
    for q,n in enumerate(('SIG_R','SIG_Y','SIG_G')):
        c=('#ff2a18','#ffb81a','#22e07a')[q]; d.lathe([(0,-.13),(.115,-.125)],(x,y,z+.32-q*.32),mat(n,c,.3,0,1),14,'Y'); d.torus((x,y-.17,z+.32-q*.32),.125,.012,dark,12,4,axis='Y',arc=math.pi)
head(5.1,5.4); head(2.6,5.35); d.box((.22,0,2.6),(.3,.22,.5),dark,bev=.02); d.box((.22,-.115,2.6),(.2,.01,.2),mat('WALK','#ffffff',.3,0,.8)); d.obj('signal')
d=M(); d.lathe([(.04,0),(.04,3.3)],(0,0,0),galv,8); d.obj('signpost')
# rooftop water tank
d=M(); wt=mat('tankwood','#6f5038',.85); d.lathe([(0,2.5),(1.75,2.5),(1.85,2.6),(1.7,6.1)],(0,0,0),wt,20,smooth=False); d.lathe([(1.95,6.05),(.12,7.5),(0,7.5)],(0,0,0),mat('tankroof','#4a4038',.8),20,smooth=False)
for z in(2.9,3.4,3.9,4.5,5.2): d.torus((0,0,z),1.83-.02*(z-2.6)*2,.025,dark,20,4,axis='Z')
for x in(-1.2,1.2):
    for y in(-1.2,1.2): d.box((x,y,1.25),(.16,.16,2.5),dark)
    d.tube((x,-1.2,.1),(x,1.2,2.4),.03,dark,5); d.tube((-1.2,x,.1),(1.2,x,2.4),.03,dark,5)
d.tube((0,0,0),(0,0,2.6),.12,dark,8); d.obj('watertank')
d=M(); d.box((0,0,.9),(2.6,1.9,1.5),galv,bev=.04); d.lathe([(.7,1.65),(.7,1.85),(.6,1.85),(.6,1.7),(0,1.7)],(0,0,0),dark,18); d.box((2.2,.2,.5),(1.4,1.2,.9),mat('duct','#a9adad',.5,.5),bev=.03); d.box((0,0,.08),(2.7,2,.16),dark); d.obj('hvac')
# fire escape: one storey (3 m), 3.2 wide, wall at y=0, sticks out +Y
d=M(); fe=mat('fireesc','#23211f',.65,.3); w,dp=3.3,1.05
d.box((0,dp/2,0),(w,dp,.05),fe)
for z in(.5,.95): 
    d.box((0,dp,z),(w,.03,.03),fe)
    for s in(-1,1): d.box((s*w/2,dp/2,z),(.03,dp,.03),fe)
for q in range(17): d.box((-w/2+q*w/16,dp,.48),(.016,.016,.95),fe)
for s in(-1,1):
    for q in range(1,5): d.box((s*w/2,q*dp/5,.48),(.016,.016,.95),fe)
    d.box((s*w/2,dp/2,-.35),(.03,dp*1.15,.04),fe,rot=Matrix.Rotation(.6,3,'X'))
a=V((-w/2+.5,.62,0)); bq=V((w/2-.7,.62,3.0))
for y in(-.25,.25): d.tube(a+V((0,y,0)),bq+V((0,y,0)),.03,fe,5)
for q in range(11): d.box(a.lerp(bq,(q+.5)/11),(.2,.5,.02),fe)
d.obj('fireescape')
# stoop
d=M(); bs=mat('brownstone','#6b4737',.85)
for q in range(8): d.box((0,.15+.29*(7-q)/1.0*1,.0875*(q+1)-0),(1.7,.3,.175*(q+1)),bs)
for s in(-1,1): d.box((s*.98,1.2,.75),(.25,2.5,.35),bs,rot=Matrix.Rotation(-.55,3,'X'),bev=.03); d.box((s*.98,2.4,.55),(.36,.36,1.1),bs,bev=.05)
ir=mat('iron','#151516',.5,.5)
for s in(-1,1):
    P=[V((s*.98,.12,2.25)),V((s*.98,.45,2.2)),V((s*.98,2.35,1.08+.35)),V((s*.98,2.52,1.32))]; d.path(P,.03,ir,6); d.tube((s*.98,2.42,1.05),(s*.98,2.42,1.42),.035,ir,6)
    for q in range(11): t=q/10; y=.3+t*2.0; d.tube((s*.98,y,1.72-.62*y/1.0*.62-.12),(s*.98,y,2.24-(y-.3)*.38),.011,ir,4)
d.box((0,.1,.7),(1.7,.24,1.4),bs); d.obj('stoop')
# street vendor cart
d=M(); d.box((0,0,.85),(2.2,1.0,.9),steel,bev=.03); d.box((0,0,1.33),(2.3,1.1,.06),steel,bev=.01)
for s in(-1,1): d.lathe([(0,-.05),(.24,-.05),(.24,.05),(0,.05)],(s*.7,.5,.24),black,16,'Y'); d.lathe([(0,-.05),(.24,-.05),(.24,.05),(0,.05)],(s*.7,-.5,.24),black,16,'Y')
d.tube((0,0,1.3),(0,0,2.5),.025,steel,8)
for q in range(8): 
    a0,a1=q*math.pi/4,(q+1)*math.pi/4; d.quad([(0,0,2.65),(1.6*math.cos(a0),1.6*math.sin(a0),2.2),(1.6*math.cos(a1),1.6*math.sin(a1),2.2)],blue if q%2 else yellow); d.quad([(0,0,2.64),(1.6*math.cos(a1),1.6*math.sin(a1),2.19),(1.6*math.cos(a0),1.6*math.sin(a0),2.19)],blue if q%2 else yellow)
d.box((0,.52,.9),(1.7,.01,.45),red); d.obj('cart')
# ================= trees
leaf=bpy.data.materials.new('LEAF'); bark=mat('bark','#5b5044',.95); MATS['l']=leaf
def tree(name,H0,H1,spread,n,seed,card):
    random.seed(seed); d=M(); tips=[]
    def grow(p,dr,L,r,lv):
        q=p; 
        for i in range(3 if lv<2 else 2):
            nd=(dr+V((random.uniform(-.18,.18),random.uniform(-.18,.18),.05))).normalized(); e=q+nd*L/3; r2=r*.8; d.tube(q,e,r,bark,8 if lv==0 else (6 if lv==1 else 4),r2=r2,cap=False); q,dr,r=e,nd,r2
            if lv>=1: tips.append(q)
        if lv<3:
            for k in range(4 if lv==0 else 3):
                a=random.uniform(0,6.28)+k*2.1; s=spread*random.uniform(.7,1.2); grow(q,(dr*.8+V((math.cos(a)*s,math.sin(a)*s,.25))).normalized(),L*random.uniform(.55,.72),r*.62,lv+1)
    d.tube((0,0,-.2),(0,0,.15),.24*H1/10,bark,10,r2=.17*H1/10,cap=False); grow(V((0,0,.1)),V((0,0,1)),H0,.155*H1/10,0)
    random.shuffle(tips); c=sum(tips,V())/len(tips)
    for i in range(n):
        p=tips[i%len(tips)]+V([random.gauss(0,.5) for _ in range(3)]); s=card*random.uniform(.75,1.25); R=Matrix.Rotation(random.uniform(0,6.28),3,'Z')@Matrix.Rotation(random.uniform(-.9,.9),3,'X')@Matrix.Rotation(random.uniform(0,6.28),3,'Y')
        d.quad([p+R@V((x*s/2,0,z*s/2)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))],leaf,[(0,0),(1,0),(1,1),(0,1)])
    d.obj(name)
tree('treeA',3.0,10,.75,620,3,1.6); tree('treeB',2.5,8,1.0,560,11,1.5); tree('treeC',2.1,6,.55,400,29,1.2)
# ================= far versions of small props, drawn beyond about 60 m
d=M(); fw,fd=3.3,1.05; d.box((0,fd/2,0),(fw,fd,.05),fe); d.box((0,fd,.95),(fw,.04,.04),fe); d.box((0,fd,.5),(fw,.03,.03),fe)
for s in(-1,1): d.box((s*fw/2,fd/2,.95),(.04,fd,.04),fe)
for q in range(5): d.box((-fw/2+q*fw/4,fd,.48),(.03,.03,.95),fe)
d.quad([(-1.15,.37,0),(-1.15,.87,0),(.95,.87,3.0),(.95,.37,3.0)],fe); d.obj('fireescape_lod')
d=M(); d.lathe([(1.8,2.5),(1.7,6.1)],(0,0,0),wt,9,smooth=False); d.lathe([(1.95,6.05),(0,7.5)],(0,0,0),mat('tankroof','#4a4038',.8),9,smooth=False)
for x in(-1.2,1.2):
    for y in(-1.2,1.2): d.box((x,y,1.25),(.18,.18,2.5),dark)
d.obj('watertank_lod')
d=M(); d.box((0,0,.85),(2.6,1.9,1.6),galv); d.box((2.2,.2,.5),(1.4,1.2,.9),mat('duct','#a9adad',.5,.5)); d.obj('hvac_lod')
d=M(); d.tube((0,0,0),(0,0,8.2),.11,galv,5,r2=.06,cap=False); d.tube((0,0,8.0),(0,-1.4,9.05),.045,galv,4,cap=False); d.tube((0,-1.4,9.05),(0,-2.7,9.05),.05,galv,4,cap=False); d.box((0,-2.65,9.0),(.24,.62,.10),galv); d.box((0,-2.65,8.94),(.18,.45,.03),mat('STREETLAMP')); d.obj('lamp_lod')
d=M(); d.tube((0,0,0),(0,0,5.6),.11,galv,5,r2=.08,cap=False); d.tube((0,0,5.3),(1.2,0,5.75),.05,galv,4,cap=False); d.tube((1.2,0,5.75),(5.2,0,5.9),.05,galv,4,cap=False)
for x,z in((5.1,5.4),(2.6,5.35)):
    d.box((x,0,z),(.34,.24,1.02),sy)
    for q,n in enumerate(('SIG_R','SIG_Y','SIG_G')): d.quad([(x-.1,-.13,z+.22-q*.32),(x+.1,-.13,z+.22-q*.32),(x+.1,-.13,z+.42-q*.32),(x-.1,-.13,z+.42-q*.32)],mat(n))
d.obj('signal_lod')
for n in('car_sedan','car_suv','car_taxi','car_van','car_truck','car_bus'):
    o=bpy.data.objects[n]; q=o.copy(); q.data=o.data.copy(); q.name=n+'_lod'; bpy.context.scene.collection.objects.link(q); m=q.modifiers.new('d','DECIMATE'); m.ratio=.13
bpy.ops.wm.save_as_mainfile(filepath='/home/user/nyc/out/props.blend')
export('/home/user/nyc/out/props.glb')
for o in []: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[round(x,2) for x in o.dimensions])

import gzip,base64,json
json.dump([base64.b64encode(gzip.compress(open('/home/user/nyc/out/props.glb','rb').read(),9,mtime=0)).decode()],open('/home/user/nyc/game/assets/props.json','w'))
