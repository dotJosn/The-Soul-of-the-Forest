import sys
from collections import Counter
from PIL import Image
def lum(c): return 0.299*c[0]+0.587*c[1]+0.114*c[2]
def limpar(im, passes=2, limite=60):
    im=im.convert('RGBA'); w,h=im.size; total=0
    for _ in range(passes):
        px=im.load(); src=im.copy().load(); n=0
        for y in range(1,h-1):
            for x in range(1,w-1):
                c=src[x,y]
                if c[3]==0: continue
                viz=[src[x+dx,y+dy] for dx in(-1,0,1) for dy in(-1,0,1) if dx or dy]
                if any(v[3]==0 for v in viz): continue          # preserva contorno
                quatro=[src[x+1,y],src[x-1,y],src[x,y+1],src[x,y-1]]
                if sum(v==c for v in quatro)>=1: continue      # não é pixel solto
                cor,qt=Counter(viz).most_common(1)[0]
                if qt>=4 and abs(lum(cor)-lum(c))<limite:      # mantém detalhes de alto contraste (olhos, brilho)
                    px[x,y]=cor; n+=1
        total+=n
        if not n: break
    return im,total
for src,dst in zip(sys.argv[1::2],sys.argv[2::2]):
    im,n=limpar(Image.open(src)); im.save(dst); print(dst.split('/')[-1],n,'pixels')
