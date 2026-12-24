"""Models every facade type as real geometry in Blender and bakes it (colour x AO, normal, glass) to a texture layer."""
import sys,os; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
import OpenEXR
RES=512
GROUND={14,15,16,17,18,19,20,31,32,33,34,35,36,37}
Y0,YR=-.5,1.1 # depth range stored with each layer, metres from the wall plane
def setup(W,Hh):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=False; sc.cycles.max_bounces=1; sc.render.resolution_x=sc.render.resolution_y=RES
    sc.view_settings.view_transform='Standard'; sc.render.threads_mode='FIXED'; sc.render.threads=1 if len(sys.argv)>1 else 4
    vl=sc.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_diffuse_color=True; vl.use_pass_ambient_occlusion=True; vl.use_pass_glossy_color=True; vl.use_pass_material_index=True; vl.use_pass_position=True
    w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=1.1
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=1; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=(W/2,-20,Hh/2); o.rotation_euler=(math.pi/2,0,0); sc.camera=o
    # non-square tile: scale the pixel aspect
    c.ortho_scale=max(W,Hh); 
    if W>=Hh: sc.render.pixel_aspect_x=W/Hh if False else 1
    sc.render.resolution_x=int(RES*(W/max(W,Hh))); sc.render.resolution_y=int(RES*(Hh/max(W,Hh)))
    sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
