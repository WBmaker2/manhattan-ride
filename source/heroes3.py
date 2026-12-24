from hk import *
def cone(h,x,y,z,r,H,m,n=16,b=None): (b or h.b).lathe([(r*1.12,z),(r*.55,z+H*.55),(.05,z+H)],(x,y,0),m,n)
def met():
    h=H('met'); L=blank('#d6cbb2'); S=mat('h_metl','#dacfb7',.85); R=h.ring; Gl=mat('h_skyl','#8fa3a8',.2,.2)
    h.ext(R,0,17.5,L,mat('roof','#6d6962',.9)); h.cor(R,16.4,.9,.8,S); h.cor(R,5,.6,.4,S)
    h.rect(-52,-88,82.8,87.5,17,19.5,L); h.rect(52,-30,83.5,30,17,26,L); h.corr(52,-30,83.5,30,25,1.3,1,S)
    for y in(-60,60): h.rect(-40,y-18,40,y+18,17,21,L); h.gable(-40,y-18,40,y+18,21,26.5,Gl,L)
    h.b.quad([(-94,-6,17.6),(-53,-29,17.6),(-53,-29,8),(-94,-6,8)],Gl)
    F=Face(86.3,-1,1,0); h.fb(F,-31,31,-4,.6,0,23.5,L,h.b)
    for u in(-19,0,19): h.win(F,u,5.4,18.2,8.2,GLASS(),'arch',S,.8,.6,mul=3,trans=2,o=.7); h.fb(F,u-.7,u+.7,.6,1.8,18,20,S)
    for u in(-28.4,-9.5,9.5,28.4):
        h.fb(F,u-2.9,u+2.9,0,3.4,0,5.4,S); h.cols(F,(u-1.55,u+1.55),2.3,5.4,18.8,.72,S,'cor',14); h.fb(F,u-2.9,u+2.9,0,3.2,18.8,21.6,S); h.fb(F,u-3.2,u+3.2,0,3.7,21.4,22.2,S); h.fb(F,u-1.9,u+1.9,.6,3,22.2,26.5,S)
    h.fb(F,-31,31,0,1.6,19.6,21,S); h.fb(F,-31.4,31.4,0,2.2,21.4,22.2,S)
    for u,c in((-19,'#b3202a'),(0,'#d96b1f'),(19,'#1f3f8f')): h.fb(F,u-3.4,u+3.4,1.9,2.0,9,17.4,mat('ban_'+c[1:],c,.9))
    h.steps(F,-24,24,3.2,22,.22,.42,4.9,S,.7)
    for s in(-1,1):
        W=Face(83,s*59.5-.5,1,0); l=27.5; n=9; U=rng(-l,l,n); bays(h,W,U,[(6,13)],2.9,kind='arch',fr=S,mul=1); pil(h,W,rng(-l-3,l+3,n+1),5.6,16.4,1.1,.7,S); h.bal(W,-l,l,.4,17.5,S)
        W=Face(94.9,s*120.5,1,0); l=30; n=8; U=rng(-l,l,n); bays(h,W,U,[(6,13.4)],3.2,kind='arch',fr=S,mul=1); h.cols(W,rng(-l-3.7,l+3.7,n+1),.9,5.6,16.2,.7,S,'cor',10); h.fb(W,-l,l,0,1.9,16.4,17.6,S)
        for x in(0,1): fu=Face(98+4,s*62,1,0); h.d.lathe([(7.5,0),(7.5,.8),(7.1,.8),(7.1,.5),(.1,.5)],(104,s*62,0),S,28); h.d.lathe([(6.9,.6),(.05,.62)],(104,s*62,0),mat('h_pool','#2f4a52',.1),28)
    for F,l in edges(R,30):
        if F.n.x>.9: continue
        n=round(2*l/6); bays(h,F,rng(-l,l,n),[(5.6,14)],2.6,fr=S,trans=2)
    h.done()
def amnh():
    h=H('amnh'); K=fac(3,'#c79a86'); P=blank('#c49784'); G=mat('h_amr','#c08f7b',.85); L=st('lime'); LB=blank('#cfc6b3'); R=h.ring; Rf=mat('h_amroof','#6a3e36',.8)
    bod=shapely.Polygon(R).buffer(-1.5).buffer(1.5).difference(shapely.box(93.8,-18,125,46)); q=ccw(list(shapely.simplify(max(shapely.get_parts(bod),key=lambda a:a.area),.5).exterior.coords)[:-1]); h.ext(q,0,22,K); h.cor(q,21,1.2,.8,G); h.cor(q,6,.6,.5,G)
    # the 77th Street castle front
    F=Face(0,-84.2,0,-1); h.rect(-100,-84,96,-66,0,24,K); h.gable(-100,-84,96,-66,24,33,Rf,P)
    for x,y,r,z in((-103,-89,6.6,31),(100,-89.5,6.6,31),(-23.5,-89.5,5.6,30),(19.5,-89.5,5.6,30)):
        h.b.lathe([(r,-4),(r,z)],(x,y,0),P,20); cone(h,x,y,z,r,16,Rf,20); h.b.ball((x,y,z+16.4),(.7,.7,.9),st('copper'),8,6)
        for zz in(5,13,21,z-.6): h.d.lathe([(r+.1,zz),(r+.6,zz+.1),(r+.6,zz+.8),(r+.1,zz+.9)],(x,y,0),G,20)
        for i in range(10):
            t=2*math.pi*(i+.5)/10; W=Face(x+r*math.cos(t),y+r*math.sin(t),math.cos(t),math.sin(t)); h.win(W,0,7,12,1.5,fr=G,fw=.2); h.win(W,0,15,20,1.5,fr=G,fw=.2); h.win(W,0,23,z-2,1.5,kind='arch',fr=G,fw=.2)
    h.rect(-22,-90,18,-80,0,30,K); h.gable(-22,-90,18,-72,30,42,Rf,P,'x'); C=Face(-2,-90.1,0,-1)
    for i in range(7): u=-15+i*5; h.win(C,u,1 if abs(u)<6 else 7,11.5,3.6,st('dark') if abs(u)<6 else None,'arch',G,.6,.5)
    h.steps(C,-11,11,0,14,.28,.8,4,G,.5)
    # Theodore Roosevelt Memorial on Central Park West
    E=Face(108.1,14.4,1,0); h.rect(94,-4,108,33,0,31,LB); h.corr(94,-4,108,33,26,1.4,1.2,L); h.corr(94,-4,108,33,30,1.4,.8,L)
    h.fb(E,-6.6,6.6,0,.2,.1,25,L); h.win(E,0,1.8,23.4,10.6,GLASS(),'arch',L,1.0,.9,mul=4,trans=4,o=.25); h.win(E,0,1.8,7.5,6,st('brown'),fr=L,o=.4)
    for u in(-15.2,-8.4,8.4,15.2): h.fb(E,u-1.7,u+1.7,0,2.7,0,3.2,L); h.col(E,u,1.4,3.2,21,1.1,L,'ion',16); h.fb(E,u-1.6,u+1.6,0,2.8,21,25.4,L); x,y,_=E.P(u,1.5,0); h.fig(x,y,25.6,4.4,L)
    h.text(E,0,.3,27.7,'THEODORE ROOSEVELT',1.0,st('dark')); h.steps(E,-19,19,2.4,10,.18,.6,1.8,L,.6)
    for s in(-1,1):
        W=Face(94.6,14.4+s*(47 if s<0 else 48),1,0); l=26
    # Rose Center: a glass cube round the white sphere
    x,y=49,62; g=mat('h_roseg','#a9c4d4',.05,.1); g.blend_method='BLEND' if hasattr(g,'blend_method') else None if False else 'BLEND'
    A=mat('h_alup','#cfd6da',.38,.6); h.b.ball((x,y+18,16.5),(13,13,13),mat('LITrose','#e8eef4',.5,0,.35),32,20); 
    N=Face(x,96.4,0,1); 
    for i in range(10): h.fb(N,-22.5+i*5,-22.2+i*5,0,.2,0,29,A)
    for i in range(7): h.fb(N,-22.5,22.5,0,.2,i*4.8,i*4.8+.25,A)
    h.done()
