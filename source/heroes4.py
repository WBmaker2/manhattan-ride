from hk import *
import json as _j
R30=SITE['rock30']; GA=-28.9
EX=_j.load(open('raw/hero_extra.json'))
def w30(x,y): a=math.radians(R30['a']); return (R30['o'][0]+x*math.cos(a)-y*math.sin(a),R30['o'][1]+x*math.sin(a)+y*math.cos(a))
def bronze(): return mat('h_brs','#5b4a35',.45,.7)
def ped_(h,m,w=2.4,z=2.6): h.b.box((0,0,z/2-.4),(w,w,z+.8),m); h.b.box((0,0,z),(w*1.2,w*1.2,.25),m); h.b.box((0,0,.2),(w*1.4,w*1.4,.6),m)
def horse(h,x,y,z,k,m,rider=True):
    """horse and rider facing +x"""
    blob(h,HORSE+(RIDER if rider else []),m,.13,z=(x,y,z),k=k)
def rink():
    h=H('rink',w30(120.5,0),R30['a']); b,d=h.b,h.d; G=GOLD(); gr=mat('h_plaza','#8b8478',.9); red=mat('h_redgran','#7c5548',.45); Z=-5.4; X,Y=18.6,11
    b.quad([(-X,-Y,Z),(X,-Y,Z),(X,Y,Z),(-X,Y,Z)],gr); b.box((1.5,0,Z+.1),(31,18.4,.2),mat('h_ice','#dfeaf2',.12,0))
    for F,l in((Face(0,-Y,0,1),X),(Face(0,Y,0,-1),X),(Face(-X,0,1,0),Y),(Face(X,0,-1,0),Y)):
        b.quad([F.P(-l,0,Z),F.P(l,0,Z),F.P(l,0,.5),F.P(-l,0,.5)],red if F.n.x>.5 else gr); h.fb(F,-l-.5,l+.5,-1.0,.05,-.6,.45,gr,b); h.bal(F,-l,l,-.3,.45,mat('h_grn','#4b5b52',.6),1.0,2.6)
        if F.n.x<.5: bays(h,F,rng(-l+1,l-1,round(l/2.6)),[(Z+.3,Z+3.6)],3.6,LIT(),fr=st('dark'),fw=.2)
    x=-X; F=Face(x,0,1,0); h.fb(F,-9,9,0,1.6,Z,-1.0,red,b); w=mat('h_jet','#e8f2f6',.3); [h.d.tube((x+1.9,u,Z+.3),(x+1.7,u,Z+3.2),.06,w,4) for u in np.linspace(-7,7,29)]
    k=lambda a,b_,c:V((x+2.4+a,b_,-.9+c)); d.torus(k(0,0,2.2),3.1,.2,G,30,6,'X'); d.path([k(0,-2.4,1.2),k(.1,-1.0,1.4),k(.1,.3,2.2),k(0,1.0,3.5)],.46,G,8); d.ball(k(.05,1.2,4.3),(.42,.4,.52),G,10,8); d.path([k(0,1.0,3.3),k(.2,2.1,3.7),k(.2,2.9,4.9)],.2,G,6); d.ball(k(.2,3,5.3),(.3,.3,.5),G,8,6); d.path([k(0,-2.3,1.3),k(0,-3.6,2.2),k(0,-5.0,1.6)],.27,G,6); d.path([k(0,-2.3,1.1),k(.2,-3.8,.6),k(.1,-5.2,.5)],.27,G,6); d.path([k(0,.7,3.1),k(.4,-.5,3.9),k(.2,-1.6,3.4)],.18,G,6)
    col=['#b3202a','#1f3f8f','#e7c33a','#1d7a45','#e8e8e8','#d96b1f','#2b8fc4','#7a1f5c']
    for i in range(16):
        for s in(-1,1): h.pole(-19+i*2.6,s*14.4,0,9.5,col[(i*3+(s>0)*5)%8],1.9)
    for i in(0,1,2,7,8,9): h.pole(21.6,-12+i*2.7,0,9.5,col[(i*5+2)%8],1.9)
    for i in range(6):
        x=29+i*7.4; b.box((x,0,.2),(5.4,4.2,.9),gr); b.box((x,0,.66),(4.8,3.6,.06),mat('h_pool','#2f4a52',.1)); [d.box((x,s*2.8,.5),(5.4,1.1,1.1),mat('h_hedge','#2f4a2a',1)) for s in(-1,1)]
        q=mat('h_ang','#f2efe2',.5); h.d.lathe([(.5,.6),(.32,1.6),(.12,2.4)],(x,0,0),q,8); h.d.ball((x,0,2.7),(.18,.18,.22),q,8,6); [h.d.quad([(x,s*.1,1.9),(x-.2,s*1.1,3.1),(x-.2,s*.9,1.5)],q) for s in(-1,1)]
    h.done(); t=H('xmas',w30(98.2,0),R30['a']); g=mat('h_fir','#1f3d26',1); rnd=np.random.default_rng(3); L=[mat('LITx%d'%i,c,.4,0,2.5) for i,c in enumerate(('#ff5040','#ffd060','#50a0ff','#60ff80','#ff70d0'))]
    t.b.box((0,0,.4),(7,7,1.4),st('dark')); t.b.tube((0,0,0),(0,0,4),.5,st('brown'),8)
    for i in range(15): z=2.6+i*1.45; R=5.6*(1-i/15.6)+.35; t.b.lathe([(R,z-.3),(R*.72,z+.9),(R*.28,z+2.3)],(0,0,0),g,18,'Z',False)
    for i in range(480): q=rnd.random()**.75; z=2.7+(1-q)*21; R=5.6*(1-(z-2.6)/22.6)+.25; a=rnd.random()*6.283; t.b.ball((R*math.cos(a),R*math.sin(a),z),(.17,.17,.17),L[i%5],4,3)
    s=mat('LITstar','#fff2c0',.2,0,3); [t.b.tube(V((0,0,25.8))-v,V((0,0,25.8))+v,.16,s,4) for v in(V((0,math.cos(math.pi*i/6),math.sin(math.pi*i/6)))*1.6 for i in range(6))]; t.done()
