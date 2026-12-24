from hk import *
def flatiron():
    h=H('flatiron'); S=mat('h_flat','#cbb995',.85); T=fac(3,'#c6b48f'); R=h.ring
    h.ext(R,0,18,blank('#bdb093')); h.ext(R,18,71,T); h.ext(R,71,82,blank('#c6b48f'))
    for i in range(12): h.cor(R,1.2+i*1.45,.22,.14,S)
    for z,t,o in((5.6,.7,.55),(17.6,1.1,.9),(21.5,.5,.35),(64.5,.6,.5),(70.2,1,.9),(81.2,.9,1.0)): h.cor(R,z,t,o,S)
    h.cor(R,82.1,.7,1.9,S); h.cor(R,82.8,1.1,2.5,S); h.cor(R,83.9,.5,2.1,S); h.ext(grow(R,-.5),84.4,86.6,S); h.cor(R,86.2,.5,-.1,S)
    for F,l in edges(R,6):
        n=round(2*l/4.4); U=rng(-l,l,n); bays(h,F,U,[(72,80.4)],2.7,kind='arch',fr=S,fw=.35,mul=1,trans=1); pil(h,F,rng(-l-2.2,l+2.2,n+1),71.2,81,.8,.45,S); bays(h,F,U,[(.4,5)],3.4,LIT(),fr=S,fw=.25); bays(h,F,U,[(6.8,10),(11.2,16.6)],2.3,fr=S,fw=.25,mul=1)
        for i in range(int(2*l/1.3)): u=-l+(i+.5)*1.3; h.fb(F,u-.3,u+.3,0,1.8,81.6,82.2,S)
        if l>15:
            for u in rng(-l+5,l-5,3): 
                for z in(24,): h.fb(F,u-2.6,u+2.6,0,.8,z,63,T,h.b)
    N=Face(-10.7,27.75,0,1); h.win(N,0,.2,5,2.6,LIT(),fr=S,fw=.2); 
    for z in range(20,68,4): h.win(N,0,z,z+2.6,1.8,fr=S,fw=.2)
    # the glass "cowcatcher" shop at the prow
    h.d.poly(ccw([(-13.6,27.4),(-7.6,27.4),(-9,31),(-10.7,32),(-12.4,31)]),0,3.8,mat('h_cow','#8f9a9c',.3,.3)); h.done()