def low():
    h=H('low'); L=blank('#cfcabd'); S=mat('h_lowl','#d3cec1',.85); R=h.ring; h.ext(R,0,3,S); h.ext(R,3,17,L); h.cor(R,15.6,1.8,1.0,S); h.cor(R,17.4,.5,1.4,S); h.ext(grow(R,-1.6),17.8,20,L)
    h.ext([(16.6*math.cos(t),16.6*math.sin(t)+.5) for t in np.linspace(math.pi/8,2*math.pi+math.pi/8,9)[:-1]],18,25.5,L); h.dome(0,.8,25,16,9.5,mat('h_lowd','#a7a79d',.8)); 
    for i in range(4): h.b.lathe([(16.6-i*1.1,25+i*1.1),(16.6-i*1.1,26.1+i*1.1),(15.4-i*1.1,26.1+i*1.1)],(0,.8,0),S,32)
    F=Face(0,-30.5,0,-1); h.cols(F,rng(-15.4,15.4,10),1.6,3,14.4,.72,S,'ion',14); h.fb(F,-15.8,15.8,-1,3,0,3,S); h.ent(F,-15.8,15.8,-3,2.6,14.4,3.2,S); h.fb(F,-14,14,0,.12,3,14,mat('h_dk2','#4d473d',.9)); bays(h,F,(-6,0,6),[(3,9.5)],3,st('brown'),fr=S); h.text(F,0,2.7,15.2,'THE LIBRARY OF COLUMBIA UNIVERSITY',.8,st('dark'))
    for z in(25.7,): 
        for i in range(8): t=math.pi*i/4; r=16.6*math.cos(math.pi/8); h.win(Face(r*math.cos(t),.5+r*math.sin(t),math.cos(t),math.sin(t)),0,18.5,24.6,9,GLASS(),'arch',S,.5,.4,mul=5)
    h.steps(F,-22,22,2.8,12,.25,.5,3,S,1); h.steps(F,-40,40,14,14,.16,.62,0,S,0)
    x,y=0,-49.5; b=h.d; m=mat('h_alma','#5f7f6c',.5,.5); b.box((x,y,.3),(4,3.6,2.4),S); b.box((x,y+.4,2.6),(2.4,2,2.4),m); b.loft([((x,y,1.5),1.35,1.2),((x,y-.1,2.8),1.1,1.0),((x,y+.2,3.6),.62,.5),((x,y+.2,4.5),.72,.45),((x,y+.2,4.9),.2,.2)],m,12); b.ball((x,y+.15,5.3),(.36,.38,.46),m,10,8); [b.path([V((x+s*.65,y+.2,4.6)),V((x+s*1.4,y-.1,4.4)),V((x+s*1.8,y-.5,5.2))],.17,m,6) for s in(-1,1)]; b.tube((x+1.8,y-.5,4.2),(x+1.8,y-.5,6.4),.06,m,5)
    for s in(-1,1): h.d.lathe([(6.6,-1),(6.6,.7),(6,.7),(6,.4),(.05,.45)],(s*27,-56,0),S,24); h.d.lathe([(1.6,.4),(.4,2.6),(2.2,3.3),(.1,3.1)],(s*27,-56,0),S,16)
    h.done()
def butler():
    h=H('butler'); L=blank('#cfc7b4'); S=st('lime'); R=h.ring; h.ext(R,0,9,L); h.ext(R,9,27,L); h.ext(grow(R,-3),27,31.4,fac(3,'#c9c0ac')); h.cor(R,8.4,.8,.7,S); h.cor(R,25.4,2.2,1.5,S)
    F=Face(0,25.3,0,1); h.cols(F,rng(-31.5,31.5,14),2.2,9,23,.95,S,'ion',14); h.fb(F,-32,32,0,3.4,0,9,L,h.b); h.ent(F,-32,32,0,3.3,23,3.2,S)
    bays(h,F,rng(-29.2,29.2,13),[(10.4,21)],2.8,fr=S,fw=.2,mul=1,trans=3); bays(h,F.shift(0,3.4),rng(-29.2,29.2,13),[(1.6,6.4)],2.2,fr=S); bays(h,F.shift(0,3.4),(0,),[(.2,6.8)],3.4,st('brown'),fr=S,o=.2)
    for i,t in enumerate(('HOMER','HERODOTUS','SOPHOCLES','PLATO','ARISTOTLE','CICERO','VERGIL')): h.text(F,27.6-i*9.2,3.35,24.1,t,1.0,st('dark'))
    for F,l in edges(R,40):
        if F.n.y>.9: continue
        n=round(2*l/4.6); bays(h,F,rng(-l,l,n),[(2,6.6),(10.4,21)],2.4,fr=S,fw=.2,trans=2)
    h.done()
def apollo():
    h=H('apollo'); T=blank('#d8cfbd'); S=st('terra'); h.ext(h.ring,0,18,blank('#a77a63')); F=Face(-9.7,-30,0,-1); h.fb(F,-7.7,7.7,-1,.3,0,17,T,h.b); h.fb(F,-8,8,0,1.2,16.4,17.6,S)
    pil(h,F,rng(-9.2,9.2,6),7.6,16.4,.7,.6,S); bays(h,F,rng(-7.6,7.6,5),[(8,11.6),(12.6,15.8)],1.9,fr=S,mul=1,o=.4)
    K=mat('h_marq','#16181c',.4,.4); R=mat('LITneonR','#ff3a2a',.4,0,2.2); Y=mat('LITgold','#ffcf6a',.4,0,1.4); W=mat('LITboard','#fff6de',.4,0,1.2); h.fb(F,-7.6,7.6,.3,4.6,4.6,7,K); h.fb(F,-7,7,4.6,4.65,4.8,6.5,W); h.text(F,0,4.7,5.15,'AMATEUR NIGHT AT THE APOLLO',.62,st('dark')); 
    for z in(4.5,7): h.fb(F,-7.7,7.7,4.5,4.75,z,z+.14,R)
    h.fb(F,-1.1,1.1,.9,3.5,8,21,K); 
    for s in(-1,1):
        G=Face(*F.P(s*1.12,2.2,0)[:2],F.t.x*s,F.t.y*s)
        for i,ch in enumerate('APOLLO'): h.text(G,0,.02,18.6-i*1.95,ch,1.6,Y,.12)
        for o in(-1.4,1.4): h.fb(G,o-.08,o+.08,0,.12,8,21,R)
    bays(h,F,rng(-7,7,5),[(.2,4)],2.4,LIT(),fr=K,fw=.15,o=.4); h.done()
def nyse():
    h=H('nyse'); S=st('marble'); L=blank('#d9d3c6'); T=fac(3,'#cdc6b8'); h.ext([tuple(p) for p in h.S['parts'][2]['r']],0,34,L); h.ext(h.ring,0,30,L)
    for p in h.S['parts']:
        if p['z1']>70 and p['z0']==0: h.ext([tuple(q) for q in p['r']],0,p['z1'],T); h.cor([tuple(q) for q in p['r']],p['z1']-1.4,1.6,.8,S)
    F=Face(-13,-22.3,0,-1); h.fb(F,-21,21,-3,2.6,0,9.4,L,h.b); h.fb(F,-21.4,21.4,0,3.3,8.6,9.6,S); h.fb(F,-17.5,17.5,0,.12,9.6,25,GLASS()); 
    for i in range(12): h.fb(F,-17.5+i*3.18,-17.3+i*3.18,0,.4,9.6,25,st('dark'))
    for i in range(4): h.fb(F,-17.5,17.5,0,.35,12+i*3.6,12.3+i*3.6,st('dark'))
    h.cols(F,rng(-20.4,20.4,6),2.0,9.6,25.4,1.15,S,'cor',18); h.fb(F,-21,-19.2,0,2.2,9.6,25.4,S); h.fb(F,19.2,21,0,2.2,9.6,25.4,S); h.ent(F,-21,21,-1,3,25.4,3.2,S); h.ped(F,-21.6,21.6,-1,3.4,28.6,6.6,S); h.text(F,0,3.05,26.2,'NEW YORK STOCK EXCHANGE',1.2,st('dark'))
    x,y,_=F.P(0,3.2,0)
    for i,(u,s) in enumerate(((0,4.6),(-3.6,3.5),(3.6,3.5),(-6.8,2.7),(6.8,2.7),(-10,1.9),(10,1.9),(-13,1.3),(13,1.3))): X,Y,_=F.P(u,3.3,0); h.fig(X,Y,28.9,s,S)
    bays(h,F.shift(0,2.6),rng(-19.5,19.5,7),[(1,7)],3,LIT(),'arch',S,.4,.3)
    # the big flag that hangs between the columns
    r=mat('flag_b3202a','#b3202a',.9); w=mat('flag_w','#f0ede4',.9); bl=mat('flag_1f3f8f','#1f3f8f',.9)
    for i in range(13): h.fb(F,-11+22*i/13,-11+22*(i+1)/13,3.3,3.36,11.6,24.6,r if i%2==0 else w)
    h.fb(F,-11,-1,3.38,3.42,17.6,24.6,bl)
    for a in range(5):
        for b_ in range(4): h.d.ball(F.P(-10+a*2,3.44,18.6+b_*1.6),(.2,.2,.2),w,5,3)
    h.done()
