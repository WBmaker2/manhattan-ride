import sys,importlib; sys.path.insert(0,'/home/user/nyc/src')
from hk import *
A=[]
for i in range(1,9):
    try: A+=getattr(importlib.import_module('heroes%d'%i),'ALL%d'%i)
    except ModuleNotFoundError: pass
if __name__=='__main__':
    reset(); only=sys.argv[1:]
    for f in A:
        if not only or f.__name__ in only: f()
    import base64,gzip
    bpy.ops.wm.save_as_mainfile(filepath='out/heroes.blend'); export('/tmp/heroes.glb'); d=gzip.compress(open('/tmp/heroes.glb','rb').read(),9,mtime=0); json.dump([base64.b64encode(d).decode()],open('game/assets/heroes.json','w')); print('MB',len(d)*4/3e6)