def atlas():
    h=H('atlas',(702.4,105.3),GA); m=bronze(); h.b.box((0,0,1.6),(3,3,4.6),mat('h_plaza','#8b8478',.9)); d=h.d; z=3.9
    d.path([V((0,-1.1,z)),V((.3,-1.0,z+1.6)),V((0,-.4,z+2.8))],.33,m,8); d.path([V((-.6,1.0,z)),V((.3,.8,z+1.5)),V((0,.4,z+2.8))],.33,m,8); d.loft([((0,0,z+2.7),.45,.6),((0,0,z+3.6),.42,.5),((0,0,z+4.5),.5,.95),((0,0,z+4.9),.2,.3)],m,12); d.ball((.1,0,z+5.25),(.33,.3,.4),m,8,6)
    for s in(-1,1): d.path([V((0,s*.85,z+4.6)),V((0,s*1.9,z+4.9)),V((0,s*2.0,z+5.9))],.22,m,6)
    c=(0,0,z+7.9); [d.torus(c,2.6,.13,m,36,6,a) for a in 'XYZ']; d.torus(c,2.55,.1,m,30,5,'Z',sx=1)
    for i in range(3): R=[2.6*math.cos(math.pi*i/3),2.6*math.sin(math.pi*i/3)]; d.path([V((R[0]*math.cos(t),R[1]*math.cos(t),c[2]+2.6*math.sin(t))) for t in np.linspace(0,2*math.pi,25)],.09,m,5)
    h.done()
def pool(k,x,y):
    h=H(k,(x,y),-28.9); b,d=h.b,h.d; P=mat('h_911','#2a2a2c',.4,.4); S=mat('h_911s','#4a4d50',.6); W=mat('h_fall','#b9cbd2',.35); X=27.3; Z=-9
    b.quad([(-X,-X,Z),(X,-X,Z),(X,X,Z),(-X,X,Z)],mat('h_pool2','#1d2b31',.08)); w=8.4; b.box((0,0,Z+.12),(2*w+1.2,2*w+1.2,.3),S); b.box((0,0,Z+.2),(2*w,2*w,.2),mat('h_void','#050607',1))
    for F in h.faces(-X,-X,X,X).values():
        G=Face(F.o.x,F.o.y,-F.n.x,-F.n.y); b.quad([G.P(-X,0,Z),G.P(X,0,Z),G.P(X,0,.1),G.P(-X,0,.1)],S); h.fb(F,-X-1.4,X+1.4,.05,1.5,.75,1.08,P,b); h.fb(F,-X-.9,X+.9,.15,.7,-.3,.8,P,b)
        for i in range(150): u=-X+2*X*(i+.5)/150; b.quad([G.P(u-.1,.25,Z+.1),G.P(u+.1,.25,Z+.1),G.P(u+.07,.08,-.3),G.P(u-.07,.08,-.3)],W)
        for i in range(60): u=-X+2*X*(i+.5)/60; d.quad([F.P(u-.34,.35,1.09),F.P(u+.34,.35,1.09),F.P(u+.34,.62,1.09),F.P(u-.34,.62,1.09)],mat('h_names','#75736a',.6))
    for F in h.faces(-w,-w,w,w).values(): b.quad([F.P(-w,.55,Z+.1),F.P(w,.55,Z+.1),F.P(w,0,Z+.3),F.P(-w,0,Z+.3)],W)
    h.done()