def fedhall():
    h=H('fedhall'); S=st('marble'); L=blank('#d6d0c0'); h.rect(-21.8,-14,26.6,14,0,16,L); F=Face(-27.6,0,-1,0); base=4.6
    h.rect(-28,-14.2,28,14.2,0,base,S)
    for f,o in((F,1),(Face(27.6,0,1,0),0)):
        if o==0: h.rect(22,-14,27,14,base,16,L)
        h.cols(f,rng(-14.2,14.2,8),-1.2 if o else .2,base,14.2,.86,S,'dor',18)
    h.rect(-28,-14.2,28,14.2,14.2,17,S); h.corr(-28,-14.2,28,14.2,16.8,.8,.9,S)
    for i in range(23): h.fb(F,-13.6+i*1.24-.2,-13.6+i*1.24+.2,.4,.62,15.4,16.7,S)
    h.gable(-28,-14.2,28,14.2,17.5,22,mat('h_fedr','#8d9490',.7),S,'x',.9); h.text(F,0,.5,14.5,'',1,S)
    for s in(-1,1):
        W=Face(0,s*14,0,s); bays(h,W,rng(-21,21,8),[(5.4,9),(10,13)],1.6,fr=S,fw=.2); pil(h,W,rng(-24,24,9),base,14.2,1.2,.4,S)
    h.steps(F,-14,14,.4,18,.255,.5,base,S,0); x,y,_=F.P(0,8.4,0); m=mat('h_brs','#5b4a35',.45,.7); h.d.box((x,y,1.4),(2.2,2.2,4.2),S); h.fig(x,y,3.5,4,m); h.d.box((x-.2,y+.9,4.6),(.7,.6,2.2),m); h.done()
def trinity():
    h=H('trinity'); B=blank('#6b4a38'); S=mat('h_trin','#74513e',.9); Rf=st('slate'); W=mat('h_stain','#22304d',.2,.2); D=st('dark'); h.rect(-19,-9.4,20.3,16,0,12,B,Rf); h.rect(-18.6,-3.4,21,10.4,0,20,B); h.gable(-18.6,-3.4,21,10.4,20,27,Rf,B,'x')
    for p in h.S['parts']:
        if p['z1']==17: r=p['r']; xs=[q[0] for q in r]; ys=[q[1] for q in r]; a=(min(xs),min(ys),max(xs),max(ys)); h.rect(*a,0,12,B); h.gable(*a,12,17,Rf,B,'x')
    for s,y in((-1,-9.4),(1,16)):
        F=Face(0,y,0,s); C=Face(0,3.5+s*6.95,0,s)
        for i in range(6):
            x=-15.5+i*6; u=x if s<0 else -x; h.win(F,u,3,10.4,2.2,W,'point',S,.35,.25,mul=1); h.win(C,u,14,19,2.2,W,'point',S,.3,.2,mul=1); X,Y,_=F.P(u+3,.5,0); h.d.box((X,Y,5.5),(1,1.4,13),S); h.pin(X,Y,12,1.0,6,S)
        h.fb(F,-19,20,0,.4,11.6,12.6,S)
    cx,cy=27.2,3.45; w=5.6; h.rect(cx-w,cy-w,cx+w,cy+w,0,41,B); 
    for nx,ny in((1,0),(-1,0),(0,1),(0,-1)):
        F=Face(cx+nx*w,cy+ny*w,nx,ny)
        if nx==1:
            for q in range(4): h.win(F,0,.4,8.5-q*.6,5-q*.7,False if q<3 else mat('h_bronzed','#5e4a33',.5,.6),'point',S,.3,1-q*.25,o=1-q*.25)
            h.ped(F,-3.4,3.4,0,1.2,8,4.4,S)
        h.win(F,0,14,24,4.2,W,'point',S,.5,.35,mul=2,trans=1); h.win(F,0,28.6,39,4.2,D,'point',S,.5,.35,mul=2,trans=3); h.ped(F,-3.6,3.6,0,.5,38.6,4,S)
        if nx or ny: h.clock(F,0,26.5,1.3,S,.3)
    for a in(-1,1):
        for b in(-1,1): x,y=cx+a*w,cy+b*w; h.b.box((x,y,18),(2.2,2.2,44),S); h.pin(x,y,40,2.0,13,S,h.b)
    for z in(12.6,26,40.4): h.corr(cx-w,cy-w,cx+w,cy+w,z,.7,.5,S)
    h.b.lathe([(4.4,41),(4.1,43),(.25,83),(.1,84)],(cx,cy,0),S,8,smooth=False); h.b.box((cx,cy,85.4),(.22,.22,3),GOLD()); h.b.box((cx,cy,85.8),(.22,1.3,.22),GOLD())
    for i in range(8):
        t=math.pi*i/4
        for k in range(12): z=45+k*3; r=(4.1-(z-43)*.0963)*1.02; h.d.ball((cx+r*math.cos(t),cy+r*math.sin(t),z),(.28,.28,.36),S,5,4)
    # the churchyard on either side of the nave
    rnd=np.random.default_rng(5); g=[mat('h_grave%d'%i,c,.95) for i,c in enumerate(('#8b7b6c','#9b9588','#7a5a49'))]
    for s in(-1,1):
        for i in range(70):
            x,y=rnd.uniform(-20,22),s*rnd.uniform(27,55)+3; k=rnd.uniform(.7,1.25); h.d.box((x,y,k/2-.3),(.14,.62,k+.6),g[int(rnd.integers(3))]); h.d.lathe([(.31,0),(.31,.12)],(x-.06,y,k),g[0],10,'X') if i%2 else None
    h.done()
def woolworth():
    h=H('woolworth'); T=fac(3,'#ddd3bd'); S=mat('h_wool','#e0d6c0',.75); Cu=mat('h_wcu','#6fae93',.6); R=h.ring; h.ext(R,0,16,blank('#d8cdb6')); h.ext(R,16,116,T); D=st('dark')
    for p in h.S['parts']:
        r=[tuple(q) for q in p['r']]
        if p['z0'] in(120,170): h.ext(r,p['z0']-6,p['z1'],T); h.piers(r,p['z0']-6,p['z1']+2.5,2.3,.42,.55,S,3); h.cor(r,p['z1']-1.6,1.6,.9,S); [h.pin(x,y,p['z1'],1.7,10,S,h.b) for x,y in r]
        if p['z1']==215: c=np.mean(r,0); h.b.lathe([(2.6,192),(2.6,206),(3,206.5),(.1,216)],(*c,0),Cu,8,smooth=False)
        if p['z1']>230: h.ext(r,192,203,T); c=np.mean(r,0); q=[(c[0]+(x-c[0])*.52,c[1]+(y-c[1])*.52) for x,y in ccw(r)]; loft2(h,ccw(r),q,203,224,Cu,Cu); h.b.lathe([(4.6,224),(4.6,230),(5,230.6),(3.2,234),(.9,239),(.1,241.4)],(*c,0),Cu,8,smooth=False); [h.win(F,u,206,209,1.4,D,'point',S,.25,.9,b=h.b,o=-.3) for F,l in edges(r,6) for u in rng(-l,l,3)]
    h.piers(R,16,118,2.55,.42,.5,S,5); h.cor(R,114,1.4,1.0,S); h.cor(R,15.4,1.0,.9,S); h.cor(R,30,.5,.4,S)
    for x,y in R: 
        if x>20 or y*y>400: h.pin(x*.98,y*.98,115,2,9,S,h.b)
    h.gable(-28,-21,0,-7,116,123,Cu,S,'x'); h.gable(-28,7,0,21,116,123,Cu,S,'x')
    F=Face(29.1,0,1,0); h.win(F,0,.3,13.4,5.4,LIT(),'arch',S,1.2,.9,mul=2,trans=2); h.ped(F,-5,5,0,1.2,12.5,5,S); bays(h,F,[-18.5,-13,-7.6,7.6,13,18.5],[(.4,6),(7.6,13.6)],3.6,LIT(),fr=S,mul=2); 
    for s in(-1,1): G=Face(0,s*22.05,0,s); bays(h,G,rng(-27,27,11),[(.4,6),(7.6,13.6)],3.4,LIT(),fr=S,mul=2)
    h.done()
