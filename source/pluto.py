"""Joins NYC PLUTO tax-lot records (year built, building class, floors, historic district) to the buildings in city.json and
picks each one's facade from them. Run after hero_city.py; rewrites the style and adds a small trait record per building.
raw/pluto/MN_18v1.csv: NYC Department of City Planning, PLUTO 18v1 (public data)."""
import csv,json,math,collections,sys
import numpy as np
from scipy.spatial import cKDTree
LAT,LON=40.7580,-73.9855; KY=111132.95-559.85*math.cos(2*math.radians(40.78)); KX=111412.84*math.cos(math.radians(40.78))-93.5*math.cos(3*math.radians(40.78))
def lcc():
    a=6378137.0;f=1/298.257222101;e=math.sqrt(2*f-f*f);r=math.radians;p0,p1,p2,l0=r(40+10/60),r(40+40/60),r(41+2/60),r(-74)
    m=lambda p:math.cos(p)/math.sqrt(1-(e*math.sin(p))**2); t=lambda p:math.tan(math.pi/4-p/2)/((1-e*math.sin(p))/(1+e*math.sin(p)))**(e/2)
    n=math.log(m(p1)/m(p2))/math.log(t(p1)/t(p2)); F=m(p1)/(n*t(p1)**n); R0=a*F*t(p0)**n
    def inv(E,N):
        x=E*1200/3937-300000; y=R0-N*1200/3937; R=math.copysign(math.hypot(x,y),n); T=(R/(a*F))**(1/n); lo=math.atan2(x,y)/n+l0; la=math.pi/2-2*math.atan(T)
        for _ in range(6): la=math.pi/2-2*math.atan(T*((1-e*math.sin(la))/(1+e*math.sin(la)))**(e/2))
        return math.degrees(la),math.degrees(lo)
    return inv
def lots():
    inv=lcc(); L=[]
    for r in csv.DictReader(open('raw/pluto/MN_18v1.csv')):
        try: la,lo=inv(float(r['XCoord']),float(r['YCoord']))
        except ValueError: continue
        g=lambda k:float(r[k] or 0)
        L.append(dict(x=(lo-LON)*KX,z=-(la-LAT)*KY,y=int(g('YearBuilt')),alt=int(max(g('YearAlter1'),g('YearAlter2'))),c=r['BldgClass'],lu=r['LandUse'],f=g('NumFloors'),w=g('LotFront')*.3048,d=g('LotDepth')*.3048,bw=g('BldgFront')*.3048,h=r['HistDist'],lm=r['Landmark'],ret=g('RetailArea'),com=g('ComArea'),res=g('UnitsRes'),n=g('NumBldgs'),blk=int(r['Block']),lot=int(r['Lot']),a=r['Address'],ar=g('LotArea')*.0929,cm=bool(r['Overlay1'])or r['ZoneDist1'][:1]=='C'))
    return L
def rnd(*a):
    n=2166136261
    for v in a: n=((n^(int(v)&0xffffffff))*16777619)&0xffffffff; n^=n>>13
    n=(n*0x5bd1e995)&0xffffffff; return ((n^(n>>15))&0xffffff)/0x1000000
