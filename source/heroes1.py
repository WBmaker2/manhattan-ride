from hk import *
def grandcentral():
    h=H('grandcentral'); L=blank('#cdbf9f'); S=st('lime'); Cu=mat('h_copper',C['copper'],.75); R=h.ring
    h.ext(R,0,31,L,mat('roof','#6d6962',.9)); h.cor(R,28.6,1.0,.5,S); h.cor(R,30,1.5,1.6,S,h.d); h.cor(R,6.4,.8,.5,S,h.d)
    # concourse roof in green copper with its lunettes
    r=[(-44,-37),(44,-37),(44,6),(-44,6)]; h.ext(r,31,36,L); h.cor(r,35.5,.9,1,S); h.pyr(grow(r,.6),36.4,45.5,Cu,.62)
    r=[(-56,-50.5),(56,-50.5),(56,-37),(-56,-37)]; h.ext(r,31,33.2,L,Cu)
    F=Face(0,-52.15,0,-1)
    for u in(-17.5,0,17.5):
        h.win(F,u,7.6,27,11,GLASS(),'arch',S,.9,.7,mul=4,trans=5); h.fb(F,u-1,u+1,.3,1.5,26.4,28.6,S)
    h.cols(F,twin((-27,-8.75,8.75,27),2.7),1.5,7.2,27.8,1.05,S,'dor',16)
    for u in(-27,-8.75,8.75,27): h.fb(F,u-2.8,u+2.8,0,2.9,0,7.2,S)
    h.fb(F,-30.5,30.5,0,2.6,6.2,7.2,S); h.ent(F,-30.5,30.5,0,2.7,27.8,4.2,S); h.text(F,0,2.75,28.6,'GRAND CENTRAL TERMINAL',1.5,st('dark')); h.fb(F,-30,30,0,2,32,33.6,S)
    # clock with Mercury, Hercules and Minerva
    h.fb(F,-9,9,-1,2.2,33.4,35,S); h.clock(F,0,37.3,2.0,GOLD(),2.0); h.fb(F,-2.7,2.7,.4,1.9,34.8,40,S); x,y,_=F.P(0,1.1,0); h.fig(x,y,40,7.2,S,1)
    for s in(-1,1): h.d.path([V(F.P(s*2.6,1.2,38.6)),V(F.P(s*4.4,1.2,37.6)),V(F.P(s*7.6,1.4,35.7))],.75,S,8); h.d.ball(F.P(s*3.4,1.2,39.7),(.65,.7,.8),S,8,6); h.d.tube(F.P(s*3.6,1.2,38.6),F.P(s*5.6,1.2,38.9),.3,S,6)
    d=st('dark')
    for u in rng(-24,24,7): h.win(F,u,.1,5.4,3.6,LIT(),fr=d,fw=.2,mul=2,trans=1,o=.4 if abs(u)<30 else .07)
    h.fb(F,-22,22,.4,4.4,5.2,5.7,d)
    for s in(-1,1):
        U=[s*(35+i*6.6) for i in range(4)]; bays(h,F,U,[(8.6,14.5),(17,26.5)],3.2,fr=S,mul=1,trans=2); pil(h,F,[u-3.3*s for u in U]+[s*58.1],7.2,28,1.3,.5,S); bays(h,F,U,[(.4,5.2)],4,LIT(),fr=S)
    for nm,n,o in(('W',-1,-59.4),('E',1,60.25)):
        G=Face(o,0,n,0); U=rng(-49,49,15); bays(h,G,U,[(8.6,14.5),(17,26.5)],3.3,fr=S,mul=1,trans=2); pil(h,G,rng(-52.2,52.2,16),7.2,28,1.3,.5,S); bays(h,G,U,[(.4,5.2)],4,LIT(),fr=S)
    for x in rng(-38,38,7): h.win(Face(x,-37.0,0,-1),0,32,35.3,6,kind='arch',fr=S,fw=.3)
    h.done()
def metlife():
    h=H('metlife'); g=cur(9,'b0a898'); c=mat('h_pre','#b9b1a3',.8); D=st('dark')
    h.parts(lambda p:fac(9,'#b9b1a3'),lambda p:p['z1']>100); r=[tuple(p) for p in h.S['parts'][2]['r']]
    f=fac(9,'#b7afa2')
    for a,b in((38,92),(98,172),(178,232)): h.ext(r,a,b,f)
    for a,b in((92,98),(172,178),(232,235)): h.ext(grow(r,-1.4),a,b,D); h.piers(grow(r,-1.4),a,b,4.4,.9,1.2,c,4)
    h.ext(r,235,246,c); h.cor(r,235,.8,.3,c); h.cor(r,245.4,1,.3,c); h.piers(r,38,232,2.95,.32,.34,c,6,h.d)
    for y,n in((-32.3,-1),(10,1)): F=Face(0,y,0,n); h.text(F,0,.3,236.8,'MetLife',7.4,mat('LITsign','#ffffff',.4,0,1.5),.6,h.b)
    for p in((-60,)): pass
    F=Face(0,-56.6,0,-1); bays(h,F,rng(-38,38,10),[(.3,6)],6,LIT(),fr=D,fw=.25); h.done()