def municipal():
    h=H('municipal'); T=fac(3,'#d3cab6'); S=st('lime'); r=[tuple(q) for q in h.S['parts'][0]['r']]; r=next([tuple(q) for q in p['r']] for p in h.S['parts'] if len(p['r'])==22); h.ext(r,14,107,T); G=GOLD()
    for z,t,o in((13.4,1.4,.9),(24,.7,.5),(86,.9,.8),(104.8,1.8,1.8)): h.cor(r,z,t,o,S)
    for F,l in edges(r,14): pil(h,F,rng(-l-1.9,l+1.9,round(2*l/3.8)+1),88,104.6,.9,.6,S)
    h.ext([(-60,0),(-58,0),(-24,-24),(30,-24),(58,0),(60,0),(60,11),(-60,11)],0,14,blank('#cfc5b0'))
    for s in(-1,1): h.rect(min(s*32,s*60),11,max(s*32,s*60),27,0,14,blank('#cfc5b0'))
    F=Face(0,27,0,1); h.cols(F,rng(-33,33,10),-1.2,0,13.4,.95,S,'cor',14); h.fb(F,-34,34,-3,0,13.4,16.4,S); h.text(F,0,.05,14.3,'MANHATTAN MUNICIPAL BUILDING',1.2,st('dark'))
    I=Face(0,11,0,1); h.win(I,0,.2,13,10,mat('h_dark',C['dark'],.5),'arch',S,.9,.8)
    for u in(-17,17): h.win(I,u,.2,8,5,mat('h_dark',C['dark'],.5),'arch',S,.7,.6)
    cx,cy=.9,-2; h.rect(cx-14,cy-12.5,cx+14,cy+12.5,107,123,T); h.corr(cx-14,cy-12.5,cx+14,cy+12.5,122,1.4,1.0,S)
    for a in(-1,1):
        for b in(-1,1): x,y=cx+a*10.4,cy+b*9.2; h.b.lathe([(3,123),(3,124),(2.2,124),(2.2,134),(3,134.4),(3,135),(2.4,135.4),(1.4,138),(.7,142),(.1,144.5)],(x,y,0),S,12); h.ringcols(x,y,2.7,8,124,134,.3,S,'dor')
    def tier(R,z0,z1,n,r): h.b.lathe([(R*.72,z0),(R*.72,z1)],(cx,cy,0),blank('#d3cab6'),20); h.b.lathe([(R,z0),(R*1.04,z0+.8)],(cx,cy,0),S,24); h.ringcols(cx,cy,R*.93,n,z0+.8,z1-1.6,r,S,'cor'); h.b.lathe([(R*.7,z1-1.6),(R*1.05,z1-1.6),(R*1.12,z1-.6),(R*1.12,z1),(R*.6,z1+.2)],(cx,cy,0),S,24)
    tier(8.8,123,149,16,.75); tier(6.2,149,164.5,12,.5); tier(3.7,164.5,171,8,.32); h.b.lathe([(3.2,171),(2.4,173.5),(.9,175.5),(.8,177)],(cx,cy,0),S,14); h.fig(cx,cy,177,7.6,G,1,h.b); h.done()
def cityhall():
    h=H('cityhall'); S=st('marble'); L=blank('#ded8ca'); q=[tuple(p) for p in next(p['r'] for p in h.S['parts'] if len(p['r'])==12)]; h.ext(q,0,13,L); h.cor(q,5.6,.5,.35,S); h.cor(q,12.4,1.0,.8,S); 
    for F,l in edges(q,8):
        n=max(2,round(2*l/3.4)); bays(h,F,rng(-l,l,n),[(1.2,4.4)],1.5,fr=S,fw=.25); bays(h,F,rng(-l,l,n),[(6.8,11)],1.7,kind='arch',fr=S,fw=.3); pil(h,F,rng(-l-1.6,l+1.6,n+1),6.1,12.3,.55,.35,S); h.bal(F,-l,l,.6,13.4,S)
    h.rect(-9,-11,9,17,13,17,L); h.corr(-9,-11,9,17,16.4,.7,.6,S); h.pyr(sq(-9,-11,9,17),17,19,st('slate'),.6)
    for s in(-1,1): h.pyr(sq(min(s*22,s*33),-17,max(s*22,s*33),14),13.2,16,st('slate'),.5)
    F=Face(0,-14.2,0,-1); h.fb(F,-9.5,9.5,-3,0,5,6.2,S); h.cols(F,rng(-10.4,10.4,8),-.8,0,5,.34,S,'ion',10); h.bal(F,-9.5,9.5,0,6.2,S); h.steps(F,-12,12,0,9,.17,.45,1.3,S,.4)
    cx,cy=-.15,-2.4; W=st('white'); Cu=mat('h_verd','#7f9f92',.7); h.b.lathe([(4.2,17),(4.2,21),(4.5,21.3),(3.2,21.6),(3.2,27),(4,27.3),(4,28)],(cx,cy,0),W,16); h.ringcols(cx,cy,3.6,12,21.4,27,.24,W,'cor'); h.dome(cx,cy,28,3.2,3.4,Cu,16); h.b.lathe([(1.1,31),(1.1,33),(1.4,33.2),(.3,34.2)],(cx,cy,0),W,10); h.fig(cx,cy,34.2,3.2,W,1,h.b)
    for t in range(4): h.clock(Face(cx+3.25*math.cos(t*math.pi/2),cy+3.25*math.sin(t*math.pi/2),math.cos(t*math.pi/2),math.sin(t*math.pi/2)),0,24.6,.9)
    h.pole(-20,-20,0,16,'#1f3f8f'); h.pole(20,-20,0,16,'#b3202a'); h.done()
def dakota():
    h=H('dakota'); B=fac(1,'#c2a578'); Bb=blank('#c2a578'); Sb=mat('h_dakb','#b5966a',.85); S=mat('h_dak','#8a6a4d',.85); Rf=mat('h_dakr','#5b6a63',.75); R=h.ring; h.ext(R,0,27,B); D=st('dark')
    for z in(5.4,14,22,26): h.cor(R,z,.7,.6,S)
    x0,y0,x1,y1=-30.8,-31.6,30.8,31.6; w=11
    for a in((x0,y0,x1,y0+w,'x'),(x0,y1-w,x1,y1,'x'),(x0,y0+w,x0+w,y1-w,'y'),(x1-w,y0+w,x1,y1-w,'y')): r=sq(*a[:4]); h.pyr(r,27,39,Rf,.45)
    for F,l in edges(sq(x0,y0,x1,y1)):
        for u,k in((-l+6,1.25),(l-6,1.25),(-l/3.2,.8),(l/3.2,.8),(0,1)):
            W=5*k; h.fb(F,u-W,u+W,-3,.6,5,30 if k<1 else 33,Bb,h.b); z=30 if k<1 else 33; h.ped(F,u-W,u+W,-3,.7,z,9.4*k,Sb,h.b); bays(h,F.shift(0,.6),(u-W*.45,u+W*.45),[(7,10.4),(11.4,13.6),(15,18),(19,21.4),(23,25.6),(28,31)],1.5,fr=S,fw=.25); h.win(F.shift(0,.6),u,z+.6,z+3.4,1.6,kind='arch',fr=S)
        for u in rng(-l+10,l-10,5): h.fb(F,u-.8,u+.8,-7,-5.2,36,44,mat('h_brick2',C['brick'],.9),h.b)
        for u in(-l*.62,l*.62): h.fb(F,u-1.3,u+1.3,-1.6,0,28,31.4,S); h.ped(F,u-1.6,u+1.6,-1.6,.1,31.4,2.2,Rf)
    F=Face(0,y0-.6,0,-1); h.win(F,0,.2,8.4,5.4,D,'arch',S,.9,.6); h.done()