def pick(l,r): return l[min(len(l)-1,int(r*len(l)))]
HOOD='''('fidi' if la<40.7125 else 'tribeca' if la<40.7185 and lo<-74.0 else 'soho' if la<40.7255 and lo<-73.9965 else 'les' if la<40.7255 else ('village' if lo<-73.99 else 'ev') if la<40.7395 else ('chelsea' if lo<-73.992 else 'gramercy') if la<40.7480 else ('hk' if lo<-73.9905 else 'midtown') if la<40.7650 else ('uws' if lo<-73.968 else 'ues') if la<40.7980 else 'harlem')'''
CORN,ESC,STOOP,SHOP,CANOPY,BASE2,DOCK,LOBBY=1,2,4,8,16,32,64,128
def dress(l,H,hd,old,glass,area):
    """facade layer, ground floor layer (0: chosen on the spot) and traits for a building H metres tall on lot l"""
    y=l['y'] or 1920;c=l['c'];k=c[:1];h=l['h'];f=H/3.3;r=rnd(l['blk'],l['lot']//3);q=rnd(l['blk'],l['lot'],7);u=rnd(l['blk'],l['lot'],31);t=0;g=0
    iron=any(w in h for w in('SoHo','NoHo','Tribeca')) or hd=='soho' and l['lu'] in('04','05','06'); shop=l['ret']>0 or k in'SK' or c in('C7','D6','D7','L8','RK')
    if shop: t|=SHOP
    if H<5: return (30 if y<1960 else 5),0,t
    if k=='G' or c in('E1','E3','E7','E9') and f<7: return pick([30,11,0,22],q),33,(t&~SHOP)|DOCK
    if k=='M': return pick([3,3,21,28],q),34,CORN
    if glass and y>1975: return pick([6,7,8],q),36,t|LOBBY
    if iron and y<1935 and f<13: s=pick([4,23,4,23,4,22,0],q); return s,(0 if s==0 else 32),CORN|(ESC if u<.62 and f<9 else 0)|SHOP
    if k in'AB' or f<=5.6 and c in('C0','C2','C3','C5','S1','S2','S3','R3','R6','R8') and l['w']<8.5 and y<1940:
        if hd=='ues': s=pick([25,25,10,24,3,30,28],q)
        elif hd in('uws','harlem','midtown'): s=pick([10,10,10,10,25,28,24,30],r)
        elif hd in('village','chelsea','gramercy'): s=pick([24,24,24,10,30,10],r)
        else: s=pick([24,0,30,21,10],r)
        t|=CORN
        if not shop and s in(10,24,30,28) and u<(.85 if s==10 else .6): t|=STOOP; g=31 if s==10 else 35
        elif not shop: g=34 if s in(25,3) else 35
        return s,g,t
    if l['ar']>7000 and 1938<y<1978 and k in'DCR' and H>16 and (l['n']>1 or hd in('les','ev','harlem')): return 11,35,t&~SHOP
    if y<1942:
        if k=='C' or k=='S' or k in'DR' and f<7.6: 
            s=pick([0,21,0,30,21,28,1] if hd in('les','ev','village','soho','hk','tribeca') else [0,21,28,1,30,0,28,3],q); return s,(0 if shop else 35),t|CORN|(ESC if u<.72 and s!=3 else 0)
        if k in'DR': 
            s=pick([28,1,28,3,1,28,0] if hd in('uws','ues','harlem') else [28,1,3,9,22,28],q); return s,(0 if shop else 34),t|CORN|BASE2|(CANOPY if u<.7 and not shop else 0)
        if k in'LFE': return pick([22,22,4,1,22,30,3],q),(0 if shop else 33),t|(ESC if u<.4 and f<9 else 0)|CORN
        if k=='H': return pick([1,3,28,1,0],q),34,t|CORN|BASE2|CANOPY
        if k in'OK' : return (pick([3,9,1,3,28,22],q) if H>45 else pick([3,22,30,4,0,1],q)),0,t|SHOP|CORN|(BASE2 if H>30 else 0)
        if k in'WINPQTUYJ': return pick([1,3,0,28,1],q),34,(t&~SHOP)|CORN
        return pick([0,21,30,28],q),(0 if shop else 35),t|CORN|(ESC if u<.5 else 0)
    if k in'CDRSN': 
        if y<1978: return pick([2,26,11,2,2,1],q),(0 if shop else 36),t|(CANOPY if u<.5 else 0)
        if y<2002: return pick([26,26,2,27,11],q),(0 if shop else 36),t|(CANOPY if u<.35 else 0)
        return pick([27,27,26,8,6,29],q),(0 if shop else 36),t
    if k=='H': return pick([2,5,29,26] if y<2000 else [27,8,6,26,29],q),36,t|LOBBY
    if k in'OK' or k=='Z':
        if H<12: return pick([5,30,2,27,22],q),0,t|SHOP
        return pick([29,5,7,6,2,7] if y<1976 else [7,6,29,8,6] if y<2002 else [8,6,8,27],q),36,t|LOBBY
    if k in'WIYJPQTU': return pick([11,5,26,29,2],q),36,t&~SHOP
    return pick([11,26,2,5],q),0,t
if __name__=='__main__':
    L=lots(); T=cKDTree([(l['x'],l['z']) for l in L]); c=json.load(open('game/data/city.json')); G=collections.defaultdict(list); hood=eval('lambda la,lo:'+HOOD)
    for key,ch in c['chunks'].items():
        i,j=map(int,key.split(','))
        for b in ch['b']:
            del b[12:]; r=b[9][0]; q=np.cumsum(np.array(r,float).reshape(-1,2),0)/10; X,Z=q[:,0],q[:,1]; a=abs(np.dot(X,np.roll(Z,1))-np.dot(Z,np.roll(X,1)))/2; m=q.mean(0)+(i*512,j*512); G[(b[7],b[11],round(b[1]))].append((b,a,m))
    # parts of one building carry the same number; the same number far away is somebody else
    n=collections.Counter(); D=[]; no=0
    for v in G.values():
        while v:
            s=[w for w in v if np.hypot(*(w[2]-v[0][2]))<140]; v=[w for w in v if not any(w is x for x in s)]; A=sum(w[1] for w in s if w[0][2]<30) or 1; m=sum(w[2]*w[1] for w in s)/max(1e-6,sum(w[1] for w in s)); H=s[0][0][11]/10; f=H/3.4
            d,ix=T.query(m,8); best=min(zip(d,ix),key=lambda e:e[0]/max(4,.5*math.sqrt(L[e[1]]['ar']))+.7*abs(L[e[1]]['f']-f)/max(3,f)+(.6 if L[e[1]]['c'][:1]=='V' or not L[e[1]]['f'] else 0)); l=L[best[1]]; D.append(best[0])
            if best[0]>max(45,.8*math.sqrt(l['ar'])): no+=1; continue
            la=LAT-m[1]/KY; lo=LON+m[0]/KX; st,g,t=dress(l,H,hood(la,lo),s[0][0][0],s[0][0][0] in(6,7,8),A); n[st]+=1
            for w in s: b=w[0]; b[0]=st; b+=[g,t]
    print('median distance to lot',np.median(D),'unmatched',no); print(sorted(n.items()))
    for key,ch in c['chunks'].items():
        for b in ch['b']:
            if len(b)<14: b+=[0,8]
    json.dump(c,open('game/data/city.json','w'),separators=(',',':'))