def vanderbilt():
    h=H('vanderbilt'); g=cur(8,'8f9aa0'); w=st('white',.5); n=0
    # four tapering, interlocking wedges of glass with ivory terracotta spandrels
    def taper(r0,r1,z0,z1,cut=None):
        N=len(r0); u=0
        for i in range(N):
            j=(i+1)%N; L=math.dist(r0[i],r0[j]); K=math.dist(r1[i],r1[j]); za,zb=(z1[i],z1[j]) if isinstance(z1,(list,tuple)) else (z1,z1); h.b.quad([(*r0[i],z0),(*r0[j],z0),(*r1[j],zb),(*r1[i],za)],g,[(u,z0),(u+L,z0),(u+(L+K)/2,zb),(u+(L-K)/2,za)]); u+=L
            if L>6:
                for k in range(1,int(z1[i]//22) if isinstance(z1,(list,tuple)) else int(z1//22)):
                    t=(k*22-z0)/(min(za,zb)-z0); 
                    if not 0<t<1: continue
                    a=[r0[i][q]+(r1[i][q]-r0[i][q])*t for q in(0,1)]; b=[r0[j][q]+(r1[j][q]-r0[j][q])*t for q in(0,1)]; h.b.tube((*a,k*22),(*b,k*22),.28,w,4,cap=False)
        h.b.quad([(*p,z) for p,z in zip(r1,z1 if isinstance(z1,(list,tuple)) else [z1]*N)],g)
    sq=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    h.ext([p for p in h.ring],0,20,cur(8,'a8b0b4')); 
    for z in(6,20): h.cor(h.ring,z,.7,.5,w)
    taper(sq(-32,-30,8,6),sq(-15,-13,3,3),20,[300,316,330,322]); taper(sq(-6,-28,32,8),sq(-1,-11,14,5),20,[340,328,352,360]); taper(sq(-31,-4,6,30),sq(-13,0,4,14),20,[352,372,362,344]); taper(sq(-2,-6,32,30),sq(0,-3,13,13),20,[388,376,370,397])
    h.b.lathe([(2.2,380),(1.1,400),(.35,418),(.05,427)],(6,5,0),st('steel',.3,.9),8)
    F=Face(0,-30.4,0,-1); bays(h,F,rng(-28,28,8),[(.2,5.6)],6.2,LIT(),fr=w,fw=.2); h.done()
def rock30():
    h=H('rock30'); L=fac(5,'#cdbf9e'); S=mat('h_rlime','#cfc2a4',.85)
    f=lambda p:L; h.parts(f); 
    for p in h.S['parts']:
        if p['z1']>=125: h.piers([tuple(q) for q in p['r']],10 if p['z1']<130 else p['z1']-46,p['z1']+1.2,3.2,.85,.5,S,5)
        if p['z1'] in(40,43,70): h.piers([tuple(q) for q in p['r']],10,p['z1']+1,3.2,.8,.4,S,5,h.d)
    r=[tuple(q) for q in h.S['parts'][-1]['r']]; h.piers(r,245,261.5,3,.8,.5,S,4)
    for y,n in((-10.6,-1),(9.1,1)): h.text(Face(37,y,0,n),0,.7,252,'COMCAST',4.4,mat('LITsign','#ffffff',.4,0,1.5),.4,h.b)
    # east entrance on the plaza: Wisdom relief over three doors
    F=Face(81.5,-.8,1,0); G=GOLD(); h.fb(F,-12,12,0,1.4,0,13,S); bays(h,F,(-7,0,7),[(.2,7)],5,LIT(),fr=S,mul=2,trans=2,o=1.45); h.fb(F,-9,9,1.4,1.9,7.6,12.4,mat('h_relief','#b99b5b',.6,.3)); h.d.ball(F.P(0,1.9,10.4),(.5,1.1,1.3),G,10,8); h.d.path([V(F.P(-3.4,2.1,11.6)),V(F.P(0,2.1,9.4)),V(F.P(3.4,2.1,8))],.3,G,6)
    h.done()
def radiocity():
    h=H('radiocity'); h.parts(lambda p:fac(5,'#c9bb9b')); S=mat('h_rlime','#cfc2a4',.85)
    for p in h.S['parts']:
        if p['z1']>100: h.piers([tuple(q) for q in p['r']],30,p['z1']+1,3.2,.8,.4,S,5)
    # the hall's corner at 50th Street and Sixth Avenue
    red=mat('LITneonR','#ff3a2a',.4,0,2.2); blue=mat('LITneonB','#5fc8ff',.4,0,2); K=mat('h_marq','#16181c',.4,.4); G=mat('LITgold','#ffcf6a',.4,0,1.4)
    W=Face(-19.1,-14,-1,0); Q=Face(0,-30.5,0,-1); x,y=-20.6,-32
    h.fb(W,-14,18,0,4.2,5.2,7.4,K); h.fb(Q,-19.1,19,0,4.2,5.2,7.4,K)
    for z in(5.1,7.4): h.fb(W,-14.1,18.1,4.1,4.4,z,z+.2,red); h.fb(Q,-19,19.1,4.1,4.4,z,z+.2,red)
    h.text(W,2,4.3,5.75,'RADIO CITY MUSIC HALL',1.15,G); h.text(Q,0,4.3,5.75,'RADIO CITY MUSIC HALL',1.15,G)
    for F,u,uu in((W,15.2,1),(Q,-17.8,1)):
        h.fb(F,u-.5,u+.5,1,4.2,8,36,K); 
        for o in(1.0,4.2): h.fb(F,u-.6,u+.6,o-.1,o+.1,8,36,red)
        for s in(-1,1):
            G2=Face(*F.P(u+s*.52,2.6,0)[:2],F.t.x*s,F.t.y*s)
            for i,ch in enumerate('RADIO CITY'): 
                if ch!=' ': h.text(G2,0,.02,33-i*2.5,ch,1.9,red,.12)
    for i in range(3): h.fb(W,-13+i*.0,17,0,.3,12+i*6,12.5+i*6,blue)
    bays(h,W,rng(-13,17,8),[(.2,4.6)],3,LIT(),fr=K,fw=.2); bays(h,Q,rng(-18,18,9),[(.2,4.6)],3,LIT(),fr=K,fw=.2); h.done()
def onets():
    h=H('onets'); g=st('dark'); r=[tuple(p) for p in h.S['parts'][1]['r']]; q=[tuple(p) for p in h.S['parts'][0]['r']]
    h.ext(h.ring,0,20,cur(7,'8c8c94')); h.ext(q,0,80,cur(7,'8c8c94')); h.ext(r,0,110.6,cur(7,'8c8c94'))
    N=Face(-2.3,21.45,0,1); k=0
    # stacked screens on the north prow, wide ones down both flanks
    for z0,z1,i in((8,20,0),(21,34,3),(35.5,52,6),(53.5,68,9),(69.5,79,12)): h.screen(N,-6.1,6.1,.35,z0,z1,i); h.fb(N,-6.5,6.5,0,.3,z0-.6,z1+.6,g,h.b)
    h.screen(Face(0,-1.05,0,1),-9,9,.3,82,109,2)
    for nx,x in((-1,-9.2),(1,8.4)):
        F=Face(x,-10,nx,0)
        for z0,z1,i in((22,46,4+(nx>0)),(48,74,7+(nx>0)),(76,104,10+(nx>0))): h.fb(F,-10.4,10.4,0,.5,z0-.5,z1+.5,g,h.b); h.screen(F,-10,10,.6,z0,z1,i)
        F=Face(-9 if nx<0 else 3.7,10,nx,0); h.fb(F,-10.4,10.4,0,.5,24.5,70,g,h.b); h.screen(F,-10,10,.6,25,69,13 if nx<0 else 1)
    S=Face(0,-21.45,0,-1); h.screen(S,-9,9,.4,24,60,14); h.screen(S,-9,9,.4,64,104,15)
    bays(h,N,(-3.5,0,3.5),[(.2,6)],3,LIT(),fr=g,fw=.2)
    # the New Year ball on its mast
    x,y=-.3,-11; h.b.box((x,y,112),(14,14,3),g); h.b.tube((x,y,113),(x,y,148),.5,st('steel',.3,.8),8,r2=.18)
    for s in(-1,1): h.b.tube((x+s*3,y,113),(x,y,126),.2,g,4); h.b.tube((x,y+s*3,113),(x,y,126),.2,g,4)
    rnd=np.random.default_rng(1); B=[mat('LITball%d'%i,c,.2,0,2) for i,c in enumerate(('#ffffff','#a8d8ff','#ffb8e8','#ffe49a'))]; R=2.6; nn=14
    for j in range(nn):
        for i in range(2*nn):
            f=lambda a,b:(x+R*math.sin(math.pi*a/nn)*math.cos(math.pi*b/nn),y+R*math.sin(math.pi*a/nn)*math.sin(math.pi*b/nn),139+R*math.cos(math.pi*a/nn)); h.b.quad([f(j+1,i),f(j+1,i+1),f(j,i+1),f(j,i)] if 0<j<nn-1 else ([f(1,i),f(1,i+1),f(0,0)] if j==0 else [f(nn-1,i+1),f(nn-1,i),f(nn,0)]),B[int(rnd.integers(4))])
    h.text(Face(0,-1.05,0,1),0,.4,111.4,'2027',6,mat('LITsign','#ffffff',.4,0,1.5),.3,h.b); h.done()
ALL1=[grandcentral,metlife,vanderbilt,rock30,radiocity,onets]