def stpat():
    h=H('stpat'); L=blank('#d6d2c6'); S=mat('h_goth','#d9d6cb',.85); Rf=st('slate'); W=mat('h_stain','#22304d',.2,.2); Cu=mat('h_verd','#7f9f92',.7)
    h.ext(h.ring,0,15,L,Rf); h.cor(h.ring,14.4,.8,.4,S)
    def nave(x0,y0,x1,y1,ax): h.rect(x0,y0,x1,y1,0,29,L); h.gable(x0,y0,x1,y1,29,38,Rf,L,ax); (h.b.box(((x0+x1)/2,(y0+y1)/2,38.4),(x1-x0,.3,1.2) if ax=='x' else (.3,y1-y0,1.2),S))
    nave(-46,-7.6,42,7.6,'x'); nave(-3.6,-22.6,18.6,22.6,'y'); h.d.tube((8,0,38),(8,0,46),.7,Cu,6,r2=.05)
    for s in(-1,1):
        F=Face(0,s*7.6,0,s); G=Face(0,s*18.95,0,s)
        for x in rng(-38,-4,5):
            u=x if s<0 else -x; h.win(F,u,17,27.5,3.4,W,'point',S,.35,.25,mul=2); h.win(G,u,2.8,12.4,3.4,W,'point',S,.4,.3,mul=2)
        for i in range(6):
            x=-38+i*6.8; u=x if s<0 else -x; h.fb(G,u-.8,u+.8,0,1.9,0,13.4,S); x_,y_,_=G.P(u,1.1,0); h.pin(x_,y_,13,1.3,8,S); h.d.tube((x_,y_,15.4),(*F.P(u,0,0)[:2],22),.42,S,4)
        T=Face(7.5,s*22.75,0,s); h.win(T,0,11,27,7,W,'point',S,.7,.5,mul=5,trans=1); h.win(T,0,.3,8,3.6,st('brown'),'point',S,.8,.9); h.ped(T,-11,11,0,.6,29,9.4,S)
        for u in(-10.4,10.4): x_,y_,_=T.P(u,.6,0); h.pin(x_,y_,0,2.2,36,S)
    # the Fifth Avenue front
    F=Face(-47.1,0,-1,0); h.win(F,0,16.5,29.5,10.6,L,'arch',S,.5,.4); R=4.7; c=23.6
    h.d.quad([F.P(R*math.cos(t),.35,c+R*math.sin(t)) for t in np.linspace(0,2*math.pi,33)[:-1]],W); h.d.torus(F.P(0,.4,c),R,.45,S,32,6,'X'); h.d.torus(F.P(0,.4,c),R*.35,.2,S,16,5,'X')
    for i in range(12): t=math.pi*i/6; h.d.tube(F.P(R*.35*math.cos(t),.4,c+R*.35*math.sin(t)),F.P(R*math.cos(t),.4,c+R*math.sin(t)),.13,S,4); h.d.torus(F.P(R*.75*math.cos(t+.26),.42,c+R*.75*math.sin(t+.26)),.72,.1,S,10,4,'X')
    h.ped(F,-8,8,0,.8,29.6,10,S); h.pin(-47.2,0,38.4,1.2,6,S)
    for u in(-14.9,0,14.9):
        w=5.2 if u==0 else 3.7; t=12.5 if u==0 else 10
        for q in range(4): h.win(F,u,.3 if q<3 else .3,t-q*.75,w-q*.55,mat('h_bronzed','#5e4a33',.5,.6) if q==3 else False,'point',S,.35,.95-q*.24,o=.95-q*.24)
        h.ped(F,u-w*.85,u+w*.85,0,1.1,t-1.5,w*1.15,S)
    for i in range(13): h.win(F,-7.2+i*1.2,14,16.4,.7,W,'point',S,.12,.15)
    for s in(-1,1):
        x,y=-42.7,s*14.9; h.rect(x-4.4,y-4.2,x+4.4,y+4.2,0,50,L)
        for nx,ny in((-1,0),(1,0),(0,s)):
            G=Face(x+nx*4.4,y+ny*4.2,nx,ny)
            for z0,z1,w in((17,28,3.2),(31,47,3.4)): h.win(G,0,z0,z1,w,W if z0<30 else st('dark'),'point',S,.45,.3,mul=2,trans=2)
            h.ped(G,-3.4,3.4,0,.5,47,6,S)
        for a in(-1,1):
            for b in(-1,1): h.fb(Face(x+a*4.4,y+b*4.1,0,b),-.8,.8,-1,.6,0,49,S,h.b); h.pin(x+a*4.3,y+b*4.1,48,1.7,15,S,h.b)
        for z in(15,29.6,49): h.corr(x-4.4,y-4.2,x+4.4,y+4.2,z,.8,.5,S)
        # octagon lantern and the traceried spire
        h.b.lathe([(4.3,50),(4.1,62)],(x,y,0),L,8,smooth=False); h.b.lathe([(4.7,62),(4.7,63),(3.9,63.4),(2.9,73),(2.95,73.6),(2.7,74),(1.55,87),(1.6,87.5),(.3,99),(.05,100.6)],(x,y,0),S,8,smooth=False); h.b.box((x,y,102),(.25,.25,3),S); h.b.box((x,y,102.3),(.25,1.4,.25),S)
        for i in range(8):
            t=math.pi*(i+.5)/4; q=4.3*math.cos(math.pi/8); G=Face(x+q*math.cos(t),y+q*math.sin(t),math.cos(t),math.sin(t)); h.win(G,0,51.5,60,1.7,st('dark'),'point',S,.25,.2); h.ped(G,-1.5,1.5,0,.4,61,5,S)
            t=math.pi*i/4
            for k in range(9): z=65+k*3.6; r=3.75-(z-63.4)*.101; h.d.ball((x+r*math.cos(t),y+r*math.sin(t),z),(.32,.32,.4),S,5,4)
    h.steps(F,-19,19,0,4,.3,.6,.9,S,1); A=[(math.cos(t),math.sin(t)) for t in np.linspace(-1.35,1.35,5)]
    for cx,sy in A: h.win(Face(39.6+7.4*cx,7.4*sy,cx,sy),0,5,24,2.6,W,'point',S,.35,.3,mul=1); 
    h.done()