def sanremo():
    h=H('sanremo'); B=fac(1,'#cdb592'); S=st('terra'); Cu=mat('h_verd','#7f9f92',.7); R=h.ring; h.ext(R,0,10,blank('#cfc3a8')); h.ext(R,10,58,B); h.cor(R,9.4,.8,.6,S); h.cor(R,56.6,1.4,1,S); h.rect(-6,-26,20,26,58,66,B)
    for s in(-1,1):
        x0,x1=2,19.6; y0,y1=sorted((s*13.2,s*29.4)); h.rect(x0,y0,x1,y1,58,100,B); h.corr(x0,y0,x1,y1,98.6,1.6,1,S); cx,cy=(x0+x1)/2,(y0+y1)/2; h.b.box((cx,cy,102),(12,12,4),blank('#cdb592')); h.b.lathe([(3.4,104),(3.4,112)],(cx,cy,0),B if 0 else S,12); h.ringcols(cx,cy,4.6,12,104,112,.5,S,'cor'); h.b.lathe([(5.4,112),(5.7,113),(5.7,113.6),(4.6,114),(3.6,116.6),(1.6,118),(1.3,120.4),(.9,121),(.1,123)],(cx,cy,0),Cu,16)
        for a in(-1,1):
            for b in(-1,1): h.pin(x0+8.8+a*7.6,cy+b*7,100,1.8,7,S,h.b)
    E=Face(22.6,0,1,0); bays(h,E,rng(-29,29,11),[(1,7.4)],2.6,fr=S); 
    for u in(-15,15): h.win(E,u,.2,5,3.4,LIT(),'arch',S,.6,.5); h.fb(E,u-2,u+2,0,6,3.8,4.2,mat('h_awng','#1f4a35',.9))
    h.done()
def opera():
    h=H('opera'); T=mat('h_trav','#ddd3c0',.8); L=blank('#d8cebb'); h.rect(-68.7,-22.4,58,30.7,0,25,L); h.rect(-60,-30.7,-8,-22,0,19,L); h.rect(-50.4,-12.5,-7,20.6,20,37.7,L)
    E=Face(68.6,4,1,0); y0,y1=-26,34; h.rect(56,-24.6,60,32.6,0,27,mat('LITmet','#ffe2a8',.6,0,.8)); G=GLASS(); w=11.2
    for i in range(5):
        u=-24.4+i*12.2; Q=h.shape(w,0,26,'arch'); 
        for x in rng(-w/2,w/2,6): h.d.tube(E.P(u+x,-2.4,0),E.P(u+x,-2.4,22 if abs(x)>4 else 25),.09,mat('h_brz3','#6d5a3a',.4,.7),4)
        for z in(6,12,18): h.fb(E,u-w/2,u+w/2,-2.5,-2.3,z,z+.2,mat('h_brz3','#6d5a3a',.4,.7))
        # arch faces: spandrels as a strip from the arch curve up to the roof line
        P=[(w/2*math.cos(t),20.4+w/2*math.sin(t)) for t in np.linspace(0,math.pi,17)]; 
        for (a,za),(b,zb) in zip(P,P[1:]): h.b.quad([E.P(u+b,0,zb),E.P(u+a,0,za),E.P(u+a,0,28.6),E.P(u+b,0,28.6)],T); h.b.quad([E.P(u+a,0,za),E.P(u+b,0,zb),E.P(u+b,-9,zb),E.P(u+a,-9,za)],T)
        for s,m in((-1,mat('mur1','#c8362e',.9)),(1,mat('mur2','#d8a32c',.9))):
            if i in(1,3) and s==(-1 if i==1 else 1): h.fb(E,u-4.6,u+4.6,-8.4,-8.3,8,21,m)
    for i in range(6): u=-30.5+i*12.2; h.fb(E,u-.62,u+.62,-9,.35,0,28.6,T,h.b)
    h.fb(E,-31.2,31.2,-10,.5,28.4,30,T,h.b)
    for i in range(5): h.d.ball(E.P(-24.4+i*12.2,-5.5,17),(1.1,1.1,1.1),mat('LITchand','#fff0c8',.3,0,2),10,8)
    for s in(-1,1):
        F=Face(-5,4+s*26.6 if s>0 else -22.5,0,s); 
        for u in rng(-62,62,40): h.fb(F,u-.4,u+.4,0,1.1,0,25.6,T)
    h.done()
def hall(k,front,h_=24):
    h=H(k); T=mat('h_trav','#ddd3c0',.8); x0,y0,x1,y1=h.bb; s=front; f=x1 if s>0 else x0; G=GLASS(); a,b=(x0,x1-6) if s>0 else (x0+6,x1)
    h.rect(a,y0+1,b,y1-1,0,h_-1.6,blank('#d8cebb')); h.rect(x0-.3,y0-.3,x1+.3,y1+.3,h_-2.6,h_,T); h.rect(x0+9,y0+9,x1-9,y1-14,h_,h_+4,blank('#d0c6b4'))
    F=Face(f,0,s,0); l=(y1-y0)/2; n=7 if k=='koch' else 10
    if k=='koch': 
        for u in rng(-l+4,l-4,6): h.fb(F,u-3.6,u-2.4,-2,.2,6.4,h_-2.6,T); h.fb(F,u+2.4,u+3.6,-2,.2,6.4,h_-2.6,T)
        h.fb(F,-l,l,-5.6,.4,5.6,6.6,T); h.fb(F,-l+2,l-2,-5.9,-5.8,0,h_-3,mat('LITmet','#ffe2a8',.6,0,.8)); [h.fb(F,u-.1,u+.1,-5.8,-5.5,0,h_-3,st('dark')) for u in rng(-l+2,l-2,30)]
    else:
        for u in rng(-l-3.6,l+3.6,n+1): h.d.loft([(F.P(u,-1,0),1.0,1.0),(F.P(u,-1,9),.6,.6),(F.P(u,-1,h_-6),.6,.6),(F.P(u,-1,h_-2.4),1.7,1.7)],T,8)
        h.fb(F,-l+2,l-2,-5.9,-5.8,0,h_-3,mat('LITmet','#ffe2a8',.6,0,.8)); [h.fb(F,u-.1,u+.1,-5.8,-5.5,0,h_-3,st('dark')) for u in rng(-l+2,l-2,30)]; h.fb(F,-l+2,l-2,-5.9,-4,8,8.6,T)
    for sy in(-1,1): W=Face((a+b)/2,y0+1 if sy<0 else y1-1,0,sy); [h.fb(W,u-.5,u+.5,0,.9,0,h_-2,T) for u in rng(a-(a+b)/2,b-(a+b)/2,12)]
    h.done()
def geffen(): hall('geffen',-1)
def koch(): hall('koch',-1,24)
def lincfount():
    h=H('lincfount',SITE['opera']['o'],SITE['opera']['a']); cx,cy=113,4; h.z=gz(*h.w(cx,cy)); g=mat('h_blkg','#22252a',.15,.1); w=mat('h_jet','#e8f2f6',.3); h.b.lathe([(7.4,-1),(7.4,.55),(6.6,.75),(6.2,.55),(5.9,.3)],(cx,cy,0),g,40); h.b.lathe([(6.1,.42),(.05,.45)],(cx,cy,0),mat('h_pool','#2f4a52',.1),40)
    for R,n,z in((5.2,40,1.6),(3.4,30,3.0),(1.5,18,5.2)):
        for i in range(n): t=2*math.pi*i/n; h.d.tube((cx+R*math.cos(t),cy+R*math.sin(t),.4),(cx+R*.93*math.cos(t),cy+R*.93*math.sin(t),z),.07,w,4,r2=.02)
    for i in range(3): h.b.lathe([(11+i*6,.02),(11.5+i*6,.05),(12+i*6,.02)],(cx,cy,0),st('white'),48)
    h.done()
