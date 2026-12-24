import sys; sys.path.insert(0,'/home/user/nyc/src')
from bl import *
import random
from PIL import Image
def shot(out,res,scale,loc,rot,smp=32):
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=scale; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; sc.camera=o
    w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.0; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); sc.world=w
    sc.render.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=24; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=res; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
def bleed(p,q):
    from scipy.ndimage import distance_transform_edt
    a=np.array(Image.open(p)); m=a[...,3]<100; i=distance_transform_edt(m,return_distances=False,return_indices=True); a[...,:3]=a[i[0],i[1],:3]; Image.fromarray(a).save(q)
reset(); random.seed(2); d=M(); cols=['#5f8a34','#4d7a2c','#6f9a3e','#557f35','#7da548']
ms=[mat(f'lf{i}',c,.6) for i,c in enumerate(cols)]; tw=mat('tw','#5b4a35')
def leaf(p,a,s,m,tilt):
    R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(tilt,3,'Y'); pts=[(0,0),(.13,.12),(.36,.17),(.3,.32),(.44,.5),(.27,.62),(.22,.8),(0,1.05)]; P=pts+[(-x,y) for x,y in pts[-2:0:-1]]
    L=[(x,y) for x,y in pts]
    for sg in(1,-1): d.quad([Vector(p)+R@Vector((sg*x*s,y*s,abs(x)*s*.35)) for x,y in (pts if sg>0 else pts[::-1])],m)
def twig(p,a,L,lv):
    n=6
    for i in range(n):
        q=(p[0]+math.sin(-a)*L/n,p[1]+math.cos(a)*L/n,p[2]); d.tube(p,q,.006,tw,5); p=q; a+=random.uniform(-.15,.15)
        for s in(1,-1): leaf((p[0],p[1],p[2]+random.uniform(0,.15)),a+s*random.uniform(.5,1.2),random.uniform(.15,.24),random.choice(ms),random.uniform(-.6,.6))
        if lv<1 and i in(1,2,3): twig(p,a+(1 if i%2 else -1)*random.uniform(.6,.95),L*.55,lv+1)
    leaf(p,a,.22,random.choice(ms),0)
twig((0,-.9,0),0,1.5,0); twig((0,-.75,-.1),.75,1.0,1); twig((0,-.75,-.1),-.75,1.0,1)
d.obj('leaf'); shot('out/leaf0.png',512,2.0,(0,0,5),(0,0,0)); bleed('out/leaf0.png','out/leaf.png')
# impostors
for n in 'ABC':
    bpy.ops.wm.open_mainfile(filepath='out/props.blend')
    for o in list(bpy.data.objects):
        if o.name!='tree'+n: bpy.data.objects.remove(o)
    m=bpy.data.materials['LEAF']; m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/user/nyc/out/leaf.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(t.outputs[1],b.inputs['Alpha'])
    shot(f'out/imp{n}0.png',256,9,(0,-30,4.5),(math.pi/2,0,0),24); bleed(f'out/imp{n}0.png',f'out/imp{n}.png')
im=Image.new('RGBA',(768,256))
for i,n in enumerate('ABC'): im.paste(Image.open(f'out/imp{n}.png'),(i*256,0))
im.save('game/assets/treeimp.png'); Image.open('out/leaf.png').save('game/assets/leaf.png')
# facade atlases
A=Image.new('RGB',(512,512*21));B=Image.new('RGB',(512,512*21))
for i in range(21): A.paste(Image.open(f'out/fac/{i}_c.png'),(0,512*i)); B.paste(Image.open(f'out/fac/{i}_n.png'),(0,512*i))
A.save('game/assets/fac_c.webp',quality=90,method=4); B.save('game/assets/fac_n.webp',quality=88,method=4)