def nypl():
    h=H('nypl'); L=blank('#dcd6c8'); S=st('marble'); Cu=mat('h_verd','#7f9f92',.7); R=h.ring
    for p in h.S['parts']: 
        r=[tuple(q) for q in p['r']]; z=p['z1']; 
        if z<20: continue
        if p['rh']: h.ext(r,0,z-p['rh'],L); q=grow(r,.5); h.pyr(q,z-p['rh'],z,Cu if z>30 else st('slate'),.35); h.cor(r,z-p['rh']-.6,.9,.8,S)
        else: h.ext(r,0,z,L)
    h.cor(R,5,.6,.4,S); h.cor(R,17.6,1.0,.6,S); h.cor(R,18.6,.8,1.3,S)
    F=Face(43.4,-1.7,1,0)   # Fifth Avenue portico
    h.fb(F,-16,16,-6,1.2,0,5,S); h.fb(F,-16,16,-6,.4,5,19,L)
    for u in(-9.6,0,9.6): h.win(F,u,5.2,16.4,5.4,GLASS() if u else mat('h_dark',C['dark'],.5),'arch',S,.7,.6,mul=2,o=.5); 
    for u in(-9.6,0,9.6): h.win(F,u,5.2,10,2.6,mat('h_bronzed','#5e4a33',.5,.6),o=.7)
    h.cols(F,[-14.6,-13,-5.6,-4,4,5.6,13,14.6],1.6,5,16.8,.72,S,'cor',14); h.fb(F,-15.8,15.8,0,2.8,4.4,5.2,S); h.ent(F,-15.8,15.8,-2,2.6,16.8,2.4,S)
    h.fb(F,-15.4,15.4,-5,1.6,19.2,23.4,L,h.b); h.fb(F,-15.8,15.8,-5,2.0,23.2,24,S)
    for u in(-13.8,-4.8,4.8,13.8): x,y,_=F.P(u,2.1,0); h.fig(x,y,19.4,3.4,S)
    for u in(-9.4,0,9.4): h.fb(F,u-3.4,u+3.4,1.6,1.75,20.2,22.6,st('grey'))
    h.steps(F,-15,15,2.8,16,.29,.55,4.6,S,.4); 
    for s in(-1,1):
        x,y,_=F.P(s*19.5,14.5,0); h.b.box((x,y,.8),(7.2,3,3.6),S); m=mat('h_lion','#d9b9a8',.8); blob(h,LION,m,.13,z=(x,y,2.6),k=1.35)
        W=Face(37.1,s*36-0.3 if s>0 else -36,1,0); l=18.6; U=rng(-l,l,7); pil(h,W,rng(-l-2.65,l+2.65,8),5.6,17.4,1.1,.8,S); bays(h,W,U,[(6.4,12)],2.3,kind='arch',fr=S); bays(h,W,U,[(13.4,16.4),(1.4,4.2)],2,fr=S); h.ped(W,-l,-l+7,0,1,19,2.4,S); h.ped(W,l-7,l,0,1,19,2.4,S)
    for F,l in edges(R,30):
        if F.n.x>.9: continue
        n=round(2*l/5.4); U=rng(-l,l,n)
        if F.n.x<-.9:
            U=rng(-l+2,l-2,14); h.d.b=None; bays(h,F,U,[(4,16.6)],1.7,fr=S,fw=.2,trans=5); G=Face(-42.8,-2.7,-1,0); bays(h,G,rng(-46,46,9),[(22,28)],5.4,kind='arch',fr=S,mul=2)
        else: bays(h,F,U,[(6.4,12)],2.3,kind='arch',fr=S); bays(h,F,U,[(13.4,16.4),(1.4,4.2)],2,fr=S); pil(h,F,rng(-l-2.7,l+2.7,n+1),5.6,17.4,.9,.45,S)
    h.done()
def unsec():
    h=H('unsec'); g=cur(8,'7fa39a'); W=mat('h_vermont','#e0ded6',.7); x0,x1,y0,y1=-10.7,10.7,-45,45; w=st('white')
    h.ext(sq(x0,y0+1,x1,y1-1),0,154.6,g); h.rect(x0-.5,y0,x1+.5,y0+1.4,0,156.3,W); h.rect(x0-.5,y1-1.4,x1+.5,y1,0,156.3,W)
    for z0,z1 in((0,5.5),(20,23),(61,64),(101,104),(149,156)): 
        for s in(-1,1): h.fb(Face(s*10.7,0,s,0),-43.6,43.6,0,.35,z0,z1,mat('h_louv','#4f5a58',.6),h.b)
    for s in(-1,1):
        F=Face(s*10.7,0,s,0)
        for u in rng(-43.6,43.6,31): h.fb(F,u-.07,u+.07,0,.38,5,156,mat('h_alu','#b8bfbf',.4,.7),h.b)
        for z in range(10,150,4): h.fb(F,-43.6,43.6,0,.2,z,z+.35,mat('h_alu','#b8bfbf',.4,.7))
    h.done()
def unga():
    h=H('unga'); W=mat('h_vermont','#e0ded6',.7); L=blank('#d9d5c8'); 
    # General Assembly: concave walls and a roof that dips to the dome
    r=[(-6.1,112),(-75.3,111.6),(-71.3,89.6),(-66.9,54.5),(-65.7,24.9),(-65.8,-4.5),(-16.4,-4.5),(-16.7,31.6),(-16.4,47),(-12.9,78.5)]; top=lambda y:15.5+13.5*((y-46)/60)**2 if y>46 else 15.5+5*((y-46)/50)**2
    r=ccw(r); n=len(r); u=0; P=[]
    for i in range(n):
        a,b=r[i],r[(i+1)%n]; k=max(1,int(math.dist(a,b)/8))
        for q in range(k): P.append((a[0]+(b[0]-a[0])*q/k,a[1]+(b[1]-a[1])*q/k))
    loft2(h,P,P,-4,[top(p[1]) for p in P],W)
    ys=np.linspace(-4.5,112,24)
    def xs(y): q=shapely.Polygon(r).intersection(shapely.LineString([(-200,y),(200,y)])); return q.bounds[0],q.bounds[2]
    for a,b in zip(ys,ys[1:]): A,B=xs(min(max(a,-4.4),111.5)),xs(min(b,111.5)); h.b.quad([(A[0],a,top(a)),(A[1],a,top(a)),(B[1],b,top(b)),(B[0],b,top(b))],mat('h_garoof','#a9aca6',.8))
    h.dome(-39.8,55.2,16,17,11,mat('h_gadome','#9fb0a8',.5)); 
    N=Face(-40.7,111.85,0,1)
    for i in range(14): h.fb(N,-32+i*4.6,-31.2+i*4.6,0,.9,1,27,W)
    h.fb(N,-32.6,30,0,.2,1,24,GLASS()); S=Face(-41,-4.6,0,-1); h.fb(S,-23,23,0,.2,1,17,GLASS()); 
    for i in range(11): h.fb(S,-23+i*4.55,-22.5+i*4.55,0,.8,0,18,W)
    for x0,y0,x1,y1,z in((-16.8,5.6,1.2,31.6,18),(1,-77.6,56.8,46,20),(3.2,-70.6,42.4,36.1,23)): h.rect(x0,y0,x1,y1,0,z,cur(8,'9fb8b0'))
    h.done()