def dtwc():
    h=H('dtwc'); g=cur(7,'8898a4'); A=mat('h_alup','#cfd6da',.38,.6); h.parts(lambda p:g,lambda p:p['z1']>220 and len(p['r'])>9)
    for p in h.S['parts']:
        if p['z1']>180 and len(p['r'])<10:
            r=[tuple(q) for q in p['r']]; h.piers(r,50,p['z1']+(6 if p['z1']>200 else 0),6,.35,.4,A,5)
            for z in range(60,int(p['z1']),24): h.cor(r,z,.8,.12,A)
            if p['z1']>200: h.ext(grow(r,-1.5),p['z1'],p['z1']+8,mat('LITdt','#dfe9ef',.3,0,.5)); 
    h.done()
def castle():
    h=H('castle'); S=mat('h_cast','#8c5a48',.9); L=blank('#96604b'); R=ccw(h.ring); q=miter(R,2.4); h.ext(R,0,6.6,L,S); h.cor(R,6.2,.7,.35,st('brown')); h.ext(grow(R,-2.4),6.6,6.62,mat('h_castin','#5d5a4e',.95)); 
    for F,l in edges(R,5): bays(h,F,rng(-l,l,max(1,round(2*l/4.6))),[(2.6,4.4)],.9,st('dark'),'arch',S,.25,.12)
    F=Face(26.7,16.6,.55,.835); h.fb(F,-5,5,-1.5,1,0,8,L,h.b); h.win(F,0,.1,5.6,3.4,st('dark'),'arch',S,.6,.4,o=1.05); h.fb(F,-5.4,5.4,-1.6,1.3,7.6,8.4,S); h.pole(2,2,6,18,'#b3202a',3); h.done()
def stjohn():
    h=H('stjohn'); L=blank('#c4bba9'); S=mat('h_stj','#c9c0ae',.88); Rg=blank('#9d9384'); Rf=st('slate'); W=mat('h_stain','#22304d',.2,.2); D=st('dark'); ay=-8.2
    h.rect(-73,-30,-11,14,0,19,L,Rf); h.rect(-86,ay-8.6,-10,ay+8.6,0,38,L); h.gable(-86,ay-8.6,-10,ay+8.6,38,47,Rf,L,'x'); h.rect(-11,-28,22,20,0,33,Rg); h.gable(-11,-28,22,20,33,38,Rf,Rg,'x'); h.dome(5.5,ay+4,34,14,14,mat('h_guas','#8a7a68',.9)); h.rect(-9,20,20,35,0,20,Rg,Rf)
    h.rect(20,-24,58,12,0,24,L,Rf); h.rect(20,-15,62,3,0,37,L); h.gable(20,-15,62,3,37,45,Rf,L,'x'); h.b.lathe([(9,-2),(9,37),(9.4,37.4),(.1,45)],(62,-6,0),L,14)
    for i in range(7): t=-1.35+i*.45; h.b.lathe([(4.6,-2),(4.6,15),(5,15.4),(.1,21)],(62+19*math.cos(t),-6+19*math.sin(t),0),L,10)
    F=Face(-87.6,ay,-1,0)
    for s in(-1,1):
        x,y=-80.5,ay+s*21.4; h.rect(x-7.2,y-7.4,x+7.2,y+7.4,0,51,L)
        for nx,ny in((-1,0),(0,s)):
            G=Face(x+nx*7.2,y+ny*7.4,nx,ny); h.win(G,0,18,30,5.4,W,'point',S,.6,.4,mul=3,trans=1); h.win(G,-2.6,34,47,3,D,'point',S,.5,.35,mul=1); h.win(G,2.6,34,47,3,D,'point',S,.5,.35,mul=1)
        for a in(-1,1):
            for b in(-1,1): h.b.box((x+a*7,y+b*7.2,24),(2.6,2.6,56),S); h.pin(x+a*7,y+b*7.2,51,2.2,5,S,h.b)
        for z in(15.6,32,50): h.corr(x-7.2,y-7.4,x+7.2,y+7.4,z,1,.5,S)
    h.rect(-87.2,ay-14,-84,ay+14,0,40,L); 
    for u,w,t in((0,8.4,17),(-9.8,5.4,13),(9.8,5.4,13),(-21.4,5.6,13),(21.4,5.6,13)):
        for q in range(5): h.win(F,u,.4,t-q*.8,w-q*.7,False if q<4 else mat('h_bronzed','#5e4a33',.5,.6),'point',S,.35,1.5-q*.3,o=1.5-q*.3)
        h.ped(F,u-w*.8,u+w*.8,0,1.6,t-1,w*.95,S)
    c=28.5; R=6.4; h.d.quad([F.P(R*math.cos(t),.3,c+R*math.sin(t)) for t in np.linspace(0,2*math.pi,41)[:-1]],W); h.d.torus(F.P(0,.4,c),R,.55,S,36,6,'X'); h.d.torus(F.P(0,.4,c),R*.3,.25,S,16,5,'X')
    for i in range(16): t=math.pi*i/8; h.d.tube(F.P(R*.3*math.cos(t),.4,c+R*.3*math.sin(t)),F.P(R*math.cos(t),.4,c+R*math.sin(t)),.15,S,4); h.d.torus(F.P(R*.78*math.cos(t+.196),.42,c+R*.78*math.sin(t+.196)),.8,.1,S,10,4,'X')
    h.ped(F,-9,9,-1,.6,40,9,S); h.b.box((-86,ay,51),(.3,.3,4),S); h.b.box((-86,ay,51.4),(.3,2,.3),S)
    for s,y in((-1,-30),(1,14)):
        G=Face(0,y,0,s); Cc=Face(0,ay+s*8.6,0,s)
        for i in range(7): x=-68+i*8.8; u=x if s<0 else -x; h.win(G,u,3,15.6,4.6,W,'point',S,.5,.35,mul=2); h.win(Cc,u,22,36,4.6,W,'point',S,.45,.3,mul=3); X,Y,_=G.P(u+(4.4 if s<0 else -4.4),.9,0); h.d.box((X,Y,9),(1.6,2.6,24),S); h.pin(X,Y,20,1.6,8,S)
    h.steps(F,-30,30,0,10,.26,.7,2.2,S,.4); h.done()
def grant():
    h=H('grant',a=SITE['grant']['a']+7.8); S=mat('h_grt','#c2beb2',.85); L=blank('#cbc7bb'); r=13.2; h.rect(-r,-r,r,r,0,3,S); h.rect(-r,-r,r,r,3,20,L); h.corr(-r,-r,r,r,18,1.6,1,S); h.corr(-r,-r,r,r,19.6,.6,1.5,S); h.rect(-r+2,-r+2,r-2,r-2,20,23,L)
    F=Face(0,-r,0,-1); h.fb(F,-8.5,8.5,0,5.6,0,3,S,h.b); h.cols(F,rng(-8.6,8.6,6),4.4,3,14,.78,S,'dor',16); h.cols(F,(-7.2,-4.3,4.3,7.2),1.6,3,14,.78,S,'dor',12); h.ent(F,-8.4,8.4,0,5.4,14,4,S); h.win(F,0,3,10,3.6,mat('h_bronzed','#5e4a33',.5,.6),fr=S)
    h.fb(F,-3.4,3.4,0,1.4,20,23.6,S); h.text(F,0,1.45,21,'LET US HAVE PEACE',.7,st('dark'))
    for G in h.faces(-r,-r,r,r).values(): 
        for u in(-r+1,r-1): h.fb(G,u-1,u+1,0,.5,3,18,S)
        if G.n.y>-.5: h.cols(G,rng(-9.6,9.6,6),.5,3,18,.7,S,'dor',10); bays(h,G,(-6.4,0,6.4),[(5,12)],2,fr=S)
    h.b.lathe([(10.4,23),(10.4,24.6),(9,24.8),(9,33),(11,33.4),(11.2,34.4),(10,34.8),(9.2,35),(9.2,38),(9.8,38.4),(9.4,39)],(0,0,0),S,32); h.ringcols(0,0,10,24,24.8,33.2,.42,S,'ion')
    for i in range(6): a=9.2-i*1.55; b_=39+i*1.35; h.b.lathe([(a,b_),(a,b_+1.35),(max(a-1.55,.05),b_+1.35)],(0,0,0),S,28)
    h.b.lathe([(.8,47),(.2,49)],(0,0,0),S,8); h.steps(F,-12,12,5.6,12,.25,.6,3,S,0)
    for s in(-1,1): h.d.box((s*13.5,-r-11,1.5),(2.6,3.4,3),S); h.d.loft([((s*13.5,-r-11,3),.7,1.2),((s*13.5,-r-11,4.6),.5,.8),((s*13.5,-r-11.4,5.6),.35,.4)],S,8)
    h.done()
