"""Models every facade type as real geometry in Blender and bakes it (colour x AO, normal, glass) to a texture layer."""
import sys,os; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
import OpenEXR
RES=512
def setup(W,Hh):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=False; sc.cycles.max_bounces=1; sc.render.resolution_x=sc.render.resolution_y=RES
    sc.view_settings.view_transform='Standard'; sc.render.threads_mode='FIXED'; sc.render.threads=1 if len(sys.argv)>1 else 4
    vl=sc.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_diffuse_color=True; vl.use_pass_ambient_occlusion=True; vl.use_pass_glossy_color=True; vl.use_pass_material_index=True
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
def arch(f,ox,oz,ow,h,m,y=-.04,d=.12,n=9,t=.22):
    for i in range(n):
        a=math.pi*(i+.5)/n; r=ow/2+t/2; f.m.box((ox+ow/2-math.cos(a)*r,y,oz+math.sin(a)*r*h),(t*1.05,d,math.pi*r/n*1.02),m,rot=Matrix.Rotation(-(math.pi/2-a) if False else a-math.pi/2+math.pi/2*0,3,'Y') if False else Matrix.Rotation(-(a-math.pi/2)*-1,3,'Y'))
def styles():
    S={}
    def reg(i,W,Hh): 
        def d(fn): S[i]=(W,Hh,fn); return fn
        return d
    def punched(brick,trim,fr,ow=1.05,oh=1.75,lint=.24,sill=.14,oz=.8,cols=1,rows=2,key=False,br=BR,ac=False,pair=False,quoin=False,mort='#b9b0a4',v=.28):
        def fn(f):
            b=fmat('wall',brick,dict(br,v=v),mortar=mort); t=fmat('trim',trim); w=mat('frame',fr); g=fmat('glass','#0b0e12',glass=True); am=mat('ac','#b8b7b0')
            for i,j,x,z,bw,fh in f.cells():
                xs=[x+(bw-ow)/2] if not pair else [x+bw/2-ow-.08,x+bw/2+.08]
                if pair: f.wall(x,z,bw,fh,xs[0],z+oz,2*ow+.16,oh,b); f.m.box((x+bw/2,.12,z+oz+oh/2),(.16,.2,oh),t)
                else: f.wall(x,z,bw,fh,xs[0],z+oz,ow,oh,b)
                X0=xs[0];OW=ow if not pair else 2*ow+.16
                for q in xs: f.window(q,z+oz,ow,oh,w,g,cols=cols,rows=rows)
                if lint: f.m.box((X0+OW/2,-.03,z+oz+oh+lint/2),(OW+.24,.1,lint),t,bev=.015)
                if key: f.m.box((X0+OW/2,-.07,z+oz+oh+lint/2+.03),(.2,.14,lint+.1),t,bev=.02)
                if sill: f.m.box((X0+OW/2,-.06,z+oz-sill/2),(OW+.2,.18,sill),t,bev=.015)
                if ac and (i+j)%2==0: 
                    f.m.box((X0+OW/2,-.05,z+oz+.22),(.62,.5,.4),am,bev=.02)
                    for q in range(6): f.m.box((X0+OW/2,-.305,z+oz+.08+q*.055),(.5,.01,.02),mat('acd','#6f6e69'))
        return fn
    S[0]=(5.6,6.0,punched('#8a3f2e','#b9a78e','#2c2b29',ac=True,key=True,mort='#a08e80'))
    S[1]=(6.4,6.4,punched('#a67c57','#cdbfa6','#3b3a36',ow=.95,oh=1.7,pair=True,lint=.16,ac=False,mort='#b7a58d'))
    S[2]=(7.2,6.0,punched('#cfcabf','#e2ded4','#8d9092',ow=2.1,oh=1.55,cols=3,rows=1,lint=0,sill=.08,mort='#d5d1c8',v=.1))
    S[11]=(6.4,5.6,punched('#9a5440','#a9a294','#d8d6cf',ow=1.5,oh=1.35,cols=2,rows=2,lint=0,sill=.1,ac=True,v=.18))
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
    return S
if __name__=='__main__':
    ids=[int(a) for a in sys.argv[1:]] or None; S=styles()
    from PIL import Image
    for k,(W,Hh,fn) in S.items():
        if ids and k not in ids: continue
        reset(); MATS.clear(); setup(W,Hh); S2=styles(); f=F(W,Hh,2,1 if k>=14 else 2); S2[k][2](f); f.m.obj('fac')
        sc=bpy.context.scene; sc.render.filepath=f'out/fac/{k}.exr'; bpy.ops.render.render(write_still=True)
        with OpenEXR.File(f'out/fac/{k}.exr') as e: 
            ch={((p.name() or '')+'|'+n):c.pixels for p in e.parts for n,c in p.channels.items()}
        if k in(0,'dbg'): print(list(ch),flush=True)
        g=lambda s:[v for n,v in ch.items() if s in n][0]
        col=g('Diffuse Color')[...,:3]; nor=np.stack([g('Normal.X'),g('Normal.Y'),g('Normal.Z')],-1); ao=g('Ambient Occlusion'); ao=ao[...,:1] if ao.ndim==3 else ao[...,None]; mi=[v for n,v in ch.items() if 'Material Index' in n or 'IndexMA' in n][0]; mi=(mi if mi.ndim==2 else mi[...,0])
        glass=np.clip(mi,0,1); c=np.where(glass[...,None]>.5,col,col*(.3+.7*ao)); c=np.clip(c,0,1)**(1/2.2)
        n=np.stack([nor[...,0]*.5+.5,nor[...,2]*.5+.5,glass],-1)
        a=Image.fromarray((c*255).astype('uint8')).resize((RES,RES),Image.LANCZOS); b=Image.fromarray((np.clip(n,0,1)*255).astype('uint8')).resize((RES,RES),Image.LANCZOS); a.save(f'out/fac/{k}_c.png'); b.save(f'out/fac/{k}_n.png'); print('ok',k,flush=True)