def unflags():
    h=H('unflags',SITE['unga']['o'],SITE['unga']['a']); c=['#b3202a','#1f3f8f','#e7c33a','#1d7a45','#e8e8e8','#d96b1f','#2b8fc4','#101010','#7a1f5c']; h.z=gz(*h.w(-112,20))
    for i in range(48): 
        y=-112+i*5; X,Y=h.w(-113,y); z=gz(X,Y)-h.z; h.d.tube((-113,y,z-.5),(-113,y,z+11.5),.08,st('white'),6,cap=False)
        for q in range(2): h.d.quad([(-113,y,z+11.3-q),( -110.4,y+.35,z+11.2-q),(-110.4,y+.35,z+10.2-q),(-113,y,z+10.3-q)],mat('flag_'+c[(i*4+q*5)%9][1:],c[(i*4+q*5)%9],.9))
    h.done()
def seagram():
    h=H('seagram'); g=cur(7,'b0874a'); B=mat('h_brz','#5b4128',.45,.55); P=h.S['parts']
    for i,p in enumerate(P):
        r=[tuple(q) for q in p['r']]; z0=0
        if p['z1']==20: h.ext([(4,-29.9),(30.6,-29.9),(30.6,29.8),(4,29.8)],0,20,g); continue
        if p['z1']>150: h.ext(grow(r,-3),0,8,GLASS()); h.ext(r,8,152,g); h.ext(r,152,161.7,B); h.piers(r,8,161.7,1.55,.14,.35,B,4); [h.fb(F,u-.5,u+.5,-1,0,0,8,B,h.b) for F,l in edges(r,8) for u in rng(-l,l,max(2,round(2*l/8.5))+0)]
        else: h.ext(r,0,p['z1'],g)
    for s in(-1,1): h.b.box((-52,s*17,.2),(22,12,.9),mat('h_pinkg','#b59b92',.6)); h.b.box((-52,s*17,.68),(20,10,.06),mat('h_pool','#2f4a52',.1))
    h.done()
def citi():
    h=H('citi'); A=mat('h_alup','#cfd6da',.38,.6); G=mat('h_citig','#2b3a44',.12,.35); x0,y0,x1,y1=-54.9,-30.8,-5.1,19.2
    # square tower raised 35 m on four piers under the middles of its sides, with a 45 degree crown
    h.rect(x0,y0,x1,y1,35,235,G); n=52
    for i in range(n): z=35+i*200/n; h.corr(x0,y0,x1,y1,z,1.9,.22,A)
    h.b.quad([(x0,y0,235),(x1,y0,235),(x1,y1-3.5,281.5),(x0,y1-3.5,281.5)],A); h.b.quad([(x0,y1-3.5,281.5),(x1,y1-3.5,281.5),(x1,y1,281.5),(x0,y1,281.5)],A); h.b.quad([(x1,y1,235),(x0,y1,235),(x0,y1,281.5),(x1,y1,281.5)],A)
    for x,o in((x0,1),(x1,0)): Q=[(x,y0,235),(x,y1,235),(x,y1,281.5),(x,y1-3.5,281.5)]; h.b.quad(Q[::-1] if o else Q,A)
    cx,cy=(x0+x1)/2,(y0+y1)/2
    for x,y in((cx,y0+3.7),(cx,y1-3.7),(x0+3.7,cy),(x1-3.7,cy)): h.rect(x-3.6,y-3.6,x+3.6,y+3.6,0,35,A)
    h.ext(cham(cx-9,cy-9,cx+9,cy+9,4),0,35,G)
    for z in range(4,34,4): 
        for x,y in((cx,y0+3.7),(cx,y1-3.7),(x0+3.7,cy),(x1-3.7,cy)): h.corr(x-3.6,y-3.6,x+3.6,y+3.6,z,.25,.06,st('dark'))
    h.parts(lambda p:cur(9),lambda p:p['z1']>=35 and p['z0']>0 or p['z1']==35 or p['z1']==55); h.done()