def riverside():
    h=H('riverside'); L=blank('#cfc8b8'); T=fac(3,'#cfc8b8'); S=mat('h_riv','#d2cbbb',.85); Rf=mat('h_rivr','#6d8079',.7); W=mat('h_stain','#22304d',.2,.2); D=st('dark'); xc=-14.4
    h.rect(-28.4,-13,-1,36,0,19,L,Rf); h.rect(-24,-13,-5,38,0,37,L); h.gable(-24,-13,-5,38,37,47,Rf,L,'y'); h.b.lathe([(9.5,-2),(9.5,37),(9.8,37.3),(.1,46)],(xc,38,0),L,12); h.b.lathe([(13.4,-2),(13.4,15),(13.7,15.4),(9,19)],(xc,35.4,0),L,14); h.fig(xc,40,46.6,5.5,GOLD(),b=h.b)
    y0,y1=-42,-13.6; x0,x1=-28.6,-.6; 
    for z0,z1,i in((0,46,0),(46,84,1.1),(84,106,2.4)): 
        r=cham(x0+i,y0+i,x1-i,y1-i,1.6); h.ext(r,z0,z1,T if 14<z1<100 and z0 else (T if z0==0 else L)); h.cor(r,z1-1.2,1.6,.6,S); 
        for a in(-1,1):
            for b in(-1,1): x,y=(x0+x1)/2+a*(14-i),(y0+y1)/2+b*(14.2-i); h.b.box((x,y,(z0+z1)/2),(4.4-i*.6,4.4-i*.6,z1-z0),S); h.pin(x,y,z1,2.6,7,S,h.b)
        for F in h.faces(x0+i,y0+i,x1-i,y1-i).values(): 
            for u in(-4.2,0,4.2): h.fb(F,u+1.6,u+2.6,0,1,z0+(16 if z0==0 else 0),z1,S,h.b)
            if z0==84: bays(h,F,(-6.6,-2.2,2.2,6.6),[(87,103.6)],3.1,D,'point',S,.4,.6,b=h.b,mul=1)
            elif z0==46: bays(h,F,(-6.4,0,6.4),[(70,81)],3.4,D,'point',S,.4,.4,b=h.b,mul=1)
    r=cham(-25,-38.4,-4,-17.2,4); h.ext(r,106,111,L); h.b.lathe([(9.6,110.5),(9.2,111.5),(3.4,117),(1.2,119),(.1,123)],(xc,-27.8,0),Rf,12)
    F=Face(x0,-27.8,-1,0)
    for q in range(6): h.win(F,0,.3,14-q*.8,9-q*.85,False if q<5 else mat('h_bronzed','#5e4a33',.5,.6),'point',S,.4,1.8-q*.3,o=1.8-q*.3)
    h.ped(F,-6.6,6.6,0,1.9,13,6.4,S); h.win(F,0,24,40,8,W,'point',S,.8,.6,mul=4,trans=2)
    for x,n in((-24,-1),(-5,1)):
        G=Face(x,12,n,0)
        for u in rng(-24,24,5): h.win(G,u,20.6,35.4,5.6,W,'point',S,.6,.4,mul=2,trans=1); h.fb(G,u+4.1,u+5.5,0,2.4,0,39,S)
        G=Face(-28.4 if n<0 else -1,12,n,0)
        for u in rng(-22,22,5): h.win(G,u,4,15,4.4,W,'point',S,.5,.35,mul=2)
    h.rect(-1,-25.9,28.9,-20.3,0,9,L,Rf); h.done()
def custom():
    h=H('custom'); L=blank('#cfc9bb'); S=mat('h_cus','#d3cdbf',.85); D=st('slate'); r=[tuple(q) for q in next(p['r'] for p in h.S['parts'] if len(p['r'])==22)]; R=h.ring; h.ext(R,0,24,L); h.cor(R,6,.8,.6,S); h.cor(R,21,1.6,1.2,S); q=miter(ccw(R),3); 
    h.ext(grow(R,-1.5),24,26,S); h.pyr(grow(R,-2),26,30,mat('h_cusr','#8b4a3c',.8),.86)
    for F,l in edges(R,30):
        n=round(2*l/6); h.cols(F,rng(-l-2.8,l+2.8,n+1),.9,6.8,19.8,.75,S,'cor',12); h.fb(F,-l,l,0,2.0,19.8,21.4,S); bays(h,F,rng(-l,l,n),[(8,12.4),(14,18.6),(1.4,5)],2.6,fr=S,mul=1); 
        for u in rng(-l,l,n): h.fb(F,u-1.4,u+1.4,-6,-1.7,25,29,S); h.win(F,u,26.4,28.6,1.4,fr=S,fw=.2,o=-1.65)
    # Bowling Green front, with the four seated Continents
    F=max(edges(R,30),key=lambda e:e[0].n.x)[0]; 
    F=next((f for f,l in edges(R,30) if f.n.x>.9),F); h.fb(F,-7,7,0,3.4,0,6.8,S); h.win(F,0,1.6,16.8,6,mat('h_dark',C['dark'],.5),'arch',S,.9,2.6); h.fb(F,-9,9,0,2.6,21.4,28.6,L); h.fb(F,-9.4,9.4,0,3,28,29.2,S); h.steps(F,-9,9,3,14,.2,.6,2.8,S,.5)
    for u in(-26,-12.5,12.5,26): X,Y,_=F.P(u,5.4,0); h.d.box((X,Y,1.4),(4,4,4.4),S); blob(h,RIDER+[(0,0,1.75,.62,.62,.42),(-.45,0,2.3,.25,.5,.7),(.45,0,1.1,.4,.5,.5)],S,.14,z=(X,Y,2.4),k=1.75)
    h.done()
def spruce8():
    h=H('spruce8'); M_=mat('h_gehry','#c3c9cd',.32,.85); B=fac(0,'#a8644a'); g=mat('h_citig','#2b3a44',.12,.35)
    for p in h.S['parts']:
        r=[tuple(q) for q in p['r']]; z=p['z1']
        if z<40: h.ext(r,0,24,B); continue
        # rippled steel: every wall is a strip whose depth waves with height and along the wall
        r=ccw(r); h.ext(grow(r,-1.2),20,z-1,g)
        for a,c in zip(r,r[1:]+r[:1]):
            Lq=math.dist(a,c)
            if Lq<2: continue
            t=((c[0]-a[0])/Lq,(c[1]-a[1])/Lq); n=(t[1],-t[0]); nu=max(2,int(Lq/2.6)); nz=int((z-24)/7.6)
            def P(i,j):
                u=Lq*i/nu; k=24+(z-24)*j/nz; w=(1.15*math.sin(u*.55+2.2*math.sin(k*.028)+a[0]*.3)+.6*math.sin(k*.05+u*.23+a[1]))*min(1,2*min(u,Lq-u)/3) if z>150 else .3; return (a[0]+t[0]*u+n[0]*w,a[1]+t[1]*u+n[1]*w,k)
            fl=mat('h_gehryw','#2f3b45',.15,.4)
            for i in range(nu):
                for j in range(nz): h.b.quad([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],M_)
                if i%1==0:
                    for j in range(nz):
                        A,B_,C_,D_=P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1); f=lambda x,y,o=.14:tuple((A[q]*(1-x)+B_[q]*x)*(1-y)+(D_[q]*(1-x)+C_[q]*x)*y+(n[q]*o if q<2 else 0) for q in range(3))
                        for y in(.12,.62): h.b.quad([f(.14,y),f(.86,y),f(.86,y+.26),f(.14,y+.26)],fl)
    h.done()
def glassT(k,t,cap=None,step=4.2,z0=0):
    h=H(k); g=cur(6,t); A=mat('h_alup','#cfd6da',.38,.6); h.parts(lambda p:g)
    for p in h.S['parts']:
        if p['z1']>150: r=[tuple(q) for q in p['r']]; h.piers(r,20,p['z1'],step,.16,.22,A,4); h.cor(r,p['z1']-1,1.4,.15,A)
    return h,A