def pools(): pool('pooln',-2336.4,-5092.9); pool('pools',-2328.3,-5216.2)
def bull():
    h=H('bull',(-2358.0,-5826.5),75); h.b.lathe([(3.4,-1),(3.4,.12),(.05,.16)],(0,0,0),mat('h_plaza','#8b8478',.9),24); blob(h,BULL,mat('h_bull','#7a5c30',.3,.85),.1,b=h.b,z=(0,0,.12),k=1.12); h.done()
def girl():
    h=H('girl',(-2135.8,-5684.0),-120); h.fig(0,0,0,1.3,bronze(),b=h.d); h.d.lathe([(.32,.45),(.12,.85)],(0,0,0),bronze(),10); h.done()
def redcube():
    h=H('redcube',(-2101.5,-5451.0),-30); R=Matrix.Rotation(.62,3,'X')@Matrix.Rotation(.78,3,'Y'); m=mat('h_redc','#d6231f',.4); h.b.box((0,0,4.4),(3.2,3.2,4.6),m,rot=R); h.b.tube((0,0,0),(0,0,1.6),.35,m,8); h.done()
def sphere():
    h=H('sphere',(-2396.6,-5275.3),0); m=mat('h_sphg','#a98a4c',.35,.85); h.b.ball((0,0,4.2),(2.6,2.6,2.6),m,24,16); h.d.torus((0,0,4.2),2.55,.35,m,24,6,'X'); h.d.ball((.3,-1.75,4.7),(.7,1.05,.95),mat('h_dark',C['dark'],.5),14,10); h.d.ball((-1.4,-1.5,3.4),(.35,.8,.55),mat('h_dark',C['dark'],.5),10,8); h.b.lathe([(1.6,0),(1.2,.4),(1.0,1.8)],(0,0,0),m,16); h.b.lathe([(4.6,0),(4.6,.45),(.05,.5)],(0,0,0),mat('h_plaza','#8b8478',.9),24); h.done()
def bowbridge():
    h=H('bowbridge',(1159.0,1972.2),math.degrees(math.atan2(953.2-991.2,1170.6-1147.5))); W=mat('h_bow','#e8e2d2',.6); L=22.2; b,d=h.b,h.d; z=lambda x:.25+2.6*(1-(x/L)**2); X=np.linspace(-L,L,21); 
    for a,c in zip(X,X[1:]):
        b.quad([(a,-2.2,z(a)),(c,-2.2,z(c)),(c,2.2,z(c)),(a,2.2,z(a))],mat('h_ipe','#7d6248',.8))
        for s in(-1,1):
            y=s*2.3; un=lambda x:max(-.6,z(x)-.55-1.9*(abs(x)/L)**2.2); b.quad([(a,y,un(a)),(c,y,un(c)),(c,y,z(c)+.12),(a,y,z(a)+.12)],W); d.tube((a,y,z(a)+1.15),(c,y,z(c)+1.15),.09,W,5,cap=False); m=(a+c)/2; d.torus((m,y,z(m)+.62),.36,.06,W,12,4,'Y'); d.torus((a,y,z(a)+.62),.36,.06,W,12,4,'Y'); d.tube((a,y,z(a)),(a,y,z(a)+1.2),.07,W,5)
    for x in(-L,L):
        for s in(-1,1): b.box((x,s*2.5,1.0),(1.1,1.1,2.4),W); d.lathe([(.3,2.2),(.85,2.9),(.7,3.0),(.05,2.9)],(x,s*2.5,0),W,12)
    h.done()