def fmat(name,col,brick=None,noise_amt=.12,glass=False,scale=6,mortar='#b9b0a4',sq=False):
    m=mat(name,col); 
    if glass: m.pass_index=1; return m
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeNewGeometry')
    rgb=lambda s:tuple((int(s[i:i+2],16)/255)**2.2 for i in(1,3,5))
    c=rgb(col) if isinstance(col,str) else col
    if brick:
        t=nt.nodes.new('ShaderNodeTexBrick'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); nt.links.new(g.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs['Vector'])
        v=brick.get('v',.28); t.inputs['Color1'].default_value=(*[x*(1+v) for x in c],1); t.inputs['Color2'].default_value=(*[x*(1-v) for x in c],1); t.inputs['Mortar'].default_value=(*rgb(mortar),1)
        t.inputs['Scale'].default_value=1; t.inputs['Mortar Size'].default_value=brick.get('m',.006); t.inputs['Mortar Smooth'].default_value=.1; t.inputs['Brick Width'].default_value=brick['w']; t.inputs['Row Height'].default_value=brick['h']; t.inputs['Bias'].default_value=0
        t.offset=brick.get('o',.5); src=t.outputs['Color']
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.012; bp.invert=True; nt.links.new(t.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    else: src=None
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; nt.links.new(g.outputs['Position'],n.inputs['Vector'])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=1-noise_amt*1.6; r.inputs['To Max'].default_value=1+noise_amt*1.4; nt.links.new(n.outputs[0],r.inputs[0])
    if src: nt.links.new(src,mx.inputs[6])
    else: mx.inputs[6].default_value=(*c,1)
    nt.links.new(r.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color']); return m
BR=dict(w=.2,h=.0667)
class F:
    """a wall W x H per tile, repeated around it; y=0 wall plane, -y toward the viewer"""
    def __init__(s,W,Hh,nb=2,nf=2): s.W,s.H,s.nb,s.nf=W,Hh,nb,nf; s.m=M()
    def cells(s,ex=1):
        bw=s.W/s.nb;fh=s.H/s.nf
        for i in range(-ex*s.nb//2-1,s.nb+ex*s.nb//2+1):
            for j in range(-1,s.nf+1): yield i,j,i*bw,j*fh,bw,fh
    def wall(s,x,z,bw,fh,ox,oz,ow,oh,m,d=.35):
        """wall cell with a hole"""
        b=s.m.box
        for (x0,x1,z0,z1) in((x,ox,z,z+fh),(ox+ow,x+bw,z,z+fh),(ox,ox+ow,z,oz),(ox,ox+ow,oz+oh,z+fh)):
            if x1-x0>.001 and z1-z0>.001: b(((x0+x1)/2,d/2,(z0+z1)/2),(x1-x0,d,z1-z0),m)
    def window(s,ox,oz,ow,oh,fr,gl,y=.2,cols=1,rows=2,t=.06,mid=.05):
        b=s.m.box; s.m.box((ox+ow/2,y+.05,oz+oh/2),(ow,.02,oh),gl)
        for x in(ox+t/2,ox+ow-t/2): b((x,y,oz+oh/2),(t,.09,oh),fr)
        for z in(oz+t/2,oz+oh-t/2): b((ox+ow/2,y,z),(ow,.09,t),fr)
        for i in range(1,cols): b((ox+ow*i/cols,y+.01,oz+oh/2),(mid,.07,oh),fr)
        for i in range(1,rows): b((ox+ow/2,y+.01,oz+oh*i/rows),(ow,.08,mid),fr)
def arched(f,x,z,bw,fh,ox,oz,ow,oh,k,m,d=.35,n=14):
    """wall cell with a hole that ends in an arch; oh is the height to the spring line, k the rise over half the width"""
    b=f.m.box; r=ow/2
    for (x0,x1,z0,z1) in((x,ox,z,z+fh),(ox+ow,x+bw,z,z+fh),(ox,ox+ow,z,oz)):
        if x1-x0>.001 and z1-z0>.001: b(((x0+x1)/2,d/2,(z0+z1)/2),(x1-x0,d,z1-z0),m)
    for i in range(n):
        q=(i+.5)/n*2-1; t=oz+oh+math.sqrt(1-q*q)*r*k; b((ox+r+q*r,d/2,(t+z+fh)/2),(ow/n+.002,d,z+fh-t),m)
def hood(f,cx,z,r,k,m,t=.2,y=-.05,d=.16,n=11,a0=0,key=None):
    """ring of stones over an arch"""
    for i in range(n):
        a=a0+(math.pi-2*a0)*(i+.5)/n; R=r+t/2; f.m.box((cx-math.cos(a)*R,y,z+math.sin(a)*R*k),((math.pi-2*a0)*R/n*1.03,d,t),m,rot=Matrix.Rotation(a-math.pi/2,3,'Y'))
    if key: f.m.box((cx,y-.06,z+(r+t*.55)*k),(key,d+.08,t*1.6),m,bev=.02)
def sash(f,ox,oz,ow,oh,fr,gl,y=.2,up=(1,1),lo=(1,1),t=.055):
    """double-hung window: the upper sash stands in front of the lower one"""
    b=f.m.box; b((ox+ow/2,y+.1,oz+oh/2),(ow,.02,oh),gl)
    for x in(ox+.035,ox+ow-.035): b((x,y-.01,oz+oh/2),(.07,.14,oh),fr)
    b((ox+ow/2,y-.01,oz+oh-.035),(ow,.14,.07),fr); b((ox+ow/2,y-.02,oz+.03),(ow,.18,.06),fr)
    for (z0,z1,Y,(nc,nr)) in((oz+oh/2-.02,oz+oh-.06,y+.03,up),(oz+.05,oz+oh/2+.02,y+.075,lo)):
        for z in(z0+.03,z1-.02): b((ox+ow/2,Y,z),(ow-.1,.05,.055),fr)
        for x in(ox+.09,ox+ow-.09): b((x,Y,(z0+z1)/2),(t,.05,z1-z0),fr)
        for i in range(1,nc): b((ox+ow*i/nc,Y+.005,(z0+z1)/2),(.022,.035,z1-z0),fr)
        for i in range(1,nr): b((ox+ow/2,Y+.005,z0+(z1-z0)*i/nr),(ow-.12,.035,.022),fr)
def acunit(f,cx,z,y=-.12,w=.62):
    m=mat('ac','#b8b7b0'); f.m.box((cx,y,z+.21),(w,.62,.4),m,bev=.02); dk=mat('acd','#55544f')
    for q in range(7): f.m.box((cx,y-.313,z+.07+q*.046),(w-.12,.012,.022),dk)
def styles():
    S={}
    def reg(i,W,Hh): 
        def d(fn): S[i]=(W,Hh,fn); return fn
        return d
    def punched(brick,trim,fr,ow=1.05,oh=1.75,lint=.24,sill=.14,oz=.8,cols=1,rows=2,key=False,br=BR,ac=False,pair=False,quoin=False,mort='#b9b0a4',v=.28,up=(1,1),lo=(1,1),band=False,flat=False,ears=False,noise=.12,yy=.2):
        def fn(f):
            b=fmat('wall',brick,dict(br,v=v),mortar=mort,noise_amt=noise); t=fmat('trim',trim); w=mat('frame',fr); g=fmat('glass','#0b0e12',glass=True)
            for i,j,x,z,bw,fh in f.cells():
                xs=[x+(bw-ow)/2] if not pair else [x+bw/2-ow-.08,x+bw/2+.08]
                if pair: f.wall(x,z,bw,fh,xs[0],z+oz,2*ow+.16,oh,b); f.m.box((x+bw/2,.12,z+oz+oh/2),(.16,.2,oh),t)
                else: f.wall(x,z,bw,fh,xs[0],z+oz,ow,oh,b)
                X0=xs[0];OW=ow if not pair else 2*ow+.16
                for q in xs:
                    if flat: f.window(q,z+oz,ow,oh,w,g,y=yy,cols=cols,rows=rows)
                    else: sash(f,q,z+oz,ow,oh,w,g,y=yy,up=up,lo=lo)
                if lint: f.m.box((X0+OW/2,-.03,z+oz+oh+lint/2),(OW+.24,.1,lint),t,bev=.015)
                if ears:
                    f.m.box((X0+OW/2,-.13,z+oz+oh+lint+.05),(OW+.46,.32,.11),t,bev=.03); f.m.box((X0+OW/2,-.08,z+oz+oh+lint-.03),(OW+.36,.2,.07),t,bev=.02)
                    for q in(X0-.09,X0+OW+.09): f.m.box((q,-.09,z+oz+oh+.03),(.13,.18,.34),t,bev=.03)
                if key: f.m.box((X0+OW/2,-.07,z+oz+oh+lint/2+.03),(.2,.14,lint+.1),t,bev=.02)
                if sill: f.m.box((X0+OW/2,-.06,z+oz-sill/2),(OW+.2,.18,sill),t,bev=.015)
                if band: f.m.box((x+bw/2,-.03,z+.06),(bw,.1,.13),t,bev=.015)
                if ac and (i+j)%2==0: acunit(f,X0+OW/2,z+oz+.03)
        return fn
    S[0]=(4.4,6.2,punched('#7d4334','#a8967c','#2f2e2a',ow=.98,oh=1.8,lint=.2,sill=.13,oz=.72,ac=True,ears=True,mort='#94827a'))
    S[1]=(6.4,6.4,punched('#94785b','#b9ac94','#33332f',ow=.92,oh=1.62,pair=True,lint=.16,ac=False,mort='#a3937e',up=(2,2),lo=(1,1),oz=.82))
    S[2]=(6.8,5.8,punched('#c4c1b8','#cfccc3','#8d9092',ow=2.1,oh=1.5,cols=3,rows=1,lint=0,sill=.08,mort='#c9c6be',v=.07,flat=True,ac=False,oz=.75))
    S[11]=(6.0,5.5,punched('#7f4c3b','#9a9184','#c9c7c0',ow=1.45,oh=1.35,cols=2,rows=2,lint=0,sill=.1,ac=True,v=.16,flat=True))
    S[24]=(4.6,6.2,punched('#8b4636','#8a6350','#dcd9d0',ow=1.0,oh=1.85,lint=.2,sill=.12,oz=.7,up=(3,2),lo=(3,2),v=.2,mort='#a58f84'))
    S[28]=(5.6,6.2,punched('#5f4a3d','#a99d87','#26282a',ow=1.12,oh=1.72,lint=.14,sill=.13,oz=.78,up=(3,2),lo=(1,1),v=.3,mort='#6f6156',ac=True))
    S[30]=(4.4,6.2,punched('#c9c5ba','#b9b4a8','#2f302e',ow=.98,oh=1.8,lint=.2,sill=.13,oz=.72,ears=True,v=.04,mort='#c1bdb2',ac=False,noise=.1))
    S[26]=(6.4,5.8,punched('#8f6350','#b8ab9b','#3a3c3d',ow=2.3,oh=1.75,cols=3,rows=1,lint=0,sill=.1,oz=.62,flat=True,band=True,v=.18,mort='#a08d80',yy=.14))
    @reg(21,4.8,6.6)
    def oldlaw(f):
        b=fmat('wall','#83503d',dict(BR,v=.26),mortar='#93806f'); t=fmat('trim','#a5846a',noise_amt=.1); w=mat('frame','#28241f'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            ow=1.02; ox=x+(bw-ow)/2; arched(f,x,z,bw,fh,ox,z+.78,ow,1.45,.95,b); sash(f,ox,z+.78,ow,1.42,w,g); f.window(ox,z+2.2,ow,.62,w,g,y=.2,rows=1)
            hood(f,ox+ow/2,z+2.24,ow/2+.02,.95,t,t=.21,key=.2); f.m.box((ox+ow/2,-.08,z+.71),(ow+.34,.24,.15),t,bev=.02)
            for q in(ox-.13,ox+ow+.13): f.m.box((q,-.09,z+2.18),(.26,.22,.14),t,bev=.02); f.m.box((q,-.08,z+.57),(.15,.2,.18),t,bev=.03)
            f.m.box((x+bw/2,-.03,z+.18),(bw,.1,.12),t,bev=.015); f.m.box((x+bw/2,-.02,z+.36),(bw,.07,.06),t)
            for q in(x,): f.m.box((q,-.0,z+1.7),(.34,.1,2.2),b)
    @reg(22,7.0,7.4)
    def loft(f):
        b=fmat('wall','#a4917a',dict(BR,v=.2),mortar='#a89a88'); t=fmat('trim','#b7a98f',noise_amt=.12); w=mat('frame','#353a38'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            f.wall(x,z,bw,fh,x+.42,z+.85,bw-.84,2.35,b,d=.5)
            for q in range(3):
                ww=(bw-.84)/3; sash(f,x+.42+q*ww,z+.85,ww,2.35,w,g,y=.28,up=(2,1),lo=(1,1))
            for q in(1,2): f.m.box((x+.42+q*(bw-.84)/3,.2,z+2.02),(.13,.24,2.35),w,bev=.02)
            f.m.box((x,-.05,z+fh/2),(.62,.14,fh),b); f.m.box((x+bw/2,-.06,z+.77),(bw-.7,.3,.16),t,bev=.02); f.m.box((x+bw/2,.0,z+3.33),(bw-.7,.12,.24),t,bev=.015); f.m.box((x+bw/2,-.0,z+.38),(bw-1.3,.09,.42),t,bev=.02)
            f.m.box((x,-.09,z+.38),(.42,.12,.42),t,bev=.03)
    @reg(23,4.4,8.2)
    def iron2(f):
        t=fmat('trim','#cfcabd',noise_amt=.08); w=mat('frame','#33363a'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            ow=bw-.62; ox=x+.31; arched(f,x,z,bw,fh,ox,z+.62,ow,2.05,.8,t,d=.3); sash(f,ox,z+.62,ow,2.05,w,g,y=.22); f.window(ox,z+2.7,ow,.68,w,g,y=.22,rows=1); hood(f,ox+ow/2,z+2.69,ow/2,.8,t,t=.17,y=-.07,d=.2,key=.22)
            f.m.lathe([(.21,.0),(.21,.1),(.15,.17),(.14,1.1),(.125,1.78),(.17,1.83),(.21,1.95)],(x,-.05,z+.62),t,14); f.m.box((x,-.06,z+2.66),(.46,.44,.15),t,bev=.03); f.m.box((x,-.06,z+.34),(.46,.42,.55),t,bev=.03)
            f.m.box((x+bw/2,-.1,z+3.86),(bw,.36,.16),t,bev=.03); f.m.box((x+bw/2,-.2,z+4.0),(bw,.62,.12),t,bev=.03); f.m.box((x+bw/2,-.05,z+3.68),(bw,.22,.08),t,bev=.02)
            for q in range(5): f.m.box((x+(q+.5)*bw/5,-.19,z+3.87),(.13,.34,.15),t,bev=.02)
            for q in range(5): f.m.lathe([(.05,0),(.075,.1),(.04,.22),(.04,.36),(.055,.42)],(ox+.12+q*(ow-.24)/4,-.02,z+.12),t,8)
            f.m.box((x+bw/2,-.02,z+.07),(bw,.2,.14),t,bev=.02); f.m.box((x+bw/2,-.03,z+.58),(ow,.2,.09),t,bev=.02)
    @reg(25,4.8,8.0)
    def beaux(f):
        b=fmat('wall','#c3b89f',dict(w=1.2,h=.5,m=.008,v=.04),mortar='#958a76'); t=fmat('trim','#cfc5ae'); w=mat('frame','#3b3f3b'); g=fmat('glass','#0b0e12',glass=True); ir=mat('iron','#151515',.5,.4)
        for i,j,x,z,bw,fh in f.cells():
            ow=1.2; ox=x+(bw-ow)/2; f.wall(x,z,bw,fh,ox,z+.5,ow,2.6,b,d=.45); f.window(ox,z+.5,ow,1.95,w,g,y=.28,cols=2,rows=3,mid=.035); f.window(ox,z+2.45,ow,.65,w,g,y=.28,cols=2,rows=1,mid=.035)
            for q in(ox-.12,ox+ow+.12): f.m.box((q,-.05,z+1.8),(.22,.16,2.62),t,bev=.03); f.m.box((q,-.13,z+3.24),(.2,.3,.36),t,bev=.05)
            f.m.box((x+bw/2,-.06,z+3.2),(1.5,.16,.24),t,bev=.03); f.m.box((x+bw/2,-.2,z+3.46),(1.86,.5,.12),t,bev=.03); f.m.box((x+bw/2,-.14,z+3.37),(1.7,.34,.08),t,bev=.02)
            f.m.box((x+bw/2,-.18,z+.42),(1.7,.44,.13),t,bev=.03)
            for q in range(13): f.m.tube((ox-.13+q*(ow+.26)/12,-.33,z+.48),(ox-.13+q*(ow+.26)/12,-.33,z+1.32),.013,ir,6)
            for q in(.52,1.32): f.m.box((x+bw/2,-.33,z+q),(ow+.3,.035,.03),ir)
    @reg(27,7.2,6.4)
    def condo(f):
        t=fmat('wall','#8f9291',noise_amt=.08); w=mat('frame','#23272a',.4,.5); g=fmat('glass','#0e171c',glass=True); s=fmat('spand','#4b5357',noise_amt=.05)
        for i,j,x,z,bw,fh in f.cells():
            f.m.box((x+bw/2,.0,z+.14),(bw,.34,.3),t,bev=.02); f.window(x,z+.3,bw,fh-.3,w,g,y=.12,cols=3,rows=1,mid=.07); f.m.box((x+bw/2,.12,z+1.02),(bw,.07,.05),w)
            f.m.box((x+(.34 if j%2 else bw-.34),.06,z+fh/2+.14),(.68,.16,fh-.28),s,bev=.01)
    @reg(29,6.4,7.2)
    def precast(f):
        t=fmat('wall','#a89f90',noise_amt=.16); w=mat('frame','#23262a',.4,.5); g=fmat('glass','#0c1114',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            f.wall(x,z,bw,fh,x+.42,z+.72,bw-.84,2.2,t,d=.62); f.window(x+.42,z+.72,bw-.84,2.2,w,g,y=.5,cols=2,rows=1,mid=.07)
            for q,sg in((x+.36,1),(x+bw-.36,-1)): f.m.box((q,.16,z+1.82),(.16,.5,2.3),t,rot=Matrix.Rotation(sg*.35,3,'Z'),bev=.01)
            f.m.box((x+bw/2,-.1,z+.62),(bw-.7,.32,.2),t,bev=.05); f.m.box((x,-.13,z+fh/2),(.36,.24,fh),t,bev=.05); f.m.box((x,-.02,z+.02),(.4,.5,.03),mat('joint','#4a4640'))
    @reg(3,6.4,7.2)
    def lime(f):
        b=fmat('wall','#c9bda3',dict(w=1.6,h=.6,m=.012,v=.05),mortar='#8d8372'); t=fmat('trim','#d6ccb5'); w=mat('frame','#3a3f3c'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            f.wall(x,z,bw,fh,x+.95,z+.75,1.3,2.2,b,d=.45); f.window(x+.95,z+.75,1.3,2.2,w,g,y=.3)
            for q in(x+.86,x+2.34): f.m.box((q,-.03,z+1.85),(.2,.12,2.35),t,bev=.02)
            f.m.box((x+1.6,-.06,z+3.05),(2.0,.2,.2),t,bev=.03); f.m.box((x+1.6,-.12,z+3.2),(2.2,.34,.1),t,bev=.03); f.m.box((x+1.6,-.08,z+.66),(1.9,.26,.16),t,bev=.03)
            f.m.box((x+1.6,-.01,z+.35),(1.3,.06,.34),t,bev=.03)
    @reg(4,6.0,8.0)
    def iron(f):
        t=fmat('trim','#d5d0c3',noise_amt=.08); w=mat('frame','#34383a'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            f.m.box((x+bw/2,.45,z+fh/2),(bw,.1,fh),t); f.window(x+.32,z+.75,bw-.64,2.65,w,g,y=.28,cols=2,rows=2)
            f.m.lathe([(.23,.0),(.23,.12),(.17,.18),(.155,1.4),(.145,2.5),(.2,2.56),(.24,2.7)],(x,.02,z+.72),t,14); f.m.box((x,.1,z+.36),(.5,.44,.72),t,bev=.03); f.m.box((x,.0,z+3.5),(.5,.5,.16),t,bev=.02)
            f.m.box((x+bw/2,.05,z+3.72),(bw,.4,.34),t); f.m.box((x+bw/2,-.12,z+3.9),(bw,.62,.1),t,bev=.02); f.m.box((x+bw/2,.0,z+3.56),(bw,.42,.06),t)
            f.m.box((x+bw/2,.12,z+.4),(bw-.6,.2,.6),t,bev=.03)
            for q in range(7): f.m.box((x+(q+.5)*bw/7,-.12,z+3.77),(.13,.36,.12),t)
    @reg(5,6.4,7.2)
    def conc(f):
        t=fmat('wall','#b3aca0',noise_amt=.14); w=mat('frame','#23272b'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            f.m.box((x,.1,z+fh/2),(.55,.7,fh),t,bev=.04); f.m.box((x+bw/2,.2,z+.45),(bw,.5,.9),t,bev=.03); f.window(x+.27,z+.9,bw-.54,2.7,w,g,y=.4,cols=2,rows=1)
    def curtain(gc,fr,sp,nm=2,spand=.9,fin=.12,tint='#10181f'):
        def fn(f):
            w=mat('frame',fr,.35,.6); g=fmat('glass',tint,glass=True); s=fmat('spand',sp,noise_amt=.04)
            for i,j,x,z,bw,fh in f.cells():
                f.m.box((x+bw/2,.1,z+fh/2),(bw,.02,fh),g)
                if spand: f.m.box((x+bw/2,.08,z+spand/2),(bw,.03,spand),s); f.m.box((x+bw/2,.04,z+spand),(bw,.1,.06),w)
                f.m.box((x+bw/2,.04,z),(bw,.1,.07),w)
                for q in range(nm): f.m.box((x+q*bw/nm,.02,z+fh/2),(.06,fin,fh),w)
        return fn
    S[6]=(6.0,8.0,curtain(0,'#9aa3aa','#41525f',2,.75,.1,'#0e1b26'))
    S[7]=(6.0,7.6,curtain(0,'#2b2520','#241d18',2,1.15,.3,'#120f0c'))
    S[8]=(6.0,8.4,curtain(0,'#c6ccce','#8fa09f',2,.45,.22,'#12201f'))
    @reg(9,6.0,7.2)
    def deco(f):
        t=fmat('wall','#bdb3a0',dict(w=1.0,h=.45,m=.008,v=.04),mortar='#8f8676'); w=mat('frame','#6c6f70',.4,.5); g=fmat('glass','#0b0e12',glass=True); s=fmat('spand','#6d6a66',noise_amt=.1)
        for i,j,x,z,bw,fh in f.cells():
            f.m.box((x,.05,z+fh/2),(.75,.6,fh),t,bev=.05); f.m.box((x+bw/2,.12,z+fh/2),(.28,.35,fh),t,bev=.03)
            for q in(x+.375,x+bw/2+.14):
                ow=bw/2-.515; f.window(q,z+1.25,ow,2.0,w,g,y=.3); f.m.box((q+ow/2,.3,z+.6),(ow,.12,1.3),s); f.m.box((q+ow/2,.3,z+3.42),(ow,.12,.36),s)
                for k in range(3): f.m.box((q+ow*(k+1)/4,.23,z+.6),(.07,.06,1.0),s)
    @reg(10,5.8,6.8)
    def brown(f):
        b=fmat('wall','#6e4636',noise_amt=.16); t=fmat('trim','#7c5140',noise_amt=.12); w=mat('frame','#241c18'); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            f.wall(x,z,bw,fh,x+.85,z+.7,1.2,2.1,b,d=.4); f.window(x+.85,z+.7,1.2,2.1,w,g,y=.26)
            for q in(x+.76,x+2.14): f.m.box((q,-.03,z+1.75),(.18,.12,2.1),t,bev=.02)
            f.m.box((x+1.45,-.05,z+2.93),(1.75,.18,.22),t,bev=.03); f.m.box((x+1.45,-.13,z+3.1),(1.95,.36,.12),t,bev=.03); f.m.box((x+1.45,-.09,z+.6),(1.7,.28,.18),t,bev=.03)
            for q in(x+.75,x+2.15): f.m.box((q,-.06,z+.42),(.18,.2,.24),t,bev=.03)
    @reg(12,4.0,4.0)
    def blank(f): 
        for i,j,x,z,bw,fh in f.cells(): f.m.box((x+bw/2,.1,z+fh/2),(bw,.2,fh),fmat('wall','#8b5a48',dict(BR,v=.3),noise_amt=.2,mortar='#9d8e82'))
    @reg(13,6.0,6.0)
    def cblank(f):
        for i,j,x,z,bw,fh in f.cells(): f.m.box((x+bw/2,.1,z+fh/2),(bw-.02,.2,fh-.02),fmat('wall','#a9a49b',noise_amt=.18))
    # ---- ground floors (5 m tall, 2 bays)
    def shop(fr,bulk,sign,door=True,trans=True,roll=False):
        def fn(f):
            w=mat('frame',fr,.4,.3); k=fmat('bulk',bulk,noise_amt=.1); s=fmat('sign',sign,noise_amt=.03); g=fmat('glass','#0b0e12',glass=True); st=fmat('pier','#a59d90',noise_amt=.15); dk=mat('dark','#1b1b1b'); al=fmat('roll','#8f9293',noise_amt=.1)
            for i,j,x,z,bw,fh in f.cells():
                if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),st); continue
                if i%2==0: f.m.box((x,.0,fh/2),(.5,.55,fh),st,bev=.03)
                x0=x+(.25 if i%2==0 else 0); x1=x+bw-(.25 if i%2 else 0); W=x1-x0; c=(x0+x1)/2
                f.m.box((c,.05,3.95),(W,.34,.95),s,bev=.03); f.m.box((c,-.08,4.5),(W+.1,.6,.14),st,bev=.03); f.m.box((c,.0,3.42),(W,.4,.1),w); f.m.box((c,.1,4.85),(W,.3,.5),st)
                isd=door and i%2==1
                if roll and i%2==1:
                    for q in range(28): f.m.box((c,.28,.06+q*.12),(W,.06,.1),al,bev=.02)
                elif isd:
                    f.window(x0+.1,.05,1.15,2.45,w,g,y=.55,rows=1,t=.11); f.m.box((x0+1.1,.46,1.1),(.04,.06,.5),mat('h','#c9c9c9',.3,.9)); f.window(x0+.1,2.5,1.15,.85,w,g,y=.55,rows=1); f.m.box((x0+1.33,.35,1.7),(.12,.4,3.4),w)
                    f.m.box((x0+1.4+(W-1.4)/2,.25,.25),(W-1.4,.2,.5),k,bev=.02); f.window(x0+1.4,.5,W-1.4,2.85,w,g,y=.25,rows=1)
                else:
                    f.m.box((c,.25,.25),(W,.2,.5),k,bev=.02); f.window(x0,.5,W,2.2 if trans else 2.85,w,g,y=.25,cols=2,rows=1)
                    if trans: f.window(x0,2.72,W,.65,w,g,y=.25,cols=4,rows=1)
        return fn
    S[14]=(7.0,5.0,shop('#1d2326','#2b3134','#e8e6e0')); S[15]=(7.0,5.0,shop('#8c8f90','#6e6a62','#e8e6e0',trans=False)); S[16]=(7.0,5.0,shop('#3f1f19','#4b271f','#e8e6e0')); S[19]=(7.0,5.0,shop('#4a4d4f','#5c5a55','#e8e6e0',roll=True,trans=False))
    @reg(17,7.0,5.0)
    def lobby(f):
        w=mat('frame','#a88f5e',.3,.8); g=fmat('glass','#0b0e12',glass=True); st=fmat('pier','#5d5a57',noise_amt=.12)
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),st); continue
            f.m.box((x,.0,fh/2),(.8,.6,fh),st,bev=.02); f.m.box((x+bw/2,.05,4.6),(bw,.5,.8),st); f.window(x+.4,.12,bw-.8,4.1,w,g,y=.4,cols=3,rows=1,t=.07); f.m.box((x+bw/2,.36,2.6),(bw-.8,.1,.09),w); f.m.box((x+bw/2,.3,.06),(bw,.2,.12),st)
    @reg(18,7.0,5.0)
    def resi(f):
        b=fmat('wall','#8d8172',dict(w=1.0,h=.5,m=.02,v=.07),mortar='#5b5349'); t=fmat('trim','#a89a88'); w=mat('frame','#1f1b18'); g=fmat('glass','#0b0e12',glass=True); dr=fmat('door','#3a1d14',noise_amt=.1); ir=mat('iron','#161616',.5,.4)
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),b); continue
            if i%2:
                f.wall(x,0,bw,fh,x+1.0,0,1.5,3.2,b,d=.5); f.m.box((x+1.75,.4,1.25),(1.5,.08,2.5),dr); f.window(x+1.0,2.5,1.5,.7,w,g,y=.35,rows=1)
                for q in(x+1.37,x+2.13): f.window(q-.27,.9,.54,1.4,dr,g,y=.33,rows=1)
                for q in(x+.85,x+2.65): f.m.box((q,-.08,1.6),(.3,.25,3.2),t,bev=.03)
                f.m.box((x+1.75,-.15,3.4),(2.3,.5,.35),t,bev=.04)
            else:
                f.wall(x,0,bw,fh,x+.6,1.0,2.2,2.2,b,d=.5); f.window(x+.6,1.0,2.2,2.2,w,g,y=.3,cols=2); f.m.box((x+1.7,-.06,.92),(2.5,.25,.16),t,bev=.02); f.m.box((x+1.7,-.05,3.34),(2.6,.16,.28),t,bev=.02)
                for q in range(12): f.m.tube((x+.68+q*.19,.05,1.02),(x+.68+q*.19,.05,3.15),.012,ir,6)
            f.m.box((x+bw/2,-.08,4.85),(bw,.4,.3),t,bev=.03)
    @reg(20,6.4,5.0)
    def stoneb(f):
        b=fmat('wall','#bfb39b',dict(w=1.6,h=.625,m=.03,v=.06),mortar='#6f6656'); t=fmat('trim','#cbbfa8'); w=mat('frame','#4a3d28',.4,.5); g=fmat('glass','#0b0e12',glass=True)
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),b); continue
            f.wall(x,0,bw,fh,x+.55,.5,2.1,3.6,b,d=.6); f.window(x+.55,.5,2.1,3.6,w,g,y=.4,cols=2,rows=3); f.m.box((x+1.6,-.05,.42),(2.4,.3,.16),t,bev=.02); f.m.box((x+1.6,-.1,4.8),(3.2,.45,.35),t,bev=.05); f.m.box((x+1.6,-.12,4.25),(.45,.3,.6),t,bev=.04)
    @reg(31,5.6,4.6)
    def bbase(f):
        b=fmat('wall','#6b4a3c',dict(w=1.1,h=.46,m=.03,v=.06),mortar='#3f2b22',noise_amt=.15); t=fmat('trim','#7a5646'); w=mat('frame','#1d1916'); g=fmat('glass','#0b0e12',glass=True); ir=mat('iron','#121212',.5,.4); dr=fmat('door','#2b1610',noise_amt=.12)
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),b); continue
            if i%2:
                f.wall(x,0,bw,fh,x+.7,1.35,1.4,2.75,b,d=.6); f.m.box((x+1.4,.44,2.55),(1.4,.07,2.4),dr)
                for q in(x+1.06,x+1.74):
                    f.window(q-.27,2.35,.54,1.3,dr,g,y=.4,rows=1); f.m.box((q,.4,1.8),(.5,.05,.7),dr,bev=.03)
                f.window(x+.7,3.72,1.4,.38,w,g,y=.4,rows=1)
                for q in(x+.5,x+2.3): f.m.box((q,-.12,2.7),(.34,.34,2.75),t,bev=.05); f.m.box((q,-.18,4.05),(.42,.46,.3),t,bev=.05)
                f.m.box((x+1.4,-.2,4.3),(2.5,.62,.22),t,bev=.05); f.m.box((x+1.4,.0,.66),(1.6,.3,1.32),t)
            else:
                f.wall(x,0,bw,1.6,x+.8,.42,1.2,.95,b,d=.55); f.window(x+.8,.42,1.2,.95,w,g,y=.35,cols=2)
                for q in range(9): f.m.tube((x+.86+q*.135,.02,.4),(x+.86+q*.135,.02,1.38),.012,ir,6)
                f.wall(x,1.6,bw,fh-1.6,x+.85,1.95,1.1,2.1,b,d=.5); sash(f,x+.85,1.95,1.1,2.1,w,g,y=.25); f.m.box((x+1.4,-.08,1.86),(1.5,.26,.18),t,bev=.03); f.m.box((x+1.4,-.1,4.17),(1.6,.3,.2),t,bev=.04)
            f.m.box((x+bw/2,-.1,1.52),(bw,.26,.14),t,bev=.03); f.m.box((x+bw/2,-.1,4.5),(bw,.3,.18),t,bev=.04)
    @reg(32,7.0,5.0)
    def ironshop(f):
        t=fmat('trim','#cbc6b9',noise_amt=.09); w=mat('frame','#24282a'); g=fmat('glass','#0b0e12',glass=True); k=fmat('bulk','#8d897e',noise_amt=.12); dr=fmat('door','#2d3233')
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),t); continue
            f.m.lathe([(.3,0),(.3,.5),(.24,.56),(.24,.7),(.195,.78),(.18,2.4),(.165,3.55),(.22,3.62),(.28,3.8)],(x,-.05,0),t,18); f.m.box((x,-.05,3.9),(.66,.6,.18),t,bev=.03)
            f.m.box((x+bw/2,.0,4.2),(bw,.46,.46),t); f.m.box((x+bw/2,-.18,4.58),(bw,.7,.13),t,bev=.03); f.m.box((x+bw/2,-.1,4.46),(bw,.5,.12),t,bev=.03); f.m.box((x+bw/2,.1,4.85),(bw,.4,.3),t)
            for q in range(9): f.m.box((x+(q+.5)*bw/9,-.18,4.45),(.13,.38,.15),t,bev=.02)
            if i%2: 
                f.m.box((x+bw/2,.42,1.5),(1.5,.08,3.0),dr)
                for q in(-.37,.37): f.window(x+bw/2+q-.33,.35,.66,2.3,dr,g,y=.36,rows=1,t=.1)
                f.window(x+bw/2-.75,3.0,1.5,.95,w,g,y=.4,rows=1); 
                for q in(x+.62,x+bw-.62): f.window(q-.36,.55,.72,3.4,w,g,y=.4,rows=2); f.m.box((q,.35,.27),(.72,.22,.55),k)
            else: f.m.box((x+bw/2,.32,.3),(bw-.5,.24,.6),k,bev=.02); f.window(x+.27,.6,bw-.54,2.6,w,g,y=.36,cols=2,rows=1); f.window(x+.27,3.2,bw-.54,.75,w,g,y=.36,cols=4,rows=1)
    @reg(33,7.4,5.0)
    def dock(f):
        b=fmat('wall','#8b7d6b',dict(BR,v=.18),mortar='#90857a'); t=fmat('trim','#a59a86'); w=mat('frame','#2c302e'); g=fmat('glass','#0b0e12',glass=True); al=fmat('roll','#767a78',noise_amt=.18); 
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),b); continue
            f.wall(x,0,bw,fh,x+.42,.12,bw-.84,3.6,b,d=.55); f.m.box((x+bw/2,-.04,3.95),(bw,.2,.42),t,bev=.03); f.m.box((x,-.08,.5),(.86,.22,1.0),t,bev=.03); f.m.box((x+bw/2,-.12,4.8),(bw,.4,.2),t,bev=.04)
            if i%2:
                for q in range(29): f.m.box((x+bw/2,.32,.18+q*.12),(bw-.84,.06,.1),al,bev=.02)
            else: f.window(x+.42,.12,1.1,2.6,w,g,y=.4,rows=2); f.window(x+1.52,.7,bw-1.94,2.02,w,g,y=.4,cols=2,rows=1); f.window(x+.42,2.72,bw-.84,1.0,w,g,y=.4,cols=3,rows=1); f.m.box((x+1.52+(bw-1.94)/2,.34,.4),(bw-1.94,.2,.6),t)
    @reg(34,7.2,5.0)
    def aptbase(f):
        b=fmat('wall','#b3a78f',dict(w=1.2,h=.5,m=.035,v=.05),mortar='#6c6352'); t=fmat('trim','#beb29b'); w=mat('frame','#22201c'); g=fmat('glass','#0b0e12',glass=True); br=mat('brass','#8f7439',.35,.8); ir=mat('iron','#151515',.5,.4)
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),b); continue
            if i%2:
                ow=1.9; ox=x+(bw-ow)/2; arched(f,x,0,bw,fh,ox,0,ow,2.6,.95,b,d=.6); hood(f,x+bw/2,2.6,ow/2,.95,t,t=.3,key=.34,y=-.08,d=.22); f.m.box((x+bw/2,.52,1.3),(ow,.06,2.6),w)
                for q in(-.46,.46): f.window(x+bw/2+q-.42,.12,.84,2.4,br,g,y=.42,rows=1,t=.07)
                f.window(ox,2.6,ow,.92,br,g,y=.42,cols=3,rows=1)
                for q in(ox-.2,ox+ow+.2): f.m.box((q,-.1,1.3),(.3,.28,2.6),t,bev=.03); f.m.ball((q,-.28,2.2),(.12,.12,.17),mat('lamp','#e8d9b0'),10,8)
            else:
                f.wall(x,0,bw,fh,x+.75,1.1,bw-1.5,2.2,b,d=.55)
                for q in(0,1): sash(f,x+.75+q*(bw-1.5)/2,1.1,(bw-1.5)/2,2.2,w,g,y=.32,up=(3,2))
                f.m.box((x+bw/2,-.1,1.0),(bw-1.1,.3,.18),t,bev=.03); f.m.box((x+bw/2,-.08,3.5),(bw-1.0,.24,.34),t,bev=.03)
                for q in range(13): f.m.tube((x+.8+q*(bw-1.6)/12,.05,1.12),(x+.8+q*(bw-1.6)/12,.05,2.2),.011,ir,6)
            f.m.box((x+bw/2,-.1,.3),(bw,.26,.6),t,bev=.04) if i%2==0 else None; f.m.box((x+bw/2,-.16,4.72),(bw,.5,.28),t,bev=.06)
    def tenbase(f,bc='#7a4838',mc='#93806f',tc='#9a8a74'):
        b=fmat('wall',bc,dict(BR,v=.24),mortar=mc); t=fmat('trim',tc); w=mat('frame','#26231f'); g=fmat('glass','#0b0e12',glass=True); dr=fmat('door','#39403c',noise_amt=.15); ir=mat('iron','#1a1a1a',.5,.4)
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),b); continue
            if i%2:
                f.wall(x,0,bw,fh,x+.72,.18,1.36,3.0,b,d=.5); f.m.box((x+1.4,.4,1.3),(1.36,.07,2.3),dr); f.window(x+.95,1.0,.9,1.3,dr,g,y=.36,rows=1); f.window(x+.72,2.45,1.36,.72,w,g,y=.36,rows=1)
                for q in(x+.56,x+2.24): f.m.box((q,-.09,1.7),(.3,.26,3.0),t,bev=.04)
                f.m.box((x+1.4,-.16,3.38),(2.24,.5,.3),t,bev=.05); f.m.box((x+1.4,-.05,.09),(1.7,.5,.18),t)
            else:
                f.wall(x,0,bw,fh,x+.85,1.2,1.1,1.9,b,d=.4); sash(f,x+.85,1.2,1.1,1.9,w,g); f.m.box((x+1.4,-.07,1.12),(1.5,.22,.15),t,bev=.02); f.m.box((x+1.4,-.05,3.22),(1.5,.16,.24),t,bev=.02)
                for q in range(9): f.m.tube((x+.9+q*.125,-.04,1.18),(x+.9+q*.125,-.04,3.0),.011,ir,6)
                for q in(1.75,2.5): f.m.box((x+1.4,-.04,q),(1.1,.02,.03),ir)
            f.m.box((x+bw/2,-.06,.3),(bw,.2,.6) if i%2==0 else (.01,.2,.6),t,bev=.02); f.m.box((x+bw/2,-.08,4.25),(bw,.3,.2),t,bev=.04)
    reg(35,5.6,4.4)(tenbase); reg(38,5.6,4.4)(lambda f:tenbase(f,'#93795d','#a89a88','#ada08a')); reg(39,5.6,4.4)(lambda f:tenbase(f,'#b3aea2','#9d988d','#8b877e'))
    @reg(36,7.0,5.0)
    def modern(f):
        w=mat('frame','#1d2022',.35,.7); g=fmat('glass','#10181b',glass=True); st=fmat('pier','#7b7a76',dict(w=1.4,h=1.2,m=.012,v=.05),mortar='#4a4946')
        for i,j,x,z,bw,fh in f.cells():
            if j: f.m.box((x+bw/2,.1,z+fh/2),(bw,.3,fh),st); continue
            if i%2==0: f.m.box((x+.35,.0,fh/2),(.7,.4,fh),st,bev=.015)
            x0=x+(.7 if i%2==0 else 0); f.window(x0,.08,x+bw-x0,4.0,w,g,y=.3,cols=2,rows=1,t=.07,mid=.06); f.m.box(((x0+x+bw)/2,.26,2.7),(x+bw-x0,.1,.07),w); f.m.box((x+bw/2,.05,4.55),(bw,.4,.9),st,bev=.02)
            f.m.box((x+bw/2,-.18,4.1),(bw,.55,.1),w)
    @reg(37,3.2,1.6)
    def frieze(f):
        t=fmat('trim','#b9b2a2',noise_amt=.14)
        for i,j,x,z,bw,fh in f.cells():
            f.m.box((x+bw/2,.12,z+fh/2),(bw,.2,fh),t)
            if j: continue
            for q in(x+.2,x+bw/2+.2): f.m.box((q,-.12,z+1.0),(.24,.5,.62),t,bev=.05); f.m.box((q,-.03,z+.55),(.2,.28,.36),t,bev=.06); f.m.box((q,-.2,z+1.28),(.3,.36,.1),t,bev=.02)
            for q in(x+.2+bw/4,x+bw/2+.2+bw/4): f.m.box((q,.0,z+.92),(.44,.08,.42),t,bev=.03); f.m.ball((q,-.03,z+.92),(.12,.07,.12),t,12,8)
            f.m.box((x+bw/2,-.02,z+.3),(bw,.18,.1),t,bev=.03); f.m.box((x+bw/2,-.08,z+.12),(bw,.3,.14),t,bev=.05); f.m.box((x+bw/2,-.16,z+1.45),(bw,.5,.14),t,bev=.03)
            for q in range(12): f.m.box((x+(q+.5)*bw/12,-.03,z+.41),(.07,.16,.09),t)
    return S