def wtc3():
    h,A=glassT('wtc3','8fa3b0',step=6); 
    for x in(-9.2,48.6):   # the K braces on the east and west faces
        F=Face(x,-1,-1 if x<0 else 1,0)
        for z in range(76,330,34): h.b.tube(F.P(-18,.3,z),F.P(0,.3,z+17),.7,A,4,cap=False); h.b.tube(F.P(0,.3,z+17),F.P(-18,.3,z+34 if z+34<350 else 350),.7,A,4,cap=False); h.b.tube(F.P(18,.3,z),F.P(0,.3,z+17),.7,A,4,cap=False); h.b.tube(F.P(0,.3,z+17),F.P(18,.3,z+34 if z+34<350 else 350),.7,A,4,cap=False)
    h.done()
def wtc4(): glassT('wtc4','b4c0c8',step=8)[0].done()
def wtc7(): glassT('wtc7','a0b4bf',step=1.6)[0].done()
def wall40():
    h=H('wall40'); L=fac(5,'#cbbd9f'); S=st('lime'); Cu=mat('h_w40','#5f9c84',.6); h.ext(h.ring,0,80,L); h.parts(lambda p:L,lambda p:p['z1']>=255)
    for p in h.S['parts']:
        r=[tuple(q) for q in p['r']]
        if 85<p['z1']<240: h.cor(r,p['z1']-1.4,1.6,.5,S); h.piers(r,p['z1']-30,p['z1']+1,3.6,.8,.4,S,8)
    r=[(-.1,-11.5),(23.4,-11.5),(23.4,12),(-.1,12)]; h.pyr(r,230,262,Cu,.16); h.b.lathe([(2.3,262),(2.3,267),(2.8,267.4),(.9,271),(.25,274),(.05,283)],(11.6,.25,0),Cu,8,smooth=False)
    for F in h.faces(-.1,-11.5,23.4,12).values(): 
        for u in(-5.5,0,5.5): h.fb(F,u-1.3,u+1.3,-5,-.6,231,236,S,h.b); h.ped(F,u-1.6,u+1.6,-5,-.5,236,2.4,Cu,h.b)
    F=Face(8,-29.6,0,-1); 
    for F,l in edges(h.ring,20): bays(h,F,rng(-l,l,round(2*l/6)),[(.4,7),(8.4,13)],3.8,LIT(),fr=S,mul=1); h.fb(F,-l,l,0,.7,14,15.4,S)
    h.done()
def pine70():
    h=H('pine70'); L=fac(5,'#b99c78'); S=mat('h_p70','#d8cbb0',.8); G=mat('LITpine','#eaf2f4',.2,0,.8); 
    for p in h.S['parts']:
        r=[tuple(q) for q in p['r']]; z=p['z1']; m=L if z<=250 else st('steel',.3,.8); 
        if z<255: h.ext(r,p['z0'],z,m)
        if z<=250: h.cor(r,z-1.6,2,.35,S)
    c=(5.4,.3); h.b.lathe([(6.2,250),(5.2,256),(4,259)],(*c,0),S,8,smooth=False); h.b.lathe([(3.9,256),(3.9,263)],(*c,0),G,8,smooth=False); h.b.lathe([(4.2,263),(2.6,267),(.5,270),(.28,280),(.05,290)],(*c,0),st('steel',.3,.8),8)
    h.ext(h.ring,0,40,L)
    for F,l in edges(h.ring,20): bays(h,F,rng(-l,l,round(2*l/6)),[(.4,7)],3.8,LIT(),fr=S,mul=1); h.fb(F,-l,l,0,.5,8,9.4,S)
    h.done()
def intrepid():
    h=H('intrepid',z=0); g=mat('h_navy','#8b949b',.6,.2); D=mat('h_deck2','#4d5256',.9); r=ccw(h.ring); z0,z1=13,16.4
    hull=[(-134,-6),(-118,-13),(-60,-16),(60,-16),(118,-11),(131,-3),(131,3),(118,9),(60,12.5),(-60,14),(-118,11),(-134,4)]; low=[(x*.965,(y+2)*.8-1.6) for x,y in hull]; loft2(h,ccw(low),ccw(hull),-1.5,z0,g); h.b.poly(r,z0,z1,g,D); h.b.quad([(-125,-.4,z1+.03),(125,-.4,z1+.03),(125,.6,z1+.03),(-125,.6,z1+.03)],st('white'))
    b=h.b; b.box((7,-15,z1+4),(34,7,8),g); b.box((8,-15,z1+10),(24,6,5),g); b.box((10,-15,z1+14),(13,5,4),g); b.lathe([(3.4,z1+12),(3,z1+20)],(-1,-15,0),g,14); b.tube((11,-15,z1+15),(11,-15,z1+34),.7,g,8,r2=.3)
    for z in(24,28,31): b.box((11,-15,z1+z),(6-z*.1,.4,.4),g); b.box((11,-15,z1+z),(.4,5,.4),g)
    b.box((14,-15,z1+27),(.5,7,3.4),mat('h_radar','#5f676d',.6)); h.text(Face(7,-18.6,0,-1),8,.05,z1+4,'11',4.4,st('white'),b=h.b); h.text(Face(7,-11.4,0,1),8,.05,z1+4,'11',4.4,st('white'),b=h.b)
    j=mat('h_jetg','#6b757d',.5,.3)
    for i in range(16):
        x=-112+i*13.5+(28 if i>8 else 0); y=(6,-6)[i%2]; 
        if x>122 or -14<x<32 and y<0: continue
        d=h.d; d.loft([((0,0,0),.1,.1)],j,4) if 0 else None; d.tube((x-6,y,z1+2),(x+4,y,z1+2),.75,j,8); d.tube((x+4,y,z1+2),(x+7.4,y,z1+1.8),.75,j,8,r2=.08); d.quad([(x-3.4,y-5,z1+1.9),(x-1.6,y-5,z1+1.9),(x+2.4,y,z1+1.9),(x-3.4,y,z1+1.9)],j); d.quad([(x-3.4,y,z1+1.9),(x+2.4,y,z1+1.9),(x-1.6,y+5,z1+1.9),(x-3.4,y+5,z1+1.9)],j); d.quad([(x-6.6,y,z1+2.4),(x-4,y,z1+2.4),(x-5.8,y,z1+5.2),(x-7,y,z1+5.2)],j); [d.tube((x+q,y,z1),(x+q,y,z1+1.6),.12,st('dark'),4) for q in(-3,4)]
    # the space shuttle's grey pavilion on the stern
    h.b.lathe([(11,-22),(11,22)],(-108,0,z1-5),mat('h_pav','#c9ced1',.5),20,'X'); h.done()
def esbx():
    """extra carving for the Empire State Building: eagles, mooring mast fins, antenna"""
    h=H('esb'); h.k='esbx'; A=st('steel',.3,.85); 
    F=Face(64.9,0,1,0); S=st('lime'); h.fb(F,-9,9,0,.9,0,17,S); h.win(F,0,.3,13.6,7,LIT(),fr=S,mul=3,trans=4,o=1); h.text(F,0,1.0,14.6,'EMPIRE STATE',1.1,GOLD()); h.cols(F,(-5.6,5.6),1.6,0,14,.7,S,'dor',12)
    for u in(-5.6,5.6): h.d.box(F.P(u,1.8,15.4),(1.6,1.8,2),S)
    for F,l in edges(h.ring,30): 
        U=rng(-l,l,round(2*l/7)); 
        if F.n.x>.9: U=[u for u in U if abs(u)>10]
        bays(h,F,U,[(.4,5)],5.4,LIT(),fr=st('dark'),fw=.25,o=.12); h.fb(F,-l,l,0,.5,5.4,6.4,st('dark'))
    h.done()
ALL3=[met,amnh,low,butler,apollo,nyse,fedhall,trinity,woolworth,municipal,cityhall,dakota,sanremo,opera,geffen,koch,lincfount,dtwc,castle,stjohn,grant,riverside,custom,spruce8,wtc3,wtc4,wtc7,wall40,pine70,intrepid,esbx]