def gapstow():
    h=H('gapstow',(985.1,991.4),27.5); S=blank('#8b8578'); m=mat('h_schist','#827c70',.95); L=13; b=h.b; z=lambda x:1.2+2.8*(1-(x/L)**2); ar=lambda x:max(0,3.0*math.sqrt(max(0,1-(x/6.4)**2))-.1); X=np.linspace(-L,L,27)
    for a,c in zip(X,X[1:]):
        b.quad([(a,-2.6,z(a)),(c,-2.6,z(c)),(c,2.6,z(c)),(a,2.6,z(a))],mat('h_plaza','#8b8478',.9)); b.quad([(a,-3,ar(a)),(c,-3,ar(c)),(c,3,ar(c)),(a,3,ar(a))],m)
        for s in(-1,1): b.quad([(a,s*3,ar(a)-(1 if abs(a)>6.4 else 0)),(c,s*3,ar(c)-(1 if abs(c)>6.4 else 0)),(c,s*3,z(c)+1),(a,s*3,z(a)+1)],S,[(a,ar(a)),(c,ar(c)),(c,z(c)+1),(a,z(a)+1)]); b.quad([(a,s*2.6,z(a)+1),(c,s*2.6,z(c)+1),(c,s*3.05,z(c)+1),(a,s*3.05,z(a)+1)],m); b.quad([(a,s*2.6,z(a)),(c,s*2.6,z(c)),(c,s*2.6,z(c)+1),(a,s*2.6,z(a)+1)],m)
    h.done()
def obelisk():
    h=H('obelisk',(1696,2396),GA+10); m=mat('h_obel','#b7a58f',.85); g=mat('h_plaza','#8b8478',.9); [h.b.box((0,0,i*.55),(7.6-i*1.5,7.6-i*1.5,.9),g) for i in range(4)]; h.b.box((0,0,3.6),(2.9,2.9,2.4),m); h.b.box((0,0,14.4),(2.35,2.35,19.4),m,taper=.66); h.b.box((0,0,25),(1.55,1.55,1.9),m,taper=.05)
    for F in h.faces(-1.18,-1.18,1.18,1.18).values():
        for i in range(24): h.fb(F,-.55+(i%2)*.15,.35+(i%3)*.12,-.38*(i/24)-.05,-.4*(i/24)+.03,5.4+i*.74,5.75+i*.74,mat('h_obeld','#8f7e6a',.9))
    h.done()
def belvedere():
    h=H('belvedere',(1402.5,2368.3),GA); S=blank('#8f897c'); m=mat('h_schist','#827c70',.95); b=h.b; h.ext(sq(-11,-9,11,9),0,4.4,S,m); h.ext(sq(-5,-4.5,5,4.5),4.4,12,S,m); h.ext(sq(3.4,2,8.4,7),4.4,17,S,m); b.lathe([(1.9,0),(1.9,20)],(3.6,6.8,0),S,12); b.lathe([(2.2,20),(.05,25)],(3.6,6.8,0),mat('h_bels','#5e6b60',.8),12); h.pole(3.6,6.8,25,4,'#1f3f8f')
    for r,z in((sq(-11,-9,11,9),4.4),(sq(-5,-4.5,5,4.5),12),(sq(3.4,2,8.4,7),17)):
        for F,l in edges(r,3): 
            for u in rng(-l,l,max(2,round(l*2/1.6))): h.fb(F,u-.45,u+.45,-.45,.1,z,z+.9,m)
    for F in h.faces(-5,-4.5,5,4.5).values(): bays(h,F,(-2.6,0,2.6),[(5.6,8),(9,11)],1,fr=m,fw=.2,kind='arch')
    h.done()