def citi2():
    h=H('citi2'); m=mat('h_petg','#b9a99b',.8); r=[(-20,-4),(-3,-6.5),(-1,12),(-17,14.3)]; h.ext(r,0,6,m); loft2(h,r,[(-14,2),(-9,1),(-8,8),(-13,9)],6,[24,20,24,26],m,m); h.win(Face(-11,-5.4,-.13,-1),0,1,16,1.5); h.rect(-1,-7,22,14,0,7,m); h.done()
def hearst():
    h=H('hearst'); L=fac(3,'#d0c4a6'); S=st('lime'); h.ext(h.ring,0,28,L); h.cor(h.ring,27.6,1.2,1.1,S); h.cor(h.ring,8,.6,.5,S); x0,x1,y0,y1=-27.9,23.5,-19.5,20.2
    for F,l in edges(h.ring,20):
        for u in(-l+6,l-6): h.fb(F,u-1.6,u+1.6,0,1.2,0,9,S); h.cols(F,(u-1,u+1),1.9,9,24,.55,S,'dor',10); h.fb(F,u-1.5,u+1.5,0,2.6,24,25,S); x,y,_=F.P(u,1.6,0); h.fig(x,y,25,4.5,S)
    g=cur(6,'9fb0b8'); T=mat('h_hsteel','#c8cdd0',.3,.8); N=10; H0=28; dz=(182-H0)/N; c=5.2
    def ring(k): return cham(x0,y0,x1,y1,c if k%2 else .02)
    for k in range(N): loft2(h,ring(k),ring(k+1),H0+k*dz,H0+(k+1)*dz,g)
    h.b.quad([(*p,182) for p in ring(N)],mat('roof','#6d6962',.9))
    for F,L_,m in((Face((x0+x1)/2,y0,0,-1),(x1-x0)/2,4),(Face((x0+x1)/2,y1,0,1),(x1-x0)/2,4),(Face(x0,(y0+y1)/2,-1,0),(y1-y0)/2,3),(Face(x1,(y0+y1)/2,1,0),(y1-y0)/2,3)):
        w=2*L_/m; 
        for k in range(N):
            z,zz=H0+k*dz,H0+(k+1)*dz
            if k: 
                l=L_-(c if k%2 else 0); h.b.tube(F.P(-l,.1,z),F.P(l,.1,z),.4,T,4,cap=False)
            for i in range(m):
                a,b,mid=-L_+i*w,-L_+(i+1)*w,-L_+(i+.5)*w; a=max(a,-L_); lo,hi=(z,zz) if k%2==0 else (zz,z); h.b.tube(F.P(a,.1,lo),F.P(mid,.1,hi),.55,T,4,cap=False); h.b.tube(F.P(b,.1,lo),F.P(mid,.1,hi),.55,T,4,cap=False)
    h.done()
def hy30():
    h=H('hy30'); g=cur(6,'a6b0b6'); T=mat('h_alup','#cfd6da',.38,.6); h.parts(lambda p:cur(6,'98a2a8'),lambda p:p['z1']>=150 or p['rh'])
    a0,a1=sq(-58.5,-17,9,28),[(-57,-13),(-21,-14),(-19,27),(-54,28)]; h.ext(a0,0,40,g); loft2(h,a0,a1,40,[368,395,388,362],g,g)
    b0,b1=sq(-52,-29.2,16,20.2),[(-50,-28),(-4,-28),(-3,19),(-50,19)]; h.ext(b0,0,100,g); loft2(h,b0,b1,100,[300,322,322,300],g,g)
    for r0,r1,z0,z1 in((a0,a1,40,362),(b0,b1,100,300)):
        for z in range(z0+18,z1,24): t=(z-z0)/(z1-z0); q=[((p[0]+(s[0]-p[0])*t),(p[1]+(s[1]-p[1])*t)) for p,s in zip(r0,r1)]; h.cor(q,z,1.0,.12,T)
    # Edge, the triangular deck 335 m up
    D=st('dark'); r=ccw([(-12,15.7),(-48.4,-19),(8.4,-19.5)]); r=[(-30,-19),(8.4,-32),(8.4,-10),(-4,2),(-30,2)]; h.b.poly(ccw(r),333,337,D,mat('h_deck','#8c9196',.6)); h.b.poly(ccw(grow(r,-.4)),337,340,mat('h_edgeg','#b9cdd6',.05,.2)); h.done()
def boa():
    h=H('boa'); g=cur(6,'b8c8cc'); T=mat('h_alup','#cfd6da',.38,.6); r=[tuple(p) for p in h.S['parts'][2]['r']]; h.ext(r,0,30,g); h.rect(27,-30.8,65.5,30.4,0,15,g); h.cor(r,29.4,.8,.4,T)
    a,b=sq(-7.5,2,64,28.2),[(-7,4),(54,3),(52,17),(6,28)]; h.ext(a,0,80,g); loft2(h,a,b,80,[250,245,239,250],g,g)
    a,b=sq(-11.8,-24.3,58.4,3.4),[(1,-13),(44,-24),(58,2),(3,3)]; h.ext(a,0,80,g); loft2(h,a,b,80,[257,262,288,252],g,g)
    h.b.tube((27,-6,255),(27,-6,366),1.6,st('steel',.3,.8),6,r2=.15); 
    for s in range(4): t=s*math.pi/2; h.b.tube((27+4*math.cos(t),-6+4*math.sin(t),250),(27,-6,330),.25,st('steel',.3,.8),4)
    h.done()