if __name__=='__main__':
    ids=[int(a) for a in sys.argv[1:]] or None; S=styles()
    from PIL import Image
    for k,(W,Hh,fn) in S.items():
        if ids and k not in ids: continue
        reset(); MATS.clear(); setup(W,Hh); S2=styles(); G=k in GROUND; f=F(W,Hh,2,1 if G else 2); S2[k][2](f); f.m.obj('fac')
        sc=bpy.context.scene; sc.render.filepath=f'out/fac/{k}.exr'; bpy.ops.render.render(write_still=True)
        with OpenEXR.File(f'out/fac/{k}.exr') as e: 
            ch={((p.name() or '')+'|'+n):c.pixels for p in e.parts for n,c in p.channels.items()}
        if k in(0,'dbg'): print(list(ch),flush=True)
        g=lambda s:[v for n,v in ch.items() if s in n][0]
        col=g('Diffuse Color')[...,:3]; nor=np.stack([g('Normal.X'),g('Normal.Y'),g('Normal.Z')],-1); ao=g('Ambient Occlusion'); ao=ao[...,:1] if ao.ndim==3 else ao[...,None]; mi=[v for n,v in ch.items() if 'Material Index' in n or 'IndexMA' in n][0]; mi=(mi if mi.ndim==2 else mi[...,0])
        glass=np.clip(mi,0,1); c=np.where(glass[...,None]>.5,col,col*(.3+.7*ao)); c=np.clip(c,0,1)**(1/2.2)
        n=np.stack([nor[...,0]*.5+.5,nor[...,2]*.5+.5,glass],-1)
        a=Image.fromarray((c*255).astype('uint8')).resize((RES,RES),Image.LANCZOS); b=Image.fromarray((np.clip(n,0,1)*255).astype('uint8')).resize((RES,RES),Image.LANCZOS); ps=g('Position'); y=ps[...,1] if ps.ndim==3 else [v for n,v in ch.items() if 'Position.Y' in n][0]; D=np.clip((y-Y0)/YR,0,1); D[glass>.5]=np.clip(D[glass>.5],0,1); Image.fromarray((D*255).astype('uint8')).resize((RES,RES),Image.BILINEAR).save(f'out/fac/{k}_d.png'); a.save(f'out/fac/{k}_c.png'); b.save(f'out/fac/{k}_n.png'); print('ok',k,flush=True)