def fountain1():
    h=H('pulitzer',(1005.7,675.9),GA); S=st('lime'); w=mat('h_pool','#2f4a52',.1); b=h.b
    for i,(R,z) in enumerate(((10,.7),(7.4,1.5),(5.4,2.4),(3.9,3.2),(2.7,4.0))): b.lathe([(R,-1),(R,z),(R-.5,z),(R-.5,z-.25)],(0,0,0),S,32); b.lathe([(R-.45,z-.2),(.05,z-.18)],(0,0,0),w,32); [h.d.tube(((R-.1)*math.cos(t),(R-.1)*math.sin(t),z),((R+.35)*math.cos(t),(R+.35)*math.sin(t),z-.75),.05,mat('h_jet','#e8f2f6',.3),4) for t in np.linspace(0,2*math.pi,int(R*5))]
    b.lathe([(1.5,3.6),(1.0,5.2),(1.3,5.6),(.1,5.7)],(0,0,0),S,16); h.fig(0,0,5.6,2.4,bronze(),b=h.d); h.done()
    h=H('sherman',(1050.1,756.3),-118.9); G=GOLD(); h.b.box((0,0,1),(7.4,4,3.6),mat('h_shp','#a9877c',.6)); h.b.box((0,0,2.9),(6.4,3,.5),mat('h_shp','#a9877c',.6)); horse(h,-.6,0,3.1,1.45,G); h.fig(3.0,.9,3.1,3.0,G,1,h.d); [h.d.quad([(2.9,.9+s*.1,5.3),(1.6,.9+s*1.0,6.6),(1.8,.9+s*.8,4.4)],G) for s in(-1,1)]; h.done()
    h=H('applecube',(1058.3,648.8),GA); A=mat('h_alup','#cfd6da',.38,.6); r=sq(-4.9,-4.9,4.9,4.9); g=mat('h_appg','#b9d2dc',.04,.1); h.b.box((0,0,.1),(22,20,.3),mat('h_appp','#cfcdc7',.6))
    for F in h.faces(-4.9,-4.9,4.9,4.9).values():
        for i in range(4): u=-4.9+i*9.8/3; h.fb(F,u-.05,u+.05,-.2,.02,.2,10,A,h.b); h.fb(F,-4.9,4.9,-.1,.02,.2+i*3.24,.3+i*3.24,A,h.b)
    ap=mat('LITapple','#ffffff',.3,0,2.5); 
    for x in(0,): 
        for F in(Face(0,0,-1,0),): h.d.ball((0,-.42,6.4),(.12,.72,.95),ap,14,10); h.d.ball((0,.42,6.4),(.12,.72,.95),ap,14,10); h.d.ball((0,.25,7.9),(.08,.16,.4),ap,8,6)
    h.b.tube((0,0,0),(0,0,4.4),1.5,mat('h_appg',C['white'],.04,.1),20); h.b.quad([(-4.9,-4.9,10),(4.9,-4.9,10),(4.9,4.9,10),(-4.9,4.9,10)],g); h.done()
def wsqfount():
    h=H('wsq',(-1009.0,-3018.1),0); S=st('lime'); b=h.b; b.lathe([(11.6,-1),(11.6,.55),(10.9,.55),(10.9,.15)],(0,0,0),S,48); b.lathe([(10.95,.3),(.05,.32)],(0,0,0),mat('h_pool','#2f4a52',.1),48); w=mat('h_jet','#e8f2f6',.3); h.b.tube((0,0,.3),(0,0,8.5),.28,w,6,r2=.08); [h.d.path([V((3*math.cos(t),3*math.sin(t),.3)),V((2*math.cos(t),2*math.sin(t),3)),V((.7*math.cos(t),.7*math.sin(t),4)),V((.1*math.cos(t),.1*math.sin(t),3))],.05,w,4) for t in np.linspace(0,2*math.pi,17)[:-1]]; h.done()
def astor():
    h=H('astor',ll(40.72985,-73.99095),20); m=mat('h_alamo','#22252a',.4,.5); c=2.4; k=math.sqrt(2); R=Matrix.Rotation(math.atan(k),3,'X')@Matrix.Rotation(math.pi/4,3,'Z'); h.b.box((0,0,2.6),(c,c,c),m,rot=R); h.b.tube((0,0,0),(0,0,1),.2,m,8); h.done()
def unionsq():
    h=H('gwash',ll(40.73555,-73.99035),-118); ped_(h,mat('h_plaza','#8b8478',.9),3,3.4); horse(h,0,0,3.5,1.35,bronze()); h.done()
def soldiers():
    h=H('soldiers',(554.8,3786.4),18); S=st('marble'); b=h.b; [b.lathe([(13-i*1.6,-1),(13-i*1.6,.5+i*.5)],(0,0,0),S,32) or b.lathe([(13-i*1.6,.5+i*.5),(11.4-i*1.6,.5+i*.5)],(0,0,0),S,32) for i in range(4)]; b.lathe([(5.2,2),(5.2,22),(6.9,22.3)],(0,0,0),blank('#dcd6c8'),24); h.ringcols(0,0,6.2,12,4.4,19,.62,S,'cor'); b.lathe([(7,2),(7,4.4),(5,4.4)],(0,0,0),S,24); b.lathe([(6.9,19),(7,21),(7.6,21.6),(7.6,22.4),(6,22.6),(5.6,24.6),(3.6,27.4),(1.4,29),(1.6,29.6),(.1,31)],(0,0,0),S,28); h.done()