def p432():
    h=H('p432'); W=mat('h_p432','#dedcd6',.7); x0,y0,x1,y1=-9.6,-21.7,19.2,6.9; N=84; dz=425.5/N; G=mat('h_p4g','#33434f',.1,.4); D=st('dark'); n=6
    i=0
    while i<N:
        k=min(12,N-i); h.rect(x0+.7,y0+.7,x1-.7,y1-.7,i*dz,(i+k)*dz,G,G); i+=k
        if i+2<=N: h.rect(x0+5,y0+5,x1-5,y1-5,i*dz,(i+2)*dz,D,D); i+=2
    for i in range(N+1): h.corr(x0,y0,x1,y1,i*dz-.9 if i else 0,1.75,0,W)
    for F in h.faces(x0,y0,x1,y1).values():
        w=(x1-x0 if abs(F.n.y)>.5 else y1-y0)/2
        for q in range(n+1): u=-w+2*w*q/n; u=min(max(u,-w+.8),w-.8); h.fb(F,u-.8,u+.8,-.75,0,0,425.5,W,h.b)
    h.rect(-19,-21.7,x0,21.8,0,14,cur(9)); h.rect(x0,8,19,21.8,0,30,cur(9)); h.done()
def cpt():
    h=H('cpt'); g=cur(6,'9aa8b2'); T=mat('h_alup','#cfd6da',.38,.6); h.parts(lambda p:g if p['z1']>50 else fac(5,'#c9c4b8'))
    for p in h.S['parts']:
        if p['z1']>150:
            r=[tuple(q) for q in p['r']]
            for z in range(60,int(p['z1']),30): h.cor(r,z,.9,.15,T)
            h.piers(r,45,p['z1'],4.6,.22,.3,T,4)
    h.b.box((18.6,8,474),(18,26,5),T); h.done()
def steinway():
    h=H('steinway'); g=cur(7,'9aa2a8'); W=mat('h_terr','#d8cfbd',.7); Z=mat('h_brz2','#8a6a3e',.4,.6); h.parts(lambda p:g)
    for p in h.S['parts']:
        if p['z1']<100: continue
        r=[tuple(q) for q in p['r']]; ys=[q[1] for q in r]; a,b=min(ys),max(ys); z=p['z1']
        for s in(-1,1): F=Face(s*9.1,(a+b)/2,s,0); w=(b-a)/2; h.fb(F,-w+.02,-w+.5,0,.55,0,z+1.5,W,h.b); h.fb(F,-.2,.2,0,.4,0,z+1.5,Z,h.b); h.fb(F,w-.45,w-.02,0,.55,0,z+1.5,W,h.b)
        h.fb(Face(0,a,0,-1),-9.2,9.2,-.3,.2,z,z+2.4,W,h.b)
    for y,n in((21.35,1),(-3.6,-1)): h.piers(sq(-9.1,-3.6,9.1,21.3),30,200,3,.25,.2,Z,15)
    h.rect(-9.1,-42,9.1,-21.3,0,28,fac(3,'#cfc3a8')); h.done()
def one57():
    h=H('one57'); C1=cur(6,'7f98b8'); C2=cur(6,'b4c2cf'); n=[0]
    def f(p): n[0]+=1; return C1 if n[0]%2 else C2
    h.parts(f); [h.piers([tuple(q) for q in p['r']],20,p['z1']-(p['rh'] or 0),3.4,.3,.12,mat('h_alup','#cfd6da',.38,.6),5) for p in h.S['parts'] if p['z1']>200]; h.done()
