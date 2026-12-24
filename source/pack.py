"""Packs the baked facade layers: colour, normal + glass, depth. Two columns of 512 px tiles."""
from PIL import Image
N=40;C=2;R=-(-N//C);S=512
for ch,mode,q in(('c','RGB',88),('n','RGB',90),('d','L',92)):
    M=Image.new(mode,(C*S,R*S))
    for i in range(N): M.paste(Image.open(f'out/fac/{i}_{ch}.png').convert(mode),(i%C*S,i//C*S))
    M.save(f'game/assets/fac_{ch}.webp',quality=q,method=6)