def lighthouse():
    h=H('redlight',(3253.3,10245.1),0); R=mat('h_redl','#c22b26',.55); W=st('white'); h.b.lathe([(3.1,-1),(3.1,.6),(2.6,.7),(1.75,9.2),(2.3,9.4),(2.3,9.7)],(0,0,0),R,20); h.b.lathe([(1.3,9.7),(1.3,11.4)],(0,0,0),mat('LITlh','#fff0b8',.2,0,2.5),12); h.b.lathe([(1.7,11.4),(.1,12.7)],(0,0,0),R,12); h.d.torus((0,0,10.5),2.2,.05,W,20,4,'Z'); [h.d.tube((2.2*math.cos(t),2.2*math.sin(t),9.7),(2.2*math.cos(t),2.2*math.sin(t),10.5),.04,W,4) for t in np.linspace(0,2*math.pi,13)]; h.win(Face(0,-2.5,0,-1),0,.7,2.9,1,W,fr=R); h.done()
def littleisland():
    h=H('littleisland',(-2120.1,-1776.2),GA,z=0); S=mat('h_tulip','#cfcabd',.8); g=mat('h_lawn','#5f7d3c',1); rnd=np.random.default_rng(2); s=9.2; b=h.b; tr=mat('h_shrub','#3f5f2e',1); P=mat('h_plaza','#8b8478',.9)
    H_=lambda x,y:5+4.2*math.exp(-((x-30)**2+(y-34)**2)/500)+7.5*math.exp(-((x+34)**2+(y-30)**2)/420)+5*math.exp(-((x-34)**2+(y+34)**2)/380)
    for i in range(-5,6):
        for j in range(-5,6):
            x,y=i*s+(j%2)*s/2,j*s*.88
            if max(abs(x),abs(y))>49: continue
            z=H_(x,y); b.tube((x,y,-3),(x,y,z-5.2),.55,S,8,cap=False); b.lathe([(.55,z-5.2),(1.5,z-3.4),(3.7,z-1.6),(5.3,z-.2),(5.35,z+.25)],(x,y,0),S,6); b.lathe([(5.3,z+.24),(.05,z+.5)],(x,y,0),g if (i+j)%4 else P,6)
            for q in range(3): a,r=rnd.uniform(0,6.28),rnd.uniform(1,4); k=rnd.uniform(.6,1.9); h.d.ball((x+r*math.cos(a),y+r*math.sin(a),z+k*.8),(k,k,k*.9),tr,7,5)
    b.box((78,-22,4.4),(60,5,.7),P); b.box((78,22,4.4),(60,5,.7),P); h.done()
def maine():
    h=H('maine',ll(40.76838,-73.98118),-10); S=st('lime'); h.b.box((0,0,1.4),(9,7,4),S); h.b.box((0,0,7),(4.6,3.6,8.4),S); h.b.box((0,0,11.6),(5.4,4.4,.9),S); G=GOLD(); h.b.lathe([(1.6,12),(1.2,12.8)],(0,0,0),G,12); h.fig(.4,0,12.8,3.6,G,1,h.b); [horse(h,1.2,s*1.0,11.9,.75,G,False) for s in(-1,0,1)]; [h.fig(x,-4.2,.6,2.4,S,b=h.d) for x in(-2.4,0,2.4)]; h.done()
def imagine():
    h=H('imagine',(868.2,1970.6),0); a=mat('h_mosw','#dcd9cf',.8); k=mat('h_dark',C['dark'],.5); h.d.lathe([(2.2,.05),(1.75,.06)],(0,0,0),k,32); [h.d.quad([(r0*math.cos(t),r0*math.sin(t),.06),(1.75*math.cos(t-.09),1.75*math.sin(t-.09),.06),(1.75*math.cos(t+.09),1.75*math.sin(t+.09),.06)],a if i%2 else k) for i,(t,r0) in enumerate((t,.75) for t in np.linspace(0,2*math.pi,33)[:-1])]
    c=bpy.data.curves.new('t','FONT'); c.body='IMAGINE'; c.size=.45; c.align_x='CENTER'; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o); h.d._add([(v.co.x,v.co.y-.15,.075) for v in me.vertices],[tuple(p.vertices) for p in me.polygons],k); bpy.data.objects.remove(o); h.d.lathe([(.76,.055),(.02,.056)],(0,0,0),a,24); h.done()