def jpm270():
    h=H('jpm270'); g=cur(7,'b09a80'); B=mat('h_jpmb','#7d6244',.38,.7)
    for p in h.S['parts']:
        r=[tuple(q) for q in p['r']]; z=p['z1']; h.ext(r,24,z,g); h.piers(r,24,z,4.2,.5,.45,B,4); h.cor(r,z-1.4,1.8,.5,B)
        ys=[q[1] for q in r]; xs=[q[0] for q in r]
        for s,y in((-1,min(ys)),(1,max(ys))):
            F=Face((min(xs)+max(xs))/2,y,0,s); w=(max(xs)-min(xs))/2
            for k in range(int((z-24)//50)): a=24+k*50; h.b.tube(F.P(-w,.5,a),F.P(w,.5,a+50),.45,B,4,cap=False); h.b.tube(F.P(w,.5,a),F.P(-w,.5,a+50),.45,B,4,cap=False)
    # lifted on fans of bronze columns
    h.rect(-40,-20,40,20,0,24,GLASS())
    for x in(-36,-12,12,36):
        for s in(-1,1):
            for q in(-2,-1,0,1,2): h.b.tube((x,s*22,0),(x+q*5.4,s*25,24.5),.7,B,6)
    for s in(-1,1):
        for y in(-12,12):
            for q in(-2,-1,0,1,2): h.b.tube((s*44,y,0),(s*53,y+q*5,24.5),.7,B,6)
    h.done()
def mettower():
    h=H('mettower'); L=fac(3,'#d6d0c2'); S=st('marble'); W=blank('#d9d4c8'); x0,y0,x1,y1=-12.9,-11.3,12.9,11.3; r=sq(x0,y0,x1,y1); G=GOLD()
    h.ext(r,0,118,L); h.ext(r,118,150,W); 
    for z,t,o in((8,.8,.6),(20,.7,.5),(92,.8,.6),(117,1,.9),(124,.6,.5),(142,1.2,1.2),(148.6,1.6,1.8)): h.cor(r,z,t,o,S)
    for F in h.faces(*r[0],*r[2]).values():
        l=(x1-x0 if abs(F.n.y)>.5 else y1-y0)/2; h.fb(F,-6.6,6.6,0,.5,93.5,116.6,W,h.b); h.clock(F,0,105,4.05,S,.75,h.b); bays(h,F,rng(-l+1.6,l-1.6,5),[(126,139.6)],3.1,st('dark'),'arch',S,.35,.5,b=h.b); h.cols(F,rng(-l-.6,l+.6,6),.8,125,138,.42,S,'ion',8)
        for u in(-l+.9,l-.9): h.fb(F,u-.9,u+.9,0,.5,0,117,S,h.b)
    c=(0,0); q=grow(r,-1); h.ext(q,150,165,W); h.cor(q,164.2,1,.8,S); h.pyr(q,165,190,W,.42)
    for i,(f,z) in enumerate(((.86,171),(.74,176),(.62,181))):
        for F in h.faces(-11.9*f,-10.3*f,11.9*f,10.3*f).values(): bays(h,F,(-3.4*f,0,3.4*f),[(z-2,z+.6)],1.1,fr=S,fw=.3,b=h.b,o=.9)
    h.b.lathe([(4.6,190),(4.6,191)],(0,0,0),S,12,smooth=False); h.ringcols(0,0,3.7,8,191,198,.4,S,'dor'); h.b.lathe([(2.6,191),(2.6,198)],(0,0,0),mat('LITlan','#ffdf9a',.4,0,1.5),8); h.b.lathe([(4.5,198),(4.5,198.8),(3.9,199),(3.6,201.5),(2.4,204),(1.2,205.4),(.9,208),(.5,209),(.05,213)],(0,0,0),G,16); h.done()
def metbase():
    h=H('metbase'); h.parts(lambda p:fac(5,'#cfc8b8'),lambda p:p['z1']>=150); h.ext(h.ring,0,18.8,fac(3,'#cfc8b8')); h.cor(h.ring,18,1,.8,st('marble'))
    for p in h.S['parts']:
        if 100<p['z1']<150: h.cor([tuple(q) for q in p['r']],p['z1']-1,1.2,.5,st('marble'))
    h.done()
def nylife():
    h=H('nylife'); L=fac(3,'#cfc4ab'); S=st('lime'); G=GOLD(); h.parts(lambda p:L,lambda p:p['z1']>180)
    for p in h.S['parts']:
        r=[tuple(q) for q in p['r']]
        if p['z1']>180:
            h.ext(r,0,150,L); h.cor(r,149,1.4,.8,S); c=np.mean(r,0); h.pyr(r,150.4,181,G,.2,c); h.b.lathe([(2.2,181),(2.2,185),(2.8,185.3),(1.4,187),(.1,193)],(*c,0),G,8,smooth=False)
            for F,l in edges(r,7): h.win(F.shift(0,-2.4),0,152,159,3,st('dark'),'point',S,.5,1.6,b=h.b); 
        elif p['z1']<150: h.cor(r,p['z1']-1.2,1.5,.7,S); h.piers(r,max(0,p['z1']-14),p['z1']+1.4,3.4,.7,.45,S,6)
    for F,l in edges(h.ring,30):
        n=round(2*l/7.4); bays(h,F,rng(-l,l,n),[(.4,9.6)],4.6,LIT(),'arch',S,.6,.6,mul=2,trans=1)
    h.done()
def plaza():
    h=H('plaza'); W=fac(2,'#ddd9cc'); S=st('white'); Cu=mat('h_plz','#6f8f86',.7); B=blank('#d8d3c5'); R=h.ring; Z=61
    h.ext(R,0,14,B); h.ext(R,14,Z,W); 
    for z,t,o in((13.4,.9,.8),(18.4,.6,.5),(48,.9,1.1),(Z-1,1.3,1.6)): h.cor(R,z,t,o,S)
    q=miter(R,4.4); loft2(h,ccw(R),q,Z+.3,76,Cu,Cu); h.cor(q,75.4,1.2,.3,S)
    h.ext(sq(-28,-20,26,20),70,80,Cu)
    for F,l in edges(R,7):
        n=max(1,round(2*l/4.8)); U=rng(-l,l,n); bays(h,F,U,[(1,6),(7.4,12)],2.3,LIT(),'arch',S,.4,.3); h.bal(F,-l,l,1.4,49,S)
        for u in U: h.fb(F,u-1.1,u+1.1,-3,-.2,Z+1,66.4,S,h.b); h.win(F,u,62.6,65.4,1.3,o=-.1,b=h.b); h.ped(F,u-1.4,u+1.4,-3,-.1,66.4,1.4,Cu,h.b)
    for x,y in((40.5,28.5),(40.5,-28)): h.b.lathe([(4.6,0),(4.6,Z),(5.4,Z),(5.4,Z+1.2),(4.6,Z+1.4),(4.5,67),(4.9,67.5),(3.9,71),(2.4,75.5),(.8,79),(.1,84)],(x,y,0),W,16)
    E=Face(44.9,2,1,0); h.fb(E,-9,9,0,4,5.2,6,S); h.cols(E,(-8,-3,3,8),3.2,0,5.2,.45,S,'dor',10)
    for u in(-6,-2,2,6): h.pole(*E.P(u,4,0)[:2],6,5,'#b3202a' if abs(u)>3 else '#1f3f8f',2)
    h.done()
def macys():
    h=H('macys'); S=st('lime'); R=h.ring; h.ext(R,0,11,blank('#cbbfa5')); h.ext(R,11,42,fac(5,'#c9b18c')); h.rect(-60,-26,60,25,42,50.8,fac(5,'#b89f7c')); 
    for z,t,o in((10.4,.9,.8),(33,.7,.5),(41,1.6,1.6)): h.cor(R,z,t,o,S)
    red=mat('LITmacy','#e01a2b',.4,0,1.2); K=mat('h_macyr','#b3121f',.5)
    for F,l in edges(R,16):
        n=round(2*l/6.6); bays(h,F,rng(-l,l,n),[(.5,5.4)],5,LIT(),fr=S,fw=.3); 
        for u in rng(-l,l,n): h.fb(F,u-2.7,u+2.7,0,1.8,5.2,5.9,K)
        if l>40: h.text(F,0,.5,34.6,"macy's",5.4,red,.3)
    E=Face(103,5,.93,-.36); h.fb(E,-5,5,-1,1,13,38,K,h.b)
    for i,ch in enumerate("macy*s"): 
        if ch!='*': h.text(E,0,1.05,33.4-i*3.7,ch,3.4,mat('LITsign','#ffffff',.4,0,1.5),.2)
    h.done()
def msg():
    h=H('msg'); B=mat('h_msg','#c8b79a',.85); r=[tuple(p) for p in h.S['parts'][11]['r']]; h.parts(lambda p:blank('#b9ab92'),lambda p:p['z1']>=45)
    h.b.lathe([(63.5,-2),(63.5,8)],(2.8,0,0),GLASS(),64); h.b.lathe([(64.4,8),(64.4,42)],(2.8,0,0),blank('#c8b79a'),64); h.b.lathe([(65,40),(65.4,45),(64,45.4),(62,44),(0.1,40)],(2.8,0,0),B,64)
    for i in range(96): t=2*math.pi*i/96; F=Face(2.8+64.4*math.cos(t),64.4*math.sin(t),math.cos(t),math.sin(t)); h.fb(F,-.55,.55,-.2,.7,8,42,B,h.b)
    for t in(0,math.pi): F=Face(2.8+66*math.cos(t),0,math.cos(t),0); h.text(F,0,.2,33,'MADISON SQUARE GARDEN',3.4,mat('LITsign','#ffffff',.4,0,1.5),.3); h.fb(F,-17,17,-1,.3,12,30,st('dark'),h.b); h.screen(F,-16.4,16.4,.4,12.6,29.4,5 if t else 9)
    h.done()
def marriott():
    h=H('marriott'); f=cur(9,'a8a59c'); h.parts(lambda p:f,lambda p:False); E=Face(63,0,1,0); D=st('dark'); h.fb(E,-29,29,-6,.3,9,38,D,h.b); h.screen(E,-28.4,28.4,.5,10,37.4,8)
    for u0,u1,z0,z1,k in((-28,-2,44,66,2),(2,28,44,66,11)): F=Face(48.5,0,1,0); h.fb(F,u0-.5,u1+.5,-.5,.3,z0-.5,z1+.5,D,h.b); h.screen(F,u0,u1,.4,z0,z1,k)
    h.done()
ALL2=[flatiron,stpat,nypl,unsec,unga,unflags,seagram,citi,citi2,hearst,hy30,boa,p432,cpt,steinway,one57,jpm270,mettower,metbase,nylife,plaza,macys,msg,marriott]
