import numpy as np, math, io, urllib.request, concurrent.futures as F
from PIL import Image
z=14;n=2**z
X=lambda lo:(lo+180)/360*n
Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
x0,x1=int(X(-74.04)),int(X(-73.89));y0,y1=int(Y(40.89)),int(Y(40.69))
def f(t):
    d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png',timeout=60).read()
    a=np.asarray(Image.open(io.BytesIO(d)).convert('RGB')).astype(float); return t,a[...,0]*256+a[...,1]+a[...,2]/256-32768
A=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256))
with F.ThreadPoolExecutor(12) as e:
    for t,a in e.map(f,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]): A[(t[1]-y0)*256:(t[1]-y0+1)*256,(t[0]-x0)*256:(t[0]-x0+1)*256]=a
np.savez('raw/dem.npz',a=A,x0=x0,y0=y0,z=z); print(A.shape,A.min(),A.max(),np.percentile(A,[5,50,95]))