def parkbronze():
    h=H('alice',(1601.1,1892.1),60); m=bronze(); h.b.lathe([(3.4,-1),(3.4,.3),(.1,.35)],(0,0,0),mat('h_plaza','#8b8478',.9),24); h.b.lathe([(.5,.3),(.4,1.4),(1.6,1.5),(1.3,2.0),(.1,2.3)],(0,0,0),m,14); h.d.loft([((0,0,2.1),.8,.8),((0,0,2.9),.35,.32),((0,0,3.3),.16,.16)],m,10); h.d.ball((0,0,3.6),(.3,.3,.34),m,8,6)
    for a,r,z in((1,2.2,.9),(2.6,2,.7),(4.2,2.3,1),(5.4,2,.6)): x,y=r*math.cos(a),r*math.sin(a); h.d.lathe([(.25,.3),(.2,z),(.7,z+.1),(.05,z+.4)],(x,y,0),m,10)
    h.fig(2.0,-.6,.3,1.9,m,b=h.d); h.fig(-1.9,.8,.3,1.5,m,1,h.d); h.done()
    h=H('balto',(1223.3,1328.3),20); m=bronze(); h.b.box((0,0,.7),(3,2,3),mat('h_schist','#827c70',.95),taper=.7); d=h.d; d.path([V((-.7,0,2.9)),V((0,0,2.95)),V((.6,0,3.1))],.26,m,8); d.ball((.95,0,3.5),(.32,.2,.22),m,8,6); d.tube((.55,0,3.1),(.85,0,3.45),.18,m,6); [d.tube((x,y,2.8),(x,y,2.15),.08,m,5) for x in(-.65,.5) for y in(-.15,.15)]; d.tube((-.9,0,3),(-1.3,0,3.4),.09,m,5); h.done()
def farley():
    e=EX['farley']; h=H('farley',e['o'],e['a']); S=st('lime'); L=blank('#d2c9b4'); x0,y0,x1,y1=-114,-58,114,58; h.rect(x0,y0,x1,y1,0,21,L); h.corr(x0,y0,x1,y1,19.4,1.8,1.3,S); h.corr(x0,y0,x1,y1,5,.7,.5,S); h.rect(x0+8,y0+8,x1-8,y1-8,21,25,L); h.rect(-60,-25,40,25,25,31,mat('h_skyl','#8fa3a8',.2,.2))
    F=Face(x1,0,1,0); h.fb(F,-43,43,0,7,0,4.6,S,h.b); h.cols(F,rng(-42,42,20),5,4.6,17,.95,S,'cor',14); h.fb(F,-42.5,42.5,0,6.6,17,20.6,S,h.b); h.fb(F,-43,43,0,7.4,20.4,21.4,S,h.b); h.text(F,0,6.65,18.2,'NEITHER SNOW NOR RAIN NOR HEAT NOR GLOOM OF NIGHT STAYS THESE COURIERS',1.0,st('dark')); h.steps(F,-43,43,7,14,.32,.5,4.6,S,0)
    bays(h,F,rng(-40,40,19),[(5,14)],2.4,kind='arch',fr=S)
    for s in(-1,1): h.fb(F,s*50-7,s*50+7,0,7.4,0,22.5,L,h.b); h.win(F,s*50,4.6,14.5,4.6,kind='arch',fr=S,o=7.45); G=Face(0,s*y1,0,s); bays(h,G,rng(-108,108,32),[(6.4,16)],2.8,kind='arch',fr=S,mul=1); pil(h,G,rng(-111,111,33),5.7,19,1.1,.5,S)
    h.done()
def carnegie():
    e=EX['carnegie']; h=H('carnegie',e['o'],e['a']); B=fac(1,'#94674a'); T=mat('h_carn','#a07a5e',.85); x0,y0,x1,y1=-23,-30.7,23,30.7; h.rect(x0,y0,x1,y1,0,26,blank('#8a5f47')); h.rect(x0,y0,x1,y1-34,26,46,B); h.rect(8,y0,x1,y0+20,26,55,B); h.corr(x0,y0,x1,y1,24.4,1.8,1.2,T); h.corr(x0,y0,x1,y1,8,.8,.6,T)
    F=Face(0,y1,0,1); U=rng(-22,22,7); bays(h,F,U,[(9.4,15.6),(17,22.6)],3.4,kind='arch',fr=T,fw=.6,fo=.4,mul=1); bays(h,F,U[1:6],[(.3,7)],4,LIT(),'arch',T,.6,.5); h.fb(F,-13,13,.2,3.6,6.8,7.7,mat('h_marq','#16181c',.4,.4)); h.text(F,0,3.65,7.0,'CARNEGIE HALL',.6,mat('LITgold','#ffcf6a',.4,0,1.4)); pil(h,F,rng(-25.1,25.1,8),8.8,24.4,.9,.4,T)
    for G,l in((Face(x1,0,1,0),30),(Face(x0,0,-1,0),30)): bays(h,G,rng(-l,l,9),[(9.4,15.6),(17,22.6),(2,6)],3,kind='arch',fr=T,fw=.5)
    [h.pole(u,y1+2.4,7.7,4,c,2) for u,c in((-9,'#b3202a'),(0,'#1f3f8f'),(9,'#b3202a'))]; h.done()
def shed():
    e=EX['shed']; h=H('shed',e['o'],e['a']); m=mat('h_etfe','#d9dee2',.35,.1); S=st('steel',.4,.8); x0,y0,x1,y1=-41,-30,41,30
    for i in range(10):
        a=x0+i*8.2; r=[(a,y0,2),(a,y0,30),(a,y0+7,37),(a,y1-7,37),(a,y1,30),(a,y1,2)]; q=[(p[0]+8.2,p[1],p[2]) for p in r]; mid=[(a+4.1,p[1]+(1.1 if p[1]==y1 else -1.1 if p[1]==y0 else 0),p[2]+(1.1 if p[2]>31 else 0)) for p in r]
        for k in range(5):
            h.b.quad([r[k],mid[k],mid[k+1],r[k+1]],m); h.b.quad([mid[k],q[k],q[k+1],mid[k+1]],m); h.b.tube(r[k],r[k+1],.4,S,5,cap=False); h.b.tube(r[k],q[k+1],.3,S,4,cap=False)
    for x in(x0,x1): h.b.quad([(x,y0,2),(x,y1,2),(x,y1,30),(x,y1-7,37),(x,y0+7,37),(x,y0,30)],GLASS())
    for x in rng(x0,x1,6): [h.b.lathe([(.9,-.9),(.9,.9)],(x,y,1),st('dark'),14,'Y') for y in(y0,y1)]
    h.done()
def javits():
    e=EX['javits']; h=H('javits',e['o'],e['a']); g=cur(7,'9aa8b0'); h.rect(-120,-220,122,220,0,22,g); h.rect(-70,-170,110,150,22,30,g); h.rect(40,-45,110,45,30,46,g); h.b.quad([(40,-45,46),(110,-45,46),(110,45,46),(40,45,46)],mat('h_skyl','#8fa3a8',.2,.2)); h.rect(100,-28,126,28,0,34,g); h.text(Face(126,0,1,0),0,.3,14,'JAVITS CENTER',3.2,mat('LITsign','#ffffff',.4,0,1.5),.3); h.done()
def jefferson():
    e=EX['jefferson']; h=H('jefferson',e['o'],e['a']); B=blank('#93432f'); T=mat('h_jeft','#d8cbb0',.8); R=mat('h_jefr','#5a5f63',.8); h.rect(-17,-9,17,9,0,16,B); h.gable(-17,-9,17,9,16,25,R,B,'x'); h.rect(-4,-15,8,-8,0,16,B); h.gable(-4,-15,8,-3,16,25,R,B,'y')
    for z in(5,6.2,10.4,11.6,15): h.corr(-17,-9,17,9,z,.35,.08,T)
    for y,s in((-9,-1),(9,1)): bays(h,Face(0,y,0,s),rng(-16,16,6),[(1.6,4.6),(7,10),(12,14.8)],1.7,kind='point',fr=T,fw=.3,mul=1)
    x,y=16,9; h.b.lathe([(3.6,-2),(3.6,28)],(x,y,0),B,8,smooth=False); [h.b.lathe([(3.65,z),(3.8,z),(3.8,z+.5),(3.65,z+.5)],(x,y,0),T,8,smooth=False) for z in(6,12,18,27.5)]; h.b.lathe([(4.2,28),(.1,42)],(x,y,0),R,8,smooth=False); 
    for i in range(8): t=math.pi*(i+.5)/4; q=3.6*math.cos(math.pi/8); F=Face(x+q*math.cos(t),y+q*math.sin(t),math.cos(t),math.sin(t)); h.win(F,0,19.5,23,1.4,st('dark'),'point',T,.25,.2); (h.clock(F,0,25.4,1.15,T,.1) if i%2 else None)
    h.done()
ALL4=[rink,atlas,pools,bull,girl,redcube,sphere,bowbridge,gapstow,obelisk,belvedere,fountain1,wsqfount,astor,unionsq,soldiers,lighthouse,littleisland,maine,imagine,parkbronze,farley,carnegie,shed,javits,jefferson]
